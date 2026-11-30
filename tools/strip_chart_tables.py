#!/usr/bin/env python3
"""Strip invented chart-data tables from a Datalab first-pass markdown.

Datalab's Convert API turns graphs into data tables only when
``extras=chart_understanding`` is set. This repo does not pass that extra.
The remaining source of invented curve tables is synthetic image captions
(``disable_image_captions=False``, which we keep so the qualitative
description of the figure is retained): after a chart image, Datalab often
appends a markdown table of values read off the plot. Those values are not
printed in the PDF and the review then has to delete them.

This tool does that deletion deterministically, using the same note already
used in reviewed datasheets, and leaves official datasheet tables (TOC,
specifications, pinouts, mechanical dimensions after drawings) alone.

Usage (from the repository root):

    python tools/strip_chart_tables.py <name>
    python tools/strip_chart_tables.py --dry-run <name>
    python tools/strip_chart_tables.py path/to/file.md
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent.parent

NOTE = (
    "*[AI figure description: curve-data table removed "
    "(values were estimated from the plot, not printed in the PDF). "
    "Read values from the image/PDF.]*"
)

IMAGE_RE = re.compile(r"!\[(.*?)\]\((.*?)\)")
TABLE_LINE_RE = re.compile(r"^\s*\|")
PAGE_MARK_RE = re.compile(r"^\{[0-9]+\}")
HEADING_RE = re.compile(r"^#{1,6}\s+")
# Official table captions printed in the datasheet, not AI figure text.
OFFICIAL_TABLE_CAPTION_RE = re.compile(
    r"^\s*(\*\*|__)?(Table|TABLE|Tabla)\s+\d+\b"
    r"|^\s*#{1,6}\s+(Table|TABLE|Device Information|Ordering Information)\b"
    r"|^\s*\*\*(Table|TABLE|Device Information)\b",
    re.I,
)
TOC_RE = re.compile(r"TABLE OF CONTENTS", re.I)

# Datalab alt-text prefixes (and close variants) for graphs/plots. Timing
# diagrams, schematics, pinouts and mechanical drawings are intentionally
# excluded: tables beside those are often real printed content.
CHART_ALT_RE = re.compile(
    r"^\s*(?:Line chart|Bar chart|Bar graph|Column chart|"
    r"Scatter(?: plot| chart)?|Histogram|Area chart|Pie chart|"
    r"Line graph|Graph titled|Graph of|Graph:|"
    r"Plot of|Plot:|Oscilloscope|Scope (?:screen)?shot)\b",
    re.I,
)
CHART_PROSE_RE = re.compile(
    r"\b(?:The (?:graph|chart|plot|curve) shows|"
    r"This (?:graph|chart|plot) (?:shows|plots)|"
    r"The (?:histogram|oscilloscope|scope) (?:shows|screenshot))\b",
    re.I,
)


def is_table_line(line: str) -> bool:
    return bool(TABLE_LINE_RE.match(line))


def is_chart_alt(alt: str) -> bool:
    return bool(CHART_ALT_RE.match(alt or ""))


def window_end(lines: list[str], start: int) -> int:
    """End of the figure block after the image at *start* (exclusive)."""
    i = start + 1
    while i < len(lines):
        if IMAGE_RE.search(lines[i]) or PAGE_MARK_RE.match(lines[i]):
            return i
        if HEADING_RE.match(lines[i]) or OFFICIAL_TABLE_CAPTION_RE.match(lines[i]):
            return i
        if TOC_RE.search(lines[i]):
            return i
        i += 1
    return i


def table_bounds(lines: list[str], start: int, end: int) -> list[tuple[int, int]]:
    """Contiguous markdown tables in lines[start:end] as [lo, hi) pairs."""
    spans: list[tuple[int, int]] = []
    i = start
    while i < end:
        if is_table_line(lines[i]):
            j = i + 1
            while j < end and is_table_line(lines[j]):
                j += 1
            # A real markdown table needs a header and a separator.
            if j - i >= 2:
                spans.append((i, j))
            i = j
        else:
            i += 1
    return spans


def prose_before_is_chart(lines: list[str], img_idx: int, table_lo: int) -> bool:
    chunk = "\n".join(lines[img_idx + 1 : table_lo])
    return bool(CHART_PROSE_RE.search(chunk))


def official_caption_before(lines: list[str], img_idx: int, table_lo: int) -> bool:
    for line in lines[img_idx + 1 : table_lo]:
        if OFFICIAL_TABLE_CAPTION_RE.match(line) or TOC_RE.search(line):
            return True
    return False


def strip_text(text: str) -> tuple[str, int]:
    """Return (new_text, number of tables removed)."""
    ended_with_newline = text.endswith("\n")
    lines = text.splitlines()
    remove: set[int] = set()
    replace_at: dict[int, str] = {}
    stripped = 0
    i = 0
    while i < len(lines):
        match = IMAGE_RE.search(lines[i])
        if not match:
            i += 1
            continue
        alt = match.group(1)
        end = window_end(lines, i)
        chart_context = is_chart_alt(alt)
        for lo, hi in table_bounds(lines, i + 1, end):
            if official_caption_before(lines, i, lo):
                continue
            if not (chart_context or prose_before_is_chart(lines, i, lo)):
                continue
            replace_at[lo] = NOTE
            for k in range(lo + 1, hi):
                remove.add(k)
            stripped += 1
        i = end if end > i else i + 1

    out = []
    for idx, raw in enumerate(lines):
        if idx in remove:
            continue
        out.append(replace_at.get(idx, raw))
    result = "\n".join(out)
    if ended_with_newline:
        result += "\n"
    return result, stripped


def resolve_path(arg: str) -> Path:
    candidate = Path(arg)
    if candidate.suffix.lower() == ".md" and candidate.is_file():
        return candidate
    named = REPO_ROOT / "output" / arg / f"{arg}.md"
    if named.is_file():
        return named
    raise SystemExit(f"No markdown found for {arg!r} (looked at {named})")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Remove invented Datalab chart-data tables from a datasheet markdown."
    )
    parser.add_argument("target", help="Datasheet name (output/<n>/<n>.md) or a .md path")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Report how many tables would be removed without writing.",
    )
    args = parser.parse_args(argv)
    path = resolve_path(args.target)
    original = path.read_text(encoding="utf-8")
    updated, count = strip_text(original)
    if not args.dry_run and updated != original:
        path.write_text(updated, encoding="utf-8")
    print(f"{path}: {count} chart-data table(s) {'would be ' if args.dry_run else ''}removed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
