"""Quick tour of Persian Tools. Run: python examples/demo.py"""

import os
import sys

# Allow running from a fresh clone without installing the package first.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from persian_tools import (
    format_jalali,
    format_money,
    gregorian_to_jalali,
    is_valid_national_code,
    normalize_mobile,
    normalize_persian,
    number_to_persian_words,
    parse_number,
    today_jalali,
)

print("Today (Jalali):", format_jalali(*today_jalali(), persian_digits=True))
print("2026-12-24 is:", gregorian_to_jalali(2026, 12, 24))
print("1,234,567 in words:", number_to_persian_words(1234567))
print("Parsed:", parse_number("۱,۵۰۰,۰۰۰ تومان"))
print("Money:", format_money(1500000, persian_digits=True))
print("National code valid:", is_valid_national_code("0012345679"))
print("Mobile:", normalize_mobile("+98 912 345 6789"))
print("Normalized:", normalize_persian("مي‌خواهم كتاب"))
