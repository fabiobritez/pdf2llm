#!/usr/bin/env python3
"""Reproduce every output/<n>/<n>.md from its base conversion.

usage: python3 tools/replay_fixes.py

Starting from the conversion as committed in 6439792 (Datalab), apply
reports/review/fixes.json in order and then the image relocation to img/
(tools/relocate_images.py). The result must equal the working-tree .md byte
for byte; exit 1 otherwise. tps6287b20's Markdown was named markdown.md in
that commit. Datasheets listed in reports/review/bases.json ({"<n>": "<commit>"},
transcribed without Datalab) start instead from output/<n>/<n>.md as committed
in their own base commit.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import relocate_images  # noqa: E402

BASE = "6439792"
BASES_FILE = ROOT / "reports/review/bases.json"
RENAMED = {"output/tps6287b20/tps6287b20.md": "output/tps6287b20/markdown.md"}


def main() -> int:
    fixes = json.loads((ROOT / "reports/review/fixes.json").read_text(encoding="utf-8"))
    bases = json.loads(BASES_FILE.read_text(encoding="utf-8")) if BASES_FILE.exists() else {}
    base_of = {f"output/{n}/{n}.md": c for n, c in bases.items()}
    files = sorted({f["file"] for f in fixes} | {str(p.relative_to(ROOT)) for p in (ROOT / "output").glob("*/*.md")
                                                  if not p.name.endswith(".llm.md")})
    bad = 0
    for name in files:
        base = base_of.get(name, BASE)
        path = name if name in base_of else RENAMED.get(name, name)
        text = subprocess.run(["git", "show", f"{base}:{path}"], cwd=ROOT,
                              capture_output=True, text=True, check=True).stdout
        for fix in (f for f in fixes if f["file"] == name):
            if fix["new"] and fix["old"] in fix["new"] and text.count(fix["new"]) == 1:
                continue
            if text.count(fix["old"]) != 1:
                print(f"FAIL {fix['id']}: old text found {text.count(fix['old'])} times"); bad += 1; break
            text = text.replace(fix["old"], fix["new"], 1)
        text = relocate_images.BARE.sub(r"img/\1", text)
        if text != (ROOT / name).read_text(encoding="utf-8"):
            print(f"DIFF {name}"); bad += 1
    other = "".join(f", {n} from {c}" for n, c in sorted(bases.items()))
    print(f"replay {BASE}{other} + fixes.json ({len(fixes)} fixes) + img/ relocation: {len(files)} files, {bad} differ")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
