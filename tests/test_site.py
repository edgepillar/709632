#!/usr/bin/env python3
"""End-to-end check of public/ in a headless browser. Exits non-zero on any failure.

Run after every change:  python3 scripts/build.py && python3 tests/test_site.py
Other browsers:          BROWSER=firefox (or webkit) python3 tests/test_site.py
A deployed copy:         SITE_URL=https://709632.com/ python3 tests/test_site.py
"""
import asyncio
import base64
import hashlib
import json
import os
import re
import struct
import sys
import tempfile
from pathlib import Path

from playwright.async_api import async_playwright

from browser import PAGE, ROOT, URL, ask, launch, ready, until

NODES = ("https://my.hc1node.com:35997/", "https://node.zenonhub.io:35997/")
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
        # Without motion the page jumps to an answer. On a busy machine a smooth scroll can freeze halfway, and then nothing can be clicked
        pg = await b.new_page(viewport={"width": 1280, "height": 800}, reduced_motion="reduce")
        errors, asked = [], []
        pg.on("pageerror", lambda e: errors.append(f"pageerror: {e}, after '{results[-1][0] if results else 'the start'}'"))
        pg.on("console", lambda m: errors.append(f"console {m.type}: {m.text}") if m.type == "error" else None)
        pg.on("request", lambda r: asked.append(r.url))
        await pg.add_init_script("window.refused = []; addEventListener('securitypolicyviolation', e => refused.push(e.effectiveDirective));"
                                 " window.told = () => [...new Set([...document.querySelectorAll('[aria-live]')].map(e => e.getAttribute('aria-live')))].join();"
                                 " document.addEventListener('DOMContentLoaded', () => window.early = told())")
        await pg.goto(URL)
        # WebKit draws no frames while the screen is off, and Playwright waits for frames before a click.
        # The screen can go off in the middle of a run, so ask before each click until it does.
        drawing = True

        async def frames(page):
            nonlocal drawing
            drawing = drawing and await page.evaluate("Promise.race([new Promise(r => requestAnimationFrame(() => r(true))),"
                                                    " new Promise(r => setTimeout(() => r(false), 1500))])")
            return drawing

        async def click(selector):
            await pg.click(selector, force=not await frames(pg))
        await ready(pg)
        outside = [u for u in asked if not u.startswith((URL, "data:", "blob:"))]
        check("loading the page asks no other site for anything", not outside, str(outside[:3]))
        check("the page doesn't say that its tools didn't start", not await pg.is_visible(".stuck"))
        fonts = await pg.evaluate("document.fonts.ready.then(() => [...document.fonts].filter(f => f.status === 'loaded').map(f => f.family.replace(/\"/g, '')))")
        check("both fonts load from this site", sorted(set(fonts)) == ["Archivo", "Inconsolata"], str(fonts))

        # Security policy: only the page's own script may run, recognized by its hash
        html = await (await pg.context.request.get(URL)).text()
        policy = dict(d.strip().split(" ", 1) for d in re.search(r'Security-Policy" content="([^"]+)"', html)[1].split(";"))
        digest = hashlib.sha256(html[html.index("<script>") + 8:html.index("</script>")].encode()).digest()
        check("the security policy allows this one script and four servers", policy["default-src"] == "'none'"
              and policy["script-src"] == f"'sha256-{base64.b64encode(digest).decode()}'" and html.count("<script") == 1
              and policy["connect-src"].split() == ["https://mempool.space", "https://blockstream.info", *(n.rstrip("/") for n in NODES)], str(policy))

        # Dig: in-page verification of the 19 row transactions
        log = await pg.eval_on_selector_all("#vLog li", "els => els.map(e => e.textContent)")
        checks = [l for l in log if l.startswith(("✓", "✗"))]
        check("verification log has 9 passing checks", len(checks) == 9 and all(l.startswith("✓") for l in checks), " | ".join(checks))
        told = await pg.inner_text("#vSum")
        check("one sentence says how the checks went", told.startswith("✓ All 9 checks passed at "), told)
        for needle in ("19/19", "bc1qrnldpdlq9dsfy946m4vqa5mrec8qhdrx363end", "869020c3e598955b", "96534d9faf3b6260"):
            check(f"verification log mentions {needle}", any(needle in l for l in log))

        # Dig: the comparison with mempool.space, replaced by a stand-in so the test needs no network
        chain = json.loads((ROOT / "data" / "data.json").read_text(encoding="utf-8"))
        raw = dict(zip(chain["txids"], chain["raw"]))

        async def explorer(route):
            await route.fulfill(status=200, headers={"access-control-allow-origin": "*"}, content_type="text/plain", body=raw[route.request.url.split("/")[-2]])
        await pg.route("https://mempool.space/api/tx/*/hex", explorer)
        await click("#liveBtn")
        await until(pg, "document.querySelector('#liveOut').textContent.includes('match')", timeout=30000)
        gap = await pg.evaluate("document.querySelector('#liveOut').getBoundingClientRect().top - document.querySelector('#liveBtn').getBoundingClientRect().bottom")
        check("the comparison with mempool.space answers right below its button", (await pg.text_content("#liveOut")).startswith("19/19 transactions match")
              and 0 <= gap < 60, f"{gap} {await pg.text_content('#liveOut')}")

        await pg.route("https://blockstream.info/api/tx/*/hex", explorer)
        await pg.unroute("https://mempool.space/api/tx/*/hex")
        await pg.route("https://mempool.space/api/tx/*/hex", lambda route: route.abort())
        errors_before = len(errors)
        await click("#liveBtn")
        await until(pg, "document.querySelector('#liveOut').textContent.includes('stood in')", timeout=30000)
        told = await pg.text_content("#liveOut")
        check("when mempool.space doesn't answer, blockstream.info stands in and the page says so", told.startswith("19/19 transactions match") and "so blockstream.info stood in" in told, told)
        del errors[errors_before:]  # the browser logs the refused connection

        # Don't trust, verify: every source in the two lists of dates can be opened
        bare = await pg.evaluate("[...document.querySelectorAll('.src')].filter(e => !e.matches('a') && e.textContent.replace(/(\\d),(\\d)/g, '$1$2').split(',').length > e.querySelectorAll('a').length).map(e => e.textContent)")
        dates = await pg.evaluate("[document.querySelectorAll('.fate li').length, document.querySelectorAll('.tl li').length, document.querySelectorAll('.src').length]")
        check("every source in the lists of dates is a link", not bare and dates[0] + dates[1] == dates[2], f"{bare} {dates}")

        # Hunt: the first two parts, re-enacted
        await pg.fill("#quest1 input", "21,000,000"); await click("#quest1 button.solid")
        out = await pg.inner_text("#questOut1")
        check("a wrong answer is called wrong, and gets the wallet's reply", out.startswith("Wrong.") and "You are getting closer!" in out, out)
        await pg.fill("#quest1 input", "gold"); await click("#quest1 button.solid")
        check("a word where a number belongs gets a hint", (await pg.inner_text("#questOut1")).startswith("Type a number"))
        for typed in ("2.100", "2,100", "2100 QSR"):
            await pg.fill("#quest1 input", typed); await pg.press("#quest1 input", "Enter")
            out = await pg.inner_text("#questOut1")
            check(f"part one accepts {typed}", out.startswith("Right.") and "one of the three parts" in out and re.sub(r"[\s\d]+", " ", out).count("oblige dilemma hurry disorder") == 1, out)
        await pg.fill("#quest2 input >> nth=0", "U-238"); await click("#quest2 button.solid")
        check("part two asks for both numbers", "both numbers" in await pg.inner_text("#questOut2"))
        await pg.fill("#quest2 input >> nth=1", "12 inches"); await click("#quest2 button.solid")
        out = await pg.inner_text("#questOut2")
        check("part two gives words five to eight", re.sub(r"[\s\d]+", " ", out).count("happy spoil shiver key") == 1, out)
        await pg.reload(); await ready(pg)
        await click("#quest2 button[type=button]")
        check("'Show the answer' fills in both numbers", [await pg.input_value(f"#quest2 input >> nth={i}") for i in (0, 1)] == ["238", "12"]
              and "shiver" in await pg.inner_text("#questOut2") and (await pg.inner_text("#questOut2")).startswith("The answer is 238 ZNN"))

        # Lock: the drawing works from the keyboard (one step right and Enter picks string B)
        await pg.focus("#kTab")
        await pg.keyboard.press("ArrowRight"); await pg.keyboard.press("Enter")
        check("arrow keys and Enter find a string", (await pg.text_content("#kCount")) == "2/4 found"
              and "String B found" in await pg.text_content("#kSay"), await pg.text_content("#kSay"))
        await pg.keyboard.press("ArrowUp"); await pg.keyboard.press("Home"); await pg.keyboard.press("Enter")
        seen = await pg.evaluate("document.querySelector('#kSay').getBoundingClientRect().height")
        check("picking a blank says so, where everybody sees it", (await pg.text_content("#kSay")).startswith("Not part of a string.") and seen > 15, str(seen))
        named = await pg.evaluate("['#kTab', '#lTab'].map(s => getComputedStyle(document.querySelector(s + ' .r'), '::before').content)")
        check("the rows of the drawings are numbered where the text names them", all("row" in n for n in named), str(named))

        await pg.evaluate("document.querySelector('#deriveBtn').click()"); await pg.wait_for_timeout(200)
        early = await pg.text_content("#addr")

        # Lock: wrong key, near miss, right key. The box starts empty: what stood in it used to end up in front of the right word
        check("the box for the key starts empty and asks for a word", await pg.input_value("#key") == "" and (await pg.text_content("#res")).startswith("Type a word")
              and await pg.text_content("#tries") == "", await pg.text_content("#res"))
        half = await pg.evaluate("""(async () => { const k = document.querySelector('#key');
            for (const c of 'bitcoin') { k.value += c; k.dispatchEvent(new Event('input')); await new Promise(r => setTimeout(r, 200)) }
            return [document.querySelector('#tries').textContent, document.querySelector('#res').textContent.includes('Wrong')] })()""")
        await until(pg, "document.querySelector('#res').textContent.includes('Wrong key')", timeout=10000)
        check("a wrong key is rejected, and half a word doesn't count as one", half == ["", False] and await pg.text_content("#tries") == "That isn't it. 1 word tried.",
              f"{half} {await pg.text_content('#tries')}")
        await pg.fill("#key", "taproot"); await pg.press("#key", "Enter"); await pg.wait_for_timeout(300)
        check("'taproot' shows the near-miss note, and says so right below the box", await pg.is_visible("#near") and "capital T" in await pg.text_content("#near")
              and (await pg.text_content("#tries")).startswith("Very close!"), await pg.text_content("#tries"))
        heard = await pg.evaluate("""(async () => { const k = document.querySelector('#key'), r = document.querySelector('#res'), out = [r.getAttribute('aria-live')];
            k.value = 'tap'; k.dispatchEvent(new Event('input')); await new Promise(f => setTimeout(f, 350)); out.push(r.getAttribute('aria-live')); return out })()""")
        check("a screen reader hears the verdict on a key, not every pause in the typing, and not its 64 digits", heard == ["polite", "off"]
              and await pg.get_attribute("#res .h", "aria-hidden") == "true", str(heard))
        await pg.fill("#key", "#Taproot"); await click("#keyBtn"); await pg.wait_for_timeout(300)
        check("the hashtag as the hint writes it is a near miss, too", await pg.is_visible("#near") and "bare word" in await pg.text_content("#near"))
        # An iPhone opens its keyboard only for a box that gets the cursor inside the press itself
        inside = await pg.evaluate("""(() => { const k = document.querySelector('#key'); k.value = ''; k.dispatchEvent(new Event('input')); document.activeElement.blur();
            document.querySelector('#keyBtn').click(); return document.activeElement.id })()""")
        await pg.wait_for_timeout(300)
        check("without a word the button puts the cursor into the box, and at once", inside == "key" and await pg.is_hidden("#near"), inside)
        await pg.fill("#key", " Taproot "); await pg.wait_for_timeout(600)
        pt = (await pg.text_content("#res .pt")) or ""
        check("'Taproot' opens the envelope, also with a blank before and behind it", pt == "wall nation drive smoke", pt)

        # Treasure: words, checksum, derivation
        words = [await pg.input_value(f"#w{i}") for i in (9, 10, 11, 12)]
        check("solved words fill boxes 9-12", words == ["wall", "nation", "drive", "smoke"], str(words))
        now = await pg.text_content("#addr")
        check("an early press on the button leaves nothing behind when the lock fills in the words", early.startswith("First you need") and now == "No address derived yet", f"{early} {now}")
        cs = await pg.text_content("#cs")
        check("checksum is 0110 and valid", "0110, expected 0110" in cs and "Valid" in cs, cs)
        await pg.press("#w12", "Enter")
        await until(pg, "document.querySelector('#match').textContent.includes('atch')", timeout=30000)
        addr = await pg.text_content("#addr")
        check("derived address equals the published address", addr == TARGET, addr)
        check("a browser that translates the page leaves the address alone", await pg.locator("#addr [translate=no]").count() == 1)
        told = await pg.text_content("#match")
        check("the end says that it is solved, and cites Zenon's own post", told.startswith("Solved.") and "“Quest address” in Zenon's post of 23 December 2021" in told, told)
        pipe = await pg.eval_on_selector_all("#pipe code", "els => els.map(e => e.textContent)")
        check("Ed25519 key agrees with WebCrypto (or WebCrypto absent)",
              "matches WebCrypto" in pipe[2] or "no WebCrypto Ed25519" in pipe[2], pipe[2])
        check("the derived key signed the burn", pipe[5].startswith("yes, on 23 December 2021 (block ac3fb287"), pipe[5])
        burn = await pg.inner_text("#burnOut")
        check("the burn block's hash and signature are verified on load", burn.rstrip().endswith("Verified")
              and "23 December 2021, 14:55:10 UTC" in burn and "6c0acefcdd655294" in burn, burn)

        # Treasure: an old result never stands next to new words
        async def result():
            return await pg.evaluate("[document.querySelectorAll('#pipe .done').length, document.querySelector('#addr').textContent, document.querySelector('#match').textContent]")
        await pg.fill("#w12", "bitcoin")
        left = await result()
        check("changing a word takes the old result away", left == [0, "No address derived yet", "Target: " + TARGET], str(left))
        await click("#deriveBtn"); await pg.wait_for_timeout(300)
        left = await result()
        told = await pg.text_content("#cs")
        check("a word that isn't on the list derives nothing, and the page names it", left == [0, "First you need 12 words with a valid checksum", "Target: " + TARGET]
              and told.startswith("Nothing to derive yet. “bitcoin” isn't on the list"), f"{left} {told}")
        await pg.fill("#w12", "zoo"); await click("#deriveBtn"); await pg.wait_for_timeout(300)
        told = await pg.text_content("#cs")
        check("twelve words that don't fit together derive nothing, and the page says so", told.startswith("Nothing to derive yet. These twelve words don't fit together")
              and "Invalid" in told and await pg.text_content("#addr") == "First you need 12 words with a valid checksum", told)
        await pg.fill("#w10", ""); await pg.press("#w9", "Enter"); await pg.wait_for_timeout(300)
        check("without all the words the cursor goes to the first box that needs one", await pg.evaluate("document.activeElement.id") == "w10")

        # Treasure: the words of the museum's EXIT = 639 entry pass the checksum but miss the address
        async def derive(four, verdict):
            for i, w in zip((9, 10, 11, 12), four.split()):
                await pg.fill(f"#w{i}", w)
            await click("#deriveBtn")
            await until(pg, "v => document.querySelector('#match').textContent.includes(v)"
                                       " && !document.querySelector('#deriveBtn').disabled", arg=verdict, timeout=30000)
            return await pg.text_content("#cs"), await pg.text_content("#addr")
        cs, addr = await derive("draft edit enter exit", "No match")
        other = await pg.text_content("#pipe li:last-child code")
        check("'draft edit enter exit' didn't sign the burn", other.startswith("no, another key did: 6c0acefcdd655294"), other)
        check("'draft edit enter exit' passes the checksum", "Valid" in cs, cs)
        check("'draft edit enter exit' misses the prize address", addr == "z1qqwlqfx4lqtgkrfaq2ezszw7r3dqhn0e6hg4m4", addr)
        # ... and whoever typed them first still gets the right ones from the lock
        four = "['#w9', '#w10', '#w11', '#w12'].map(s => document.querySelector(s).value).join(' ')"
        offered = await pg.is_visible("#fill")
        await click("#fill"); await pg.wait_for_timeout(200)
        check("with other words in the boxes the page offers the lock's, and the cursor goes on to the next button", offered and await pg.evaluate(four) == "wall nation drive smoke"
              and await pg.is_hidden("#fill") and await pg.evaluate("document.activeElement.id") == "deriveBtn", await pg.evaluate(four))
        for i, w in zip((9, 10, 11, 12), ("draft", "edit", "enter", "exit")):
            await pg.fill(f"#w{i}", w)
        quiet = await pg.get_attribute("#cs", "aria-live")
        during = await pg.evaluate("""(async () => { const q = s => document.querySelector(s); q('#deriveBtn').click(); await new Promise(r => setTimeout(r, 250));
            const held = q('#deriveBtn').disabled && q('#fill').disabled; q('#res .go').click(); return held })()""")
        await until(pg, "!document.querySelector('#deriveBtn').disabled", timeout=30000)
        told = await pg.evaluate("[document.querySelector('#match').textContent, document.querySelectorAll('#pipe .done').length]")
        check("words that change while an address is derived don't get the verdict on the old ones", during and told == ["Target: " + TARGET, 0] and await pg.evaluate(four) == "wall nation drive smoke", f"{during} {told}")
        check("a screen reader isn't told about every letter of a seed word", [quiet, await pg.get_attribute("#cs", "aria-live")] == ["off", "polite"], str(quiet))
        await pg.fill("#w9", "moon"); await click("#res .go"); await pg.wait_for_timeout(200)
        check("'Take the words to the treasure' takes them, whatever stood in the boxes", await pg.evaluate(four) == "wall nation drive smoke", await pg.evaluate(four))
        cs, addr = await derive("wall nation drive smoke", "Match")
        check("the solved words match again", addr == TARGET, addr)
        await click("#res .go"); await pg.wait_for_timeout(200)
        check("taking the same words again leaves the result alone", (await pg.text_content("#match")).startswith("Solved."), await pg.text_content("#match"))

        # Treasure: live lookup, with the nodes replaced by stand-ins so the test needs no network
        data = json.loads((ROOT / "data" / "data.json").read_text(encoding="utf-8"))
        block = {**data["burn"], "token": {"symbol": "QSR"}, "confirmationDetail": {"momentumTimestamp": data["burn"]["time"]}}

        async def stand_in(blocks, page=pg):
            async def answer(route):
                if route.request.method == "OPTIONS":
                    return await route.fulfill(status=204, headers={"access-control-allow-origin": "*", "access-control-allow-headers": "content-type"})
                if blocks is None:
                    return await route.abort()
                await route.fulfill(status=200, headers={"access-control-allow-origin": "*"}, content_type="application/json",
                                    body=json.dumps({"jsonrpc": "2.0", "id": 1, "result": {"list": blocks, "count": len(blocks)}}))
            for n in NODES:
                await page.unroute(n)
                await page.route(n, answer)
            await page.evaluate("document.querySelector('#nodeBtn').click()")
            await until(page, "!document.querySelector('#nodeBtn').disabled", timeout=30000)
            return await page.inner_text("#nodeOut")
        out = await stand_in([block])
        check("a node's answer is checked and shown", "1 of 1 blocks from my.hc1node.com" in out and "4,745.134 QSR sent to be burned" in out, out)
        out = await stand_in([{**block, "amount": "474513400001"}])
        check("a node that changes the amount is caught", "0 of 1 blocks" in out, out)
        errors_before = len(errors)
        out = await stand_in(None)
        check("no answer gives an honest error", out.startswith("No node answered"), out)
        del errors[errors_before:]  # the browser logs the two refused connections

        # Rabbit hole: the converter redraws the lower half
        count = await pg.inner_text("#cvN")
        check("the converter matches 303 of 304 characters", count.startswith("303 of 304"), count)
        await click("#conv button[data-v=raw]")
        raw = await pg.eval_on_selector_all("#lTab .r", "els => els.map(e => e.textContent)")
        check("raw converter letters are f, t and i", raw[14] == "      ,ffffi:1ffffft;.    1ffff,      ", raw[14])
        # What image2ascii prints from the icon of Zenon's site; docs/PUZZLE.md has the commands.
        tool = {4: ".:itfffffti,", 5: ",;1ffffffti,", 6: ",;1ffffffti,", 7: ",;tffffffti,"}
        check("raw rows 4 to 7 are what image2ascii prints from the site's icon",
              all(raw[r] == (" " * (28 - 3 * r) + s).ljust(38) for r, s in tool.items()), "\n".join(raw[4:8]))
        await click("#conv button[data-v=conv]")
        out = await pg.eval_on_selector_all("#lTab .r", "els => els.map(e => e.textContent)")
        same = [r for r in range(19) if out[r] == data["rows"][r]]
        check("recreated rows 9, 11 to 16 and 18 are identical", same == [9, 11, 12, 13, 14, 15, 16, 18], str(same))
        check("row 8 keeps the converter's two edge characters", out[8][6] + out[8][31] == ",.", out[8])
        missed = [(r, c) for r in range(4, 8) for c in range(38) if out[r][c] != data["rows"][r][c]]
        told = await pg.inner_text("#lRead")
        check("the lens names the tools that print rows 4 to 7 and the lower half", "image2ascii" in told and "jp2a" in told)
        check("a second run recreates rows 4 to 7 but for one character each", missed == [(4, 24), (5, 21), (6, 18), (7, 15)]
              and "148 of 152" in count, f"{missed} {count}")
        await click("#conv button[data-v=chain]")
        pink = await pg.evaluate("document.querySelectorAll('#lTab .hd').length")
        check("47 characters on chain are marked as not from the converter", pink == 47, str(pink))
        await click("#conv button[data-v=conv]")
        await pg.evaluate("(() => { const x = document.querySelector('#cvX'); x.value = 0.3; x.dispatchEvent(new Event('input')) })()")
        moved = int((await pg.inner_text("#cvN")).split()[0])
        check("moving the emblem 0.3 columns breaks the match", moved < 270, str(moved))
        await click("#conv button[data-v=chain]")
        red = await pg.evaluate("[[...document.querySelectorAll('#lTab .xx')].filter(s => +s.dataset.r > 10).length, document.querySelector('#cvKey').textContent]")
        check("the colours are explained as they are once the emblem is moved", red[0] == 304 - moved and f"{red[0]} misses in rows 11 to 18" in red[1], str(red))
        await click("#cv0")
        check("and as they are at its place", "the one miss in rows 11 to 18" in await pg.text_content("#cvKey"))
        check("'Put the emblem back' restores the match", (await pg.inner_text("#cvN")).startswith("303 of 304"))

        ways = await pg.evaluate("""(() => { const q = s => [...document.querySelectorAll(s)];
            return [q('a[href^="#"]').filter(a => !document.getElementById(a.hash.slice(1))).map(a => a.hash), q('.jump a').length, q('.nav a').pop().href] })()""")
        check("every link inside the page leads somewhere, and the menu ends with the notes", ways == [[], 5, "https://709632.com/notes"], str(ways))

        # Rabbit hole: every label in use is explained at the top of the section
        named = await pg.eval_on_selector_all(".labels .badge", "els => els.map(e => e.textContent)")
        used = set(await pg.eval_on_selector_all("#rabbit-hole .badge", "els => els.map(e => e.textContent)"))
        check("the five labels are explained, and no other is used", len(named) == 5 and used == set(named), f"{named} {used}")

        # Rabbit hole: lens readouts
        expect = {"rooms": "149, 148, 33, 22", "t30": "11-cell roof", "qzzq": "149, 148, 55",
                  "par": "1001", "q1": "0x8221175310", "fields": "Verified", "greens": "explains 370 of 370 characters"}
        for lens, needle in expect.items():
            await click(f".lens button[data-l={lens}]"); await pg.wait_for_timeout(80)
            txt = await pg.text_content("#lRead")
            check(f"lens '{lens}' shows {needle}", needle in txt, txt[:120])
        art = await pg.text_content("#artx")
        check("leftovers give 'razor nature' and the ART shift", "razor nature" in art and "try make custom scale" in art, art[:160])

        exit_row = [t for t in await pg.eval_on_selector_all("#museum li", "els => els.map(e => e.innerText)") if "EXIT" in t]
        fourth = await pg.inner_text("#museum li:nth-child(2)")
        check("museum opens with the hunt's own count of its parts", "one of the three parts" in fourth and fourth.rstrip().endswith("Rejected"), fourth)
        made = [t for t in await pg.eval_on_selector_all("#museum li", "els => els.map(e => e.innerText)") if "709,828" in t]
        check("museum rejects a second mark in block 709,828", len(made) == 1 and made[0].rstrip().endswith("Rejected") and "13:35:49" in made[0], str(made))
        trial = [t for t in await pg.eval_on_selector_all("#museum li", "els => els.map(e => e.innerText)") if "WINNER TAKES IT ALL" in t]
        check("museum calls the rehearsal on the test network conditional", len(trial) == 1 and trial[0].rstrip().endswith("Conditional")
              and "nothing ties the writer to the puzzle" in trial[0], str(trial))
        check("museum rejects EXIT = 639", len(exit_row) == 1 and exit_row[0].rstrip().endswith("Rejected")
              and "wall, nation, drive and smoke" in exit_row[0], str(exit_row))
        for claim, label, why in (("for another key", "Rejected", "the four words fill all 23"), ("secret thirteenth", "Conditional", "a passphrase can be anything")):
            row = [t for t in await pg.eval_on_selector_all("#museum li", "els => els.map(e => e.innerText)") if claim in t]
            check(f"museum on a second text or wallet, {claim}: {label}", len(row) == 1 and row[0].rstrip().endswith(label) and why in row[0], str(row))
        bit_row = [t for t in await pg.eval_on_selector_all("#museum li", "els => els.map(e => e.innerText)") if "hidden bit stream" in t]
        check("museum rejects the q and 1 bit stream", len(bit_row) == 1 and "Rejected" in bit_row[0] and "34 of the 40" in bit_row[0] and "exactly 40 bits of the seed" in bit_row[0]
              and "no wallet made either way was ever used" in bit_row[0], str(bit_row))
        start_row = [t for t in await pg.eval_on_selector_all("#museum li", "els => els.map(e => e.innerText)") if "z1qq" in t]
        check("museum calls z1qq in row 7 a reading and says no address follows", len(start_row) == 1 and "Mechanical" in start_row[0]
              and "no address follows" in start_row[0], str(start_row))
        end_row = [t for t in await pg.eval_on_selector_all("#museum li", "els => els.map(e => e.innerText)") if "it ends in “end”" in t]
        check("museum calls the word at the end of the puzzle's address conditional", len(end_row) == 1 and end_row[0].rstrip().endswith("Conditional")
              and "once in 503" in end_row[0] and "it opens nothing" in end_row[0], str(end_row))
        twin = await pg.inner_text("#twin")
        check("the address twin shows both ends", "bc1qrnldpdlq9…363end" in twin and "1 in 1,024" in twin and "once in 503" in twin, twin)
        pair_row = [t for t in await pg.eval_on_selector_all("#museum li", "els => els.map(e => e.innerText)") if "8221 and 175310" in t]
        check("museum calls the two block numbers mechanical and shows the converter's own", len(pair_row) == 1 and "Mechanical" in pair_row[0]
              and "0x8221175310" in pair_row[0] and "ends in 175314" in pair_row[0], str(pair_row))
        line = await pg.inner_text("#musN")
        check("the museum counts its theories by label", line.startswith("17 theories so far: 9 rejected, 4 conditional,") and "2 consistent with chance" in line
              and "2 mechanical" in line and "None is verified" in line, line)
        # Every theory has an address of its own, and the link to it marks it
        pins = await pg.evaluate("[...document.querySelectorAll('#museum li:not(.hd)')].map(li => [li.id, li.querySelector('.pin').getAttribute('href')])")
        check("every theory has its own address", len({i for i, _ in pins}) == len(pins) == 17 and all(h == "#" + i and i.startswith("theory-") for i, h in pins), str(pins))
        await click("#theory-art .pin"); await click("#theory-exit .pin")
        try:
            await until(pg, "[...document.querySelectorAll('.here')].map(e => e.id).join() === 'theory-exit'", timeout=5000)
            marked = True
        except TimeoutError:
            marked = False
        check("a theory's link marks it and puts it into the address bar", marked and pg.url.endswith("#theory-exit"), pg.url)
        await pg.evaluate("Object.defineProperty(navigator, 'clipboard', {value: {writeText: t => { window.copied = t; return Promise.resolve() }}})")
        await click("#theory-end .pin"); await pg.wait_for_timeout(100)
        check("the # copies the link and says so", await pg.evaluate("window.copied") == "https://709632.com/#theory-end" and "link copied" in await pg.text_content("#theory-end .pin"),
              str(await pg.evaluate("window.copied")))

        # A visitor's own passphrase. The node hears about the address and nothing else
        heard, known = [], "z1qqccucvz26puayy89cq4lt2w8dj3860ravhyhv"  # from the passphrase "Taproot", see tools/crosscheck.py

        async def first_block(route):
            head = {"access-control-allow-origin": "*", "access-control-allow-headers": "content-type"}
            if route.request.method == "OPTIONS":
                return await route.fulfill(status=204, headers=head)
            heard.append(json.loads(route.request.post_data))
            found = [{"confirmationDetail": {"momentumTimestamp": 1637755200}}] if heard[-1]["params"][0] in (known, TARGET) else []
            await route.fulfill(status=200, headers=head, content_type="application/json", body=json.dumps({"jsonrpc": "2.0", "id": 1, "result": {"list": found, "count": len(found)}}))

        async def guess(word):
            await pg.fill("#pp", word)
            await pg.press("#pp", "Enter")
            await until(pg, "!document.querySelector('#ppForm button').disabled")
            return await pg.inner_text("#ppOut")
        for n in NODES:
            await pg.unroute(n)
            await pg.route(n, first_block)
        told = await guess("no such word")
        check("a passphrase gives an address, and the node is asked about that alone", "Never used on Zenon's chain, says my.hc1node.com." in told and heard[-1]["params"][0] in told
              and heard[-1] == {"jsonrpc": "2.0", "id": 1, "method": "ledger.getAccountBlocksByHeight", "params": [told.split()[0], 1, 1]}, f"{told} {heard[-1:]}")
        told = await guess("Taproot")
        check("the passphrase box derives what Python derives, and says since when a wallet is in use", told.startswith(known)
              and "has been used, for the first time on 24 November 2021" in told and "before August 2026" in told, told)
        told = await guess("")
        check("without a passphrase it is the prize wallet", told.startswith(TARGET) and "the prize wallet" in told, told)
        await pg.fill("#pp", "x")
        check("a changed passphrase clears the answer", await pg.inner_text("#ppOut") == "")
        for n in NODES:
            await pg.unroute(n)
            await pg.route(n, lambda route: route.abort())
        errors_before = len(errors)
        told = await guess("no such word")
        check("without a node the passphrase box says so", "No node answered" in told and "isn't known" in told, told)
        del errors[errors_before:]  # the browser logs the two refused connections

        await click("#museum button[data-q=conv]")
        check("the museum opens the converter", await pg.is_visible("#conv"))
        await pg.evaluate("document.querySelector('#lRead').scrollIntoView({block: 'end', behavior: 'instant'})")
        await pg.wait_for_timeout(200)
        box = await pg.evaluate("(() => { const r = document.querySelector('.tv .stele').getBoundingClientRect(); return [Math.round(r.top), Math.round(r.bottom), innerHeight] })()")
        check("the drawing stays in view while the text about it goes by", 60 <= box[0] and box[1] <= box[2], str(box))
        told = await pg.inner_text("#lRead")
        check("the converter counts the marks it doesn't print", "15 marks" in told and "24 bits at most" in told, told[-420:])
        check("the converter says what its four misses are and shows why", "changed by hand" in told and "goes ,;1z, the right one ,qqq," in told
              and "row 7 read z1qq" in told and "prints zqq in these places and nowhere else" in told, told[:900])
        tint_row = [t for t in await pg.eval_on_selector_all("#museum li", "els => els.map(e => e.innerText)") if "two greens" in t]
        check("museum rejects a message in the posted picture", len(tint_row) == 1 and "Rejected" in tint_row[0]
              and "all 370 characters" in tint_row[0], str(tint_row))
        await click("#museum button[data-q=greens]")
        shades = await pg.evaluate("['c2', 'c0'].map(c => document.querySelectorAll('#lTab span.' + c).length)")
        check("the lens paints 296 characters in one green and 74 in the other", shades == [296, 74], str(shades))
        told = await pg.text_content("#lRead")
        check("the lens names the language the colours belong to", "only JavaScript and TypeScript colour these rows like this" in told
              and "60 languages" in told and "gives to JavaScript" in tint_row[0], told[-300:])

        await click(".lens button[data-l=rooms]")
        await pg.evaluate("document.querySelector('#open').scrollIntoView({behavior: 'instant'})")
        await click("#open + p a")
        await pg.wait_for_timeout(300)
        spot = await pg.evaluate("[document.querySelector('.tv .stele').getBoundingClientRect().top, document.querySelector('.lens [aria-pressed=true]').dataset.l]")
        check("the link to the four characters shows them from the top, in the converter", 60 <= spot[0] <= 110 and spot[1] == "conv", str(spot))

        # Apophenia meter: rough rates over 2,000 universes (random, so wide bands)
        bands = {"sel": (30, 47), "cnt": (20, 35), "mean": (48, 64), "res": (100, 100), "word": (0, 6)}
        for pre, (lo, hi) in bands.items():
            await pg.check(f"input[name=pre][value={pre}]", force=not await frames(pg))
            if pre == "cnt":
                stale = await pg.evaluate("[document.querySelector('#pct').textContent, document.querySelector('#mOut').textContent]")
                check("choosing another pattern takes the old figure away", stale[0] == "–" and stale[1].startswith("Press"), str(stale))
            await (pg.press("#cw", "Enter") if pre == "word" else click("#runBtn"))
            await until(pg, "!document.querySelector('#runBtn').disabled", timeout=60000)
            pct = await pg.text_content("#pct")
            val = float(re.sub(r"[^0-9.]", "", pct) or -1)
            named = await pg.evaluate("[document.querySelector('#mName').textContent, document.querySelector('input[name=pre]:checked').parentElement.querySelector('.t').textContent]")
            check(f"meter '{pre}' rate {pct} within {lo}-{hi}%, with its name above it", lo <= val <= hi and named[0].startswith(named[1]) and (pre != "word" or "“gold”" in named[0]), str(named))

        # A word of your own counts as soon as it is typed, whatever pattern was chosen before
        await pg.check("input[name=pre][value=sel]", force=not await frames(pg))
        await pg.fill("#cw", "zoo")
        picked = await pg.evaluate("[document.querySelector('input[name=pre]:checked').value, document.querySelector('#pct').textContent, document.querySelector('#mName').textContent]")
        check("typing a word of your own picks its pattern, and a screen reader doesn't hear every letter of it", picked == ["word", "–", "Your own word"], str(picked))
        await pg.fill("#cw", "treasure"); await pg.press("#cw", "Enter"); await pg.wait_for_timeout(200)
        told = await pg.inner_text("#mOut")
        tips = re.findall(r"[a-z]+", told.split("Try ")[-1].replace(" or ", " "))
        check("for a word that wallets don't use the meter names three that begin alike", "“treasure” isn't one of the 2,048 words" in told and len(tips) == 3
              and all(t in data["words"] and t.startswith("tre") for t in tips), told)
        await pg.fill("#cw", "")

        # Two presses in a row give one list
        await pg.evaluate("document.querySelector('#vBtn').click(); setTimeout(() => document.querySelector('#vBtn').click(), 30)")
        await pg.wait_for_timeout(300)
        await until(pg, "document.querySelector('#vSum').textContent.includes('checks') && document.querySelector('#vLog').lastElementChild.textContent.startsWith('Took')", timeout=30000)
        await pg.wait_for_timeout(700)
        lines = await pg.locator("#vLog li").count()
        check("two presses on the button for the checks give one list", lines == 10, str(lines))
        check("the meter's figure in passing isn't read aloud", await pg.evaluate("!document.querySelector('#pct').closest('[aria-live]') && !!document.querySelector('#mOut').closest('[aria-live]')"))

        # Lock: find register and envelope
        await click("#showAll"); await click("#mergeBtn")
        await click("#showAll")
        check("what was joined can't be joined again", await pg.is_disabled("#mergeBtn"))
        check("all four strings found", (await pg.text_content("#kCount")).startswith("4/4 found"))
        check("envelope diagram appears after joining B and C", await pg.is_visible("#envOut"))

        # Workshop: engrave and decrypt
        await pg.fill("#aTry", "Engraved"); await pg.press("#aTry", "Enter"); await pg.wait_for_timeout(300)
        out = await pg.text_content("#aOut")
        check("workshop decrypts with the right key", "Right key" in out and "meet me at the bazaar" in out, out)
        await pg.fill("#aTry", "engraved"); await click("#aDec"); await pg.wait_for_timeout(300)
        check("the right word in small letters is called a near miss", "very close. Look at the capital letters" in await pg.text_content("#aOut"), await pg.text_content("#aOut"))
        await pg.fill("#aTry", "banana"); await click("#aDec"); await pg.wait_for_timeout(300)
        check("workshop rejects the wrong key", "Wrong key. The seal doesn't fit" in await pg.text_content("#aOut"), await pg.text_content("#aOut"))
        await pg.fill("#aTry", ""); await click("#aDec"); await pg.wait_for_timeout(200)
        check("workshop asks for the key word when there is none", (await pg.text_content("#aOut")).startswith("Type the key word"))

        # Workshop: open an engraving that comes as text, also when a chat program has cut the blanks, and the block's own
        async def opened(text, key):
            await pg.fill("#aIn", text); await pg.fill("#aTry", key); await click("#aDec"); await pg.wait_for_timeout(300)
            return await pg.text_content("#aOut")
        # What is copied is what the boxes say, also without a press on "Engrave"
        # Safari copies only inside the press itself, so the text has to be ready by then, although the drawing follows a quarter of a second later
        await pg.fill("#aIn", "something pasted")
        await pg.evaluate("document.querySelector('#aOut').textContent = 'an answer about it'")
        inside = await pg.evaluate("""(async () => { for (const [s, v] of [['#aL', 'BOB'], ['#aM', 'see you at nine'], ['#aK', 'Lantern']]) { const e = document.querySelector(s); e.value = v; e.dispatchEvent(new Event('input', {bubbles: true})) }
            await new Promise(r => setTimeout(r, 60)); window.copied = null; document.querySelector('#aCopy').click(); return window.copied !== null })()""")
        await until(pg, "document.querySelector('#aCopy').textContent === 'Copied'", timeout=10000)
        copied = await pg.evaluate("window.copied")
        check("the text is copied inside the press itself", inside)
        check("an answer about a pasted engraving stays when something is typed above it", await pg.text_content("#aOut") == "an answer about it")
        out = await opened(copied, "Lantern")
        check("the text that is copied belongs to what stands in the boxes", len(copied.split("\n")) == 27 and "see you at nine" in out, f"{len(copied.split())} {out}")
        await pg.fill("#aM", "a longer message that needs three rows of its own")
        check("after a change the button offers a fresh copy", await pg.text_content("#aCopy") == "Copy the text")
        await pg.wait_for_timeout(500)
        calm = await pg.get_attribute("#aNote", "aria-live")
        await pg.fill("#aK", "Second"); await click("#atForm button.solid"); await pg.wait_for_timeout(300)
        check("a screen reader hears about an engraving after a press, not at every pause in the typing", [calm, await pg.get_attribute("#aNote", "aria-live")] == ["off", "polite"], str(calm))
        sent = await pg.evaluate("document.querySelector('#aTab').dataset.text")
        await pg.fill("#aM", "another"); await click("#atForm button.solid"); await pg.wait_for_timeout(300)
        out = await opened("\n".join(line.strip() for line in sent.split("\n")), "Second")
        check("the workshop opens an engraving someone sent", "a longer message that needs three rows of its own" in out, out)
        await click("#aOrig")
        check("the block's drawing can be pasted with one press", await pg.input_value("#aIn") == "\n".join(chain["rows"]))
        out = await opened("\n".join(chain["rows"]), "Taproot")
        check("the block's drawing opens in the workshop, too", "wall nation drive smoke" in out, out)
        out = await opened("\n".join(chain["rows"]), "taproot")
        check("and it stays shut with the wrong word", "Wrong key" in out and "wall" not in out, out)
        out = await opened("hello", "Taproot")
        check("other text is no engraving", "doesn't look like an engraving" in out, out)
        out = await opened("", "Engraved")
        check("an empty box goes back to the page's own engraving", "Wrong key" in out, out)

        # Dig: row order toggle
        await click("#oV"); await pg.wait_for_timeout(1000)
        first = await pg.eval_on_selector_all("#tray li", "els => els.slice(0,3).map(e => e.textContent.trim().slice(0,2))")
        check("funding output order starts 00, 01, 02", first == ["00", "01", "02"], str(first))

        # A character that the running text's font lacks sends the browser through the system's fonts, which costs a slow phone a sixth of a second
        rare = await pg.evaluate("""(() => { const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT), out = new Set();
            while (w.nextNode()) { const e = w.currentNode.parentElement; if (e.getClientRects().length && getComputedStyle(e).fontFamily.startsWith('Archivo')) for (const c of w.currentNode.textContent) if (c > '~') out.add(c) }
            return [...out].join('') })()""")
        check("the running text has no character that its font lacks", rare and not set(rare) - set("\u00a0·–—‘’“”…−×"), rare)

        # Layout: no horizontal overflow
        for w in (1280, 1000, 910, 720, 400, 280):
            await pg.set_viewport_size({"width": w, "height": 900}); await pg.wait_for_timeout(250)
            if not await frames(pg):  # resize observers wait for frames as well, so start over at this width
                await pg.reload(); await ready(pg)
            await pg.evaluate("[1, 2].forEach(n => document.querySelector(`#quest${n} button[type=button]`).click())")  # all sixteen words are there
            sw, cw = await pg.evaluate("[document.documentElement.scrollWidth, document.documentElement.clientWidth]")
            check(f"no horizontal overflow at {w}px", sw <= cw, f"{sw} > {cw}")
            for _ in range(20):  # on a slow machine the drawings take a moment to follow
                out = await pg.evaluate("""[...document.querySelectorAll('.stele')].filter(s => s.offsetParent).map(s => { const r = document.createRange(); r.selectNodeContents(s.querySelector('.r'));
                    const b = r.getBoundingClientRect(), t = s.querySelector('.tab'); return [t.id, Math.round(b.right - s.getBoundingClientRect().right), t.style.fontSize, b.width / r.toString().length] }).filter(x => x[1] > 0)""")
                if not out:
                    break
                await pg.wait_for_timeout(200)
            check(f"every drawing fits its box at {w}px", not out, str(out))
            words = await pg.evaluate("""[...document.querySelectorAll('.words li')].filter(l => l.getClientRects().length && !l.querySelector('input')).map(l => { const r = document.createRange(); r.selectNodeContents(l);
                return [l.textContent, Math.round(r.getBoundingClientRect().right - l.getBoundingClientRect().right)] })""")
            check(f"every seed word fits its box at {w}px", len(words) == 16 and all(x[1] < -1 for x in words), str([len(words)] + [x for x in words if x[1] >= -1]))
            if w == 720:
                thin = await pg.evaluate("Math.min(...[...document.querySelectorAll('.tl li > span:not(.src)')].map(e => e.getBoundingClientRect().width))")
                check("the timeline's text has room at a medium width", thin > 360, str(thin))

        # A browser that translates the page must leave the drawing, the words, the code and the address alone
        bare = await pg.evaluate("""[...document.querySelectorAll('.tab, #tray, .words, .res .pt, #g40, .eq, code, pre, .mono:not(#aOut, #vLog), .finds .s')]
            .filter(e => !e.closest('[translate=no]')).map(e => e.outerHTML.slice(0, 60))""")
        check("a translated page keeps the drawing, the words and the code", not bare, str(bare[:3]))

        # On paper: the drawing is dark on white, the tools are gone and the museum is open
        await pg.emulate_media(media="print")
        paper = await pg.evaluate("""(() => { const sum = (s, k) => getComputedStyle(document.querySelector(s))[k].match(/\\d+/g).slice(0, 3).reduce((a, b) => a + +b, 0);
            return [sum('#heroTab', 'color'), sum('.hero', 'backgroundColor'), sum('.stele', 'backgroundColor'), sum('h1', 'color'), getComputedStyle(document.querySelector('#heroTab')).textShadow,
                [...document.querySelectorAll('button, form, .top, #workshop')].filter(e => e.offsetParent).length, [...document.querySelectorAll('.museum .fact')].filter(e => !e.offsetParent).length] })()""")
        await pg.emulate_media(media="screen")
        check("on paper the drawing is dark on white and the tools are gone", paper[0] < 250 and paper[1] == paper[2] == 765 and paper[3] < 100 and paper[4:] == ["none", 0, 0], str(paper))

        # Landmarks for screen readers
        marks = await pg.evaluate("['header', 'nav', 'main', 'footer'].map(t => document.querySelectorAll(t).length)")
        check("one header, nav, main and footer, and every section is in main", marks == [1, 1, 1, 1]
              and await pg.evaluate("[...document.querySelectorAll('section.band')].every(s => s.closest('main'))"), str(marks))

        voice = await pg.evaluate("[early, told()]")
        check("a screen reader hears nothing of what the page fills in while it starts", voice == ["off,polite", "polite"] or voice == ["off", "polite"], str(voice))

        # Search engines: both pages in the map of the site, each under its own address, and a description that isn't cut off
        said = {name: (PAGE.parent / name).read_text(encoding="utf-8") for name in ("robots.txt", "sitemap.xml", "notes.html")}
        listed = re.findall(r"<loc>([^<]+)</loc>", said["sitemap.xml"])
        homes = [re.search(r'rel="canonical" href="([^"]+)"', t)[1] for t in (html, said["notes.html"])]
        blurbs = [len(re.search(r'name="description" content="([^"]+)"', t)[1]) for t in (html, said["notes.html"])]
        check("search engines find both pages and a description of each", listed == homes == ["https://709632.com/", "https://709632.com/notes"]
              and "Sitemap: https://709632.com/sitemap.xml" in said["robots.txt"] and all(70 < n <= 160 for n in blurbs), f"{listed} {homes} {blurbs}")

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
        forms = {f.name for f in (ROOT / ".github" / "ISSUE_TEMPLATE").glob("*.yml")}
        asks = await pg.eval_on_selector_all("a[href*='issues/new?template=']", "els => els.map(e => e.href.split('template=')[1])")
        heads = re.findall(r"(?m)^#+ (.+)$", (ROOT / "docs" / "PUZZLE.md").read_text(encoding="utf-8"))
        names = {re.sub(r"[^\w\- ]", "", h.lower()).replace(" ", "-") for h in heads}
        notes = await pg.eval_on_selector_all("a[href^='https://709632.com/notes']", "els => els.map(e => e.hash.slice(1))")
        check("links to the notes and to the form for a theory lead somewhere", asks == ["theory.yml"] and set(asks) <= forms
              and "" in notes and {n for n in notes if n} <= names and len(notes) >= 2, f"{asks} {notes}")
        rest = await pg.evaluate("(() => { const b = document.body.cloneNode(true);"
                                 " b.querySelectorAll('script,style,#museum').forEach(e => e.remove()); return b.textContent })()")
        check("'draft' appears only in the museum", "draft" not in rest.lower())
        clues = [t for t in await pg.eval_on_selector_all("#timeline li", "els => els.map(e => e.innerText)") if "Quantum" in t]
        check("timeline dates the clue posts 14, 15 and 17 November 2021", len(clues) == 1 and clues[0].startswith("14–17 November 2021")
              and all(d in clues[0] for d in ("(14 November)", "(15 November)", "(17 November)")), str(clues))

        early = await pg.eval_on_selector_all("#timeline li time", "els => els.slice(0, 6).map(e => e.innerText)")
        check("timeline starts with the article that promised riddles, the first two parts, the wait and the evening before the block", early == ["28 May 2021", "23 June 2021", "4 July 2021", "8 November 2021", "13 November 2021",
              "14 November 2021, 05:15 UTC"], str(early))
        env = await pg.text_content("#envOut")
        check("the envelope names the tools that make one like it", "PyCryptodome takes 16" in env and "Node.js" in env
              and "text and the seal apart" in env, env[-300:])
        dig = await pg.inner_text("#dig")
        check("after the riddles and in the dig the page says where the hunt goes on", await pg.locator("#hunt a[href='#lock']").count() == 1 and await pg.locator("#dig a[href='#lock']").count() == 1)
        check("the dig says who paid and when the drawing went out", "at 05:07 they saw it send" in dig and "asked the group" in dig and "more than 94%" in dig, dig[-900:])
        guess = [t for t in await pg.eval_on_selector_all("#timeline li", "els => els.map(e => e.innerText)") if "goes to bed" in t]
        check("timeline tells of the right guess on the first day", len(guess) == 1 and guess[0].startswith("14 November 2021, 10:31 UTC") and "AES" in guess[0], str(guess))
        asked = [t for t in await pg.eval_on_selector_all("#timeline li", "els => els.map(e => e.innerText)") if "about a million sats" in t]
        check("timeline tells who paid for the puzzle", len(asked) == 1 and "chat group" in asked[0] and "950,000 and 500,000 sats" in asked[0], str(asked))
        anchor = [t for t in await pg.eval_on_selector_all("#timeline li", "els => els.map(e => e.innerText)") if "710,968" in t]
        check("timeline names the Bitcoin block in Zenon's genesis", len(anchor) == 1 and anchor[0].startswith("24 November 2021") and "1,337th" in anchor[0], str(anchor))
        goal = [t for t in await pg.eval_on_selector_all("#timeline li", "els => els.map(e => e.innerText)") if "missing words" in t or "Quest address" in t]
        check("timeline has Zenon's deadline and the quest address", len(goal) == 2 and goal[0].startswith("11 December 2021"), str(goal))

        # Security policy again: the page never breaks it, and it stops what it should
        check("nothing on the page breaks its own security policy", await pg.evaluate("refused.length") == 0, str(await pg.evaluate("refused")))
        before = len(errors)
        await pg.evaluate("""(() => {
            const s = document.createElement('script'); s.textContent = 'window.ran = true'; document.body.append(s);
            fetch('https://example.org/').then(() => window.sent = true, () => window.sent = false) })()""")
        await until(pg, "'sent' in window && refused.length > 1", timeout=10000)
        ran, sent, refused = await pg.evaluate("[!!window.ran, window.sent, refused.map(d => d.split('-')[0]).sort().join()]")
        check("an added script doesn't run and other sites can't be reached", not ran and not sent and refused == "connect,script", f"{ran} {sent} {refused}")
        del errors[before:]  # the browser logs both refusals

        # A browser writes this once when sizes change while it tells of others, and tells of the rest in the next frame. A real loop comes again and again.
        # Seen twice, on 2 January 2027 in the WebKit of that day: once while the window went from 400 to 280 px. 200 starts didn't show it
        loops = [e for e in errors if "ResizeObserver loop" in e]
        if loops:
            print("NOTE " + loops[0])
        errors = [e for e in errors if e not in loops or len(loops) > 1]
        check("no script errors", not errors, "; ".join(errors[:5]))
        await b.close()

        # Other visitors get a browser of their own: WebKit on a Mac puts a page to sleep that stays in the background
        b = await launch(p)

        # Workshop: letters come from outlines, so browsers that scramble canvas reads still draw them
        tor = await b.new_page()
        await tor.add_init_script("CanvasRenderingContext2D.prototype.getImageData = function (x, y, w, h) {"
                                  " const d = new ImageData(w, h); for (let i = 0; i < d.data.length; i++) d.data[i] = i * 97 % 256; return d }")
        await tor.goto(URL)
        await ready(tor)
        art = (await tor.evaluate("document.querySelector('#aTab').dataset.text")).split("\n")
        check("the workshop's Z survives a scrambled canvas", art[3] == "      ," + "z" * 24 + ",      " and art[5].strip().startswith(",") and ",;1zzzzzqq:." in art[5], art[5])
        check("the workshop's N has two stems and a diagonal", art[-1] == "      ,zzzz1           :1zzzzzz,      ", art[-1])
        await tor.evaluate("(() => { document.querySelector('#aL').value = 'λ'; document.querySelector('#atForm').requestSubmit() })()")
        await tor.wait_for_timeout(300)
        check("other characters explain why they can't be drawn", "A to Z and 0 to 9 always work" in await tor.inner_text("#aNote"))
        await tor.close()

        # An older phone, such as an iPhone 7 on iOS 15: what browsers learned later is taken away before the page starts
        aged = await b.new_page()
        await aged.add_init_script("""(() => {
            const later = [[Array.prototype, 'at findLast findLastIndex toSorted toReversed toSpliced with'], [String.prototype, 'at'],
                [Object.getPrototypeOf(Uint8Array.prototype), 'at findLast toSorted toReversed with'], [Uint8Array, 'fromBase64 fromHex'],
                [Uint8Array.prototype, 'toBase64 toHex'], [AbortSignal, 'timeout any'], [Object, 'hasOwn groupBy'], [Promise, 'withResolvers'], [window, 'structuredClone']];
            for (const [owner, names] of later) for (const name of names.split(' ')) delete owner[name];
            const real = SubtleCrypto.prototype.importKey;
            SubtleCrypto.prototype.importKey = function (form, key, how, ...rest) {
                return (how.name || how) === 'Ed25519' ? Promise.reject(new DOMException('', 'NotSupportedError')) : real.call(this, form, key, how, ...rest) } })()""")
        await aged.goto(URL)
        await ready(aged)
        passed = [t for t in await aged.eval_on_selector_all("#vLog li", "els => els.map(e => e.textContent)") if t.startswith("✓")]
        check("an older browser verifies the chain data too", len(passed) == 9, str(len(passed)))
        out = await stand_in([block, *({**block, "height": n, "blockType": 3} for n in (3, 4))], aged)
        check("its node button works", "1 of 3 blocks" in out and "2 incoming transfers" in out, out)
        for i, w in zip((9, 10, 11, 12), "wall nation drive smoke".split()):
            await aged.fill(f"#w{i}", w)
        await aged.evaluate("document.querySelector('#deriveBtn').click()")
        await until(aged, "document.querySelector('#addr').textContent.startsWith('z1')", timeout=30000)
        check("it derives the address without WebCrypto's Ed25519", TARGET in await aged.text_content("#addr")
              and "no WebCrypto Ed25519" in await aged.text_content("#pipe"), await aged.text_content("#addr"))
        await aged.close()
        newer = re.findall(r"color-mix\(|light-dark\(|@container|@layer|100dvh|text-wrap:pretty", html)
        clips = re.findall(r"(?<!overflow-x:hidden;)overflow-x:clip", html)
        check("the styles have a fallback for older browsers", not newer and not clips, f"{newer} {clips}")

        # A saved copy, opened without a connection
        with tempfile.TemporaryDirectory() as folder:
            copy = Path(folder) / "709632.html"
            copy.write_bytes(html.encode())
            cut = await b.new_context(offline=True)
            kept = await cut.new_page()
            try:
                await kept.goto(copy.as_uri())
            except Exception:  # an older Playwright opens no file while it plays offline, so cut off everything but files
                await cut.close()
                cut = await b.new_context()
                kept = await cut.new_page()
                await kept.route(re.compile("^https?:"), lambda route: route.abort())
                await kept.goto(copy.as_uri())
            await ready(kept)
            passed = [t for t in await kept.eval_on_selector_all("#vLog li", "els => els.map(e => e.textContent)") if t.startswith("✓")]
            check("a saved copy works without the internet", len(passed) == 9, str(len(passed)))
            await cut.close()

        # A phone with touch: same page, taps instead of clicks
        phone = await b.new_context(viewport={"width": 390, "height": 660}, has_touch=True, reduced_motion="reduce")
        hand = await phone.new_page()
        await hand.goto(URL)
        await ready(hand)
        low, text, press, drawing = await hand.evaluate("""(() => { const box = s => document.querySelector(s).getBoundingClientRect();
            return [box('.dek').bottom, document.querySelector('.dek').innerText, box('.cta').bottom, box('.hero .stele').top] })()""")
        check("a phone's first screen says what the page is about, that it's solved, and where to start", 0 < low < press < 660 and press < drawing
              and "The puzzle is solved and the prize is gone" in text, f"{low} {press} {drawing}")
        key, res, hint = await hand.evaluate("['#key', '#res', '#hintBtn'].map(s => { const r = document.querySelector(s).getBoundingClientRect(); return [r.top, r.bottom] })")
        check("on a phone the answer to a key stands right below it", 0 < res[0] - key[1] < 90 and hint[0] > res[1], f"{key} {res} {hint}")
        # What only an iPhone does: it zooms in on small inputs, enlarges text when it is turned and makes phone links of numbers
        tiny = await hand.evaluate("[...document.querySelectorAll('input:not([type=radio], [type=range]), select')].filter(e => parseFloat(getComputedStyle(e).fontSize) < 16).map(e => e.outerHTML.slice(0, 60))")
        check("an iPhone has no reason to zoom, to enlarge text or to call numbers", not tiny and "-webkit-text-size-adjust:100%" in html
              and '<meta name="format-detection" content="telephone=no">' in html, str(tiny))
        loose = await hand.evaluate("[...document.querySelectorAll('input, textarea')].filter(e => !['radio', 'range'].includes(e.type)"
                                    " && e.inputMode !== 'numeric' && e.getAttribute('autocorrect') !== 'off').map(e => e.id)")
        check("an iPhone has no leave to change what is typed", not loose, str(loose))
        sticky = await hand.evaluate("[...document.styleSheets].flatMap(s => [...s.cssRules]).filter(r => (r.selectorText || '').includes(':hover')).map(r => r.selectorText)")
        check("a touched button doesn't keep the look of a pointer above it", not sticky and "@media(hover:hover)" in html, str(sticky))

        async def tap(selector, block="center"):
            x, y = await ask(hand, "(s, block) => { const e = document.querySelector(s); e.scrollIntoView({block});"
                                   " const r = e.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2] }", selector, block)
            await hand.wait_for_timeout(100)
            await hand.touchscreen.tap(x, y)
            await hand.wait_for_timeout(200)
        await tap("#kTab .r:nth-child(9) span:nth-child(12)")
        check("a tap on the drawing finds string E", (await hand.text_content("#kCount")) == "2/4 found")
        await tap("#conv button[data-v=raw]")
        check("a tap switches the converter's view", "ffffffffff1:" in await hand.text_content("#lTab"))
        for i, w in zip((9, 10, 11, 12), "wall nation drive smoke".split()):
            await hand.fill(f"#w{i}", w)
        await tap("#deriveBtn")
        await until(hand, "document.querySelector('#match').textContent.includes('Match') && !document.querySelector('#deriveBtn').disabled", timeout=30000)
        inside = "s => { const r = document.querySelector(s).getBoundingClientRect(); return r.top >= 0 && r.bottom <= innerHeight }"
        check("on a phone the derived address comes into view", await ask(hand, inside, "#addr") and await ask(hand, inside, "#match"))
        await tap("#museum li:nth-child(2) .more")
        check("on a phone a museum entry opens with a tap", await hand.is_visible("#museum li:nth-child(2) .fact") and not await hand.is_visible("#museum li:nth-child(3) .fact"))
        # A button in the museum leads far away, and the phone's Back returns from there: also when the address was the same before, and when the
        # text above the museum got shorter in the meantime
        await tap(".jump a[href='#lenses']")
        lost = []
        for theory in ("z1qq", "blocks"):
            await tap(f"#theory-{theory} .more")
            await tap(f"#theory-{theory} button[data-q]")
            there = await ask(hand, inside, "#lCap") and await ask(hand, inside, ".tv .stele")
            await hand.go_back()
            await hand.wait_for_timeout(600)
            if not there or not await ask(hand, inside, f"#theory-{theory} button[data-q]"):
                lost.append(f"{theory} {there} {await hand.evaluate('[scrollY, location.hash]')}")
        check("on a phone Back returns from a lens to the theory", not lost, "; ".join(lost))
        # ... and only once: whoever goes on from there by the menu comes back to where they left
        await hand.evaluate("document.querySelector('#quest2').scrollIntoView({block: 'center', behavior: 'instant'})")
        await hand.wait_for_timeout(300)
        left = await hand.evaluate("scrollY")
        await hand.evaluate("document.querySelector('.nav a[href=\"#timeline\"]').click()")
        await hand.wait_for_timeout(300)
        await hand.go_back()
        await hand.wait_for_timeout(600)
        there = await hand.evaluate("scrollY")
        check("on a phone Back after that returns to where the visitor was", abs(there - left) < 120, f"{left} {there}")
        await hand.evaluate("document.querySelector('#aTry').value = ''")
        await tap("#aDec")
        check("on a phone the box for the key word keeps the cursor when it is needed", await hand.evaluate("document.activeElement.id") == "aTry")
        await tap("#museum button[data-p]")
        check("on a phone the meter's figure comes into view", await ask(hand, inside, "#pct"))
        # Most answers stand below their button. Each button is pressed at the lower edge of the screen, where its answer is out of sight
        for site in ("https://mempool.space/", "https://blockstream.info/", *NODES):
            await hand.route(site + "**", lambda route: route.abort())
        # Not with fill(): it moves the focus, and Firefox scrolls to the focused box some time later, in the middle of the next press
        await hand.evaluate("document.querySelector('#aTry').value = 'Engraved'")
        await tap("#theory-passphrase .more")
        lost = []
        for button, answer, says in (("#quest1 button.solid", "#questOut1", "first."), ("#quest2 button[type=button]", "#questOut2", "one of the three parts"),
                                     ("#oV", "#tray", ""), ("#liveBtn", "#liveOut", "Couldn't reach"), ("#vBtn", "#vSum", "checks passed"), ("#hintBtn", "#hints .hint", ""),
                                     ("#nodeBtn", "#nodeOut", "No node answered"), (".lens button[data-l=par]", ".tv .stele", ""), (".lens button[data-l=rooms]", "#lCap", "two rooms"), ("#runBtn", "#mOut", "In random universes"),
                                     ("#ppForm button", "#ppOut", "No node answered"), ("#atForm button.solid", ".at .stele", ""), ("#aDec", "#aOut", "Right key")):
            await tap(button, "end")
            try:
                await until(hand, "([s, t]) => { const e = document.querySelector(s), r = e.getBoundingClientRect();"
                                  " return e.textContent.includes(t) && r.top >= 45 && (r.bottom <= innerHeight || r.top < 80) }", arg=[answer, says], timeout=20000)
            except TimeoutError:
                lost.append(f"{button} {await ask(hand, 's => { const r = document.querySelector(s).getBoundingClientRect(); return [r.top, r.bottom] }', answer)}")
        check("on a phone every answer comes into view, wherever its button stood", not lost, "; ".join(lost))
        # The row with the sections stays in reach, and marks where the visitor is
        menu = []
        for part in ("lock", "timeline"):
            await hand.evaluate(f"document.getElementById('{part}').scrollIntoView({{behavior: 'instant'}})")
            await hand.wait_for_timeout(300)
            menu.append(await hand.evaluate("""() => { const n = document.querySelector('.nav').getBoundingClientRect(), a = document.querySelector('.nav a[aria-current]'), r = a && a.getBoundingClientRect();
                return [Math.round(n.top), Math.round(n.bottom), a && a.textContent, document.querySelectorAll('.nav a[aria-current]').length,
                !!r && r.left >= 0 && r.right <= innerWidth && getComputedStyle(a).textDecorationLine === 'underline'] }"""))
        stays = await hand.evaluate("CSS.supports('overflow', 'clip')")
        drawn = await frames(hand)  # the mark comes with a frame, so there is none where nothing is drawn
        check("on a phone the sections stay at the top and the present one is marked", (not drawn or [m[2:] for m in menu] == [["Lock", 1, True], ["Timeline", 1, True]])
              and all(m[0] == 0 and m[1] < 50 or not stays and m[1] < 0 for m in menu), str(menu))
        await hand.set_viewport_size({"width": 660, "height": 360})
        await hand.wait_for_timeout(200)
        check("on a phone on its side the menu doesn't take room", await hand.evaluate("document.querySelector('.nav').getBoundingClientRect().bottom") < 0)
        for w, h in ((390, 660), (660, 360), (390, 660), (660, 360), (390, 660)):  # a sticky head crashed the WebKit of 2022 here
            await hand.set_viewport_size({"width": w, "height": h})
            await hand.wait_for_timeout(250)
        check("the page survives being turned again and again", await hand.evaluate("document.querySelectorAll('#vLog li').length") >= 9)
        await tap(".lens button[data-l=conv]")
        order = await hand.evaluate("['.lens', '.tv .stele', '#cvX'].map(s => { const r = document.querySelector(s).getBoundingClientRect(); return [r.top, r.bottom] })")
        check("on a phone the lens buttons, the drawing and the converter's sliders follow each other", order[0][1] <= order[1][0]
              and 0 < order[2][0] - order[1][1] < 120, str(order))
        small = await hand.evaluate("[...document.querySelectorAll('a, button, select, input:not([type=radio])')].filter(e => e.offsetParent"
                                    " && getComputedStyle(e).display !== 'inline' && e.getBoundingClientRect().height < 43.5).map(e => e.outerHTML.slice(0, 60))")
        check("touch targets are at least 44 px high", not small, str(small[:4]))
        await phone.close()

        # The notes: docs/PUZZLE.md in the site's own look, without a script
        said = await b.new_context(viewport={"width": 1280, "height": 900}, java_script_enabled=True)
        text = await said.new_page()
        noise = []
        text.on("console", lambda m: noise.append(m.text) if m.type == "error" else None)
        await text.goto(f"{URL}notes.html#the-four-odd-characters")
        await text.wait_for_timeout(300)
        source = (ROOT / "docs" / "PUZZLE.md").read_text(encoding="utf-8")
        found = await text.evaluate("""() => { const q = s => [...document.querySelectorAll(s)], ids = new Set(q('[id]').map(e => e.id));
            return {top: document.querySelector('#the-four-odd-characters > h3').getBoundingClientRect().top, under: document.querySelector('#the-four-odd-characters > h3 + *').getBoundingClientRect().top - document.querySelector('#the-four-odd-characters > h3').getBoundingClientRect().bottom, heads: q('article h2, article h3, article h4').length, menu: q('nav li').length, rows: q('tbody tr').length,
                lost: q('a[href^="#"]').map(a => a.hash.slice(1)).filter(h => !ids.has(h)), scripts: q('script').length, fonts: [...document.fonts].filter(f => f.status === 'loaded').length,
                words: document.querySelector('article').innerText.includes('asks those who were there')} }""")
        heads = len(re.findall(r"(?m)^##+ ", source)) - 1  # all but the table of contents, which is the menu
        rows = len(re.findall(r"(?m)^\|", source)) - 2 * len(re.findall(r"(?m)^\| -", source))
        check("the notes page has every part and every row of docs/PUZZLE.md", found["heads"] == found["menu"] == heads and found["rows"] == rows and found["words"], str(found))
        check("a link to a part of the notes lands there, and none inside leads nowhere", 52 <= found["top"] <= 110 and found["under"] >= 0 and not found["lost"], str(found))
        stays = await text.evaluate("""(async () => { const h = document.querySelector('#which-programs-fit > h3'), s = h.parentElement; s.scrollIntoView(); const a = h.getBoundingClientRect().top;
            scrollBy(0, 900); await new Promise(r => setTimeout(r, 100)); const b = h.getBoundingClientRect().top; scrollBy(0, s.offsetHeight); await new Promise(r => setTimeout(r, 100));
            return [Math.round(a), Math.round(b), Math.round(h.getBoundingClientRect().bottom), CSS.supports('overflow', 'clip')] })()""")
        check("in the notes the heading stays in view while its text is read, and then goes", stays[0] >= 53 and (stays[1] == 53 or not stays[3]) and stays[2] < 53, str(stays))
        check("the notes page runs no script and loads its fonts", found["scripts"] == 0 and found["fonts"] >= 2 and not noise, f"{found} {noise[:2]}")
        wide = []
        for w, h in ((720, 900), (400, 900), (280, 900), (390, 660), (660, 360), (390, 660), (660, 360), (390, 660)):  # the last ones turn a phone
            await text.set_viewport_size({"width": w, "height": h})
            await text.wait_for_timeout(200)
            if await text.evaluate("document.documentElement.scrollWidth > document.documentElement.clientWidth"):
                wide.append(w)
        await text.set_viewport_size({"width": 300, "height": 700})
        bar = await text.evaluate("document.querySelector('.top').getBoundingClientRect().height")
        check("the bar of the notes stays one line on the narrowest phone, so that it covers no heading", bar <= 54, str(bar))
        await text.set_viewport_size({"width": 390, "height": 660})
        cards = await text.evaluate("""() => { const t = document.querySelector('#pictures-and-programs > table'), c = t.querySelectorAll('tbody tr:first-child td');
            return [getComputedStyle(c[1], '::before').content, c[1].getBoundingClientRect().top >= c[0].getBoundingClientRect().bottom - 1] }""")
        check("on a phone a row of the notes' tables becomes a card, and nothing sticks out", not wide and cards[0] in ('"What was tried"', "attr(data-h)") and cards[1], f"{wide} {cards}")
        small = await text.evaluate("[...document.querySelectorAll('a, summary')].filter(e => e.offsetParent && getComputedStyle(e).display !== 'inline' && e.getBoundingClientRect().height < 43.5).map(e => e.outerHTML.slice(0, 60))")
        check("touch targets in the notes are at least 44 px high", not small, str(small[:3]))
        await said.close()

        # A link to a section lands there, although the page fills in above it while it starts
        for w, h in ((1280, 800), (390, 844)):
            led = await b.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce")
            off, shut = {}, []
            for part in ("dig", "lock", "treasure", "rabbit-hole", "workshop", "timeline", "theories", "open", "theory-second-key", "theory-exit"):
                there = await led.new_page()
                await there.goto(f"{URL}#{part}")
                # the page goes there again after every step of its start; the last one is over when the places with answers may be read out
                await until(there, "document.querySelector('#vSum').getAttribute('aria-live') === 'polite'", timeout=90000)
                for _ in range(10):
                    await there.wait_for_timeout(200)
                    top = await ask(there, "s => document.getElementById(s).getBoundingClientRect().top", part)
                    if 0 <= top <= 100:
                        break
                if not 0 <= top <= 100:
                    off[part] = round(top)
                if part.startswith("theory") and not (await there.is_visible(f"#{part}.here .fact") and await there.evaluate("document.querySelectorAll('.here').length") == 1):
                    shut.append(part)
                await there.close()
            check(f"links to a section or a theory land there at {w} x {h}", not off, str(off))
            check(f"a link to a theory opens and marks it at {w} x {h}", not shut, str(shut))
            await led.close()

        # Who comes with a link sees it at rest. The page grows above it while it starts, and Safari doesn't keep a visitor's place by itself: the others are told not to, either.
        # A second observer, made after the page's own, sees where things are right before the browser draws them
        rest = await b.new_page(viewport={"width": 390, "height": 660}, reduced_motion="reduce")
        await rest.add_init_script("""document.addEventListener('DOMContentLoaded', () => { document.documentElement.style.overflowAnchor = 'none'; window.seen = [];
            new ResizeObserver(() => seen.push(Math.round(document.getElementById('theory-exit').getBoundingClientRect().top))).observe(document.body) })""")
        await rest.goto(URL + "#theory-exit")
        await until(rest, "document.querySelector('#vSum').getAttribute('aria-live') === 'polite'", timeout=90000)
        seen = await rest.evaluate("seen")
        if len(seen) > 3:  # otherwise the browser draws nothing at the moment
            moved = [x for x in seen if abs(x - seen[-1]) > 3]
            check("the place a link leads to stays at rest while the page starts", 0 < seen[-1] < 120 and not moved, f"{len(moved)} of {len(seen)} times elsewhere: {moved[:9]}, at last {seen[-1]}")
        await rest.close()

        # A reload keeps the visitor's place, whatever the address says
        anew = await b.new_page(viewport={"width": 390, "height": 660}, reduced_motion="reduce")
        await anew.goto(URL + "#lenses")
        await until(anew, "document.querySelector('#vSum').getAttribute('aria-live') === 'polite'", timeout=90000)
        await anew.evaluate("document.querySelector('#workshop').scrollIntoView({behavior: 'instant'})")
        await anew.wait_for_timeout(500)
        async with anew.expect_event("load"):  # in Firefox Playwright's own reload() counts as a new visit
            await anew.evaluate("setTimeout(() => location.reload(), 0)")
        await until(anew, "document.querySelector('#vSum').getAttribute('aria-live') === 'polite'", timeout=90000)
        await anew.wait_for_timeout(400)
        place = await anew.evaluate("document.querySelector('#workshop').getBoundingClientRect().top")
        check("a reload keeps the visitor's place", abs(place) < 120, str(place))
        await anew.goto(URL + "notes.html")
        await anew.go_back()
        await until(anew, "document.querySelector('#vSum').getAttribute('aria-live') === 'polite'", timeout=90000)
        await anew.wait_for_timeout(400)
        place = await anew.evaluate("document.querySelector('#workshop').getBoundingClientRect().top")
        check("Back from the notes keeps it, too", abs(place) < 120, str(place))
        await anew.goto(URL + "notes.html"); await anew.goto(URL)  # the notes lead back to the page with a link, too, and then two steps back lie between
        await until(anew, "document.querySelector('#vSum').getAttribute('aria-live') === 'polite'", timeout=90000)
        for page in ("/notes.html", "/"):
            await anew.go_back()
            await anew.wait_for_url(lambda u, page=page: u.split("#")[0].endswith(page), timeout=30000)
            await anew.wait_for_load_state("load")
        await until(anew, "document.querySelector('#vSum').getAttribute('aria-live') === 'polite'", timeout=90000)
        await anew.wait_for_timeout(400)
        place = await anew.evaluate("document.querySelector('#workshop').getBoundingClientRect().top")
        check("and so do two steps back, over a second visit to the page", abs(place) < 120, str(place))
        # A long word in the meter's own box stays on the screen
        await anew.evaluate("(() => { const q = s => document.querySelector(s); q('input[name=pre][value=word]').click(); q('#cw').value = 'e943f7ddcf9ae051d98b9143365193ae8e60b8ffac522ff78f61cb7c3d1b9203'; q('#runBtn').click() })()")
        await anew.wait_for_timeout(300)
        wide = await anew.evaluate("[document.documentElement.scrollWidth, document.documentElement.clientWidth, document.querySelector('#mOut').textContent.slice(0, 12)]")
        check("a long word in the meter doesn't widen the page", wide[0] <= wide[1] and wide[2].startswith("“e943"), str(wide))
        # The right word opens the envelope while it is being typed: no press, so the answer has to come by itself
        await anew.evaluate("(() => { const k = document.querySelector('#key'); k.scrollIntoView({block: 'end', behavior: 'instant'}); k.focus({preventScroll: true}) })()")
        await anew.keyboard.type("Taproot", delay=50)
        try:
            await until(anew, "(() => { const e = document.querySelector('#res .pt'), r = e && e.getBoundingClientRect(); return !!r && r.top > 45 && r.bottom < innerHeight })()", timeout=10000)
            there = True
        except TimeoutError:
            there = False
        check("on a phone the open envelope comes into view while the word is typed", there, str(await anew.evaluate("[scrollY, (document.querySelector('#res .pt') || document.body).getBoundingClientRect().top]")))

        async def filled(page):
            await until(page, "document.querySelector('#vSum').getAttribute('aria-live') === 'polite'", timeout=90000)
            await page.wait_for_timeout(400)

        async def reload(page):  # in Firefox Playwright's own reload() counts as a new visit
            async with page.expect_event("load"):
                await page.evaluate("setTimeout(() => location.reload(), 0)")
            await filled(page)

        async def spot(page, selector):
            return round(await page.evaluate("s => document.querySelector(s).getBoundingClientRect().top", selector))
        # The link to the four characters changes the lens, and with it the length of everything above the link
        desk = await b.new_page(viewport={"width": 1280, "height": 950}, reduced_motion="reduce")
        await desk.goto(URL)
        await filled(desk)
        lost = []
        for page in (anew, desk):
            await page.evaluate("document.querySelector('.lens button[data-l=rooms]').click(); document.querySelector('#open').scrollIntoView({block: 'center', behavior: 'instant'})")
            await page.wait_for_timeout(300)
            await page.evaluate("document.querySelector('a[data-q]').click()")
            await page.wait_for_timeout(400)
            went = await spot(page, "#lenses")
            await page.go_back()
            await page.wait_for_timeout(600)
            if not (abs(went) < 130 and 40 < await spot(page, "#open") < page.viewport_size["height"] - 60):
                lost.append(f"{page.viewport_size['width']}: {went} {await spot(page, '#open')}")
        check("Back after the link to the four characters returns to it", not lost, "; ".join(lost))
        # In the treasure a column sticks beside the text, and says nothing about where the visitor is
        off = []
        for piece in (".fate li:nth-child(4)", "#burnOut", "#nodeBtn"):
            await desk.evaluate("s => { document.querySelector(s).scrollIntoView({behavior: 'instant'}); scrollBy(0, -130) }", piece)
            await desk.wait_for_timeout(300)
            was = await spot(desk, piece)
            await reload(desk)
            off.append(await spot(desk, piece) - was)
        check("a reload keeps the place beside a column that sticks", all(abs(x) < 30 for x in off), str(off))
        # A second press on the same link gives no event, and takes the mark of the step away
        for _ in range(2):
            await desk.evaluate("document.querySelector('.nav a[href=\"#lock\"]').click()")
            await desk.wait_for_timeout(250)
        await desk.evaluate("document.querySelector('#timeline').scrollIntoView({behavior: 'instant'})")
        await desk.wait_for_timeout(300)
        was = await spot(desk, "#timeline")
        await reload(desk)
        check("a reload keeps the place after the same link was pressed twice", abs(await spot(desk, "#timeline") - was) < 30, f"{was} {await spot(desk, '#timeline')}")
        await desk.close()
        # On a slow line people reload before the page has run for the first time. The link still counts then
        slow = await b.new_page(viewport={"width": 390, "height": 660}, reduced_motion="reduce")
        bare = lambda u: u.split("#")[0] == URL
        await slow.route(bare, lambda route: route.fulfill(status=200, content_type="text/html; charset=utf-8", body=html[:html.index("<script>")]))
        await slow.goto(URL + "#theory-exit")
        await slow.unroute(bare)
        await reload(slow)
        check("who reloads before the page has run lands where the link leads", 40 < await spot(slow, "#theory-exit") < 120, str(await spot(slow, "#theory-exit")))
        # ... and who starts to scroll before it has run would be thrown back to the top, if the page had noted the first screen as a place
        await slow.evaluate("(() => { scrollTo(0, 0); dispatchEvent(new Event('pagehide')) })()")
        noted = await slow.evaluate("Object.values(sessionStorage)")
        check("the first screen isn't noted as a place to go back to", "0" in noted and not any(v.startswith("[0,") for v in noted), str(noted))
        await slow.close()
        # A tab in the background gets its timers once a second at most, so the verification mustn't wait for one after each signature
        back = await b.new_page()
        await back.add_init_script("Object.defineProperty(document, 'hidden', {get: () => true}); const real = setTimeout; window.setTimeout = (f, ms, ...a) => real(f, Math.max(ms || 0, 250), ...a)")
        await back.goto(URL)
        await filled(back)
        took = int(re.search(r"Took (\d+) ms", await back.text_content("#vLog"))[1])
        check("in the background the verification doesn't wait for timers", took < 3500, f"{took} ms")
        await back.close()
        await anew.close()

        # Common laptops with and without the browser's bars, and a large phone on its side: the address and the end aren't cut off below the edge
        for w, h in ((1366, 625), (1366, 768), (1024, 768), (932, 360)):
            low = await b.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce")
            flat = await low.new_page()
            await flat.goto(URL)
            await ready(flat)
            for i, x in zip((9, 10, 11, 12), "wall nation drive smoke".split()):
                await flat.fill(f"#w{i}", x)
            await flat.evaluate("(() => { const e = document.querySelector('#deriveBtn'); e.scrollIntoView({block: 'center'}); e.click() })()")
            await until(flat, "document.querySelector('#match').textContent.includes('Match') && !document.querySelector('#deriveBtn').disabled", timeout=30000)
            await flat.wait_for_timeout(200)
            check(f"the derived address is in view at {w} x {h}", await ask(flat, inside, "#addr") and await ask(flat, inside, "#match"))
            await low.close()

        # Colour is never the only sign: the changed characters are underlined too, and Windows' high contrast mode keeps the lenses
        firm = await b.new_context(**({"forced_colors": "active"} if os.environ.get("BROWSER", "chromium") == "chromium" else {}))
        calm = await firm.new_page()
        await calm.goto(URL)
        await ready(calm)
        lines = await calm.evaluate("[...document.querySelectorAll('#lTab .hd')].every(e => getComputedStyle(e).textDecorationLine === 'underline')")
        paint = await calm.evaluate("""(() => {
            const see = (s, p) => getComputedStyle(document.querySelector(s))[p];
            return [see('#lTab .hd', 'color'), see('#lTab .ps', 'color'), see('#lTab span:not(.hd, .ps, .xx)', 'color'),
                    see('.lens [aria-pressed=true]', 'backgroundColor'), see('.lens [aria-pressed=false]', 'backgroundColor')] })()""")
        check("the lenses and pressed buttons stay readable in high contrast", lines and len(set(paint[:3])) == 3 and paint[3] != paint[4], str(paint))
        await firm.close()

        # The page for wrong addresses
        lost = await b.new_page(viewport={"width": 400, "height": 800})
        answer = await lost.goto(URL.rstrip("/") + "/no/such/page")
        check("wrong addresses get the 404 page", answer.status == 404 and await lost.inner_text("h1") == "Nothing is engraved here", str(answer.status))
        await lost.evaluate("document.fonts.ready")
        check("the 404 page uses the site's fonts and fits a phone", await lost.evaluate(
            "[...document.fonts].filter(f => f.status === 'loaded').length === 2 && document.documentElement.scrollWidth <= document.documentElement.clientWidth"))
        await lost.click("text=Go to the front page", force=not await frames(lost))
        check("the 404 page leads back home", lost.url == URL, lost.url)
        await lost.close()

        # What people do with a page: copy the drawing, reload, save it as it stands and open the copy
        again = await b.new_page()
        await again.goto(URL)
        await ready(again)
        taken = await again.evaluate("""(() => { const r = document.createRange(), s = getSelection(); r.selectNodeContents(document.querySelector('#heroTab'));
            s.removeAllRanges(); s.addRange(r); return s.toString() })()""")
        check("the drawing on the first screen can be copied", [l for l in taken.split("\n") if l.strip()][:19] == chain["rows"], repr(taken[:80]))
        await again.evaluate("(() => { const x = document.querySelector('#cvX'); x.value = 0.5; x.dispatchEvent(new Event('input')); location.reload() })()")
        await again.wait_for_timeout(1000)
        await ready(again)
        slid = await again.evaluate("[document.querySelector('#cvX').value, document.querySelector('#cvXo').textContent]")
        check("after a reload the sliders stand where their labels say", float(slid[0]) == float(slid[1].split()[0]), str(slid))
        with tempfile.TemporaryDirectory() as folder:
            whole = Path(folder) / "saved.html"
            # the copy already holds a full log, so mark it: the marked line goes when the script starts over
            await again.evaluate("document.querySelector('#vLog').lastElementChild.id = 'old'")
            whole.write_bytes(("<!DOCTYPE html>\n" + await again.evaluate("document.documentElement.outerHTML")).encode())
            await again.goto(whole.as_uri())
            await until(again, "!document.querySelector('#old') && document.querySelectorAll('#vLog .y').length >= 9", timeout=60000)
            twice = await again.evaluate("['#tray li', '#words li', '#museum li:not(.hd)', '#heroTab .tag', '#vLog .y'].map(s => document.querySelectorAll(s).length)")
            check("a copy saved as it stands shows nothing twice", twice == [20, 12, 17, 4, 9], str(twice))
        await again.close()

        # A browser in which the script can't start, here because of a mistake in it: the page says so, and nothing pretends to work
        small = await b.new_context(viewport={"width": 320, "height": 800})
        old = await small.new_page()
        await old.route(URL, lambda route: route.fulfill(body=html.replace("<script>\n", "<script>\n@", 1), content_type="text/html; charset=utf-8"))
        await old.goto(URL)
        dead = [e for e in await old.query_selector_all("main button, main input, main select, .stele") if await e.is_visible()]
        fits = await old.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth")
        check("when the script can't start the page says so and hides the tools", await old.is_visible(".stuck")
              and "too old" in await old.inner_text(".stuck") and len(dead) == 1 and await old.is_visible("#heroTab") and fits, f"{len(dead)} {fits}")
        await small.close()

        # With JavaScript off, as in Tor Browser's safest mode: the drawing and the story stay, and nothing pretends to work
        plain = await b.new_context(java_script_enabled=False, viewport={"width": 320, "height": 800})
        off = await plain.new_page()
        await off.goto(URL)
        drawn = await off.text_content("#heroTab")
        check("without JavaScript the drawing is on the page", drawn == "\n".join(data["rows"]) + "ABCE", drawn[:80])
        dead = [e for e in await off.query_selector_all("main button, main input, main select, .stele") if await e.is_visible()]
        check("without JavaScript no tool pretends to work", len(dead) == 1 and await off.is_visible("#heroTab"), str(len(dead)))
        check("without JavaScript the page says so and keeps the answer behind a click",
              await off.is_visible(".nojs") and not await off.is_visible(".nojs a") and not await off.is_visible(".stuck"))
        await off.locator(".nojs summary").click(force=True)
        check("the answer opens without JavaScript", await off.is_visible(".nojs a") and "wall nation drive smoke" in await off.inner_text(".nojs"))
        wide = await off.evaluate("[document.documentElement.scrollWidth, document.documentElement.clientWidth]")
        check("the page without JavaScript fits a 320 px phone", wide[0] <= wide[1], str(wide))
        await b.close()

    failed = [r for r in results if not r[1]]
    print(f"\n{os.environ.get('BROWSER', 'chromium')}: {len(results) - len(failed)}/{len(results)} passed" + ("" if failed else "  ALL PASS"))
    sys.exit(1 if failed else 0)


asyncio.run(main())
