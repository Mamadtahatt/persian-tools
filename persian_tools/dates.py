"""Jalali (Persian) calendar conversion, with no external dependencies.

The conversion uses the arithmetic Jalali calendar algorithm based on
33-year leap cycles (the same approach as the well-known jalaali
algorithm), which is accurate for Jalali years roughly -61 to 3177.
"""

from __future__ import annotations

import datetime as _dt
from typing import Tuple

PERSIAN_MONTHS = [
    "فروردین", "اردیبهشت", "خرداد", "تیر", "مرداد", "شهریور",
    "مهر", "آبان", "آذر", "دی", "بهمن", "اسفند",
]

# Break points of the 33-year leap cycles in the Jalali calendar.
_BREAKS = [
    -61, 9, 38, 199, 426, 686, 756, 818, 1111, 1181, 1210,
    1635, 2060, 2097, 2192, 2262, 2324, 2394, 2456, 3178,
]


def _div(a: int, b: int) -> int:
    # Integer division truncating toward zero, as the algorithm expects.
    q = abs(a) // abs(b)
    return q if (a < 0) == (b < 0) else -q


def _mod(a: int, b: int) -> int:
    return a - _div(a, b) * b


def _jal_cal(jy: int) -> Tuple[int, int, int]:
    """Return (leap, gregorian_year, march_day_of_farvardin_1) for a Jalali year.

    ``leap`` is 0 when ``jy`` itself is a leap year.
    """
    if not -61 <= jy <= 3177:
        raise ValueError("Jalali year must be between -61 and 3177")
    breaks = _BREAKS
    bl = len(breaks)
    gy = jy + 621
    leap_j = -14
    jp = breaks[0]
    jump = 0
    for i in range(1, bl):
        jm = breaks[i]
        jump = jm - jp
        if jy < jm:
            break
        leap_j += _div(jump, 33) * 8 + _div(_mod(jump, 33), 4)
        jp = jm
    n = jy - jp
    leap_j += _div(n, 33) * 8 + _div(_mod(n, 33) + 3, 4)
    if _mod(jump, 33) == 4 and jump - n == 4:
        leap_j += 1
    leap_g = _div(gy, 4) - _div((_div(gy, 100) + 1) * 3, 4) - 150
    march = 20 + leap_j - leap_g
    if jump - n < 6:
        n = n - jump + _div(jump + 4, 33) * 33
    leap = _mod(_mod(n + 1, 33) - 1, 4)
    if leap == -1:
        leap = 4
    return leap, gy, march


def is_jalali_leap(year: int) -> bool:
    """Return True if the Jalali year is a leap year (Esfand has 30 days)."""
    return _jal_cal(year)[0] == 0


def jalali_month_days(year: int, month: int) -> int:
    """Return the number of days in a Jalali month."""
    if not 1 <= month <= 12:
        raise ValueError("month must be between 1 and 12")
    if month <= 6:
        return 31
    if month <= 11:
        return 30
    return 30 if is_jalali_leap(year) else 29


def _gregorian_to_jdn(gy: int, gm: int, gd: int) -> int:
    d = (
        _div((gy + _div(gm - 8, 6) + 100100) * 1461, 4)
        + _div(153 * _mod(gm + 9, 12) + 2, 5)
        + gd
        - 34840408
    )
    d = d - _div(_div(gy + 100100 + _div(gm - 8, 6), 100) * 3, 4) + 752
    return d


def _jdn_to_gregorian(jdn: int) -> Tuple[int, int, int]:
    j = 4 * jdn + 139361631
    j = j + _div(_div(4 * jdn + 183187720, 146097) * 3, 4) * 4 - 3908
    i = _div(_mod(j, 1461), 4) * 5 + 308
    gd = _div(_mod(i, 153), 5) + 1
    gm = _mod(_div(i, 153), 12) + 1
    gy = _div(j, 1461) - 100100 + _div(8 - gm, 6)
    return gy, gm, gd


def _jalali_to_jdn(jy: int, jm: int, jd: int) -> int:
    _, gy, march = _jal_cal(jy)
    return (
        _gregorian_to_jdn(gy, 3, march)
        + (jm - 1) * 31
        - _div(jm, 7) * (jm - 7)
        + jd
        - 1
    )


def _jdn_to_jalali(jdn: int) -> Tuple[int, int, int]:
    gy = _jdn_to_gregorian(jdn)[0]
    jy = gy - 621
    leap, _, march = _jal_cal(jy)
    jdn1f = _gregorian_to_jdn(gy, 3, march)
    k = jdn - jdn1f
    if k >= 0:
        if k <= 185:
            return jy, 1 + _div(k, 31), _mod(k, 31) + 1
        k -= 186
    else:
        jy -= 1
        k += 179
        if leap == 1:
            k += 1
    return jy, 7 + _div(k, 30), _mod(k, 30) + 1


def gregorian_to_jalali(gy: int, gm: int, gd: int) -> Tuple[int, int, int]:
    """Convert a Gregorian date to Jalali, returned as (year, month, day).

    >>> gregorian_to_jalali(2026, 12, 24)
    (1405, 10, 3)
    """
    # Validate through datetime so impossible dates raise a clear error.
    _dt.date(gy, gm, gd)
    return _jdn_to_jalali(_gregorian_to_jdn(gy, gm, gd))


def jalali_to_gregorian(jy: int, jm: int, jd: int) -> Tuple[int, int, int]:
    """Convert a Jalali date to Gregorian, returned as (year, month, day).

    >>> jalali_to_gregorian(1403, 1, 1)
    (2024, 3, 20)
    """
    if not 1 <= jm <= 12:
        raise ValueError("month must be between 1 and 12")
    if not 1 <= jd <= jalali_month_days(jy, jm):
        raise ValueError("day is out of range for this Jalali month")
    return _jdn_to_gregorian(_jalali_to_jdn(jy, jm, jd))


def today_jalali() -> Tuple[int, int, int]:
    """Return today's Jalali date as (year, month, day)."""
    today = _dt.date.today()
    return gregorian_to_jalali(today.year, today.month, today.day)


def format_jalali(jy: int, jm: int, jd: int, persian_digits: bool = False) -> str:
    """Format a Jalali date like ``۳ دی ۱۴۰۵`` (or ``3 Dey 1405`` digits).

    >>> format_jalali(1405, 10, 3, persian_digits=True)
    '۳ دی ۱۴۰۵'
    """
    if not 1 <= jm <= 12:
        raise ValueError("month must be between 1 and 12")
    if not 1 <= jd <= jalali_month_days(jy, jm):
        raise ValueError("day is out of range for this Jalali month")
    text = f"{jd} {PERSIAN_MONTHS[jm - 1]} {jy}"
    if persian_digits:
        from .text import to_persian_digits

        text = to_persian_digits(text)
    return text
