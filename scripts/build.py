#!/usr/bin/env python3
"""Build the deployable page: src/template.html + data/data.json -> public/index.html. Also copies src/404.html.

The template holds five placeholders inside its <script>: __ROWS__, __TXIDS__, __RAW__, __BURN__, __WORDS__.
Never edit public/index.html by hand; edit the template and rebuild.

Usage:
  python3 scripts/build.py                       # -> public/index.html and public/404.html
  python3 scripts/build.py --out /tmp/page.html  # build somewhere else
"""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLACEHOLDERS = ("__ROWS__", "__TXIDS__", "__RAW__", "__BURN__", "__WORDS__")


def build(template: Path, data: Path, out: Path) -> None:
    d = json.loads(data.read_text(encoding="utf-8"))
    assert len(d["rows"]) == 19 and all(len(r) == 38 for r in d["rows"]), "rows must be 19 x 38 chars"
    assert len(d["txids"]) == 19 and len(d["raw"]) == 19, "need 19 txids and 19 raw hexes"
    assert len(d["words"].split()) == 2048, "BIP39 English list must have 2048 words"
    t = template.read_text(encoding="utf-8")
    for p in PLACEHOLDERS:
        assert t.count(p) == 1, f"{p} must appear exactly once in {template}"
    t = (t.replace("__ROWS__", json.dumps(d["rows"]))
          .replace("__TXIDS__", json.dumps(d["txids"]))
          .replace("__RAW__", json.dumps(d["raw"]))
          .replace("__BURN__", json.dumps(d["burn"]))
          .replace("__WORDS__", d["words"]))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(t, encoding="utf-8")
    print(f"wrote {out.relative_to(ROOT)}: {len(t.encode())} bytes, {t.count(chr(10))} lines")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--template", default=str(ROOT / "src" / "template.html"))
    ap.add_argument("--data", default=str(ROOT / "data" / "data.json"))
    ap.add_argument("--out", default=str(ROOT / "public" / "index.html"))
    a = ap.parse_args()
    build(Path(a.template).resolve(), Path(a.data).resolve(), Path(a.out).resolve())
    if a.out == ap.get_default("out"):
        (ROOT / "public" / "404.html").write_bytes((ROOT / "src" / "404.html").read_bytes())
        print("wrote public/404.html")
