#!/usr/bin/env python3
"""Does the picture Zenon posted on 15 November 2021 hide anything besides the 19 rows? Run this on your own copy.

It downloads nothing. Save the picture from the post, https://twitter.com/Zenon_Network/status/1460240120309760010,
in full size (https://pbs.twimg.com/media/FEPPbXSXoAUgpN7?format=png&name=orig), then:

  pip install pillow numpy
  python3 tools/official_picture.py FEPPbXSXoAUgpN7.png

The picture is a PNG, so anything stored in the lowest bits of its colours would have survived. Text drawn by a
computer repeats exactly, so one changed bit would break a copy. The letters do come in two greens the eye can't
tell apart. They are the colours of a code editor: one for words, one for everything else. Which language the editor
was set to is a question for tools/editor_language.mjs.
"""
import hashlib
import json
import re
import struct
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from PIL import Image

DATA = json.loads((Path(__file__).resolve().parents[1] / "data" / "data.json").read_text())
ROWS = [r[6:32] for r in DATA["rows"]]                       # columns 6 to 31; the margins are blank
SHA = "fd1982c34d6f9dfde860a19326a179fbf62350d6b27fa38d91f8af12be5fdf2c"
WORD, REST = 218, 212                                        # the two greens; red and blue are 59 and 87 in both
LEFT, PITCH = 290.25, 16.164                                 # letters are 16.164 pixels apart: Consolas at 29.4 pixels
TOP = [121 + 40 * r - (r > 10) + (r == 0) for r in range(19)]  # rows are 39.9 pixels apart, rounded to whole pixels
failed = 0


def check(name, ok, detail=""):
    global failed
    failed += not ok
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail else ""))


def left(c):
    return round(LEFT + PITCH * c)


def main(path):
    raw = Path(path).read_bytes()
    check("this is the file Twitter serves", hashlib.sha256(raw).hexdigest() == SHA, hashlib.sha256(raw).hexdigest()[:16])
    kinds, p = [], 8
    while p < len(raw):
        n, kind = struct.unpack(">I4s", raw[p:p + 8])
        kinds.append(kind.decode())
        p += 12 + n
    check("no comments, no extra data, nothing after the end", set(kinds) == {"IHDR", "IDAT", "IEND"} and p == len(raw))
    a = np.asarray(Image.open(path).convert("RGBA")).astype(int)
    check("every pixel is fully opaque", (a[..., 3] == 255).all())
    a = a[..., :3]
    # The picture was cropped: one pixel column at the right edge is doubled, and the last row's tails lose a pixel.
    twin = [x for x in range(695, 710) if a[:, x].any() and (a[:, x] == a[:, x - 1]).all()]
    check("one pixel column at the right edge is doubled", len(twin) == 1, f"x = {twin}")
    a = np.delete(a, twin, axis=1)
    letters = [(r, c) for r in range(19) for c in range(26) if ROWS[r][c] != " "]
    ink = np.zeros(a.shape[:2], bool)
    for r, c in letters:
        ink[TOP[r]:TOP[r] + 32, left(c) - 1:left(c) + 18] = True
    check("everything outside the letters is pure black", (a[~ink] == 0).all(), f"{int((~ink).sum())} pixels")

    pixels = {(r, c): a[TOP[r]:TOP[r] + 31, left(c) + 1:left(c) + 16] for r, c in letters}
    solid = {k: tuple(int(v) for v in w.max((0, 1))) for k, w in pixels.items()}
    green = {k: v[1] for k, v in solid.items()}
    check("the letters come in two greens", set(solid.values()) == {(59, WORD, 87), (59, REST, 87)},
          f"{list(green.values()).count(WORD)} and {list(green.values()).count(REST)} letters")
    sign = {None: " ", WORD: "w", REST: "."}
    greens = ["".join(sign[green.get((r, c))] for c in range(26)) for r in range(19)]
    check("data.json holds the same map", greens == DATA["greens"])
    words = {(r, c) for r in range(19) for m in re.finditer(r"[A-Za-z]\w*", ROWS[r]) for c in range(*m.span())}
    check("a letter or digit inside a word gets the first green, everything else the second",
          all((green[k] == WORD) == (k in words) for k in letters), f"{len(letters)} of {len(letters)} letters")

    # The digit 1 comes in both greens. Where its shape falls on the same quarter of a pixel, the edge pixels too dark for the
    # tint show the colours from before it: green 220 against 212, less red, more blue. That fits #9CDCFE and #D4D4D4 on
    # black, which the dark theme of Visual Studio Code gives to variables and to plain text.
    ones = [k for k in letters if ROWS[k[0]][k[1]] == "1"]
    both = [(pixels[w], pixels[o]) for w in ones for o in ones if green[w] == WORD and green[o] == REST]
    both = [(w, o) for w, o in both if (w.any(2) == o.any(2)).all() and len(set(zip(o[..., 1].flat, w[..., 1].flat))) == len(set(o[..., 1].flat))]
    w, o = (np.concatenate([p[i].reshape(-1, 3) for p in both]) for i in (0, 1))
    edge = (w[:, 1] > 0) & (w[:, 1] < WORD)
    check("before the tint the words had a green of 220 against 212, less red and more blue",
          (abs(w[edge, 1] - o[edge, 1] * 220 / 212) <= 1).all() and (w[:, 0] <= o[:, 0]).all() and (w[:, 0] < o[:, 0]).any()
          and (w[:, 2] >= o[:, 2]).all() and (w[:, 2] > o[:, 2]).any(), f"{len(both)} pairs of the digit 1, {int(edge.sum())} edge pixels")

    # Same letter, same green: at most four pictures, one for each quarter of a pixel the letter can start at.
    kinds = defaultdict(list)
    for r, c in letters:
        ch, w = ROWS[r][c], a[TOP[r]:TOP[r] + 31, left(c) - 1:left(c) + 18]
        trim = 5 if ch in ";,.:" else 3                      # leave out what the neighbours spill over
        for seen in kinds[ch, green[r, c]]:
            if any((seen[0][:, trim + s:19 - trim + s] == w[:, trim:19 - trim]).all() for s in (-1, 0, 1)):
                seen[1] += 1
                break
        else:
            kinds[ch, green[r, c]].append([w, 1])
    alone = sum(n == 1 for seen in kinds.values() for _, n in seen)
    check("letters that repeat are exact copies, at one of four quarter-pixel positions",
          max(map(len, kinds.values())) <= 4, f"{len(letters) - alone} letters have a twin, {alone} have none")
    # A letter without a twin can't be compared, but its shades can: the text engine only makes certain steps.
    steps = [sorted({int(v) for k, w in pixels.items() if green[k] == g for v in np.unique(w[..., 1])}) for g in (WORD, REST)]
    gaps = [y - x for s in steps for x, y in zip(s, s[1:]) if y != WORD]   # 218 is where the tint cuts off, one above 217
    check("green rises in steps of three or more, so a changed lowest bit would stand out",
          min(gaps) >= 3, f"{len(steps[0])} and {len(steps[1])} steps")
    print("\nALL PASS: the picture is a screenshot of the 19 rows in a code editor, and nothing else" if not failed else f"\n{failed} FAILED")
    return failed


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(1 if main(sys.argv[1]) else 0)
