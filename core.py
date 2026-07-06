from dataclasses import dataclass
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP


@dataclass(frozen=True)
class Rates:
    usd_rub: Decimal = Decimal("82")
    usd_idr: Decimal = Decimal("17400")
    cny_rub: Decimal = Decimal("12")


CURRENCY_NAMES = {
    "RUB": "рублях",
    "USD": "долларах",
    "IDR": "рупиях",
    "CNY": "юанях",
}

CURRENCY_SYMBOLS = {
    "RUB": "₽",
    "USD": "$",
    "IDR": "Rp",
    "CNY": "¥",
}


def parse_positive_decimal(raw_value: str) -> Decimal:
    normalized = raw_value.strip().replace(" ", "").replace(",", ".")
    try:
        value = Decimal(normalized)
    except InvalidOperation as error:
        raise ValueError("Введите число, например 1500 или 19,99.") from error

    if not value.is_finite() or value <= 0:
        raise ValueError("Стоимость должна быть положительным числом.")
    return value


def convert(amount: Decimal, source: str, rates: Rates) -> dict[str, Decimal]:
    if source == "RUB":
        rubles = amount
    elif source == "USD":
        rubles = amount * rates.usd_rub
    elif source == "IDR":
        rubles = amount / rates.usd_idr * rates.usd_rub
    elif source == "CNY":
        rubles = amount * rates.cny_rub
    else:
        raise ValueError(f"Неизвестная валюта: {source}")

    dollars = rubles / rates.usd_rub
    return {
        "RUB": rubles,
        "USD": dollars,
        "IDR": dollars * rates.usd_idr,
        "CNY": rubles / rates.cny_rub,
    }


def format_money(value: Decimal, currency: str) -> str:
    precision = Decimal("1") if currency == "IDR" else Decimal("0.01")
    rounded = value.quantize(precision, rounding=ROUND_HALF_UP)
    text = f"{rounded:,.{0 if currency == 'IDR' else 2}f}".replace(",", " ")
    return f"{text} {CURRENCY_SYMBOLS[currency]}"


def format_rate(value: Decimal) -> str:
    text = format(value, "f")
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    integer, separator, fraction = text.partition(".")
    integer = f"{int(integer):,}".replace(",", " ")
    return integer + (separator + fraction if separator else "")


def rates_text(rates: Rates) -> str:
    return (
        "Текущие курсы:\n"
        f"• 1 доллар = {format_rate(rates.usd_rub)} руб.\n"
        f"• 1 доллар = {format_rate(rates.usd_idr)} рупий\n"
        f"• 1 юань = {format_rate(rates.cny_rub)} руб."
    )
