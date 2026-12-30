# Changelog

## 0.3.0 (unreleased)

### Fixed

- Validators are now strict about characters: `"0012345679abc"` is no
  longer a valid national code, and the same applies to mobile numbers,
  postal codes and bank cards. Spaces, dashes and Persian digits are
  still accepted; `format_card` raises `ValueError` on stray letters
  instead of silently dropping them.
- `format_jalali` validates the day of month (`format_jalali(1405, 10, 99)`
  used to succeed).
- Jalali conversion raises `ValueError` for years outside the arithmetic
  calendar's range (-61 to 3177) instead of returning a wrong date.
- `normalize_mobile` accepts the common `+98 0912 ...` spelling.
- `normalize_persian` keeps ؤ (standard in مؤسسه، مؤمن), converts
  alef maksura ى to ی, collapses doubled ZWNJ and turns non-breaking
  spaces into regular spaces.
- `rial_to_toman` truncates toward zero for negative amounts
  (`rial_to_toman(-15)` is `-1`, was `-2`).
- `parse_number` accepts a leading `+`.

### Added

- `py.typed` marker, project URLs and fuller PyPI metadata.
- Docstring examples now run as doctests in the test suite.
- GitHub Actions workflow running the tests on Python 3.9–3.13.
- This changelog.

## 0.2.0 (2026-12-24)

- Banking: card validation (Luhn), bank from card BIN, IBAN (شبا)
  validation (mod-97) and bank from IBAN code.

## 0.1.0 (2026-12-24)

- First release: Jalali dates, Persian number words, تومان/ریال money,
  Iranian validators, Persian text normalization, Agent Skill.
