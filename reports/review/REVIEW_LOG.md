# Review log: critical tables of priority datasheets

Scope (1-based PDF pages): ina190 p3-p6, ltc3313 p2-p4 + p9, ltc3315a p2-p4 + p10,
ltc3309a p2-p4 + p9. Sections: Absolute Maximum Ratings, Recommended Operating
Conditions, ESD/Thermal, Electrical Characteristics, Pin configuration / Pin
functions, Order information. These parts have no register maps.

Method
1. Pages rendered with `tools/review/render_pages.py` (200 dpi page + 300 dpi top/bottom crops).
2. Each page independently reviewed by **agy** (`gemini-4-argon-high`) and **grok**
   with `tools/review/review_prompt.tmpl` (image = ground truth, JSON output).
   Raw results: `reports/review/llm/{agy,grok}/<name>_p<N>.json`; after-fix re-review: `reports/review/llm_after_fix/`.
3. Every reported discrepancy was checked by hand against the PDF text layer
   (PyMuPDF text, `tools/review/rowcheck.py` word x-coordinates vs MIN/TYP/MAX/UNIT
   header positions) and/or the rendered image. Only confirmed items were fixed.
4. Fixes are recorded as exact old/new text with evidence in `reports/review/fixes.json`
   and applied with `tools/apply_md_fixes.py` (only `output/<name>/<name>.md`; html/json/chunks untouched).
5. Fixed pages were re-rendered from the corrected md and re-reviewed by both models
   (results below), and `tools/validate.py` geometry check was rerun (0 mismatches on the 4 sheets).

## Per-page status

| Datasheet | Page | Sections | agy (before) | grok (before) | Decision | Fix ids | Re-review after fix |
|---|---|---|---|---|---|---|---|
| ina190 | 3 | Pin configuration, Pin functions | 0 | 0 | verified OK | - | - |
| ina190 | 4 | Abs Max, ESD, Recommended, Thermal | 8 | 7 | confirmed (image + text) | ina190-p4-absmax-analog-inputs, ina190-p4-absmax-ref-out-unit, ina190-p4-esd-columns | agy 0, grok 0 |
| ina190 | 5 | Electrical Characteristics | 3 | 0 (missed) | confirmed (image; also validator column-shift) | ina190-p5-ec-gain-error-subconditions, -rvrr-, -vzl- | agy 0, grok 0 |
| ina190 | 6 | Electrical Characteristics (cont.) | 0 | 0 | verified OK | - | - |
| ltc3313 | 2 | Abs Max, Pin configuration, Order info | 3 | 2 | confirmed (PDF text, Pin Functions p9) | ltc3313-p2-pinout-alt, -pinout-text, -pinout-caption | agy 0, grok 0 |
| ltc3313 | 3 | Electrical Characteristics | 0 | 0 | verified OK | - | - |
| ltc3313 | 4 | Electrical Characteristics (cont.), Notes | 0 | 0 | verified OK | - | - |
| ltc3313 | 9 | Pin functions | 0 | 0 | verified OK | - | - |
| ltc3315a | 2 | Abs Max, Pin configuration (LQFN, WLCSP) | 1 | 1 | confirmed (PDF text, Pin Functions p10) | ltc3315a-p2-wlcsp-ball-map | agy 0, grok 0 |
| ltc3315a | 3 | Order info, Electrical Characteristics | 4 | 4 | confirmed (word geometry) | ltc3315a-p3-ec-pmos-current-limit | agy 0, grok 0 |
| ltc3315a | 4 | Electrical Characteristics (cont.) | 5 | 4 (1st run) / 3 (2nd run) | 4 rows confirmed (word geometry); "Minimum On Time ● in MIN" kept (values already in correct TYP/MAX columns, ● is the full-temp marker) | ltc3315a-p4-ec-max-duty-cycle, -pgood-delay, -pgood-pulldown, -no-clock-detect, -header-power, -header-oscillator | agy 0, grok 0 |
| ltc3315a | 10 | Pin functions | 0 | 0 | verified OK | - | - |
| ltc3309a | 2 | Abs Max, Pin configuration, Order info | 4 | 9 | confirmed (PDF text, Pin Functions p9) | ltc3309a-p2-pinout-alt, -pinout-text, -pinout-caption, -order-extra-row, -order-automotive-header | agy 0, grok 0 |
| ltc3309a | 3 | Electrical Characteristics | 0 | 0 | verified OK | - | - |
| ltc3309a | 4 | Electrical Characteristics (cont.) | 0 | 0 | verified OK | - | - |
| ltc3309a | 9 | Pin functions | 0 | 0 | verified OK | - | - |

"verified OK" = both models found no discrepancy in the critical tables of that page and
`tools/validate.py` found no table/geometry issue there. It is a strong signal, not a
certificate: the geometry check could only match part of the rows (see SUMMARY.md
"unverifiable"), and grok missed the ina190 p5 issue that agy and the validator caught.

## Errors found and fixed (22 fixes, see fixes.json for exact text)

High severity (would mislead an LLM reading the spec):
- ina190 p4 Abs Max: analog-input rows shifted; md read "Differential ... MAX –42" and lost
  "MIN GND – 0.3" for VIN+/VIN– to GND. PDF: Differential –42 / 42 V; to GND GND – 0.3 / 42 V.
- ina190 p4 ESD: ±3000 / ±1000 under the UNIT header, unit V missing.
- ltc3315a p3: PMOS current limit md "– | 2.9 | 3.2 | 3.5 A" -> PDF MIN 2.9 / TYP 3.2 / MAX 3.5 A.
- ltc3315a p4: Maximum Duty Cycle 100 was TYP (PDF MIN); PGOOD Delay 120 was MIN (PDF TYP);
  PGOOD pull-down 10/20 were MIN/TYP (PDF TYP/MAX); no-clock-detect 10 was MIN (PDF TYP).
- ltc3315a p2: WLCSP ball map described as "Pin 1..16" instead of balls A1..D4.
- ltc3309a p2: pin diagram text/alt said pin 11 PGND, pin 12 AGND, pin 5 PGND (PDF: PGOOD, FB, SW).
- ltc3313 p2: pin diagram text lost pin numbers/names (pins 15-18 RT/SSTT/ITH/FB).
Medium / low:
- ina190 p4 REF/OUT unit V missing; ina190 p5 device sub-conditions (A1 devices...) in MIN column.
- ltc3315a p4 headerless EC sub-tables (header added); ltc3309a p2 spurious empty order row,
  empty automotive header; ltc3309a θJA/θJB/ΨJT mislabeled in generated alt text; "PGGOOD" typo (ltc3313).

## Not fixed / open
- html/json/chunks outputs still contain the original Datalab errors (only .md was corrected).
- ltc3315a p4 "Minimum On Time": ● marker sits alone in MIN (no MIN value) - left as is.
- LTC tables mix "● 2.25" (marker inside MIN cell) with a separate ● column in sub-tables;
  consistent but not uniform.

## Batch 2 (EC tables flagged by the geometry check)

Scope (1-based PDF pages): lt1965fb p4, ltc2975 p5-p10, tps6287b20 p6/p7/p10,
ts3a5018 p4/p5/p8, sn74avc4t774 p6/p7, tps22990 p5, tps63802 p6.

Method: same as batch 1, plus `tools/review/realign.py`, which rebuilds each md
row from PDF word geometry (rows aligned in order by their numbers, LTC
full-temperature marker detected) and proposes the corrected cells. A fix was
applied only when realign/word geometry agreed with agy and/or grok, or when I
checked the PDF words/pdftotext by hand (noted as pdf-text/pdf-word-geometry in
`fixes.json` `sources`). Raw pre-fix reviews: `reports/review/llm_batch2/`.
Post-fix reviews: `reports/review/llm_batch2_after_fix/`.

| Datasheet | Page | Problem (Datalab) | Evidence | Fix ids (prefix) | Rows |
|---|---|---|---|---|---|
| lt1965fb | 4 | ● merged into MIN, MAX lost (Regulated Output, ADJ); ● on rows without it; ADJ/Line Regulation labels shifted; Dropout H-grade row dropped | realign + agy + visual + pdftotext | `lt1965fb-p4-` | 15 |
| ltc2975 | 5, 6, 7, 9 | "\| ● \| a \| b \|": ● put in MIN, values shifted, MAX/TYP lost, units merged | realign + agy (all) + grok (p5, p6) | `ltc2975-p5..p9-L*-geometry` | 44 |
| ltc2975 | 10 | t_OFF_MIN 100 ms in MIN (headerless table); Note 10 V_I0 | words (100@TYP), agy; grok + pdftotext | `ltc2975-p10-` | 2 |
| ltc2975 | 6-8 | absolute-value bars lost in conditions | agy + pdftotext | `ltc2975-p*-abs-bars-` | 16 |
| ltc2975 | 7 | channel subscript n rendered as _H | agy + pdftotext | `ltc2975-p7-subscript-n-` | 8 |
| ltc2975 | 8 | (none: ● sits at end of CONDITIONS; only cosmetic notes) | agy | - | 0 |
| tps6287b20 | 10 | TI shift: values in MIN, MAX lost (R_DS(ON), t_on, t_off, I_SW...) | realign + agy + grok | `tps6287b20-p10-` | 14 |
| tps6287b20 | 7 | SUPPLY table lost description column: I_Q/I_SD conditions in MIN, MAX in UNIT | agy + grok + words | `tps6287b20-p7-supply-table-columns` | 11 |
| ts3a5018 | 4 | Abs Max lacked conditions column (I_K/I_IK -50 in UNIT, 0-7 V condition lost); ESD value in UNIT; R_θJA shifted one package | agy + words | `ts3a5018-p4-` | 3 tables |
| ts3a5018 | 8 | TEST CONDITIONS column lost in 3 tables; 25°C/Full tags wrong | agy + grok + words | `ts3a5018-p8-` | 3 tables |
| tps22990 | 5 | I_SD,VIN: V_IN sub-condition in T_A column, T_A in MIN | agy + words | `tps22990-p5-isd-vin-columns` | 12 |
| tps63802 | 6 | R_DS(ON): second condition fragment in MIN | words | `tps63802-p6-rdson-conditions` | 4 |
| sn74avc4t774 | 6, 7 | false positives (VCCA/VCCB matched Abs Max row; IOH/IOL matched the row holding the centred label) | agy 0, grok 0, words | validator fix | 0 |
| tps22990 | 6 | false positives (R_ON 105°C rows matched a row of the next table) | words | validator fix | 0 |
| ad5711r | 5 | Headroom 70/50, Footroom 250/120 (MIN > TYP) | words: the PDF prints exactly that | faithful, left as is | 0 |
| tps6287b20 / ts3a5018 | 6 / 5 | realign proposals were cosmetic (footnote, units); agy 0 | agy | - | 0 |

Validator changes driven by this batch (tests in `tools/test_validate.py`):
explicit ambiguity, value fallback abstains when values recur in another table,
numeric-range cells as row anchors, band word ownership, codex advisory review
items (whole-word Conditions/Comments header, MIN+MAX for Title-case headers,
formula skip needs an operator and whole-token numbers), and an `out_of_scope`
count for rows of non-spec tables.

### Batch 2 after-fix re-review

Fixed pages re-rendered from the corrected md (`~/work/pdf2llm-run6`) and reviewed again:
lt1965fb p4, ltc2975 p5-p10, tps6287b20 p7/p10, ts3a5018 p4/p8, tps22990 p5, tps63802 p6 (13 pages).

- **agy:** 13/13 pages with 0 high/medium discrepancies. Only low: the ltc2975 p10 t_TIMEOUT_BUS ● sits in MIN, which is the repo convention (● alone in MIN when the row has no MIN value; the values are 25/35 ms TYP/MAX, as the PDF words confirm).
- **codex** (now allowed without sandbox, images passed with `-i`): 13/13 with 0 high. One medium on ltc2975 p7 I_IIN is a false positive (pdftotext: `VIIN_SNSP = VIIN_SNSM = VIIN_SNS`, matching the md). The p6/p8 symbol-name lows were fixed (`ltc2975-p6-symbol-*`, `ltc2975-p8-symbol-vout-en-*`).
- **grok:** 13/13 done; 0 new real errors (see batch 3 note).

Earlier rounds (run4/run5) found the absolute-value bars, the _H subscripts and the V_FS_VDAC shared condition, which are now fixed.
`fixes.json` replays exactly: applying it to the original Datalab md (commit 6439792) reproduces every corrected file byte for byte.
Raw outputs: `reports/review/llm_batch2_after_fix/{agy,codex,grok}/`.

### Batch 3: spec pages no LLM had reviewed

Inventory: every EC / Abs Max / Recommended / switching page of the 15 converted datasheets that had no earlier review (37 pages: ad5593r p3-7, ad5711r p4-11, lt1965fb p2/p5, ltc2975 p2/p4, max31730 p2-4, tps22990 p4/6-8, tps6287b20 p8/9/11/12, tps63070 p4-7, tps63802 p5/7, ts3a5018 p6/7/9), plus sn74avc4t774 p8-11 (switching tables, found by a coverage scan). agy and codex reviewed all 41 pages. grok was slower and covered a subset (see below).

| Datasheet | Page | Problem (Datalab) | Evidence | Fix ids (prefix) | Rows |
|---|---|---|---|---|---|
| sn74avc4t774 | 8 | TA = 25°C group: TYP/MAX values put in MIN/TYP (I_I, I_off ×2, I_OZ) | codex + agy + words (x-centres under TYP/MAX) | `sn74avc4t774-p8-25C-typ-max-shift-` | 4 |
| ad5711r | 8 | 65 µA continuation row (IDAC-to-IDAC DAC-to-DAC, from p7) merged into the VDAC-to-IDAC Analog row; the header condition was glued to it | codex + agy + words | `ad5711r-p8-65uA-continuation-row` | 3 |
| ad5593r | 3 | f_IN = 10 kHz condition belongs to the ADC PERFORMANCE header row, not to Resolution | agy + codex + words | `ad5593r-p3-fin-on-adc-header` | 2 |
| ltc2975 | 2 and text | MFR WATCHDOG_T → MFR_WATCHDOG_T (8 lines, including "WATCH DOG") | agy + codex + pdftotext (13×, never with a space) | `ltc2975-mfr-watchdog-` | 8 |
| tps6287b20 | 9 | EC condition prints CONTROL2:SYNCH_OUT_PHASE (a PDF typo, kept as printed) | agy + codex + pdftotext | `tps6287b20-p9-synch-out-phase-` | 2 |
| lt1965fb | 5 | Note 3: T_J ≅ T_A (Symbol 0x40), md had ≡ | codex + glyph/crop | `lt1965fb-p5-note3-cong` | 1 |
| lt1965fb, max31730 | 2, 5 / 3 | overbars on SHDN/THERM dropped | codex | not changed: Datalab drops overbars throughout; repo-wide convention decision | 0 |
| ad5711r | 7 | PDF prints "ixternal reference" (131 nV/√Hz); md says internal | words | left as is (the ext/ext/int/int pattern implies internal); flagged | 0 |
| ad5711r | 10 | Figure 4 LDAC timing prose descriptions (codex) | codex only | figure description, not a spec; not changed | 0 |

All other pages: 0 high/medium findings from both agy and codex.
After-fix re-review (agy + codex, `~/work/pdf2llm-run9`) of ad5593r p3, ad5711r p8, sn74avc4t774 p8, tps6287b20 p9 and lt1965fb p5 found 0 discrepancies.
grok after-fix batch 2 (13 pages) is complete. The only remaining items are stale findings from a pre-fix snapshot (ltc2975 p8 V_VOUT_ENn, already fixed) and one layout note (tps22990 p5: a shared V_ON/V_OUT condition written on the first row only).

Validator changes in this batch: unverifiable reasons are recorded. Repeated sub-rows are resolved by row order: an md row that follows an anchored row takes the next PDF band, but only when that band is among the tied candidates. Each md row picks its PDF table from its own values (the Abs Max and Recommended tables share labels). Identical value rows in two tables are accepted.
Totals: verified 1059 → 1300, mismatched 0 → 0, unverifiable 393 → 152.
Most of the remaining unverifiable rows are outside spec tables: scope-readout tables on the tps22990 p13/14 plots, and the tps6287b20 / tps63070 design-example "VALUE" tables.
Known gap: TI tables with two MIN/TYP/MAX groups (TA = 25°C and full range, e.g. sn74avc4t774 p8) are out of validator scope. The p8 shift above was found by the LLMs, not by geometry.
Raw outputs: `reports/review/llm_batch3/` and `reports/review/llm_batch3_after_fix/`.

### Run12: prose / register / application pages (codex + grok)

Scope: 138 pages rendered in `~/work/pdf2llm-run12` (functional description, register/command, applications pages) with `tools/review/review_struct.tmpl`.
codex (`gpt-6.1-sol`, `xhigh`, confirmed in each output header) reviewed all 138 pages. 32 pages first had only a grok review because codex hit its usage limit (run12b: ltc3309a p6/8/22/23, ltc3313 p11-20, ltc3315a p12-14, tps63070 p9, tps63802 p9/10/13-17, ts3a5018 p17/18; run12c: ltc3315a p15-19). codex re-ran them on 2026-10-17 at 20:12 UTC; ltc3313 p14 and ts3a5018 p17 were re-run at 21:0x UTC. Each run used about 11-14k tokens, the same as the earlier codex batch.

| Datasheet | Page | Finding | Evidence | Fix ids | Decision |
|---|---|---|---|---|---|
| ltc3315a | 16 | Table 1 (×2) and Table 2: md "Würth", PDF prints "Wurth" | codex + grok-4.7 (crops) + PDF words (U+0075) + image; validator listed "wurth" as missing | `ltc3315a-p16-table*-wurth-as-printed` | fixed (as printed) |
| ltc3313 | 14 | Table 2: md "Würth", PDF prints "Wurth" | codex + grok-4.7 + PDF words + image | `ltc3313-p14-table2-wurth-as-printed` | fixed (as printed) |
| ltc3313 / ltc3315a / tps63802 | 17 / 13 / 15 | LTpowerCAD, Overtemperature heading, "continuos"/"power safe mode" as printed | grok + codex + PDF text | already in 0deb33e | - |
| ltc3309a | 6 | 27 curve-value findings (G10-G18) | codex (grok: 4) | tables removed in 7ecef66 (`ltc3309a-p6-*-figure-curve-table-removed`) | obsolete |

All other pages in the 32-page set: 0 codex findings.
ltc2975 p63: fresh codex and grok-4.7 reviews of the current md (`~/work/pdf2llm-run13`) found 0 discrepancies, matching the run10 reviews. A PyMuPDF word diff of md vs PDF also found no differences apart from the running header/footer and bullet glyphs. Checked against the image: table row/column assignment, `Mfr_retry_count [2:0]`, "0: No retries:" and the truncated `Mfr_track_en_chann`, all kept as printed.

### ina190 full page-by-page review (2026-10-26)

Scope: all 47 PDF pages of `ina190.pdf`. For each page: rendered image (110-150 dpi), `pdftotext -layout`, PyMuPDF spans (sub/superscripts) and word rows, all compared with the `{N-1}` section of `output/ina190/ina190.md`. Tables on p31, p32, p34, p35, p36 and p37 (orderable parts, tape-and-reel, box dimensions) were compared row by row against PDF word rows, and all 110 rows match. The EC, Abs Max, ESD, Recommended and Thermal tables (p4-p6) match the PDF values and columns cell by cell.
109 new fixes, all `ina190-p*` ids in `fixes.json` (105 low, 4 medium). `replay_fixes.py` reproduces the md exactly.

| Page(s) | Finding | Fix ids (prefix) | Severity |
|---|---|---|---|
| 6 | EC (continued): CONDITIONS header was over the parameter-name column; the real conditions column had no header | `ina190-p6-ec-conditions-header-column` | medium |
| 7-12 | Figure sub-labels printed under each plot (`A1 devices`, `VS = 5.0 V, A3 devices`, `VENABLE = 0 V`, ...) were missing from the body. Figures 5 and 6 (both "Gain Error Production Distribution") could not be told apart | `ina190-p7-fig5-fig6-device-labels`, `ina190-p*-fig*-sublabel` | medium / low |
| 38, 41 | DCK0006A / RSW0010A outline descriptions: min/max pairs given as "X (Y reference)", RSW described as 8 pins and square, package called "SOT-116", wrong dimension meanings | `ina190-p38-dck-*`, `ina190-p41-rsw-*` | medium / low |
| 1, 13, 16-20, 22, 24, 27-29 | AI circuit descriptions contradicted the drawings: IN+/IN- swapped (Fig 35), REF tied to the output or a supply (Fig 1, 36, 37, 39), C_BYPASS "connected to ENABLE" (Fig 42, 43), wrong block diagram topology (Fig 13 page), feedback vs series filter resistors (Fig 40, 46-48), GPIO/ADC wiring (Fig 38) | `ina190-p*-fig*`, `ina190-p13-block-diagram-topology`, `ina190-p1-typical-application-*` | low |
| 7-12 | Curve descriptions with wrong statements: Fig 6 is a histogram, not a line graph; Fig 7 centre; Fig 14/15 level; Fig 20 roll-off frequency; Fig 25 invented 12 V step; Fig 29 IBN decreases; Fig 31-33 ordering | `ina190-p7-figs1-6-*`, `ina190-p8-fig7-*`, `ina190-p9-*`, `ina190-p10-fig20-*`, `ina190-p11-*`, `ina190-p12-*` | low |
| 39, 40, 42, 43, 45, 46 | Land-pattern/stencil descriptions: pad length/width/pitch confused, pin positions wrong, "4x4 grid", solder-mask labels swapped | `ina190-p39-*` ... `ina190-p46-*` | low |
| 1, 3, 20 | As printed: SC70 body size `2.00 mm x 1.25 mm` (letter x); `VS` without subscript in three Pin Functions cells; `connections.If` (no space) | `ina190-p1-device-info-sc70-x-as-printed`, `ina190-p3-*`, `ina190-p20-kelvin-connections-if-as-printed` | low |
| 2 | Revision history: page numbers 1, 1, 22, 22, 24 were missing | `ina190-p2-revhist-page-numbers` | low |
| 14 | Equation (1) number was written as a fifth list item | `ina190-p14-eq1-number-not-bullet` | low |
| 28 | Fig 47 label list: R_F three times (PDF: twice) and the stray IN+ label was missing | `ina190-p28-fig47-labels-rf-count` | low |
| 38, 41, 44, 45 | Drawing title block / `SCALE n` lines missing | `ina190-p38-dck-outline-header`, `ina190-p41-rsw-scale`, `ina190-p44-ddf-scale`, `ina190-p45-ddf-board-layout-header` | low |

No error found on p4, p5, p15, p21, p23, p25, p26, p30-p37 or p47. The earlier p4/p5 fixes still hold.
After the fixes: `validate.py --all` reports ina190 OK (word/number coverage 94.6/93.4% → 94.8/94.0%; p38 and p45 now 100%). `check_llm_fidelity.py`: ina190 has 0 spec-table failures and the source numeric subset is True; the only extra token is the pre-existing `271` from the slua271 link. `relocate_images.py --check ina190`: OK. `check_struct_tables.py`: unchanged (ok 4, loose 5). `unittest` test_validate / test_llm_compact / test_struct_tables: OK.
`ina190.llm.md` was regenerated with `tools/llm_compact.py ina190`. Every summary claim was checked against the md. One citation was corrected: the bidirectional REF bullet now cites [p16, p18] (bidirectional mode is on p18) in `reports/llm/summaries/ina190.md`.

Not changed / open:
- Dash and micro-sign typography: the PDF prints `IN–`, `–3`, `IB–` with an en dash and uses `µ`; Datalab wrote hyphens and sometimes `μ`. This is repo-wide normalization, so it was left as is.
- Running headers and footers are omitted, following the convention for all datasheets: `SBOS863D – ...`, the p1 "An IMPORTANT NOTICE at the end..." footer, `Addendum-Page n`, and the repeated "IMPORTANT NOTICE" header on p47.
- p33 `Disclaimer:The` (no space in the PDF) is kept as `**Disclaimer:** The`, because removing the space would break the bold markup.
- Structure-only oddities were left: `###### Page` / `### Page` headings in the revision history, the p23 equation (5) number inline after the last bullet, `# DDF0008A` as H1 on p44, and the p28 figure-label dump (other figures have none).
- p29 Fig 48: it is ambiguous whether the REF trace or only the GND trace reaches the ground via in the drawing. The description was not changed there.
- Figure descriptions remain AI text. They now agree with the drawings on connections and dimension meanings, but approximate curve levels (for example "about 25 nV/√Hz") are still estimates. Read values from the image/PDF.

### lt1965fb full page-by-page review (2026-10-26)

Scope: all 22 PDF pages of `lt1965fb.pdf`. For each page: rendered image (`tools/review/render_pages.py`), `pdftotext -layout`, and PyMuPDF word rows (x positions under MIN/TYP/MAX/UNITS, ● positions, spans for sub/superscripts) were compared with the `{N-1}` section of `output/lt1965fb/lt1965fb.md`. The EC tables (p4, p5) match the PDF cell by cell, including where ● is present or absent: H-grade rows have no ●, as printed. Abs Max (p2), the order tables (p2, p3), the thermal tables (p15) and Related Parts (p22) were checked row by row.
82 new fixes, all `lt1965fb-p*` ids in `fixes.json` (5 medium, 77 low). Description fixes have two entries each (`-alt` for the image alt text, `-desc` for the repeated paragraph). `replay_fixes.py` reproduces the md exactly.

| Page(s) | Finding | Fix ids (prefix) | Severity |
|---|---|---|---|
| 1 | Title block 'LT1965 Series / 1.1A, Low Noise, Low Dropout Linear Regulator' was missing; the md started at FEATURES | `lt1965fb-p1-title-missing` | medium |
| 3 | Part marking for LT1965EMS8E-3.3 / LT1965IMS8E-3.3: md had LDMD (the DFN marking); the PDF prints LTDMF | `lt1965fb-p3-ms8e-3.3-marking-*` | medium |
| 18 | MS8E dimension lists were AI guesses: wrong meanings, 0.53 ±0.152 repeated in four views, and 1.68 ±0.102, 3.20 – 3.45, 4.90 ±0.152, 3.00 (NOTE 4), 0.18, 0.22 – 0.38, 0.1016 ±0.0508 missing. Replaced by the printed labels grouped by view | `lt1965fb-p18-ms8e-dimension-lists` | medium |
| 20 | TO-220 dimension names wrong for most labels (.460 – .500 vs .330 – .370, .230 – .270, .135 – .165, ...). Values unchanged | `lt1965fb-p20-to220-dimension-meanings` | medium |
| 1, 8, 11-13, 16, 17, 22 | Drawing numbers missing: 1965 TA01, G19-G26, F01-F06, TA03, TA04, plus `(DD8) DFN 0509 REV C` and 'BOTTOM VIEW—EXPOSED PAD' (p6/p7 G numbers were already present) | `*-drawing-number`, `lt1965fb-p17-dd8-drawing-id` | low |
| 7, 8, 10 | Curve descriptions: G15-G18 load labels lacked the printed asterisks; G14 is the adjustable LT1965, not 'the general family'; G23/G24 have no peak at 2V; G25 is not linear and starts below 1mA; G35 '0.5P-P'; G37 had an invented load-current dependence and was missing its printed conditions; G38 µV/√Hz and LT1965-1.5 curve; G41 load step timing; G42 'Soft Start' and SHDN step time | `lt1965fb-p7-*`, `lt1965fb-p8-g2*-desc*`, `lt1965fb-p10-*` | low |
| 11, 12, 17, 22 | Circuit descriptions contradicted the drawings: Fig 1 SENSE path (Kelvin connection) and GND return; Fig 2 output capacitor; the paralleling circuit (R1/R2 are input sense resistors, R6/R7 the ADJ divider, C2 the output capacitor, C3 op-amp feedback); TA04 was missing C2 and VIN > 2.7V | `lt1965fb-p11-fig1-desc*`, `lt1965fb-p12-fig2-desc*`, `lt1965fb-p17-ta03-paralleling-desc*`, `lt1965fb-p22-ta04-desc*` | low |
| 13, 17, 19 | Figure 4 Y5V end point; DD8 and DD5 package descriptions had wrong dimension meanings and misprinted mm tolerances (`+.0305`, `+.0203`, `±.0305`; PDF: +0.305, +0.203, ±0.305), and the thick-paste pad layout had labels taken from DETAIL A | `lt1965fb-p13-fig4-*`, `lt1965fb-p17-dd8-desc*`, `lt1965fb-p19-dd5-*` | low |
| 11, 12, 16, 17, 18, 22 | Typography as printed: R_P (capital P), Fig 2 equation R2/R1 not subscripted, DD8 Note 1 `M0-229` (digit zero), MS8E notes inch marks `(.006")`, curly “A” in Related Parts. A sentence split across the p16 columns ('9V clamp / voltage') was rejoined | `lt1965fb-p11-sense-rp-subscript`, `lt1965fb-p12-fig2-eq-*`, `lt1965fb-p17-dd8-note1-*`, `lt1965fb-p18-ms8e-notes-*`, `lt1965fb-p22-related-*`, `lt1965fb-p16-adj-clamp-*` | low |

No error found on p2, p4, p5, p6, p9, p14, p15 or p21. The earlier p4/p5 fixes still hold.
After the fixes: `validate.py --all` reports lt1965fb OK, with word/number coverage going from 99.5/99.2% to 99.9/100.0% and geometry 63 / 0 / 0. `check_llm_fidelity.py`: lt1965fb has 0 spec-table failures and the numeric subset is True. `relocate_images.py --check lt1965fb`: OK. `check_struct_tables.py`: unchanged. `unittest` test_validate / test_llm_compact / test_struct_tables: OK (64 tests).
`lt1965fb.llm.md` was regenerated with `tools/llm_compact.py lt1965fb`. Every summary claim in `reports/llm/summaries/lt1965fb.md` was re-checked against the corrected md (p1, p2, p4, p5, p11, p12); none needed a change.

Not changed / open:
- p1 trademark line `LT, LT, LTC, LTM, ...`: the first item is the Linear logo glyph in the PDF, which Datalab rendered as 'LT'. Left as is.
- Repo-wide conventions were kept: hyphen for the en dash (–40°C), Greek μ next to µ, SHDN overbars dropped in headings and tables, and running headers/footers omitted, including the p21 'Information furnished by Linear Technology…' disclaimer and the p22 address/copyright footer (other LTC sheets omit them too).
- Structure-only oddities: `## LT1965 Series` running-header headings, `## Thermal Considerations` at H2 while sibling subsections are H3, `###### **NOTE:**` on p17.
- Figure descriptions are still AI text. They now agree with the drawings on connections, labels and dimension meanings, but approximate curve levels (for example Fig 6 "approximately 5.5mA at 9V", G29 "minimum around 75°C") are estimates. Read values from the image/PDF.

### ltc3309a full page-by-page review (2026-10-26)

Scope: all 26 PDF pages of `ltc3309a.pdf`. For each page: rendered image (`tools/review/render_pages.py`, plus 220-300 dpi crops of schematics, the block diagram and the rotated p24 package drawing), `pdftotext -layout`, PyMuPDF word rows and spans (sub/superscripts, glyphs), and a word-level diff of the PDF text against the `{N-1}` section of `output/ltc3309a/ltc3309a.md`. The EC table (p3) matches the PDF cell by cell, including the ● column and MIN/TYP/MAX positions. Table 1 (p14), Table 2 (p15, 23 rows), Table 3 (p16), the order tables (p2), the package dimensions (p24), Revision History (p25) and Related Parts (p26) were checked row by row.
109 new fixes, all `ltc3309a-p*` ids in `fixes.json` (2 medium, 107 low). Description fixes have two entries each (`-alt` for the image alt text, `-desc` for the repeated paragraph). `replay_fixes.py` reproduces the md exactly.

| Page(s) | Finding | Fix ids (prefix) | Severity |
|---|---|---|---|
| 1 | Part number title 'LTC3309A' was missing; the md started at the subtitle | `ltc3309a-p1-title-missing` | medium |
| 10 | Block diagram bullet list invented 'SS (Pin 14)' and 'IC (Pin 15)' (IC listed twice), called the PGOOD logic a NAND driving a P-channel MOSFET (PDF: OR gate, N-channel open drain) and omitted G_M, V_C compensation, I_SS/C_SS, C_FF and the V_IN pins; the bold markers were broken. Rewritten from the drawing | `ltc3309a-p10-block-diagram-description` | medium |
| 8 | Scope descriptions G28-G36 contained Chinese words (纹波, 电压) and no channel scales; G33 described as 'bursts of pulses' (single pulses with ringing). Rewritten with the printed scales | `ltc3309a-p8-g28` ... `-g36` | low |
| 1, 13, 17-23, 26 | Schematic descriptions contradicted the drawings: input 10µF called output capacitors (TA02-TA05, p26 TA08), 1µF 0201 'in series' (TA06/TA07), 10nF called a SYNC coupling or FB capacitor (TA04, TA08/TA09), invented 1.3M/200k resistors in TA05, TA09 divider given as 200k/200k (PDF: 100k/200k), missing 33µF/47µF x2 output capacitors, 22.6k RT, 1M pull-ups; Fig 1 divider placement, Fig 2 'pin 3' and 'ground labeled 3309A F02', Fig 3a CBYP called a resistor, Fig 4 thermal paths and an invented theta_CV | `ltc3309a-p1-ta01a`, `ltc3309a-p13-fig1`, `ltc3309a-p17-fig2`, `ltc3309a-p18-f03a`, `ltc3309a-p19-fig4`, `ltc3309a-p2[0-3]-ta0*`, `ltc3309a-p21-ta0*`, `ltc3309a-p26-ta08` | low |
| 1, 5, 6, 7 | Curve descriptions: TA01b power-loss levels (0.001W/0.5W; PDF about 0.0003W/0.2W, now described by shape), G01 peak near 50°C, G02/G04/G06 curves start at 2.25V, G10 NMOS end points, G20-G27 line styles (dashed vs dotted, no dash-dot line) | `ltc3309a-p1-ta01b`, `ltc3309a-p5-g0*-desc*`, `ltc3309a-p6-g10`, `ltc3309a-p7-g2*-line-styles` | low |
| 24 | Package drawing: X is a datum; 12b/eee/fff belong to DETAIL A, DETAIL C shows A1 and 12× ddd; land pattern 2.50 ±0.05 is the overall size, not the pitch; 0.70 ±0.05 is the pad length | `ltc3309a-p24-*` | low |
| 1, 5, 8, 13, 17-23, 26 | Drawing numbers missing: TA01a, G01-G09, G28-G36, F01-F04 (F03a/F03b), TA02-TA09 and TA08 on p26 (printed as TA08 on both p23 and p26, kept as printed); Figure 2-4 captions bolded like Figure 1 | `*-drawing-number`, `ltc3309a-p18-fig3-caption-bold` | low |
| 4, 16, 18, 19 | Paragraphs split at the column break were rejoined (Note 2, 'The second function', 'unbroken ground plane', 'relatively high') | `*-column-split` | low |
| 3, 11, 12, 14, 16, 17 | As printed: `VEN =0.5V` (EN Pin Leakage), curly apostrophes (regulator’s, LTC3309A’s ×5), 'RT pin' as a pin name (not R_T), Equation (3) denominator `f_sw` lowercase | `ltc3309a-p3-en-leakage-*`, `*-curly-apostrophe`, `ltc3309a-p14-*` | low |

No error found on p2 (the earlier pinout/order fixes still hold), p9, p15 or p25.
After the fixes: `validate.py --all` reports ltc3309a OK (word/number coverage 99.9/100.0%, unchanged; geometry 37 / 0 / 1 / 91). `check_llm_fidelity.py`: ltc3309a has 0 spec-table failures and the numeric subset is True. `relocate_images.py --check ltc3309a`: OK. `check_struct_tables.py`: unchanged. `unittest` test_validate / test_llm_compact / test_struct_tables: OK (64 tests).
`ltc3309a.llm.md` was regenerated with `tools/llm_compact.py ltc3309a`. Every summary claim in `reports/llm/summaries/ltc3309a.md` was re-checked against the corrected md (p1-p4, p9, p11, p12); none needed a change.

Not changed / open:
- Repo-wide conventions were kept: hyphen for the en dash (–40°C, –1.5), Greek μ next to µ, `˚` (U+02DA) in the p2 temperature ranges normalized to `°`, and running headers/footers omitted, including the p25 'Information furnished by Analog Devices…' disclaimer and the p26 copyright line.
- p24 notes 1 and 4-6 are cut off at the right edge in the PDF itself ('OPENING N', 'HEAT F', 'MUST LOCATED', 'OPTIONAL CORN'); the md keeps them truncated as printed.
- p11 'start-up' and p13 'soft-start' are hyphenated at line ends in the PDF; the md hyphenation was kept.
- Structure-only oddities: `#### Overtemperature Protection` at H4 while sibling subsections are H3 (p12), bold `###` headings on p13, the p8 scope channel labels only inside the descriptions.
- Figure descriptions are still AI text. They now agree with the drawings on connections, labels and dimension meanings, but approximate curve levels (for example TA01b "approximately 80% at 0.001A", G06 "1.96 MHz at 2.25V") are estimates. Read values from the image/PDF.

### ltc3313 full page-by-page review (2026-10-26)

Scope: all 29 PDF pages of `ltc3313.pdf`. For each page: rendered image (`tools/review/render_pages.py`, plus 170-300 dpi crops of the schematics, the block diagram, the scope plots and the rotated p27 package drawing), `pdftotext -layout`, PyMuPDF spans (sub/superscripts, glyphs), and a word-level diff of the PDF text against the `{N-1}` section of `output/ltc3313/ltc3313.md`. The EC tables (p3, p4) match the PDF cell by cell, including the ● column and MIN/TYP/MAX positions. Abs Max and the order tables (p2), Tables 1-6 (p13-p16), the p27 dimension table, Revision History (p28) and Related Parts (p29) were checked row by row.
94 new fixes, all `ltc3313-p*` ids in `fixes.json` (9 medium, 85 low). Description fixes have two entries each (`-alt` for the image alt text, `-desc` for the repeated paragraph). `replay_fixes.py` reproduces the md exactly.

| Page(s) | Finding | Fix ids (prefix) | Severity |
|---|---|---|---|
| 1 | Part number title 'LTC3313' was missing; the md started at the subtitle | `ltc3313-p1-title-missing` | medium |
| 10 | Block diagram bullet list had broken bold markers, invented a 'FAULT pin', called SSTT 'Supply Temperature', SENSE+/SENSE- 'pins', connected SLOPE COMP to FB and MODE/SYNC to a resistor, and omitted ITH, R_C/C_C, the 10µA source, the V_TEMP buffer and the PGOOD comparators. Rewritten from the drawing | `ltc3313-p10-block-diagram-description` | medium |
| 23, 24 | TA04/TA05 descriptions invented 'full-bridge' and 'single-phase rectifiers' (TA04), a 2x2 grid, grounded slave ITH/FB/SSTT pins and slave MODE/SYNC driven by the master SW (TA05). Rewritten from the drawings | `ltc3313-p23-ta04-*`, `ltc3313-p24-ta05-*` | medium |
| 26 | TA08 had only an 'Image:' placeholder (no image file was ever extracted), the running header as H1 and the page footer. Replaced by a description written from the drawing, marked as such, plus the drawing number | `ltc3313-p26-*` | medium |
| 27 | Dimension table: D, E, D1, E1, e, H1, H2 are NOM values and aaa-fff MAX values (md had all under MIN). The package drawings were missing and no image exists; their printed labels are now listed by view | `ltc3313-p27-dimension-table-columns`, `ltc3313-p27-drawing-labels` | medium |
| 8 | Scope descriptions G25-G30: I_L is the inductor current, not the load current; invented '200mA peak' (200mA is I_LOAD); SW in pulse-skipping is not a square wave; the load-release overshoot was missing. `22µF ×6` as printed | `ltc3313-p8-g2*`, `ltc3313-p8-g3*` | low |
| 1, 13, 16, 19-22, 25, 29 | Schematic/figure descriptions contradicted the drawings: TA01a (FB divider, 47µF ×3, missing parts), Fig 1 (C_FF across R_A, not to ground), Fig 2 (RT on the R3/R4 node), Fig 3 (split axes, one solid line), Fig 4 (invented C_CS/CS pin, R_T 'temperature sensor'), TA02 (empty alt, now described), TA03 (PGOOD 100k 'to ground', 5.49k/1500pF on every phase), TA06/TA07 (value lists without connections), TA09 (178k is RT, not feedback) | `ltc3313-p1-ta01a`, `ltc3313-p13-fig1`, `ltc3313-p16-fig2`, `ltc3313-p19-fig3`, `ltc3313-p20-fig4`, `ltc3313-p21-ta02-*`, `ltc3313-p22-ta03-*`, `ltc3313-p25-ta0*`, `ltc3313-p29-ta09` | low |
| 1, 5-7 | Curve descriptions: TA01b efficiency 'starts at 100% at 0A' and power loss 3.6W (about 2.8W); G01 15A line dotted; G02 2.5V curve turns down; G03-G08 'vertical line indicating f_SW' (it is a text label); G09, G12, G13, G18, G19 shapes and start points | `ltc3313-p1-ta01b-*`, `ltc3313-p5-*`, `ltc3313-p6-g*`, `ltc3313-p7-g18/g19-desc` | low |
| 1, 7, 13, 16, 19-26, 29 | Drawing numbers missing as text: TA01a (×2, printed twice), G18-G24 (only inside the AI text), F01-F04, TA02, TA05, TA08, TA09; inductor notes on TA02 and TA09; Figure 1, 3, 4 captions bolded like Figure 2 | `*-drawing-number*`, `*-caption`, `ltc3313-p21-ta02-desc-labels`, `ltc3313-p29-ta09-labels` | low |
| 11, 12, 13, 18 | Paragraphs split at the column break were rejoined ('good EMI / performance', 'thermal design / consideration', 'The highest / switching frequency', 'FB pin / voltage') | `*-column-split` | low |
| 1, 9, 11, 15-19, 25 | As printed: LTC®3313 not bold, curly apostrophes (LTC3313’s ×4, comparator’s), `10µA`/`1µs`/`125µs` without spaces, Eq (10) t_SS/C_SS, I_VALLEY(MAX) subscript, Table 6 V_IN, `22µF ×3`/`×2` | `ltc3313-p1-ltc-not-bold`, `*-curly-apostrophe`, `ltc3313-p9-sstt-10ua`, `ltc3313-p17-*`, `ltc3313-p18-*`, `ltc3313-p19-ivalley-max-subscript`, `ltc3313-p16-table6-vin-space*`, `ltc3313-p25-*-as-printed` | low |

No error found on p2 (the earlier pinout fixes still hold), p3, p4, p14 (the earlier Wurth fix holds) or p28.
After the fixes: `validate.py --all` reports ltc3313 OK (word/number coverage 99.7/100.0%; geometry 44 / 0 / 0, 0 table issues). `check_llm_fidelity.py`: ltc3313 has 0 spec-table failures and the numeric subset is True. `relocate_images.py --check ltc3313`: OK (45 images). `check_struct_tables.py`: unchanged. `unittest` test_validate / test_llm_compact / test_struct_tables: OK (64 tests).
`ltc3313.llm.md` was regenerated with `tools/llm_compact.py ltc3313`. Every summary claim in `reports/llm/summaries/ltc3313.md` was re-checked against the corrected md (p1-p4, p11, p16, p18); none needed a change.

Not changed / open:
- p26 (TA08) and p27 (package drawings) have no image in `img/`: Datalab did not extract them. The md now carries a description / label list marked as written from the PDF drawing; extracting those images would need a new conversion or a rendered crop.
- Repo-wide conventions were kept: hyphen for the en dash (–40°C, –0.3V), Greek μ next to µ, and running headers/footers omitted, including the p28 'Information furnished by Analog Devices…' disclaimer and the p29 copyright/date footer. The p1 FEATURES list prints its first five items in bold; the md does not bold them.
- p15 'X5R or X7R type capacitors' starts the right column; it is ambiguous whether it continues the previous paragraph, so the paragraph break was kept. Same for p19 'In normal operation…'.
- Structure-only oddities: typical-application titles on p21-p24 and p29 are plain text while p25/p26 are bold; label dumps under the p8 and p25 figures; `## LTC3313` running header kept on p2.
- Figure descriptions are still AI text (some rewritten by hand from the drawings). They now agree with the drawings on connections, labels and dimension meanings, but approximate curve levels (for example G10 '~14 mΩ to ~7.5 mΩ', G12 'about 23 μA') are estimates. Read values from the image/PDF.

### ltc3315a full page-by-page review (2026-10-26)

Scope: all 26 PDF pages of `ltc3315a.pdf`. Each page was checked as a rendered image (`tools/review/render_pages.py`), as `pdftotext -layout` output and as PyMuPDF words/spans (sub/superscripts, positions in the rotated p23 table and the rotated p24 labels), all compared with the `{N-1}` section of `output/ltc3315a/ltc3315a.md`. The EC tables (p3, p4) match the PDF cell by cell, including the ● column and the MIN/TYP/MAX positions. Also checked row by row: Abs Max and the pinouts (p2), the order tables (p3), Table 1 and Table 2 (p16), the LQFN dimension table (p23), Revision History (p25) and Related Parts (p26).
82 new fixes, all `ltc3315a-p*` ids in `fixes.json` (5 medium, 77 low). Description fixes have two entries each: `-alt` for the image alt text and `-desc` for the repeated paragraph. `replay_fixes.py` reproduces the md exactly.

| Page(s) | Finding | Fix ids (prefix) | Severity |
|---|---|---|---|
| 1 | The part number title 'LTC3315A' was missing; the md started at the subtitle | `ltc3315a-p1-title-missing` | medium |
| 11 | Pin label `PGGOOD 5, A1` (PDF: PGOOD). The block diagram paragraph had FB going through a resistor to G_M, V_IN pins as 'outputs', 'a 0.5V reference and a 0.5V reference', and MODE DETECTION fed by the references. It omitted the OR gate enabling OSCILLATOR/OT detect, the 180° inverter, the 0.55V/0.49V PGOOD comparators and the open-drain NMOS. Rewritten from the drawing | `ltc3315a-p11-pin-label-pgood`, `ltc3315a-p11-block-diagram-*` | medium |
| 23 | LQFN dimension table: D, E, D1, E1, e, H1, H2 are NOM values (word positions in the rotated table); the md had them under MIN | `ltc3315a-p23-dimension-table-nom-column` | medium |
| 24 | WLCSP drawing number `PKG-00000000` placeholder; the PDF prints `PKG-006559` | `ltc3315a-p24-pkg-number` | medium |
| 1, 20-22, 26 | Schematic descriptions contradicted the drawings. TA01a: EN1/EN2 'connected to VIN', f_SW 'connected to MODE/SYNC', missing 33µF/22µF. TA02: MODE/SYNC 'to ground', feedback R/C 'in parallel to ground', broken bold markers. TA03-TA06: values without connections, missing 1µF 0201 (TA04) and feed-forward caps (TA05/TA06). TA07: invented cross-connection of the outputs, while the PDF shows V_OUT1 → 169k/100k/0.1µF → EN2 sequencing. All were rewritten from the drawings | `ltc3315a-p1-ta01a-*`, `ltc3315a-p20-ta02-description`, `ltc3315a-p2[12]-ta0*-description`, `ltc3315a-p26-ta07-*` | low |
| 8, 9 | G25-G31 descriptions contained the Chinese word '参数', `fsw`, `uH`. Scope descriptions G32-G37: the Burst Mode pulses were placed during the load step or start-up ramp (they occur at light load / after the ramp), the overshoot at load release and the printed 5A/µs were missing, and I_L was only a 'small initial spike' | `ltc3315a-p8-g2*`, `ltc3315a-p8-g3*`, `ltc3315a-p9-g3*` | low |
| 14, 18, 19, 24 | Figure 1: C_FF is across R2, not R1, and FB is not grounded. Figure 3 layout: an invented pin 18, 'C1N1/C1N2', 'input inductors', and the Kelvin note misread as 'R1, R3, and R4'. Figure 4: θ_CB/θ_BA meanings. WLCSP views: 0.40 REF is the C-D row pitch; the end-view ball diameter/pitch values were misassigned and the coplanarity was placed at the top of the package | `ltc3315a-p14-fig1-*`, `ltc3315a-p18-fig3-*`, `ltc3315a-p19-fig4-desc`, `ltc3315a-p24-wlcsp-*` | low |
| 1, 5-7 | Curve descriptions: TA01b turns down above 1A; G05 is not monotonic; G09 'especially BOTH BUCKS'; G15 peak at 0.5-1A, not 100-200mA; G17 line styles | `ltc3315a-p1-ta01b-*`, `ltc3315a-p5-g05-*`, `ltc3315a-p6-g09-*`, `ltc3315a-p6-g15-*`, `ltc3315a-p7-g17-*` | low |
| 1, 8, 9, 14, 17-24, 26 | Drawing numbers added as text: 3315A TA01a/TA01b/TA02-TA07, 3315ab G25-G37, F01-F04, LQFN 12 0618 REV B (some were only inside the AI text). Figure 1-4 captions bolded as printed | `*-drawing-number*`, `*-caption-bold`, `*-desc` | low |
| 4, 12, 16, 18, 19 | Paragraphs split at the column break were rejoined (Note 2, start-up delay, C_OUT bandwidth, PCB item 3, θ_JA vias) | `*-column-split`, `ltc3315a-p18-pcb-list-item3` | low |
| 2, 3, 5, 10, 12-14, 16-18 | As printed: curly apostrophes (buck’s ×2, regulator’s ×3, LTC3315A’s ×2), the G06 title V_IN subscript, no trailing comma after ΨJB = 15°C/W, flat order-note bullets, PCB Considerations as an H3 subsection with a numbered 1-4 list | `*-curly-apostrophe*`, `ltc3315a-p5-g06-title-vin-subscript`, `ltc3315a-p2-wlcsp-thermal-trailing-comma`, `ltc3315a-p3-order-*`, `ltc3315a-p17-pcb-considerations-heading-level`, `ltc3315a-p18-pcb-list-numbering` | low |

No error found on p15 or p25. The earlier p3/p4 EC fixes, p2 ball map and p16 Würth fixes still hold.
After the fixes: `validate.py --all` reports ltc3315a OK, with word/number coverage going from 99.8/99.8% to 99.8/100.0% (p23 now 100%) and 0 table issues. `check_llm_fidelity.py`: ltc3315a has 0 spec-table failures and the numeric subset is True. `relocate_images.py --check ltc3315a`: OK (54 images). `check_struct_tables.py`: unchanged. `unittest` test_validate / test_llm_compact / test_struct_tables: OK (64 tests).
`ltc3315a.llm.md` was regenerated with `tools/llm_compact.py ltc3315a`. Every summary claim in `reports/llm/summaries/ltc3315a.md` was re-checked against the corrected md (p1-p4, p12, p13); none needed a change.

Not changed / open:
- Repo-wide conventions were kept. The md uses a hyphen or minus sign (−) where the PDF prints an en dash (–40°C, –0.3V), and Greek μ appears next to µ. Running headers/footers are omitted, including the p25 'Information furnished by Analog Devices…' disclaimer and the p26 copyright/date footer. The repeated `## OPERATION` / `## APPLICATIONS INFORMATION` page headers are kept.
- Structure-only oddities: the typical-application titles on p20/p21 are plain text while those on p22/p26 are `###` headings; the p8 graph titles are LaTeX and not bold, unlike p7; the p4 EC table has its own ● column for Power Good and Oscillator but not for the first rows; `- NOTES:` is a bullet on p23. Paragraphs split by a figure at the column break (p14 'helps cancel / the pole', p17 'this threshold can / be adjusted') were left split, as were the page-break splits on p15/p16 and p17/p18.
- Figure descriptions are still AI text, and several were rewritten by hand from the drawings. They now agree with the drawings on connections, labels and dimension meanings, but approximate curve levels (for example TA01b '~80% at 1mA', G06 '1.96 MHz at 2.25V') are estimates. Read values from the image/PDF.

### max31730 full page-by-page review (2026-10-26)

Scope: all 48 PDF pages of `max31730.pdf`. Each page was checked as a rendered image (`tools/review/render_pages.py`, plus 250-300 dpi crops of the typical application circuits, the timing diagrams and Figure 4), as `pdftotext -layout` output and PyMuPDF text (curly apostrophes, sub/superscripts), and with a per-page word/number multiset diff between the PDF text and the `{N-1}` section of `output/max31730/max31730.md`. The EC, Recommended and I2C AC tables (p2-p4) match the PDF cell by cell, including MIN/TYP/MAX positions. Also checked row by row: Abs Max and thermal (p2), the pin description (p6, p7), Tables 1-17, the register map (p22-p24), every register bit table (p24-p44: access row, field row, weight row, Bit 7/Bit 0 positions, factory default), ordering/package information (p47) and revision history (p48).
89 new fixes, all `max31730-p*` ids in `fixes.json` (23 medium, 66 low). Description fixes have two entries each: `-alt` for the image alt text and `-desc` for the repeated paragraph. `replay_fixes.py` reproduces the md exactly.

| Page(s) | Finding | Fix ids (prefix) | Severity |
|---|---|---|---|
| 6 | Pinout description said the µMAX is a 12-pin package with pins 1-12 (the drawing has 10 pins); TDFN body label 'MA31730' noted as printed | `max31730-p6-pinout-10pin-*` | medium |
| 8 | Block diagram description listed 'DXP1, DXP2, DXP3' as both inputs and outputs, never named DXN1-DXN3 and called the sensors diodes. Rewritten from the drawing (diode-connected PNPs, input selector into MUX, current source, REF, ADC, register bank, ALARM to THERM, SMBus/I2C interface) | `max31730-p8-block-diagram-*` | medium |
| 19 | Figure 4 description had the PNP emitter on DXN and base on DXP; the drawing (and the text) has emitter on DXP, base on DXN | `max31730-p19-fig4-*` | medium |
| 25-41 | Register bit tables: 'Bit 0' on a separate row under the first bit column (01h-07h, 10h), under a middle column (13h, 1Bh, 1Ch, 20h, 33h, 36h, 40h, and 'Bit 7' in the label column for 13h/14h), or in a spurious 10th column (32h). The PDF prints Bit 7 under the first and Bit 0 under the last bit column. 14h: 'See Table 8' spans the bit columns, not the label column | `max31730-p2[5-8]-reg*`, `max31730-p3[3-8]-reg*-bit0-column`, `max31730-p41-reg*` | medium |
| 1, 5, 10, 11, 46 | Figure descriptions: typical application circuits rewritten from the drawing (shared DXN on µMAX, filter capacitors, ADD resistor, THERM pullup); toc03 'slight increase' (curves bend up at the hot end); toc04 estimated error range removed; Figure 1 had empty alt text (shaded = slave-transmission cells listed); Figure 2/3 descriptions contradicted their printed legends (Figure 3 was a copy of Figure 2); Figure 5 traces called layers and trace width missing | `max31730-p1-typ-app-*`, `max31730-p5-toc0*`, `max31730-p10-fig1-alt`, `max31730-p11-fig*`, `max31730-p46-fig5-*` | low |
| 11 | Figure 2/3 legends: 'R/W' printed with an overbar on W | `max31730-p11-fig*-rw-overbar` | low |
| 45 | Unused Diode Channels: DXP_/DXN_/THERM wrapped in backtick code spans, so the overline `<span>` showed as literal HTML | `max31730-p45-unused-channels-no-code-spans` | low |
| 1 | THERM in the General Description was bold; the PDF only overlines it | `max31730-p1-therm-not-bold` | low |
| 11-14 | Paragraphs split at the column break rejoined (ARA 'alert still / exists', 'temperature data / format', 'The Reference / Temperature', 'continuous-conversion mode. / In standby mode') | `*-column-split` | low |
| 3-47 | Heading levels as printed: teal section titles as H2 (I2C AC EC, Pin Description, Register Map ×3, Chip Information), bold black subsections as H3 (Temperature Channel Enable, Highest Temperature ×2, Thermal-Limit, Configuration, THERM Mask, Beta Compensation, PCB Layout); bold markers removed from Pin Description (continued), Status Register Functions and 12 register titles (24h-31h, 44h-51h) | `*-heading-*` | low |
| 4-48 | As printed: curly apostrophes (SCL’s, byte’s, registers’, channel’s ×2, cable’s, Integrated’s), 'tolerence' (Table 17 note), PCB Layout as a 1)-4) list without bullets, Table 1/2/9 (continued)/10/12/13 captions bold like Tables 3-8, Figure 5 caption not bold like Figures 1-4 | `*-curly-apostrophe*`, `max31730-p46-*`, `*-caption-*` | low |

No error found on p2, p3 (apart from the heading level), p7 (apart from the heading), p9 (apart from the apostrophe), p16, p21, p27, p29-p31, p34, p35 (apart from headings), p39, p40, p42 or p43-p44 bit tables. The earlier THERM overbar, DXN_ and p35/p43 Bit 0 fixes still hold.
After the fixes: `validate.py --all` reports max31730 OK (word/number coverage 99.9/100.0%, 0 table issues; p46 went from 99.5% to 100% once 'tolerence' and the '- 1)' list markers were fixed). `check_llm_fidelity.py`: max31730 has 0 spec-table failures and the numeric subset is True. `relocate_images.py --check max31730`: OK (12 images). `check_struct_tables.py`: unchanged (max31730 23 loose rows, 0 misplaced fields). `unittest` test_validate / test_llm_compact / test_struct_tables: OK (64 tests). `reports/validation/SUMMARY.md` now lists all datasheets again (the committed copy had a single row).
`max31730.llm.md` was regenerated with `tools/llm_compact.py max31730`. Every summary claim in `reports/llm/summaries/max31730.md` was re-checked against the corrected md (p1-p3, p7, p8, p14, p45); none needed a change.

Not changed / open:
- Manufacturer inconsistencies kept as printed: register 18h's bit table is labeled '1Ch' (p31); 14h says 'See Table 8' (the ideality table is Table 9); 14h is titled 'Customer Ideality Factor'; 51h shows factory default 01h but all-zero bits; Table 12 title 'and1Ch'; Table 5/13h EXTRANGE text (p14) says logic 1 selects +127.9375°C while the 13h table (p28) says 0 = +127.9375°C (default), 1 = +191.9375°C; the TDFN pinout body label 'MA31730'.
- Repo-wide conventions kept: LaTeX for some formulas, units and symbols (`$\mu$ MAX`, `$t_{LOW}$`, p4 notes, toc axis labels); the PDF's 'º' (U+00BA) in the register-table '°C' row labels rendered as '°'; hyphen-minus for negative values as printed; Greek μ and micro µ both present. Register titles remain H4 under the Register Map section, although the PDF prints them in the same bold style as the H3 subsections.
- Paragraphs interrupted by a figure were left split (p19 'Note that if beta compensation is enabled, the' / Figure 4 / 'series resistance...'), as in earlier reviews.
- Figure descriptions are still AI text (several rewritten by hand from the drawings). Curve descriptions give shapes only; read values from the image/PDF.

### ad5593r full page-by-page review (2026-10-26)

Scope: all 47 PDF pages of `ad5593r.pdf`. Each page was checked as a rendered image (110-200 dpi pages plus 220-900 dpi crops of the block diagram, the pinouts, Figure 35, the I2C sequence drawings, the bit maps and the package drawings), as `pdftotext -layout` output and PyMuPDF words/spans (positions, fonts, sub/superscripts), and with a per-page word/number multiset diff between the PDF text and the `{N-1}` section of `output/ad5593r/ad5593r.md`. Table 2 (p3-p5) and Table 3 (p6) match the PDF cell by cell, including the Min/Typ/Max/Unit positions. Also checked row by row: Abs Max and Table 5/6 (p7), the pin table (p8), Tables 8-10 (p28-p29), every bit-description table (Tables 11-34, p29-p45), the ordering guide and evaluation boards (p47).
172 new fixes, all `ad5593r-p*` ids in `fixes.json` (23 medium, 149 low). Description fixes have two entries each: `-alt` for the image alt text and `-desc` for the repeated paragraph. `replay_fixes.py` reproduces the md exactly.

| Page(s) | Finding | Fix ids (prefix) | Severity |
|---|---|---|---|
| 1 | Part number title 'AD5593R' was missing | `ad5593r-p1-title-missing` | medium |
| 8 | WLCSP ball map described as 'Pin 1' to 'Pin 16' instead of balls A1-D4; drawing numbers 003/004/201 called pins | `ad5593r-p8-fig5-wlcsp-ball-map`, `ad5593r-p8-fig3-*`, `ad5593r-p8-fig4-*` | medium |
| 19 | Figure 35 ADC input structure: 5.8pF placed after S1 on the U1 output, 300Ω before the 23.1pF capacitor, S1/S2/S3 roles wrong. Rewritten from the drawing | `ad5593r-p19-fig35-adc-input-structure` | medium |
| 21, 22 | Figures 37-39: invented pointer byte '9100000000000000', master acknowledging each bit, missing stop/start between the write and read transactions; Figure 38 was a copy of 37; Figure 39 frames 3/4 swapped and note 1 on the wrong frame. Rewritten from the drawings | `ad5593r-p21-fig37-*`, `ad5593r-p21-fig38-*`, `ad5593r-p22-fig39-*` | medium |
| 24 | Figure 41 table lost the printed byte values 0b1010XXX / 0bXXXXXXX ('DACADDRESS' as printed), an A field and the overbars | `ad5593r-p24-fig41-*` | medium |
| 33 | GEN_CTRL_REG bit map: description had [6:3] RESERVED, [2] DAC_RANGE, [1] ADC_RANGE, [0] ALL_DAC; the PDF has [6] ALL_DAC, [5] ADC_RANGE, [4] DAC_RANGE, [3:0] RESERVED | `ad5593r-p33-gen-ctrl-bitmap-*` | medium |
| 46 | Package descriptions read max/nom/min stacks as separate top/bottom body sizes ('5.10 x 6.40 mm body with 4.90 x 6.40 mm pin pitch', '3.10 x 3.10 top / 3.00 x 3.00 bottom', '2.000 / 1.960'); the WLCSP label list carried the LFCSP '0.50, 0.40, 0.30'; TSSOP end-view dimensions, pin labels and the date codes 09-03-2013-A / 10-17-2012-B were missing | `ad5593r-p46-fig4*-dimensions`, `ad5593r-p46-fig4*-labels`, `ad5593r-p46-fig4*-drawing-id*` | medium |
| 47 | Marking code DM6 was on the WLCSP row; the PDF prints it on the AD5593RBCPZ-RL7 (LFCSP) row | `ad5593r-p47-marking-code-row` | medium |
| 1, 9-13, 18, 20, 25, 27, 37, 42, 44, 45 | Figure descriptions: block diagram (invented 'SW', no sequencer/T/H), Figure 6/8 INL 'positive slope', Figure 12 -6 dB 'at 10 MHz', Figures 13-17 shapes and glitch levels, Figures 20/21 two overlaid curves, Figures 26/27 curves are DAC codes, Figures 25/29 'log-log' (NSD axis is linear), Figures 24/28 p-p estimates, Figure 34 '035' axis label, Figure 36 frame bits, Figure 42 Step 3 and 'SCL line', Figure 43 RESET overbar, bit-map labels/names (GPIO_CONFIG [7:4], open-drain note, DAC_WRITE/DAC_READBACK, 12 zeros for 11 bits) | `ad5593r-p1-fig1-*`, `ad5593r-p9-*`, `ad5593r-p1[0-2]-fig*`, `ad5593r-p18-fig34-*`, `ad5593r-p20-fig36-*`, `ad5593r-p25-fig42-description-*`, `ad5593r-p27-fig43-*`, `ad5593r-p37-*`, `ad5593r-p42-*`, `ad5593r-p44-*`, `ad5593r-p45-*` | low |
| 2, 23, 25 | Spurious table separator rows (revision history, Figure 40); Figure 42 header row repeated the STEP1 data, last A/A̅ lost its first A; Figure 40 W overbar | `ad5593r-p2-revision-history-stray-separator`, `ad5593r-p23-fig40-*`, `ad5593r-p25-fig42-header-row`, `ad5593r-p25-fig42-final-ack-nack` | low |
| 19-25, 28 | Paragraphs split at the column break rejoined (reset, 'transi-/tions', 'can then/follow', 'input and output,/the primary', 'and setting/the LDAC', 'repeats the/sequence'); p28 'Table 10 shows…' paragraph moved back to the left column order | `*-column-split`, `ad5593r-p28-reading-order` | low |
| 2-47 | Heading levels as printed: blue section titles (repeated on every page) H2, black bold caps subsections H3, black bold title-case subsections and register titles H4; all TERMINOLOGY entries H3; '85 KΩ PULL-DOWN PINS' as printed | `*-heading-level`, `ad5593r-p14-term-*`, `ad5593r-p15-term-*`, `ad5593r-p26-85k-pulldown-heading` | low |
| 14, 19, 26, 46 | As printed: ellipsis U+2026 in the code transitions, I/Ox and I/O0 without subscripts, '250 μs', '3 mm × 3 mm' in the Figure 45 caption | `ad5593r-p14-ellipsis-*`, `ad5593r-p*-io-not-subscript-*`, `ad5593r-p26-250us`, `ad5593r-p46-fig45-caption-times` | low |

No error found on p3, p4, p5 (Table 2), p17, p29-p32, p34-p36, p38-p41, p43 (apart from the repeated heading levels). The earlier ad5593r fixes (f_IN header row, Table 18 rows, RESET overbars, 'both and input', ESI, Figure 42 binary values, removed curve tables) still hold.
After the fixes: `validate.py --all` reports ad5593r OK (word/number coverage 100.0/99.8%, was 99.9/99.8%; geometry 132 / 0 / 5, 0 table issues). The remaining number misses are tokenization artifacts: p15 '4' from the LaTeX ¼/¾ fractions, p19 '-0.5' from '−(0.5 / V_REF)'. `check_llm_fidelity.py`: ad5593r has 0 spec-table failures and the numeric subset is True. `relocate_images.py --check ad5593r`: OK (71 images). `check_struct_tables.py`: unchanged (32 tables, 1 loose row, 0 misplaced fields). `unittest` test_validate / test_llm_compact / test_struct_tables: OK (64 tests).
`ad5593r.llm.md` was regenerated with `tools/llm_compact.py ad5593r` (the section index now lists the H2 sections at their printed level). Every summary claim in `reports/llm/summaries/ad5593r.md` was re-checked against the corrected md (p1, p3-p6, p8, p17, p18, p20, p26); none needed a change.

Not changed / open:
- Manufacturer errata kept as printed: Table 2 SNR second row 'VDD = 5.5 V' (the SINAD/THD/SFDR rows use 3.3 V); p18 'Calculate the input current for buffered mode' twice (the second is unbuffered), 'Switch S2 is closed' for both modes, 'the voltage that on'; p19 'both and input'; Figure 41 '0b1010XXX' / '0bXXXXXXX' with 7 bit positions and 'DACADDRESS'; Figure 38 'ACK. BY MASTER' before the stop; Table 19 ADC_RANGE text 'ADC gain is 0 V to VREF'.
- Repo-wide conventions kept: hyphen-minus for negative values, LaTeX for formulas and some units (`$\mu$`, `$\Omega$`, `\frac{1}{4}`), `<b>` on the Table 2 section rows (not bold in the PDF), table captions sometimes bold or italic, the Table 7 'Pin No.' header as two rows, the p1 disclaimer and p47 copyright/address footer omitted. The bit-map images on p31 and p45 also carry a transcription of their bit rows below the image.
- Paragraphs split at page breaks (p22/p23 'write to the appropriate register and / set the corresponding bit') were left split, as in earlier reviews. 'Reset: 0x…, Name: …' lines are bold in the PDF and plain in the md.
- Figure descriptions are still AI text (many rewritten from the drawings). Curve descriptions give shapes only; the remaining approximate levels (for example Figure 18/19 '2.43 V'/'2.56 V') are estimates. Read values from the image/PDF.

### ad5711r-ad5710r full page-by-page review (2026-10-26)

Scope: all 60 PDF pages of `ad5711r-ad5710r.pdf`. The review ran across two sessions: p1-p31 in the first, p32-p60 in the second, which also re-checked the uncommitted p32-p36 edits the first session left behind. Each page was checked four ways: as a rendered image (`tools/review/render_pages.py`, plus 230-400 dpi crops of the block diagram, timing diagrams, the ball map, Figures 55-76, every register bit map and the outline drawing); as `pdftotext -layout` output; as PyMuPDF words/spans (positions, fonts, sizes, colors, sub/superscripts); and with a per-page word/number multiset diff between the PDF text and the `{N-1}` section of `output/ad5711r-ad5710r/ad5711r-ad5710r.md`. Also checked cell by cell or row by row:
- spec tables: the DC/AC specification tables (p4-p8), Table 4/5 timing (p9-p10), Abs Max and thermal (p11), the ball table (p12);
- other tables: Tables 10-16 (p25-p39), Table 17 register summary (p40-p41; each field against its PDF bit column, plus Reset/Access);
- every register bit map and bit-description table (Tables 18-50, p42-p59; bit values against the Reset value, bracket ranges), and the ordering guide (p60).
226 new fixes, all `ad5711r-ad5710r-p*` ids in `fixes.json` (34 medium, 192 low). Description fixes have two entries each: `-alt` for the image alt text and `-desc` for the repeated paragraph. `replay_fixes.py` reproduces the md exactly.

| Page(s) | Finding | Fix ids (prefix) | Severity |
|---|---|---|---|
| 1 | Part number title 'AD5711R/AD5710R' was missing. Block diagram description had IOUT-only outputs, an invented VDD, and MUX inputs as pins. Rewritten from the drawing | `ad5711r-ad5710r-p1-title-missing`, `ad5711r-ad5710r-p1-fig1-*` | medium |
| 9, 10, 12 | Figure 2 description gave wrong meanings for most timing parameters; Figure 4 had one LDAC pulse and wrong t_L1-t_L4 definitions; Figure 5 ball map used 'Pin 1'-'Pin 5' instead of balls A1-E5. Rewritten from the drawings and Tables 4/5/8 | `ad5711r-ad5710r-p9-fig2-description`, `ad5711r-ad5710r-p10-fig4-description`, `ad5711r-ad5710r-p12-fig5-*` | medium |
| 24, 25, 29 | Figure 55 DAC channel block diagram (REFERENCE_CONTROL_0/CHN_VMODE_EN on the wrong blocks, missing REF/buffer/switch); Figure 56 mode-switching diagram ('not recommended' invented, power-down states missing); Figure 58/59 flowcharts (invented YES branches, missing loops, field names) | `ad5711r-ad5710r-p24-fig55-*`, `ad5711r-ad5710r-p25-fig56-*`, `ad5711r-ad5710r-p29-fig5*-flowchart` | medium |
| 32, 33, 36 | Figures 66-70, 74, 75: the AI text put the write data/instruction on SDO and the read data on SDI; SDO Z and SDI DON'T CARE phases were missing. Rewritten from the drawings | `ad5711r-ad5710r-p32-fig6*`, `ad5711r-ad5710r-p33-fig*`, `ad5711r-ad5710r-p36-fig7*` | medium |
| 35, 38 | Figure 73 rewritten with the address-pin straps (U0 to U3) as drawn. Figure 76 had SDI driving the ADuCM320 and SDO driven by it; the PDF has P0.2/MOSI0 → SDI and SDO → P0.1/MISO0 | `ad5711r-ad5710r-p35-fig73-*`, `ad5711r-ad5710r-p38-fig76-*` | medium |
| 43, 54, 56, 58 | Bit-map descriptions. Figure 79: 'Bits 7-3' / 'Bits 2-0', drawn as 7-2 / 1-0. Figure 101/102: invented [15:8]/[7:0] sub-brackets, and Figure 102 named after its field. Figure 104: reserved field called '3-bit', drawn as 7-bit. Figure 105/108 named after their fields | `ad5711r-ad5710r-p43-fig79-*`, `ad5711r-ad5710r-p54-fig10*`, `ad5711r-ad5710r-p56-fig10*`, `ad5711r-ad5710r-p58-fig108-*` | medium (p43, p54), low |
| 60 | The outline drawing (vector, no image) was only a title placeholder; its printed dimension stacks, view labels and drawing numbers PKG-008029 / 03-02-2023-A were added. The running header ('Data Sheet', 'AD5711R/AD5710R', rule) and footer ('analog.com' run into 'Rev. C \| 60 of 60') were in the md on this page only and were removed | `ad5711r-ad5710r-p60-outline-drawing-description`, `ad5711r-ad5710r-p60-running-header-removed`, `ad5711r-ad5710r-p60-footer-removed` | medium, low |
| 40, 41 | Table 17 rows carried 12 (p40) and 7 (p41) empty cells after Access; on p41 the bit names were split with `<br>` at different points than printed ('MI_SEL_CH<br>_3' for 'MI_SEL_CH_/3'). Empty columns removed, names joined; every field re-checked against the PDF bit columns | `ad5711r-ad5710r-p40-table17-empty-columns`, `ad5711r-ad5710r-p41-table17-*` | low |
| 46 | Figure 87-89 description paragraphs appeared twice | `ad5711r-ad5710r-p46-fig8*-duplicate-description` | low |
| 13-20, 30, 31, 49 | Curve/timing descriptions: legends, victim/attacker channels, colors, linear axes, removed estimated levels (Figures 6-53), Figure 60-65 traces (no SCLK/LDAC traces where none is drawn), Figure 93 brackets | `ad5711r-ad5710r-p1[3-9]-fig*`, `ad5711r-ad5710r-p20-fig*`, `ad5711r-ad5710r-p3[01]-fig6*`, `ad5711r-ad5710r-p49-fig93-*` | low |
| 13, 15, 26, 30, 31, 37 | Overbars and subscripts as printed: LDAC/CS/RESET overbars (Option 2/4 text, Figure 61 caption, Hardware Reset), R_SENSE/T_MEAS/I_OUTx/PVDDx subscripts, TPC condition subscripts, Figure 20-22 captions | `*-overbar*`, `*-subscript*`, `ad5711r-ad5710r-p15-fig2*-caption-*`, `ad5711r-ad5710r-p37-hardware-reset-overbars` | low |
| 9, 22, 28, 32-40 | Paragraphs split at the column break rejoined (Table 4 notes, glitch impulse, hardware LDAC, CRC, device addressing, 'every CRC / code', 'for example, / ceramic', 'error flags in the / INTERFACE_STATUS_A'). p37: the software reset subsection moved after Hardware Reset (PDF column order) | `*-column-split`, `ad5711r-ad5710r-p9-table4-notes-split`, `ad5711r-ad5710r-p37-reset-reading-order-heading-level` | low |
| 2-60 | Heading levels as printed: blue section titles H2 (TOC, Revision History, Specifications, Abs Max, Theory of Operation, DAC Core Functions, Digital Interface, Applications Information, Registers, Outline Dimensions); black bold caps subsections H3; title-case subsections and all register titles H4 (some were H3 or H5) | `*-heading-level` | low |
| 7, 22, 28, 30, 36, 37, 57 | As printed: 'ixternal', 'the ideal . The Ideal', 'can be check', 'DAC_Ch0', 'REGISTER_ PARTIAL_ACCESS_ERR' (space after the underscore, twice on p36), 'Sofware Reset', 'affectINPUT_CH4' | `*-as-printed`, `ad5711r-ad5710r-p36-register-partial-access-err-space` | low |

No error found on p5, p6, p8 (the earlier EC table fixes still hold), p11 (apart from the heading), p27 (apart from the caption/alt), p34 (apart from the reading order of Figure 72 and its bullets), p39 (Table 16 equations), p44, p48, p51-p53, p55 or p59.
After the fixes: `validate.py --all` reports ad5711r-ad5710r REVIEW. Word/number coverage went from 99.8/99.7% to 99.9/100.0%. The low-coverage page count went from 1 to 0 (p60 had 82.4% numbers before the outline drawing description). Geometry is 155 / 0 / 15 / 247. The 2 table issues are the p5 Headroom 70/50 and Footroom 250/120 MIN > TYP rows, printed that way (see the EC review above). The remaining single-word misses are a tokenizer artifact: `normalize()` turns `$\overline{\text{LDAC}}$` into 'overlineldac', so p34/p37 lose 'ldac' because every LDAC on those pages is overlined. p22 and p39 lose 'degc' because the md writes °C in LaTeX. Other checks:
- `check_llm_fidelity.py`: 0 spec-table failures (10 tables, 731 cells); the numeric subset is True.
- `relocate_images.py --check ad5711r-ad5710r`: OK (110 images).
- `check_struct_tables.py`: 42 tables, 169 rows (ok 147, loose 19, unpaired 3), 0 misplaced bit-layout fields. Only the Table 17 rows changed, because their empty columns are gone.
- `unittest` test_validate / test_llm_compact / test_struct_tables: OK (64 tests).

`ad5711r-ad5710r.llm.md` was regenerated with `tools/llm_compact.py ad5711r-ad5710r`. Every summary claim in `reports/llm/summaries/ad5711r-ad5710r.md` was re-checked against the corrected md (p1, p4, p12, p24, p25, p28): supplies, ranges, DNL/headroom, 3ppm/°C reference, 50/25MHz SPI, WLCSP size, default high-Z IDAC, 50mA source / 10mA sink, 27:1 multiplexer. None needed a change.

Not changed / open:
- Manufacturer errata kept as printed:
  - p7 'ixternal reference'; p22 'the ideal . The Ideal'; p28 'can be check'; p30 'DAC_Ch0'.
  - p34 'LOOP__COUNT' (double underscore); p36 'REGISTER_ PARTIAL_ACCESS_ERR'; p37 'Sofware Reset'.
  - p38 'a data input signal (MISO), a data output signal (MOSI)' (named from the device side), with the ADuCM320 LDAC drawn without an overbar.
  - p48 'Channel Disabled: : VMODE' (MODE_CH_1/0); p55 'MUTLI_DAC_SEL_0' (Figure 103 caption) and 'CHannel'.
  - p57 'affectINPUT_CH4'. In Table 47 the MI_SEL rows say 'write operation on MULTI_DAC_CH does not affect…', and MI_SEL_CH_0 refers to MULTI_INPUT_SEL_CH0.
  - p57/p58 SW_LDAC_TRIG_B mentions SW_LDAC_EN_1 to SW_LDAC_EN_3, which do not exist in the register map.
  - p59 'VMODE enable register..' and the missing periods on CH5/CH0.
- Repo-wide conventions kept: hyphen-minus for printed minus signs (ordering guide '-40 to 125°C'), LaTeX for formulas and overbars, plain-text cross-references alongside `[Figure N](#)` links, the p60 Legal Terms text kept as page content. The DAC_CHn/INPUT_CHn address lists (p54, p58) are bullets in the md and plain lines in the PDF. Table 12 and Table 14 put their spanning MSB/LSB and Streaming Mode header cells in the first column of the span. The MUX_OUT_SELECT bit map (p51) also carries a transcription of its bit row below the image.
- Figure descriptions are still AI text, and many were rewritten from the drawings. Bit-map descriptions now match the drawings and reset values. Curve descriptions give shapes only; read values from the image/PDF.

### ltc2975 full page-by-page review (2026-10-26)

Scope: all 108 PDF pages of `ltc2975.pdf`. p1-p4 were reviewed in the main session; p5-p108 in seven parallel range reviews (p5-17, p18-30, p31-45, p46-60, p61-75, p76-90, p91-108) that shared one written brief (conventions below) and wrote fix batches only; the main session spot-checked each batch against the PDF (e.g. the p7 N_CS command names, p38 'Mfr_ config _dac_mode' and 'CONTROL0 ,' spacing, p53 I_OUT subscript, p66 'STATUS_MFR._SPECIFIC', p83 table headers, p101 Figure 45 '0xB8'), then applied and committed them a few pages at a time. Each page was checked as a rendered image (110 dpi page, 200 dpi halves, 200-400 dpi crops of tables, schematics, timing diagrams and the pinouts), as `pdftotext -layout` output, as PyMuPDF words/spans (positions, fonts, sizes, sub/superscripts, rotated pin labels) and with a per-page word/number multiset diff against the `{N-1}` section of `output/ltc2975/ltc2975.md`. Checked cell by cell: the EC tables (p5-p10, including every MIN/TYP/MAX/UNIT position), the pin tables (p16-p17), Table 3 (p23), the PMBus Summary Table (p25-p30, 121 rows), every command-description table and every "Data Contents" bit table (p31-p84), the fault-log tables and the read example (p76-p83, bytes 0-254), the BGA pinout table and package dimensions (p105-p106), the revision history (p107) and Related Parts (p108).
463 new fixes, all `ltc2975-p*` ids in `fixes.json` (0 high, 97 medium, 366 low). Description fixes have two entries each (`-alt` / `-desc`). `replay_fixes.py` reproduces the md exactly. No EC value or column error was found: the earlier ltc2975 EC fixes still hold.

Conventions applied (from the PDF typography): running section title (LinearBauhaus 18pt) `##`; bold caps 11.7pt subsections `###`; bold-oblique command names and bold title-case subheads `####`, without `**`/`***` inside headings; "X Data Contents" table captions, figure captions, "Summary Table" and the fault-log table titles are bold paragraphs, text as printed; Typical Performance Characteristics graph titles `###`; running header 'LTC2975' and footer 'Rev. D' removed where they had leaked (p4, p16, p58, p97, p104).

| Page(s) | Finding | Fix ids (prefix) | Severity |
|---|---|---|---|
| 1 | Part number title 'LTC2975' missing; 'Operate autonomously'. Typical Application: title was an H1, schematic had an empty alt (written from the drawing, plus '2975 TA01'); the vector 'Power Measurement Error' graph (2975 TA01b) was missing entirely (axes/legend/conditions added, no curve values) | `ltc2975-p1-*` | medium |
| 4 | Pinout description named no pins: rewritten with every QFN pin 1-65 and BGA ball A1-J7 (cross-checked with p16-p17); θJCTop → θJCtop (x2); leaked '## LTC2975' | `ltc2975-p4-*` | medium, low |
| 7, 9 | N_CS conditions and the VIN_ON/VIN_OFF parameter are printed as command names (IOUT_OC_FAULT_LIMIT • IOUT_CAL_GAIN), not I/V symbols; symbols as printed (N_ADC, N_V_DAC, TUE_VS ...), CONTROLn (italic n, not a subscript), 'ASEL0,ASEL1' | `ltc2975-p7-*`, `ltc2975-p6-*`, `ltc2975-p9-*` | medium, low |
| 11-15 | Timing diagram description wrong (START/STOP, data phases); graph labels 'IOOUT_CAL_GAIN', 'V_SENSE1', 'READ_TEMPperature_1/_2', 'iiin_range' (x3), 'Total Unbalance Error'; curve descriptions: estimated values removed, G04-G06 are not histograms, G21/G22/G25-G27 curves are temperatures, G10/G12/G13/G23/G24 shapes | `ltc2975-p11-*` ... `ltc2975-p15-*` | medium |
| 18, 20 | Block diagram description wrong in several places (invented '58 pins'), '2975 BD'; Figure 1 AUXFAULTB circuit (current-source pull-up, latch SET/RESET, fault_seen NMOS) rewritten; 'Ea' printed without subscript | `ltc2975-p18-*`, `ltc2975-p20-*` | medium, low |
| 24 | Figures 6-14: '16-bit bus sequence' (numbers are field widths); the acknowledge before P in Figures 9-14 is drawn as NACK; drawing numbers F06-F14 | `ltc2975-p24-fig*` | medium, low |
| 39, 40, 42 | Figure 15 (one LTC2975 + MASTER/3 SLAVE DC/DCs, not five LTC2975s), Figure 16 (TOFF_DELAY from the CONTROL falling edge), Figure 17 (TRACK dividers fed from channel 0) rewritten | `ltc2975-p39-fig15-*`, `ltc2975-p40-fig16-*`, `ltc2975-p42-fig17-*` | medium |
| 55 | Figure 21 inductor thermal model: source/RC topology wrong; legend P_1/T_1 → P_I/T_I (letter I) | `ltc2975-p55-fig21-*` | medium |
| 75, 85-89 | Figure 22 (invented padlock / power-down step), Figures 23-25, 28 (350Ω inside the chip between V_IN_SNS and V_IN_SNS_CAP), 29 (TON_MAX from the V_OUT_EN edge), 30 (V_OUT_EN0, TON_DELAY0 after MFR_RESTART_DELAY) rewritten; p90 'I_OUT UC warning' | `ltc2975-p75-fig22-*`, `ltc2975-p8[5-9]-fig*`, `ltc2975-p90-*` | medium |
| 91-101, 108 | Figures 31 (LTC4210-1 hot-swap MOSFET vs S4010DS3 crowbar SCR), 32, 34, 35, 36, 40, 42, 43, 45 (screenshot: IIN not JIN, IOUT_UC_FAULT_LIMIT, TON_MAX_FAULT_RESP 0xB8) and the p108 typical application rewritten | `ltc2975-p9[1-9]-fig*`, `ltc2975-p10[01]-*`, `ltc2975-p108-*` | medium |
| 23, 62, 83 | Table 3 and p62 IOUT table empty columns; p83 table titles had replaced the real column headers | `ltc2975-p23-*`, `ltc2975-p62-*`, `ltc2975-p83-*` | low |
| many | Sub/superscripts and overbars as printed (I_OUT, V_IN, V_OUT, V_OUT_ENn subscripts added; full-size indices on p96/p100 and italic n in ASELn/FAULTBn/CONTROLn no longer subscripts); code backticks removed (p21, p86, p90); column-split paragraphs rejoined; heading levels and caption style per the conventions | `*-subscript*`, `*-heading*`, `*-caption*` | low |
| many | Manufacturer typos the conversion had silently corrected, put back as printed: 'IOUT_OC_FAULT_RESONSE', 'STATUS_MFR._SPECIFIC', 'N_TS max', 'Margin high (ignore faults and warnings' (no ')'), 'Mfr_ config _dac_mode', 'Mfr_config_ dac_pol', 'CONTROL0 ,', '0 =Do not pull', 'Ton_rise,Toff_delay', 'state,TON_RISE', 'IIN_CAL_ GAIN', 'MFR_FAULT_ LOG_RESTORE', '4paged', 'accumlate' | `*-as-printed` | low |

No content error found on p2, p3 (TOC, both columns), p19, p43, p50, p67, p71, p77-p78 (Tables 6/7), p105-p107; p25-p30 and p79-p83 had only caption/format fixes.
After the fixes: `validate.py --all` reports ltc2975 REVIEW as before; word/number coverage 99.0/99.5% → 99.3/99.6%. The 1 table issue is the p9 V_IH 'V_DD33 – 0.5' MIN (printed so). Geometry 155 / 0 / 5 / 1185 → 155 / 0 / 36 / 1150: the extra unverifiable rows are the p83 read-example tables, whose real column headers (restored) now bring them into the geometry scope; they hold byte numbers, not specifications. Other checks:
- `check_llm_fidelity.py`: ltc2975 0 spec-table failures (32 tables, 3371 cells), numeric subset True. The three p9 CONTROLn cells are written plain 'CONTROLn' (no `*n*` emphasis inside spec-table cells), otherwise the checker's word comparison fails on the emphasis markup.
- `relocate_images.py --check ltc2975`: OK (90 images). `check_struct_tables.py`: 82 tables, 535 rows, 0 misplaced fields.
- `unittest` test_validate / test_llm_compact / test_struct_tables: OK (64 tests).

`ltc2975.llm.md` was regenerated with `tools/llm_compact.py ltc2975`. Every summary claim in `reports/llm/summaries/ltc2975.md` was re-checked against the corrected md (p1, p4-p10, p19): supply ranges and currents, 122µV/LSB, ±0.25%, ±170mV/±0.3%/±60µV, 10-bit DAC and 250µs update, ±0.6% and 85dB CMRR, 10-400kHz, 10,000 cycles / 20 years, packages and temperature ranges. None needed a change.

Not changed / open:
- Manufacturer errata kept as printed: p13 '2975 G12' printed twice (no G14); p21 'This will bring you great happiness.'; p25/p40/p61 truncated 'Mfr_track_en_chann'; p37 'back on..'; p44 'Mfr_track_en_chan0 = 1' under 'Slave channel n', 'programing'; p51 caption 'MFR_IOUT_CAL_GAIN_TC Data Contents' over the MFR_IIN_CAL_GAIN_TC table; p52 'PROPOGATE'; p55 'Value = Y • 2^14' (the example uses 2^-14); p56 'τINV = (θIS Cτ)' vs Eq4; p59 'MFR_WATCH_DOG_T'; p76 '300ms seconds'; p80 byte 104 hex '78'; p80-p82 Status_temperatureN / 'Read_in' / 'Status_temperature2' at bytes 122 and 180, and the read example's Status_temperatureN at preamble bytes 69/72/75/78 where Table 6 lists Status_mfr_specificN; p95 'due the current sense inputs'; p97 'can be be expressed'; Figure 46 'APERATURE'; p104 '9 .00 ±0.10'; the Figure 45 screenshot shows 'MFR_CONFIG_LTC2974'.
- Repo-wide conventions kept: straight apostrophes (the PDF prints ’, the md uses ' in ~75 places); hyphen-minus for some printed minus signs; LaTeX for formulas and some symbols; bold Features bullets not reproduced; Abs Max group labels ('Supply Voltages:') kept as `###`; nested `<sub>` for SENSEP<sub>n</sub>; italic `*n*` outside spec tables; '- 1)' list items on p48; REF PAGE cells are links on some pages and plain numbers on others; the p107 disclaimer and p108 copyright footer omitted.
- Doubts: p21 '### PMBus' kept H3 (bold 11.7pt, but the TOC lists it at the Device Address level); the Figure 41 description is incomplete but has no wrong facts; Figures 26/27/30/31-type curve descriptions give shapes only. Figure descriptions remain AI text, many rewritten from the drawings; read values from the image/PDF.

### sn74avc4t774 full page-by-page review (2026-10-26)

Scope: all 43 PDF pages of `sn74avc4t774.pdf`, reviewed one page at a time in the main session. Each page was checked as a rendered image (110 dpi page, 200 dpi halves, 300-500 dpi crops of the pinouts, the scope screenshot and drawing labels), as `pdftotext -layout` output and as PyMuPDF words/spans (positions, sizes, sub/superscripts), against the `{N-1}` section of `output/sn74avc4t774/sn74avc4t774.md`. A per-page word/number multiset diff flagged leftovers. Checked cell by cell: Package Information (p1), Pin Functions (p5), Abs Max/ESD/Recommended/Thermal (p6-p7), the EC table with both MIN/TYP/MAX groups (p8, x-centres under the column headers), the five switching-characteristics tables (p9-p11, all 60 rows compared in order with the PDF word rows; no value or column error), Tables 6-1/6-2/7-1/8-1, the packaging addendum (p21, 25 rows), tape-and-reel and box tables (p23-p24, 11 rows each) and the tube table (p25).
98 new fixes, all `sn74avc4t774-p*` ids in `fixes.json` (3 high, 12 medium, 83 low). Description fixes have two entries each (`-alt` / `-desc`). `replay_fixes.py` reproduces the md exactly.

| Page(s) | Finding | Fix ids (prefix) | Severity |
|---|---|---|---|
| 4 | Figure 4-4 RSV pinout had the PW/RGY numbering with DIR1/DIR2 swapped (md: pin 1 DIR2, 2 DIR1, 3 A1 ...); the PDF has 1-4 A1-A4, 5 DIR3, 6 DIR4, 7 OE, 8 GND, 9-12 B4-B1, 13 VCCB, 14 VCCA, 15 DIR1, 16 DIR2 (consistent with the RSV column of Table 4-1). Alt, pin table and description fixed; no pin-1 circle or thermal pad on RSV; BQB has no pin-1 circle; 'Not to scale' on DYY/RGY | `sn74avc4t774-p4-fig4-4-rsv-pinout-*`, `-p4-fig4-5-*`, `-p4-fig4-[23]-*` | high, low |
| 2, 16 | Typical application: the OE line has one dashed pullup to 1.8 V (no 'switch-like component to GND'); DIR3 to GND; A3/B3 carry SDO from the peripheral (A1-A4 are not all inputs); MCU on the 1.8 V rail, peripheral on 3.3 V; 0.1 µF caps | `-p2-typical-application-description`, `-p16-fig8-1-*` | medium |
| 14 | Figure 6-4 enable/disable description inverted (OE 'low to high (enable)', Output(1)/Output(2) starting levels, measurement points) | `-p14-fig6-4-enable-disable-description` | medium |
| 15 | Figure 7-1 logic diagram: invented OR gates; actually two AND gates (DIR1 & /OE, /DIR1 & /OE) enabling two 3-state inverting buffers | `-p15-fig7-1-logic-diagram-*` | medium |
| 17 | Figure 8-2 scope screenshot: the channel scales 2.00 V/2.00 V, 200ns, 2.50GS/s and trigger 1.16 V had been read as signal high/low levels | `-p17-fig8-2-scope-description-*` | medium |
| 18 | Figure 8-3 layout: OE has a pullup to a VCCA via (not 'to ground'), GND goes straight to a GND via, VCCA/VCCB have bypass capacitors (not resistors) | `-p18-fig8-3-layout-description-*` | medium |
| 12, 13 | Figure 5-1/5-2 curve descriptions (not linear; single-curve values) reduced to axes and curve order; Figure 6-1 load circuit (S1 has 3 positions, two RL); Figures 6-2/6-3 labels | `-p12-fig5-*`, `-p13-fig6-*` | low |
| 26-42 | Package drawings: RSV/BQB generic views (bottom view, pads not leads, no '4x4 grid'), outlines RSV0016A, PW0016A, RGY, BQB0016A, DYY0016A (DYY described as '4-pin', 1.6 mm pitch; body vs index-area dimensions, position vs profile tolerances, min/max given as 'reference'), land patterns, solder mask details (blue = metal, green = mask opening; colors were swapped) and stencils (pad length/width/pitch meanings, pin numbering) rewritten from the drawings | `-p2[5-9]-*`, `-p3[0-9]-*`, `-p4[0-2]-*` | medium (p33, p37, p40 outlines), low |
| 6, 8, 9-11 | As printed: Abs Max symbols are full-size in the PDF (VCCA, VI, IIK, Tstg, 'VI< 0'); EC I_OZ second 'VI' full-size; ROC 'VCCI' (md had 'VCCi'); switching headings 'VCCA = 1.2V ± 0.1V' without subscript (as in the TOC) | `-p6-absmax-symbols-*`, `-p6-roc-vcci-*`, `-p8-ec-ioz-*`, `-p9..p11-heading-*` | low |
| 1, 15, 16, 28-42 | 'RSV, (UQFN, 16)' as printed; column-split paragraph rejoined (p1); Table 7-1/8-1 captions bold; missing title blocks (EXAMPLE BOARD LAYOUT / STENCIL DESIGN, MECHANICAL DATA, THERMAL PAD MECHANICAL DATA, LAND PATTERN DATA) and drawing number 4231225/A, 4226161/A; RGY notes lettered A-G / A-F (the drawings refer to Note C-F); numbered notes that had become bullets | `-p1-*`, `-p15-table7-1-*`, `-p16-table8-1-*`, `*-title-block`, `*-notes-*` | low |

No content error found on p3 (TOC), p5 (Pin Functions), p7 (ROC continued, Thermal), p8 values/columns (the batch-3 p8 fixes still hold), p9-p11 values, p19, p20, p21-p24 and p43.
After the fixes: `validate.py --all` reports sn74avc4t774 REVIEW as before (the only flags are p33-p35, raster drawings with no extractable PDF text); word/number coverage 94.4/87.8% → 95.4/90.8%, text-loss pages 2 → 0, geometry 112 / 0 / 19 / 149 → 118 / 0 / 13 / 149. Other checks:
- `check_llm_fidelity.py`: sn74avc4t774 0 spec-table failures (12 tables, 1300 cells), numeric subset True (extra token '271' from the SLUA271 links, as before).
- `relocate_images.py --check sn74avc4t774`: OK (44 images). `check_struct_tables.py`: 1 table, 17 rows (ok 16, loose 1), 0 misplaced fields.
- `unittest` test_validate / test_llm_compact / test_struct_tables: OK (64 tests).

`sn74avc4t774.llm.md` was regenerated with `tools/llm_compact.py sn74avc4t774`. Every summary claim in `reports/llm/summaries/sn74avc4t774.md` was re-checked against the corrected md (p1, p7, p8, p11, p15, p16): supply range, 4.6V tolerance, data rates, t_PLH/t_PHL at V_CCA = V_CCB = 3.3V (0.1-2.9 ns A to B, 0.1-2.8 ns B to A), 16 µA I_CCA + I_CCB, I_off ±0.1 typ / ±5 max, ±12 mA drive, packages and sizes, DIR/OE function. None needed a change.

Not changed / open:
- Manufacturer errata kept as printed: p1 'RSV, (UQFN, 16)', 'ensuring that they these inputs'; p7 'Y_JT'/'Y_JB' (Ψ printed as Y); p13-p14 notes lettered A.-F. while the drawings cite (1)-(6); p15 'voltage level translation', 'are support by'; p16 'when the device translate signal'; p33 'SEPRATE SHEET'; p38 note list headed '1. NOTES: (continued)'.
- Invisible 0.5 pt text in the PDF text layer ('SCALE 5.000' p27, 'SCALE 2.500' and 'A 20' p30, '15.000' p31) is not transcribed.
- The Figure 6-3 slope label renders as '500 ps/V – 1 s/V' but the text layer maps the glyph to '±'; the description follows the rendering.
- Repo-wide conventions kept: hyphen-minus for some printed minus signs and µ/μ as converted; straight apostrophes/quotes; LaTeX for some symbols in descriptions; running headers/footers, 'Submit Document Feedback', the p1 'IMPORTANT NOTICE' footer and the repeated p43 header omitted; `#### **TAPE AND REEL INFORMATION**` heading markup as in ina190; the Datalab alt-text line repeated after each figure description.
- Figure descriptions remain AI text. The package/land-pattern/stencil descriptions were rewritten from the drawings; curve descriptions give shapes only. Read values from the image/PDF.

### tps22990 full page-by-page review (2026-10-26)

Scope: all 34 PDF pages of `tps22990.pdf`, reviewed one page at a time in the main session. Each page was checked as a rendered image (110 dpi page, 200 dpi halves, 220-250 dpi crops of the schematics, block diagram, timing diagram, scope captures, layout and package drawings), as `pdftotext -layout` output and as PyMuPDF spans (fonts, sizes, glyphs such as ψ, invisible text), against the `{N-1}` section of `output/tps22990/tps22990.md`. A per-page word/number multiset diff flagged leftovers. Checked cell by cell: Device Comparison and Pin Functions (p3), Abs Max/ESD/ROC (p4), Thermal and both EC tables (p5-p7, every MIN/TYP/MAX/UNIT position), the 42 switching rows (p7-p8, in order against the PDF rows), Tables 1-4 (p17, p18, p23), packaging, tape-and-reel and box tables (p27-p30).
96 new fixes, all `tps22990-p*` ids in `fixes.json` (0 high, 16 medium, 80 low). Description fixes have two entries each (`-alt` / `-desc`). `replay_fixes.py` reproduces the md exactly. No EC, switching or table value was wrong; the earlier `tps22990-p5-isd-vin-columns` and `-p3-pins-9-10-vout` fixes still hold.

| Page(s) | Finding | Fix ids (prefix) | Severity |
|---|---|---|---|
| 1, 15, 21, 22 | Schematic descriptions wrong: Typical Application (VIN and VBIAS tied, C_IN missing, R_PU pulls PG up to VOUT, not the supply rail); Figure 34 test circuit and Figure 38 (separate VBIAS supply, R_PU from VOUT to PG, C_L/R_L in parallel on VOUT; the AI text grounded PG and put R_PU in series with the load); Figure 36 power sequencing (one common VBIAS supply, bottom PG not wired back to the top ON, CT is not current sense); Figure 37 (VBIAS not tied to the MCU, PG tied to GND) | `tps22990-p1-typical-application-description`, `-p15-fig34-description`, `-p21-fig36-*`, `-p22-fig3[78]-*` | medium |
| 15, 16 | Figure 35 timing definitions (t_ON/t_OFF are V_ON 50% to V_OUT 50%, t_D to V_OUT 10%); block diagram (VIN to the pass-FET drain, VOUT its source; VBIAS only feeds the charge pump; CT on the gate node; QOD FET from VOUT to GND, not tied to CT) | `-p15-fig35-description`, `-p16-block-diagram-*` | medium |
| 13, 14, 24 | Scope captures: channels are 1 ON, 2 VIN, 3 VOUT, 4 PG (the AI text listed 'VIN, IN, VOUT, PG'); Figure 30 is captioned 'Turnon Response' but shows a turnoff; Figures 39/40 have 2 = IOUT, 4 = PG (swapped), and the '200mA'/'100mA' peaks and '79.77µs'/'297µs' times were the channel scale and trigger position | `-p13-fig2[6-9]-*`, `-p13-fig30-*`, `-p14-fig3[123]-*`, `-p24-fig39-*`, `-p24-fig40-*` | low, medium |
| 31-33 | DML0010A outline (pin number '10' read as a 10 mm length, standoff/terminal thickness, min/max pairs, tolerance frames), land pattern (dimensions all called 'package width/height'; pads 8-10 are one comb-shaped SMD pad) and stencil (a solder paste example with the thermal pad split into two 1.038 × 1.148 apertures, not a solder mask drawing) rewritten from the drawings; missing p31 title block | `-p31-outline-description`, `-p31-title-block`, `-p32-land-pattern-*`, `-p33-stencil-*` | medium, low |
| 9-13 | The test conditions printed under Figures 1-11 and 13-30 (e.g. 'VON = 5 V, IOUT = 0 A, VIN = VBIAS') were only inside the AI descriptions; added as page text before each caption (p12 already had them) | `-p9..p13-fig*-conditions-missing` | low |
| 1, 3, 25 | 85°C curve is gray, not green; pinout description now names every pin; Figure 41 layout (one VOUT bypass capacitor, R_PU from PG to the VOUT copper, CT/VBIAS capacitors to a shared ground area) | `-p1-ron-vs-vin-colors`, `-p3-pinout-description`, `-p25-fig41-*` | low |
| 13 | Figure 25: the four V_BIAS curves overlap and the 2.5/3.3 V curves stop at lower V_IN (the AI text said rise time is higher for higher V_BIAS) | `-p13-fig25-*` | low |
| 4, 5, 17, 19 | As printed: ROC V_OUT MAX 'VIN' full-size; lowercase ψ_JT/ψ_JB (md had Ψ); Table 1 'CL = 0.1 uF, CIN = 1 uF' with a plain u; Equation 2 with '*'; full-size VIN/VBIAS/VOUT/IMAX in running text | `-p4-roc-vout-max-vin-as-printed`, `-p5-thermal-psi-lowercase`, `-p17-*`, `-p19-imax-*` | low |
| 6, 7 | Empty trailing column in the 3.3-V EC table and empty third column in the 5-V switching table removed; 'VHYS,ON'/'VPG,OL' without a space | `-p6-ec33-empty-column-symbols`, `-p7-switching-empty-column` | low |
| 7-24 | Equation numbers (1), (2), (3), (4), (5), (8) had become 'where' bullets or bullet suffixes; heading markup/levels (`**` inside headings, H4 '(continued)' titles, '## Application Information (continued)'); escaped LaTeX in the p19 link text; Figure 39/40 captions bold | `*-eq*-number*`, `*-heading-*`, `-p19-ec-link-text`, `-p24-fig*-caption-bold` | low |

No content error found on p2 (TOC, revision history), p8 (switching continued), p18 (Table 2, Table 3), p26, p27-p30 (packaging, tape and reel, box tables) or p34.
After the fixes: `validate.py --all` reports tps22990 OK (was REVIEW): word/number coverage 98.3/93.0% → 98.8/94.2%, low-coverage pages 1 → 0, geometry 128 / 0 / 9 / 74 unchanged, 0 table issues. The remaining number misses are tokenizer artifacts (LaTeX-wrapped V_BIAS/V_IN, the vector graph axis labels concatenated in the PDF text layer, the equation glyphs) and the omitted running headers/footers. Other checks:
- `check_llm_fidelity.py`: tps22990 0 spec-table failures (13 tables, 628 cells), numeric subset True (extra token '271' from the SLUA271 link, as before).
- `relocate_images.py --check tps22990`: OK (63 images). `check_struct_tables.py`: 1 table, 12 rows, all ok.
- `unittest` test_validate / test_llm_compact / test_struct_tables: OK (64 tests).

`tps22990.llm.md` was regenerated with `tools/llm_compact.py tps22990`. Every summary claim in `reports/llm/summaries/tps22990.md` was re-checked against the corrected md (p1, p3-p7, p16-p18, p20, p21): V_BIAS/V_IN ranges, 3.9/4.8/6 mΩ R_ON, 10 A, 63/77 µA and 5.5/7 µA bias currents, 34 µs turn-on and 31 µs rise time, 218/253 Ω R_PD, 1.2 V / 0.5 V ON thresholds, 25 V CT capacitor rating, 1 µF C_IN, package and temperature range. None needed a change.

Not changed / open:
- Manufacturer errata kept as printed: p13 Figure 30 captioned 'Turnon Response' although it shows a turnoff; p24 'Figure 39. . Inrush Current'; p12 'Figure 23. PG Turnoff vs Input Voltage' (no 'Time'); p18 'Typical PG turnon time (us)'; p16 'end equipment' vs p1 'end equipments'.
- 'TA = 25ºC' in the switching-table group rows is printed with a masculine ordinal º; the md keeps °. 'CIN= 1 µF' (no space) is written 'C_IN = 1 µF'.
- The p11 Figure 13/14 axis label prints 'Turnon Time (us)'; the descriptions say µs.
- Invisible 0.79-pt 'SCALE 4.500' on p31 is not transcribed. The 'IMPORTANT NOTICE' footer label on p34, running headers/footers, 'PACKAGE OPTION ADDENDUM'/'PACKAGE MATERIALS INFORMATION' page headers and dates are omitted as in the other datasheets.
- Repo-wide conventions kept: hyphen-minus for printed minus signs inside LaTeX table cells, LaTeX for symbols, `- (1)` footnotes after the Abs Max/ROC tables, the Device Information and Pin Functions merged cells written as separate rows, the p12 condition lines in LaTeX while the added ones use `<sub>`.
- Figure descriptions remain AI text; the schematics, block diagram, timing diagram, scope captures and package drawings were rewritten from the drawings, curve descriptions give shapes and curve order only. Read values from the image/PDF.

### tps63070 full page-by-page review (2026-10-26)

Scope: all 42 PDF pages of `tps63070.pdf`, reviewed one page at a time in the main session. Each page was checked as a rendered image (100 dpi page, 190 dpi halves, 220-330 dpi crops of the block diagrams, schematics, Figure 7, layout and package drawings, 300 dpi crops of every oscilloscope readout strip), as `pdftotext -layout` output and as PyMuPDF spans (font sizes for subscripts, invisible text, embedded-image MD5s), against the `{N-1}` section of `output/tps63070/tps63070.md`. A per-page word/number multiset diff flagged leftovers. Checked cell by cell: Device Comparison and Pin Functions (p3), Abs Max/ESD/ROC (p4), Thermal (p5), both EC pages (p6-p7, every MIN/TYP/MAX/UNIT position), Tables 1-10 (p11, p16-p21, p26-p27, p33), packaging, tape-and-reel and box tables (p35, p37, p38, row by row against word coordinates).
92 new fixes, all `tps63070-p*` ids in `fixes.json` except the four older `-figure-curve-table-removed` ones (0 high, 14 medium, 78 low). `replay_fixes.py` reproduces the md exactly. No EC, ROC, Abs Max or table value was wrong.

| Page(s) | Finding | Fix ids (prefix) | Severity |
|---|---|---|---|
| 9, 10, 11 | Block diagrams (Figures 5/6): the AI text put the inductors inside the device, fed the Bias Regulator from VAUX (it is VIN/VOUT, output VAUX) and compared FB2 with VREF; the second amplifier is the current amplifier driving the Modulator, FB2 is a Device Control output, and the TPS630701 has an internal FB divider. Figure 7: Buck/Boost Drive each drive both MOSFETs of their half-bridge, gmv compares FB (not Vout) with Vref 0.8V | `-p9-block-diagram-description`, `-p10-block-diagram-description`, `-p11-fig7-description` | medium |
| 1, 13, 16, 26 | Schematics: Figure 10 (PS/SYNC, FB-FB2 and PG are not grounded, R4 pulls PG up to VOUT, PS/SYNC tied to EN), Figure 8 (10 kΩ to PS/SYNC/EN, PG open), Figure 37 ('buck converter', FB tied to VOUT); the Simplified Schematic had an empty alt; missing 'Copyright © 2016' drawing lines | `-p1-simplified-schematic-description`, `-p13-fig8-description`, `-p16-fig10-description`, `-p26-fig37-description` | medium, low |
| 1 | The 'Efficiency vs Output Current; Vo = 5 V' graph (vector, never extracted) was missing; added as a description written from the drawing with its D001 tag | `-p1-simplified-schematic-description` | low |
| 22, 28 | Start-up current / maximum load current curves: the AI text said 25°C is highest and -40°C lowest; maximum load current is highest at -40°C and lowest at 125°C, start-up plateaus are highest at 85°C (Vout = 7 V) or 25/85°C | `-p22-fig19..22-description`, `-p28-fig42/43-description` | medium, low |
| 23, 29 | Scope readouts misread from the 640x479 raster screenshots: Figure 25/26 VOUT Mean '9.925V'/'9.916V' (screen 9.025 V / 9.016 V), Figure 28 '73.03mV' (75.03mV), Figures 44/45 load step '100mA to 800mA' (screen High 1.020 A / 1.800 A). All scope descriptions (Figures 23-36, 44-50) now give channels, per-division scales and waveform shapes only; readout values are left to the image | `-p23-fig2[3-8]-description`, `-p24-fig29..34-description`, `-p25-fig35/36-description`, `-p29-fig44..49-description`, `-p30-fig50-description` | medium, low |
| 8, 21, 22, 28 | Curve descriptions: curve order at light load (12 V lowest, not 'higher VIN higher efficiency'), the 3 V/4.2 V/5 V collapse at high current instead of a general droop, Figure 2 step shape and '80' legend; shapes and curve order only | `-p8-fig[12]-shape-*`, `-p21-fig1[1-6]-description`, `-p22-fig1[78]-description`, `-p28-fig3[89]/4[01]-description` | low |
| 8, 21-30 | The conditions printed under every graph and capture ('Vout = 5V', 'I = 1A', 'Vout = 7 V' / 'PFM' / 'T = 25 °C', 'resistive load', 'after start-up with PG = high', 'Vin = 4.2V' ...) were only inside the AI descriptions; added as page text before each caption, captions bold | `-p8-fig*-conditions-caption`, `-p2[1-9]-fig*-description`, `-p30-fig50-description` | low |
| 39-41 | RNM0015A outline (body ranges, 0.5 TYP pitch, 15X 0.3/0.2 widths, the feature control frame is not a 'pinout table'; missing PACKAGE OUTLINE title block), land pattern ((2.8)/(1.7)/0.6 were called package width/length/pitch) and stencil (pads 12-15 are on top, 9-11 are fingers printed through two apertures each; invented per-pad dimension list) rewritten from the drawings | `-p39-outline-description`, `-p39-title-block`, `-p40-land-pattern-description`, `-p41-stencil-description` | medium, low |
| 3, 32, 33, 37 | Pinout description omitted VOUT pin 7; Figure 51 layout (CVAUX at VAUX not VSEL, inductor is not 'L1', COUT and the GND areas); ESD icon has no lightning bolt; tape drawing labels | `-p3-pinout-*-vout-pin7`, `-p32-fig51-description`, `-p33-esd-icon-*`, `-p37-tape-cavity-label` | low |
| 4-7, 10, 12, 17, 18, 27 | As printed: ROC 'Cout,eff ≥ 40uF; ... L,eff = 0.7µH to 1.8uH' (full-size, plain u) and T_J; lowercase ψ_JT/ψ_JB; I_Q/I_SD subscripts; 'IIN,max' full-size; VOUT pins '7,8'; 'gmv', 'Vout', '(VREF)is', 'D =Duty Cycle'; Table 3 note '–30%' en dash; Table 5 and p12/p27 units as plain text instead of LaTeX | `-p4-roc-*`, `-p5-thermal-psi-lowercase`, `-p6-ec-iq-isd-subscripts`, `-p7-ec-iin-max-*`, `-p3-pin-functions-vout-7-8-as-printed`, `-p10-*`, `-p12-*`, `-p17-*`, `-p18-*`, `-p27-units-plain` | low |
| 10, 14, 16, 20, 37 | Markup: Figure 6/9/10 and Table 2 captions bold, `**` removed inside the 9.2.3 and tape-and-reel headings, Figure 9 PWM level; order-only fixes so `llm_compact.py` deduplicates the Figure 1-4, 9 and 38-43 descriptions | `-p10-fig6-caption-bold`, `-p14-fig9-*`, `-p16-table2-caption-bold`, `-p20-heading-no-emphasis`, `-p37-heading-*`, `-p8-fig*-note-after-description` | low |

No content error found on p2 (TOC, revision history), p15, p19 (Table 6), p31, p34, p35 (packaging table), p36, p38 (box table) or p42.
After the fixes: `validate.py --all` reports tps63070 OK (unchanged): word/number coverage 96.9/91.8% → 97.1/92.3%, geometry 69 / 0 / 2 / 116 unchanged, 0 table issues. The remaining misses are the running headers/footers, the vector graph axis labels concatenated in the PDF text layer, equation glyphs and subscript tokenization. Other checks:
- `check_llm_fidelity.py`: tps63070 0 spec-table failures (13 tables, 547 cells), numeric subset True.
- `relocate_images.py --check tps63070`: OK (68 images). `check_struct_tables.py`: 1 table, 13 rows, all ok.
- `unittest` test_validate / test_llm_compact / test_struct_tables: OK (64 tests).

`tps63070.llm.md` was regenerated with `tools/llm_compact.py tps63070`. Every summary claim in `reports/llm/summaries/tps63070.md` was re-checked against the corrected md (p1, p3, p4, p6, p7, p9, p10, p12, p14, p17): device variants and 200 Ω discharge, 2.0/3.0 V start-up VIN conditions, 2.5-9 V output, 95% / 2 A, 3050/3600/4150 mA current limit, 50 µA, ±1% / +3%/-1% accuracy, 2100/2400/2700 kHz and 2800 kHz sync, 800 mV FB, 0.8 V EN, ~650 mA PFM threshold, 160 °C shutdown, package and -40 to 125 °C T_J. None needed a change.

Not changed / open:
- Manufacturer errata kept as printed: Figure 49 (p29, Vin = 7.2V; Vout = 5 V) reprints the Figure 31 screenshot (p24, Vout = 7 V) and Figure 50 (p30, Vout = 5 V) reprints the Figure 35 screenshot (p25, Vout = 7 V) — identical embedded-image MD5s and time stamps; the notes are in the descriptions. Thermal table header '13 PINS' for a 15-pin package; Figure 2 legend '80' (the other Rds(on) graphs say 85); 'three cycle in a row'; 'the converter,' ending p10; '650 mA ,' with a space (p14); Table 7/9 conditions 'VOUT = 7 V , PS/SYNC' spacing (kept in the existing LaTeX/sub form).
- Scope readouts that are not legible with certainty in the raster images (Figure 24 Mean 6.91x V, Figure 25 Peak-Peak 476/478 mV, Figure 46 Mean 4.93x V) are not transcribed; read them from the PDF.
- Invisible 0.8-pt 'SCALE 4.000' on p39 not transcribed; running headers/footers, 'PACKAGE OPTION ADDENDUM'/'PACKAGE MATERIALS INFORMATION' page headers, dates and the p42 'IMPORTANT NOTICE' footer label omitted as in the other datasheets. D0xx graph tags are only present where the conversion had them (Figures 38-43) plus the added p1 graph.
- Repo-wide conventions kept: LaTeX for the equations and for the Table 9 / p21 Table 7 conditions, μ/µ as converted, '|' separators dropped in the packaging table, Datalab's short alt-text repetition after the outline/land-pattern/stencil/box descriptions, `- (1)` footnotes.
- Figure descriptions remain AI text where not rewritten; the schematics, block diagrams, Figure 7, Figure 9, layout and package drawings and all graph and scope descriptions were rewritten from the drawings, giving shapes and curve order only. Read values from the image/PDF.

### tps63802 full page-by-page review (2026-10-26)

Scope: all 38 PDF pages of `tps63802.pdf`, one page at a time, in two sessions (p1-p24 in a session that stopped at the usage limit, commits 9117ac4, fef1668, 4ed6c16; p25-p38 and the regeneration in a second one). Each page was checked as a rendered image (200 dpi page, 300 dpi halves, 250-400 dpi crops of the package drawings and embedded scope screenshots at native resolution) and as `pdftotext -layout` output / PyMuPDF words, against the `{N-1}` section of `output/tps63802/tps63802.md`. The uncommitted p25/p26/p28 edits left by the first session were re-checked against the captures and kept.
87 new fixes (`tps63802-p*` ids added after 399676f; 6 medium, 81 low). `replay_fixes.py` reproduces the md exactly. No EC, ROC, Abs Max, packaging, tape-and-reel or box table value was wrong.

| Page(s) | Finding | Fix ids (prefix) | Severity |
|---|---|---|---|
| 1, 9, 17 | Schematics and block diagram rewritten from the drawings: typical application (EN tied to VIN, PG pull-up line, no invented resistor values), functional block diagram (current comparator, PG open drain), Figure 10-1 (no diode, R3 goes to VIN) | `-p1-*`, `-p9-*`, `-p17-*` | medium, low |
| 10-16 | Figures 9-1, 9-4 to 9-10 rewritten from the drawings (stray Chinese words, V_EA is not a peak current limit, flat T_COM phases); a running header that had leaked into the text removed | `-p10..p16-*` | low |
| 8, 18-26 | Graph and scope descriptions: curve order and shapes only, channel assignments and scales from the screen legends (Figure 10-20 is Ch2 IL / Ch3 L1 / Ch4 L2, not 'Ch2 L1 ... Ch4 IL'), load-release overshoot, PFM ripple, cursor boxes, start-up IL ramp and PG timing; no values read off the curves; the printed conditions under Figures 10-2 to 10-7 added | `-p8-*`, `-p18..p26-fig*-description`, `-p2*-*-conditions*` | low |
| 4-7, 12-20 | As printed: I(Q;VIN) and EC symbols with semicolons, Abs Max pin names full-size, ROC T_J condition, capital Θ, Equation 2 Iout/Vin full-size, Table 10-5/10-6 units plain, errata 'considerd', 'revers', 'loose', 'versus.', 'TPS63802 .' | `-p4..p7-*`, `-p12..p20-*` | low |
| 29 | 'QFN/SON Package FAQs' is an italic link line, not an h5 heading | `-p29-faq-link-not-heading` | low |
| 33, 34 | `**` removed inside the tape-and-reel headings; REEL DIMENSIONS (W1 is dimensioned across the reel side view, not by a horizontal line) and TAPE DIMENSIONS (K0 is the pocket depth on the side profile, not 'edge to first pocket') descriptions | `-p33-*`, `-p34-heading-box-no-emphasis` | low |
| 35-37 | DLA0010A title blocks (PACKAGE OUTLINE / EXAMPLE BOARD LAYOUT / EXAMPLE STENCIL DESIGN) were missing. Outline description rewritten (the AI text called the bottom view a 'front view' and invented a '10 mm' height, a '2 mm' pitch, a '0.5 mm pin diameter' and a 'table of tolerances'); land pattern and stencil descriptions rewritten (pad numbers 1/6/10 had been listed as dimensions; pad 8 is printed through two apertures); 'METAL UNDER SOLDER MASK' label; ℄ and position symbols instead of ⌀; datum B label; note 5 number | `-p35-*`, `-p36-*`, `-p37-*` | medium, low |
| 25, 28 | Figure 10-20 'MODE = Low (as printed)' for a PWM capture; Figure 12-1 caption bold | `-p25-fig10-20-description`, `-p28-fig12-1-caption-bold` | low |

No content error found on p2, p27, p30, p31 (packaging table and footnotes), p32 (blank addendum page) or p38.
After the fixes: `validate.py --all` reports tps63802 OK (was REVIEW): word/number coverage 95.7/92.7% → 96.2/93.3%, 1 → 0 text-loss pages, geometry 48 / 0 / 3 / 86 unchanged, 0 table issues. Other checks:
- `check_llm_fidelity.py`: tps63802 0 spec-table failures (10 tables, 365 cells), numeric subset True.
- `relocate_images.py --check tps63802`: OK (57 images). `check_struct_tables.py`: 1 table, 11 rows, all ok.
- `unittest` test_validate / test_llm_compact / test_struct_tables: OK (64 tests). `test_reviewed_false_positive_samples` looked for the old 'VPG,rising' fragment; the md now has 'V_{PG;rising}' as printed (PDF word 'VPG;rising'), so the test fragment was updated.

`tps63802.llm.md` was regenerated with `tools/llm_compact.py tps63802`. Every summary claim in `reports/llm/summaries/tps63802.md` was re-checked against the corrected md (p1, p4-p7, p9, p10): 2 A at V_I ≥ 2.3 V, 1.3-5.5 V input with > 1.8 V start-up, 1.8-5.2 V output, 11 µA / 45 nA / 600 nA, 500 mV ±1% FB, 5 A / 3.8 A current limits, 2.1/1.4/1.6 MHz, 0.3% / 0.1% regulation, package, 21.5 mm², -40 to 125 °C T_J, pin functions and control loop. One addition: the summary cites the p9 '3-cycle buck-boost' operation; it now notes that the p1 description says '4-cycle' (both kept as printed).

Not changed / open:
- Manufacturer inconsistencies kept as printed: '4-cycle' (p1) vs '3-cycle' (p9) buck-boost operation; 'MODE = Low' under the PWM Figure 10-20 capture; 'V_IN = 4.3' without unit in the p7 switching-frequency row; 'tr =1 µs' spacing in Figure 10-27.
- Running headers/footers, 'PACKAGE OPTION ADDENDUM'/'PACKAGE MATERIALS INFORMATION' page headers, dates and the p38 'IMPORTANT NOTICE' footer label omitted as in the other datasheets. The Figure 12-1 layout description is generic but not wrong and was kept.
- Repo-wide conventions kept: LaTeX for symbols and some condition lines, '( $V_{IN}$ )' spacing in the WEBENCH steps, '|' separators dropped in the packaging table, `**` in the IMPORTANT NOTICE heading, Datalab's short alt-text repetition after the tape-and-reel, box and solder-mask drawings (so `llm_compact.py` keeps those repeats, as in tps63070).
- Figure descriptions remain AI text where not rewritten; read values from the image/PDF.

### ts3a5018 full page-by-page review (2026-10-26)

Scope: all 41 PDF pages of `ts3a5018.pdf`, one page at a time in one session. Each page was checked as a rendered image (110 dpi page, 200 dpi halves, 170-330 dpi crops of the block diagrams, test circuits, graphs and package drawings) and as `pdftotext -layout` output / PyMuPDF words and spans (row grouping by y coordinate for the EC, switching, packaging, tape-and-reel and box tables; span sizes for full-size vs subscripted V+/VCC), against the `{N-1}` section of `output/ts3a5018/ts3a5018.md`. Pages 26 and 38-40 have no text layer (outlined vector text) and were read from the renders only.
94 new fixes (`ts3a5018-p*` ids added after b747b1e; 5 medium, 89 low). `replay_fixes.py` reproduces the md exactly. No Abs Max, ESD, ROC, thermal, EC, switching, packaging, tape-and-reel or box table value was wrong (the six older `ts3a5018-p4-`/`-p8-` structural fixes were re-checked and hold).

| Page(s) | Finding | Fix ids (prefix) | Severity |
|---|---|---|---|
| 1, 17 | Block diagram / Functional Block Diagram (Each Switch): the AI text described a 2x2 multiplexer (p1) and AND gates driving PMOS switches (p17), with COM wired to NO. The drawing is an EN-bar buffer enabling an inverting driver (gates the COM-NC switch) and a non-inverting driver (COM-NO switch), both fed by IN | `-p1-block-diagram-description`, `-p17-functional-block-diagram-description` | medium |
| 3 | UQFN (RSV) pinout description gave a wrong, partly duplicated assignment (NC1 at 1 and 14, no GND); now 1 NO1 ... 16 NC1 as in the Pin Functions table. EN overbar and 'Not to scale' in the other pinouts; Logic Circuit drawing described | `-p3-pinout-uqfn-pins`, `-p3-pinout-*-en-overbar`, `-p3-logic-circuit-description` | medium, low |
| 9 | 1.8-V switching table: 'see Figure 21' was repeated in the first condition column of t_ON, t_OFF, t_BBM (printed once, under C_L) | `-p9-switching-1v8-duplicate-figure-ref` | low |
| 10-12, 18 | Figures 1-16 and 29 rewritten from the graphs, curve order and shapes only, no read-off values (Figure 1 is T_A = 25°C with both supplies, not 'V+ = 3.3 V'; Figure 4 OFF curves are the flattest; Figure 10 rolls off above 100 MHz, not 'to -6 dB at 1 MHz'); Figure 15 axis 'Frequency (MHz)' 10 to 100 K kept as printed | `-p10-fig*`, `-p11-fig*`, `-p12-fig*`, `-p18-fig29-description` | low |
| 13-16 | Test circuits Figures 17-27 rewritten from the drawings: the control path is a buffer (no inverter), which terminal is driven, terminated, open or measured (Figure 23 '50' termination without unit, Figure 24 NO is the analyzer input, Figure 25 NC2 grounded and COM2 measured, Figure 27 R_L to V+/2), t_ON/t_OFF from the 50% input point to the 90% output point | `-p13-fig*`, `-p14-fig*`, `-p15-fig*`, `-p16-fig*` | low |
| 18, 19 | Figure 28 schematic (pulldown resistors on EN-bar and IN, NC pins wired To/From System), Figure 30 trace example (W / 2W / '1W min.' positions; stray '**'); Figure 28-30 captions bold | `-p18-fig28-*`, `-p18-fig29-caption-bold`, `-p19-fig30-description` | low |
| 26, 28-40 | Package drawings rewritten from the drawings: D outline (inches with mm in parentheses, invented flatness frame removed), RSV0016A outline/land pattern/stencil (perimeter pads, not a '4x4 grid'; pad width vs pitch; board layout title block added), DGV (A is the body length), PW0016A (lead thickness and standoff were swapped), DBQ0016A outline (the AI text was a degenerate 'The pin pitch is ...' repetition), land pattern and solder mask details (colors/roles swapped), RGY outline (pin numbers 15/10/9/8 had been read as mm dimensions; notes A-G letters restored), thermal pad and land pattern; generic package view shows the bottom side and drawing 4231225/A | `-p26-*`, `-p27-*`, `-p28-*` ... `-p40-*` | medium, low |
| 8, 18-20, 34 | As printed: 'VCOM = 1.65V', 'VNC or VNO = 0.3V', 't_OFF VCOM =2 V / =1.5 V', 'on the V+ pin' and 'the VCC pins' full-size, 'self–inductance', '(NC1 to NC2) .This'; notes 8/9 numbered; `**` removed inside the p8, p11, p12, p14-p16 and RSV0016A headings | `-p8-*`, `-p18-vplus-pin-full-size`, `-p19-*`, `-p20-*`, `-p34-notes-numbered`, `-p*-heading-no-emphasis` | low |

No content error found on p2 (TOC, revision history), p4-p7 (Abs Max, ESD, ROC, thermal, EC tables, cell by cell), p21, p22-p25 (packaging, tape-and-reel and box tables, row by row) or p41.
After the fixes: `validate.py --all` reports ts3a5018 REVIEW (unchanged): word/number coverage 95.6/91.3% → 96.6/92.2%, 0 table issues. The one low-coverage page is p35 (DBQ0016A outline): the missing numbers are the second halves of the inch/mm ranges printed '.228-.244' (tokenized as negative numbers) and the invisible 'SCALE 2.800'. Other checks:
- `check_llm_fidelity.py`: ts3a5018 0 spec-table failures (16 tables, 883 cells), numeric subset True.
- `relocate_images.py --check ts3a5018`: OK (69 images). `check_struct_tables.py`: 1 table, 17 rows, 16 ok, 1 loose (unchanged from before the review).
- `unittest` test_validate / test_llm_compact / test_struct_tables: OK (64 tests).

`ts3a5018.llm.md` was regenerated with `tools/llm_compact.py ts3a5018`. Every summary claim in `reports/llm/summaries/ts3a5018.md` was re-checked against the corrected md (p1, p3-p6, p8, p9, p17): 1.8-3.6 V supply and 1.65-3.6 V ROC, r_on 7/10 Ω and Δr_on 0.3/0.8 Ω at 3 V, 300 MHz BW, 0.21% THD, 2 pC Q_C, t_ON 3.5/8 ns, t_OFF 2/6.5 ns, I_+ 2.5/7 µA, t_BBM 18.4 ns, packages, -40 to 85 °C, EN-bar/IN function table. None needed a change.

Not changed / open:
- Manufacturer errata kept as printed: p1 '2000-V Human-Body Mode'; p5 I_COM(OFF) second condition 'VCOM = 3 V, VNC or VNO = 3 V'; p7 X_TALK(ADJ) row at V+ = 3.3 V inside the 2.5-V table; p8 I_NC(ON) MIN '–2.'; p12 Figure 15 axis 'Frequency (MHz)' with ticks to 100 K while the EC condition is 20 Hz to 20 kHz; Figure 2 caption 'V+ = 2.5 V' while the curves span the whole V_COM axis; p18 'C or System Logic'; p24/p25 TS3A5018PWR listed twice with different box sizes; p38 'SEPRATE'; p40 '6xØ0,3' with four vias drawn; p15 Figure 23 termination labeled '50' without unit.
- Running headers/footers, 'MECHANICAL DATA', 'THERMAL PAD MECHANICAL DATA', 'PACKAGE OPTION ADDENDUM'/'PACKAGE MATERIALS INFORMATION' page headers, dates, invisible SCALE texts and the p41 'IMPORTANT NOTICE' footer label omitted as in the other datasheets. Curly 'TI’s' in the p41 notice kept as straight apostrophes, 'Disclaimer:The' kept with a space (repo-wide).
- Repo-wide conventions kept: hyphen-minus in the Abs Max/ROC/EC LaTeX cells, LaTeX for symbols and condition lines, μ/µ as converted, '|' dropped in the packaging table, `- (1)` footnotes, the package drawing title blocks at the heading levels Datalab gave them (only p29 added, p30 aligned to it).
- Figure descriptions remain AI text where not rewritten; all graphs, test circuits, schematics and package drawings were rewritten from the drawings. Read values from the image/PDF.

### tps6287b20 full page-by-page review (2026-10-26)

Scope: all 74 PDF pages of `tps6287b20.pdf`, one page at a time in one session. Each page was checked as a rendered image (110 dpi page, 200 dpi halves, 140-300 dpi crops of the schematics, timing diagrams, graphs and package drawings; the embedded scope screenshots at native resolution) and as `pdftotext -layout` output / PyMuPDF spans (span sizes for full-size vs subscripted symbols, italic/bold flags, vector overbars above SYSTEM_READY), against the `{N-1}` section of `output/tps6287b20/tps6287b20.md`.
154 new fixes (`tps6287b20-p*` ids added after 45debf1; 12 medium, 142 low). `replay_fixes.py` reproduces the md exactly. No Abs Max, ESD, ROC, thermal, EC, I2C timing, register, packaging, tape-and-reel or box table value was wrong (the 20 older `tps6287b20-` structural fixes were re-checked and hold).

| Page(s) | Finding | Fix ids (prefix) | Severity |
|---|---|---|---|
| 1, 14, 45, 54 | Simplified Schematic / Figures 7-1, 10-1, 10-25 rewritten from the drawings: the AI text invented a soft-start network, a C_PG capacitor, a '2.2µF' C_IN, an R_SET divider, a comparator on MODE/SYNC and a PGND pin; MODE/SYNC is tied to VIN, R_EN goes from V_IN to EN, R_PG is a pull-up to V_IO | `-p1-simplified-schematic-description`, `-p14-fig7-1-*`, `-p45-fig10-1-*`, `-p54-fig10-25-*` | medium |
| 4 | Figure 5-1 pinout: VIN is 5, 6, 15, 16 and GND 7, 8, 13, 14 (the text had '13-16: GND') | `-p4-pinout-description` | medium |
| 15, 16, 18, 21, 29, 30 | Functional block diagram (3 MΩ resistors to ground, not pull-ups to VIN; N-channel pull-downs on EN/PG), Figure 8-1 (no sense resistor; τ_aux RC emulates the current), Figure 8-6 (AND gate of SYSTEM_READY-bar and SINGLE-bar drives the EN pull-down), Figure 8-10 (single-input buffer), Figures 8-14/8-15 (N-channel PG transistors, six separate OR inputs) | `-p15-*`, `-p16-fig8-1-*`, `-p18-fig8-6-*`, `-p21-fig8-10-*`, `-p29-*`, `-p30-*` | medium, low |
| 28 | Table 8-10 Power-Good function table: the V_OUT window condition was one row too high and the T_J > T_SD row was attached to V_IN > V_IT+(OVLO) | `-p28-table8-10-rows` | medium |
| 32, 55, 60 | Stacked schematics: Figure 8-16 (no '100 pF' parts; secondary SDA/SCL/VSET/VOSNS/GOSNS grounded, 47 kΩ on SYNC_OUT), empty Figure 10-26 alt filled (same drawing), Figure 10-35 (daisy-chained SYNC_OUT to MODE/SYNC; the AI text had repetitions and an 'input current (I^2C)') | `-p32-*`, `-p55-*`, `-p60-*` | medium |
| 67 | Packaging addendum 'See TPS6287B30LA0WRZVR' (md had 'WRZVF') | `-p67-addendum-see-part-number` | medium |
| 13, 17, 19, 20, 28, 36-38 | Graph and timing descriptions: Figure 6-3/6-5 shapes, Figure 8-4 (alternating skipped pulses), Figures 8-7/8-8 (t_d(EN)1/t_d(EN)2 end at the ramp start, t_d(PG) after the ramp), Figure 8-9 prebias, Figure 8-13 PG timing (hysteresis, short excursions do not toggle PG), Figures 8-19/8-20 (bit pulses, not bytes), 8-22/8-23 (A-bar before P, field shading, R/W-bar) | `-p13-*`, `-p17-*`, `-p19-*`, `-p20-*`, `-p28-fig8-13-*`, `-p37-*`, `-p38-*` | low |
| 50-53, 58, 59, 61 | Application curves: Figures 10-2 to 10-19, 10-27 to 10-30, 10-36 to 10-39 rewritten with shapes and curve order only (five curves, not 'six'; no read-off efficiencies/voltages); scope captures 10-20 to 10-24, 10-31 to 10-33 from the screen legends (VEN not VIN; load current not VIN; an invented 'Bandwidth: 5.00 MHz ... Trigger: C2 EC' block removed). Missing printed conditions added under Figures 10-27 to 10-32 and 10-36 to 10-39, and 'VIN = 3.3V' under 10-22/10-23 | `-p50-*` ... `-p61-*` | low |
| 71-73 | RZV0024A outline, land pattern and stencil descriptions rewritten from the drawings; EXAMPLE BOARD LAYOUT and EXAMPLE STENCIL DESIGN title blocks added | `-p71-*`, `-p72-*`, `-p73-*` | low |
| 3, 7, 8, 10, 11, 20, 23, 37, 46, 49, 56, 57 | As printed: Table 4-3 six spurious empty columns removed; V_IT+(UVLO)/V_IT+(OVLO) without the wrap space; 'td(' full-size in td(Ramp); 'gm' and 'fsw/2048' full-size on p10; t_HD, t_STA etc. no longer nested subscripts; Table 8-2 V_IN subscripts; Table 8-8 'I2C' full-size; R/W-bar in Figure 8-21; f_sw in Equation 6, I_L(PP) in Equation 16, N_ϕ in Equation 24, N_∅ in Equation 30; '1.8nF', '10pF or 22pF' | `-p3-*`, `-p7-*`, `-p8-td-ramp-symbol`, `-p10-*`, `-p11-*`, `-p20-table8-2-*`, `-p23-*`, `-p37-fig8-21-*`, `-p46-*`, `-p49-*`, `-p56-*`, `-p57-*` | low |
| 1, 17, 18, 19, 27, 35, 36, 44 | Errata kept as printed: 'load´s' and 'User´s' with acute accents, 'In forced-PWM mode. the device', a lone '.' line before Figure 8-4, SYSTEM_READY overbars (p18, p19), 'no longer exits', 'deviceswait', 'occured' (twice) | `-p1-load-acute-accent`, `-p17-*`, `-p18-system-ready-overbar`, `-p19-system-ready-overbar`, `-p27-*`, `-p35-*`, `-p36-deviceswait`, `-p44-*` | low |
| many | Captions made bold where plain (Figures 7-1, 8-1, 8-2, 8-13, 8-15, 8-17, 8-18, 10-25, 10-35, 10-40; Tables 7-1, 8-10, 10-5); `**` removed inside 30 headings; Figure 6-5 and Table 8-3 cross-references as links | `-*-caption-bold`, `-*-heading-*-no-emphasis`, `-p21-*-link` | low |

No content error found on p2, p5, p6, p9, p24, p25, p31, p33, p34, p39, p41, p43, p47, p63-p66, p69 or p74.
After the fixes: `validate.py --all` reports tps6287b20 REVIEW (unchanged): word/number coverage 95.3/93.7% → 95.4/93.9%, 1 → 0 low-coverage text pages, geometry 167 / 0 / 8 / 311 unchanged. The one table issue (0 before) is a heuristic false positive: p10 f_SSC TYP is now 'fsw/2048' as printed (full-size lowercase), which the column-shift check treats as prose; it was accepted while it read `$f_{SW}/2048$`. Other checks:
- `check_llm_fidelity.py`: tps6287b20 0 spec-table failures (16 tables, 1056 cells), numeric subset True.
- `relocate_images.py --check tps6287b20`: OK (80 images). `check_struct_tables.py`: 7 tables, 43 rows, 42 ok, 1 loose, 4 bit-layout tables with 0 misplaced fields (unchanged).
- `unittest` test_validate / test_llm_compact / test_struct_tables: OK (64 tests).

`tps6287b20.llm.md` was regenerated with `tools/llm_compact.py tps6287b20`. Every summary claim in `reports/llm/summaries/tps6287b20.md` was re-checked against the corrected md (p1, p3-p7, p9, p16, p18): 2.7-6 V input, 0.4-1.675 V ranges and the 1.675 V or (V_IN - 1.5 V) limit, ±0.8% accuracy condition, 2.6/1.5 mΩ, 1.5/2.25/2.5/3 MHz via FSEL (as printed on p1; the pin is FSET), I_Q 2.1/4.6 mA and I_SD 18/450 µA with their conditions, 3.4 MHz I2C, VA variants without I2C, RZV 3.05 mm × 4.05 mm, -40 to 125 °C, DCS-Control loops, operating modes, JE2 FSET on pin 3, COMP/PG/SYNCOUT functions. None needed a change.

Not changed / open:
- Manufacturer errata and inconsistencies kept as printed: 'FSEL pin' (p1) vs the FSET pin; 'according to .' with the table reference missing (p22); 'single device expect that' (p56); Ψ_JT next to 'Y_JB' in the thermal table (p7); 'CONTROL2:SYNCH_OUT_PHASE' in the EC (p9) vs 'SYNC_OUT_PHASE' elsewhere; Figure 10-34 does not exist (10-33 is followed by 10-35); Figure 10-32 condition 'PWM; TPS62876'; the RZV0024A outline gives '28X' terminal-width callouts for 24 pins; the p6 '(VIN – 1.5 V)' footnote '(1) Whatever VOUT value is lower'.
- Scope measurement tables (Peak-Peak, Max, Min, Measure P1-P3) inside the Figure 10-22/10-23/10-24/10-31/10-32 screenshots are not transcribed; read them from the PDF.
- Running headers/footers, 'PACKAGE OPTION ADDENDUM'/'PACKAGE MATERIALS INFORMATION' page headers, dates, the p1 'An IMPORTANT NOTICE ...' footer and the p74 'IMPORTANT NOTICE' footer label omitted as in the other datasheets. Curly quotes in the p74 notice kept straight (repo-wide).
- Repo-wide conventions kept: hyphen-minus in the Abs Max/ROC/EC LaTeX cells, LaTeX for symbols, equations and some unit cells (including '\text{ }' spacing such as '390 μF', '1.5 nF'), μ/µ as converted, '|' dropped in the packaging table, `**` in the IMPORTANT NOTICE heading, Datalab heading levels for the package title blocks, merged table cells written once in the first row.
- Figure descriptions remain AI text where not rewritten (Figures 6-1, 6-2, 6-4, 8-2, 8-3, 8-11, 8-12, 8-17, 8-18, 8-21, the tape-and-reel, box and solder-mask drawings were checked and kept); read values from the image/PDF.

### sx1509b full page-by-page review (2026-11-28)

Scope: all 37 PDF pages of `sx1509b.pdf`, one page at a time in one session. The base is the agent transcription committed in adbcac5 (`reports/review/bases.json`), not a Datalab conversion. Each page was checked as a rendered image (110 dpi page, 220-500 dpi crops of the timing diagrams, block diagrams, schematics, curves and the image-only package and soldering tables) and as `pdftotext -layout` output / PyMuPDF words, against the `{N-1}` section of `output/sx1509b/sx1509b.md`. The Lin/Log table (p19-p20) and the register overview tables (p22, p26, p27) were also compared cell by cell with the PDF words grouped into rows by script.
14 new fixes (`sx1509b-p*` ids, all low). `replay_fixes.py` reproduces all 16 md files exactly. For sx1509b the `old`/`new` texts keep the `img/` prefix, because its base commit already has it. No pin table, Abs Max, electrical specification, I2C address, Lin/Log, register, package dimension, land pattern or soldering table value was wrong.

| Page(s) | Finding | Fix ids (prefix) | Severity |
|---|---|---|---|
| 10 | Figure 3 curves: the descriptions quoted values read off the plots (Fosc 'just above 2.1'/'just above 1.9', VOL 'about 0.1', VOH 'between 3.4 and 3.45'); rewritten with shape and markers only | `-p10-fig3-*-description` | low |
| 18 | Figure 15: the fade-out staircase ends at the RegData(X) rising edge; it does not start after it | `-p18-fig15-fade-out-timing` | low |
| 33, 34 | Figures 21 and 23: the side-view frame shows a half-circle symbol with aaa and C, not a 'flatness frame' | `-p33-fig21-*`, `-p34-fig23-*` | low |
| 35 | Figure 25: one shaded band between two profile outlines, not 'two shaded profile envelopes' | `-p35-fig25-single-shaded-band` | low |
| 11, 13, 32, 35 | The paragraph after Figures 4, 5, 8, 20 and 25 repeated the alt text with `<sub>`/`<sup>`/overline markup, so `llm_compact.py` kept two copies; made identical to the alt text | `-*-paragraph-same-as-alt`, `-p13-fig8-description-overbar-same-as-alt` | low |

No content error found on p1-p9, p11, p12, p14-p17, p19-p32, p36 or p37. The other figure descriptions (cover application drawing, pinouts, I2C timing, reset timing, frame formats, Figure 8 bit sequence, keypad, level shifting, clock management, LED driver modes, Figure 12 delay curves, Figure 18, application schematic, LED connection, marking) were checked against the drawings and kept.
After the fixes: `validate.py --all` reports sx1509b REVIEW (unchanged): word/number coverage 100.0/98.1%, geometry 63 / 0 / 31 / 496. The 3 low-coverage pages (p7-p9) and the 7 column-shift issues are false positives: the missing numbers are cell dashes joined to the next value ('- 2000' read as -2000), and the flagged cells are literal expressions as printed ('0.7* VCC1,2', 'VCC1,2 – 0.3', '20+0.1Cb'). Other checks:
- `check_llm_fidelity.py`: sx1509b 0 spec-table failures (7 tables, 831 cells), numeric subset True.
- `relocate_images.py --check sx1509b`: OK (40 images). `check_struct_tables.py`: 9 tables, 126 rows, 106 ok, 16 loose, 4 unpaired (merged register cells written once).
- `unittest discover -s tools -p "test_*.py"`: OK (64 tests).

`sx1509b.llm.md` was generated for the first time with `tools/llm_compact.py sx1509b`. The summary `reports/llm/summaries/sx1509b.md` was written in this session and checked claim by claim against the corrected md (p1, p6-p9, p11-p17, p19, p20, p22-p24, p26, p30, p32-p34); its numbers are all in the datasheet (`check_llm_fidelity.py`). It was not cross-checked by a second model, unlike the other summaries.

Not changed / open:
- Manufacturer errata and inconsistencies kept as printed: both Figure 3 top graphs titled 'SX1509B IDDM vs.VDDM (Oscillator Enabled)'; Figure 16 'Minimum intensity duration determined by register RegData(x)'; 'This bit is can only be reset' (RegMisc); 'occured'; 'RegInputBufferDisable' (p32) for RegInputDisable; the p1 'Up to 2kV HBM' against 2000 V (SX1508B) / 1500 V (SX1509B) in the Abs Max table; 'RegKeyData' with one register on the SX1508B and RegKeyData1/2 on the SX1509B; '(input actually not being used, LED connection)' in RegInputDisableA.
- Table 6 address bits printed bold in the PDF (e.g. 0x2**0**) are written without intra-number bold (see adbcac5); the Table 6 ADDR cells and the 'XXXXXX0X' example bits keep their bold.
- Running headers ('ADVANCED COMMUNICATIONS & SENSING', title block, 'Rev 4 – 26th April 2011', page numbers, www.semtech.com) omitted as in the other datasheets; captions written bold although the PDF prints them italic (repo convention); merged cells repeated per row in the EC tables, written once in the register description tables (repo convention).
- Figure descriptions remain written text; read values from the image/PDF.

#### second pass (2026-11-28, Codex)

Independent review from the original PDF, after the first complete Claude review: **all 37 pages reviewed again**, in page order, without skipping pages. Every page was rendered and visually inspected at 108 dpi; Figures 7/9 and package drawings/tables were additionally inspected in 180–216 dpi crops. `pdftotext -layout` and PyMuPDF word positions were extracted for every page. Text, signs, units, sub/superscripts, overbars, pinouts, table columns, register addresses/defaults/bit fields, notes, captions and image references were compared with the corresponding `{N-1}` section. The 512 Lin/Log cells (p19–20) and all four cells of each of the 156 register-overview rows (p22, p26–27) also match the PDF words grouped by their coordinates exactly.

**No new confirmed error in the repo md; no correction applied.** `fixes.json` therefore stays unchanged. Manufacturer errata and the conventions listed in the first-pass section above were verified and retained. The full md and compact md are unchanged. Page-by-page decisions, input SHA-256 hashes, diff classifications and summary claim evidence are in [sx1509b-second-pass.json](sx1509b-second-pass.json).

The independent, unreviewed Datalab conversion at `/home/agents/work/datalab-sx1509b/output/sx1509b/sx1509b.md` was used only as a second opinion, not as the base or authority; neither it nor its images were copied into this repo. A per-page normalized-token diff produced **569 difference blocks**: **0 blocks were confirmed errors on the repo side**, **173 contained Datalab errors or nonliteral curve estimates**, and **396 were presentation/merged-cell differences, repeated boilerplate or equivalent figure descriptions**. These are diff blocks, not a count of distinct underlying defects; a block can contain several defects. All differences were resolved against the PDF render and text/word positions. Examples:

- p1: PDF says GPO, not GPIO; diagram says OSCIO, not OSC1C.
- p4–5: independent output loses `(*1)` digits, misidentifies a pinout as another part, and invents pin 0; repo pin assignments agree with the PDF.
- p10, p16, p20: independent output invents tables read off curves, changes a printed graph title, miscounts plots and reverses the logarithmic-curve slope description; no estimates were imported.
- p12–19: independent reset/LED descriptions reverse polarity or misdescribe timing, frame braces or signal traces; repo descriptions agree with the drawings.
- p23, p29: PDF really prints `occured`; silent spelling corrections in the independent output were rejected. Register names, clock exponent grouping, all register default values and pin/bit mappings were checked.
- p32–36: independent output misconnects application pins, adds a wrong package size/pitch, miscounts land-pattern pads, confuses reflow intervals and uppercases printed lowercase lot-code placeholders; repo agrees with the PDF.

The summary received its independent second-model cross-check: **all 15 feature/operation bullets verified against the full md and PDF; no change required**. Evidence is recorded by claim in the JSON audit, and `reports/llm/summaries/CROSSCHECK.md` now records this check. The existing `sx1509b.llm.md` equals `tools/llm_compact.compact(md, source_path, summary)` byte for byte; regeneration was unnecessary because the source did not change.

Verification:

- `replay_fixes.py`: all 16 full md files reproduced exactly, 0 differences (2390 existing fixes).
- `validate.py --all`: completed without execution errors. sx1509b remains REVIEW, word/number coverage 100.0/98.1%, geometry 63 OK / 0 mismatched / 31 unverifiable / 496 out of scope. Its seven expression/column warnings and three low-number-coverage pages were rechecked against the PDF: unchanged heuristic false positives, as documented above.
- `check_llm_fidelity.py`: all 16 datasheets pass; sx1509b 7 specification tables, 136 rows, 831 nonempty cells, 0 failures, numeric source subset True.
- `relocate_images.py --check sx1509b`: 40 images and 40 references, OK.
- `check_struct_tables.py`: unchanged 9 tables / 126 rows, 106 OK / 16 loose / 4 unpaired, 0 missing. The four unpaired rows were checked visually; register identifiers/defaults occupy vertically merged cells.
- `unittest discover -s tools -p 'test_*.py'`: 64 tests, OK. `git diff --check`: clean.

No new unresolved content question. Work was committed in small page batches. `git push origin main` was attempted after each commit but failed because HTTPS authentication was unavailable (`could not read Username for 'https://github.com'`); no merge conflict was reported and no rebase or force-push was performed. Commits remain local pending authenticated push.

### txb0604 full page-by-page review (2026-11-28)

Scope: all 46 PDF pages of `txb0604.pdf` (TI SCES983B, October 2025, revised June 2026), one page at a time in one session. The base is the Datalab first-pass conversion committed in 7ae722b (`reports/review/bases.json`); its md already had `img/` paths, so the `old`/`new` texts keep `img/` (as for sx1509b). Each page was checked as a rendered image (110 dpi page, 220-400 dpi crops of the pinouts, block diagrams, test circuits, waveforms, graphs, scope screenshot, layout and package drawings) and as `pdftotext -layout` output / PyMuPDF words grouped into rows by y coordinate (EC, switching, T_MAX, operating-characteristics, thermal, packaging and tape-and-reel tables, cell by cell against the MIN/TYP/MAX/UNIT x positions) and spans (span sizes for full-size vs subscripted symbols), against the `{N-1}` section of `output/txb0604/txb0604.md`.
114 new fixes (`txb0604-p*` ids; 1 high, 35 medium, 78 low). `replay_fixes.py` reproduces all 17 md files exactly.

| Page(s) | Finding | Fix ids (prefix) | Severity |
|---|---|---|---|
| 8 | EC table p8: every value from V_OLB to C_io (V_OLB, I_I, I_OFF, I_OZ, I_CCA, I_CCB, I_CCA + I_CCB, I_CCZA, I_CCZB, C_i, C_io) is printed under MAX of both temperature ranges; the md had them all under MIN | `-p8-ec-values-in-max-columns` | high |
| 7 | V_OHA 'VCCA - 0.2/0.4' are MIN values of both temperature ranges, V_OLA 0.04 is MAX of both; the md had MIN/MAX(85 °C) and both 0.04 under MIN | `-p7-voha-vola-columns` | medium |
| 12, 13, 16 | 'Mbps' was in the 3.3 V MAX column (Data Rate, 5.7 and 5.8 tables) or MAX (5.10 T_MAX table) instead of the merged UNIT cell | `-p12-data-rate-unit-column`, `-p13-*`, `-p16-tmax-unit-column` | medium |
| 1, 3, 21, 22, 25, 27 | Drawings rewritten: typical application block diagram (a 'flip-flop with clock' in the AI text), the four pinouts (an '8-pin dual-channel optocoupler', '16-pin', a nonsense RWB pin table, the RGY right side in reverse), 7.2 functional block diagram (NPN transistors invented), Figure 7-1 (T1-T4 called 'one-shot timers'), 8.2 typical application ('TXB064', invented mermaid graph, OE pulldown missing), 10.2 layout example (NC/GND pins routed 'To Controller', B-side series resistors missing) | `-p1-*`, `-p3-fig4-*-pinout-description`, `-p21-*`, `-p22-fig7-1-*`, `-p25-*`, `-p27-*` | medium |
| 18 | Figures 5-1 to 5-3: tables of capacitances estimated from the curves removed (`*-figure-curve-table-removed` pattern), descriptions give the curve order only | `-p18-fig5-*-figure-curve-table-removed` | medium |
| 19, 20, 23, 24 | Figure 6-3 '2 x VCCO' (not VCC), Figure 6-4 (VCC1/VCC0, t_PLH/t_PHL called input rise/fall times), Figure 7-3 Z_OS/Z_S subscripts, Figure 7-4 (t_DCW called 'the duration of a dummy cycle') | `-p19-fig6-3-*`, `-p20-fig6-4-*`, `-p23-*`, `-p24-fig7-4-*` | medium, low |
| 26 | Figure 8-1 scope screenshot: the transcribed Measure statistics, channel/timebase/trigger boxes and cursor readouts removed (as for the tps6287b20/tps22990 screenshots), waveforms described | `-p26-fig8-1-scope-values` | medium |
| 31-45 | Tape/quadrant/box drawings and all package drawings (RUT0012A, RWB0012A, PW0014A, RGY generic view, DYY0014A outlines, land patterns, solder mask details, stencils) rewritten from the drawings: e.g. pin numbers read as dimensions, '3x3 grid', '8-pin' TSSOP, 0.1 C called a radius, NSMD/SMD reversed on p44; 10 missing page title blocks added; drawing number 4231541/A added; two images on one line split (p39) | `-p31-*` ... `-p45-*`, `-*-title-block` | medium, low |
| 6, 9-16, 19, 24 | As printed: R_θJA etc. without the inserted comma; 'VCCA = ...' full-size in the switching-table subtitles; 5.10 subtitle split from the heading; 'ZO = 50W' (printed with W, ArialMT); 'specificy'; 'NC − No internal connection' with U+2212; C_i/C_io lowercase subscripts; table notes as '- (1)' items | `-p6-*`, `-p9-*` ... `-p16-*`, `-p19-zo-50w-as-printed`, `-p24-specificy-as-printed`, `-p3-*-nc-note-minus-sign`, `-p8-ci-*` | low |

No content error found on p2 (TOC), p4 (Table 4-1, cell by cell), p5 (Abs Max, ESD, ROC), p11, p14 (values), p17, p28 (support, revision history), p29, p30 (packaging addendum), p46 (notice). All switching-table values (p9-p16) matched the PDF words; the only table problems were column placement.
After the fixes: `validate.py --all` reports txb0604 OK (46 pages, word/number coverage 97.1/95.7%, geometry 55 / 0 / 0 / 347, 0 table issues). Other checks:
- `check_llm_fidelity.py`: txb0604 0 spec-table failures (20 tables, 2230 cells), numeric subset True; all other datasheets unchanged and passing.
- `relocate_images.py --check txb0604`: OK (47 images). `check_struct_tables.py`: 3 tables, 40 rows, 33 ok, 7 loose, 0 missing.
- `unittest discover -s tools -p "test_*.py"`: OK (64 tests).

`txb0604.llm.md` was generated for the first time with `tools/llm_compact.py txb0604`. `tools/llm_compact.py` now keeps '...' between digits (dot-leader removal turned the printed label 'IO0...3' into 'IO03', which failed the numeric subset); no other `.llm.md` changed. The summary `reports/llm/summaries/txb0604.md` was written in this session and checked claim by claim against the corrected md (p1, p5, p9-p15, p21-p24, p26, p27); its numbers are all in the datasheet (`check_llm_fidelity.py`). It was not cross-checked by a second model.

Not changed / open:
- Manufacturer errata kept as printed: 'Hight-to-Low' and 'Ouput Rise/ Fall Time' (switching tables); p6 RWB (X2QFN) '14 PINS' (12-pin package) and 'YJT'/'YJB' for Ψ; p4 Table 4-1 RGY cell empty in the Thermal pad row; p5 'A/B Port' ESD rows; p14 t_PHL A→B at -40 °C to 125 °C, C_L = 15pF '4 / 11.2' vs '3.7 / 11.7' at -40 °C to 85 °C; p17 'B: outputs disabled' in the 2V/3.3V rows with OE = V_CCA (outputs enabled); p18 Figure 5-3 x-axis 'VCCA (V)' while the caption says V_CCB; p19 'ZO = 50W'; p21 'If for open-drain signal translation'; p24 'The ensure proper bus timing', '4.16ns → 5 dummy cycles', 'specificy'; p26 'draft estimate', 'is the counting the variation of the serial resistor'.
- Hyphen/minus signs: the Abs Max/ROC/EC cells keep the conversion's '−' (the PDF prints '–'), as in the other datasheets. 'C_L =15pF' spacing varies between the LaTeX and HTML forms of the conversion; not changed.
- Running headers/footers, 'PACKAGE OPTION ADDENDUM'/'PACKAGE MATERIALS INFORMATION' page headers, dates and the p1 IMPORTANT NOTICE footer omitted as in the other datasheets; curly apostrophes kept straight; Datalab heading levels kept for the package title blocks.
- Figure descriptions are written text (all drawings on p1, p3, p19-p27, p31-p45 rewritten or checked against the drawings); read values from the image/PDF.

#### second pass (2026-11-28, Codex)

Independent second pass after the complete Claude review: **all 46 pages reviewed in page order**. The resumed session found completed page-by-page evidence through p46 in `txb0604-second-pass.json` and commits `1120025`, `f036f4b`, `37e79c7`, `f3da5cf`, `e9e98ef`, `500e115`, `b9d9032`; it completed the pending checks and this log without repeating those pages. HEAD at resumption equals `b9d9032` in content: the subsequent discard/revert pair has no net changes. The base remains the Datalab conversion at `7ae722b`, as recorded in `bases.json`.

Each page was rendered and visually inspected at 120 dpi, with higher-resolution crops as needed, alongside per-page `pdftotext -layout` output and PyMuPDF word coordinates. The installed pdftotext is a pdfminer wrapper that accepts but ignores `-layout`; geometry was therefore checked using PyMuPDF. Full per-page decisions and the additional numeric column audit are in [txb0604-second-pass.json](txb0604-second-pass.json).

**Six confirmed corrections**, already committed in small page batches and recorded as exact replacements in `fixes.json`:

| Page | Correction | Fix id (after `txb0604-`) |
|---|---|---|
| 23 | Figure 7-2 is an input current-versus-voltage characteristic, previously described as a triangular pulse/waveform. Printed symbolic levels retained; no estimated numerical data added. | `p23-second-pass-current-voltage-description` |
| 33 | Optional-terminal (0.15) reference spans terminal width at the package edge, not a terminal-to-body gap. | `p33-second-pass-optional-terminal-reference-width` |
| 36 | End-view 0.05/0.00 and (0.13) TYP dimensions are horizontal terminal extents, not standoff/thickness. | `p36-second-pass-end-view-horizontal-dimensions` |
| 37 | (1.3) spans side-pad vertical centerlines, not pad 12/9 centers. | `p37-second-pass-land-pattern-dimension-reference` |
| 38 | (1.3) spans side-aperture vertical centerlines, not aperture 12/9 centers. | `p38-second-pass-stencil-dimension-reference` |
| 39 | Removed a spurious em dash before SEE DETAIL A; the leader is part of the drawing. | `p39-second-pass-detail-a-label` |

All other pages required no new confirmed correction. Manufacturer errata and existing transcription conventions listed above were retained; figure descriptions contain no estimated curve-value tables. The independent numeric row-order audit on p9–15 verified **132 rows / 612 numeric cells** against the printed MIN/TYP/MAX x-coordinate columns, all exact matches, without fuzzy row selection or numeric-value fallback.

The summary's **11 feature/operation bullets** were independently checked against the full md (page evidence in the JSON audit); no change required. The audit previously said 13 bullets: this bookkeeping count was corrected to 11. The cross-check is now recorded in `reports/llm/summaries/CROSSCHECK.md`. `tools/llm_compact.py txb0604` was rerun after resumption; it reproduces the current compact file byte for byte, including the six corrections already incorporated in the page-batch commits.

Final checks:

- `replay_fixes.py`: all 17 md files reproduced exactly, 2510 fixes, 0 differences.
- `validate.py --all`: txb0604 OK, 46 PDF/Markdown pages, word/number coverage 97.1/95.7%, 0 low-coverage text pages, 0 table issues; geometry 55 OK / 0 mismatched / 0 unverifiable / 347 out of scope.
- `check_llm_fidelity.py`: all 17 datasheets pass; txb0604 20 specification tables / 322 rows / 2230 cells, 0 failures, numeric source subset True.
- `check_struct_tables.py`: txb0604 3 tables / 40 rows, 33 OK / 7 loose, 0 missing / 0 unpaired.
- `relocate_images.py --check txb0604`: 47 images / 47 references, OK.
- `unittest discover -s tools -p 'test_*.py'`: 64 tests, OK. `git diff --check`: clean.

No new unresolved content question. No Datalab call or port opening. `git push origin main` was attempted during closure but failed because HTTPS authentication is unavailable (`could not read Username for 'https://github.com': No such device or address`). This is not a merge conflict; no rebase or force-push was performed. Commits remain local pending authenticated push.

### m24c64 full page-by-page review (2026-11-28)

Scope: all 50 PDF pages of `m24c64.pdf` (ST DS6638 Rev 38, February 2023), one page at a time in one session. The base is the Datalab first-pass conversion committed in a729b03 (`reports/review/bases.json`); its md already had `img/` paths, so the `old`/`new` texts keep `img/` (as for sx1509b and txb0604). Each page was checked as a rendered image (110 dpi page, 260-400 dpi crops of the pinouts, block diagram, timing diagrams, graphs, circuits, package outlines and footprints, overbars), PyMuPDF words grouped into rows by y coordinate (every table cell against the Min/Typ/Max/Unit x positions), PyMuPDF spans (subscript vs full-size symbols) and a word-level diff of the PDF text against the `{N-1}` section of `output/m24c64/m24c64.md`.
65 new fixes (`m24c64-p*` ids; 3 high, 24 medium, 38 low). `replay_fixes.py` reproduces all 18 md files exactly.

| Page(s) | Finding | Fix ids (after `m24c64-`) | Severity |
|---|---|---|---|
| 2, 3, 4 | Pinouts wrong in the AI text: Figure 2 (8-pin: VCC on pin 7, WC on pin 8, SDA missing; printed 8 VCC, 7 WC, 6 SCL, 5 SDA), Figure 5 (WLCSP5: VCC at A2, WC at C2) and Figure 6 (WLCSP8 bumps compressed into columns 1-3 instead of the staggered 1-5 layout of Table 4) | `p2-fig2-8pin-pinout-description`, `p3-fig5-wlcsp5-pinout-description`, `p4-fig6-wlcsp8-pinout-description` | high |
| 1 | Title block 'M24C64-W M24C64-R M24C64-F M24C64-DF / Datasheet' missing; UFDFPN8 icon described as 'a film strip' | `p1-title-part-numbers`, `p1-ufdfpn8-icon-description` | medium |
| 2, 3, 5, 7 | Figure 1 logic diagram ('microcontroller', invented mermaid graph), Figure 3 UFDFPN5 pinout (pin 2 listed once), Figure 4 triangle position, Figure 7, Figure 8 block diagram (arrows rechecked one by one) rewritten; glued 'caption![image]' lines split | `p2-fig1-*`, `p3-fig3-*`, `p3-fig4-*`, `p5-fig7-*`, `p7-fig8-*` | medium, low |
| 8, 12, 13, 16, 21, 28 | Timing figures: Figure 9 START/STOP defined as SCL edges, Figure 10/11 WC called 'write cycle' and 'a pulse' (it is held low/high), Figure 11 text repeated six times, Figure 13 invented a fifth read mode, Figure 14 'two waveforms', Figure 17 invented symbols (t_H1XH2, t_HDHL, t_DHHW) | `p8-fig9-*`, `p12-fig10-*`, `p13-fig11-*`, `p16-fig13-*`, `p21-fig14-*`, `p28-fig17-*` | medium, low |
| 27 | Figures 15/16: tables of resistor values estimated from the R_bus x C_bus lines removed (`*-figure-curve-table-removed` pattern); the circuit (R_bus and C_bus both on SDA) and the printed 30 pF / 4 kΩ point described | `p27-fig15-figure-curve-table-removed`, `p27-fig16-figure-curve-table-removed` | medium |
| 29-42 | All package outline and footprint descriptions rewritten from the drawings (WLCSP4/5/8, UFDFPN5/8, TSSOP8, SO8N): e.g. D/E called 'Diameter'/'Height', '3x3 grid' for the 3-2-3 WLCSP8 bumps, TSSOP8 footprint with '5 blocks', SO8N footprint '0.6 top row width', UFDFPN5/8 footprint dimensions misassigned | `p29-*` ... `p42-*` | medium, low |
| 10, 11, 13, 16, 17, 45 | Overbars: R/W bit printed with the bar over W only (Table 5, 5.1, 5.2.1); WC overbars restored in 5.1.2, 5.2 and the rev 38 history row; Table 6/7 spurious separator rows removed | `p10-*`, `p11-*`, `p13-page-write-wc-overbars`, `p16-read-ops-wc-overbar`, `p17-*`, `p45-*` | low |
| 5, 21-26, 30, 33-34, 39-41 | As printed: '(E2, E1,E0)', '(E2,E1,E0)', '(0,0,1)' (two paragraphs), 'E0,WC', 'WC,Ei', 'fc= 400 kHz', 'Vcc'/'TA' full size in Table 17 note 1, 'Rbus × Cbus' unsubscripted in Table 20 note 5, 'tSU:WC'/'tHD:WC' full size in Table 19 Alt., V_CC(min) with full-size (min); drawing IDs 'A0Z7_PTc_…', 'A0UK_UFDFN5_ME_V3', 'O7_SO8_ME_V2', 'O7_SO8N_FP_V2' (letter O) and the visible IDs missing from the md added | `p5-*`, `p21-*` ... `p26-*`, `p29-*`, `p30-*`, `p32-*` ... `p42-*` | low |
| 19-43 | Table notes: the conversion's '- 1. …*' items with unmatched asterisks and italics split around `<sub>` repaired as numbered italic notes; the doubled numbering printed in Tables 21/22 ('1. 1. Values…') kept | `*-notes-markup`, `p30-table21-notes-as-printed`, `p32-table22-notes-as-printed` | low |

All table values (Tables 1-30) matched the PDF words cell by cell; the only table defects were markup, symbol typography and the notes. No content error on p6, p9, p14, p15 (flowchart and its mermaid graph match the drawing), p18, p20 (Tables 9-12), p44, p46-p50.

`m24c64.llm.md` was generated for the first time with `tools/llm_compact.py m24c64`. The summary `reports/llm/summaries/m24c64.md` (9 feature and 8 operation bullets) was written in this session from the corrected md and checked claim by claim against it (p1, p2, p5, p6, p10-p26, p43, p44); all its numbers are in the datasheet (`check_llm_fidelity.py`). It has not been cross-checked by a second model (no CROSSCHECK.md entry yet).

Checks:
- `replay_fixes.py`: 18 md files, 2575 fixes, 0 differences.
- `validate.py --all`: m24c64 BAD, unchanged from the a729b03 base (same 6 table issues, 11 low-number-coverage pages; word/number coverage 98.1/90.1% vs 98.1/90.2% at the base). All are heuristic false positives: '-' placeholders in the mechanical-data tables and '- 50' text read as negative numbers (p20, p25, p30-p42), TOC dot leaders (p46, p47), 'see note (1)' merged across Min/Max (p19), the two Min sub-columns of Table 11 (p20, printed 1.6(1) / 1.7 under one 'Min.' header) and the 0°/8° angle rows (p37, p39). Geometry 84 OK / 3 mismatched (the Table 11 rows) / 8 unverifiable / 240 out of scope. Other datasheets unchanged.
- `check_llm_fidelity.py`: all 18 datasheets pass; m24c64 20 spec tables / 227 rows / 1387 cells, 0 failures, numeric subset True.
- `relocate_images.py --check m24c64`: 42 images / 42 references, OK. `check_struct_tables.py`: m24c64 has no register/pin tables in its scope (0 tables).
- `unittest discover -s tools -p "test_*.py"`: 64 tests, OK.

Not changed / open:
- Manufacturer errata kept as printed: Table 25 TSSOP8 E1 Max '0.0177' in the millimeters column (inches value; 4.500 expected); Table 26 SO8N c inches Min '0.0030' (0.100 mm = 0.0039); Tables 22 and 27 print aaa-eee in the Typ column; 'determinated', 'protusions', 'interleads flash'; 'There is no min. or max. values'; 'Table 3:WLCSP 5-bumpsignals vs.bump position' and 'connections(M24C64- DFCT6TP/K)' in the revision history; 'an read identification page instruction'; 'Figure 15 and Figure 16 indicates'.
- Conventions kept from the conversion: '-40' with hyphen where the PDF prints '–40' (Tables 9, 10), straight quotes, Datalab heading levels (e.g. '### 9.5', '#### 2.6.1'), links shown as `[text](#)`, and the part-number links in section 1.
- '1Cd_WLCSP5_ME_V3' on p31 is white (invisible) text and was not added; running headers/footers omitted as in the other datasheets.
- Figure descriptions are written text (all drawings on p1-p5, p7, p8, p12, p13, p16, p21, p27-p42 rewritten or checked against the drawings); read values from the image/PDF.
- `tools/review/add_datasheet.sh` showed an uncommitted `GIT_TERMINAL_PROMPT=0` line during this session that was not made by this review; it was left uncommitted.

#### second pass (2026-11-28, Codex)

Independent second pass after the complete Claude review: **all 50 pages reviewed in page order**, from the PDF and the current full Markdown, using base `a729b03` from `bases.json`. Each page was rendered at 110 dpi and visually inspected; `pdftotext -layout` text and PyMuPDF word coordinates were extracted for every page. The installed `pdftotext` is a pdfminer wrapper that accepts but ignores `-layout`, so column placement was checked with the PDF images and PyMuPDF x positions. Higher-resolution crops confirmed the Figure 17 timing endpoint (240 dpi) and Figure 25 footprint dimension endpoints (350 dpi). Per-page decisions and the summary claim references are in [m24c64-second-pass.json](m24c64-second-pass.json).

Four confirmed corrections to generated figure descriptions, recorded as exact replacements in `fixes.json`:

| Page | Correction | Fix id (after `m24c64-`) |
|---|---|---|
| 15 | Figure 12 annotation points to the YES path after ACK returned, before the next-operation decision; it does not point at the Start condition box. | `p15-second-pass-polling-annotation-target` |
| 28 | Figure 17 middle waveform: the printed tW dimension ends at the SCL rising edge before Start; the separate tCHDL dimension runs from that edge to Start. | `p28-second-pass-write-cycle-dimension-endpoint` |
| 29 | Figure 18 generated alt text referred to DC Table 16; the mechanical dimensions are in Table 21. | `p29-second-pass-outline-table-reference` |
| 32 | Figure 21 generated alt text placed the middle pad to the right; it is centered between the outer columns. The following description was already correct. | `p32-second-pass-footprint-center-pad` |

No new confirmed error in the printed prose, bits or Tables 1–30. Pinouts, mirrored views, timing sequences, circuit junctions, mechanical drawing dimensions, footnotes, captions and page references were checked. No estimated curve-value tables remain in the figure descriptions. Manufacturer errata and the transcription conventions listed above were retained. Figure 25 also prints an overall 1.600 span alongside 0.500 pitch and 0.300 pad width; these labels are copied as drawn, without reconciling their arithmetic.

All **17 summary bullets (9 features, 8 operation)** were independently checked against the full md and PDF. Two summary corrections: qualified the R/F 1 µA standby limit by its actual supply conditions and the Table 16 override conditions; added the unsawn-wafer delivery exception (last byte 1FFFh contains 22h). These changes are recorded in the JSON audit and `reports/llm/summaries/CROSSCHECK.md`. `m24c64.llm.md` was regenerated using `tools/llm_compact.py m24c64`.

Checks:

- `replay_fixes.py`: all 18 full md files reproduced exactly, 2579 fixes, 0 differences.
- `validate.py --all`: m24c64 remains BAD with 50 PDF/Markdown pages, 98.1/90.1% word/number coverage, 11 low-number-coverage pages and 6 table issues. Geometry: 84 OK / 3 mismatched / 8 unverifiable / 240 out of scope. The six issues were independently checked: p19 soldering-temperature note spans Min/Max; p20 Table 11 has two Min subcolumns (three rows); p37/p39 angle limits are 0°/8°. Coverage losses are the previously documented placeholder-minus parsing and TOC dot leaders. These are heuristic false positives, not newly confirmed transcription errors.
- `check_llm_fidelity.py`: all 18 datasheets pass; m24c64 20 specification tables / 227 rows / 1387 nonempty cells, 0 failures, numeric source subset True.
- `relocate_images.py --check m24c64`: 42 images / 42 references, OK. `check_struct_tables.py`: m24c64 has 0 tables in its scope; it does not verify the manually inspected pinouts.
- `unittest discover -s tools -p 'test_*.py'`: 64 tests, OK. `git diff --check`: clean.

No new unresolved content question. No Datalab call or port opening. Small page-batch commits were made and `git push origin main` attempted after each. Early attempts failed because HTTPS authentication was unavailable (`could not read Username for 'https://github.com': terminal prompts disabled`); the final push succeeded, publishing the review through commit `129a45f` to `origin/main`. No merge conflict occurred, so no rebase or force-push was performed. The pre-existing modification to `tools/review/add_datasheet.sh` was left untouched and uncommitted.

### ads7953 full page-by-page review (2026-11-28)

Scope: all 87 PDF pages of `ads7953.pdf` (TI SLAS605C, ADS7950-ADS7961, June 2008 - revised July 2018; addendum pages dated 10-Nov-2025 / 10-Aug-2026), one page at a time in one session. The base is the Datalab first-pass conversion committed in ce76e14 (`reports/review/bases.json`); its md already had `img/` paths, so the `old`/`new` texts keep `img/`. Each page was rendered (75-130 dpi full page, 200-300 dpi crops of pinouts, timing diagrams, flowcharts, schematics, curves and package drawings) and compared with a word-level diff of the PyMuPDF text against the `{N-1}` section, PyMuPDF word x positions for every MIN/TYP/MAX/UNIT cell (`tools/review/pdfrows.py`), and line/span extraction for the flowchart box texts. The 30-pin TSSOP mechanical pages (p81-p83) are raster images in the PDF and were checked visually only.
147 new fixes (`ads7953-p*` ids; 7 high, 84 medium, 56 low). `replay_fixes.py` reproduces all 19 md files exactly.

| Page(s) | Finding | Fix ids (after `ads7953-`) | Severity |
|---|---|---|---|
| 5, 6 | Pinouts: AI text called the TSSOPs 'DIP28/DIP20/DIP16', the ADS7952 38-pin table dropped pin 14, the ADS7951 30-pin table swapped number/name columns, the ADS7952 32-pin VQFN listed only 8 pins and the ADS7953 VQFN put CH0-CH15 on pins 14-29; all six pinouts rewritten pin by pin (cross-checked with the Pin Functions tables on p6-p9). 24-pin VQFN pin 24 'REFV' -> REFP | `p5-pinouts-rewritten-from-drawing`, `p6-vqfn24-ads7951-pin24-refp` | high, medium |
| 12, 14 | Absolute input range 'VREF + 0.2' / '2*VREF + 0.2' placed under TYP; printed right-aligned under MAX | `p12-*`, `p14-*` | high |
| 17 | Timing Requirements: the +VBD = 1.8/3/5 V conditions sat in the MIN column, pushing every MIN value (tq, tsu1, th1, tsu2, th2, tw1, twh, twl) into NOM; table rebuilt with a condition column | `p17-timing-table-condition-column` | high |
| 32, 34, 38 | Figures 50, 52, 55 (manual / Auto-1 / Auto-2 entry flowcharts): the printed box texts (Sample/Mux/Range/SDI DI15..0/SDO/GPIO per frame) were missing; transcribed line by line from the PDF text | `p32-fig50-*`, `p34-fig52-*`, `p38-fig55-*` | high |
| 11 | Thermal tables: R_thA / R_thC(top) / R_thB / R_thC(bot) -> R_θJA, R_θJC(top), R_θJB, R_θJC(bot) | `p11-thermal-metric-theta-j-symbols` | medium |
| 15, 16 | Test conditions (supply current, Range 1/2, gain error, crosstalk) in the unnamed sub-parameter column moved to TEST CONDITIONS | `p15-*`, `p16-*` | low |
| 20-27, 49, 51 | Typical characteristics and application curves (Figures 5-48, 64, 65, 67, 68): AI tables of values estimated from curves/histograms removed (`*-figure-curve-table-removed`), descriptions rewritten with printed axes, conditions and curve order only; Fig 14 AI text had INL max = INL min, Fig 43 'AIMP' | `p20-*` ... `p27-*`, `p49-*`, `p51-*` | medium |
| 1, 18, 19, 29, 33, 35, 37, 39, 40, 42, 44, 46-48, 50 | Diagrams: block diagram called 'a THS4031 IC'; timing diagrams said CS 'high during the frame', 'I2C bus', CS 'Clock Select/Control Signal'; functional block diagram arrows reversed; Fig 60/63/66 listed SDI/SCLK/CS/GPIO2-3 as outputs, OPA192 + input 'tied to 5V'; Fig 62 missed the 5 pF; Fig 49 mermaid lacked manual -> Auto 2 | `p1-*`, `p18-*`, `p19-*`, `p29-*`, `p31-*`, `p33-*`, `p35-*`, `p37-*`, `p39-*`, `p40-*`, `p42-*`, `p44-*`, `p46-*` ... `p50-*` | medium, low |
| 52, 53, 67-86 | Layout, tape-and-reel ('fishing reel'), tube ('T-tube') and mechanical drawings rewritten from the drawings (e.g. RHB stencil text in inches with 34 repeated lines, '28-pin'/'24-pin'/'16-pad' counts, 19+20 pins on the 38-pin TSSOP); page titles (EXAMPLE BOARD LAYOUT / STENCIL DESIGN, package name, height) and drawing number 4204104/H restored | `p52-*`, `p53-*`, `p67-*` ... `p86-*` | medium, low |
| 1, 2, 7, 28, 29, 41, 46, 47, 54 | As printed: '2 x VREF' / '2xVREF' (letter x), 'ADCSs', overbars on CS (p28) and PD (p29); escaped-asterisk link markup | `p1-features-*`, `p2-*`, `p7-*`, `p28-*`, `p29-power-saving-pd-overbar`, `p41-*`, `p46-adcss-as-printed`, `p47-*-link-markup`, `p54-*` | low |

All table values (Tables 1-14, EC tables, pin tables, addendum and tape-and-reel tables p56-p72 compared row by row against PDF lines) match the PDF after the fixes above. No content error on p3, p4, p8-p10, p13, p30, p36, p43, p45, p55-p66, p68, p70, p72, p87.

`ads7953.llm.md` was generated for the first time with `tools/llm_compact.py ads7953`. The summary `reports/llm/summaries/ads7953.md` (9 feature and 7 operation bullets) was written in this session from the corrected md and checked claim by claim against it (p1, p5, p6, p10, p12, p13, p17, p28-p30, p33-p47, p51); all its numbers are in the datasheet. It has not been cross-checked by a second model.

Checks:
- `replay_fixes.py`: 19 md files, 2726 fixes, 0 differences.
- `validate.py --all`: ads7953 REVIEW (base ce76e14: BAD). Word/number coverage 87.6/82.5% (base 84.9/81.5%), low-text pages 4 (base 7), wrong column 0 (base 39), column shift 3 (base 42), geometry 185 OK / 2 mismatched / 11 unverifiable (base 160 / 26 / 12). Remaining findings are as printed: 'MSB First' spanning MIN-MAX (p13, p15, p16), SNR+distortion rows without their own unit (p14, p16), Supply current static state TYP 1.05 > MAX 1 (p15), and the two 'VREF + 0.2' geometry mismatches (p12, p15): the cells are right-aligned to the MAX column edge (x1 = 505 like 'VREF' in the MAX column above), a geometry heuristic false positive. Low coverage comes from vector drawings whose labels are only in descriptions.
- `check_llm_fidelity.py`: 19/19 pass; ads7953 16 spec tables / 282 rows / 977 cells, 0 failures, numeric subset True (extra '271' x2 from the SLUA271 link URL kept by the compactor). Eight figure descriptions had the paragraph differ from the alt text only by overline/subscript markup; they were made identical (`*-description-alt-paragraph-identical`) so the deduplication recognizes them.
- `relocate_images.py --check ads7953`: 105 images / 105 references, OK. `check_struct_tables.py`: ads7953 10 tables, 158 rows, ok 83, loose 59, missing 0, unpaired 16 (the two 8-row VQFN pin tables: their pin numbers are not on one PDF text line, expected for drawn pinouts).
- `unittest discover -s tools -p "test_*.py"`: 64 tests, OK.

Not changed / open:
- Manufacturer errata kept as printed: Alarm threshold max '4092 LSB' for the 10-bit devices (p14, also in the revision history); Supply current static state TYP 1.05 / MAX 1 mA (p15); V_OL 0.4 printed in the MIN column (p13, p15, p16); SFDR '-78 dB' for 8-bit (p16); 'DOI5..DOI2' in Table 1; 'DI11-14' in Table 13; 'roles over'; 'ADCSs'; 'Interace Supply' axis labels; 'TUE Min- LSB'; '0001binary', 'CSand', unbalanced quotes ('frame n-1’') and 'Auto -1'/'Auto -2' in the flowchart boxes; '260C' in the MSL note; 'ADS79xx-Q1' in 9.2.2.2; '38 X 0.5' pitch on the DBT0038A outline.
- Conventions kept from the conversion: '-' instead of '–' in several EC cells and in the flowchart/graph text, Datalab heading levels ('######' continued headings), revision-history and TOC rendered as tables, link targets '#', the running part-number header and the folder icons on p1 not transcribed.
- Figure descriptions are written text (all drawings rewritten or checked); read values from the image/PDF. The 24-pin VQFN pinout texts on p6 (correct apart from REFV) and some label lists extracted by Datalab from drawings were kept.
- `tools/review/add_datasheet.sh` had an uncommitted `GIT_TERMINAL_PROMPT=0` line not made by this review; left uncommitted.

#### second pass (Codex, 2026-11-28)

Independent review of **all 87 PDF pages, in page order**, against the full Markdown from base `ce76e14`. Every page was rendered at 110 dpi and visually inspected, with per-page `pdftotext -layout` extraction and PyMuPDF word coordinates. The installed `pdftotext` is a pdfminer wrapper accepting `-layout` as a no-op; column placement was established from the images and word positions. Enlarged 250–300 dpi crops resolved ambiguous labels and dimension endpoints. Pages 81–83 are raster-only and were checked visually. Per-page decisions and the summary claim references are recorded in [ads7953-second-pass.json](ads7953-second-pass.json).

Nine confirmed corrections recorded as exact replacements in `fixes.json`:

| Page | Correction | Fix id (after `ads7953-`) |
|---|---|---|
| 1 | Restored the omitted first-page IMPORTANT NOTICE / PRODUCTION DATA paragraph. | `p1-second-pass-important-notice` |
| 6 | Preserved the CS overbar in both 24-pin VQFN descriptions and removed extra repeated description paragraphs. | `p6-second-pass-vqfn-ads7951-cs-overbar-duplicate`, `p6-second-pass-vqfn-ads7950-cs-overbar-duplicate` |
| 11 | Restored lowercase ψ in all four thermal characterization symbols. | `p11-second-pass-thermal-lowercase-psi` |
| 71 | Removed a residual generated paragraph calling the shipping tube a “T-tube” and its dash-dot centerline dashed. | `p71-second-pass-tube-residual-generated-paragraph` |
| 75, 76, 79, 80 | Specified that 3.825 / 4.8 dimensions span opposite terminal row centerlines. On p76, 0.694 TYP is the thermal aperture center's distance to the package symmetry axis, rather than separation between apertures. | `p75-second-pass-dimension-endpoints`, `p76-second-pass-dimension-endpoints`, `p79-second-pass-dimension-endpoints`, `p80-second-pass-dimension-endpoints` |

No other confirmed correction. Specification limits, units and columns; all pinouts; register bits and output codes; timing, flowchart and circuit connections; captions, notes and image references were checked. An additional coordinate-based comparison of every purchase/packing data row on p56–65 and p67–72 verified **375 rows with zero differences**, including wrapped markings. No estimated curve-value tables remain. Manufacturer errata listed in the first pass remain as printed; in particular Figure 70's reference capacitor is labeled **1 µF**, although the layout prose specifies **10 µF**. No new unresolved content question.

All **16 summary bullets (9 features, 7 operation)** were independently checked claim by claim against the full md and PDF; no summary change required. The cross-check is now recorded in `reports/llm/summaries/CROSSCHECK.md`. `ads7953.llm.md` was regenerated with `tools/llm_compact.py ads7953` and checked against deterministic generation byte for byte.

Checks:

- `replay_fixes.py`: all 19 full md files reproduced exactly, 2735 fixes, 0 differences.
- `validate.py --all`: completed successfully; ads7953 remains REVIEW, 87 pages, 87.6/82.5% word/number coverage, 4 low-coverage pages, 8 table findings. Geometry remains 185 OK / 2 mismatched / 11 unverifiable. The eight findings were independently checked: right-aligned MAX expressions spanning the geometric TYP boundary (p12/p15), MSB First spanning MIN–MAX (p13/p15/p16), blank printed SINAD units (p14/p16), and printed 1.05 TYP > 1 MAX (p15). Low numeric coverage is drawing-axis information, rather than newly confirmed prose/specification loss.
- `check_llm_fidelity.py`: all 19 datasheets pass; ads7953 16 specification tables / 282 rows / 977 cells, 0 failures, numeric source subset True. Extra `271` tokens come from the retained SLUA271 URLs.
- `relocate_images.py --check ads7953`: 105 images / 105 references, OK.
- `check_struct_tables.py ads7953`: 10 tables / 158 rows, 83 OK / 59 loose / 0 missing / 16 unpaired. The unpaired rows are the drawn VQFN pinouts already checked visually.
- `unittest discover -s tools -p 'test_*.py'`: 64 tests, OK. `git diff --check`: clean.

Small correction commits were pushed successfully to `origin/main`; no conflict, rebase or force-push was needed. No Datalab call or port opening. The pre-existing modification to `tools/review/add_datasheet.sh` was left untouched and uncommitted.

### ltc2972 full page-by-page review (2026-11-29)

Scope: all 112 PDF pages of `ltc2972.pdf` (ADI LTC2972 Rev. C, 04/21), one page at a time in one session. The base is the Datalab first-pass conversion committed in 979324c (`reports/review/bases.json`); its md already had `img/` paths, so the `old`/`new` texts keep `img/`. Each page was rendered (100 dpi full page; 130-300 dpi crops of every table region, schematic, timing diagram, pinout, graph and package drawing) and compared with a token diff of the PyMuPDF page text against the `{N-1}` section (hyphenation and running header/footer filtered), PyMuPDF word coordinates for every Electrical Characteristics row (`tools/review/pdfrows.py`, MIN/TYP/MAX/UNITS and the ● column checked row by row on p5-p10), a cell-by-cell column check of the PMBus Command Summary (p25-p30, all 146 command rows) and span/font extraction where super/subscripts, italics or symbol glyphs mattered. The installed `pdftotext` ignores `-layout`, so column placement came from the images and PyMuPDF x positions.
174 new fixes (`ltc2972-p*` ids; 1 high, 101 medium, 72 low). `replay_fixes.py` reproduces all 20 md files exactly.

| Page(s) | Finding | Fix ids (after `ltc2972-`) | Severity |
|---|---|---|---|
| 4 | Pinout: AI alt text and 'Pin Labels'/'Pin Numbers' lists had no pin mapping, 'AUXFAULTTB', 'ASELO', 'VSENSE0' twice, 'WD/RESETB', only 10 top pins; rewritten pin by pin (1-44 + pad 45 GND, cross-checked with Pin Functions p16-p17) | `p4-pinout-rewritten-from-drawing` | high |
| 5-10 | EC tables: absolute-value bars lost in 19 conditions (\|V_IN_ADC\|, \|V_IN_DIFF\|, \|V_IIN_SNSP – V_IIN_SNSM\|); merged condition cells given to one row only (V_FS_VDAC 'DAC Code = 0x3FF, DAC Polarity = 1', V_IN_VS, FS_IIN 'Referred to ...'); 'V_DD10' for V_DDIO in the p10 header and Note 13; 16 section rows split off as headings followed by header-less tables (merged back so MIN/TYP/MAX apply); p7 '•'/Greek mu; heading markup | `p5-*` ... `p10-*` | medium, low |
| 1, 11, 18, 23-24, 40-42, 56, 60, 79, 90-104, 108, 110, 112 | Schematics, timing and block diagrams rewritten from the drawings: e.g. p1 Typical Application (invented 100nF, D1/D2, FAULT to RUN), PMBus timing ('2972 TD' read as '2972 microseconds'), block diagram, Figures 2-13 protocol frames (A as 'Address', P as 'Power'/'Parity', garbled labels such as '2023-09-27'), Fig 14 (POWERGOOD0 drives CONTROL1), Fig 15/28/29/33 timing edges, Fig 19 (C and R in parallel, not series), Fig 20 (2-bit bus on MFR_PG_OPERATION, VOUT_EN overbar), Fig 30 (Q1 called a diode, BAT54 a battery), Fig 41 ('PWGRD'), Fig 48 (invented third 'BIAS block'), package drawings (bottom view, 0.40 ±0.10 terminals, pin 1 notch) | `p1-typical-application-description`, `p11-*`, `p18-*`, `p23-*`, `p24-*`, `p40-*` ... `p112-*` | medium |
| 1, 12-15, 91, 107 | Typical performance curves G01-G34, servo-error histogram and Figures 25/26: AI tables of values estimated from curves/histograms removed (`*-figure-curve-table-removed`, `*-histogram-table-removed`), printed axes, conditions, curve labels and graph labels restored (e.g. '2972 GO', '0070.001', '2022-09-20', '2672 607', '2979.634' for G02-G34). Figure 45 (LTpowerPlay screenshot): OCR'd register/value tables with errors (READ_VOUT missing, 0.623W read as 0.823W) removed | `p1-servo-error-*`, `p12-g01-*` ... `p15-g34-*`, `p91-fig25-*`, `p91-fig26-*`, `p107-fig45-*` | medium |
| 20, 25, 30, 57-59, 73, 77-78, 94-95, 100 | Text/symbols: EEPROM acceleration factor exponent (AF = e^[...]), 'Mfr_config_track_enn' (italic n read as '/r'), V_OUT_EN*n* in the sequencing table, 'ASELO' -> ASEL0 (MFR_PADS), Table 5 and MFR_IOUT_SENSE_VOLTAGE cell markup (<p>/<math>), 'TON_DELAYs', MFR_FAULTB*n* italic (not subscript), C_CM2 '≅', the Δt period | `p20-*`, `p25-*`, `p30-*`, `p57-*`, `p58-*`, `p73-*`, `p77-*`, `p78-*`, `p94-*`, `p95-*`, `p100-ccm2-approx-symbol` | medium, low |
| 20, 44, 58-108 | LaTeX '$\mu$' fragments replaced by the micro character actually in the PDF text layer (U+00B5 on most pages, U+03BC on p60, p61, p78, p81, p94, p95, as printed) | `*-micro-sign*` | low |
| 22, 90, 95, 105, 106 | Paragraphs split at column breaks (or around figures, p90) joined | `p22-*`, `p90-fig22-fig23-*`, `p95-auxfaultb-*`, `p105-*`, `p106-*` | low |
| 1, 16, 17, 102, 103, 110, 111 | Title 'LTC2972' restored; pin-name subscripts; en dashes in Pin Functions; captions with split bold; package title 'Rev Ø'; the p111 'Information furnished by Analog Devices...' paragraph added | `p1-title-part-number`, `p16-*`, `p17-*`, `p102-fig40-caption-markup`, `p103-fig42-caption-markup`, `p110-*`, `p111-*` | low |

No content error on p2-p3 (TOC: every entry and page number matched), p19, p21, p26-p29, p31-p39, p43, p45 (Figures 17/18 descriptions accurate), p46-p55, p65, p67, p69-p72, p76, p80, p82, p84-p89, p92, p99 (equations 1-11 checked against the image), p109.

`ltc2972.llm.md` was generated for the first time with `tools/llm_compact.py ltc2972`. The summary `reports/llm/summaries/ltc2972.md` (9 feature and 6 operation bullets) was written in this session from the corrected md and checked claim by claim against it (p1, p4-p9, p19-p23, p58, p60, p64, p65, p79, p90, p93, p95-p97, p101); all its numbers are in the datasheet (`check_llm_fidelity.py`). It has not been cross-checked by a second model (no CROSSCHECK.md entry yet).

Checks:
- `replay_fixes.py`: 20 md files, 2909 fixes, 0 differences.
- `validate.py --all`: ltc2972 REVIEW (base 979324c: REVIEW). Word/number coverage 99.0/99.9% (base 98.7/99.9%), low-coverage pages 0 (base 1), geometry 154 OK / 1 mismatched / 3 unverifiable (base 149 / 1 / 8). Table issues 4 (base 1): the merged section rows put the p8 rows under the MIN/TYP/MAX header, so the validator now sees them; all are as printed: N_TS 'Maximum Ideality Factor' has no unit, V_IH '0.7 • V_VDDIO' in MIN and V_IL '0.3 • V_VDDIO' in MAX (expression cells, right-aligned to the MAX edge; geometry heuristic reads TYP). Other datasheets unchanged.
- `check_llm_fidelity.py`: 20/20 pass; ltc2972 30 spec tables / 477 rows / 3475 cells, 0 failures, numeric subset True.
- `relocate_images.py --check ltc2972`: 88 images / 88 references, OK. `check_struct_tables.py`: ltc2972 80 tables, 514 rows, ok 431, loose 83, missing 0, unpaired 0.
- `unittest discover -s tools -p "test_*.py"`: 64 tests, OK.

Not changed / open:
- Manufacturer errata kept as printed: Figure 30 note 'ONLY ONE OF FOUR CHANNELS SHOWN' (2-channel part); MFR_TEMP_1_GAIN 'Value = Y • 2^14' while the example uses 2^–14 (p56); graph labels 2972 F27 under Figure 26, 2972 F28 under Figure 27 and 2972 F45 under Figure 46; 'APERATURE'; 'MR_RETRY_COUNT' in the TOC; 'AUX_FAULTB' in the V_DDIO pin description; the EC header 'V_DD33 = V_DDIO, V_DD33, V_DD25, REFP and REFM pins floating'; '(READ_ VOUT)' in the V_EE equation; 'This will bring you great happiness.'; 'programing'.
- Conventions kept from the conversion: Datalab heading levels, LaTeX for symbols in prose, '-5.0' with hyphen in the UT_FAULT_LIMIT default, comment cells spanning several rows written once (Tables 1, 2, 6), links as `<a href="#">`, running headers/footers omitted. The PDF itself mixes U+00B5 and U+03BC micro signs; each page keeps the character of its text layer.
- Figure descriptions are written text (all drawings checked or rewritten); read values from the image/PDF. Figure 44 (thermal photograph) keeps its printed labels (Switcher 35.9, Inductor 31.5, Ts 29.8, 23.0-37.0 °C scale).

#### second pass (2026-11-29, Codex)

Independent second pass after the complete Claude review: **all 112 PDF pages reviewed in page order**, starting from the current full Markdown and the original PDF, with the Datalab base `979324c` from `bases.json`. Each page was rendered at 110 dpi and visually inspected, its text extracted with `pdftotext -layout` and PyMuPDF, and its word coordinates saved for comparison with its `{N-1}` Markdown section. The installed `pdftotext` wrapper accepts but ignores `-layout`; images and PyMuPDF coordinates supplied column placement. Higher-resolution crops resolved p8 enable-output notation (250 dpi), Figure 15 timing endpoints (230 dpi), Figure 28 (240 dpi), Eq3 on p99 (300 dpi), Figure 41 arrows (280 dpi) and the p110 package note (350 dpi). Per-page decisions for pages 1–112, summary claim references, checks and artifact hashes are in [ltc2972-second-pass.json](ltc2972-second-pass.json).

Four confirmed fixes were appended to `fixes.json` (2 medium, 2 low):

| Page | Correction | Fix id |
|---|---|---|
| 41 | Figure 15 alt and repeated description conflated the end of TOFF_DELAY with the later POWERGOOD transition. Each delay ends at the start of its V_OUT falling ramp; POWERGOOD falls later during that ramp. | `ltc2972-p41-second-pass-toff-delay-endpoints` |
| 93 | Joined the On State Operation sentence across the left/right column break before V_DCn(NOM). | `ltc2972-p93-second-pass-column-paragraph` |
| 99 | Joined the TRIM-pin configuration sentence across the column break before “set the DAC polarity bit”. Equations 1–11 match the PDF, including strict > in Eq3. | `ltc2972-p99-second-pass-column-paragraph` |
| 102 | Figure 41 alt and repeated description called FAULTB and SHARE_CLK inputs. Both have arrows at both ends; WDI/RESETB is the input. | `ltc2972-p102-second-pass-fig41-bidirectional-pins` |

The compact file was regenerated with `tools/llm_compact.py ltc2972` and checked byte for byte against the generator. All 15 summary bullets (9 features, 6 operation) were independently checked against the full Markdown and PDF. Three bullets were qualified: the DC CMRR and energy-error test conditions; optional deglitching specifically for output OV/UV responses; and automatic EEPROM fault logging only when enabled/unlocked on latch-off, excluding discharge faults. Exact edits and claim/page references are recorded in `summary_review` in the per-page record, with an entry in `reports/llm/summaries/CROSSCHECK.md`.

Checks:

- `replay_fixes.py`: all 20 Markdown files reproduced exactly, 2913 fixes, 0 differences.
- `validate.py --all`: LTC2972 remains REVIEW, 99.0% word / 99.9% number coverage, 0 low-coverage text pages, geometry 154 OK / 1 mismatched / 3 unverifiable. The same four p8 findings were visually rechecked: dimensionless N_TS has no printed unit; V_IH has 0.7 • V_VDDIO under MIN; V_IL has 0.3 • V_VDDIO under MAX (the geometry heuristic assigns the expression's leftmost number to TYP). No transcription repair is warranted for these findings.
- `check_struct_tables.py`: LTC2972 80 tables / 514 rows, 431 OK / 83 loose / 0 missing / 0 unpaired.
- `check_llm_fidelity.py`: 20/20 pass; LTC2972 30 spec tables / 477 rows / 3475 cells, 0 failures, numeric source subset True.
- `relocate_images.py --check ltc2972`: 88 images / 88 references, OK.
- `unittest discover -s tools -p 'test_*.py'`: 64 tests, OK. `git diff --check`: clean.

No new unresolved transcription doubt. Manufacturer inconsistencies remain literal, including differing ON_OFF_CONFIG defaults (p25/p36), the positive 2^14 versus negative example exponent on p56, p57 tau_INV naming, p68 MFR_FIRST_FAULT code 0xB6, anomalous decimal/hex/loop labels in the fault-log example, Figure 30's four-channel note, and p110's printed `M0-220`. Figure descriptions contain no inferred curve-value tables; numeric labels in drawings and the thermal photograph remain as printed. Commits were kept small and pushed to `origin main` without force.

### emc2305 full page-by-page review (2026-11-30)

Scope: all 70 PDF pages of `emc2305.pdf` (Microchip DS20006532A, EMC2301/2/3/5, © 2021), one page at a time in one session. The base is the Datalab first-pass conversion committed in 2a30f79 (`reports/review/bases.json`); its md already had `img/` paths, so the `old`/`new` texts keep `img/`. Each page was rendered (100 dpi full page; 130-300 dpi crops of the pinouts, block/system diagrams, timing diagrams, scope screenshots, curves, marking and package drawings) and compared with a token diff of the PyMuPDF page text against the `{N-1}` section (LaTeX/sub/superscript normalized). Table 6-1 (register map, p25-p28) was checked cell by cell from PyMuPDF word x positions against the column grid (all 93 rows, dashes included). The package pages p52-p63 are vector drawings whose dimension tables are not in the text layer on several sheets; every table was read on the rendered page. The installed `pdftotext` ignores `-layout`; column placement came from the images and word coordinates.
142 new fixes (`emc2305-p*` ids; 1 high, 38 medium, 103 low). `replay_fixes.py` reproduces all 22 md files exactly.

| Page(s) | Finding | Fix ids (after `emc2305-`) | Severity |
|---|---|---|---|
| 1 | Package Types: the EMC2303/EMC2305 QFN grids did not map pins to names (pin 15 read as 'T5', top/bottom names detached) and ALERT lost its overbar; all four pinouts rewritten pin by pin (cross-checked with Table 3-1) | `p1-package-types-pinouts-rewritten` | high |
| 2, 5, 13, 18, 19, 21 | Diagrams rewritten from the drawings: block diagram (called EMC2303/5 only, CLK input-only, SMBus driving the PWM drivers directly), Fig 1-1/5-1 SMBus timing ('T_SUSSTA', T_SU:STO missing, SMCLK/SMDATA levels invented), Fig 4-1 system diagram (MCU driving ALERT#/ADDR_SEL, TACH/PWM to the MCU), Fig 4-2 spin-up ('30% through 65%' read as a time fraction), Fig 4-3 ramp (two steps instead of three) | `p2-*`, `p5-*`, `p13-fig4-1-*`, `p18-*`, `p19-fig4-3-*`, `p21-fig5-1-*` | medium |
| 7-9 | Typical curves Fig 2-1..2-11, 2-14: the strip_chart_tables note was already in place (no table left); prose with values estimated from the curves removed, printed axes and curve shape kept (Fig 2-9 'slight decrease' was a rise). Scope screenshots Fig 2-12/2-13/2-15: OCR garbage ('Duty11 λ', '2 100.0#/') and wrong arrows replaced by the printed labels and readouts | `p7-*`, `p8-*`, `p9-*` | medium, low |
| 50-63 | Package marking and outline drawings rewritten (MSOP-8 marking called '16-pin DIP'/'two 8-bit registers', QFN marking 'circuit board with test points', 'XXXXXXXXX' for 'XXXXXXXX', isometric MSOP-10 '12-pin DIP', wrong dimension meanings on all land patterns); missing drawing numbers C04-111C/C04-021D/C04-308A/C04-381A sheet lines added; merged BSC/REF/N cells moved from MIN to NOM (as already done on p62; PDF geometry centres them on NOM) | `p50-*` ... `p63-*` | medium, low |
| 67 | Product Identification System: one 18-column table repeating the whole content three times; rebuilt once as printed | `p67-product-identification-rebuilt` | medium |
| 3, 4, 21, 25 | Absolute-value bars on \|V5VT_pin - VDD\|; merged unit cells (µA, %) and Table 5-1 'None - CLK pin...' repeated on the spanned rows; RD/WR overbars; 'PLRTY 5' cell wrap | `p3-*`, `p4-*`, `p21-*`, `p25-plrty-cell-wrap` | medium, low |
| 4, 11, 14, 17, 19, 22, 29 | ALERT overbar restored where the conversion dropped it | `*-alert-overbar*` | low |
| 13, 37, 38 | As printed: 'percent drive in shown in', 'FxSP]7:0]', 'PWMxD]7:0]' (the conversion had silently corrected them) | `p13-drive-in-shown-as-printed`, `p37-*`, `p38-*` | low |
| 12-47, 69 | Escaped `\*\*` inside cross-reference links, `- \|` prefixes that broke bit tables, straight quotes for ‘0’/‘1’/‘shadow’/‘01’/“x”, Eq 4-2 'Where' italics, column-break paragraph splits (p15, p42, p43, p44, p47), spurious bold (p28), '--- ---' heading (p69), 'packageing' URL (p60) | `*-link-markup-*`, `*-bit-table-list-prefix*`, `*-curly-quotes-*`, `p16-*`, `p15-*`, `p42-*`, `p43-*`, `p44-*`, `p47-*`, `p28-*`, `p69-*`, `p60-packaging-url-typo` | low |

No content error on p6, p10, p20, p23, p24, p26, p27 (register map rows match), p39, p64-p66, p68, p70.

`emc2305.llm.md` was generated for the first time with `tools/llm_compact.py emc2305`. The summary `reports/llm/summaries/emc2305.md` (8 feature and 6 operation bullets) was written in this session from the corrected md and checked claim by claim against it (page references in each bullet); all its numbers are in the datasheet (`check_llm_fidelity.py`). It has not been cross-checked by a second model.

Checks:
- `replay_fixes.py`: 22 md files, 3055 fixes, 0 differences.
- `validate.py --all`: emc2305 BAD (base 2a30f79: BAD). Word/number coverage 99.5/99.7% (base 99.5/99.4%), low-coverage pages 1 (base 1), geometry column 0 (base 14), geometry rows 66 OK / 0 mismatched / 19 unverifiable (base 52 / 14 / 19). The status comes from 21 'column shift' rows, all as printed: 'x.xx BSC' text in the (merged) NOM cell and '0° - 8°' / '5° - 15°' angle rows on the package tables (heuristic flags text/degree cells). p56 'text loss' (-0.08, -15, -8 missing) is the PDF text extraction joining the '-' placeholder cells with the next value, not a lost number. During the session a scripted figure fix had removed five dimension tables (p54, p56, p59, p60, p62); `validate.py` caught it and the fixes were amended to keep the tables.
- `check_llm_fidelity.py`: emc2305 15 spec tables / 243 rows / 1762 cells, 0 failures, numeric subset True. The report header says FAIL only because `si5351` (Datalab base 1ecb649, not reviewed yet) has no `.llm.md`.
- `check_struct_tables.py`: emc2305 5 tables, 54 rows, ok 42, loose 12, missing 0, unpaired 0; 4 bit-layout tables, 0 misplaced fields. `relocate_images.py --check emc2305`: 50 images / 50 references, OK.
- `unittest discover -s tools -p "test_*.py"`: 76 tests, OK.

Not changed / open:
- Manufacturer errata kept as printed: Fig 2-2 y-axis tick '100' at the 400 position (p7); '1296 (51h in the TACH Target Register)' and '32.768 KHz' (p14); Section 4.2 polarity '(see Register 6-8)' (polarity is Register 6-7); 4.11.2 'WD_EN bits in Register 6-2' (they are in Register 6-1); Table 6-1 'DPT34' (Fan 3 Configuration 2), TACH 2 Target Low Byte POR 'F8', 'TACH 2 Reading low Byte', 'PLRTY' vs 'PLRITY' in Register 6-7; Register 6-1 all bits 'R-0' with POR 40h; FxMS[5:0] (6 bits) while the text says 1 to 31 counts; Register 6-18 'FxMS[7:0]: Fan Drive Min Step size'; 'The contents of Register and Register 6-22' and the TACH Target high-byte register printed without a 'REGISTER 6-xx' label (p45); TACH Reading registers 'RW-0', 'Register 6-24 and Register 6-25' references and 'FxTR[12:5]' on the low byte (p47); Register 6-27 access row 'R-1 R-0 R-1 R-1 R-0 R-1 R-0 R-0' vs '0011_01b', Register 6-29 'R-0' with 80h; '8X b' / '8X 0.10 C' on the 10-lead MSOP; '20' label on the 12-lead land pattern; 'SMbus Address' and 'is nto printed' (p67); 'though the Spin-Up Configuration register'.
- Conventions kept from the conversion: Datalab heading levels, LaTeX overbars, register legends as tables (some with 'x = Bit is unknown' merged into the previous cell), Table 5-2 shading (gray = data sent to the host) not representable in Markdown, link targets '#', running headers/footers and the p70 date code '02/28/20' not transcribed, straight apostrophes in the back-matter boilerplate.
- Figure descriptions are written text (all drawings checked or rewritten); read values from the image/PDF. The scope screenshots' time/div unit glyph is not legible at the PDF resolution, so only the numbers ('200.0', '500.0', '100.0', '50.00') are given.

#### second pass (2026-11-30, Codex)

Independent second pass after Claude's complete review: **all 70 PDF pages reviewed in page order**, including the blank/NOTES pages, against the original PDF and current full Markdown. Base: Datalab commit `2a30f79` from `bases.json`. Every page was rendered at 115 dpi and visually inspected, extracted with `pdftotext -layout` and PyMuPDF word coordinates, and compared with its `{N-1}` Markdown section. The installed `pdftotext` wrapper ignores `-layout`; images and PyMuPDF coordinates supplied column placement. The register-map vector grid was also extracted and compared cell by cell (p25–28: 93 rows, 1116 cells); only underscore extraction order differed in DIS_TO/WD_EN. Higher-resolution crops checked the ordinary baseline Θ1 symbol on p56 and the four terminals per side in the p62 isometric drawing (250 dpi). Per-page decisions, summary claim references, checks and artifact/evidence hashes are in [emc2305-second-pass.json](emc2305-second-pass.json).

One confirmed transcription correction was appended to `fixes.json`:

| Page | Correction | Fix id | Severity |
|---|---|---|---|
| 41 | Register 6-16 graphical field row started SPTx[1:0] in bit 2. Restored its start to bit 1, so SPLVx[2:0] occupies bits 4–2 and SPTx[1:0] occupies bits 1–0, as drawn and described below the register. | `emc2305-p41-second-pass-spin-time-bit-columns` | medium |

No other confirmed discrepancy on p1–40 or p42–70. All pinouts, system/block/timing diagrams, curve/scope descriptions, captions, register fields, access/reset rows, count weights and package/land-pattern tables were compared with the drawings. No inferred curve-value table remains; all 12 standard removed-table notes on p7–9 were retained. Manufacturer errata and the existing conventions for running furniture, link destinations and merged specification cells remain literal. In addition to the inconsistencies documented above, the p44 low-byte description says `FxDF[5:0]` although the graphical field is `FxDF[4:0]`; both were left as printed. The p16 statement that default settings ignore maximum fan step conflicts with Table 4-5 and the p25 default DPT=01 (BASIC); no source correction was made.

Regenerated `emc2305.llm.md` with `tools/llm_compact.py emc2305` and verified it byte for byte against the generator. All 14 summary bullets were checked independently against the full Markdown and PDF. Two qualifications were added: the spin-up target change from FFh must be to a value below Valid TACH Count, and Max Step limiting depends on the derivative option (STEP bypasses it). Exact edits and claim/page references are in `summary_review` in the per-page record; the cross-check is also recorded in `reports/llm/summaries/CROSSCHECK.md`.

Checks:

- `replay_fixes.py`: all 22 full Markdown files reproduced exactly, 3056 fixes, 0 differences.
- `validate.py --all`: EMC2305 remains BAD, unchanged from the first pass: 99.5% word / 99.7% number coverage, 1 low-coverage page, 21 table findings, geometry 66 OK / 0 mismatched / 19 unverifiable. All 21 findings were visually rechecked: merged BSC cells centred under NOM and degree-valued angle rows match the PDF. The p56 missing negative numbers are extraction joins of dash placeholders with positive values; no transcription change is warranted. The bit-field correction does not affect these specification-table metrics.
- `check_llm_fidelity.py emc2305`: PASS, 15 spec tables / 243 rows / 1762 nonempty cells, 0 failures; numeric source subset True. The full-repository audit also passes all 21 existing compact files and exits 1 solely because `si5351.llm.md` is still missing (pre-existing, outside this review).
- `relocate_images.py --check emc2305`: 50 images / 50 references, OK. `check_struct_tables.py emc2305`: 5 tables / 54 rows, 42 OK / 12 loose / 0 missing / 0 unpaired; 4 recognised bit-layout tables, 0 misplaced fields. This checker does not recognise the blank-header Register 6-16 layout; the p41 repair was found visually.
- `unittest discover -s tools -p 'test_*.py'`: 76 tests, OK. `git diff --check`: clean.

No new unresolved transcription doubt. Review records and the correction were committed in small batches and pushed to `origin main` without force. No Datalab call or port opening.

### si5351 full page-by-page review (2026-11-30)

Scope: all 48 PDF pages of `si5351.pdf` (Skyworks Si5351A/B/C-B Rev. 1.3, August 27, 2021), one page at a time in one session. The base is the Datalab first-pass conversion committed in 1ecb649 (`reports/review/bases.json`); its md already had `img/` paths, so the `old`/`new` texts keep `img/`. Each page was rendered (100 dpi full page; 150-300 dpi crops of every block diagram, application circuit, pinout, I2C frame figure, package/land-pattern drawing, top marking and the p1 package photos) and compared with its `{N-1}` section using `pdftotext` and PyMuPDF spans (font size for sub/superscripts, glyph code points for dashes, quotes and the micro sign). Every spec and package table (Tables 1, 3-26) was compared cell by cell with the PyMuPDF word coordinates; a per-page token check (PDF words missing from the md) was run at the end. The installed `pdftotext` ignores `-layout`; column placement came from the images and word coordinates. No figure of this datasheet is a curve or histogram: there was no `*-figure-curve-table-removed` note and no curve-value table to remove.
93 new fixes (`si5351-p*` ids; 41 medium, 52 low). `replay_fixes.py` reproduces all 22 md files exactly.

| Page(s) | Finding | Fix ids (after `si5351-`) | Severity |
|---|---|---|---|
| 2, 3, 14 | Functional block diagrams (7) and Figure 1 rewritten from the drawings: AI text called them 'microcontroller architecture', R dividers 'registers', buffers 'inverters', had wrong VDDOx/CLK pairs ('VDDOC, CLK4', 'VDDOB (from R2)'), the VCXO feeding PLL B or itself, CLKIN wired directly to the PLLs (it goes through an input crosspoint), an invented mermaid graph, and broken `**` markup | `p2-block-diagram-*`, `p3-block-diagram-*`, `p14-fig1-block-diagram-rewritten` | medium |
| 15-25 | Figures 2-16 rewritten: Fig 5 (SDA tied to ground through 4.7 k and INTR to ground; both pull-ups go to VDD), Fig 6 slave-address table shifted one bit, Fig 8 burst read frame split into a wrong third row, Fig 4 axes, Fig 3 'feedback loop to the crystal', Fig 12 VC loop filter, Fig 13 '54 MHz clock on XB' (it is on CLKIN), Fig 15 R2 placement, Fig 10 mermaid replaced by the six box texts | `p15-*` ... `p25-fig16-*`, `p18-fig6-slave-address-table`, `p19-fig8-read-frames` | medium, low |
| 17 | Pin name 'SSSEN' (5 times: 4.4 text, 4.5 and 4.5.2 headings and text) -> 'SSEN' as printed | `p17-ssen-*` | medium |
| 8-13 | Spec tables: merged test-condition cells given to one row only (Table 7 t_r/t_f and V_OH/V_OL); Table 7 notes lost their numbers; 'Vc', 'Kv', 'KVL' printed full size, not subscripts; '0.3 x VDD'/'0.7 x VDD' with letter x; U+2212 minus -> en dash as printed (all 13 occurrences, incl. condition lines that were LaTeX `-40`); LaTeX `\mu` and Greek μ -> U+00B5 as in the text layer; curly quotes/apostrophes in notes | `p8-*` ... `p13-*` | medium, low |
| 27-33 | Pinout descriptions rewritten pin by pin (side and order) and cross-checked with Tables 14-20: 'SSSEN' (pin 6) and '/DDOB' (pin 10) OCR errors, '8-bit I2C bus IC', 'microcontroller'; Figure 23 described as an '8-pin' package (it is 10-pin MSOP) | `p27-*` ... `p33-*` | medium, low |
| 34 | Figure 24 part number: no dash between 'B' and 'XXXXX' (Si5351A-Bxxxxx-GT); XXX carries both package and packing legends; 'Evaluation Boards' is a figure label, not a heading | `p34-*` | medium, low |
| 35-46 | Package/land-pattern drawings (Fig 25-30) and top markings (Fig 31-33) rewritten: wrong dimension meanings, 'Setting Plane', 'dddd', '+/-' terminals on the MSOP land pattern, 'four Y characters', 'calculator screen'. Merged BSC/REF cells moved from Min to Nom (Tables 21, 23, 25; centred under Nom in the PDF, as in emc2305) | `p35-*` ... `p46-*` | medium, low |
| 1, 4, 18, 20, 47, 48 | p1 feature bullets flattened (all at the same level in the PDF) and package photos described; p4 running header 'Si5351A/B/C-B' as a heading removed; p18 'Read Status Indicators' is body text; curly quotes (revision history, legal text); 'ISOModem®' -> 'ISOmodem®'; back-cover contact block ('Contact Information' in the TOC) added; logo/photo descriptions | `p1-*`, `p4-*`, `p18-read-status-*`, `p20-*`, `p47-*`, `p48-*` | medium, low |

No content error on p5, p6, p7 (TOC entries and page numbers match), p12 (Tables 10/11, all values), p26, p40 (Table 24).

`si5351.llm.md` was generated for the first time with `tools/llm_compact.py si5351`. The summary `reports/llm/summaries/si5351.md` (9 feature and 6 operation bullets) was written in this session from the corrected md and checked claim by claim against it (page references in each bullet); all its numbers are in the datasheet. It has not been cross-checked by a second model (no CROSSCHECK.md entry yet).

Checks:
- `replay_fixes.py`: 22 md files, 3149 fixes, 0 differences.
- `validate.py --all`: si5351 BAD (base 1ecb649: BAD). Word/number coverage 99.1/98.4% (base 99.0/98.4%), low-coverage pages 2 (base 2), geometry column 1 (base 12), geometry rows 88 OK / 4 mismatched / 12 unverifiable (base 77 / 15 / 12). The status comes from the 12 'column shift' rows, all as printed: merged 'x.xx BSC' cells now under Nom (the heuristic flags text in NOM; the same rows were flagged under Min in the base) and Table 26 '0.50 BSC' (two-column Min/Max table). The 'text loss' on p6-p7 is the TOC dot leaders ('. . .4') read as decimals. The 6 geometry findings are as printed: Output Buffer Voltage (merged parameter cell, the heuristic pairs the centre row), Table 9 'VDDI2C' with footnote superscript 2 joined to the value, and the Ω unit glyph.
- `check_llm_fidelity.py`: 22/22 pass; si5351 15 spec tables / 172 rows / 752 cells, 0 failures, numeric subset True.
- `check_struct_tables.py`: si5351 7 tables, 124 rows, ok 124, loose 0, missing 0, unpaired 0. `relocate_images.py --check si5351`: 50 images / 50 references, OK.
- `unittest discover -s tools -p "test_*.py"`: 76 tests, OK.

Not changed / open:
- Manufacturer errata kept as printed: Table 8 ESR unit 'W' (Ω glyph rendered as W in the PDF itself) and Table 25 'q' for θ with '0'/'8' without degree sign; 'to an high-frequency intermediate clock' (p14); 'Crosspoint switches ... allows'; 'The Multisynth high-resolution dividers synthesizes'; 'to chose an ideal compromise'; 'the Si5351 consist of'; 'written using to an auto-incremented address'; 'enabling or disabling outputs clocks'; '“AN619: Manually Generating an Si5351 Register Map” for 10MSOP and 20-QFN devices”' (unbalanced quotes); 4.7 k 'pullup resistor to Vdd' vs Table 16 'greater than 4.7 kΩ'; Table 3 note and 7.2 'VDDO0..VDDO3' naming; 'ClockBuilder Pro ,' with a space before the comma (Figure 10); revision history dates (Rev 1.3 'March, 2020' on an August 27, 2021 document) and its references to old table numbers.
- The Duty Cycle condition 'F_CLK ≤ 160 MHz' is '<' in the text layer but drawn as ≤ (underlined) in the image; kept as ≤.
- Conventions kept from the conversion: Datalab heading levels, LaTeX for symbols in prose and in Table 5/7 cells, notes as the last table row, link targets, running headers/footers not transcribed, empty alt text on the back-cover icons. Shading in the I2C frame figures (master/slave) is described in words.
- Figure descriptions are written text (all drawings checked or rewritten); read values from the image/PDF.

#### second pass (2026-11-30, Codex)

Independent review against `si5351.pdf`, starting from the current transcription rather than the previous findings. Base confirmed as Datalab commit `1ecb649`. All pages rendered at 110 dpi; per-page `pdftotext -layout` extraction and PyMuPDF word coordinates saved outside the repository in `/tmp/si5351-review/`. This installed pdftotext does not preserve layout, so images and word coordinates determine columns.

| Pages | Second-pass checks and findings |
|---|---|
| 1–7 | Features, applications, package photos, all seven block diagrams, ordering table and both TOC pages compared with the rendered pages. No confirmed correction. |
| 8–13 | Tables 3–13 checked against images and word positions: MIN/TYP/MAX, both I2C speed groups, shared conditions, superscripts, units, jitter notes and thermal package rows. No confirmed correction; printed ESR unit W and the unusual spread limits preserved. |
| 14–16 | Functional text and Figures 1–3 checked, including crosspoints, divider routing, external/internal capacitors and VCXO links. No confirmed correction. |
| 17–21 | Output controls, conceptual spread-spectrum sketches (no estimated-value tables), I2C addresses/frames and all six programming boxes checked. Register values 3/0xFF, 16–23/0x80 and 177/0xAC match. No confirmed correction. |
| 22–26 | Every application connection/frequency, HCSL resistor placement, reference-clock capacitor and design paragraph checked. Register sections correctly refer to AN619/AN1234 rather than containing a missing register map. No confirmed correction. |
| 27–29 | All three 20-QFN pinouts checked around all four sides and against every Table 14–16 row, including supply banks, SSEN/CLKIN/INTR and footnotes. No confirmed correction. |
| 30–33 | All three 16-QFN pinouts and the 10-MSOP drawing checked against Tables 17–20, including GND pin/pad, VC versus A0, OEB versus CLKIN and literal punctuation. Enlarged p31 confirms no final period after the ground-pad description. No correction. |
| 34–40 | Part-number legends, package and land-pattern drawings and every cell/note in Tables 21–24 checked. Enlarged p35/p37 drawings confirm terminal geometry and clearance K. Centered merged dimensions agree with existing Nom placement. No correction. |
| 41–46 | MSOP drawing, Tables 25–26, three marking drawings and explanation tables checked. Enlarged p41 confirms gauge/seating planes, frames and dimensions; enlarged p46 confirms the heading really is “10-Pin MSOP”, as transcribed. No correction. |
| 47–48 | Revision dates, quoted section/table references, back-cover prose, trademarks and contact block checked. Manufacturer wording and historical table references preserved. No correction. |

All 48 pages reviewed; **0 confirmed transcription corrections**, so `fixes.json` remains unchanged (3149 existing fixes). No invented curve-data table remains; Figure 4 is a conceptual spectrum sketch with no estimated numeric table. All other technical figures are diagrams, circuits, pinouts, mechanical drawings or markings. No new unresolved discrepancy.


Second-pass verification:

- Evidence by page and all 15 summary claims: `reports/review/si5351-second-pass.json`. Summary independently cross-checked with no corrections; entry added to `reports/llm/summaries/CROSSCHECK.md`.
- `llm_compact.py si5351`: regenerated output is byte-identical; full md and summary also unchanged.
- `replay_fixes.py`: all 22 full md files reproduced exactly, 3149 fixes, 0 differences.
- `check_llm_fidelity.py`: all 22 compact files pass; si5351 has 15 spec tables / 172 rows / 752 cells, 0 failures, numeric subset True.
- `check_struct_tables.py si5351`: 7 tables / 124 rows, all OK; `relocate_images.py --check si5351`: 50 images / 50 references, OK.
- `validate.py si5351`: report identical to committed report, BAD with 18 heuristic findings. Rechecked all: three shared-label matches on p8; the Ω font glyph on p8; two superscript-2 I2C matches on p11; twelve merged BSC dimension-cell warnings on p35/38/42/43. The TOC dot leaders still cause the two low-coverage pages. These do not justify changing the transcription.
- `unittest discover -s tools -p "test_*.py"`: 76 tests, OK.
- Additional `validate.py --all --out /tmp/si5351-review/validation-all`: completed for all 22 datasheets (exit 0); si5351 report remains identical. Existing REVIEW/BAD findings on other datasheets were left outside this task.

### ltc4234 initial agent transcription (2026-12-02)

Source: `ltc4234.pdf`, Linear Technology LTC4234 "20A Guaranteed SOA Hot Swap Controller", Rev A (4234fa, revision history 10/15), 20 pages. No Datalab pass: the whole first pass was transcribed by Claude Opus page by page from the 200 dpi renders, `pdftotext -layout` and PyMuPDF words (`tools/review/pdf_pages.py`); the EC tables (p3-p4) were rebuilt with `tools/review/pdfrows.py` against the MIN/TYP/MAX/UNITS x positions. Base commit 7fbcc5b (`reports/review/bases.json`); later corrections go in `fixes.json` with `img/` paths (the base already has them).

- 20 page blocks (`{0}` to `{19}`), 35 figures cropped at 200 dpi with `tools/review/crop_figure.py` (md5 names): cover schematic and power-up scope capture, pin configuration, 18 typical performance curves (G01-G18), functional block diagram, Figures 1-10, the 40A parallel application, and the two package drawing views (land pattern; top/side/bottom views). Graph descriptions give axes, printed labels and curve shape/order only, with "Read values from the image/PDF"; no values read off curves. `strip_chart_tables.py --dry-run ltc4234`: 0 tables.
- Tables: Absolute Maximum Ratings, Order Information, EC (p3) and EC AC + notes (p4), Revision History, Related Parts. Each EC row was re-checked against the page image after writing (bullets, sub-rows of I_OUT, R_ON, I_LIM(TH), SOA in the MIN column).
- Checks: `validate.py --all`: ltc4234 OK, word/number coverage 99.9/99.5%, geometry 41 OK / 0 mismatched / 0 unverifiable / 24 out of scope. The p1 "missing" 2.5 and 240 are the list items '- 2.5% Accurate...' and '- 240W, 12V Systems' read as negative numbers; the p4/p14 'degctj' token is the LaTeX (150°C – T_J) formula. `relocate_images.py --check ltc4234`: 35 images, OK. `check_struct_tables.py`: no register/pin tables. `check_llm_fidelity.py`: ltc4234 2 tables, 47 rows, 301 cells, 0 failures, numeric subset True. `replay_fixes.py`: 23 files, 0 differ. unittest: 76 tests OK.
- `ltc4234.llm.md` generated with `tools/llm_compact.py ltc4234`; the summary `reports/llm/summaries/ltc4234.md` was written in this session and checked claim by claim against the md (p1-p4, p7, p9-p14, p17, p20). It has not yet been cross-checked by a second model.

Conventions: FLT active-low written `<span style="text-decoration: overline;">FLT</span>` (max31730 precedent); the LTC "l" marker as ●; subscripts with `<sub>`; display equations in LaTeX; curly quotes/apostrophes straight (repo-wide); the Linear logo in the trademark line written "LT" as in lt1965fb; running headers, page footers ("For more information www.linear.com/LTC4234", page numbers, 4234fa) omitted; the back-page company address, 'LT 1015 REV A • PRINTED IN USA' and copyright kept. Repeated "APPLICATIONS INFORMATION"/"TYPICAL PERFORMANCE CHARACTERISTICS" page headings kept per page.

Open / kept as printed:
- Manufacturer errata kept: p7 FB entry ends 'the power is bad' without a period, SENSE entry says 'UH package' (package is WHH); p3 'PG , FLT Input Leakage Current'; p12 'Bringing the UV pin below 0.6V' (EC V_UV(RTH) 0.62V); p13 'UV turn-on/off threshold are'; p14 'the 8ms and 30ms lines' (the SOA graph shows 3ms, 30ms, DC), '103˚C' and 'W2S' with capital S; p15 'The pull-up resistor, R7' (Figure 5 labels it R<sub>T</sub>), 'pin restart the power-up sequence'; p16 'the board area is increases', 'MOSFETs M1 and M2' without period; p10 Figure 1 caption '10A, 12V' for this 20A part (V<sub>OUT</sub> 12V 10A in the drawing); p17 Figure 10 caption '3.3V, 20A' with V<sub>OUT</sub> 3.3V 5A in the drawing; p14 Figure 5 '140k' without reference designator; p18 drawing label '(WHH36MA) QFN 1212 REV Ø' under the WHH38MA variation; p6 graph label order G10, G17, G11; on p16 both Figure 7 drawings carry '4234 F07' and the Figure 8 graph has no label.
- Stray overbar fragments not transcribed: p2 Abs Max a bar above 'MON' in 'I<sub>SET</sub>, I<sub>MON</sub>'; p12 a bar above 'ated' in 'internally generated'. Both look like misplaced FLT overbars.
- Figure descriptions are written by the transcribing model from the drawings ("description written from the PDF drawing"); verify against the image before relying on connection details.

#### second pass — first independent exhaustive review (2026-12-02, Codex)

This is the **first independent review**, after Claude Opus's initial transcription, not a second review after a Claude review. The subsection name records the initial-transcription / independent-review sequence requested for this batch. Base `7fbcc5b` confirmed in `bases.json`; no Datalab conversion was used.

**All 20 pages reviewed in page order**, against the PDF and their `{N-1}` Markdown sections. Each page was rendered at 135 dpi and visually inspected, with per-page `pdftotext -layout`, sorted PyMuPDF text and complete word coordinates saved in `/tmp/ltc4234-review/`. The installed pdftotext wrapper does not preserve layout; column placement comes from the images and word positions. Enlargements checked the p1 scope (300 dpi), p6 header (250 dpi), p12 scope (260 dpi), p18 bottom view (300 dpi) and p20 transistor coupling (300 dpi). Per-page findings, evidence hashes and summary claims are in [ltc4234-second-pass.json](ltc4234-second-pass.json).

| Pages | Independent checks and findings |
|---|---|
| 1–4 | All features/prose; cover schematic and four scope traces; every absolute maximum, all 38 pins and pads 39/40, ordering rows; every DC/AC row, continuation, condition, sign, unit and temperature bullet; notes 1–7 and both formulas. MIN/TYP/MAX/UNITS header positions and numeric baselines agree with the Markdown. One scope-description timing detail corrected in both alt and following paragraph. |
| 5–8 | All 18 typical-performance graphs: axes, labels, curve order and shape; every pin-function entry; every block, reference, comparator polarity and connection in the functional block diagram. No net change. An incorrect provisional removal of the p6 condition sentence was reversed after enlargement confirmed it is printed; its erroneous fix entry was removed. |
| 9–12 | Operation, turn-on/off, compensation, oscillation, fault timing/reset and current adjustment prose; Figures 1–4 component values, connections, timing endpoints and scope traces; all equations and cross-page continuations. No further correction. |
| 13–16 | Temperature equations, monitor compliance, OV/UV/PG behavior and every design-example equation; Figures 5–8 circuits, PCB copper/vias, axes, curve order and pad-area drawings; layout/thermal/application prose. No further correction. |
| 17–20 | Both application circuits on p17, both p18 package drawings with every dimension/tolerance/REF/BSC and six notes; revision table and legal text; 40A parallel circuit including both controllers and cross-coupled transistor network; every related-parts cell and back-cover text. No further correction. |

**2 low-severity fixes, one underlying description detail:** `ltc4234-p1-power-up-sequence-alt` and `ltc4234-p1-power-up-sequence-prose`. The red output ramp has a rounded onset before the orange current step; removed the assertion that their starts are simultaneous. No measurements or sampled-value tables were added. Specification values, circuit connections and manufacturer prose required no change. Manufacturer errata and transcription conventions listed above were independently checked and retained. No new unresolved transcription doubt.

`strip_chart_tables.py --dry-run ltc4234`: **0 chart-data tables**. All graph/scope descriptions remain words with image references; existing read-values-from-image/PDF notes retained. All 15 summary bullets (8 features, 7 operation) were independently verified against the full Markdown and PDF, including grade-specific resistance, SOA test/design distinction, current-limit conditions, timing/retry and temperature protection. No summary edit required; cross-check recorded in `reports/llm/summaries/CROSSCHECK.md`. Regenerated `ltc4234.llm.md` with the existing generator.

Checks:

- `replay_fixes.py`: **23 full Markdown files, 3151 fixes, 0 differences**, including LTC4234 from its own base.
- `validate.py --all`: LTC4234 **OK**, 20/20 pages, 99.9% word / 99.5% number coverage, 0 low-coverage pages, 0 table issues; geometry **41 OK / 0 mismatched / 0 unverifiable / 24 out of scope**. All 23 datasheets completed (exit 0); validation reports are byte-identical to the committed reports, including pre-existing findings on other datasheets. The p1 missing positive numbers are list-bullet normalization; p4/p14 `degctj` and p7 `channel` are equation / line-break normalization artifacts, not omissions.
- `check_llm_fidelity.py`: **23/23 compact files pass**; LTC4234 **2 spec tables / 47 rows / 301 nonempty cells**, 0 failures, numeric source subset True.
- `relocate_images.py --check ltc4234`: **35 images / 35 references, OK**. `check_struct_tables.py ltc4234`: no recognized tables or pin-prose entries (p7 entries lack pin-number parentheses); pinout and functions were reviewed manually. No register map exists in this datasheet.
- `unittest discover -s tools -p 'test_*.py'`: **76 tests, OK**. Deterministic compact reproduction and `git diff --check` verified.
- README count confirmed: **23 transcriptions**, the previous 22 plus LTC4234. No Datalab call or port opening; unrelated untracked PDFs left untouched.

### max16054 initial agent transcription (2026-12-02)

Source: `max16054.pdf`, Maxim MAX16054 "On/Off Controller with Debounce and ±15kV ESD Protection", 19-4128 Rev 0 (5/08), 9 pages. No Datalab pass: the whole first pass was transcribed by Claude Opus page by page from the 200 dpi renders, `pdftotext -layout` and PyMuPDF words (`tools/review/pdf_pages.py`). Base commit 2011db0 (`reports/review/bases.json`); later corrections go in `fixes.json` with `img/` paths (the base already has them).

- 9 page blocks (`{0}` to `{8}`), 20 figures cropped at 200 dpi with `tools/review/crop_figure.py` (md5 names): pin configuration, the cover typical operating circuit (on/off with LDO), five typical operating characteristics (toc01-toc05, incl. the debounce scope capture), the functional diagram, Figure 1 timing diagram, Figures 2a/2b/3a/3b (ESD models and current waveforms) and the seven continued typical operating circuits (p7-p8). Graph descriptions give axes, printed labels and curve shape/order only, with "Read values from the image/PDF"; no values read off curves. `strip_chart_tables.py --dry-run max16054`: 0 tables.
- Tables: Ordering Information, Absolute Maximum Ratings, Electrical Characteristics (incl. ESD characteristics, the two-level CONDITIONS cells written as "IN, IEC 61000-4-2 ..." with the merged MIN-MAX value in TYP), Pin Description, Package Information. The EC table was re-checked row by row against the page image and PyMuPDF y positions after writing. No register map. The datasheet has no package drawing, land pattern, tape-and-reel or revision-history pages (Package Information only points to 21-0114).
- Checks: `validate.py --all`: max16054 REVIEW, word/number coverage 99.7/98.7%, 1 table issue: p2 "CLEAR Threshold: 2.4 MISSING, PDF MIN" is a false positive (the merged parameter label sits on the V<sub>CC</sub> = 5V line, y 539.8, where 2.4 is; the V<sub>CLEAR_IL</sub> row at y 526.6 has only 0.7 MAX). p9 missing '9' is the page number; p1 missing 'motive' is the hyphenated 'auto-motive' joined. `relocate_images.py --check max16054`: 20 images, OK. `check_struct_tables.py`: pin table 6 rows, 6 ok. `check_llm_fidelity.py`: max16054 1 table, 25 rows, 110 cells, 0 failures, numeric subset True. `replay_fixes.py`: 24 files, 0 differ. unittest: 76 tests OK.
- `max16054.llm.md` generated with `tools/llm_compact.py max16054`; the summary `reports/llm/summaries/max16054.md` was written in this session and checked claim by claim against the md (p1-p5, p7-p8). Not yet cross-checked by a second model.

Conventions: active-low <span style="text-decoration: overline;">OUT</span> written with the overline span (max31730 precedent); subscripts with `<sub>`; curly quotes kept as printed (max31730 precedent); running headers ("On/Off Controller with Debounce and ±15kV ESD Protection"), the vertical "MAX16054" side tab, page numbers and the "Maxim Integrated Products 1" footer omitted; the p1 Maxim Direct contact line, the p9 disclaimer, address, copyright and trademark line kept (Maxim logo in the trademark line written "MAXIM"). Applications on p1 are printed without bullets and kept as plain lines.

Open / kept as printed:
- p5 Undervoltage Lockout text says '2.1V (typ) undervoltage threshold' while the EC table gives V<sub>UVLO</sub> 1.8V typ (V<sub>CC</sub> falling); the toc05 curve is labeled V<sub>CC</sub> RISING.
- p3 toc02 scope: both output traces are labeled 'OUT 5V/div' without overbar; the lower one behaves as <span style="text-decoration: overline;">OUT</span>. Checked at 500 dpi; kept as printed and noted in the description.
- p2 Abs Max 'OUT, <span style="text-decoration: overline;">OUT</span> to GND' and EC 'OUT/<span style="text-decoration: overline;">OUT</span> Output Voltage', 'I<sub>OUT</sub> = I<sub><span style="text-decoration: overline;">OUT</span></sub>': overbars taken from the image (pdftotext drops them).
- p6 Figure 2b/3b waveform drawings and the Figure 1 timing diagram are described in words only; they carry no numeric scales beyond the printed percent levels and 30ns/60ns/t<sub>R</sub> labels.
- Figure descriptions are written by the transcribing model from the drawings ("description written from the PDF drawing"); verify against the image before relying on connection details (e.g. LED polarity on p7/p8, diode orientation in the one-shot).


#### second pass — first independent exhaustive review (2026-12-02, Codex)

This is the **first independent review**, after Claude Opus's initial transcription, not a second review after a Claude review. The subsection name records the initial-transcription / independent-review sequence. Base `2011db0` confirmed in `bases.json`; no Datalab conversion was used.

**All 9 pages reviewed in page order**, against the PDF and their `{N-1}` Markdown sections. Each page was rendered at 150 dpi and visually inspected, with per-page `pdftotext -layout`, sorted PyMuPDF text and complete word coordinates saved in `/tmp/max16054-review/`. The installed pdftotext wrapper does not preserve visual columns; images and word coordinates determine placement. Enlargements at 260 dpi checked the p4 functional diagram, p5 timing diagram and p8 one-shot diode. All 20 referenced image crops were also visually checked against the corresponding PDF figures. Page evidence hashes and every summary claim are recorded in [max16054-second-pass.json](max16054-second-pass.json).

| Page | Independent checks and findings |
|---|---|
| 1 | All description/features/applications, ordering row and both notes, six-pin top view and LDO circuit connections. No correction. |
| 2 | Every absolute maximum and DC/timing/ESD row, sub-row, condition, MIN/TYP/MAX/UNITS, sign, overbar and notes 1–3. ESD's merged MIN–MAX cell retained centered in TYP by the existing convention. No correction. |
| 3 | All five plots/scope axes, printed labels, curve shape/order and all six pin-function entries. Both scope output labels are printed OUT without overbar. No correction. |
| 4 | Complete theory prose and all functional-diagram connections: input protection, pullup, XNOR, oscillator/counter resets, D/T flip-flops, both inverters, UVLO/CLEAR OR and complementary output buffers. No correction. |
| 5 | Six timing waveforms, startup, five t_DP intervals, CLEAR/t_CO and output edges; UVLO, robust-input and ESD prose and all three test limits. No correction. |
| 6 | Human Body/IEC/Machine Model prose; both model circuits and every RC/RD/CS value; both waveform shapes, printed percent/time labels and four captions. No correction. |
| 7 | All four circuits: p-channel MOSFET connections, microprocessor reset pulldown, parallel/series buttons, default-off LED polarity and output selection. No correction. |
| 8 | Default-on LED/output, one-shot R/C and diode polarity, selector cascade and four-state LED inset. No correction. |
| 9 | Process, package table/URL, disclaimer, company address, copyright and trademark. No correction. |

**0 confirmed transcription corrections**; full Markdown and `fixes.json` unchanged (3151 existing fixes). No invented curve-data table remains: `strip_chart_tables.py --dry-run max16054` reports **0**. Plot descriptions retain the read-values-from-image/PDF instruction; no sampled values were added. No new unresolved transcription doubt. Printed details retained: p5 UVLO 2.1V typ versus p2 1.8V typ for V_CC falling (p3 graph specifies V_CC RISING); p3 both scope output labels lack an overbar.

All **14 summary bullets** (8 features, 6 operation) independently verified against full Markdown and PDF, including temperature-dependent debounce limits, ESD test types, IN operating versus absolute range, output loading, CLEAR timing, supply-current conditions and application circuits. No summary correction. Cross-check added to `reports/llm/summaries/CROSSCHECK.md`; `llm_compact.py max16054` regeneration is byte-identical.

Checks:

- `replay_fixes.py`: **24 full Markdown files, 3151 fixes, 0 differences**.
- `validate.py max16054 --out /tmp/max16054-review/validation-final`: exit 0; **REVIEW**, 9/9 pages, **99.7% word / 98.7% number coverage**, 0 low-coverage pages; report byte-identical to committed report. Geometry **18 OK / 1 mismatched / 13 unverifiable / 8 out of scope**. The single finding is a confirmed false positive: the merged CLEAR Threshold label is centered beside V_CLEAR_IH at 5V, so the heuristic attributes MIN 2.4 to V_CLEAR_IL. Image/coordinates confirm MAX 0.7 at y=526.60 and MIN 2.4/2.0 at y=539.84/553.38. Markdown is correct. Missing p1 “motive” is a hyphenated line join; missing p9 “9” is the page number.
- Additional `validate.py --all` was attempted with temporary output; process terminated with SIGTERM (exit 143) after seven datasheets, so it is **not counted as a completed global validation**. The required MAX16054-specific run completed separately as above. Other datasheets' findings were not modified.
- `check_llm_fidelity.py`: **24/24 pass**; MAX16054 **1 spec table / 25 rows / 110 cells**, 0 failures, numeric subset True.
- `check_struct_tables.py max16054`: **1 pin table / 6 rows, all OK**, 0 missing/unpaired; no register map exists. `relocate_images.py --check max16054`: **20 images / 20 references, OK**.
- `unittest discover -s tools -p 'test_*.py'`: **76 tests, OK**. `git diff --check` passes. Validation reports, generated compact and full Markdown unchanged.
- README count confirmed and wording clarified: **24 transcriptions = previous 22 + LTC4234 + MAX16054**; independent-review status updated. No Datalab call or port opening; unrelated untracked PDF untouched.

### tlv767 initial agent transcription (2026-12-02)

Source: `tlv767.pdf`, Texas Instruments TLV767 "1-A, 16-V Precision Linear Voltage Regulator", SLVSE84D (December 2017, revised July 2021), 44 pages (26 datasheet pages, package option addendum dated 25-Jul-2026, package materials dated 3-Sep-2026, DGN/DBV/DRV mechanical drawings, important notice). No Datalab pass: the whole first pass was transcribed by Claude Opus page by page from the 200 dpi renders and PyMuPDF words (`tools/review/pdf_pages.py`); the EC table was rebuilt against the MIN/TYP/MAX/UNIT x positions with `tools/review/pdfrows.py`, the package option, tape-and-reel and box tables from word coordinates. Base commit 1cda8dd (`reports/review/bases.json`); later corrections go in `fixes.json` with `img/` paths (the base already has them).

- 44 page blocks (`{0}` to `{43}`), 72 figures cropped at 200 dpi (400 dpi for the small Figure 9-1) with `tools/review/crop_figure.py` (md5 names): cover start-up graph and typical application circuit, five pinouts (Figures 5-1 to 5-5), 34 typical characteristic graphs (Figures 7-1 to 7-34), two block diagrams (8-1, 8-2), foldback diagram (8-3), Figures 9-1 to 9-4, five layout examples (11-1 to 11-5), ESD caution icon, reel/tape/quadrant/box drawings, two generic package views and the DGN0008G, DBV0005A and DRV0006A outline, land-pattern, solder-mask and stencil drawings. Graph descriptions give axes, printed labels, legends and curve shape/order only, with "Read values from the image/PDF"; no values read off curves. `strip_chart_tables.py --dry-run tlv767`: 0 tables.
- Tables: Device Information, Table of Contents, Revision History (2), Pin Functions (Table 5-1, all five package columns), Absolute Maximum Ratings, ESD Ratings, Recommended Operating Conditions, Thermal Information (3 packages), Electrical Characteristics (p6 and continuation p7), Table 8-1, Table 9-1, Table 12-1, Packaging Information (46 rows over p26-p27, header repeated), tape-and-reel legend and table (16 + 9 rows), box dimensions (18 + 7 rows), DGN stencil-thickness table. Second own check: every Abs Max, ROC, Thermal and EC row re-read against the page image and `pdfrows.py` output after writing; thermal values against PyMuPDF words.
- Checks: `validate.py tlv767`: REVIEW, 1 table issue: p5 'Internally Limited' in MIN is a false positive (the PDF cell is merged across MIN and MAX, written in MIN). Word/number coverage 97.5/95.7%, geometry 49 OK / 0 mismatched / 3 unverifiable / 146 out of scope. Coverage gaps: p27, p28 and p31 miss the page-header dates 25-Jul-2026 / 3-Sep-2026 (repeated on every addendum/materials page; written once per section, on p26 and p29); p16 missing '1' is the list item '- 1.0 V < V_IN < V_UVLO' normalized as -1; p34 missing '20' is a 0.4-pt invisible word in the PDF. `relocate_images.py --check tlv767`: 72 images, OK. `check_struct_tables.py`: pin table 9 rows, 7 ok, 2 loose, 0 missing. `check_llm_fidelity.py`: tlv767 8 tables, 76 rows, 352 cells, 0 failures, numeric subset True. `replay_fixes.py`: 25 files, 0 differ. unittest: 76 tests OK.
- `tlv767.llm.md` generated with `tools/llm_compact.py tlv767`; the summary `reports/llm/summaries/tlv767.md` was written in this session and checked claim by claim against the md (p1, p3-p7, p15-p17, p19-p22). The first draft used '±0.5'/'±1' accuracy wording, which `check_llm_fidelity.py` rejected (not printed); rewritten as the printed –0.5/0.5 and –1/1 limits. Not yet cross-checked by a second model.

Conventions: TI cover icons (Ordering & quality, etc.), running headers (TLV767, SLVSE84D – DECEMBER 2017 – REVISED JULY 2021, www.ti.com), footers (page number, Submit Document Feedback, Copyright © 2021, Product Folder Links) and the "Addendum-Page N"/"Pack Materials-Page N" footers omitted; cover IMPORTANT NOTICE line, the addendum/materials dates (once) and the final notice kept. Subscripts with `<sub>`; equations as printed in text form with the equation number, except Equation 1 (a fraction) in LaTeX; links as `[text](#)`; "|" inside package-option cells written as three spaces (tps63802/txb0604 precedent); curly apostrophes kept where printed (TI’s); Pin 1 / thermal pad descriptions written from the drawings. Figure 7-33 is the same plot as the cover graph (label D003) and Figure 9-3 the same as Figure 7-10 (D021); described separately.

Open / kept as printed:
- Manufacturer errata kept: p17 'protect against thermal overall conditions'; p9 Figure 7-7 and 7-8 legends '-0°C'; p6/p7 'T<sub>J</sub>= 25ºC' and EC 'T<sub>J</sub> = 25ºC' and T<sub>SD</sub> units 'ºC' with the masculine ordinal (U+00BA) as in the PDF text; p5 footnote 'Absolute Maximum Rating'/'Recommended Operating Condition' singular; p15 'disabled with the enable pin voltage is less than'; p37 'Refernce JEDEC MO-178'; p38 'ARROUND'; p2 TOC has no number for 'Mechanical, Packaging, and Orderable Information' (also unnumbered on p25).
- Tape-and-reel and box tables list TLV76718DRVR and TLV76750DRVR twice with different values (two reel sources); kept as printed. TLV76733DGNR is on p26 and its .A row on p27.
- Block diagrams (Figures 8-1/8-2): the error-amplifier input that connects to the 0.8-V Reference is drawn with a vertical-bar mark (PDF text '±'); described as a minus-type mark. Verify against the image before relying on input polarity.
- Not transcribed (invisible in the render): p31 'Width (mm)' text inside the box drawing, p34 tiny '20', p44 hidden 'IMPORTANT NOTICE' line.
- Figure descriptions are written by the transcribing model ("description written from the PDF drawing" for circuits); verify connection details and curve order against the image.

#### second pass — first independent exhaustive review (2026-12-02, Codex)

This is the **first independent review of Claude Opus's initial transcription**, not a review following an earlier Claude review. Base `1cda8dd` confirmed in `bases.json`; no Datalab call was made.

**All 44 pages reviewed in page order**, with each rendered page compared against its `{N-1}` Markdown section, per-page `pdftotext -layout` and complete PyMuPDF word coordinates. Temporary evidence: `/tmp/tlv767-review/`; durable page-by-page checks and evidence hashes: [tlv767-second-pass.json](tlv767-second-pass.json). The installed pdftotext wrapper does not preserve visual columns; images and word positions determine placement. Enlargements checked both block-diagram input marks and the DGN dimension endpoints. All 72 figure descriptions were compared with the corresponding drawings/plots, including axes, legends, curve shape/order, pin numbers, circuit connections and package dimensions.

| Pages | Independent checks |
|---|---|
| 1–4 | All cover text, device information/note, startup plot and application circuit; complete TOC and both revision histories; all five pinouts and every pin-functions cell/description across the five package columns. |
| 5–7 | Every absolute maximum, ESD, recommended operating, thermal and electrical row/sub-row, condition, MIN/TYP/MAX/UNIT placement, sign, subscript and footnote. UVLO falling is MIN 1.9 V; DGN short-circuit current has TYP only, DRV has MIN/TYP/MAX. No confirmed specification error. |
| 8–13 | All 34 typical-characteristic figures, every condition/caption, scope polarity/timing and all plotted curve orders. No sampled-value tables added. Printed –0°C legends retained. |
| 14–18 | Both block diagrams and all connections/arrows/input marks, fixed divider/capacitor/resistor ranges; Equation 1; complete feature/mode prose, foldback diagram, mode table and all inequalities. |
| 19–23 | Complete application prose and Equations 2–13; reverse-current diode polarities; feedback/capacitor limits; thermal definitions; application circuit, design table/calculations, two application plots and supply recommendations. |
| 24–28 | All five PCB layouts, support/nomenclature text, 46 packaging rows and six footnotes, disclaimer and qualified-version notes. All 46 rows additionally match their PDF word bands left to right. |
| 29–32 | Reel/tape/quadrant/box drawings and definitions, all 25 tape/reel and 25 box-dimension rows. Every row additionally matches its PDF word band in column order, including the duplicate 18DRVR/50DRVR rows with different values. |
| 33–39 | DGN generic view, outline, land pattern, both mask details, stencil and four-row thickness table; DBV outline, land pattern, mask details and stencil; every dimension/tolerance/datum, note, drawing ID/date. One DGN description detail corrected. |
| 40–44 | DRV generic view, outline, alternative terminal/wettable flank, land pattern/mask details, stencil apertures/coverage; every dimension/note and complete final notice/disclaimer. |

**2 corrections, one underlying description detail:** `tlv767-p35-land-pattern-dimension-alt` and `tlv767-p35-land-pattern-dimension-prose`. The original wording associated the vertical (1.22) dimension with an offset of thermal pad 9. The drawing instead places that separate dimension from horizontal SYMM to the lower extension line beneath signal pads 4/5; thermal pad height is separately (1.89). Confirmed at 400 dpi and against vector endpoints. Specification values and manufacturer prose needed no change. No new unresolved transcription doubt.

A provisional removal of repeated headers on pp10–12 was **fully reversed**, and those erroneous fix entries were removed. The image presentation appeared to omit repeated regions. PDFium rendering and pixel comparison confirm that all three header crops contain the same printed text (byte-identical pixels, 13,414 dark pixels each). All headings/conditions remain as in the base. This is recorded to distinguish the final evidence-backed corrections from intermediate edits in the small commits.

Manufacturer errata retained as printed, including p15 “disabled with”, p17 “thermal overall”, p9 –0°C, p37 “Refernce” and p38 “ARROUND”. Both block-diagram reference inputs have a vertical minus-type mark; their descriptions agree. Existing exclusion of tiny/invisible text and repeated page furniture retained. No register map exists in this regulator datasheet.

All **17 summary bullets (10 features, 7 operation)** independently checked against the full Markdown and PDF, including package/temperature/test-condition distinctions, feedforward stability/startup limits and design-example values. No summary edit required. Cross-check added to `reports/llm/summaries/CROSSCHECK.md`; compact regenerated with `tools/llm_compact.py tlv767`.

Checks:

- `strip_chart_tables.py --dry-run tlv767`: **0 chart-data tables**. Existing image/word-description/read-values-from-image/PDF format retained.
- `replay_fixes.py`: **25 full Markdown files, 3153 fixes, 0 differences**; TLV767 has the two confirmed description fixes above.
- `validate.py tlv767`: exit 0, **REVIEW**, 44/44 pages, **97.5% word / 95.7% number coverage**, **0 low-coverage pages**; geometry **49 OK / 0 mismatched / 3 unverifiable / 146 out of scope**. One known false positive: p5 “Internally Limited” is printed in a merged MIN–MAX cell and represented in MIN. Other coverage artifacts: repeated addendum/materials dates written once, p16 bullet normalization, p34 tiny invisible 20, and PowerPAD trademark token joining. TLV767 reports refreshed; no claim of a new global `validate --all` run.
- `check_llm_fidelity.py`: **25/25 compact files pass**; TLV767 **8 spec tables / 76 rows / 352 cells**, 0 failures, numeric source subset True.
- `check_struct_tables.py tlv767`: **9 rows, 7 OK / 2 loose / 0 missing / 0 unpaired**. `relocate_images.py --check tlv767`: **72 images / 72 references, OK**.
- `unittest discover -s tools -p 'test_*.py'`: **76 tests, OK**. Deterministic compact reproduction and `git diff --check` verified.
- README count verified: **25 transcriptions = previous 22 + LTC4234 + MAX16054 + TLV767**; independent-review status updated. No Datalab call, port opening or credential output; heavy jobs used `nice`.
