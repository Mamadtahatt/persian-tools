"""Iranian bank cards and IBANs (شماره کارت و شبا).

Validate 16-digit Iranian bank card numbers with the Luhn checksum,
identify the issuing bank from the first six digits (BIN), and validate
Iranian IBANs (شبا) while identifying the bank from the embedded bank
code.
"""

from __future__ import annotations

import re
from typing import Optional

from .text import to_english_digits

# Card BIN (first six digits) -> bank name in Persian. Some banks were
# merged into Bank Sepah in 2020 (Ansar, Mehr Eghtesad, ...); their old
# BINs are still in circulation, so they keep their original names here.
CARD_BINS = {
    "603799": "بانک ملی ایران",
    "589210": "بانک سپه",
    "627648": "بانک توسعه صادرات ایران",
    "627961": "بانک صنعت و معدن",
    "603770": "بانک کشاورزی",
    "628023": "بانک مسکن",
    "627760": "پست بانک ایران",
    "502908": "بانک توسعه تعاون",
    "627412": "بانک اقتصاد نوین",
    "622106": "بانک پارسیان",
    "502229": "بانک پاسارگاد",
    "627488": "بانک کارآفرین",
    "502910": "بانک کارآفرین",
    "621986": "بانک سامان",
    "639346": "بانک سینا",
    "639607": "بانک سرمایه",
    "502806": "بانک شهر",
    "502938": "بانک دی",
    "603769": "بانک صادرات ایران",
    "610433": "بانک ملت",
    "627353": "بانک تجارت",
    "589463": "بانک رفاه کارگران",
    "627381": "بانک انصار",
    "639370": "بانک مهر اقتصاد",
    "628157": "مؤسسه اعتباری توسعه",
    "505416": "بانک گردشگری",
    "505785": "بانک ایران زمین",
    "636214": "بانک آینده",
    "606373": "بانک قرض‌الحسنه مهر ایران",
    "504172": "بانک قرض‌الحسنه رسالت",
    "606256": "مؤسسه اعتباری ملل",
    "639599": "بانک قوامین",
}

# IBAN bank code (the three digits after IR + two check digits) -> bank.
IBAN_BANK_CODES = {
    "010": "بانک مرکزی جمهوری اسلامی ایران",
    "011": "بانک صنعت و معدن",
    "012": "بانک ملت",
    "013": "بانک رفاه کارگران",
    "014": "بانک مسکن",
    "015": "بانک سپه",
    "016": "بانک کشاورزی",
    "017": "بانک ملی ایران",
    "018": "بانک تجارت",
    "019": "بانک صادرات ایران",
    "020": "بانک توسعه صادرات ایران",
    "021": "پست بانک ایران",
    "022": "بانک توسعه تعاون",
    "051": "مؤسسه اعتباری توسعه",
    "053": "بانک کارآفرین",
    "054": "بانک پارسیان",
    "055": "بانک اقتصاد نوین",
    "056": "بانک سامان",
    "057": "بانک پاسارگاد",
    "058": "بانک سرمایه",
    "059": "بانک سینا",
    "060": "بانک مهر اقتصاد",
    "061": "بانک شهر",
    "062": "بانک آینده",
    "063": "بانک انصار",
    "064": "بانک گردشگری",
    "065": "بانک حکمت ایرانیان",
    "066": "بانک دی",
    "069": "بانک ایران زمین",
    "070": "بانک قرض‌الحسنه رسالت",
    "073": "بانک قوامین",
    "075": "مؤسسه اعتباری ملل",
    "078": "بانک خاورمیانه",
    "079": "بانک نور",
    "080": "مؤسسه اعتباری کوثر",
    "090": "بانک قرض‌الحسنه مهر ایران",
}


def _card_digits(card: str) -> Optional[str]:
    """Digits of a card number, or None if it holds anything but digits,
    spaces and dashes (Persian digits accepted). Strict on purpose:
    "6037991234567893abc" is not a card number."""
    text = to_english_digits(str(card)).strip()
    if not re.fullmatch(r"[0-9 \-]*", text):
        return None
    return re.sub(r"\D", "", text)


def validate_card_number(card: str) -> bool:
    """Validate an Iranian bank card number (شماره کارت) via Luhn.

    Accepts spaces, dashes and Persian digits. Returns False for wrong
    length or a failed checksum, which is how mistyped cards are caught.

    >>> validate_card_number("6037 9912 3456 7893")
    True
    >>> validate_card_number("6037991234567890")
    False
    """
    digits = _card_digits(card)
    if digits is None or len(digits) != 16:
        return False
    # A card of one repeated digit is never issued.
    if len(set(digits)) == 1:
        return False
    total = 0
    # Luhn: double every second digit counting from the right.
    for index, char in enumerate(reversed(digits)):
        number = int(char)
        if index % 2 == 1:
            number *= 2
            if number > 9:
                number -= 9
        total += number
    return total % 10 == 0


# Alias matching the is_valid_* naming of the other validators.
is_valid_card = validate_card_number


def bank_from_card(card: str) -> Optional[str]:
    """Return the issuing bank's Persian name from a card's first 6 digits.

    Returns None when the BIN is unknown or the input is too short.
    Works even if the rest of the card number is mistyped.

    >>> bank_from_card("6037991234567893")
    'بانک ملی ایران'
    >>> bank_from_card("6104331234567890")
    'بانک ملت'
    """
    digits = _card_digits(card)
    if digits is None or len(digits) < 6:
        return None
    return CARD_BINS.get(digits[:6])


def format_card(card: str) -> str:
    """Group a card number as 4-4-4-4 for display.

    >>> format_card("6037991234567893")
    '6037 9912 3456 7893'
    """
    digits = _card_digits(card)
    if digits is None:
        raise ValueError(f"not a card number: {card!r}")
    return " ".join(digits[i : i + 4] for i in range(0, len(digits), 4))


def _normalize_iban(iban: str) -> str:
    """Uppercase an IBAN and drop spaces/dashes, accepting Persian digits."""
    text = to_english_digits(str(iban)).upper()
    return re.sub(r"[\s\-]", "", text)


def validate_iban(iban: str) -> bool:
    """Validate an Iranian IBAN (شماره شبا): IR + 24 digits, mod-97 == 1.

    >>> validate_iban("IR270171234567890123456789")
    True
    >>> validate_iban("IR270171234567890123456780")
    False
    """
    normalized = _normalize_iban(iban)
    if not re.fullmatch(r"IR\d{24}", normalized):
        return False
    # Standard IBAN check: move the first four characters to the end,
    # turn letters into numbers (A=10 ... Z=35) and require mod 97 == 1.
    rearranged = normalized[4:] + normalized[:4]
    numeric = "".join(
        str(ord(char) - 55) if char.isalpha() else char for char in rearranged
    )
    return int(numeric) % 97 == 1


# Alias matching the is_valid_* naming of the other validators.
is_valid_iban = validate_iban


def bank_from_iban(iban: str) -> Optional[str]:
    """Return the bank's Persian name from an Iranian IBAN (شبا).

    The bank code is the three digits right after IR and the two check
    digits. Returns None for a malformed IBAN or an unknown bank code;
    use validate_iban() to also verify the checksum.

    >>> bank_from_iban("IR270171234567890123456789")
    'بانک ملی ایران'
    >>> bank_from_iban("IR430120000000000000000001")
    'بانک ملت'
    """
    normalized = _normalize_iban(iban)
    if not re.fullmatch(r"IR\d{24}", normalized):
        return None
    return IBAN_BANK_CODES.get(normalized[4:7])
