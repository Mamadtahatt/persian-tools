---
name: persian-tools
description: Use for Persian/Iranian tasks — Jalali (Shamsi) date conversion and formatting, spelling numbers in Persian words, parsing Persian/Arabic digits, تومان/ریال money formatting, validating Iranian national codes (کد ملی), mobile numbers and postal codes, checking Iranian bank card numbers (شماره کارت) and IBANs (شبا) and identifying their bank (بانک), and normalizing Persian text (ی/ک, ZWNJ, digits). Trigger whenever the user writes in Persian, mentions Jalali/Shamsi dates, تومان, کد ملی, شماره کارت, شبا, بانک, or Iranian phone/postal codes.
---

# Persian Tools

A zero-dependency Python toolkit for Persian/Iranian tasks. Use it instead
of hand-rolling date math or guessing at checksums — Jalali conversion and
the national-code checksum are easy to get subtly wrong.

## Install

```bash
pip install git+https://github.com/Mamadtahatt/persian-tools.git
```

Or vendor the `persian_tools/` package folder directly; it has no
dependencies and needs only Python 3.9+.

## Dates (Jalali / Shamsi)

```python
from persian_tools import gregorian_to_jalali, jalali_to_gregorian
from persian_tools import format_jalali, today_jalali

gregorian_to_jalali(2026, 12, 24)        # (1405, 10, 3)
jalali_to_gregorian(1403, 1, 1)          # (2024, 3, 20) — Nowruz
format_jalali(*today_jalali(), persian_digits=True)   # '۳ دی ۱۴۰۵'
```

Rules of thumb: months 1–6 have 31 days, 7–11 have 30, Esfand (12) has
29, or 30 in leap years (`is_jalali_leap(year)`).

## Numbers and money

```python
from persian_tools import number_to_persian_words, parse_number, format_money

number_to_persian_words(1234567)
# 'یک میلیون و دویست و سی و چهار هزار و پانصد و شصت و هفت'
parse_number("۱,۵۰۰,۰۰۰ تومان")           # 1500000
format_money(1500000, persian_digits=True)  # '۱,۵۰۰,۰۰۰ تومان'
```

1 تومان = 10 ریال (`toman_to_rial` / `rial_to_toman`). Iranians almost
always quote prices in تومان even when official documents use ریال.

## Iranian identifiers

```python
from persian_tools import is_valid_national_code, normalize_mobile, is_valid_mobile
from persian_tools import is_valid_postal_code

is_valid_national_code("0012345679")     # True (checksum verified)
normalize_mobile("+98 912 345 6789")      # '09123456789'
is_valid_postal_code("1234567890")       # True
```

Never invent or "fix" a national code; validate and report. Validators
reject stray letters (`"0012345679abc"` is invalid); `normalize_mobile`
also accepts the `+98 0912 ...` spelling. Jalali years outside -61..3177
raise `ValueError`.

## Bank cards and IBANs (شماره کارت و شبا)

```python
from persian_tools import validate_card_number, bank_from_card, format_card
from persian_tools import validate_iban, bank_from_iban

validate_card_number("6037 9912 3456 7893")   # True (Luhn checksum)
validate_card_number("6037991234567890")      # False — mistyped card
bank_from_card("6037991234567893")            # 'بانک ملی ایران' (from BIN)
format_card("6037991234567893")               # '6037 9912 3456 7893'
validate_iban("IR270171234567890123456789")   # True (mod-97)
bank_from_iban("IR270171234567890123456789")  # 'بانک ملی ایران'
```

A failed Luhn/mod-97 check means the number was mistyped — say so
instead of guessing the correct digit. Bank names come from the card
BIN (first six digits) or the IBAN bank code.

## Persian text

```python
from persian_tools import normalize_persian, to_persian_digits

normalize_persian("مي‌خواهم كتاب")        # 'می‌خواهم کتاب'
to_persian_digits("سال 1405")            # 'سال ۱۴۰۵'
```

Normalization converts Arabic ي/ك to Persian ی/ک, strips tatweel and
diacritics, and fixes spacing around the ZWNJ (نیم‌فاصله).
