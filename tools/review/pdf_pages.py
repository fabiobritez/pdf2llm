#!/usr/bin/env python3
"""Render every page of <name>.pdf to PNG and dump its text, as input for a
page-by-page transcription.

usage: pdf_pages.py NAME [OUTDIR] [--dpi N]
default OUTDIR: ~/work/convert-NAME/
Writes OUTDIR/p<N>.png (N 0-based, like the {N}---- markers), p<N>.txt
(pdftotext -layout of that page) and p<N>.words.tsv (PyMuPDF words:
x0 y0 x1 y1 block line word text, in points). Requires pymupdf and pdftotext.
"""
import subprocess
import sys
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parents[2]


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--dpi")]
    dpi = 200
    for a in sys.argv[1:]:
        if a.startswith("--dpi"):
            dpi = int(a.split("=")[1])
    name = args[0]
    out = Path(args[1]).expanduser() if len(args) > 1 else Path.home() / "work" / f"convert-{name}"
    out.mkdir(parents=True, exist_ok=True)
    pdf = ROOT / f"{name}.pdf"
    doc = pymupdf.open(pdf)
    for i, page in enumerate(doc):
        page.get_pixmap(dpi=dpi).save(out / f"p{i}.png")
        txt = subprocess.run(["pdftotext", "-layout", "-f", str(i + 1), "-l", str(i + 1), str(pdf), "-"],
                             capture_output=True, text=True, check=True).stdout
        (out / f"p{i}.txt").write_text(txt, encoding="utf-8")
        rows = ["\t".join(f"{v:.1f}" if isinstance(v, float) else str(v) for v in w)
                for w in page.get_text("words")]
        (out / f"p{i}.words.tsv").write_text("\n".join(rows) + "\n", encoding="utf-8")
    print(f"{name}: {len(doc)} pages -> {out}")


if __name__ == "__main__":
    main()
