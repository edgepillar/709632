#!/usr/bin/env python3
"""End-to-end check of public/index.html in headless Chromium. Exits non-zero on any failure.

Run after every change:  python3 scripts/build.py && python3 tests/test_site.py
"""
import asyncio
import re
import struct
import sys

from playwright.async_api import async_playwright

from browser import IGNORED_CONSOLE, PAGE, URL, launch, ready

TARGET = "z1qrn3jeapt848zxg3akf2ewhrxxwsa945sj798s"
results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail and not ok else ""))


async def main():
    if not PAGE.exists():
        sys.exit("public/index.html is missing. Run: python3 scripts/build.py")
    async with async_playwright() as p:
        b = await launch(p)
        pg = await b.new_page(viewport={"width": 1280, "height": 800})
        errors = []
        pg.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
        pg.on("console", lambda m: errors.append(f"console {m.type}: {m.text}")
              if m.type == "error" and not any(s in m.text for s in IGNORED_CONSOLE) else None)
        await pg.goto(URL)
        await ready(pg)

        # Dig: in-page verification of the 19 row transactions
        log = await pg.eval_on_selector_all("#vLog li", "els => els.map(e => e.textContent)")
        checks = [l for l in log if l.startswith(("✓", "✗"))]
        check("verification log has 9 passing checks", len(checks) == 9 and all(l.startswith("✓") for l in checks), " | ".join(checks))
        for needle in ("19/19", "bc1qrnldpdlq9dsfy946m4vqa5mrec8qhdrx363end", "869020c3e598955b", "96534d9faf3b6260"):
            check(f"verification log mentions {needle}", any(needle in l for l in log))

        # Lock: wrong key, near miss, right key
        res = await pg.text_content("#res")
        check("default key 'bitcoin' is rejected", "Tag mismatch" in res, res[-60:])
        await pg.fill("#key", "taproot"); await pg.wait_for_timeout(500)
        check("'taproot' shows the near-miss note", await pg.is_visible("#near"))
        await pg.fill("#key", "Taproot"); await pg.wait_for_timeout(700)
        pt = (await pg.text_content("#res .pt")) or ""
        check("'Taproot' opens the envelope", pt == "wall nation drive smoke", pt)

        # Treasure: words, checksum, derivation
        words = [await pg.input_value(f"#w{i}") for i in (9, 10, 11, 12)]
        check("solved words fill boxes 9-12", words == ["wall", "nation", "drive", "smoke"], str(words))
        cs = await pg.text_content("#cs")
        check("checksum is 0110 and valid", "0110, expected 0110" in cs and "Valid" in cs, cs)
        await pg.click("#deriveBtn")
        await pg.wait_for_function("document.querySelector('#match').textContent.includes('atch')", timeout=30000)
        addr = await pg.text_content("#addr")
        check("derived address equals the published address", addr == TARGET, addr)
        pipe = await pg.eval_on_selector_all("#pipe code", "els => els.map(e => e.textContent)")
        check("Ed25519 key agrees with WebCrypto (or WebCrypto absent)",
              "matches WebCrypto" in pipe[2] or "no WebCrypto Ed25519" in pipe[2], pipe[2])

        # Treasure: the words of the museum's EXIT = 639 entry pass the checksum but miss the address
        async def derive(four, verdict):
            for i, w in zip((9, 10, 11, 12), four.split()):
                await pg.fill(f"#w{i}", w)
            await pg.click("#deriveBtn")
            await pg.wait_for_function("v => document.querySelector('#match').textContent.startsWith(v)"
                                       " && !document.querySelector('#deriveBtn').disabled", arg=verdict, timeout=30000)
            return await pg.text_content("#cs"), await pg.text_content("#addr")
        cs, addr = await derive("draft edit enter exit", "No match")
        check("'draft edit enter exit' passes the checksum", "Valid" in cs, cs)
        check("'draft edit enter exit' misses the prize address", addr == "z1qqwlqfx4lqtgkrfaq2ezszw7r3dqhn0e6hg4m4", addr)
        cs, addr = await derive("wall nation drive smoke", "Match")
        check("the solved words match again", addr == TARGET, addr)

        # Rabbit hole: lens readouts
        expect = {"rooms": "149, 148, 33, 22", "t30": "11-cell roof", "qzzq": "149, 148, 55",
                  "par": "1001", "q1": "0x8221175310", "fields": "Verified"}
        for lens, needle in expect.items():
            await pg.click(f".lens button[data-l={lens}]"); await pg.wait_for_timeout(80)
            txt = await pg.text_content("#lRead")
            check(f"lens '{lens}' shows {needle}", needle in txt, txt[:120])
        art = await pg.text_content("#artx")
        check("leftovers give 'razor nature' and the ART shift", "razor nature" in art and "try make custom scale" in art, art[:160])

        exit_row = [t for t in await pg.eval_on_selector_all("#museum li", "els => els.map(e => e.innerText)") if "EXIT" in t]
        check("museum rejects EXIT = 639", len(exit_row) == 1 and exit_row[0].rstrip().endswith("Rejected")
              and "wall, nation, drive and smoke" in exit_row[0], str(exit_row))

        # Apophenia meter: rough rates over 2,000 universes (random, so wide bands)
        bands = {"sel": (30, 47), "cnt": (20, 35), "mean": (48, 64), "res": (100, 100), "word": (0, 6)}
        for pre, (lo, hi) in bands.items():
            await pg.check(f"input[name=pre][value={pre}]")
            await pg.click("#runBtn")
            await pg.wait_for_function("!document.querySelector('#runBtn').disabled", timeout=60000)
            pct = await pg.text_content("#pct")
            val = float(re.sub(r"[^0-9.]", "", pct) or -1)
            check(f"meter '{pre}' rate {pct} within {lo}-{hi}%", lo <= val <= hi)

        # Lock: find register and envelope
        await pg.click("#showAll"); await pg.click("#mergeBtn")
        check("all four strings found", (await pg.text_content("#kCount")).startswith("4/4 found"))
        check("envelope diagram appears after joining B and C", await pg.is_visible("#envOut"))

        # Workshop: engrave and decrypt
        await pg.fill("#aTry", "Engraved"); await pg.click("#aDec"); await pg.wait_for_timeout(300)
        out = await pg.text_content("#aOut")
        check("workshop decrypts with the right key", "Tag verified" in out and "meet me at the bazaar" in out, out)
        await pg.fill("#aTry", "engraved"); await pg.click("#aDec"); await pg.wait_for_timeout(300)
        check("workshop rejects the wrong key", "Tag mismatch" in await pg.text_content("#aOut"))

        # Dig: row order toggle
        await pg.click("#oV"); await pg.wait_for_timeout(1000)
        first = await pg.eval_on_selector_all("#tray li", "els => els.slice(0,3).map(e => e.textContent.trim().slice(0,2))")
        check("funding output order starts 00, 01, 02", first == ["00", "01", "02"], str(first))

        # Layout: no horizontal overflow
        for w in (1280, 720, 400):
            await pg.set_viewport_size({"width": w, "height": 900}); await pg.wait_for_timeout(250)
            sw, cw = await pg.evaluate("[document.documentElement.scrollWidth, document.documentElement.clientWidth]")
            check(f"no horizontal overflow at {w}px", sw <= cw, f"{sw} > {cw}")

        # Head and footer: icons, link preview, launch copy
        links = await pg.eval_on_selector_all("link[rel~=icon], link[rel=apple-touch-icon]",
                                              "els => els.map(e => e.getAttribute('href'))")
        check("icon files exist", len(links) == 3 and all((PAGE.parent / h).is_file() for h in links), str(links))
        og = await pg.get_attribute("meta[property='og:image']", "content")
        check("og:image points at https://709632.com/og.png", og == "https://709632.com/og.png", og)
        png = (PAGE.parent / "og.png").read_bytes() if (PAGE.parent / "og.png").is_file() else b""
        size = struct.unpack(">II", png[16:24]) if png[:8] == b"\x89PNG\r\n\x1a\n" else None
        check("og.png is a 1200 x 630 PNG", size == (1200, 630), str(size))
        foot = await pg.inner_text("footer")
        check("footer says it is an independent community project",
              "independent community project, not an official Zenon Network site" in foot)
        repo = await pg.eval_on_selector_all("footer a[href='https://github.com/edgepillar/709632']", "els => els.length")
        check("footer links to the GitHub repo", repo == 1, str(repo))
        rest = await pg.evaluate("(() => { const b = document.body.cloneNode(true);"
                                 " b.querySelectorAll('script,style,#museum').forEach(e => e.remove()); return b.textContent })()")
        check("'draft' appears only in the museum", "draft" not in rest.lower())
        clues = [t for t in await pg.eval_on_selector_all("#timeline li", "els => els.map(e => e.innerText)") if "Quantum" in t]
        check("timeline dates the clue posts 14, 15 and 17 November 2021", len(clues) == 1 and clues[0].startswith("14–17 November 2021")
              and all(d in clues[0] for d in ("(14 November)", "(15 November)", "(17 November)")), str(clues))

        check("no script errors", not errors, "; ".join(errors[:5]))
        await b.close()

    failed = [r for r in results if not r[1]]
    print(f"\n{len(results) - len(failed)}/{len(results)} passed" + ("" if failed else "  ALL PASS"))
    sys.exit(1 if failed else 0)


asyncio.run(main())
