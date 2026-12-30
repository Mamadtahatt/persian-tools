import doctest
import unittest

import persian_tools
from persian_tools import banking, dates, numbers, text, validators


def load_tests(loader, tests, pattern):
    # Every docstring example is a promise; run them all as tests.
    for module in (persian_tools, banking, dates, numbers, text, validators):
        tests.addTests(doctest.DocTestSuite(module))
    return tests

from persian_tools import (
    bank_from_card,
    bank_from_iban,
    format_card,
    format_jalali,
    format_money,
    gregorian_to_jalali,
    is_jalali_leap,
    is_valid_card,
    is_valid_iban,
    is_valid_mobile,
    is_valid_national_code,
    is_valid_postal_code,
    jalali_month_days,
    jalali_to_gregorian,
    normalize_mobile,
    normalize_persian,
    number_to_persian_words,
    parse_number,
    rial_to_toman,
    to_english_digits,
    to_persian_digits,
    toman_to_rial,
    validate_card_number,
    validate_iban,
)


class TestDates(unittest.TestCase):
    def test_known_dates(self):
        self.assertEqual(gregorian_to_jalali(2026, 12, 24), (1405, 10, 3))
        self.assertEqual(gregorian_to_jalali(2024, 3, 20), (1403, 1, 1))
        self.assertEqual(gregorian_to_jalali(2007, 12, 23), (1386, 10, 2))

    def test_round_trip(self):
        for date in [(2024, 2, 29), (2025, 1, 1), (2030, 12, 23), (1979, 2, 11)]:
            self.assertEqual(jalali_to_gregorian(*gregorian_to_jalali(*date)), date)

    def test_leap_years(self):
        self.assertTrue(is_jalali_leap(1403))
        self.assertFalse(is_jalali_leap(1404))
        self.assertEqual(jalali_month_days(1403, 12), 30)
        self.assertEqual(jalali_month_days(1404, 12), 29)
        self.assertEqual(jalali_month_days(1405, 1), 31)
        self.assertEqual(jalali_month_days(1405, 7), 30)

    def test_format(self):
        self.assertEqual(format_jalali(1405, 10, 3, persian_digits=True), "۳ دی ۱۴۰۵")
        self.assertEqual(format_jalali(1403, 1, 1), "1 فروردین 1403")

    def test_invalid(self):
        with self.assertRaises(ValueError):
            jalali_to_gregorian(1404, 12, 30)
        with self.assertRaises(ValueError):
            gregorian_to_jalali(2026, 2, 30)
        with self.assertRaises(ValueError):
            format_jalali(1405, 10, 99)
        with self.assertRaises(ValueError):
            format_jalali(1405, 10, 0)
        # Outside the arithmetic calendar's range: fail, don't guess.
        with self.assertRaises(ValueError):
            jalali_to_gregorian(4000, 1, 1)
        with self.assertRaises(ValueError):
            is_jalali_leap(99999)


class TestNumbers(unittest.TestCase):
    def test_words(self):
        self.assertEqual(number_to_persian_words(0), "صفر")
        self.assertEqual(number_to_persian_words(7), "هفت")
        self.assertEqual(number_to_persian_words(21), "بیست و یک")
        self.assertEqual(number_to_persian_words(100), "یکصد")
        self.assertEqual(number_to_persian_words(1000), "هزار")
        self.assertEqual(
            number_to_persian_words(1234567),
            "یک میلیون و دویست و سی و چهار هزار و پانصد و شصت و هفت",
        )
        self.assertEqual(number_to_persian_words(-5), "منفی پنج")

    def test_parse(self):
        self.assertEqual(parse_number("۱,۵۰۰,۰۰۰ تومان"), 1500000)
        self.assertEqual(parse_number("١٢٣"), 123)
        self.assertEqual(parse_number("42"), 42)
        self.assertEqual(parse_number("+42"), 42)
        with self.assertRaises(ValueError):
            parse_number("abc")

    def test_money(self):
        self.assertEqual(format_money(1500000), "1,500,000 تومان")
        self.assertEqual(format_money(1500000, persian_digits=True), "۱,۵۰۰,۰۰۰ تومان")
        self.assertEqual(toman_to_rial(1500), 15000)
        self.assertEqual(rial_to_toman(15000), 1500)
        self.assertEqual(rial_to_toman(-15), -1)  # truncates toward zero


class TestValidators(unittest.TestCase):
    def test_national_code(self):
        self.assertTrue(is_valid_national_code("0012345679"))
        self.assertFalse(is_valid_national_code("0012345678"))
        self.assertFalse(is_valid_national_code("1111111111"))
        self.assertFalse(is_valid_national_code("123"))
        # Right digits plus junk is still not a national code.
        self.assertFalse(is_valid_national_code("0012345679abc"))

    def test_mobile(self):
        self.assertEqual(normalize_mobile("+98 912 345 6789"), "09123456789")
        self.assertEqual(normalize_mobile("00989123456789"), "09123456789")
        self.assertEqual(normalize_mobile("۰۹۱۲۳۴۵۶۷۸۹"), "09123456789")
        self.assertTrue(is_valid_mobile("09123456789"))
        self.assertFalse(is_valid_mobile("08123456789"))
        self.assertIsNone(normalize_mobile("12345"))
        self.assertEqual(normalize_mobile("+98 0912 345 6789"), "09123456789")
        self.assertIsNone(normalize_mobile("call 09123456789 now"))

    def test_postal_code(self):
        self.assertTrue(is_valid_postal_code("1234567890"))
        self.assertFalse(is_valid_postal_code("0123456789"))
        self.assertFalse(is_valid_postal_code("12345"))
        self.assertFalse(is_valid_postal_code("1234567890x"))


class TestBanking(unittest.TestCase):
    def test_card_validation(self):
        # Constructed with a valid Luhn check digit for BIN 603799 (Melli).
        self.assertTrue(validate_card_number("6037991234567893"))
        self.assertTrue(validate_card_number("6037 9912 3456 7893"))
        self.assertTrue(validate_card_number("۶۰۳۷۹۹۱۲۳۴۵۶۷۸۹۳"))
        self.assertTrue(is_valid_card("6104331234567890"))
        # One mistyped digit breaks the checksum.
        self.assertFalse(validate_card_number("6037991234567890"))
        self.assertFalse(validate_card_number("603799123456789"))
        self.assertFalse(validate_card_number("1111111111111111"))
        self.assertFalse(validate_card_number(""))
        self.assertFalse(validate_card_number("6037991234567893abc"))

    def test_bank_from_card(self):
        self.assertEqual(bank_from_card("6037991234567893"), "بانک ملی ایران")
        self.assertEqual(bank_from_card("6104331234567890"), "بانک ملت")
        self.assertEqual(bank_from_card("621986"), "بانک سامان")
        self.assertIsNone(bank_from_card("9999991234567890"))
        self.assertIsNone(bank_from_card("6037"))
        self.assertIsNone(bank_from_card("xx603799"))

    def test_format_card(self):
        self.assertEqual(format_card("6037991234567893"), "6037 9912 3456 7893")
        with self.assertRaises(ValueError):
            format_card("abc6037991234567893")

    def test_iban_validation(self):
        # Constructed with correct mod-97 check digits; 017 = Melli.
        self.assertTrue(validate_iban("IR270171234567890123456789"))
        self.assertTrue(validate_iban("ir27 0171 2345 6789 0123 4567 89"))
        self.assertTrue(is_valid_iban("IR430120000000000000000001"))
        self.assertFalse(validate_iban("IR270171234567890123456780"))
        self.assertFalse(validate_iban("IR27017123456789012345678"))
        self.assertFalse(validate_iban("DE270171234567890123456789"))

    def test_bank_from_iban(self):
        self.assertEqual(
            bank_from_iban("IR270171234567890123456789"), "بانک ملی ایران"
        )
        self.assertEqual(bank_from_iban("IR430120000000000000000001"), "بانک ملت")
        self.assertIsNone(bank_from_iban("IR000990000000000000000000"))
        self.assertIsNone(bank_from_iban("not-an-iban"))


class TestText(unittest.TestCase):
    def test_digits(self):
        self.assertEqual(to_persian_digits("1405"), "۱۴۰۵")
        self.assertEqual(to_english_digits("۱۴۰۵"), "1405")
        self.assertEqual(to_english_digits("١٤٠٥"), "1405")

    def test_normalize(self):
        self.assertEqual(normalize_persian("مي‌خواهم كتاب"), "می‌خواهم کتاب")
        self.assertEqual(normalize_persian("سلامـــ"), "سلام")
        self.assertEqual(normalize_persian("  متن   با  فاصله "), "متن با فاصله")
        self.assertEqual(normalize_persian("مؤسسه"), "مؤسسه")  # ؤ is Persian
        self.assertEqual(normalize_persian("موسى"), "موسی")
        self.assertEqual(normalize_persian("می‌‌خواهم"), "می‌خواهم")
        self.assertEqual(normalize_persian("سلام\u00a0دنیا"), "سلام دنیا")


if __name__ == "__main__":
    unittest.main()
