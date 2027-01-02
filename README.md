# 709632

[![The 19 rows that transactions drew into block 709,632, with the four hidden strings marked](public/og.png)](https://709632.com)

A treasure map engraved into Bitcoin's Taproot block. Taproot began with block 709,632, on 14 November 2021.
In that very block, 19 transactions drew the emblem of Zenon Network, a cryptocurrency project, as ASCII art, row by row. Four
strings in the drawing hide, encrypted, the last four of the twelve words that opened a prize wallet. The first
eight came from two quests in Zenon's test wallet. Nobody found the last four in time: the prize was destroyed in
December 2021, and the puzzle was solved only in August 2026. This page lets you solve it yourself, in your own
browser.

Live at https://709632.com. It is an independent community project, not an official Zenon Network site.

## What's on the page

- **Hunt**: solve the first two parts, the riddles that gave words one to eight.
- **Dig**: rebuild the drawing from the 19 transactions and verify txids, payloads and signatures.
- **Lock**: find the four Base64 strings, weigh their bytes and try keys against the AES-GCM tag.
- **Treasure**: complete the 12 words, derive the Zenon address step by step, and check that the same
  key signed the prize's burn in 2021. One button asks a public Zenon node for the account's blocks.
- **Rabbit hole**: second-layer readings, an apophenia meter and a museum of theories, each with a label that says
  what it is worth and a link of its own. One of them takes your passphrase for a second wallet and looks it up. The first
  lens recreates most of the drawing with a stock image-to-text ramp, the last one shows the two greens in
  the picture Zenon posted.
- **Workshop**: engrave your own encrypted message in the same format, and open one that someone sent you. The block's own
  drawing opens there, too.

## What is new here

Earlier research solved the puzzle. This project adds:

- **The first eight words.** They came from two quests in Zenon's test wallet in June and July 2021, and the wallet
  itself counted three parts. The block is the third. Videos and an article of 2021 had said
  so, but later research lost track of them.
- **How the drawing was made.** It is the output of a stock image-to-text converter with its letters renamed. A public
  program prints rows 4 to 7 from the icon of Zenon's own site: 148 of 152 characters match. Another one, jp2a, prints the lower half without a miss
  from the old homepage. From one picture of the old
  logo, in the green a screenshot on many Macs gives it, the same program prints both halves.
- **Four characters that don't belong.** The two edges of one stroke contradict each other there. Of a million random
  conversions of the flat logos, six had as many such rows, and none had them one below the other. So they were most likely changed by hand. One search-and-replace
  reaches all four, and the `1` among them makes row 7 read `z1qq`, the way every Zenon address starts.
- **Who paid for it.** The evening before, a Zenon developer asked the project's public chat group for about a million sats
  to cover transaction fees. Two members sent them to the address that signed the drawing a few hours later. Members
  watched the drawing leave eight minutes before the block.
- **Who burned the prize.** The burn of 23 December 2021 is signed by the key that the twelve words derive.
- **The two greens in the posted picture.** They aren't a message. They are the colours a code editor gives to JavaScript and
  TypeScript, and to hardly any other language. The envelope and the rows' transactions fit a script for Node.js, or one in
  Python.
- **No second layer.** The converter explains most of the marks people read as code, and every search so far came back
  empty. The searches are listed, so nobody has to repeat them.

Details and sources are in [`docs/PUZZLE.md`](docs/PUZZLE.md), which the site shows at https://709632.com/notes.

## Run it

```bash
python3 scripts/build.py                 # writes public/index.html and public/notes.html
python3 -m http.server -d public 8000    # open http://localhost:8000
```

Tests:

```bash
pip install -r requirements-dev.txt
python3 -m playwright install chromium firefox webkit
python3 tests/test_site.py               # browser checks; BROWSER=firefox or webkit for the other engines
python3 tests/live.py                    # the live page, the servers it asks and its links
swiftc -O tests/safari.swift -o /tmp/safari && /tmp/safari https://709632.com/   # Mac only: Safari's own engine
python3 tools/crosscheck.py              # independent Python checks
python3 tools/converter_fit.py           # refit the converter from scratch, about three minutes
python3 tools/draw_with_pillow.py        # print most of the drawing with Pillow
python3 tools/draw_with_image2ascii.py   # print both halves with a public program; needs Go
python3 tools/edge_rule.py               # try to print the four odd characters from a flat logo
go run tools/every_crop.go FILE data/data.json   # the same with every crop of the site's icon; needs Go
python3 tools/homepage_frame.py FILE     # print the lower half without a miss from your copy of Zenon's old homepage
python3 tools/draw_with_jp2a.py FILE     # the same with a public program; needs jp2a
python3 tools/official_picture.py FILE   # check your own copy of the picture Zenon posted
node tools/editor_language.mjs           # which language the picture's editor was set to; its header says what it needs
```

## Check the live page

Save the page and your copy works without the internet, all but the three buttons that ask a server.

The page may run only its own script, which its security policy names by hash, and it can talk only to
mempool.space, blockstream.info and two Zenon nodes. To see that the live page is the one in this repo, compare:

```bash
curl -s https://709632.com/ | shasum -a 256
shasum -a 256 public/index.html
```

## Deploy

The page is one static file plus two fonts, so any static host works. This repo deploys `public/` to GitHub Pages
with `.github/workflows/pages.yml`, which first rebuilds the page and runs both test suites.

## Found something?

There is [a form](https://github.com/edgepillar/709632/issues/new/choose) for a theory that isn't in the museum yet, one for
corrections and one for problems with the page. Whatever can be checked by somebody else is welcome. [CONTRIBUTING.md](CONTRIBUTING.md)
says how to send a change, and what decides whether it goes in.

## Working with Claude Code

`CLAUDE.md` is the brief for the agent: commands, architecture, invariants and rules.
`docs/PUZZLE.md` holds the verified puzzle facts and sources.

## Credits

Puzzle research: TminusZ's Master Solve and the zenon-developer-commons puzzle folder, the HyperCore
One forum, and b10c's notes on F2Pool's first Taproot blocks. Links are in `docs/PUZZLE.md`. An outside
reader checks this repository in its [issues](https://github.com/edgepillar/709632/issues) and has corrected several statements.

## License

MIT, see `LICENSE`. It covers this repository's own code and text. Material that belongs to others
keeps its own terms: the on-chain inscription and transactions, the quoted clue posts, the BIP39
word list (BIP-0039) and the research summarized in `docs/PUZZLE.md` (see Credits). The fonts in
`public/fonts/`, Inconsolata and Archivo, are cut down from the originals under the SIL Open Font
License; its text sits next to them.
