#!/usr/bin/env python3
"""Prints both halves of the drawing with a public program, image2ascii, from one picture of the emblem.

Needs Go and Pillow:

  pip install pillow
  python3 tools/draw_with_image2ascii.py

The program adds up red, green and blue and picks the nearest step of its own ramp. The 2019 logo's green, (0, 247, 33),
is too dark for that. On many Macs a screenshot of it holds other numbers, (113, 243, 80), because the display counts
colours in a wider space, and those fit. So this draws the emblem in that green, cuts it twice and lets the program do the rest.
The four characters that are missed in rows 4 to 7 are the four odd ones. It shows a way to make the drawing, not that it
was made this way.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

ROWS = json.loads((Path(__file__).resolve().parents[1] / "data" / "data.json").read_text())["rows"]
PROGRAM = ["go", "run", "github.com/qeesung/image2ascii@v1.0.1"]
GREEN = (113, 243, 80)
EMBLEM = [(0, 0), (50, 0), (50, 10), (18, 30), (50, 30), (50, 80), (40, 80), (10, 53.75), (10, 80), (0, 80), (0, 30), (32, 10), (0, 10)]
GAP = [(10, 40), (40, 40), (40, 66.25)]
RUNS = [  # name, rows, where to cut (left, top, width, height) at 10 pixels to a unit with 20 units of black around, lines
    ("rows 11 to 18, 9 and the ends of 8", [(r, c) for r in (*range(11, 19), 9) for c in range(38)] + [(8, 6), (8, 31)], (62, 145, 778, 807), 19),
    ("rows 4 to 7", [(r, c) for r in range(4, 8) for c in range(38)], (125, 166, 740, 518), 14),
]


def emblem():
    fine = Image.new("RGB", (900 * 8, 1200 * 8))
    draw = ImageDraw.Draw(fine)
    for shape, colour in ((EMBLEM, GREEN), (GAP, (0, 0, 0))):
        draw.polygon([((20 + x) * 80, (20 + y) * 80) for x, y in shape], fill=colour)
    return fine.resize((900, 1200), Image.BOX)


def rename(line):
    return "".join("q" if ch in "it" else "z" if ch.isalpha() or ch in "08@" else ch for ch in line)


def main():
    picture = emblem()
    with tempfile.TemporaryDirectory() as folder:
        for name, cells, (left, top, width, height), lines in RUNS:
            cut = Path(folder) / "cut.png"
            picture.crop((left, top, left + width, top + height)).save(cut)
            try:
                raw = subprocess.run([*PROGRAM, "-f", str(cut), "-w", "38", "-g", str(lines), "-c=false"],
                                     capture_output=True, text=True, check=True).stdout.split("\n")
            except (OSError, subprocess.CalledProcessError) as error:
                sys.exit(f"image2ascii didn't run: {getattr(error, 'stderr', None) or error}")
            missed = [(r, c) for r, c in cells if rename(raw[r])[c] != ROWS[r][c]]
            print(f"{name}: {len(cells) - len(missed)} of {len(cells)} characters; missed {missed}\n")
            print("row  the program's own letters" + " " * 16 + "renamed" + " " * 34 + "on chain")
            for r in sorted({r for r, _ in cells}):
                print(f"{r:>3}  {raw[r][:38]:38}  {rename(raw[r])[:38]:38}   {ROWS[r]}".rstrip())
            print()


if __name__ == "__main__":
    main()
