#!/usr/bin/env python3
"""Print most of the on-chain drawing with Pillow and a stock character ramp, in two runs.

Each run draws the ZN emblem in the green of the project's 2019 logo on black, shrinks the picture to one pixel
per character, turns it grey and picks a character for each pixel. Then the letters are renamed and the result is
compared with the chain. Run one gives rows 11 to 18, run two rows 4 to 7. See docs/PUZZLE.md, "Where the drawing
comes from".

Needs Pillow 7.0 or newer (pip install pillow); older versions shrink with a different default filter.
Usage: python3 tools/draw_with_pillow.py
"""
import json
from pathlib import Path

from PIL import Image, ImageDraw

ROWS = json.loads((Path(__file__).resolve().parents[1] / "data" / "data.json").read_text(encoding="utf-8"))["rows"]
RAMP, GREEN = " .,:;i1tfLCG08@", (0, 247, 33)
# The emblem of the old homepage, and the thinner one on the site in October 2021. Both are 50 units wide.
OLD = [[(0, 0), (50, 0), (50, 10), (18, 30), (50, 30), (50, 80), (40, 80), (10, 53.75), (10, 80), (0, 80), (0, 30), (32, 10), (0, 10)],
       [(10, 40), (40, 40), (40, 66.25)]]
NEW = [[(49.98, 0), (0, 0), (0, 9.83), (32.16, 9.83), (0, 29.82), (0, 80.21), (8.72, 80.21), (8.72, 55.06), (41.11, 80.21), (50, 80.21),
        (50, 31.18), (16.41, 31.18), (49.98, 9.69)], [(41.11, 40.93), (41.13, 67.15), (8.72, 40.97), (8.72, 40.93)]]


def convert(shapes, width, canvas, corner, grid, *shrink):
    """One run: an emblem `width` pixels wide at `corner` of a `canvas`, shrunk to `grid` characters."""
    height = round(width * max(y for _, y in shapes[0]) / 50)
    big = Image.new("L", (width * 8, height * 8))
    for shape, ink in zip(shapes, (255, 0)):
        ImageDraw.Draw(big).polygon([(x * width * 8 / 50, y * width * 8 / 50) for x, y in shape], fill=ink)
    picture = Image.new("RGB", canvas)
    picture.paste(GREEN, (*corner, corner[0] + width, corner[1] + height), big.resize((width, height), Image.BOX))
    grey = picture.resize(grid, *shrink).convert("L")
    return ["".join(RAMP[int(grey.getpixel((c, r)) / 255 * 14 + 0.5)] for c in range(grid[0])) for r in range(grid[1])]


def rename(row):
    """f and anything darker becomes z, i and t become q, digits and punctuation stay."""
    return "".join("q" if ch in "it" else "z" if ch.isalpha() else ch for ch in row)


def show(raw, rows):
    miss = []
    for r in rows:
        made, chain = rename(raw[r]), ROWS[r] if r < 19 else "(not in the drawing)"
        print(f"{r:>3}  {raw[r]}  {made}  {chain}")
        miss += [(r, c) for c in range(38) if r < 19 and made[c] != ROWS[r][c]]
    return miss


def main():
    print("Run one, Pillow's default filter\nrow  converter" + " " * 31 + "letters renamed" + " " * 25 + "on chain")
    one = convert(OLD, 400, (622, 717), (110, 47), (38, 21))
    miss = [m for m in show(one, range(21)) if m[0] > 10]
    print(f"\nrows 11 to 18: {304 - len(miss)} of 304 characters match" + (f", all but (row, column) {miss}" if miss else ""))

    print("\nRun two, flatter cells, the logo of 2021 and Pillow's Lanczos filter")
    two = [row[3:].ljust(38) for row in convert(NEW, 266, (368, 449), (82, 18), (35, 22), Image.LANCZOS)]
    miss = show(two, range(4, 8))
    print(f"\nrows 4 to 7: {152 - len(miss)} of 152 characters match" + (f", all but (row, column) {miss}" if miss else ""))


if __name__ == "__main__":
    main()
