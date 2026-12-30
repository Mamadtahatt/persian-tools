"""Validation and normalization for Iranian identifiers."""

from __future__ import annotations

import re
from typing import Optional

from .text import to_english_digits


def _digits_only(value: str, extra: str = "") -> Optional[str]:
    """Digits of ``value``, or None if it holds anything but digits,
    spaces, dashes and the characters in ``extra``.

    Strict on purpose: "0012345679abc" is not a national code, even
    though its digits pass the checksum.
    """
    text = to_english_digits(str(value)).strip()
    if not re.fullmatch(r"[0-9 \-" + re.escape(extra) + r"]*", text):
        return None
    return re.sub(r"\D", "", text)


def is_valid_national_code(code: str) -> bool:
    """Validate an Iranian national code (کد ملی) with its checksum.

    >>> is_valid_national_code("0012345679")
    True
    >>> is_valid_national_code("1111111111")
    False
    """
    digits = _digits_only(code)
    if digits is None or len(digits) != 10:
        return False
    # Codes of one repeated digit pass the checksum but are not issued.
    if len(set(digits)) == 1:
        return False
    total = sum(int(digits[i]) * (10 - i) for i in range(9))
    remainder = total % 11
    check = int(digits[9])
    if remainder < 2:
        return check == remainder
    return check == 11 - remainder


def normalize_mobile(number: str) -> Optional[str]:
    """Normalize an Iranian mobile number to ``09xxxxxxxxx`` form.

    Accepts +98, 0098, 98 and 0 prefixes, Persian digits and separators.
    Returns None when the number is not a valid Iranian mobile.

    >>> normalize_mobile("+98 912 345 6789")
    '09123456789'
    """
    digits = _digits_only(number, extra="+()")
    if digits is None:
        return None
    if digits.startswith("0098"):
        digits = digits[4:]
    elif digits.startswith("98") and len(digits) in (12, 13):
        # 13 digits is the common "+98 0912 ..." spelling, trunk 0 kept.
        digits = digits[2:]
    if len(digits) == 10 and digits.startswith("9"):
        digits = "0" + digits
    if re.fullmatch(r"09\d{9}", digits):
        return digits
    return None


def is_valid_mobile(number: str) -> bool:
    """Return True if the value is a valid Iranian mobile number."""
    return normalize_mobile(number) is not None


def is_valid_postal_code(code: str) -> bool:
    """Validate an Iranian postal code (کد پستی): 10 digits, no zero start.

    >>> is_valid_postal_code("1234567890")
    True
    """
    digits = _digits_only(code)
    return digits is not None and bool(re.fullmatch(r"[1-9]\d{9}", digits))
