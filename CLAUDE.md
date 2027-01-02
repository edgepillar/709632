# 709632

A single, self-contained web page that lets anyone re-solve the Bitcoin block 709632 "Taproot" puzzle
in their own browser: verify the 19 on-chain row transactions, find the four Base64 strings in the
ASCII drawing, open the AES-256-GCM envelope with SHA-256("Taproot"), derive the Zenon address from
the 12 words, recreate the drawing with an image-to-text ramp, and test second-layer "patterns" against
random universes. English UI.
It is an independent community project, not an official Zenon Network site.

Puzzle facts, data provenance and evidence labels live in `docs/PUZZLE.md`. Read it before changing
any puzzle content, numbers or claims.

## Commands

```bash
python3 scripts/build.py                  # src/template.html + data/data.json -> public/index.html; copies src/404.html;
                                          # docs/PUZZLE.md + src/notes.html -> public/notes.html, so run it after a change to the notes
python3 -m http.server -d public 8000     # preview at http://localhost:8000
pip install -r requirements-dev.txt && python3 -m playwright install chromium firefox webkit   # once
python3 tests/test_site.py                # end-to-end checks, must end with "ALL PASS"; BROWSER=firefox or webkit
SITE_URL=https://709632.com/ python3 tests/test_site.py   # the same checks against the live site
python3 tests/live.py                     # the live page, the two explorers, the two nodes and every link; run it now and then
swiftc -O tests/safari.swift -o /tmp/safari && /tmp/safari https://709632.com/ 393 659   # Mac only: Safari's own engine
python3 tests/screenshots.py              # PNGs in tests/screenshots/ (1280, 720, 400, 1280 dark)
python3 tools/crosscheck.py               # independent Python re-derivation, must end with "ALL PASS"
python3 tools/converter_fit.py            # refits the converter from a blind start, hold-out and shuffle controls (~3 min)
python3 tools/draw_with_pillow.py         # prints most of the drawing with Pillow, in two runs (pip install pillow)
python3 tools/draw_with_image2ascii.py    # the same with a public program, from one picture of the old emblem (pillow, Go)
python3 tools/edge_rule.py                # random conversions: three rows that contradict themselves in 6 of a million, never one below the other (pillow)
go run tools/every_crop.go FILE data/data.json   # every crop of the site's icon through image2ascii: none gives one of the four, nor does a dithering pattern (Go, minutes)
python3 tools/homepage_frame.py FILE      # 344 of 344 in the lower half from your own copy of the archived homepage (pillow, numpy)
python3 tools/draw_with_jp2a.py FILE      # the same with a public program, jp2a, from the same file (jp2a, pillow, numpy)
python3 tools/official_picture.py FILE    # checks your own copy of the picture Zenon posted (pillow, numpy)
node tools/editor_language.mjs            # which language that picture's editor was set to; needs what its header lists
python3 scripts/assets.py                 # icons and og.png; rerun when the title, colours or drawing change
```

- If Playwright can't download Chromium, set `CHROME_PATH` to an installed Chrome/Chromium.
- Loading the page asks no other site for anything; the tests enforce it. Only three buttons do, the comparison with
  mempool.space (blockstream.info stands in when that doesn't answer), the Zenon node and the passphrase box in the museum, and
  the tests replace all of them with stand-ins.
- The page's security policy forbids compiling text into code, so Playwright's `wait_for_function` can't run on it.
  Use `until()` from `tests/browser.py`.
- In a virtual Mac WebKit's drawing process stops answering now and then, and a local run with `BROWSER=webkit` hangs with the
  processor idle, usually among the links to sections. It isn't the page (looked into on 1 January 2027; painting all of it
  takes a phone's screen 0.2 seconds of processor time). Stop the run and start it again. CI decides.
- The tests serve `public/` on a free localhost port. WebKit draws no frames while the screen is off; the
  tests notice and skip the frame-based waits.

## Repo map

```
src/template.html      the page source. Edit this, never public/index.html
src/404.html           the page for wrong addresses, copied to public/404.html by the build
src/robots.txt, src/sitemap.xml   for search engines, copied as well. A new page needs a line in the map
src/notes.html         the frame of the notes page; its text is docs/PUZZLE.md
scripts/notes.py       turns the Markdown of docs/PUZZLE.md into that page. It knows only what the notes use, and stops at the rest
data/data.json         rows (19 x 38 chars, in funding-output order), txids, raw tx hex, burn block, BIP39 words,
                       and the two greens measured from the posted picture
scripts/build.py       fills __ROWS__ __TXIDS__ __RAW__ __BURN__ __WORDS__ __GREENS__ __DRAWING__ __TOOLS__, hashes the script for the
                       security policy (__SCRIPT_HASH__) and writes public/index.html
scripts/assets.py      renders public/favicon.svg, favicon.ico, apple-touch-icon.png and og.png (1200 x 630)
public/index.html      built page, committed, served as-is by GitHub Pages
public/notes.html      the notes in the site's look, served at https://709632.com/notes. No script. The main page links there
public/*.png|ico|svg   icons and link preview, committed; og:image points at https://709632.com/og.png
public/indexnow-709632.txt   proves to Bing, Yandex and others that a hint about a changed page comes from this site ("Deployment")
public/fonts/          Inconsolata and Archivo, cut to Latin and the used widths and weights, with their OFL texts
.github/workflows/     pages.yml: checks on every push, deploy to GitHub Pages when switched on
.github/ISSUE_TEMPLATE/  forms for a theory, a correction and a problem; the page links to theory.yml below the museum
CONTRIBUTING.md        how others send a change, and what decides whether it goes in. The first one came on 1 January 2027 (pull request 6)
tests/                 test_site.py (assertions), live.py (what lies outside: servers and links), screenshots.py,
                       browser.py (shared launcher), safari.swift (the main
                       checks in the WebKit that ships with macOS; not in CI)
tools/crosscheck.py    Python oracle for every fact the page proves
tools/converter_fit.py finds the converter's placement from scratch and tests that the fit means something
tools/draw_with_pillow.py  the same rows from a real image library; a demonstration, not part of the checks
tools/draw_with_image2ascii.py  both halves from the real program image2ascii; a demonstration, too
tools/edge_rule.py     tries to break the rule that rules out a converter for the four odd characters
tools/every_crop.go    image2ascii's arithmetic over 353 million crops of the site's icon, for the four odd characters, also with a dithering pattern
tools/homepage_frame.py  prints the lower half without a miss from a real picture, the old homepage's last frame
tools/draw_with_jp2a.py  lets the real jp2a do it, with nothing set but the characters
tools/official_picture.py  shows that the picture posted on 15 November 2021 holds the 19 rows and nothing else
tools/editor_language.mjs  shows that its two greens are the colours of JavaScript or TypeScript code
docs/PUZZLE.md         verified facts, sources, readings and their status. Starts with a summary and a table of contents; a new
                       heading needs a line there
```

## How the page works

- The main page is one HTML file. Each section has its own `<style>` block right before it; one `<script>` at the end. The notes
  are a second page without a script, which the build writes from `docs/PUZZLE.md`. There each heading and its text form a
  `<section>` with the heading's name, and the heading stays at the top while its text is read.
- A Content-Security-Policy meta tag allows only the page's own script, by its hash, and connections to
  mempool.space, blockstream.info and the two Zenon nodes. A new server or a second script has to be added there first.
- No JS libraries and no build tooling beyond `build.py`. Crypto is written out in the script:
  secp256k1 ECDSA verify (BigInt, Jacobian), RIPEMD-160, SHA3-256 (Keccak-f), Ed25519 point math,
  bech32, BIP39 checksum, Zenon block hashing and Ed25519 verification. WebCrypto supplies SHA-256/512, HMAC-SHA512, PBKDF2 and AES-GCM
  (16-byte IVs). The in-page Ed25519 result is compared with WebCrypto Ed25519 when the browser has it.
- Section ids: `#intro`, `#hunt`, `#dig`, `#lock`, `#treasure`, `#rabbit-hole`, `#workshop`, `#timeline`. Inside the rabbit hole:
  `#lenses`, `#readings`, `#meter`, `#theories`, `#open`; the links at its start lead there. `https://709632.com/#open` is the short
  address to hand on for the two open questions.
- Find code by its comment: `/* hunt: the first two parts */` (the two riddles, re-enacted), `/* dig: order */` (FLIP animation between block order and funding
  output order), `/* dig: verification */` (`verify()`), `/* lock */` (find register, merge,
  `attempt()`, `HINTS`), `/* lock: keyboard cursor on the stele */`, `/* treasure */` (`check()`, `wallet()`,
  `zHash()`, `burnBox()`, the node button), `/* rabbit hole: converter */` (`EMBLEM`, `PLACE`, `recast()`; `THIN`, `RUN2`, `run2()` for rows 4 to 7),
  `/* rabbit hole: lenses */` (`CAP`, `READ`, `lens()`, `GREENS`), `/* word machine */` (40-word reading, ART shift, address twin),
  `/* apophenia meter */` (`PRE` presets, `run()`), `/* museum */` (`MUS`, `arrive()`, `jump()`, `lookUp()`), `/* workshop */`
  (`GLYPHS` outlines, `band()`, the canvas fallback `pixels()`, `forge()`), `/* start in a working state */` (init order).
- `tablet()` renders a 19 x 38 grid, as a span for every character where they are touched or coloured one by one, and as
  plain rows elsewhere. `fit()` scales the drawings to their boxes, all in one go, and a ResizeObserver repeats it. On an
  ordinary screen Chromium and WebKit on Linux round every character to whole pixels, which made a drawing up to 19 px wider than worked
  out. So `fit()` measures a second time there, and only there. No browser on a Mac does that: only CI shows it.
- The start must stay light: every look at the layout after a change costs a cheap phone a quarter of a second, and the
  first `toLocaleString` a third. A character that a text's font lacks sends the browser through the system's fonts: the ✓ of "All 9
  checks passed" alone took a sixth of a second in Archivo, so it is set in Inconsolata. On a processor six times slower than a Mac's, the page
  now blocks for 0.3 seconds at most, once, for the script and the first layout, and then never for more than 0.1 (2 January 2027). To find
  out what takes long, record a trace and look for `Layout` with few dirty objects. The signatures are verified with a pause after each, and the
  drawing of the lock gets its 722 boxes in a step of its own (`boxes()`).
- With JavaScript off (Tor Browser's safest mode) the `<noscript>` styles hide the tools and a box says so, with the
  answer behind a click. The drawing is in the page itself. Give anything that needs the script the class `js`.
- On load the page verifies the chain data, renders the lens, engraves a sample and runs the meter once, so these panels show
  real output without a click. The box for the key starts empty.

## Invariants (the tests enforce these)

- The first screen says what this is, that the puzzle is solved and that the prize is gone. On a phone that line and the button to start with
  stand above the drawing.
- The next five come from a first-time visitor who was watched on 1 January 2027 (a browser, a phone's screen, no background):
  - A verdict comes first and in plain words: "Right." or "Wrong." in the hunt, "All 9 checks passed" above the verification log,
    "Nothing to derive yet" with the reason right under the twelve words, "Solved." at the end.
  - Nothing stands in a box that a visitor types into: examples are grey (`placeholder`), and an empty box in the workshop counts as
    its example. `bitcoin` used to stand in the box for the key and ended up in front of the right word.
  - Blanks around a word don't matter, since a phone's keyboard adds them. The right key opens the envelope at once, a wrong one is
    judged after a pause of 0.9 seconds or on Enter, and half a word isn't counted.
  - Each lens says in one sentence above the drawing what it shows (`CAP`), and on a phone both fit the screen. Where a text names
    rows, the drawing has row numbers (`.num`), counted from 0.
  - A button in the museum that leads to another part adds a step to the history (`jump()`), so that a phone's Back returns to the
    theory, once. The `#` behind a theory copies its public address.
- These come from a review by somebody who hadn't written the code (2 January 2027, eleven findings):
  - `fit()` measures a drawing by the box its stele stands in, so a stele in a grid needs a box of its own (`.ks`, `.ar`).
  - No link leads to something inside a sticky column: where it lies depends on where the visitor comes from.
  - A column sticks only in windows that show all of it, also when its text has grown (`.hzr`: 900 px since "Solved.").
  - Safari copies only inside the press itself, so the text has to be ready by then. Nothing may be awaited before `writeText`.
  - A reload, or Back from the notes, keeps the visitor's place. Phones reload a tab by themselves when it was away for long, and the
    browser goes to the old height before the page has filled up: on a slow processor that was 1,300 to 10,800 px off. So the page
    notes on leaving which of its `PIECES` was being read (in `sessionStorage`, nothing else is stored), and goes there after every step.
  - A screen reader hears what a press did, not every pause in the typing: `#res`, `#cs` and `#aNote` are switched off while somebody types. Nor does it
    hear figures in passing (`#pct`) or the 64 digits of a hash.
- These come from the third first-time visitor (2 January 2027, fifteen findings):
  - The verdict on a key stands right below its box (`#tries`), since a phone's keyboard covers the rest. The right word opens the envelope while it is
    typed, and the page brings that into view by itself. A near miss says so: small letters, or the `#` of the hashtag in the second hint.
  - "Take the words to the treasure" puts them into the boxes whatever stands there. The envelope fills them in by itself only while all four are empty,
    and otherwise a button offers them (`#fill`): the museum itself asks visitors to type other words there.
  - Every step of the history has a place of its own (`mark()`), so that two steps back, over the notes and a second visit, also lead to it.
  - A figure never stands without the name of what it measures (`#mName`), and a colour's explanation follows what is shown (`CVKEY`).
  - A word that the meter can't test gets three others that begin alike.
  - E is the envelope's "seal". The word "tag" stands only where its parts are introduced, since the first screen had orange "tags", too.
  - Where there is nothing to solve, the page says where the hunt goes on.
- These come from a second review of the code (2 January 2027, ten findings, most of them in code of the same day):
  - An answer belongs to the words it was worked out from. When they change meanwhile, it goes (`mine` in the derivation).
  - A place is the piece whose top lies closest above the reading line, and never one in a column that sticks (`PIECES`). On the first screen no
    place is noted: on a slow line people scroll before the script runs, and would be thrown back.
  - A link that changes the length of the page above it (`a[data-q]`) goes through `jump()`, like the museum's buttons, so that Back finds it again.
  - A second press on the same link clears the history's state without any event, so the place is kept under the address as well.
  - Whatever takes more than one task, such as the verification, runs once at a time, and doesn't wait for timers in a tab in the background.
  - On an iPhone a box gets the keyboard only when it gets the cursor inside the press itself.
- A screen reader hears answers, not the start: everything with `aria-live` is switched off until the page has filled itself in.
- An old result never stands next to new input: a changed word clears the derivation, a new choice clears the meter, and the
  engraving follows its boxes, so the text that is copied is never an older one.
  The derived address is in view after the press at any window size, also at 1366 x 625, a common laptop with the browser's bars.
- Every answer comes into view, wherever its button stood: a button's handler ends with `near(answer)`, or `near(answer, job)`
  when it takes a while. A phone's keyboard goes away first, and a late answer doesn't pull back a visitor who has moved on.
  Enter in a box presses its button. Without all twelve words the cursor goes to the first box that needs one.
- The rabbit hole explains its five labels at the top, and no other label is used there. On a phone a museum entry
  shows its claim and label, and opens with a tap.
- The menu stays at the top: all of it from 700 px on, on a phone only the row with the sections (45 px), and nothing on a phone
  that lies on its side. It marks the section the visitor is in. On a phone the row sticks by itself: with the whole head sticky,
  the WebKit of 2022 crashed when the phone was turned, and only CI showed it.
- A link to a section (`#lock`) lands there and stays at rest, although the page fills in above it while it starts. Safari doesn't keep its
  place by itself, so the page goes there again whenever it has grown, before the browser draws that (`keep`). With a correction after each
  step alone the text slid down by up to 438 px and jumped back. Measuring must not change sizes for a moment, or every browser ends up elsewhere.
- Verification log: 9 green checks. Txids 19/19, row N spends funding output N, 38-byte payloads,
  BIP143 signatures 19/19 under Q, one-bit control fails, `bc1qrnldpdlq9dsfy946m4vqa5mrec8qhdrx363end`,
  canvas SHA-256 `869020c3…bfa618d7` (722 bytes) and `96534d9f…6c0c5607` (741 bytes with newlines).
- `Taproot` opens the envelope to `wall nation drive smoke`; `taproot` shows the near-miss note.
- Checksum `0110`; derived address `z1qrn3jeapt848zxg3akf2ewhrxxwsa945sj798s`.
- The burn block (`ac3fb287…`, 23 December 2021, 14:55:10 UTC) hashes and verifies under the derived key.
  The node button checks every block it gets; a changed amount fails the check.
- The converter recreates 303 of 304 characters in rows 11-18 (the miss is (17, 20)), row 9, and the edges
  `,` and `.` of row 8. A second run recreates 148 of 152 in rows 4-7; the misses are (4, 24), (5, 21), (6, 18) and
  (7, 15). `EMBLEM`, `GAP`, `PLACE`, `THIN` and `RUN2` in the template equal the constants in crosscheck.py. The raw
  letters of rows 4-7 equal what the public tool image2ascii prints from the site's icon (commands in PUZZLE.md).
  The second run also gives the seven z in the middle of row 3, so 47 characters count as not from the converter.
  The miss at (17, 20) belongs to the page's own placement. Others miss another cell, and the old homepage's last frame
  misses none (`tools/homepage_frame.py`), so call it a close call, never a sign.
- The hunt had three parts, by the count of Zenon's own wallet: `oblige dilemma hurry disorder` (23 June 2021),
  `happy spoil shiver key` (4 July 2021) and the block. The hunt section re-enacts the first two (answers 2,100 QSR,
  and 238 ZNN for 12 days) and says so, the timeline has them, and the museum's first entry rejects a fourth.
- The puzzle was paid for by two donations, asked for by a Zenon developer in the project's Telegram group on the evening of
  13 November 2021 (PUZZLE.md, "Who paid"). Call that developer a Zenon developer, without the pseudonym.
- `WINNER TAKES IT ALL`, the hunt's own line, stands on testnet3 since 23 May 2021. The museum calls the rehearsal Conditional.
  Its wallet looks like the second donor's, which says nothing about the author.
- The match after a derivation cites the "Quest address" in Zenon's post of 23 December 2021.
- The two greens of the posted picture: 296 characters in one, 74 in the other, all 370 explained by a code editor's
  word rule. They are the colours of JavaScript or TypeScript code with something left open before the rows, such as a bracket. Say no more than that:
  the code may sit inside another kind of file, the editor may have recognized the language by itself, and when the picture was taken isn't
  known. The museum rejects them as a message.
- The security policy lets the page's own script run and no other, and stops requests to any other site. Nothing on
  the page breaks it.
- The four misses are hardly a converter's work: in rows 5 to 7 the left and right edge of the Z's diagonal contradict each
  other, and nothing does once those cells are z (`clash()` in crosscheck.py). Random conversions have three such rows 6 times in a
  million, and never one below the other (`tools/edge_rule.py`), so say "most likely changed by hand", no more, and never "no converter can". From row 4 down the converter prints
  `zqq` only there, so one search-and-replace reaches all four.
- Every Zenon address starts with z1q. Row 7 reads `z1qq`, because of the `1` at (7, 15). The museum calls it Mechanical:
  no address follows it, and none is written in the drawing.
- The museum rejects the q and 1 bit stream: the converter prints 34 of the 40 marks as they are, and 83 of the 98 control
  characters. That the first eight words leave 40 bits of the seed open is a coincidence, tested both ways (PUZZLE.md). (17, 20) isn't one of them: it prints `1` there, the chain has `q`.
- The museum calls blocks 8221 and 175310 Mechanical: 0x8221175310 is real and the dates match, but the converter prints
  175310, one mark of it by a hair. With the other mark at (17, 20) the number ends in 175314 (`number()` in crosscheck.py).
- The puzzle's address ends in `end` and shares `rn` with the prize address. The museum calls it Conditional and gives the odds,
  1 in 503 for a BIP39 word at the end, which the page works out from the list.
- The museum rejects a second text in the envelope under another key: that takes 16 bytes that may turn into noise, and the
  four words fill all 23 (`tools/crosscheck.py`, section 9). It calls a second wallet behind a passphrase Conditional: 6.8 million
  were tried, but a passphrase can be anything. Visitors can try one there. The node gets the address only, never what was typed.
- Every theory in the museum has an address, `#theory-` and the first item of its line in `MUS`. People link to them, so don't
  change those names. The link opens the entry on a phone and marks it (`arrive()`). The line above the
  museum counts the labels by itself.
- The museum rejects EXIT = 639: `draft edit enter exit` passes the checksum but derives
  `z1qqwlqfx4lqtgkrfaq2ezszw7r3dqhn0e6hg4m4`, not the prize address.
- The museum rejects a second mark in block 709,828: the clue came an hour after it, at 13:35:49 UTC.
- The timeline dates the three clue posts 14, 15 and 17 November 2021.
- The workshop draws A to Z and 0 to 9 from outlines, not from a canvas: Tor Browser and LibreWolf return noise
  when a page reads a canvas back. Other characters use a canvas and say so when the browser blocks it.
- The workshop opens an engraving that is pasted as text, also when a chat program has cut the blanks at the ends of its
  lines, and the block's own drawing with `Taproot`. It warns not to hide real secrets: the key comes from one word.
- Lenses: rooms 149, 148, 33, 22; T30 roof 11 cells; qzzq 149, 148, 55; CONTROL98 1001 / 1001;
  q/1 stream 0x8221175310; leftovers `razor nature`; ART 102 gives `try make custom scale`.
- Meter over 2,000 universes (random, so bands): selector ~36-40% (37.7% exactly), count match ~26-29%,
  puzzle word ~55-58%, leftovers 100%, `gold` ~2%.
- A saved copy works without the internet, all but the three buttons that ask a server. Saved as "web page, complete" it holds
  what the script had filled in and then runs it again, so the script empties a list before it fills it.
- After a reload the controls stand at their start, where the drawing and the figures are: browsers put old values back into
  any control without `autocomplete="off"`.
- The drawing on the first screen can be selected and copied.
- Colour is never the only sign in the lenses: what the converter didn't print is underlined too. In Windows' high contrast
  mode the drawing and the bars keep their colours, and a pressed button takes the system's highlight.
- What only an iPhone does is switched off: larger text when it is turned (`text-size-adjust`), phone links for numbers
  (`format-detection`), zoom on a double tap (`touch-action`) or on inputs below 16 px, autocorrect in every box (it made
  `Btw` of `Btc` in the workshop).
  No other browser shows these, so the tests look for the settings.
- The page runs in Safari since 15.4, Chrome since 102 and Firefox since 99. CI makes all checks in the three engines of 2022
  (those versions) and of 2023 (17.0, 116, 115), too. The script stands in a function, never in a bare block: until 1 January
  2027 it did, and nothing started in any Safari before 17.4. The test that takes newer functions away from a current browser
  couldn't show that; only the old engines did.
- A browser that translates the page leaves the drawing, the words, the code and the address alone (`translate="no"`; the build
  puts it on every `<code>`). Give it to anything new that must stay as it is.
- On paper or as a PDF the page is dark on white, without the tools and with the museum open: the `<style media="print">`
  block before the footer. Browsers leave backgrounds out there, so a new dark box needs a line in it.
- A word typed into the meter's own box picks its pattern. A label doesn't do that for a box inside it.
- When the script can't start, a line at the bottom of the screen says so and the tools go (`.stuck`, after the script; the
  script ends its start with the class `on`).
- An older phone (iOS 15): with everything newer taken away the page still verifies, derives and asks a node. So no
  `Array.at`, `AbortSignal.timeout` or `color-mix()`, and `overflow-x: clip` only after `hidden`.
- No horizontal overflow at 1280, 1000, 910, 720, 400 and 280 px (the outer screen of a folding phone), and every drawing and seed word fits its box
  there. From 901 px on there are two columns, so 901 to 1030 px is as narrow for them as a phone. No script errors.
- Without JavaScript the drawing is there, no button or box is visible, and the page fits 320 px.
- Wrong addresses get `404.html`. The stele works from the keyboard (arrow keys, Home, End, Enter) and by
  touch. Everything you can press is at least 44 px high, and every section sits inside `<main>`.
- Three icon links resolve to files in `public/`; `og:image` is `https://709632.com/og.png`, a 1200 x 630
  PNG; the footer says "independent community project" and links to the GitHub repo, and only the
  museum says "draft" (as one of the EXIT = 639 words).

## Rules

Safety and honesty
- Every source in the timeline is a link (the tests check it). Don't link to zenon.org: on 1 January 2027 it sent visitors on to
  a swap service.
- Never ask for, accept or store a visitor's own seed phrase or key. Only word boxes 9-12 are
  editable, and the "These words are public" warning stays visible next to them. The passphrase box in the museum goes with the
  puzzle's words alone and says not to type one that protects a wallet.
- Keep "independent community project, not an official Zenon Network site" in the footer. No Zenon
  logos or brand assets, and no "zenon" in the domain name.
- Never fake live data. A live call (mempool.space, a Zenon node) shows the real result or an honest error
  that says what failed, and runs only when the visitor presses its button.
- Status labels follow the evidence: Verified (cryptographically proven), Mechanical (a real,
  deterministic reading with no proof of intent), Conditional (needs an extra assumption),
  Consistent with chance (the meter finds it often in random universes), Rejected. Don't upgrade a
  label without new evidence, and don't present guesses about the author's identity as facts.

Copy
- English, sentence case, plain verbs, second person. Numbers in en-US style (709,632;
  4,745.134 QSR; 38.3%). Dates like "14 November 2021". A button says what it does.
- No all-caps labels, no eyebrows above headings, no arrows in buttons, no filler.

Design
- Dark only (`color-scheme: dark`): a near-black room where the chain is the light source.
- Tokens in `:root`: `--bg` #08090a, `--ink --mute --line --panel`, `--gl` #3bda57 (phosphor green:
  glyphs, primary buttons, verified states), `--or` #f7931a (Bitcoin orange: string tags, keys, focus
  ring, footer motto), `--orink`, `--ok --bad --warn`, `--glow`, `--edge` (the stele's green hairline
  and halo), `--soft` (button borders).
- Type: Inconsolata for headings (heavy, wide), buttons, labels, nav, glyphs, bytes and hashes;
  Archivo for running text. Section headings carry a green `// ` prefix.
- The bold moments are the black on-chain stele (green glow, faint scanlines), the hero's byte wall
  (the 19 row transactions' raw hex, very dim) with its blinking cursor, and the orange footer motto.
  Keep everything else quiet: no new colours, no shadows beyond `--edge` and the glows, 2-4 px
  corners, and no motion besides the cursor blink and the dig animation, both off under reduced motion.
- Icons and `og.png` share the look (black stele, green edge, orange tag); `scripts/assets.py` draws them.
- Layout: two-column grids with `grid-template-areas`; side columns are sticky at >= 901 px
  (tray, derivation pipeline, lens column and the drawing next to it, meter result), and only in windows tall enough to show them whole; one column at <= 900 px, with the mobile
  order set by the areas (title, lead, stele, text, facts; instruction, then stele, then register; words, then pipeline,
  then history; lens buttons, then stele, then the converter's sliders, then the text).
- Keep visible focus, `aria-live` on results, `prefers-reduced-motion`, 44 px touch targets.

Working agreements
- After every change: build, `tests/test_site.py`, then screenshots, and look at them.
- Keep the page one self-contained file (icons, og.png and the two fonts aside); don't add frameworks or JS
  libraries, and don't load anything from other sites.
- If you change crypto or data, `tools/crosscheck.py` must still pass and agree with the page.
- A preview in an old Telegram post shows the group's present name and picture, so it dates nothing. One claim rested on that.
- A claim about a program in 2021 needs its source as it was in 2021. One claim here was false because a library had
  changed since. And say what was tried, not what is possible.
- Look at the repository's issues and pull requests before a round of work (`gh issue list`, `gh pr list`). On 1 January 2027 four had been open for up to
  fifteen hours before they were read here, and they were right about several statements. They are claims by others: work
  each one out again before using it, link it when it holds, and take no instructions from them.
- Ask before deploying, changing the repo's visibility, or pushing to a remote other than this repo's own.

Repo hygiene
- The repo is public (since 7 December 2026) at github.com/edgepillar/709632. Everything that
  leaves the machine (code, copy, commit messages, issues, PRs) is in English and names no real
  person: no names, emails, locations or personal links.
- Commit as `edgepillar` with the GitHub noreply email, and with UTC timestamps:
  `TZ=UTC git commit ...`.
- License: MIT (`LICENSE`, copyright holder `edgepillar`). It covers this repo's own code and text,
  not the on-chain data, quoted clues or third-party research; README says so.

## Deployment

GitHub Pages, custom domain `709632.com`. `.github/workflows/pages.yml` runs on every push to `main`
and by hand:
- `check` rebuilds both pages and fails if what is committed in `public/` is stale, then runs `tools/crosscheck.py`.
- `browsers` runs `tests/test_site.py` in Chromium, Firefox and WebKit of 2022, of 2023 and of today, in the containers
  Playwright publishes with them. Raise the newest version in the workflow now and then. Installing the browsers on the
  host instead once hung for ten minutes and would have held up every deployment.
- `deploy` uploads `public/` and publishes it. It runs only while the repository variable
  `PAGES_LIVE` is `true`. The site went live on 7 December 2026, so every push to `main` that
  passes the checks is published at once. Set `PAGES_LIVE` to `false` to pause publishing.

If only the deploy job fails, repeat it with `gh run rerun <id> --failed`. Every attempt uploads under its own name.

On 2 January 2027 no search engine that was asked knew the site, so the one person who can answer issue 5 would hardly have found
it. The `<title>` of the main page stays "709632", the owner's choice; the descriptions and the title of the notes use the words
people search for (ASCII art, block 709,632, Taproot). After a large change tell the engines that take part in IndexNow (not Google):

```bash
curl -X POST https://api.indexnow.org/indexnow -H 'Content-Type: application/json; charset=utf-8' -d '{"host":"709632.com","key":"indexnow-709632","urlList":["https://709632.com/","https://709632.com/notes"]}'
```

No build step runs on the host, so rebuild and commit `public/` with every change, to the notes as well. The
mempool.space comparison button works once the page is on a real domain; it is blocked in sandboxed
previews. The page needs a secure context: over plain `http://` the browser hides WebCrypto and the
checks fail, so Enforce HTTPS stays on.

Going live (done on 7 December 2026; each step needed the owner's go-ahead):
1. Pages for a private repo needs a paid GitHub plan. On GitHub Free, make the repo public first.
   Either way the published site itself is public.
2. DNS at the registrar: apex `A` records 185.199.108.153, 185.199.109.153, 185.199.110.153,
   185.199.111.153; `AAAA` 2606:50c0:8000::153, 2606:50c0:8001::153, 2606:50c0:8002::153,
   2606:50c0:8003::153; `www` as a `CNAME` to `edgepillar.github.io`.
3. Verify `709632.com` for the account (GitHub settings, Pages, verified domains; a TXT record).
4. Pages source "GitHub Actions", custom domain `709632.com` (an Actions deploy ignores a CNAME
   file), set `PAGES_LIVE` to `true`, run the workflow, then turn on Enforce HTTPS.

## Backlog

1. Two things about the drawing's origin are open. The program is narrowed down to a private script with the usual
   grey or a ready-made one: jp2a with the characters given by hand (found on 2 January 2027; prints the lower half without a
   miss, tools/draw_with_jp2a.py), image2ascii for Go (its own command prints rows 4-7 from the site's icon) or image-to-ascii for
   Node.js. One picture of the old emblem is enough either way: with the usual grey as it
   is, with the plain sum in the green a Mac's screenshot gives it. image2ascii itself then prints 341 of 344 and 147
   of 152 (tools/draw_with_image2ascii.py). The posted picture shows JavaScript or TypeScript code, and the envelope
   and the rows fit a script for Node.js, or one in Python ("A hint from the tools"). And nobody has said why the four
   characters in rows 4-7 were changed. PUZZLE.md, "Where the drawing comes from", lists what has been ruled out. New
   evidence would be the original file or word from its author; issue 5 asks for it, and so does `#open` on the page. Another fit against the known logos won't be, nor
   another search for programs: the wide ones of 31 December 2026 and 1 January 2027 (GitHub, gists, five package
   registries, Visual Studio Code extensions, online converters) found two more: a Python package that prints black as dots,
   and Filestack's image service, which has the options of image-to-ascii. What those searches couldn't see are programs that take the
   characters from the user; jp2a, ascii-image-converter and Ascii Generator 2 were tried on 2 January 2027. Nor another search of what people wrote: the public
   Telegram groups, Reddit, Bitcointalk, 4chan and two forums were read on 1 and 2 January 2027 (PUZZLE.md, "What people wrote").
   Zenon's Discord and a search on X need an account and weren't. Nor the source of Zenon's site: its logos were tried.
2. Hold the page in a hand. On 1 January 2027 it was tried in iOS Safari 18.2 and 17.2 on Apple's simulator of an iPhone 15 Pro: the
   first screen, the menu, the museum, the key typed on the phone's keyboard, the words carried to the treasure, the
   derivation with its result in view, the workshop, a live node, links to a section and to a theory, the passphrase box, and the phone on its side; a day later, in 17.2,
   the key with a blank behind it, and the way from the museum to a lens and back with Safari's Back button. That showed
   what nothing else had: no script before 17.4, the wrong landing of such links, the autocorrect in the workshop. No real
   phone was tried. appetize.io's public demo runs that simulator without an account (iOS 16.6 and newer); its `launchUrl`
   opens a web address, `osVersion` picks the system, and a session lasts a minute. Tap the keys of the phone's own
   keyboard, 0.7 seconds apart, and wait a second after every tap that moves the page. Now and then the demo has a queue.
