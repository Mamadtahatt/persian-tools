"""Persian Tools: Jalali dates, Persian numbers, Iranian validators and banking.

Zero-dependency helpers for Persian/Iranian tasks, built for AI agents
and the humans who work with them.

>>> from persian_tools import gregorian_to_jalali, format_jalali
>>> format_jalali(*gregorian_to_jalali(2026, 12, 24), persian_digits=True)
'۳ دی ۱۴۰۵'
"""

from .banking import (
    CARD_BINS,
    IBAN_BANK_CODES,
    bank_from_card,
    bank_from_iban,
    format_card,
    is_valid_card,
    is_valid_iban,
    validate_card_number,
    validate_iban,
)
from .dates import (
    PERSIAN_MONTHS,
    format_jalali,
    gregorian_to_jalali,
    is_jalali_leap,
    jalali_month_days,
    jalali_to_gregorian,
    today_jalali,
)
from .numbers import (
    format_money,
    number_to_persian_words,
    parse_number,
    rial_to_toman,
    toman_to_rial,
)
from .text import normalize_persian, to_english_digits, to_persian_digits
from .validators import (
    is_valid_mobile,
    is_valid_national_code,
    is_valid_postal_code,
    normalize_mobile,
)

__version__ = "0.2.0"

__all__ = [
    "CARD_BINS",
    "IBAN_BANK_CODES",
    "PERSIAN_MONTHS",
    "bank_from_card",
    "bank_from_iban",
    "format_card",
    "format_jalali",
    "format_money",
    "gregorian_to_jalali",
    "is_jalali_leap",
    "is_valid_card",
    "is_valid_iban",
    "is_valid_mobile",
    "is_valid_national_code",
    "is_valid_postal_code",
    "jalali_month_days",
    "jalali_to_gregorian",
    "normalize_mobile",
    "normalize_persian",
    "number_to_persian_words",
    "parse_number",
    "rial_to_toman",
    "today_jalali",
    "to_english_digits",
    "to_persian_digits",
    "toman_to_rial",
    "validate_card_number",
    "validate_iban",
]
