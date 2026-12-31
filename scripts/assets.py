#!/usr/bin/env python3
"""Render the site's icons and social preview image into public/.

Writes favicon.svg, favicon.ico (16, 32, 48 px), apple-touch-icon.png (180 px) and og.png
(1200 x 630, the link preview). Rerun it when the title, the colours or the drawing change.
Needs Playwright with Chromium (see requirements-dev.txt).

Usage: python3 scripts/assets.py
"""
import asyncio
import base64
import html
import json
import struct
import sys
from pathlib import Path

from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "public"
sys.path.insert(0, str(ROOT / "tests"))
from browser import launch  # noqa: E402

OR, GREEN, FOUND = "#f7931a", "#3bda57", "#d2ffdb"
BG, INK, MUTE, EDGE = "#08090a", "#dfe6e0", "#8c978e", "#17301f"
FIELDS = [("A", 0, 7, 31), ("B", 1, 7, 31), ("C", 2, 7, 15), ("E", 8, 7, 31)]
FONTS = "".join(f"@font-face{{font-family:{name};font-weight:400 900;font-stretch:100% 115%;src:url(data:font/woff2;base64,"
                f"{base64.b64encode((OUT / 'fonts' / f'{name.lower()}.woff2').read_bytes()).decode()})}}" for name in ("Archivo", "Inconsolata"))


def icon_svg(rounded=True):
    """The black stele with its green edge, three rows of glyphs, one found string with its tag."""
    rx = 14 if rounded else 0
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
<rect width="64" height="64" rx="{rx}" fill="#000"/>
<rect x="7" y="7" width="50" height="50" rx="5" fill="none" stroke="#2c6b3e" stroke-width="2"/>
<rect x="15" y="17" width="23" height="6" rx="1" fill="{FOUND}"/>
<rect x="41" y="16" width="8" height="8" rx="1" fill="{OR}"/>
<rect x="15" y="29" width="34" height="6" rx="1" fill="{GREEN}"/>
<rect x="15" y="41" width="20" height="6" rx="1" fill="{GREEN}"/>
</svg>
"""


def og_html(rows, raw):
    # Every row has 6 blank columns on each side; the preview drops them so the drawing can be larger.
    lo, hi = 6, 32
    assert all(not r[:lo].strip() and not r[hi:].strip() for r in rows), "margins changed; adjust lo/hi"

    def row(r, text):
        f = next((x for x in FIELDS if x[1] == r), None)
        cells = "".join(f'<span class="{"fd" if f and f[2] <= c < f[3] else ""}">{html.escape(text[c])}</span>'
                        for c in range(lo, hi))
        tag = f'<b class="tag">{f[0]}</b>' if f else ""
        return f'<div class="r">{cells}{tag}</div>'
    stele = "".join(row(r, t) for r, t in enumerate(rows))
    # The background is the page's byte wall: the 19 row transactions' raw hex, very dim.
    wall = "".join(raw)
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<style>
{FONTS}
*{{box-sizing:border-box;margin:0}}
body{{position:relative;overflow:hidden;width:1200px;height:630px;background:{BG};color:{INK};font-family:Archivo,sans-serif;
  display:grid;grid-template-columns:minmax(0,1fr) auto;gap:56px;align-items:center;padding:0 64px}}
.wall{{position:absolute;inset:0;padding:10px 12px;font:13px/1.5 Inconsolata,monospace;color:rgba(59,218,87,.085);
  word-break:break-all;overflow:hidden;-webkit-mask-image:linear-gradient(#000 30%,transparent);mask-image:linear-gradient(#000 30%,transparent)}}
.copy,.stele{{position:relative}}
h1{{font-family:Inconsolata,monospace;font-stretch:112%;font-weight:800;font-size:56px;line-height:1.06;letter-spacing:-.01em;text-wrap:balance}}
h1::after{{content:"";display:inline-block;width:.46em;height:.84em;margin-left:.16em;vertical-align:-.06em;background:{GREEN};box-shadow:0 0 16px rgba(59,218,87,.32)}}
p{{font-size:24px;line-height:1.42;margin-top:26px;max-width:23em;color:#c4ccc6;text-wrap:pretty}}
.url{{display:flex;align-items:center;gap:.5em;margin-top:34px;font:800 26px Inconsolata,monospace;font-stretch:115%;letter-spacing:.04em;color:{INK}}}
.url::before{{content:"";width:.5em;height:.5em;background:{GREEN};box-shadow:0 0 10px rgba(59,218,87,.32)}}
.stele{{background:#000;color:{GREEN};border-radius:4px;padding:28px 26px 28px 30px;box-shadow:0 0 0 1px {EDGE},0 0 44px rgba(59,218,87,.06);
  font:20px/1.3 Inconsolata,monospace;white-space:pre;text-shadow:0 0 7px rgba(59,218,87,.42)}}
.stele::after{{content:"";position:absolute;inset:0;border-radius:inherit;background:repeating-linear-gradient(to bottom,transparent 0 2px,rgba(0,0,0,.22) 2px 3px)}}
.r{{display:flex;align-items:center;height:1.3em}}.r span{{display:inline-block;width:1ch;text-align:center}}
.fd{{color:{FOUND}}}
.tag{{margin-left:1ch;background:{OR};color:#000;font-weight:700;width:1.6em;text-align:center;border-radius:2px;text-shadow:none}}
</style></head><body>
<div class="wall">{wall}</div>
<div class="copy"><h1>A treasure map engraved into Bitcoin's Taproot block</h1>
<p>Re-solve the block 709,632 puzzle in your own browser, with real cryptography and the chain's own data.</p>
<div class="url">709632.com</div></div>
<div class="stele">{stele}</div>
</body></html>"""


def ico(pngs):
    """An .ico file that holds PNG images, as every current browser accepts."""
    head = struct.pack("<HHH", 0, 1, len(pngs))
    offset, entries, data = 6 + 16 * len(pngs), b"", b""
    for size, png in pngs:
        entries += struct.pack("<BBBBHHII", size % 256, size % 256, 0, 0, 1, 32, len(png), offset + len(data))
        data += png
    return head + entries + data


async def render_icon(pg, svg, size):
    await pg.set_viewport_size({"width": size, "height": size})
    await pg.set_content(f'<body style="margin:0;background:transparent">'
                         f'<div style="width:{size}px;height:{size}px">{svg.replace("<svg ", f"<svg width={size} height={size} ", 1)}</div></body>')
    return await pg.screenshot(clip={"x": 0, "y": 0, "width": size, "height": size}, omit_background=True)


async def main():
    data = json.loads((ROOT / "data" / "data.json").read_text(encoding="utf-8"))
    svg = icon_svg()
    (OUT / "favicon.svg").write_text(svg, encoding="utf-8")
    async with async_playwright() as p:
        b = await launch(p)
        pg = await b.new_page()
        (OUT / "favicon.ico").write_bytes(ico([(s, await render_icon(pg, svg, s)) for s in (16, 32, 48)]))
        (OUT / "apple-touch-icon.png").write_bytes(await render_icon(pg, icon_svg(rounded=False), 180))
        await pg.set_viewport_size({"width": 1200, "height": 630})
        await pg.set_content(og_html(data["rows"], data["raw"]), wait_until="networkidle")
        await pg.evaluate("document.fonts.ready")
        if not await pg.evaluate("document.fonts.check('24px Archivo') && document.fonts.check('800 56px Inconsolata')"):
            sys.exit("Fonts didn't load; og.png would use fallbacks. Check public/fonts.")
        await pg.screenshot(path=str(OUT / "og.png"), clip={"x": 0, "y": 0, "width": 1200, "height": 630})
        await b.close()
    for name in ("favicon.svg", "favicon.ico", "apple-touch-icon.png", "og.png"):
        print(f"wrote public/{name}: {(OUT / name).stat().st_size} bytes")


asyncio.run(main())
