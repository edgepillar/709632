#!/usr/bin/env python3
"""Fit the image-to-text converter to the drawing from scratch, and test whether the fit means anything.

Four numbers are free: where the ZN emblem sits under the grid (x, y) and how wide and tall a cell is.
The outline, the ramp and the rounding are fixed (see docs/PUZZLE.md, "Where the drawing comes from").
Every fit starts blind: thousands of random placements from the wide ranges in BOX, then the best few are refined.

  1. Fit rows 11 to 18.
  2. Hold-out: fit every other row and predict the rows in between.
  3. Shuffle: deal the q's and 1's of those rows out at random and fit again.

Plain Python, no packages. Takes about three minutes with the default 20 shuffles.
Usage: python3 tools/converter_fit.py [shuffles]
"""
import json
import math
import random
import sys
from pathlib import Path

ROWS = json.loads((Path(__file__).resolve().parents[1] / "data" / "data.json").read_text(encoding="utf-8"))["rows"]
STEPS = " .,:;q1qz"        # the stock ramp " .,:;i1tf" with its letters renamed
LINES = 24                 # scan lines per row of cells
# A placement is measured at column 19 and row 15, the middle of the fitted rows: x there, cell width, y there, cell height.
BOX, SPREAD = ((10.0, 40.0), (1.6, 2.6), (44.0, 72.0), (3.2, 5.4)), (0.5, 0.03, 0.7, 0.12)


def inked(y):
    """Inked x-ranges of the emblem at height y, on its 50 x 80 grid."""
    if 0 <= y < 10 or 30 <= y < 40:
        return ((0, 50),)
    if 10 <= y < 30:
        return ((32 - 1.6 * (y - 10), 50 - 1.6 * (y - 10)),)
    if 40 <= y < 80:
        left = 10 if y < 53.75 else 10 + (y - 53.75) * 8 / 7
        right = min(10 + (y - 40) * 8 / 7, 40)
        return ((0, 10), (left, right), (40, 50)) if y < 66.25 else ((0, 10), (left, 50))
    return ()


def convert(place, r):
    w, h = place[1], place[3]
    x0, y0 = place[0] - 19 * w, place[2] - 15 * h
    part, full = [0.0] * 40, [0] * 40
    for k in range(LINES):
        for a, b in inked(y0 + (r + (k + 0.5) / LINES) * h):
            a, b = min(38, max(0, (a - x0) / w)), min(38, max(0, (b - x0) / w))
            i, j = int(a), int(b)
            part[i] += i + 1 - a
            part[j] -= j + 1 - b
            full[i + 1] += 1
            full[j + 1] -= 1
    out, run = [], 0
    for c in range(38):
        run += full[c]
        out.append(STEPS[int(8 * (part[c] + run) / LINES + 0.5)])
    return "".join(out)


def score(place, rows, target):
    return sum(sum(map(str.__eq__, convert(place, r), target[r])) for r in rows)


def fit(rows, target, rng, tries=4000, keep=12, steps=1200):
    tried = []
    for _ in range(tries):
        p = [rng.uniform(lo, hi) for lo, hi in BOX]
        tried.append((score(p, rows, target), p))
    best, where = -1, None
    for have, p in sorted(tried, key=lambda x: -x[0])[:keep]:
        for t in range(steps):
            size = 0.02 + 3 * math.exp(-t / (steps / 7))
            q = [v + rng.gauss(0, s) * size * (rng.random() < 0.6) for v, s in zip(p, SPREAD)]
            got = score(q, rows, target)
            if got >= have:
                p, have = q, got
        if have > best:
            best, where = have, p
    return best, where


def main():
    rng, low = random.Random(709632), list(range(11, 19))
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    best, place = fit(low, ROWS, rng)
    print(f"1. rows 11 to 18: {best} of 304 characters. x {place[0] - 19 * place[1]:.3f}, cell width {place[1]:.4f}, y {place[2] - 15 * place[3]:.3f}, cell height {place[3]:.4f}")
    print(f"   row 9 follows: {convert(place, 9) == ROWS[9]}; edges of row 8: {convert(place, 8)[6]} {convert(place, 8)[31]} (drawing: , .)")
    for name, tuned, unseen in (("odd", low[::2], low[1::2]), ("even", low[1::2], low[::2])):
        got, where = fit(tuned, ROWS, rng)
        print(f"2. tuned on the {name} rows ({got} of 152), the other four rows come out at {score(where, unseen, ROWS)} of 152")
    spots = [(r, c) for r in low for c in range(38) if ROWS[r][c] in "q1"]
    tops = []
    for _ in range(n):
        dealt = [ROWS[r][c] for r, c in spots]
        rng.shuffle(dealt)
        target = [list(r) for r in ROWS]
        for (r, c), ch in zip(spots, dealt):
            target[r][c] = ch
        tops.append(fit(low, target, rng, tries=2500, keep=5, steps=700)[0])
    if tops:
        print(f"3. q and 1 shuffled among their {len(spots)} places, {n} times: best {max(tops)}, average {sum(tops) / n:.1f} of 304")


if __name__ == "__main__":
    main()
