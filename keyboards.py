from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup


def main_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Посчитать в рублях", callback_data="calculate:RUB"
                )
            ],
            [
                InlineKeyboardButton(
                    text="Посчитать в долларах", callback_data="calculate:USD"
                )
            ],
            [
                InlineKeyboardButton(
                    text="Посчитать в рупиях", callback_data="calculate:IDR"
                )
            ],
            [
                InlineKeyboardButton(
                    text="Посчитать в юанях", callback_data="calculate:CNY"
                )
            ],
            [
                InlineKeyboardButton(
                    text="Установить стоимость валют", callback_data="settings"
                )
            ],
        ]
    )


def cancel_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Отмена", callback_data="cancel")]
        ]
    )


def result_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Посчитать ещё", callback_data="repeat")],
            [InlineKeyboardButton(text="Главное меню", callback_data="cancel")],
        ]
    )
