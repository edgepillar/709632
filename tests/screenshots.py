#!/usr/bin/env python3
"""Full-page screenshots for visual review -> tests/screenshots/*.png (git-ignored).

Look at them after any layout or copy change. Sticky columns look empty beside long content in
full-page captures; that is expected, they follow the reader when scrolling.

Usage: python3 tests/screenshots.py [width ...]      default widths: 1280 720 400, plus 1280 dark
"""
import asyncio
import sys
from pathlib import Path

from playwright.async_api import async_playwright

from browser import URL, launch, ready

OUT = Path(__file__).resolve().parent / "screenshots"


async def shot(b, width, scheme="light"):
    ctx = await b.new_context(viewport={"width": width, "height": 900}, color_scheme=scheme)
    pg = await ctx.new_page()
    await pg.goto(URL)
    await ready(pg)
    await pg.evaluate("document.fonts.ready")
    await pg.wait_for_timeout(300)
    name = f"{width}{'-dark' if scheme == 'dark' else ''}"
    await pg.screenshot(path=str(OUT / f"{name}-top.png"))
    await pg.screenshot(path=str(OUT / f"{name}-full.png"), full_page=True)
    h = await pg.evaluate("document.documentElement.scrollHeight")
    print(f"{name}: page height {h}px")
    await ctx.close()


async def main():
    OUT.mkdir(exist_ok=True)
    widths = [int(a) for a in sys.argv[1:]] or [1280, 720, 400]
    async with async_playwright() as p:
        b = await launch(p)
        for w in widths:
            await shot(b, w)
        if not sys.argv[1:]:
            await shot(b, 1280, "dark")
        await b.close()
    print(f"saved to {OUT}")


asyncio.run(main())
