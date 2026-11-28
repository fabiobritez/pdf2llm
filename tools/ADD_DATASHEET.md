# Adding a new datasheet

Datalab is not required. New datasheets are transcribed page by page by an agent from the
PDF text layer plus rendered pages, then reviewed twice. Existing 15 datasheets keep their
Datalab base (commit 6439792); new ones use the commit listed in `reports/review/bases.json`.

## Steps

1. Get the manufacturer's PDF (prefer the manufacturer's own file; note the revision/date).
   Pick a short lowercase `<n>` like the others (`sx1509b`, `ad5711r-ad5710r`).
2. Run on the VM (in tmux, it takes hours):
   `tools/review/add_datasheet.sh <n> <pdf-path-or-url>`
   Stages: `convert` (Claude Opus, page-by-page transcription + figure crops in `img/`),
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
