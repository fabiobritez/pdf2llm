#!/usr/bin/env python3
"""Crop a figure from a rendered PDF page into output/<name>/img/<md5>_img.png.

usage: crop_figure.py NAME PAGE(0-based) x0 y0 x1 y1 [--dpi N]
Coordinates are PDF points (as in PyMuPDF words). Prints the img/ path to use in
the Markdown; the file name is the md5 of the PNG bytes (relocate_images.py --check).
"""
import hashlib
import sys
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parents[2]


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--dpi")]
    dpi = next((int(a.split("=")[1]) for a in sys.argv[1:] if a.startswith("--dpi")), 200)
    name, page = args[0], int(args[1])
    rect = pymupdf.Rect(*map(float, args[2:6]))
    png = pymupdf.open(ROOT / f"{name}.pdf")[page].get_pixmap(dpi=dpi, clip=rect).tobytes("png")
    folder = ROOT / "output" / name / "img"
    folder.mkdir(parents=True, exist_ok=True)
    fname = f"{hashlib.md5(png).hexdigest()}_img.png"
    (folder / fname).write_bytes(png)
    print(f"img/{fname}")


if __name__ == "__main__":
    main()
