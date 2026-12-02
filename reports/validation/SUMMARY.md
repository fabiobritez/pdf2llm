# Datasheet validation summary

Means use unique normalized token sets after margin, recurring-line and figure removal.
Text loss: words < 90% with ≥8 missing, or numbers < 90% with ≥3 missing. BAD: ≥20% text-loss pages (minimum 3), or ≥8 high-confidence table rows.

Geometry rows count numeric data rows: verified OK / mismatched / unverifiable. Ambiguous row matches and unsupported table layouts are unverifiable; OK is not certification of those rows.

| Datasheet | Pages | Mean words | Mean numbers | Low text pages | Missing unit | Wrong column | Column shift | Ordering | Ragged | Geometry column | Geometry missing | Geometry rows OK / mismatch / unverifiable / out of scope | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [ad5593r](ad5593r.md) | 47 | 100.0% | 99.8% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 132 / 0 / 5 / 242 | OK |
| [ad5711r-ad5710r](ad5711r-ad5710r.md) | 60 | 99.9% | 100.0% | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 155 / 0 / 15 / 247 | REVIEW |
| [ads7953](ads7953.md) | 87 | 87.6% | 82.5% | 4 | 2 | 0 | 3 | 1 | 0 | 2 | 0 | 185 / 2 / 11 / 756 | REVIEW |
| [emc2305](emc2305.md) | 70 | 99.5% | 99.7% | 1 | 0 | 0 | 21 | 0 | 0 | 0 | 0 | 66 / 0 / 19 / 362 | BAD |
| [ina190](ina190.md) | 47 | 94.8% | 94.0% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 57 / 0 / 1 / 150 | OK |
| [lt1965fb](lt1965fb.md) | 22 | 99.9% | 100.0% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 63 / 0 / 0 / 66 | OK |
| [ltc2972](ltc2972.md) | 112 | 99.0% | 99.9% | 0 | 1 | 0 | 2 | 0 | 0 | 1 | 0 | 154 / 1 / 3 / 1118 | REVIEW |
| [ltc2975](ltc2975.md) | 108 | 99.3% | 99.6% | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 155 / 0 / 36 / 1150 | REVIEW |
| [ltc3309a](ltc3309a.md) | 26 | 99.9% | 100.0% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 37 / 0 / 1 / 91 | OK |
| [ltc3313](ltc3313.md) | 29 | 99.7% | 100.0% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 44 / 0 / 0 / 45 | OK |
| [ltc3315a](ltc3315a.md) | 26 | 99.8% | 100.0% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 37 / 0 / 13 / 37 | OK |
| [ltc4234](ltc4234.md) | 20 | 99.9% | 99.5% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 41 / 0 / 0 / 24 | OK |
| [m24c64](m24c64.md) | 50 | 98.1% | 90.1% | 11 | 0 | 0 | 3 | 0 | 0 | 0 | 3 | 84 / 3 / 8 / 240 | BAD |
| [max16054](max16054.md) | 9 | 99.7% | 98.7% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 18 / 1 / 13 / 8 | REVIEW |
| [max31730](max31730.md) | 48 | 99.9% | 100.0% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 42 / 0 / 8 / 333 | OK |
| [si5351](si5351.md) | 48 | 99.1% | 98.4% | 2 | 0 | 0 | 12 | 0 | 0 | 1 | 5 | 88 / 4 / 12 / 262 | BAD |
| [sn74avc4t774](sn74avc4t774.md) | 43 | 95.4% | 90.8% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 118 / 0 / 13 / 149 | REVIEW |
| [sx1509b](sx1509b.md) | 37 | 100.0% | 98.1% | 3 | 0 | 0 | 7 | 0 | 0 | 0 | 0 | 63 / 0 / 31 / 496 | REVIEW |
| [tlv767](tlv767.md) | 44 | 97.5% | 95.7% | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 49 / 0 / 3 / 146 | REVIEW |
| [tps22990](tps22990.md) | 34 | 98.8% | 94.2% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 128 / 0 / 9 / 74 | OK |
| [tps6287b20](tps6287b20.md) | 74 | 95.4% | 93.9% | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 167 / 0 / 8 / 311 | REVIEW |
| [tps63070](tps63070.md) | 42 | 97.1% | 92.3% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 69 / 0 / 2 / 116 | OK |
| [tps63802](tps63802.md) | 38 | 96.2% | 93.3% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 48 / 0 / 3 / 86 | OK |
| [ts3a5018](ts3a5018.md) | 41 | 96.6% | 92.2% | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 124 / 0 / 1 / 94 | REVIEW |
| [txb0604](txb0604.md) | 46 | 97.1% | 95.7% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 55 / 0 / 0 / 347 | OK |
