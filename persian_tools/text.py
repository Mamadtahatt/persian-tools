"""Persian text normalization and digit conversion."""

from __future__ import annotations

import re
import unicodedata

_PERSIAN_DIGITS = "۰۱۲۳۴۵۶۷۸۹"
_ARABIC_DIGITS = "٠١٢٣٤٥٦٧٨٩"
_TO_FA = str.maketrans("0123456789", _PERSIAN_DIGITS)
_TO_EN = str.maketrans(_PERSIAN_DIGITS + _ARABIC_DIGITS, "0123456789" * 2)

# Arabic-script letters that Persian text should use the Persian forms of.
_LETTER_MAP = {
    "ي": "ی",  # Arabic yeh -> Persian yeh
    "ك": "ک",  # Arabic kaf -> Persian kaf
    "ة": "ه",  # teh marbuta -> heh
    "ى": "ی",  # alef maksura -> Persian yeh (موسى -> موسی)
    # ؤ is kept: it is standard Persian spelling (مؤسسه، مؤمن).
    "إ": "ا",
    "أ": "ا",
    "ٱ": "ا",
    "ۀ": "هٔ",
}
_TATWEEL = "ـ"
# Arabic diacritics (harakat) that are normally dropped in Persian text.
_DIACRITICS = re.compile(r"[ً-ٰٟ]")


def to_persian_digits(text: str) -> str:
    """Convert Latin digits in text to Persian digits.

    >>> to_persian_digits("سال 1405")
    'سال ۱۴۰۵'
    """
    return str(text).translate(_TO_FA)


def to_english_digits(text: str) -> str:
    """Convert Persian and Arabic digits in text to Latin digits.

    >>> to_english_digits("۱۴۰۵")
    '1405'
    """
    return str(text).translate(_TO_EN)


def normalize_persian(text: str, remove_diacritics: bool = True) -> str:
    """Normalize Arabic-script text to standard Persian form.

    Converts Arabic ي/ك and friends to Persian ی/ک, removes tatweel,
    optionally strips diacritics, fixes spacing around ZWNJ and collapses
    repeated whitespace.

    >>> normalize_persian("مي‌خواهم كتاب")
    'می‌خواهم کتاب'
    """
    if text is None:
        return ""
    result = unicodedata.normalize("NFC", str(text))
    for src, dst in _LETTER_MAP.items():
        result = result.replace(src, dst)
    result = result.replace(_TATWEEL, "")
    if remove_diacritics:
        result = _DIACRITICS.sub("", result)
    result = result.replace("\u00a0", " ")  # non-breaking space
    # Keep a single ZWNJ where present and drop spaces hugging it, so
    # "می‌ خواهم", "می ‌خواهم" and a doubled ZWNJ all become "می‌خواهم".
    # Only spaces/tabs are eaten, never newlines.
    result = re.sub(r"[ \t]*‌+[ \t]*", "‌", result)
    result = re.sub(r"[ \t]+", " ", result)
    return result.strip()
