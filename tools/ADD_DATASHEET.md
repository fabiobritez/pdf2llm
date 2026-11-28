# Adding a new datasheet

Default flow: Datalab first pass (one paid job; key in `~/.config/pdf2llm/datalab.env`, mode 600,
`DATALAB_API_KEY=...`, never in the repo or on a command line), then Claude Opus page-by-page review,
then a Codex second pass. Datalab is optional: stage `convert` has Claude transcribe the PDF
itself (used for sx1509b, which was then diffed against a separate Datalab conversion). Existing 15 datasheets keep their
Datalab base (commit 6439792); new ones use the commit listed in `reports/review/bases.json`.

## Steps

1. Get the manufacturer's PDF (prefer the manufacturer's own file; note the revision/date).
   Pick a short lowercase `<n>` like the others (`sx1509b`, `ad5711r-ad5710r`).
2. Run on the VM (in tmux, it takes hours):
   `tools/review/add_datasheet.sh <n> <pdf-path-or-url>`
   Stages: `datalab` (first pass, base commit recorded in `bases.json`; or `convert` = agent
   transcription + figure crops, `tools/review/add_datasheet.sh <n> <pdf> convert review cross`),
   `review` (Claude Opus exhaustive review, fixes in `reports/review/fixes.json`, regenerates
   `<n>.llm.md`, REVIEW_LOG entry), `cross` (Codex gpt-6.1-sol independent second pass).
   Re-run the same command to resume; leftovers go in `~/work/add-datasheet/resume_<n>_<stage>.md`.
3. Checks (all must pass before the final push):
   ```
   python3 tools/relocate_images.py --check <n>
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
