#!/usr/bin/env python3
"""Try to print rows like 5 to 7 of the drawing from a logo in one flat colour.

A converter fades both edges of a straight stroke alike, so the left and the right edge of a row can't contradict each
other. In rows 5, 6 and 7 they do (docs/PUZZLE.md, "The four odd characters"). Filters that ripple or blur can bend the
rule, so this script puts it to the test: it converts both logos again and again with a random filter, crop, cell size,
brightness, contrast and borders between the letters, and counts the rows on the Z's diagonal that contradict themselves.

The drawing has three such rows in one picture, one below the other. Of a million random pictures (some five minutes) 6
have three, and none has them in neighbouring rows.

Needs Pillow (pip install pillow). Takes about half a minute for the default 100,000 pictures.
Usage: python3 tools/edge_rule.py [pictures]
"""
import functools
import random
import sys
from array import array
from bisect import bisect
from collections import Counter

from PIL import Image, ImageDraw

from draw_with_pillow import NEW, OLD, ROWS

FILTERS = {"box": Image.BOX, "bilinear": Image.BILINEAR, "hamming": Image.HAMMING, "bicubic": Image.BICUBIC, "lanczos": Image.LANCZOS}
LETTERS = " .,:;q1qz"      # the first nine steps of the stock ramp, renamed; anything darker is z as well
STEPS = {" ": (0,), ".": (1,), ",": (2,), ":": (3,), ";": (4,), "q": (5, 7), "1": (6,), "z": (8,)}  # z stands for 8 and all above
WIDE = 240                 # the logo's width in pixels, with as much black around it


def drawn(shapes):
    """A logo as ink from 0 to 1."""
    big = Image.new("L", (WIDE * 12, WIDE * 16))
    for shape, ink in zip(shapes, (255, 0)):
        ImageDraw.Draw(big).polygon([((x / 50 + 1) * WIDE * 4, (y / 50 + 1) * WIDE * 4) for x, y in shape], fill=ink)
    return big.resize((WIDE * 3, WIDE * 4), Image.BOX).convert("F").point(lambda v: v * (1 / 255) + 0)


def edges(row):
    """Both edges of a row that holds one stroke, read inwards up to the first z."""
    text = row.strip()
    if " " in text or "z" not in text or row[0] + row[-1] != "  ":
        return None
    return tuple((" " + s)[:s.index("z") + 2] for s in (text, text[::-1]))


@functools.lru_cache(None)
def clash(a, b):
    """True if no shift between a and b makes them samples of one fade that never falls."""
    for shift in range(-len(b), len(a) + 1):
        step = 0
        for _, ch in sorted([(i, ch) for i, ch in enumerate(a)] + [(j + shift - 0.5, ch) for j, ch in enumerate(b)]):
            step = next((s for s in STEPS[ch] if s >= step), None)
            if step is None:
                break
        else:
            return False
    return True


def convert(logo, rng):
    """One random conversion. Returns the filter's name and the rows that lie wholly between the Z's two bars."""
    name = rng.choice(list(FILTERS))
    if rng.random() < 0.5:                      # cells like those of rows 4 to 7
        w = rng.gauss(1.943, 0.03)
        h = w * rng.gauss(1.928, 0.03)
    else:                                       # any cells
        w = rng.uniform(1.6, 2.4)
        h = w * rng.uniform(1.5, 2.1)
    x, y = -rng.uniform(6, 12), -rng.uniform(0, 8)
    box = [(v / 50 + 1) * WIDE for v in (x, y, x + 38 * w, y + 9 * h)]
    ink = array("f", logo.resize((38, 9), FILTERS[name], box=box).tobytes())
    solid, bend = rng.uniform(7.5, 9), rng.choice((1, 1, 1 / 2.2, 2.2, rng.uniform(0.5, 2)))
    borders = [k + 0.5 for k in range(8)] if rng.random() < 0.6 else sorted(rng.uniform(0.2, 7.3) for _ in range(7)) + [7.5]
    return name, ["".join(LETTERS[bisect(borders, max(0, v) ** bend * solid)] for v in ink[r * 38:r * 38 + 38])
                  for r in range(9) if y + r * h >= 9.9 and y + (r + 1) * h <= 29.8]


def main():
    n, rng, logos = int(sys.argv[1]) if len(sys.argv) > 1 else 100_000, random.Random(709632), [drawn(OLD), drawn(NEW)]
    count, most, close = Counter(), Counter(), 0
    for _ in range(n):
        name, rows = convert(rng.choice(logos), rng)
        pairs = [edges(row) for row in rows]
        broken = [bool(e) and clash(*e) for e in pairs]
        count[name, "rows"] += sum(map(bool, pairs))
        count[name, "broken"] += sum(broken)
        most[sum(broken)] += 1
        close += any(map(all, zip(broken, broken[1:], broken[2:])))
    for name in FILTERS:
        print(f"{name:9} {count[name, 'broken']:>6,} of {count[name, 'rows']:>7,} rows contradict themselves ({count[name, 'broken'] / max(1, count[name, 'rows']):.1%})")
    print(f"{n:,} pictures: " + ", ".join(f"{most[k]:,} with {k or 'no'} such row{'s' * (k != 1)}" for k in sorted(most))
          + f"; {close:,} with three in neighbouring rows")
    print("the drawing: " + ", ".join(f"row {r} {'contradicts itself' if clash(*edges(ROWS[r])) else 'is fine'}" for r in range(4, 8)))


if __name__ == "__main__":
    main()
