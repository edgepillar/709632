#!/usr/bin/env python3
"""Does a real picture of the emblem print the lower half of the drawing without a miss? Yes: the last frame of the
animation on Zenon's old homepage, as a web archive kept it on 12 October 2021, a month before the puzzle.

It downloads nothing. Save the archived page, then run this on your own copy:

  curl -L -o homepage.html https://arquivo.pt/wayback/20211012130830id_/https://zenon.network/legacy/
  pip install pillow numpy
  python3 tools/homepage_frame.py homepage.html

Nothing is redrawn or recoloured. Each character gets the average of its cell, pixels cut by an edge counted by their
share, in the usual grey, and then the nearest of the ramp's 14 steps. Only the grid was fitted: where it starts and how
large its cells are. An outside reader found this placement (issue 2 of this repository).
"""
import base64
import hashlib
import io
import json
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROWS = json.loads((Path(__file__).resolve().parents[1] / "data" / "data.json").read_text(encoding="utf-8"))["rows"]
FRAME = "a7ff5638278ed02d06469f151002d9192cef16cc20ce1bfa6f6d6bd5226f2385"
GRID = (666.324, 15.507, 123.1233, 32.4513)  # left edge of column 0 and width of a cell, top edge of row 0 and height, in pixels
LOWER = [(r, c) for r in (9, *range(11, 19)) for c in range(38)] + [(8, 6), (8, 31)]  # the rest was typed over or filled in
failed = []


def check(name, ok, detail=""):
    print(("ok    " if ok else "FAIL  ") + name + (f"  [{detail}]" if detail else ""))
    failed.extend([] if ok else [name])


def shares(edges, size):
    """How much of each pixel lies between two neighbouring edges."""
    k = np.arange(size)
    return np.array([np.clip(np.minimum(b, k + 1) - np.maximum(a, k), 0, None) for a, b in zip(edges[:-1], edges[1:])])


def steps(grey, grid):
    x, w, y, h = grid
    down, across = shares(y + h * np.arange(20), grey.shape[0]), shares(x + w * np.arange(39), grey.shape[1])
    return 14 * (down @ grey @ across.T) / (w * h) / 255


def letters(step):
    """The ramp is " .,:;i1tfLCG08@". The author made i and t a q, and f and everything darker a z."""
    return np.array(list(" .,:;q1qz" + "z" * 6))[np.floor(step + .5).astype(int)]


def main(path):
    page = Path(path).read_text(encoding="utf-8", errors="replace")
    found = re.search(r'"id":"image_31"[^}]*?"p":"data:image/png;base64,([^"]+)"', page)
    if not found:
        sys.exit("This page doesn't hold the animation. Save the address above with curl, not with a browser.")
    raw = base64.b64decode(found[1])
    check("this is the animation's last frame, as archived", hashlib.sha256(raw).hexdigest() == FRAME)
    a = np.asarray(Image.open(io.BytesIO(raw)).convert("RGBA")).astype(float)
    grey = np.floor(a[..., :3] * a[..., 3:] / 255 + .5) @ [.299, .587, .114]  # on black
    step = steps(grey, GRID)
    made = letters(step)
    for r in range(8, 19):
        print("      " + "".join(made[r]))
    hits = sum(made[r, c] == ROWS[r][c] for r, c in LOWER)
    check("rows 11 to 18, row 9 and both edges of row 8 come out as on the chain", hits == 344, f"{hits} of 344")
    check("the close call at (17, 20) falls on the side of q", 5.499 < step[17, 20] < 5.5, f"step {step[17, 20]:.4f}, 1 starts at 5.5")
    # It is a hair's breadth: each of the grid's four outer edges, moved by chance, by a fiftieth of a pixel at most
    def full(grid):
        made = letters(steps(grey, grid))
        return all(made[r, c] == ROWS[r][c] for r, c in LOWER)
    x, w, y, h = GRID
    rng = np.random.default_rng(709632)
    near = sum(full((x + a, w + (b - a) / 38, y + c, h + (d - c) / 19)) for a, b, c, d in rng.uniform(-.02, .02, (300, 4)))
    check("few grids next to it do the same", 0 < near < 60, f"{near} of 300")
    low = letters(steps(grey, (x, w, y, h - .0002)))
    check("cells lower by 0.0002 pixels print a 1 at (17, 20) again", low[17, 20] == "1")
    upper = sum(made[r, c] == ROWS[r][c] for r in range(4, 8) for c in range(38))
    check("rows 4 to 7 need a run of their own", upper < 120, f"{upper} of 152 with this grid")
    print("\nALL PASS" if not failed else f"\n{len(failed)} FAILED")
    sys.exit(bool(failed))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
