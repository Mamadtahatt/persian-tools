# Persian Tools 🇮🇷

**Jalali dates, Persian number words, تومان/ریال money, Iranian validators and bank card/IBAN tools — a zero-dependency Python toolkit and Agent Skill.**

AI agents are great at many things, but they routinely fumble Jalali
(Shamsi) date math, spell Persian numbers wrong, and guess at national-code
checksums. Persian Tools gives them — and you — small, correct, tested
functions for the Persian/Iranian tasks that come up every day.

## Install

```bash
pip install git+https://github.com/Mamadtahatt/persian-tools.git
```

Python 3.9+, no dependencies.

## Features

| Area | Functions |
| --- | --- |
| 📅 Jalali calendar | `gregorian_to_jalali`, `jalali_to_gregorian`, `today_jalali`, `format_jalali`, `is_jalali_leap`, `jalali_month_days` |
| 🔢 Number words | `number_to_persian_words`, `parse_number` |
| 💰 Money | `format_money`, `toman_to_rial`, `rial_to_toman` |
| 🪪 Validators | `is_valid_national_code`, `normalize_mobile`, `is_valid_mobile`, `is_valid_postal_code` |
| 💳 Banking | `validate_card_number` (`is_valid_card`), `bank_from_card`, `format_card`, `validate_iban` (`is_valid_iban`), `bank_from_iban` |
| ✍️ Text | `normalize_persian`, `to_persian_digits`, `to_english_digits` |

## Quick start

```python
from persian_tools import (
    gregorian_to_jalali, format_jalali,
    number_to_persian_words, parse_number, format_money,
    is_valid_national_code, normalize_mobile, normalize_persian,
    validate_card_number, bank_from_card, validate_iban, bank_from_iban,
)

gregorian_to_jalali(2026, 12, 24)                 # (1405, 10, 3)
format_jalali(1405, 10, 3, persian_digits=True)   # '۳ دی ۱۴۰۵'

number_to_persian_words(1234567)
# 'یک میلیون و دویست و سی و چهار هزار و پانصد و شصت و هفت'

parse_number("۱,۵۰۰,۰۰۰ تومان")                    # 1500000
format_money(1500000, persian_digits=True)        # '۱,۵۰۰,۰۰۰ تومان'

is_valid_national_code("0012345679")              # True
normalize_mobile("+98 912 345 6789")              # '09123456789'
normalize_persian("مي‌خواهم كتاب")                 # 'می‌خواهم کتاب'

validate_card_number("6037 9912 3456 7893")       # True (Luhn)
validate_card_number("6037991234567890")          # False — mistyped
bank_from_card("6037991234567893")                # 'بانک ملی ایران'
validate_iban("IR270171234567890123456789")       # True (mod-97)
bank_from_iban("IR270171234567890123456789")      # 'بانک ملی ایران'
```

Validators are strict about characters: spaces, dashes and Persian
digits are fine, but `"0012345679abc"` is not a national code even
though its digits pass the checksum. Jalali conversion covers years
-61 to 3177 and raises `ValueError` outside that range instead of
guessing.

## Use it as an Agent Skill

This repo ships a [`SKILL.md`](SKILL.md) in the Agent Skills format, so
coding agents (Claude Code, Codex, Cursor, …) can pick it up and know
exactly when to reach for Jalali conversion, Persian number words or
Iranian validators instead of improvising.

## Tests

```bash
python -m unittest discover -s tests
```

The suite also runs every docstring example as a doctest. See
[CHANGELOG.md](CHANGELOG.md) for release notes.

## فارسی

ابزارهای فارسی: تبدیل تاریخ شمسی و میلادی، نوشتن عدد به حروف فارسی،
قالب‌بندی مبلغ تومان و ریال، اعتبارسنجی کد ملی و شماره موبایل و کد پستی،
تشخیص شماره کارت اشتباه، تشخیص نام بانک از شماره کارت و شماره شبا،
و نرمال‌سازی متن فارسی — بدون هیچ وابستگی، برای ایجنت‌های هوش مصنوعی و
برنامه‌نویس‌ها.

## License

MIT
