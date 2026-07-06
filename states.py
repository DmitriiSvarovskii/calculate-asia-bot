from aiogram.fsm.state import State, StatesGroup


class Calculation(StatesGroup):
    waiting_for_amount = State()


class RateSetup(StatesGroup):
    waiting_for_usd_rub = State()
    waiting_for_usd_idr = State()
    waiting_for_cny_rub = State()
