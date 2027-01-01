#!/usr/bin/env python3
"""Build the deployable page: src/template.html + data/data.json -> public/index.html. Also copies src/404.html and the two
files for search engines, src/robots.txt and src/sitemap.xml, and turns
docs/PUZZLE.md into public/notes.html with scripts/notes.py, in the frame src/notes.html.

The template holds six placeholders inside its <script>: __ROWS__, __TXIDS__, __RAW__, __BURN__, __WORDS__, __GREENS__.
A seventh, __DRAWING__, puts the 19 rows into the page itself, for browsers with JavaScript off. An eighth, __TOOLS__, repeats
the list of what goes without JavaScript, for browsers in which the script can't start.
The page's security policy allows that one script by its hash; the build works it out and fills in __SCRIPT_HASH__.
Never edit public/index.html by hand; edit the template and rebuild.

Usage:
  python3 scripts/build.py                       # -> public/index.html, public/404.html and public/notes.html
  python3 scripts/build.py --out /tmp/page.html  # build somewhere else
"""
import argparse
import base64
import hashlib
import html
import json
import re
from pathlib import Path

import notes

ROOT = Path(__file__).resolve().parents[1]
PLACEHOLDERS = ("__ROWS__", "__TXIDS__", "__RAW__", "__BURN__", "__WORDS__", "__GREENS__", "__DRAWING__", "__TOOLS__")


def build(template: Path, data: Path, out: Path) -> None:
    d = json.loads(data.read_text(encoding="utf-8"))
    assert len(d["rows"]) == 19 and all(len(r) == 38 for r in d["rows"]), "rows must be 19 x 38 chars"
    assert len(d["txids"]) == 19 and len(d["raw"]) == 19, "need 19 txids and 19 raw hexes"
    assert len(d["words"].split()) == 2048, "BIP39 English list must have 2048 words"
    t = template.read_text(encoding="utf-8")
    for p in PLACEHOLDERS:
        assert t.count(p) == 1, f"{p} must appear exactly once in {template}"
    tools = re.search(r"\n(\.js,[^{]+)\{display:none!important\}", t)[1]
    t = t.replace("<code>", "<code translate=no>")  # a browser that translates the page leaves code alone; no quotes, for the script's strings
    t = (t.replace("__DRAWING__", html.escape("\n".join(d["rows"])))
          .replace("__TOOLS__", tools)
          .replace("__ROWS__", json.dumps(d["rows"]))
          .replace("__TXIDS__", json.dumps(d["txids"]))
          .replace("__RAW__", json.dumps(d["raw"]))
          .replace("__BURN__", json.dumps(d["burn"]))
          .replace("__WORDS__", d["words"])
          .replace("__GREENS__", json.dumps(d["greens"])))
    assert t.count("<script>") == t.count("</script>") == t.count("__SCRIPT_HASH__") == 1, "need one <script> and one hash"
    script = t[t.index("<script>") + len("<script>"):t.index("</script>")]
    t = t.replace("__SCRIPT_HASH__", base64.b64encode(hashlib.sha256(script.encode()).digest()).decode())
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
        for name in ("404.html", "robots.txt", "sitemap.xml"):
            (ROOT / "public" / name).write_bytes((ROOT / "src" / name).read_bytes())
        print("wrote public/404.html, robots.txt and sitemap.xml")
        look = re.search(r"(@font-face.*?\n:root\{.*?\})\n", Path(a.template).read_text(encoding="utf-8"), re.S)[1]  # fonts and colours
        text = notes.page(ROOT / "docs" / "PUZZLE.md", ROOT / "src" / "notes.html", look, ROOT)
        (ROOT / "public" / "notes.html").write_text(text, encoding="utf-8")
        print(f"wrote public/notes.html: {len(text.encode())} bytes")
