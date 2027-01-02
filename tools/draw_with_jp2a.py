#!/usr/bin/env python3
"""Prints the lower half of the drawing without a miss with jp2a, a public program from 2006, out of a real picture.

jp2a has a ramp of its own, but with --chars it takes any characters. It averages whole cells in the usual grey and picks
the nearest step. Nothing else has to be set: 78 columns and a dark background are its defaults, and it works out the number
of rows by itself. That gives the drawing's cells, which are 2.08 times as tall as wide.

The picture is the last frame of the animation on Zenon's old homepage, as a web archive kept it on 12 October 2021. Save the
page as tools/homepage_frame.py says. jp2a reads PNG files since version 1.1.0 of October 2020, the current one when the puzzle
appeared; "brew install jp2a" and "apt install jp2a" have it. Then:

  pip install pillow numpy
  python3 tools/draw_with_jp2a.py homepage.html            # or: ... homepage.html /path/to/jp2a

It shows a way to make the lower half, not that it was made this way. Rows 4 to 7 need flatter cells than jp2a makes by
itself, and then it misses the same four characters as every other converter.
"""
import base64
import hashlib
import io
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

from homepage_frame import FRAME, LOWER, ROWS

CUT = (278, 107, 1490, 853)  # of the frame's 1920 x 1080 pixels: one of more than 1,600 cuts that do it
COLUMNS = 78                 # jp2a's default
CHARACTERS = " .,:;i1tfLCG08@"
LEFT, TOP = 25, -1  # the drawing's column 0 is the output's column 25, and the output's row 0 would be the drawing's row -1


def main(page, program="jp2a"):
    found = re.search(r'"id":"image_31"[^}]*?"p":"data:image/png;base64,([^"]+)"', Path(page).read_text(encoding="utf-8", errors="replace"))
    if not found:
        sys.exit("This page doesn't hold the animation. Save it with curl, as tools/homepage_frame.py says, not with a browser.")
    raw = base64.b64decode(found[1])
    if hashlib.sha256(raw).hexdigest() != FRAME:
        sys.exit("This isn't the animation's last frame, as archived.")
    frame = Image.open(io.BytesIO(raw)).convert("RGBA")
    black = Image.new("RGBA", frame.size, (0, 0, 0, 255))
    black.alpha_composite(frame)
    with tempfile.TemporaryDirectory() as folder:
        cut = Path(folder) / "emblem.png"
        black.convert("RGB").crop(CUT).save(cut)
        try:
            print(subprocess.run([program, "--version"], capture_output=True, text=True).stderr.strip().split("\n")[0] or program)
            out = subprocess.run([program, f"--chars={CHARACTERS}", str(cut)],
                                 capture_output=True, text=True, check=True).stdout.split("\n")
        except FileNotFoundError:
            sys.exit(f"{program} isn't installed.")
    out = [line.ljust(COLUMNS) for line in out if line]
    # the author made i and t a q, and f and everything darker a z
    made = {r: re.sub("[it]", "q", re.sub("[fLCG08@]", "z", out[r - TOP][LEFT:LEFT + 38])) for r in range(8, 19)}
    for r, line in made.items():
        print("   " + line)
    hits = sum(made[r][c] == ROWS[r][c] for r, c in LOWER)
    print(f"\n{len(out)} rows, as many as jp2a wanted. Rows 11 to 18, row 9 and both edges of row 8: {hits} of {len(LOWER)} characters as on the chain.")
    sys.exit(hits != len(LOWER))


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    main(*sys.argv[1:])
