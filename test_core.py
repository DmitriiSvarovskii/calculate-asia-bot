import unittest
from decimal import Decimal

from core import Rates, convert, format_rate, parse_positive_decimal


class ConversionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.rates = Rates()

    def test_rubles_to_all_currencies(self) -> None:
        result = convert(Decimal("82"), "RUB", self.rates)
        self.assertEqual(result["USD"], Decimal("1"))
        self.assertEqual(result["IDR"], Decimal("17400"))
        self.assertEqual(result["CNY"], Decimal("82") / Decimal("12"))

    def test_dollars_to_all_currencies(self) -> None:
        result = convert(Decimal("1"), "USD", self.rates)
        self.assertEqual(result["RUB"], Decimal("82"))
        self.assertEqual(result["IDR"], Decimal("17400"))

    def test_comma_is_accepted(self) -> None:
        self.assertEqual(parse_positive_decimal(" 19,99 "), Decimal("19.99"))

    def test_non_positive_value_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            parse_positive_decimal("0")

    def test_rate_is_formatted_without_scientific_notation(self) -> None:
        self.assertEqual(format_rate(Decimal("17400")), "17 400")
        self.assertEqual(format_rate(Decimal("82.50")), "82.5")


if __name__ == "__main__":
    unittest.main()
