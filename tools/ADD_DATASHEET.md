# Adding a new datasheet

Default flow: Datalab first pass (one paid job; key in `~/.config/pdf2llm/datalab.env`, mode 600,
`DATALAB_API_KEY=...`, never in the repo or on a command line), then a deterministic cleanup of
invented chart-data tables, then Claude Opus page-by-page review, then a Codex second pass.
Datalab is optional: stage `convert` has Claude transcribe the PDF itself (used for sx1509b,
which was then diffed against a separate Datalab conversion). Existing 15 datasheets keep their
Datalab base (commit 6439792); new ones use the commit listed in `reports/review/bases.json`.

## Graphs and Datalab

Datalab Convert turns charts into data tables only if you pass `extras=chart_understanding`.
`pdf2llm.py` does **not** set that extra (there is no separate "disable graph-to-table"
flag; the feature is opt-in). The remaining invented tables come from synthetic image
captions (`disable_image_captions=False`, left on so the qualitative description is kept):
after a `Line chart:` / `Histogram:` / similar figure, Datalab often appends a markdown
table of values read off the plot. Those values are not printed in the PDF.

`tools/strip_chart_tables.py` runs at the end of the `datalab` stage and replaces those
tables with the same note used in reviewed datasheets, leaving official tables (TOC,
specifications, pinouts, mechanical drawings) alone. On the recent Datalab bases this
removes essentially all of the `*-figure-curve-table-removed` work: 46/46 on ads7953,
31 tables on ltc2972 (30 of 32 such fixes; two were prose estimates without a table),
4/4 on txb0604, 2/2 on m24c64. Across all 20 reviewed datasheets those cleanups were
186 of 2913 fixes (6.4%) and 12.6% of replaced text; on curve-heavy recent parts they
were a much larger share (ads7953 29.5% of fixes / 32.9% of volume, ltc2972 18.5% /
27.4%). Figure work more broadly (captions, pinouts, diagrams, graphs) is still most
of the review and is not automated here.

Do not enable `chart_understanding` to "get better graphs"; it would add more invented
tables. Do not set `disable_image_captions=True` just to avoid the tables: that drops
the useful word description and pushes the work onto the Opus review.

## Steps

1. Get the manufacturer's PDF (prefer the manufacturer's own file; note the revision/date).
   Pick a short lowercase `<n>` like the others (`sx1509b`, `ad5711r-ad5710r`).
2. Run on the VM (in tmux, it takes hours):
   `tools/review/add_datasheet.sh <n> <pdf-path-or-url>`
   Stages: `datalab` (first pass, `strip_chart_tables.py`, base commit recorded in `bases.json`;
   or `convert` = agent transcription + figure crops,
   `tools/review/add_datasheet.sh <n> <pdf> convert review cross`),
   `review` (Claude Opus exhaustive review, fixes in `reports/review/fixes.json`, regenerates
   `<n>.llm.md`, REVIEW_LOG entry), `cross` (Codex gpt-6.1-sol independent second pass).
   Run a single stage with `tools/review/add_datasheet.sh <n> <pdf> datalab` (or `review`,
   or `cross`). Re-run the same command to resume; leftovers go in
   `~/work/add-datasheet/resume_<n>_<stage>.md`.
3. Checks (all must pass before the final push):
   ```
   python3 tools/relocate_images.py --check <n>
   python3 tools/strip_chart_tables.py --dry-run <n>
   python3 tools/replay_fixes.py
   python tools/check_llm_fidelity.py
   python tools/validate.py <n>
   python -m unittest discover -s tools -p "test_*.py"
   ```
4. Add the datasheet to the list in README.md if it keeps one, and add the open questions
   (manufacturer typos kept as printed, unreadable items) to the REVIEW_LOG section.

## Rules

- `<n>.md` is verbatim PDF content; only verified fixes. Manufacturer typos stay as printed.
- Figure descriptions say what is drawn; never tables of values read off curves.
- No `.html`/`.json`/chunks outputs, no credentials in files, no force-push.
