#!/usr/bin/env python3
"""Print the lower half of the on-chain drawing with Pillow and a stock character ramp.

Draws the ZN emblem in the green of the project's 2019 logo on black, resizes the picture to 38 columns
with Pillow's default filter, turns it grey and picks one character per pixel. Then it renames the letters
and compares the result with the chain. See docs/PUZZLE.md, "Where the drawing comes from".

Needs Pillow 7.0 or newer (pip install pillow); older versions resize with a different filter.
Usage: python3 tools/draw_with_pillow.py
"""
import json
from pathlib import Path

from PIL import Image, ImageDraw

ROWS = json.loads((Path(__file__).resolve().parents[1] / "data" / "data.json").read_text(encoding="utf-8"))["rows"]
EMBLEM = [(0, 0), (50, 0), (50, 10), (18, 30), (50, 30), (50, 80), (40, 80), (10, 53.75), (10, 80), (0, 80), (0, 30), (32, 10), (0, 10)]
GAP = [(10, 40), (40, 40), (40, 66.25)]
RAMP = " .,:;i1tfLCG08@"
GREEN, SIZE, CANVAS, CORNER = (0, 247, 33), (501, 800), (779, 902), (138, 63)  # the emblem's size is that of the 2019 logo file


def emblem():
    """The outline as an anti-aliased mask."""
    big = Image.new("L", (SIZE[0] * 8, SIZE[1] * 8), 0)
    pen = ImageDraw.Draw(big)
    for shape, ink in ((EMBLEM, 255), (GAP, 0)):
        pen.polygon([(x * SIZE[0] * 8 / 50, y * SIZE[1] * 8 / 80) for x, y in shape], fill=ink)
    return big.resize(SIZE, Image.BOX)


picture = Image.new("RGB", CANVAS)
picture.paste(GREEN, (*CORNER, CORNER[0] + SIZE[0], CORNER[1] + SIZE[1]), emblem())
grey = picture.resize((38, 21)).convert("L")
raw = ["".join(RAMP[int(grey.getpixel((c, r)) / 255 * 14 + 0.5)] for c in range(38)) for r in range(21)]
renamed = ["".join("z" if ch == "f" else "q" if ch.isalpha() else ch for ch in row) for row in raw]
print("row  converter" + " " * 31 + "letters renamed" + " " * 25 + "on chain")
for r, (a, b) in enumerate(zip(raw, renamed)):
    print(f"{r:>3}  {a}  {b}  {ROWS[r] if r < 19 else '(not in the drawing)'}")
miss = [(r, c) for r in range(11, 19) for c in range(38) if renamed[r][c] != ROWS[r][c]]
print(f"\nrows 11 to 18: {304 - len(miss)} of 304 characters match" + (f", all but (row, column) {miss}" if miss else ""))
