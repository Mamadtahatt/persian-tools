"""Persian number words, digit parsing and money formatting."""

from __future__ import annotations

import re
from typing import Union

from .text import to_english_digits, to_persian_digits

_ONES = [
    "", "یک", "دو", "سه", "چهار", "پنج", "شش", "هفت", "هشت", "نه",
    "ده", "یازده", "دوازده", "سیزده", "چهارده", "پانزده", "شانزده",
    "هفده", "هجده", "نوزده",
]
_TENS = ["", "", "بیست", "سی", "چهل", "پنجاه", "شصت", "هفتاد", "هشتاد", "نود"]
_HUNDREDS = [
    "", "یکصد", "دویست", "سیصد", "چهارصد", "پانصد",
    "ششصد", "هفتصد", "هشتصد", "نهصد",
]
_SCALES = ["", "هزار", "میلیون", "میلیارد", "تریلیون", "کوادریلیون"]


def _three_digits(n: int) -> str:
    parts = []
    hundreds, rest = divmod(n, 100)
    if hundreds:
        parts.append(_HUNDREDS[hundreds])
    if rest:
        if rest < 20:
            parts.append(_ONES[rest])
        else:
            tens, ones = divmod(rest, 10)
            parts.append(_TENS[tens])
            if ones:
                parts.append(_ONES[ones])
    return " و ".join(parts)


def number_to_persian_words(number: int) -> str:
    """Spell an integer out in Persian words.

    >>> number_to_persian_words(1234567)
    'یک میلیون و دویست و سی و چهار هزار و پانصد و شصت و هفت'
    >>> number_to_persian_words(0)
    'صفر'
    """
    if not isinstance(number, int) or isinstance(number, bool):
        raise TypeError("number must be an int")
    if number == 0:
        return "صفر"
    if number < 0:
        return "منفی " + number_to_persian_words(-number)
    groups = []
    scale = 0
    while number:
        number, group = divmod(number, 1000)
        if group:
            if scale >= len(_SCALES):
                raise ValueError("number is too large to spell out")
            # 1000 is «هزار», not «یک هزار», in natural Persian.
            if group == 1 and scale == 1:
                words = _SCALES[scale]
            else:
                words = _three_digits(group)
                if _SCALES[scale]:
                    words = f"{words} {_SCALES[scale]}"
            groups.append(words)
        scale += 1
    return " و ".join(reversed(groups))


def parse_number(text: Union[str, int, float]) -> int:
    """Parse a number written with Persian, Arabic or Latin digits.

    Thousands separators (``,`` and ``٬``), spaces and a trailing
    تومان/ریال are ignored.

    >>> parse_number("۱,۵۰۰,۰۰۰ تومان")
    1500000
    """
    if isinstance(text, (int, float)) and not isinstance(text, bool):
        return int(text)
    cleaned = to_english_digits(str(text))
    cleaned = cleaned.replace("تومان", "").replace("ریال", "")
    cleaned = re.sub(r"[,٬\s_]", "", cleaned).strip()
    if not re.fullmatch(r"[+-]?\d+", cleaned):
        raise ValueError(f"cannot parse a number from {text!r}")
    return int(cleaned)


def format_money(amount: Union[int, float], unit: str = "تومان",
                 persian_digits: bool = False) -> str:
    """Format an amount with thousands separators and a currency unit.

    >>> format_money(1500000)
    '1,500,000 تومان'
    >>> format_money(1500000, persian_digits=True)
    '۱,۵۰۰,۰۰۰ تومان'
    """
    value = int(amount)
    text = f"{value:,} {unit}".strip()
    return to_persian_digits(text) if persian_digits else text


def toman_to_rial(toman: Union[int, float]) -> int:
    """Convert تومان to ریال (1 تومان = 10 ریال)."""
    return int(toman) * 10


def rial_to_toman(rial: Union[int, float]) -> int:
    """Convert ریال to تومان (1 تومان = 10 ریال), truncating toward zero.

    >>> rial_to_toman(15005)
    1500
    >>> rial_to_toman(-15)
    -1
    """
    value = int(rial)
    return value // 10 if value >= 0 else -(-value // 10)
