import asyncio
import logging
import os
from decimal import Decimal
from pathlib import Path

from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from dotenv import load_dotenv

from core import (
    CURRENCY_NAMES,
    Rates,
    convert,
    format_money,
    parse_positive_decimal,
    rates_text,
)
from keyboards import cancel_menu, main_menu, result_menu
from states import Calculation, RateSetup
from storage import RateStorage


BASE_DIR = Path(__file__).resolve().parent
storage = RateStorage(BASE_DIR / "rates.db")
router = Router()


async def show_main_menu(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer(
        "Я бот, который помогает посчитать стоимость товара в разных валютах.\n\n"
        "Выберите валюту, в которой указана исходная цена:",
        reply_markup=main_menu(),
    )


@router.message(CommandStart())
async def start(message: Message, state: FSMContext) -> None:
    await show_main_menu(message, state)


@router.message(Command("cancel"))
async def cancel_command(message: Message, state: FSMContext) -> None:
    await show_main_menu(message, state)


@router.callback_query(F.data == "cancel")
async def cancel_callback(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    if callback.message:
        await show_main_menu(callback.message, state)


@router.callback_query(F.data.startswith("calculate:"))
async def select_currency(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    currency = callback.data.split(":", maxsplit=1)[1]
    if currency not in CURRENCY_NAMES or callback.message is None:
        return

    await state.set_state(Calculation.waiting_for_amount)
    await state.update_data(source_currency=currency)
    rates = storage.get(callback.from_user.id)
    await callback.message.answer(
        f"{rates_text(rates)}\n\n"
        f"Введите стоимость товара в {CURRENCY_NAMES[currency]}:",
        reply_markup=cancel_menu(),
    )


@router.callback_query(F.data == "repeat")
async def repeat_calculation(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    data = await state.get_data()
    currency = data.get("source_currency")
    if currency not in CURRENCY_NAMES or callback.message is None:
        if callback.message:
            await show_main_menu(callback.message, state)
        return

    await state.set_state(Calculation.waiting_for_amount)
    await callback.message.answer(
        f"Введите новую стоимость товара в {CURRENCY_NAMES[currency]}:",
        reply_markup=cancel_menu(),
    )


@router.message(Calculation.waiting_for_amount)
async def calculate_amount(message: Message, state: FSMContext) -> None:
    try:
        amount = parse_positive_decimal(message.text or "")
    except ValueError as error:
        await message.answer(str(error), reply_markup=cancel_menu())
        return

    data = await state.get_data()
    currency = data["source_currency"]
    result = convert(amount, currency, storage.get(message.from_user.id))
    lines = ["Стоимость товара:"]
    for code in ("RUB", "USD", "IDR", "CNY"):
        lines.append(f"• {format_money(result[code], code)}")

    await state.set_state(None)
    await message.answer("\n".join(lines), reply_markup=result_menu())


@router.callback_query(F.data == "settings")
async def settings_start(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    if callback.message is None:
        return

    current_rates = storage.get(callback.from_user.id)
    await state.set_state(RateSetup.waiting_for_usd_rub)
    await state.update_data(
        usd_rub=str(current_rates.usd_rub),
        usd_idr=str(current_rates.usd_idr),
        cny_rub=str(current_rates.cny_rub),
    )
    await callback.message.answer(
        f"{rates_text(current_rates)}\n\n"
        "Введите новый курс: сколько рублей стоит 1 доллар?",
        reply_markup=cancel_menu(),
    )


async def read_rate(message: Message) -> Decimal | None:
    try:
        return parse_positive_decimal(message.text or "")
    except ValueError as error:
        await message.answer(str(error), reply_markup=cancel_menu())
        return None


@router.message(RateSetup.waiting_for_usd_rub)
async def settings_usd_rub(message: Message, state: FSMContext) -> None:
    value = await read_rate(message)
    if value is None:
        return
    await state.update_data(usd_rub=str(value))
    await state.set_state(RateSetup.waiting_for_usd_idr)
    await message.answer(
        "Сколько рупий стоит 1 доллар?",
        reply_markup=cancel_menu(),
    )


@router.message(RateSetup.waiting_for_usd_idr)
async def settings_usd_idr(message: Message, state: FSMContext) -> None:
    value = await read_rate(message)
    if value is None:
        return
    await state.update_data(usd_idr=str(value))
    await state.set_state(RateSetup.waiting_for_cny_rub)
    await message.answer(
        "Сколько рублей стоит 1 юань?",
        reply_markup=cancel_menu(),
    )


@router.message(RateSetup.waiting_for_cny_rub)
async def settings_cny_rub(message: Message, state: FSMContext) -> None:
    value = await read_rate(message)
    if value is None:
        return

    data = await state.get_data()
    new_rates = Rates(
        usd_rub=Decimal(data["usd_rub"]),
        usd_idr=Decimal(data["usd_idr"]),
        cny_rub=value,
    )
    storage.save(message.from_user.id, new_rates)
    await state.clear()
    await message.answer(
        f"Курсы сохранены.\n\n{rates_text(new_rates)}",
        reply_markup=main_menu(),
    )


@router.message()
async def fallback(message: Message) -> None:
    await message.answer(
        "Нажмите /start, чтобы открыть меню.",
        reply_markup=main_menu(),
    )


async def main() -> None:
    load_dotenv()
    token = os.getenv("BOT_TOKEN")
    if not token:
        raise RuntimeError(
            "Не найден BOT_TOKEN. Скопируйте .env.example в .env и укажите токен."
        )

    logging.basicConfig(level=logging.INFO)
    storage.initialize()
    dispatcher = Dispatcher()
    dispatcher.include_router(router)
    bot = Bot(token=token)
    await bot.delete_webhook(drop_pending_updates=True)
    await dispatcher.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
