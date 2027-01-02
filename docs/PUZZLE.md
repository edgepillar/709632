# The block 709632 puzzle: verified facts

What raw data can prove was re-derived from it (see `tools/crosscheck.py` and the page's own
verification log). The rest comes from the sources listed at the end, or from one-off searches and
fits whose scripts aren't published; they are described so that others can repeat them. When a
statement rests on a single secondary source, it says so.

## In short

- On 14 November 2021, 19 transactions wrote the emblem of Zenon Network into block 709,632, the first under Taproot's rules.
- The drawing is the third and last part of a treasure hunt. The first two parts gave eight words of a wallet. This one holds the
  other four, sealed with AES-256-GCM.
- The key is the SHA-256 of the word `Taproot`. The puzzle was solved on 1 August 2026. By then the prize was gone: it had been
  burned on 23 December 2021, with the key that the twelve words derive.
- The drawing is a picture of the emblem, turned into text by an ordinary converter, with the letters renamed.
- No second message is known. Most of the marks that people read as code are shades that such a converter prints.
- Two things are open: which program and picture made the drawing, and why four characters in rows 4 to 7 aren't what a converter
  prints there.

## Contents

- [In short](#in-short)
- [On chain](#on-chain)
- [Who paid: the evening before](#who-paid-the-evening-before)
- [The hunt had three parts](#the-hunt-had-three-parts)
  - [A rehearsal on the test network?](#a-rehearsal-on-the-test-network)
- [The solve](#the-solve)
- [The clue posts](#the-clue-posts)
- [The prize](#the-prize)
- [Where the drawing comes from](#where-the-drawing-comes-from)
  - [The converter](#the-converter)
  - [The renaming](#the-renaming)
  - [z, 1 and q](#z-1-and-q)
  - [The emblem](#the-emblem)
  - [The result](#the-result)
  - [A real picture without a miss](#a-real-picture-without-a-miss)
  - [Rows 4 to 7: a second run](#rows-4-to-7-a-second-run)
  - [A real tool and a real file](#a-real-tool-and-a-real-file)
  - [Row 3](#row-3)
  - [The four odd characters](#the-four-odd-characters)
  - [One picture is enough](#one-picture-is-enough)
  - [Does the fit mean anything?](#does-the-fit-mean-anything)
  - [A recipe with drawn logos](#a-recipe-with-drawn-logos)
  - [What kind of program](#what-kind-of-program)
  - [Which programs fit](#which-programs-fit)
  - [jp2a and the lower half](#jp2a-and-the-lower-half)
  - [A hint from the tools](#a-hint-from-the-tools)
  - [What this adds to earlier work](#what-this-adds-to-earlier-work)
  - [The size](#the-size)
  - [The posted picture](#the-posted-picture)
  - [What isn't known](#what-isnt-known)
  - [What it means for a second layer](#what-it-means-for-a-second-layer)
- [Second layer: readings and their status](#second-layer-readings-and-their-status)
  - [What was searched](#what-was-searched)
    - [Pictures and programs](#pictures-and-programs)
    - [Messages on the chains](#messages-on-the-chains)
    - [Keys and wallets](#keys-and-wallets)
    - [Readings of the drawing](#readings-of-the-drawing)
    - [What people wrote](#what-people-wrote)
  - [An address picked by hand?](#an-address-picked-by-hand)
  - [EXIT = 639](#exit--639)
- [Data provenance](#data-provenance)
- [Sources](#sources)

## On chain

- **Block 709632**, the Taproot activation block, mined by F2Pool on 14 November 2021 at
  05:15:27 UTC (the puzzle README's 00:15:27 is US Eastern time). It came about 18 minutes after the
  previous block.
- **Funding transaction** `dd3bbc563197a6cddc78ad4a432dc92ba9c207809fc10db7d2716937d27c5d4d`
  (block 709594, 13 November 2021, 23:51:41 UTC): 19 outputs of 75,000 sats each. It spends two donations that had reached
  the key at 22:16 (950,000 sats) and 22:54 UTC (500,000 sats), see [Who paid](#who-paid-the-evening-before). It is built the way wallet programs
  do it, unlike the rows (see [A hint from the tools](#a-hint-from-the-tools)).
- **19 row transactions.** Row N spends funding output N and has two outputs:
  - an OP_RETURN with exactly 38 bytes, which is row N of the drawing;
  - 69,240 sats back to `bc1qrnldpdlq9dsfy946m4vqa5mrec8qhdrx363end`, the P2WPKH of
    hash160 `1cfed0b7e02b609216badd580ed363ce0e0bb466` of
    Q = `0398cf668fe678cc6d8e2b20b5f574c9f398c7f031a1e91e9b85029e4cde597ad7`.
  - Fee 5,760 sats each, vsize 159, about 36 sat/vB. All 19 BIP143 signatures verify under Q.
- **Terminal transaction** `911dcb7435932f64215f8de4058186aef9bfd4356978c95830e77a38b9484083`
  spends the 19 change outputs and writes `ZENON NETWORK` (`6a0d5a454e4f4e204e4554574f524b`).
  Fee 1,008,000 sats, about 744 sat/vB. A miner counts a child together with its parents (CPFP), so the
  package averages about 255 sat/vB and stands at the front of the block. The rows didn't need that to
  get in: they paid more per vbyte than 1,910 of the other 2,022 transactions, and some of those paid 1 sat/vB.
  But it made sure, and nobody could know how full the block would be (see [Who paid](#who-paid-the-evening-before)). Bitcoin Core's way of filling a
  block, replayed on the block's own transactions, puts all 2,042 of them where they are. Without the terminal it puts the
  rows at 111 to 129, in the same order ([issue 3](https://github.com/edgepillar/709632/issues/3), worked out again here).
- **Order.** Inside the block the rows sit in txid order (internal byte order, which is how Bitcoin
  Core sorts a package's members of equal ancestor count), so the drawing looks scrambled there. The
  true order is the funding output index each row spends. The page's "Block order" view sorts by
  txid this way; recheck against an explorer if you change it.
- **Checked against the live chain** (mempool.space API, 7 December 2026): all 19 embedded raw hexes
  match byte for byte; the rows sit at positions 4-22 of block 709632 in exactly the page's "Block
  order", with the terminal at position 23; the terminal's 19 inputs spend the rows in row order
  (0-18); the terminal's weight is 5,419 (vsize 1,355, so 1,008,000 sats is about 744 sat/vB); the
  funding transaction is in block 709594 with 19 outputs of 75,000 sats; block 709632's timestamp is
  05:15:27 UTC, 18.2 minutes after block 709631.
- **Canvas.** 19 rows x 38 bytes = 722 bytes, SHA-256 `869020c3e598955bfc71244923c1fb557a5e0d4cadd89443012c8232bfa618d7`
  (matches the Master Solve). With a newline after each row: 741 bytes,
  SHA-256 `96534d9faf3b6260987939fdb6994cd5b97eed18a175b0620c4ea5256c0c5607`.

## Who paid: the evening before

The puzzle was paid for by donations, and the request for them is still public. On 13 November 2021 a developer of Zenon,
who wrote under a pseudonym, asked the project's Telegram group for money to cover transaction fees:

| UTC | What happened | Where |
| - | - | - |
| 21:57 | The request: "~1 million sats would be necessary to cover the tx fees" | [post](https://t.me/zenonnetwork/175744) |
| 22:00 to 22:06 | Every donation is welcome, Taproot is 48 blocks away, and what isn't used will be burned | [post](https://t.me/zenonnetwork/175745), [post](https://t.me/zenonnetwork/175753), [post](https://t.me/zenonnetwork/175763) |
| 22:11 | A member has sent 0.01 BTC. In the same minute Zenon's account counts down: ["Taproot activation in 47 blocks"](https://x.com/Zenon_Network/status/1459645118449950736) | [post](https://t.me/zenonnetwork/175767) |
| 22:16 | The first donation is mined in block 709586: 950,000 sats, 0.01 BTC less an exchange's fee. A member guesses that it will pay for some alien text in the Taproot block | [post](https://t.me/zenonnetwork/175792) |
| 22:17 | A link to that very transaction, `eac1d93c…` | [post](https://t.me/zenonnetwork/175798) |
| 22:39 | A link to the donation address: `bc1qrnldpdlq9dsfy946m4vqa5mrec8qhdrx363end`, the puzzle's | [post](https://t.me/zenonnetwork/175912) |
| 22:54 | The second donation is mined: 500,000 sats, `61a9906a…` | chain |
| 23:23 | The developer thanks for the donations | [post](https://t.me/zenonnetwork/176104) |
| 23:51 | The funding transaction splits them into 19 coins | chain |
| 04:57 | Block 709631 is mined. Whatever is sent before it could end up in it, so the drawing has to wait until now | chain |
| 05:07 | Members who watch the donation address see it send, and post its link | [post](https://t.me/zenonnetwork/176333) |
| 05:14 | A link to the terminal transaction, and a count: he sent 19 | [post](https://t.me/zenon_community/143058), [post](https://t.me/zenon_community/143060) |
| 05:15 | Block 709632 | chain |
| 05:39 | The developer thanks the community for making this possible | [post](https://t.me/zenonnetwork/176388) |

Two days later a member of the other group [told the story the same way](https://t.me/zenon_community/152056) to a newcomer.

The drawing went out about ten minutes after block 709631 at the latest, and at least eight before the next. That is what
the high fee was good for: the package had to be in the very next block, whenever it came.

So the puzzle's key was in the hands of Zenon's own people, which until now rested on the drawing and on the clues that came
later. It also explains the fee of the terminal transaction: 1,008,000 sats is the million of the request. The 307,560 sats
that were left stayed on the key until 26 January 2022. Then [they moved on](https://mempool.space/tx/cd7b40e5c7c62563a38a571e51f5e65d351be5369a8378a95715cb69aa8b69d1)
with 12,000 others, and a day later [into a payment with 843 inputs](https://mempool.space/tx/39a0ee08ef332c6e9a7d3b139d489f16c2c8c1d0f516adc14ce717790a056316).
So they were spent and not burned, as far as the chain shows; who got them isn't known ([issue 3](https://github.com/edgepillar/709632/issues/3)). [A collection](https://github.com/0x3639/mr.kaine-tg-messages) of 1,383
posts by the same developer, 2019 to 2024, has nothing else about the puzzle.

## The hunt had three parts

The block is the last part of a treasure hunt that began almost five months earlier. The first two parts were
quests in Syrius, the wallet of Zenon's test network. Solving one brought up a notification with four words
of a wallet seed. Two video guides from those days show the wallet's screen, quests and notifications included.

| Part | When | Riddle | Answer | Words |
| - | - | - | - | - |
| 1 of 3 | [23 June 2021, 12:10 UTC](https://x.com/Zenon_Network/status/1407672390994309123) | "Engines require high plasma. Fusion capacity: MAX_MONEY / 10000" | Bitcoin's MAX_MONEY is 21,000,000 coins; fuse 2,100 QSR | `oblige dilemma hurry disorder` ([video, 1:50](https://www.youtube.com/watch?v=xFs4vUY2Nys&t=110s)) |
| 2 of 3 | [4 July 2021, by 18:41 UTC](https://t.me/zenonquest/71) | A gold-plated copper record, its diameter in inches, and the element on its cover that tells its age. It opens with "Remember, the winner takes it all!" | Voyager's Golden Record: 12 inches, uranium-238. Stake 238 ZNN for 12 days | `happy spoil shiver key` ([video, 1:55](https://www.youtube.com/watch?v=_5Z-j9iawAE&t=115s)) |
| 3 of 3 | 14 November 2021 | "Look for the final piece of the puzzle in block 709.632", again with "The winner takes it all!" | The rest of this file | `wall nation drive smoke` |

- **It may have been announced early.** Zenon's article about the test wallet, [28 May 2021, 19:32 UTC](https://medium.com/@zenon.network/zenon-public-incentivized-testnet-overview-591db5fc9bc9),
  ends with "Hidden riddles and Easter eggs are awaiting to be discovered."
- **The wallet's quests hold no other riddle.** A community channel logged them in 95 posts, from 26 June to 27 August 2021.
  Two are marked "Treasure Hunt": [part one](https://t.me/zenonquest/43), which asks for the next ones as well, and
  [part two](https://t.me/zenonquest/71), labelled "Part 2/3". Whether the wallet hid anything outside its quests can't be checked:
  the test network's site is gone, and no copy of the wallet turned up.
- **Zenon counted the parts itself.** Both notifications read "Expand this notification to see one of the three
  parts that will lead you to the treasure." Three parts of four words make the twelve-word seed, and all three
  are solved. The hunt has no fourth part, and it needs no second message in the drawing.
- The community counted the same way. On 4 July 2021 someone asked if this was ["the second of three treasure hunt
  quests"](https://t.me/zenonnetwork/128107). On 14 November 2021 at 10:31 UTC, two hours before Zenon's first clue,
  someone saw the four strings and asked: ["the final four words of the treasure hunt ?"](https://t.me/zenon_community/143720)
- **People waited four months for the third part.** On 11 July 2021 the keeper of the quest log [expected it any
  Sunday](https://t.me/zenonquest/76) and reckoned with a seed of twelve words. On 2 November a member of the community group
  [doubted that it would come](https://t.me/zenon_community/125376). On 8 November, six days before the block, another
  wrote that the final clue would come ["before main net, they say"](https://t.me/zenon_community/133867). Nobody said
  who "they" were, and no announcement turned up.
- The Master Solve calls the origin of the first eight words an open question. These videos answer it, and so does an
  [article of 15 December 2021](https://medium.com/@coinselor/zenons-treasure-hunt-the-missing-4-words-c99cbef8c65)
  by a community member, which names both sets. All eight words stood on X on the first day of the puzzle already, in
  [a post of 14 November 2021, 21:53 UTC](https://x.com/crypto_culture_/status/1460002976907595779).

### A rehearsal on the test network?

On 23 May 2021 at 22:16 UTC, a month before part one, someone wrote `WINNER TAKES IT ALL` into Bitcoin's test network:
transaction [`55004f76…`](https://mempool.space/testnet/tx/55004f76f5dfb9935c7fee3575c780a4e70063072373811e80e40c5e443dafb0)
in testnet3 block 1,976,410. The hunt uses this line twice, in part two ("Remember, the winner takes it all!") and in the
first clue for the block. Zenon's first public use that turned up is part two, on 4 July 2021, so nobody can have copied
it from there. It may have been the puzzle's author, trying out how to write into Bitcoin. That is Conditional.

What speaks for it:

- **The line is rare on chain.** No other text has it in 365,001 blocks of testnet3 (8 October 2020 to 28 April 2022, about
  2,000 different texts typed by people). For the main network that isn't known: the public index of its texts leaves out
  everything under 20 characters, and only the weeks of the clues and the burn were read in full.
- **The timing.** Five days later Zenon's article promised hidden riddles, which may mean the hunt. The text's coins
  had come from what looks like a test faucet, two days before it. On 8 July, four days after part
  two, it sent what was left to an address that only collects, which looks like a faucet's return address.

What speaks against it: the line is a common saying and the title of a famous song, the wallet wrote nothing else, and
nothing ties its owner to the puzzle.

An earlier version of these notes called the rehearsal likely, because the wallet builds its transactions like one that paid
500,000 sats into the puzzle's key. That argument is gone: the payment was a donation (see [Who paid](#who-paid-the-evening-before)), so its
wallet says nothing about the author.

## The solve

| String | Where | Base64 | Bytes | Role |
| - | - | - | - | - |
| A | row 0, cols 7-30 | `BynQtpeUyWTXKGTrGhdV2Q==` | 16 | GCM nonce (IV) |
| B | row 1, cols 7-30 | `tVMd3L1CKM4wFmyxEEEUV2bY` | 18 | ciphertext, first part |
| C | row 2, cols 7-14 | `4Fdzw1k=` | 5 | ciphertext, wrapped tail |
| E | row 8, cols 7-30 | `vtv3f5aKY0jGQglP9a1AGw==` | 16 | GCM tag |

- B and C are one 32-character Base64 string that wrapped at 24 columns: 23 bytes of ciphertext.
- AES-256-GCM with key SHA-256("Taproot") (capital T) and the 16-byte IV gives
  `wall nation drive smoke`. Lower-case `taproot` fails the tag (it was suggested on the HyperCore
  One forum in March 2024).
- **The right idea came on the first day.** On 14 November 2021 at 16:48 UTC, four hours after the first clue, a member of
  the community group [described the solution](https://t.me/zenon_community/144742): AES, with the answer to the clue as the
  secret key. Two days later another had [tried taproot in all its spellings](https://t.me/zenon_community/152123), without
  saying on what. The puzzle was solved in August 2026.
- With the first eight words, `oblige dilemma hurry disorder happy spoil shiver key`, the four new ones give a
  valid BIP39 checksum, `0110`.
- Derivation: PBKDF2-HMAC-SHA512 (2,048 rounds, salt "mnemonic") -> SLIP-0010 ed25519 path
  m/44'/73404'/0' -> Ed25519 public key `6c0acefcdd655294d8fb7472517702b95f1f2170b359fbdf4766b0c5889a9f67`
  -> SHA3-256 -> 0x00 + first 19 bytes = `00e71967a159ea711911ed92acbae3319d0e96b4`
  -> bech32 with prefix "z" -> `z1qrn3jeapt848zxg3akf2ewhrxxwsa945sj798s`.
- The words are public. Anything sent to that address is lost; the page says so next to the boxes.

## The clue posts

| Posted (UTC) | Clue | What it points to |
| - | - | - |
| [14 November 2021, 12:39:24](https://web.archive.org/web/20211114123949/https://twitter.com/Zenon_Network/status/1459863534330957825) | "The key to #Bitcoin smart contracts is `_______`", then "Look for the final piece of the puzzle in block 709.632" | The key: seven blanks, `Taproot`. The data: block 709632 |
| [15 November 2021, 13:35:49](https://web.archive.org/web/20211115133618/https://twitter.com/Zenon_Network/status/1460240120309760010) | "Never doubt you can make history. You already have." with #Bitcoin, #Taproot and the drawing | The key again. The drawing shows the rows in funding-output order |
| [17 November 2021, 16:48:10](https://web.archive.org/web/20211117170905/https://twitter.com/Zenon_Network/status/1461013302369132544) | "Treasure hunt clue: Quantum computers can't break it." | A 256-bit cipher, AES-256 |

The times come from the post IDs and match the time fields in the archived pages. The first clue
came about 7 h 24 min after the block. The forum record dates the last one "Nov 12, 2021", which is
wrong.

Later posts from the same account:

| Posted (UTC) | What it says | Why it matters |
| - | - | - |
| [11 December 2021, 18:18:11](https://x.com/Zenon_Network/status/1469733266093588483) | "Be the first to find the missing words", or the "quest prize" burns on 21 December | The goal is the missing words. Nothing else is asked for |
| [21 December 2021, 12:37:31](https://x.com/Zenon_Network/status/1473271411192086533) | "Treasure Hunt is almost over!" | Opens the poll on the prize |
| [23 December 2021, 18:40:36](https://x.com/Zenon_Network/status/1474087562142785537) | "Quest address: z1qrn3jeapt848zxg3akf2ewhrxxwsa945sj798s"; the mystery "remains unsolved" | Zenon names the prize address, the one the twelve words derive |

The texts come from a public archive of the account (801 posts, March 2019 to November 2023, retweets left out);
the forum record quotes the first and the last. A keyword search through all of them, and a full read of October to
December 2021, found no mention of another message in the block.

## The prize

Nobody got it. 4,745.134 QSR waited in the prize wallet for the last four words, and they were burned on 23 December 2021,
with the puzzle unsolved.

- Zenon's genesis (24 November 2021) assigned the address 474,513,400,000 raw QSR units, that is
  4,745.134 QSR (go-zenon genesis file). The amount is no clue. Zenon's posts of 14 and 17 November give the prize as 4,745,134 PP, the
  points of its test network, and [a thousand points became one QSR](https://t.me/zenonnetwork/182108). Of the 14,088 addresses that got QSR in the genesis,
  3,158 have three decimals like this one, and 19 got more.
- **The genesis looks back at the puzzle's block.** Its ExtraData field is the hash of Bitcoin block 710,968 (23 November 2021,
  11:01:13 UTC), then "We are all Satoshi" and "Don't trust. Verify". With block 709,632 as number one, 710,968 is the 1,337th
  block under Taproot's rules; the plain difference is 1,336. Hackers write "leet" as 1337, so this may be a nod. It is
  Conditional: nobody has confirmed it, and a genesis had to name some recent block. A community group noticed it in
  October 2026. "We are all Satoshi" is also the last line
  of [a message that 145 addresses from Bitcoin's first months signed](https://github.com/bitcoin-dalla-teoria-alla-pratica/Bitcoin-in-Action/tree/master/Video%204%20-%20Satoshi%20e'%20morto%2C%20lunga%20vita%20a%20Satoshi%20-%20We%20are%20all%20Satoshi)
  in May 2020. Others use the saying, too: four texts on Bitcoin's chain from 2021 to 2023 have it. So it ties nobody to that
  message.
- The puzzle stayed unsolved. A community poll (21 December 2021) chose "Burn" with 201 of 375 votes
  (the same counts stand in the Master Solve and in [an archive of August 2024](https://raw.githubusercontent.com/ATSocy/Z-INDEX/5241634c8a891f090e0bd52e8ff7773de1fbeca1/knowledge-base/znn_twitter_archive/zenon_network_raw.txt)). The burn followed on 23 December 2021 at 14:55:10 UTC (`ac3fb287…`),
  with its counterpart at 14:56:10 (`c65cfdc5…`), both on Zenon's chain.
- **The burn is signed by the key the twelve words derive.** The burn block (`ac3fb287…`, block 2 of the
  account) carries an Ed25519 public key and a signature. The public key is `6c0acefc…889a9f67`, the one
  in "The solve". The block's hash, rebuilt from its fields, and the signature over it both check out
  (`tools/crosscheck.py`, section 7; the page does the same). So the words match a key that was in use in
  December 2021, long before anyone published them. Signing the block again with the words gives the same signature, byte for
  byte. Ed25519's standard leaves nothing to chance there, so nothing is hidden in it.
- The puzzle README dates the solve to 1 August 2026; the guide was added on 3 August. TminusZ's Master Solve (6 November 2026,
  174 pages, 8,024 sources) documents the search for a second layer and leaves it open.

## Where the drawing comes from

The drawing is the output of an ordinary image-to-text converter with its letters renamed. It fits two runs: one
for the lower half, one for rows 3 to 7. Someone then typed the four strings over it, filled in the bars and
touched up an edge.

### The converter

Lay the ZN emblem on the character grid, measure how much of each cell it covers,
and take that shade from the ramp `` .,:;i1tfLCG08@`` (15 characters, starting with a space). This ramp is a
stock one. It goes back to jsAscii of 2008, and a GitHub code search on 31 December 2026 found it in more than
3,000 files, most of them copies of three.js's AsciiEffect. The emblem's solid colour lands on the ninth step, `f`,
so a cell gets step `round(8 x coverage)`.

### The renaming

`f` and anything darker became `z`, `i` and `t` became `q`, and digits and punctuation
stayed. That is why `q` appears on both sides of `1`: the nine steps read `` .,:;q1qz``.

### z, 1 and q

Besides punctuation that leaves three characters, and every Zenon address starts with exactly these
three: `z` is the prefix, `1` separates it from the data, and `q` follows because an address's first byte is always
0 or 1. That may be why `z` and `q` were picked. Row 7 even spells it: `z1qq`, from column 14. It is the only `z1q` in
any row, and it is there only because of the `1` at (7, 15), one of the four characters that the converter doesn't print (see
[The four odd characters](#the-four-odd-characters)). No address follows it, and none is written anywhere in the drawing. Z and Q are also the
initials of the network's two coins, ZNN and QSR. No one has confirmed either reading.

### The emblem

On a grid of 50 x 80 units every bar is 10 units thick. The outline is
(0,0) (50,0) (50,10) (18,30) (50,30) (50,80) (40,80) (10,53.75) (10,80) (0,80) (0,30) (32,10) (0,10), with
a triangular hole (10,40) (40,40) (40,66.25). It was measured from the last frame of the animated logo on
the project's old homepage, archived in October 2021. The logo in the site's icon, in use since 2019, has thinner stems. The Master Solve
describes the same emblem as a file of its own: 501 x 800 pixels in the flat green (0, 247, 33), on the project's
server since at least 11 April 2019.

### The result

Run one has cells of 2.04 x 4.251 units and starts at (-13.67, -5.64). Run two has that thinner
logo, cells of 1.943 x 3.745 units, a start at (-8.115, -3.331) and a Lanczos filter instead of plain averaging.

| Rows | What the converter gives | Match |
| - | - | - |
| 11-18 | Run one: stems, diagonal, both gaps | 303 of 304 characters |
| 9 | Run one: a full bar | 38 of 38, not tuned for |
| 8 | Run one: the two edge characters, `,` left and `.` right. String E replaced the 24 between them | 2 of 2, not tuned for |
| 10 | Run one: a bar with 15 paler cells; the drawing has `z` there | row 9 again, letter for letter |
| 4-7 | Run two: the Z's diagonal, all but one character in each row | 148 of 152 characters |
| 3 | Run two again: the lower edge of the top bar, then the diagonal | the middle, `zzzzzzz`; the ends reworked |
| 0-2 | The top bar | replaced by strings A, B and C between `;` marks |

Run one's miss, `q` at (17, 20), is 70.7% covered; `1` starts at 68.75%. A version that averages whole
pixels instead of exact areas gets all 304. Which cell is missed depends on the placement: starts at (-13.63196, -6.12329)
and (-13.65500, -6.13736), with cells of 2.03830 x 4.28320 and 2.04104 x 4.28555, get 303 as well, print `q` there, and
miss (16, 25) or (16, 17) instead.

Rows 9 and 10 are the only two that are alike. So nobody had to type 15 letters: one line, pasted twice, gives row 10 as it is. An
outside reader pointed that out ([issue 2](https://github.com/edgepillar/709632/issues/2)).

### A real picture without a miss

The last frame of the old homepage's animation, as archived on 12 October 2021, prints every
character the converter can have made in the lower half: rows 11 to 18, row 9 and both edges of row 8, 344 of 344. It takes
exact areas, the usual grey and the nearest step, and nothing is redrawn or recoloured (`tools/homepage_frame.py`). The
grid has to sit just right, in cells of 15.507 x 32.4513 pixels from (666.324, 123.1233). (17, 20) lands on step 5.4991
there, and `1` starts at 5.5. With its outer edges moved by up to a fiftieth of a pixel one grid in thirteen does the same, and
with cells 0.0002 pixels lower it is a `1` again. So that cell is a close call and no sign. An outside reader found this placement and the two above ([issue 2](https://github.com/edgepillar/709632/issues/2)); they were worked out again here.

### Rows 4 to 7: a second run

With cells 1.93 times as tall as wide (2.08 in the lower half) the diagonal falls
exactly where the drawing has it, row by row. The four misses are always the same cells, in each of 342 placements
that do equally well: (4, 24), (5, 21), (6, 18) and (7, 15). They form a straight line just inside the diagonal's
right edge. The converter prints `z` there, the drawing has `q`, `q`, `q` and `1`. One-off controls: pushing each
row left or right by up to a column at random leaves at least 9 misses in 30 tries, and row ends dealt out at random
from those a converter makes leave at least 5. Flatter cells make the Z taller: its top bar is
2.6 rows high instead of 2.4, its diagonal 5.3 instead of 4.7. Why there was a second run isn't known, but the first one's own print
shows a possible reason ([below](#jp2a-and-the-lower-half)).

### A real tool and a real file

Rows 4 to 7 come out of a public program and a picture from the project's own site,
with nothing drawn and nothing tuned but the crop and the number of rows. The picture is `zenon.network/favicon/apple-touch-icon.png`,
archived on 12 October 2021, a month before the puzzle, and unchanged since June 2019: the logo in flat light green, #6FF34D, on black, 180 x 180
pixels (SHA-256 `c07fc90cc9a3a86d63b14a498d8dc970cbef919fa5d1513343dd3b1d49eacc78`). The program is image2ascii, with its default letters:

```bash
curl -L -o icon.png https://arquivo.pt/wayback/20211012141244id_/https://zenon.network/favicon/apple-touch-icon.png
python3 -c "from PIL import Image; Image.open('icon.png').convert('RGB').crop((23, 8, 167, 110)).save('crop.png')"
go run github.com/qeesung/image2ascii@v1.0.1 -f crop.png -w 38 -g 14 -c=false
```

Counting from 0, rows 4 to 7 of the output are `.:itfffffti,`, `,;1ffffffti,`, `,;1ffffffti,` and `,;tffffffti,`, in the
same columns as on the chain. Renamed, they match it in 148 of 152 characters: all but the four odd ones. This doesn't
prove that the author used this program, but it is the first real one that prints them from a real file.

It works without choosing a size, too, as an outside reader found ([issue 2](https://github.com/edgepillar/709632/issues/2#issuecomment-8296632314)). Left to itself, the program fills the terminal. In one of 22
lines, not on Windows, it makes 28 x 22 characters of `crop((38, 8, 144, 169))`, which is the emblem with a narrow border. With
four blanks in front these give the same 148 of 152, and `:1zzzzzzz` in row 3 where the drawing has it. One line more or
less, and the same crop gets 125 or 130.

### Row 3

The command above prints `,:,::::::::,,,:1fffffffti,` in row 3, columns 5 to 30. The drawing has
`.:1zzzzzzzzz.` in columns 18 to 30. So the leftover of the top bar on the left was blanked, `:1zzzzzzz` stayed, and
the end, which would have become `qq,`, is `zz.`. The seven z in columns 21 to 27 follow in each of 168 placements that
fit rows 4 to 7. The `:1` before them follows in only 6, so it isn't counted as explained. Apart from the 13 blanked
cells and the `.` at (3, 18), where the command prints a comma, all differences in rows 3 to 7 sit on the Z's right-hand
edge: two cells filled and a comma turned into a full stop in row 3, one cell thinned in each row below. That looks like
someone touching up an edge.

### The four odd characters

The `q` at (4, 24), (5, 21) and (6, 18) and the `1` at (7, 15) hardly came out of a converter, and that can be seen without
fitting anything. A
straight stroke in one flat colour has two edges, and a converter fades both alike: read inwards the steps rise, and
the right edge is the left one mirrored and shifted. In rows 5, 6 and 7 the two don't go together. One cell in from the `,`
the left edge has `;` where the right edge has `q`, so the right edge has to lie further out. Three cells in, the left
edge has `z` where the right edge has `q` or `1`, so it has to lie further in. Of the 28 pairs of edges in rows 4 to 7,
12 contradict each other. With `z` in the four cells none does, and neither does any of the 36 pairs along the N's
diagonal in the lower half (`tools/crosscheck.py`).

A filter that ripples or blurs can bend this rule. `tools/edge_rule.py` puts it to the test with random conversions of
both logos, with five filters and any brightness, contrast and borders between the letters. In a million pictures 6.5%
have one row like that, 1% have two, and 6 pictures have three. None has three below one another, as the drawing does.
It isn't impossible: an outside reader picked a cell width that moves the diagonal by three columns a row, and found a crop and a
contrast that do it ([issue 2](https://github.com/edgepillar/709632/issues/2)). That is a narrow corner. Of 20,000 settings close
to it, 15 do.

Eight things could bring the four out of a converter after all. No picture or program found with any of them gets past 148 of
152, unless something is fitted to the drawing:

- Shading. On the project's banners from 26 October 2021 the emblem fades towards the lower right, with lines of equal
  brightness parallel to the diagonal, and the grey weights 0.2126, 0.7152 and 0.0722 put the diagonal at step 7.5, the
  border between `t` and `f`. Fed with that shading, or with an even fade in any direction, a converter gains some of
  the four cells and loses others: 150 at best, with three of the four. That says nothing, because the same search gets 150
  and 151 when four cells of the left edge are changed instead. A darker band along the right edge would explain the three q's and get 150, but no
  logo found has one, and the `1` at (7, 15) is missed every time. The shaded emblem in the homepage's intro animation, 170 x 266
  pixels and archived in February 2022, misses 9 characters here and 30 in rows 11 to 18.
- Another cut of the same picture. `tools/every_crop.go` tries 352,775,010 of them with the site's icon and image2ascii's own
  arithmetic: every whole-pixel crop that keeps the emblem's full width and starts no lower than its top, and every number of
  rows from 8 up. The limits between the characters may lie anywhere. In 15,182 cuts the other 148 characters can all come
  out. In none of them can even one of the four be what it is on the chain. An outside reader found this first
  ([issue 2](https://github.com/edgepillar/709632/issues/2)), and other code found the same numbers here.
- Steps of uneven width. An outside reader let the eight limits between the characters lie anywhere and fitted them together
  with the crop ([issue 2](https://github.com/edgepillar/709632/issues/2)). Averaged over (22.61, 10.85) to (163.81, 109.48), the site's icon then prints the three
  q's, and only the `1` at (7, 15) is off: 151 of 152. For that the last limit has to fall into a gap of 0.09 out of 765
  between the four cells. All 152 can't be had from that icon by averaging: no crop within 8 pixels of the one above, with any
  limits at all, gives them. That was proved there, and again here with other code.
  A search here over five logo files and the outline above, with five filters, fractions of a pixel and any limits, says the
  same of the rest. With bicubic and Lanczos filters 148 is the most, and none of the four is among them. Averaging and the two
  softer filters can bring out the three q's, and averaging gets to 151. When all four are right, two others or more are
  wrong, and four or more once the values are rounded to the 256 shades a picture has. This was a search and no proof.
  With a filter that is softer downwards than across, the outside reader reports all 152 from the logo file of April 2019, which
  isn't at hand here. Two of its fitted limits lie 0.00002 apart, and rounding to 256 shades leaves 131. The same kind of search
  over eight pictures gets to 151 here.
- A rounding error that is passed on to the next cell, as in dithering. Nine such schemes explain three of the four at
  most and then lose three others. They do as well or better when the four marks are moved to other cells.
- Dithering by a fixed pattern, so that neighbouring cells have limits of their own. With one set of limits for even and
  one for odd cells, as on a checkerboard, 832 of the 352,775,010 cuts can give all 152, and 3,406 with four sets in a 2 x 2 pattern. But
  then row 3 can't keep the seven z in its middle: no cut allows both ends of them, (3, 21) and (3, 27). An outside reader
  found this, too ([issue 2](https://github.com/edgepillar/709632/issues/2#issuecomment-8298377494)), and `tools/every_crop.go` says the same.
- A letter of their own. Filters such as Lanczos overshoot just inside an edge, and image2ascii then prints `L` beside the `f` of
  a full cell. Somebody who turned `f` into `z` and the other letters into `q` would have made a `q` of it without meaning to. But the three
  q's would have to be the brightest cells of these rows, and they are in none of the 15,182 cuts (`tools/every_crop.go`). A search with both
  logos, two such filters and fractions of a pixel brings them level with others at best.
- Compression. Of 1,500 JPEG copies of both logos, 60 to 400 pixels wide and at any quality, the best miss the same four.
- A flat colour right on the border between `t` and `f`, where a ripple can tip a full cell. A single row like 5 or 6
  can come out that way just above the middle bar, but not three in a row: with brightness, contrast curve and
  background all free, the best is 148 again. The picture of the project's GitHub account, which was opened on 17
  November 2021, has such a green: (0, 231, 0) on step 7.44. It gets 146.

So a change by hand is the simplest explanation left, and four things fit it. It takes one search-and-replace: from
row 4 down, the converter prints `zqq` in these four places and nowhere else (`tools/crosscheck.py`), so turning it
into `qqq` reaches all four cells. Row 7 then needs one more change, from `q` to `1`. A single rule can do it all: put in place of each of these
`z` the character below left of it, as the converter printed it. With both crops above that is `q`, `q`, `q` and `1` (an outside reader, [issue 5](https://github.com/edgepillar/709632/issues/5#issuecomment-8297029689)).
Of the 30 whole-pixel cuts of nine rows or more that print the other 148 with the program's own limits, only three have that `1`, and 23
have a `q`. But the three are the same that print the `:1` of row 3 as well, so the drawing itself speaks for them. The rule
shows an order in which the changes could have been made, not that they were made that way. Row 3 may end in `zqq` as well,
depending on the crop, but its end was changed in another way. With the three q's the right edge becomes an even
staircase: `qqq`, `qqq`, `qqq` and `1qq` fill columns 15 to 26 without a gap, where the converter leaves one column
between the rows. Rows 5, 6 and 7 now consist of the same twelve characters: row 7 is row 6 with its `1` and a `q`
exchanged, which the Master Solve had noticed. And the `1` turns row 7 into `z1qq`.

The four also bring the q and 1 marks from 36, 24 q's and 12 ones, to 40, and the four strings hold exactly forty 11-bit
words. That looked like a choice, one mark for each word. Forty is also the number of bits that the first eight words leave open in a
12-word seed: 128 less 88. Neither leads anywhere: see [What was searched](#what-was-searched).

### One picture is enough

The old emblem does almost as well in rows 4 to 7. The last frame of the old homepage's
animation, in its own green and with the Lanczos filter, misses 5 at best: the same four and (4, 18). Cropped at whole
pixels, or redrawn from the outline above, it misses 6. That is too little to tell the two logos apart, so both halves
may come from that one frame.

### Does the fit mean anything?

Four numbers are tuned: x, y, cell width and cell height.
`tools/converter_fit.py` finds them for run one from a blind start, thousands of random placements, and tests them:

- Tuned on every other row, they predict 149 and 150 of the 152 characters in the rows left out.
- With the q's and 1's of rows 11 to 18 dealt out at random, 200 times, the best refit gets 300.
- Moving the emblem by a tenth of a column drops the match to 285.

### A recipe with drawn logos

Pillow, the Python imaging library, prints both runs (`tools/draw_with_pillow.py`): the
emblem in the green of the project's 2019 logo, (0, 247, 33), on black, shrunk in colour to one pixel per
character, turned grey, and mapped to the ramp with ordinary rounding. Its default bicubic filter gives 303 of 304
characters, row 9 and both edges of row 8; its Lanczos filter gives the 148 of 152. This shows a way to make the
drawing, not that it was made this way.

### What kind of program

The lower half narrows it down:

- It looks at the whole cell. With ordinary rounding, plain averaging, bicubic and Lanczos each get 303 or all 304.
  Programs that read only every other row, as jsAscii, three.js and ascii-camera do, get 293 at best. Rounding
  down or up instead costs three characters or more.
- One program is enough for both halves. With the 2019 green and the usual grey, Lanczos and bicubic get 343 of the
  344 characters in rows 11 to 18, row 9 and the edges of row 8. In rows 4 to 7 Lanczos gets 148, bicubic 147 and
  plain averaging 144 of 152. That is too close to pick a filter.
- The solid colour lies between steps 7.94 and 8.22 when the outline prints the lower half. The old homepage's last frame does
  it at 7.89, its own brightness.
- No logo file prints the drawing without a crop. 32 files were converted at every size that makes the emblem 20 to
  31 characters wide; the best gets 191 of the lower half's 208 characters. None of the 228 pictures in the archive
  of Zenon's posts does it at 38 columns either.

### Which programs fit

Apart from the many copies of AsciiEffect, the ramp is rare. It was looked for in these places:

- a GitHub code search, public gists, and 1,495 GitHub projects about pictures and ASCII that are older than the puzzle
- some 710 packages on npm, PyPI, crates.io, RubyGems and Packagist that had a version by then
- 414 older extensions for Visual Studio Code, because the picture Zenon posted is a screenshot of that editor. One
  carries ready-made text pictures in this ramp, none turns a picture into text with it
- the page code of 27 online converters. None of them has it. Some do the work on their own server, where the page code
  shows nothing, so those were tried or read by their samples: text-image.com prints `@&#BGP5YJ?7!~^:.`, manytools.org
  `@&%#(/*,.`, degraeve.com puts the colon before the comma and has a `j`, and ascii-art-generator.org offers what jp2a and
  libcaca do
- image services. [Filestack's](https://blog.filestack.com/an-api-to-convert-any-image-into-ascii/) has it: the samples in
  its article of January 2017 show `;i1tfLCG0` in this order, on black. It needs an account. Its options are those of
  image-to-ascii below, so it probably runs that program

A program need not contain the ramp, though. Some take the characters from whoever uses them, and then a search for the ramp
misses them. Three that were well known in 2021 were tried with it: jp2a, Ascii Generator 2 for Windows, and ascii-image-converter, which
the article of 15 December 2021 names as an example.

What a program makes of a picture decides:

| Programs | How they pick a letter | Fit |
| - | - | - |
| jsAscii (2008) and its copies, ascii-camera, ascii-pixels, ascii-img-canvas-nodejs | They read every other row | No: 293 of 304 in rows 11 to 18 at best |
| ascii-art, i2a, StringCamera, dialup-inc/ascii, ascii_movie | They round down, and i2a raises the contrast first | No: 333 of 344 in the lower half at best |
| asciify-image | It adds the transparency value to the brightness | No: black comes out as `;`. Without a background a half-covered cell keeps its full colour, so light shades go missing. Its version of August 2021 prints no punctuation from two such logos and some from the logo of April 2019 ([issue 2](https://github.com/edgepillar/709632/issues/2)), whose bars come out as `t` and not `f` |
| [ascii](https://pypi.org/project/ascii/) (2016, for Python) | Like image-to-ascii below, with Pillow's filter, but its ramp has no blank | No: black comes out as `.`. With a blank added, 339 of 344 in the lower half and 148 of 152 in rows 4 to 7 at best |
| A Go script in a [gist](https://gist.github.com/fan123199/3bf8d1e33af7086d318d40fbc25d2078) of 2018, with its proportions set for Visual Studio Code on Windows | Five points per cell, rounded down, and no blank in its ramp | No: 273 of 304 in rows 11 to 18 at best, even with a blank added |
| image2ascii (2018, in Go) and its ports; image-to-ascii (2014, for Node.js) has nearly the same rule but shrinks differently | Whole cells, the nearest step, brightness as red plus green plus blue | Yes: the light green of the project's icons lands on step 8.0 (7.9 in image-to-ascii, which costs it a few characters in the lower half) |
| [jp2a](https://github.com/Talinx/jp2a) (2006, in C), given these characters with `--chars` | Whole cells, the nearest step, the usual grey | Yes for the lower half: 344 of 344 from a real picture, with the number of rows it picks by itself ([below](#jp2a-and-the-lower-half)). Rows 4 to 7 need flatter cells than it makes: 145 of 152 at best from real files, 147 with the number of rows set by hand |
| [ascii-image-converter](https://github.com/TheZoraiz/ascii-image-converter) (2021, in Go), given these characters with `-m` | Lanczos, the usual grey, rounded down (worked out from its code) | No: 336 of 344 in the lower half at best, with the brightness left free. In rows 4 to 7 it gets to 148 |
| [Ascii Generator 2](https://sourceforge.net/projects/ascgen2/) (2005, for Windows), with this ramp typed in | A bicubic filter, the usual grey, the nearest step. By default it also stretches the contrast, sharpens and dithers (worked out from its code, with Pillow's filter) | Not with its usual settings: 136 of 152 in rows 4 to 7 and 325 of 344 in the lower half at best. With the sharpening switched off 147 and 343. Its dithering lightens every second cell like a chessboard, and the four odd characters all stand on one colour of it, but it brings out none of them |
| A script of one's own with the usual grey (0.299, 0.587, 0.114) | Whole cells, the nearest step | Yes: the green of the 2019 emblem lands on step 8.2 |

The usual grey has a real file for each half, taken as it is:

- Lower half: the last frame of the old homepage's animation, cropped to 590 x 675 pixels at (666, 128) and shrunk to
  38 x 21 characters with Pillow's box filter, gives 341 of 344. With a grid that needn't start on a whole pixel it gives all
  344 (see [The result](#the-result)). Crops of the same frame give 146 of 152 in rows 4 to 7.
- Rows 4 to 7: the splash screen of the project's 2020 desktop wallet, 300 x 400 pixels with the logo in
  (0, 243, 54), cropped to 210 x 169 at (55, 80) and shrunk to 38 x 16 with Pillow's Lanczos filter, gives 148 of 152:
  the same four misses.
- Both halves from one file of the right week: the title picture of a community member's
  [article](https://knowledgeiskey2017.medium.com/lets-explore-zenon-network-cf46d6a8d1ee), [posted in the community
  group](https://t.me/zenon_community/134711) on 8 November 2021, six days before the block. Telegram's copy has 746 x 416
  pixels and the old emblem in (2, 240, 24) at its left edge. With black added on the left, Pillow's Lanczos filter gives
  341 of 344 from 279 x 306 pixels at (-37, 5), shrunk to 38 x 20, and 147 of 152 from 267 x 214 at (-15, 13), shrunk to
  38 x 16. So the old emblem was still at hand that week. It doesn't show that this file was used.

The two programs with the plain sum, image2ascii and image-to-ascii, need the emblem with the thicker stems in a
lighter green for the lower half. A screenshot from a Mac can have it. Many Macs since 2016 have a display that counts
colours in a wider space, Display P3, and a program that doesn't know this reads the 2019 logo's green, (0, 247, 33),
as (113, 243, 80). Drawn in that green and shrunk with a Lanczos filter, the emblem gives 343 of 344 characters in the
lower half by image2ascii's rule and 342 by image-to-ascii's, and 147 of 152 in rows 4 to 7 by either. A real file for
it is the last frame of the old homepage's animation. With its own green, (2, 239, 24), rewritten to (109, 235, 75), it
gives, out of 344 and 152:

| Rule | Shrunk by averaging | Shrunk with Lanczos |
| - | - | - |
| image2ascii | 343 and 144 | 339 and 147 |
| image-to-ascii | 341 and 145 | 336 and 147 |

These are the rules, worked out in Python. The program itself does it, too: `tools/draw_with_image2ascii.py` draws the
emblem in (113, 243, 80), cuts the picture twice and runs image2ascii. It prints 341 of 344 characters in the lower
half, all but (8, 6), (14, 12) and (17, 20), and 147 of 152 in rows 4 to 7, all but the four odd ones and (4, 18).
From the last frame itself it gets 334 and 145. From the logo file of April 2019, converted the same way, it is reported to
print 342 and 147 ([issue 2](https://github.com/edgepillar/709632/issues/2)); that file wasn't at hand here.

So a ready-made program could have printed both halves from one screenshot. Copies like that may have been around: the light
green of the site's icon, (111, 243, 77), is within three steps of what a Mac makes of the 2019 logo, though no ordinary
colour converts to exactly that green ([issue 2](https://github.com/edgepillar/709632/issues/2)). The profile picture of [a trading group](https://t.me/znnotc) on
Telegram even has the old emblem in (113, 241, 82), zoomed in. Nobody knows how old that one is, because Telegram shows a
group's present picture in old posts, too. One thing speaks against a Mac: the posted picture was taken on Windows.

Without that shift, the emblem drawn with thicker stems in the icons' own light green gives 343 by image2ascii's rule
and 339 by image-to-ascii's, and image2ascii's own library gets 301 of 304 in rows 11 to 18. The nearest file in light
green is the logo of the project's block explorer, archived on 19 October 2021. It has the thicker stems, but its
green, (102, 255, 102), is brighter and lands on step 8.5: image2ascii itself gets 334 of 344 from it at best, in
1,440 crops around the best fit. Everywhere else the light green logo has thin stems: on the website, in the
explorer's small icon, and in the desktop wallet's vector drawing and its application icon of March 2019.

### jp2a and the lower half

jp2a is one of the best-known programs that turn pictures into text on a command line. Its own ramp is another one, so it was passed
over until 2 January 2027. Its version 1.1.0 of October 2020 was the current one when the puzzle appeared. From the last frame of the old
homepage's animation it prints the lower half without a miss, with nothing set but the characters:

```
jp2a --chars=" .,:;i1tfLCG08@" emblem.png
```

`emblem.png` is a cut of 1,212 x 746 pixels at (278, 107) from the frame, which has 1,920 x 1,080, on black. Nothing is recoloured. A width of 78 characters and a dark
background are what jp2a takes when nobody says otherwise, and it works out the 24 rows by itself. More than 1,600 other whole-pixel cuts of
the frame do the same. `tools/draw_with_jp2a.py` repeats it from your copy of the archived page.

The print shows what else was done to the drawing. It has another row at the bottom, and a row of dots, where the N's feet end; both
were left out. And its Z is uneven: from one row to the next it moves by three columns or by four, and its edges change. In the second
run every row lies exactly three columns further left than the one above. That may be why there was a second run.

The posted picture was taken on Windows, and a ready-made jp2a for Windows has existed since September 2006. That version, 1.0.6, reads JPEG files only, and
neighbouring cells share the pixel on their border. Its way gets 343 of 344 from JPEG copies of the frame, all but (17, 20) (run with
1.1.0, whose code for JPEG files is the same), and all 344 from the emblem drawn in the green of 2019 (worked out, not run).

The number of rows matters. The lower half's cells are 2.08 times as tall as wide, and in the cuts of this frame that print it
without a miss they lie between 2.066 and 2.094. Programs usually aim at 2. jp2a aims at 2 as well, but it spreads the picture over one row less than it prints, so
with n rows its cells come out 2 x n / (n - 1) times as tall, give or take the rounding: 2.07 to 2.09 for 23 to 30 rows. A script that cuts the number of rows down to a
whole number ends up there often, too. So this speaks for jp2a and doesn't prove it.

For rows 4 to 7 it has nothing new. Their cells are only 1.9 to 2 times as tall as wide, and jp2a makes them so only when it is told to.
It also rounds the borders between the columns to whole pixels, so columns three apart can be alike, and the four odd characters stand three
columns apart. In more than a million tries with small and large pictures, each improved step by step, that never brought out the four
with everything else in place: the best miss just those four again.

### A hint from the tools

Nobody has said how the puzzle was made, but each part of it carries traces of its tools:

- **The funding transaction** looks like a wallet program's: its lock time is the height of the block before it (709,593),
  its sequence is `0xfffffffe`, and its R values are short. Electrum works like that when replace-by-fee is off, and it can
  pay one address 19 times, which Bitcoin Core refuses. The last sweep of the key, on 26 January 2022, looks the same.
- **The 19 rows and the terminal** look like a script's. They carry version 2, lock time 0 and sequence `0xffffffff`, and 16
  of their 38 signatures have a long R value, so nobody looked for a shorter one. Nine common libraries were read in a
  version from before the puzzle, and three of them do exactly that when left to themselves: python-bitcoin-utils for
  Python, and bitcoinjs-lib and bitcore-lib for JavaScript. python-bitcoinlib, bit, bitcoinlib and pycoin start with version
  1, embit shortens R, as Bitcoin Core does, and btcd, for Go, asks the caller for the version. The fee of 5,760 sats
  decides nothing. It is 36 times 160, the size in vbytes rounded up, or 24 times 240, the size in bytes. And bitcore-lib, the only
  one of the three that works out a fee by itself, takes exactly that at 28,800 sats per 1,000 bytes, when the second output
  is the change (version 8.25.10 was run; [issue 3](https://github.com/edgepillar/709632/issues/3)). By default it would take 20,000.
- **The envelope** fits Python and Node.js. Both snippets print three strings of 24, 32 and 24 characters, like the ones in the
  drawing. With the puzzle's nonce they are the same strings. In Python, the library PyCryptodome does it with every setting
  at its default:

  ```python
  from base64 import b64encode
  from hashlib import sha256
  from Crypto.Cipher import AES

  cipher = AES.new(sha256(b"Taproot").digest(), AES.MODE_GCM)
  parts = cipher.encrypt_and_digest(b"wall nation drive smoke")
  print(*(b64encode(x).decode() for x in (cipher.nonce, *parts)))
  ```

  In Node.js, with nothing but its own library:

  ```js
  const crypto = require("crypto");
  const key = crypto.createHash("sha256").update("Taproot").digest(), nonce = crypto.randomBytes(16);
  const cipher = crypto.createCipheriv("aes-256-gcm", key, nonce);
  const text = Buffer.concat([cipher.update("wall nation drive smoke"), cipher.final()]);
  console.log(...[nonce, text, cipher.getAuthTag()].map(x => x.toString("base64")));
  ```

  A nonce usually has 12 bytes. PyCryptodome picks 16 by itself; in Node.js the programmer chooses, and 16 is a common choice:
  [an example](https://gist.github.com/AndiDittrich/4629e7db04819244e843) takes it since 2018, and in GitHub's code search of
  today it turns up a third as often as 12 in JavaScript and a quarter as often in TypeScript. Both hand out the tag apart from the
  ciphertext, while in Go and in browsers it is glued to its end.
- **The drawing** fits both as well. Pillow with the usual grey prints both halves (`tools/draw_with_pillow.py`). Its default
  filter gives 303 of 304 characters in rows 11 to 18 and 147 of 152 in rows 4 to 7, where its Lanczos filter gives 148. A
  script for Node.js that shrinks whole cells the same way prints the same. The ready-made ones come close:
  - image-to-ascii has this ramp, but shrinks pictures differently. Worked out from its code of August 2020, it gets 144 of
    152 characters in rows 4 to 7 from the site's icon with lwip, which averages, and 140 with GraphicsMagick, which takes a
    soft filter for files with a palette or with transparency, and Lanczos for others. A true-colour copy of the icon gives the 148. In the lower half it gets
    337 to 342 of 344 from the emblem drawn in a light green, depending on the filter and on the green.
  - Jimp, an image library in plain JavaScript, has no ramp, but a script of a few lines adds one. Its version of August
    2020 was run on the old emblem in the green of 2019, with the usual grey: 340 of 344 in the lower half and 144 of 152
    in rows 4 to 7, as with any plain averaging. Its own `greyscale()` weighs the colours otherwise (0.2126, 0.7152,
    0.0722). That puts the old green on step 9.8, which is too bright.
  - sharp, the usual image library of Node.js, shrinks a picture in two steps (whole pixels first, then Lanczos). Copied on
    the old homepage's last frame and the wallet's splash screen, that does no better: 147 at best in rows 4 to 7.
  - A web page can let the browser do the shrinking. Today's Chromium and Firefox did it with four real files and four drawn emblems,
    reading every row or every other row: 340 of 344 and 146 of 152 at best, and again none of the four odd characters.
- **The picture Zenon posted** the day after shows the rows in the colours an editor gives to JavaScript or TypeScript. "The
  posted picture" below shows how that can be told.

So one script could have made everything but the split and the touching up by hand. The picture speaks for JavaScript. For Python
speaks that its libraries need the fewest settings and that Pillow has a real file for each half. Neither is proof: whoever
took the picture need not have written the script, each of these libraries can be told otherwise, and image2ascii, which is
written in Go, prints rows 4 to 7 as well.

### What this adds to earlier work

The idea is old. An [article of 15 December 2021](https://medium.com/@coinselor/zenons-treasure-hunt-the-missing-4-words-c99cbef8c65)
says that the q's and the punctuation "were just generated automatically by the program", and names ascii-image-converter as an
example. It gives no ramp. The Master Solve of 6 November 2026 tests AAlib, ascii-image-converter and an
eight-step ramp with `q` above `1`. None of these gets more than 12 of the 40 `q` and `1` marks right, and the
document leaves the drawing's production open. The stock ramp gets 34, because its `i` and `t` stand on both sides
of `1` and both became `q`.

### The size

In the lower half the emblem's bars are exactly 24 full characters wide, plus a faint one at each end.
Sixteen bytes in Base64 take 24 characters, so strings A and E fill a bar from edge to edge, and so does B, the first
24 characters of the longer ciphertext.
The size was probably picked for that. How wide the source picture was isn't known: the drawing is 26 characters wide
with six blanks on each side, and those may be padding. In the lower half the emblem stands in the middle of the 26
columns, to a twentieth of a column. For the second run that can't be said: rows 4 to 7 are only a slanted stroke, which
looks the same when it slides along its slant, and placements that do equally well put the emblem on 26, 27 or 28 columns.
No picture at hand prints either half without a crop. 577 emblems in pictures from the chats, the posts and the archived
sites were converted whole, with any number of columns and rows, and the best get 287 of the 304 characters in rows 11 to
18 and 147 of 152 in rows 4 to 7. jp2a spreads the rows differently, so the larger ones were tried its way, too: 317 of the lower half's
344 characters at best with its own number of rows, and 144 of 152 in rows 4 to 7 with any. So somebody cut the emblem out, or used a file that isn't known.

### The posted picture

The picture in the post of 15 November is a tinted screenshot of a code editor. Its letters
are Consolas at 29.4 pixels on lines of 39.9 pixels: 2.1 times 14 and 19, which are Visual Studio Code's defaults on
Windows. They come in two greens, (59, 218, 87) and (59, 212, 87), too close for the eye. That is no code either: a
letter or digit that belongs to a word gets the first green, everything else the second, the way an editor colours
source text. The rule explains all 370 characters. `tools/official_picture.py` checks your own copy of the picture,
and that nothing else is stored in it.

The two greens even tell what kind of code it was:

- **The colours before the tint.** The tint cut red off at 59, green at 218 and blue at 87, and left darker values alone.
  That is `#3BDA57`, a green of the project's own site: its stylesheet of 12 October 2021 has it 72 times. The digit `1` comes in
  both greens, so the edges of the same shape can be compared: the words had a green of 220 where the rest had 212, with less
  red and more blue. That fits `#9CDCFE` and `#D4D4D4`, which the dark theme of Visual Studio Code gives to variables and to
  plain text. Skia, the engine that draws the editor's text, thins a letter's edge by its colour; worked back through its
  formula, the words had red near 154, green near 220 and blue near 255, and `#9CDCFE` is (156, 220, 254). The background was
  black, with no indentation lines. Pitch Black, a popular theme built on the dark one, looks like that (version 1.3.0 of
  20 October 2021).
- **The language.** Few languages have all their words coloured as variables. `tools/editor_language.mjs` colours the 19 rows
  with the editor's own rules of that month for each of its 60 languages. Only JavaScript and TypeScript give all 370
  characters the colour they have in the picture, and only once something is left open before the first row, such as a bracket. C# misses 73, R 77, Rust
  84, plain text 296, Python 305 and Go 308. In an editor that hadn't been updated since July 2021, C# fits as well; version
  1.59 of August changed its rules. Among the 128 languages of shiki, a collection of October 2021, two more do it: Apex, which
  belongs to Salesforce and needs no bracket, and Pug, which has JavaScript inside.
- **Something left open.** By itself, JavaScript takes the three words before a colon (rows 13, 14 and 16) for labels, and the theme
  gives those a third colour: 23 characters would differ. Not so after an open `(` or `[`, or after `import {` ([issue 4](https://github.com/edgepillar/709632/issues/4)); then all 370 fit. A plain `{` isn't enough, but the bare word `import` on the line
  before is, since the editor then waits for the rest of that statement. None of 3,326
  files in 525 theme extensions paints labels like variables. With JavaScript and TypeScript the result is the same in 13
  versions of the editor, from November 2019 to April 2022.
- **How the editor knew the language.** It can guess the language of a new file, and does so since August 2021. Its own model
  takes the rows for MATLAB (83%) and gives JavaScript 0.3%. With a script above them it guesses right: with 40 lines in 35 of
  40 scripts, with 10 lines in one (an outside reader noticed it, [issue 4](https://github.com/edgepillar/709632/issues/4#issuecomment-8298862896)). So there was more code above the rows than the picture shows, or the file's
  name said what it was, or somebody chose the language.
- **What is missing.** Rows without quotes are full of errors in JavaScript, and the editor underlines those in red. The picture has
  no trace of it. So the checking was off or not done yet, or the code sat where the editor doesn't check it, such as a block of
  JavaScript in a Markdown file. HTML, Markdown, PHP and other files with JavaScript inside give the same colours.

So the coloured text comes from JavaScript or TypeScript code, and somebody had put the rows there without quotes, after
something that was still open. A bracket is the simplest guess. When isn't known; the picture was posted on 15 November. Nobody has said whether the puzzle was made there.

### What isn't known

Nobody has said which of the programs that fit was used, whether both halves come from one picture, and why the four
characters in rows 4 to 7 were changed. The chain can't tell. [Issue 5](https://github.com/edgepillar/709632/issues/5) asks those who were
there.

### What it means for a second layer

The converter's q's, 1's and punctuation are shades of grey, so they can't
carry a message. It prints 83 of the 98 control characters and 34 of the 40 q/1 marks exactly as they are. What remains
are 15 marks: the close call at (17, 20), `q`, `q`, `q` and `1` in rows 4 to 7, four in row 3, and the six semicolons
around strings A, B and C. That is 24 bits at most. A 12-word seed needs 128.

## Second layer: readings and their status

The Master Solve has seven labels for evidence, among them Authenticated, Mechanical, Conditional, Rejected within
scope and Open. The page uses Verified / Mechanical / Conditional / Consistent with chance / Rejected, where "Consistent with
chance" means the apophenia meter finds the pattern often in random encryptions with the same key and
plaintext (only the nonce, and so the bytes, change).

| Reading | What it is | Status on the page |
| - | - | - |
| GCM roles of A, B+C, E | Proven by the tag | Verified |
| Converter | Rows 11 to 18 are converter output, and rows 4 to 7 all but four characters (see [Where the drawing comes from](#where-the-drawing-comes-from)) | Mechanical |
| Empty rooms | Blank cells joined 4-way: regions 149, 148, 33, 22. The 33 are the triangle in the N, the 22 the notch under its diagonal | Mechanical |
| T30 mirror | (r, c) -> (30 - r, 37 - c) puts the 22-cell lower room inside the 33-cell upper room exactly, leaving an 11-cell roof (row 11, cols 15-25). An N looks the same after half a turn, and the roof would face row 19, which the drawing doesn't have | Mechanical, explained by the emblem |
| qzzq move | Shifting rows 12-15, col 15 (q z z q) by (+3, -3) merges the rooms: 149, 148, 55. The four characters are where the N's diagonal crosses column 15 | Conditional |
| CONTROL98 parity | 98 control characters (punctuation, q, 1) -> 196 bits; SHA-256 of the first 192 bits starts 1001, and the last 4 bits are 1001. The converter prints 83 of the 98 | Mechanical, 1-in-16 odds |
| `z1qq` in row 7 | Every Zenon address starts with `z1q`, and this is the only one in any row, thanks to a `1` that the converter doesn't print | Mechanical; no address follows it |
| q and 1 stream | q = 0, 1 = 1 -> 40 bits 0x8221175310; 27 q's and 13 ones. The converter prints 34 of the 40 | Mechanical as a reading; rejected as a message |
| 40 marks, 40 missing bits | The first eight words hold 88 of the 128 bits of a 12-word seed, which leaves 40, one for each mark. Published in an [article of 25 December 2025](https://medium.com/@coinselor/zenons-treasure-hunt-part-2-4cc79155efe8), seven months before the solve | Rejected: no wallet made this way was ever used, and the marks don't hold the real answer, neither plain nor under any cover tried |
| Blocks 8221 and 175310, "321" | 0x8221175310 has no letter in it, so it splits into two block heights. 8221 was mined on 21 March 2009, 175310 at 02:21:20 UTC (3:21 one zone further east), and 3 years and 21 days lie between them | Mechanical. The digits alone are common, 1 in 10 for so few ones among the marks. The dates are rare: of 3 million random pairs, 10 match like that, whatever the date. But 175310 comes from rows 7 to 18, where the converter prints every mark, the one at (17, 20) as a close call. With the other mark there the number is 175314, mined at 02:36:37. Nor do the dates point at 8221: of the 50 blocks of 21 March 2009 (UTC) 36 lie 3 years and 21 days before 175310, and 8221 is the 27th of them. And 8221 isn't the only number that fits: with the one `1` among the four odd cells in another of their places it is 9220, 8320 or 8230, and 8230 was mined on the same 21 March. Even with the four odd cells left alone, swapping two marks in row 6 gives 8205 or 8209, and all three matches hold for them as well ([issue 2](https://github.com/edgepillar/709632/issues/2)) |
| Punctuation as words | `:` `,` `.` `;` as 00, 01, 10 and 11, 15 marks at a time: the first bits and the second bits each give a word from the wallets' list and a number up to 15. In row order the second bits of marks 31 to 45 give WALL and 15, and WALL is one of the four words | Consistent with chance: one drawing in six gives one of the four words somewhere. These marks are rows 12 to 15, which the converter prints by itself. In another Bitcoin drawing the same reader finds SMOKE ([issue 1](https://github.com/edgepillar/709632/issues/1)) |
| q count = E's last byte | 27 = 0x1b | Consistent with chance (~1 in 4 universes show some count match) |
| G3 kernel | E has exactly one byte < 18 (0x09) | Consistent with chance (37.7% of random tags) |
| 40-word reading (GLOBAL40) | 55 bytes = 440 bits = 40 BIP39 words, starting "already excess color connect" | Mechanical |
| Leftovers | The 22 bits left after 11-bit chunking give "razor nature" | Consistent with chance (100% of universes have two such words) |
| ART shift | Last entropy byte 102 = "art"; the last four word indices minus 102 give "try make custom scale" | Mechanical |
| Address twin | Both addresses start "qrn" after the separator; the q comes from the format, the first 11 bits of "qrn" are 7 = "abstract" | Conditional |
| `end` | The puzzle's own address ends in `end` (see [An address picked by hand?](#an-address-picked-by-hand)) | Conditional |
| ART IS ABSTRACT BY NATURE | ART, abstract, "By" at the start of A, NATURE from the leftovers | Conditional: the pieces are real, no rule joins them. The sentence itself stands in [an interview of 2017](https://besharamagazine.org/arts-literature/etel-adnan-an-artisan-of-beauty-and-truth/) with a painter who died on the day of the block. That was found after the reading, and the rows were signed by 05:15 UTC that morning |
| "C is a control field / timer" | C is just the wrapped ciphertext tail | Rejected |
| A second text in the envelope, under another key | AES-GCM doesn't forbid it: [texts sealed for two keys at once exist](https://eprint.iacr.org/2019/016). The Master Solve names an "authenticated second plaintext" among the things that would prove a second layer | Rejected. It takes 16 bytes that may turn into noise, and here the four words fill all 23. For a second text of printable characters someone would have had to try about 2^124 nonces and keys, and 2^91 for a key that fits but gives noise (`tools/crosscheck.py`, section 9). At their pace of 1 January 2027 all Bitcoin miners together make some 2^95 hashes a year |
| The twelve words with a passphrase | BIP39 lets a secret word or sentence turn the same twelve words into another wallet | Conditional: 6.8 million were tried and none leads anywhere (see [What was searched](#what-was-searched)), but a passphrase can be anything. Nothing in the clues asks for one |
| "Row order must be decoded from the art" | The order is on chain (funding output index) | Rejected |
| "Wallet and SHA-256 paths are falsified" (archive) | That is the actual solution path | Rejected |
| Fourth part of the hunt | The drawing hides a further stage | Rejected: Zenon's wallet counted three parts, and the block is the third |
| Block 709828 | An [essay from 2024](https://medium.com/@coinselor/the-real-zenon-enigma-88bcf10500d0) takes it for a second mark by Zenon, made in the minute of the second clue | Rejected: the clue came an hour after the block (13:35:49 against 12:35:39 UTC), and the block holds nothing of Zenon's |
| Two greens | The posted picture has letters in two shades; a code editor's rules for JavaScript explain all 370 | Mechanical as a reading; rejected as a message |
| EXIT = 639 | Cells 527, 563, 603 and 639 read as the missing words DRAFT, EDIT, ENTER and EXIT | Rejected (see below) |

The meter's default custom word, `gold`, nods to the Master Solve's FOLLOW GOLD reading. Much of the
older archive applies numerology to what are, cryptographically, random GCM bytes; treat any new
"pattern" as unproven until it beats the meter by a wide margin and has a rule that explains it.

### What was searched

One-off searches whose answer is yes or no: an address with a history, a key that matches, a tag that
verifies. Each had a positive control (the prize address, Q's address or the known solve) that did show
up. Everything else came back empty. The scripts aren't in this repo. Where the program behind the drawing was looked for stands
in [Which programs fit](#which-programs-fit).

#### Pictures and programs

| Where | What was tried | Result |
| - | - | - |
| Logo files, animations and banners, for rows 4 to 7 | 20 logo files, the frames of two homepage animations, the start-up animation of the Syrius wallet and the logos in 35 pictures Zenon posted from May to December 2021, any crop and cell size | With their own colours the site's icon and the wallet's splash screen come closest, with the four odd cells missing; the old homepage's last frame misses 5, and its glitch frames don't do better. The logos in the posts are 46 to 76 pixels high and too blurred: 11 at best. The 120 later pictures in the archive show no larger copy of that shaded logo. The pictures of its Twitter and Telegram accounts at the time are three-dimensional. The wallet's animation has the sharpest copy of the shaded emblem, 216 x 336 pixels, and gets 143 of 152 here and 318 of 344 in the lower half |
| More logo files | The coin's logo on five price sites (one of them also as archived in July 2021), and every ZN emblem in the 236 pictures that a web archive keeps from Zenon's sites: 16 emblems. Also the profile pictures of its accounts on GitHub, Telegram and YouTube, and the site's own logo of 12 October 2021, which fades from #6FF34D at the top to a half-transparent #4BD926. Any crop, three filters, the usual grey and the plain sum. And the [source of Zenon's site](https://github.com/zenon-network/zenon.network), public since 2022, with its whole history: 682 pictures, five further versions of the emblem among them, each with five ways to weigh the colours | The best get 148 of 152 in rows 4 to 7, without the four odd cells, and 338 of 344 in the lower half. Only the block explorer's logo has the thick stems. The five from the source get 148 and 323 at most. One of them fades from green to yellow and brings out three of the four when a full cell lies on the border between `t` and `f`, but then four others are wrong |
| Pictures posted in the chats | 5,716 pictures from the project's two public groups, from late May to December 2021 with gaps. A search by shape finds the emblem 301 times. The 194 that are wide enough were fitted to both halves: any crop, three filters, any brightness | 148 of 152 in rows 4 to 7 at best, without the four odd cells, and 343 of 344 in the lower half. A white logo on a photo prints three of the four, but it misses four other characters and is a month too late |
| Videos | The 27 videos and clips that Zenon posted from 11 May to 24 November 2021, frame by frame (10,352 frames), and the sound of the five that have any. Seven show a card with a pattern of 4 x 4 squares in three shades, fixed for the whole video: one for each rank and one for "PLLR #1". They were read as bits, base-3 digits and words, in every orientation | No frame that flashes up and nothing written in the sound. The patterns read no better than random ones |
| The posted picture (15 November 2021) | File structure, transparency, lowest bits, letter positions, colours. Zenon wrote about hiding encrypted data in the lowest bits of pictures in May 2022 | Two shades: the colours a code editor gives to JavaScript. One changed bit would have shown |
| Another text logo by the same team | 288 repositories about Zenon, 304 text files archived from its sites and the saved posts and chats, for text pictures of any size. A second one made with the same program could give it away | Only copies of this drawing |
| The raw output, before the letters were renamed | GitHub's code search for seven of its rows | Only in this repo |
| The four odd cells as overshoot | A sharpening filter makes cells just inside an edge a little darker, so the converter could have printed `L` there, which the renaming then missed | No: the darkest cells are one column further left. A coarse source picture, 12 to 128 pixels wide, doesn't explain them either, whether its edges are soft or hard stair steps: the best miss the same four. Of 280,917 coarse versions of the site's icon 2,792 do print `q`, `q`, `q`, `1` there, but then at least 15 other characters are wrong ([issue 2](https://github.com/edgepillar/709632/issues/2), repeated here) |
| One crop for both runs | The same cut of the picture, converted at two whole-number sizes | No evidence for it: the obvious choice, 26 x 20 and 27 x 23 characters, misses 12, and sizes picked at random miss 9 to 15 |

#### Messages on the chains

| Where | What was tried | Result |
| - | - | - |
| Block 709632 | All 2,043 transactions parsed, 171 OP_RETURN outputs read | Only the 19 rows and the terminal belong to the puzzle |
| Blocks 709828 and 709834 to 709836, before the second clue | All 9,757 transactions: OP_RETURN texts, Taproot spends, the puzzle's key and address | No text of Zenon's. Two Taproot spends without a message, in 709828 and 709836; within four steps they share nothing with the puzzle's wallet but a service address with 53,000 transactions |
| Texts anywhere on Bitcoin | A public index of the texts of 20 characters and more in blocks 560,000 to 829,999 (2019 to February 2024, about 871,000 entries), searched for Zenon's names and addresses, the block number and runs of z; blocks 660,000 to 712,999 also for the converter's raw letters | Only the puzzle's own rows |
| Short texts on Bitcoin | That index leaves out texts under 20 characters, and `WINNER TAKES IT ALL` has 19. So every readable OP_RETURN was read in blocks 709,500 to 710,300, the week of the three clues, and 714,866 to 715,621, the days of the deadline and the burn, and in 710,968, the block Zenon's genesis names | Only the puzzle's own |
| Another drawing by the same hand | The same index, for pictures made of rows: several lines in one block, mostly repeated characters. A second drawing with its letters left alone would give the program away. The filter finds the puzzle | Four others in 270,000 blocks: an advertisement, a framed poem and two memorials, all built in other ways and without the ramp |
| A rehearsal of the rows on the main network | Every block of the 26 days before, 705,600 to 709,629, for the rows' exact build: version 2, lock time 0, every sequence `0xffffffff`, a readable text and the change back to the key that signed. In the puzzle's own block the filter finds all 20 transactions | 38 texts from four keys of other people, nothing of Zenon's |
| Bitcoin's test networks, every block | signet from its first block to 20 November 2021 (64,952 blocks) and testnet3 from 8 October 2020 to 28 April 2022 (365,001), fetched from ordinary nodes: the rows, the converter's raw letters, every readable text and anything that looks like a text drawing. From May to November 2021 also the puzzle's skeleton, whatever its texts: equal outputs to one address, spent with a text each and gathered by a last transaction with a text. The same readers find the 19 rows and the skeleton on the main network | No row, no draft of the drawing and no such skeleton. Several drawings by other people, and one line of the hunt (see [A rehearsal on the test network?](#a-rehearsal-on-the-test-network)) |
| A message in ASCII on BNB Smart Chain | On 20 November 2021 a member wrote that the developer had sent an attacker "an ascii message". A drawing would have been a second sample. All 13 transactions of the address that made the first wrapped ZNN contract were read, and every readable text in the 1,401 blocks before that post | Two plain texts to the attacker, no drawing |
| Zenon's own chain | Every block from its start on 24 November 2021 to 3 January 2022, 330,000 momentums with 197,751 account blocks, from two public nodes: all readable text | No payment between two people carries a message. 35 tokens and some 60 pillars got names, none about the hunt |
| Another puzzle on the chain | Two texts of 25 October 2021 are steps of some web puzzle: `nexturl: /electrumseeds, secret3: maddog` in block 706,528 and `reverse(concat(/pets, secret3))` in block 706,532. Their coins were followed two to four steps back and forth | They were written straight from a wallet and share no address with this puzzle |
| The coins around the puzzle | The change of the second donor's wallet and what was left on the puzzle's key, followed until they reached a service | No other message |
| The prize account | All 13 blocks | Genesis, the burn, 11 token transfers received in August 2026; no messages |

#### Keys and wallets

| Where | What was tried | Result |
| - | - | - |
| Address of Q | All 25 transactions | Funding, puzzle, one stray payment, final sweep; no other data |
| Key Q | 800 derivations from the 12 words; 112,000 from ten phrases of the hunt with 14 passphrases, the usual way and Electrum's, since a wallet like Electrum held the key; the AES key; the Zenon key; 65 phrases under 5 hash functions | No match. A key planted among the 112,000 was found |
| Signatures of Q | 42 signatures compared for a repeated nonce | 42 different r values |
| Keys of Bitcoin's first blocks | 21,957 of them: the blocks of the early miner known as Patoshi ([a public list](https://github.com/bensig/patoshi-addresses), heights 3 to 49,973), blocks 0, 1 and 2, and the old alert key. Looked for as keys and as addresses in every byte of block 709,632 and of 710,968. Also among the 42 r values, and as the origin of Q: 58,540 guesses for a number that was added, subtracted or multiplied, and the usual Taproot tweak | None of them signs anything, and none leads to Q. Two payments of up to 1,000 sats went to the addresses of blocks 0 and 9, which takes no key. Their coins, followed back four steps, don't touch the puzzle's wallets. A number that nobody can guess would stay unseen |
| Block 8221 as one of Patoshi's | The same list, and the counters in the coinbases of blocks 8190 to 8260 | It isn't one, and neither is 8230. The low byte of 8221's nonce is 0, which that miner used as well. But its extra nonce, 230, continues the count of someone else, 220, 222, 227, 230, 235 and 237 in blocks 8211 to 8228, and Patoshi found nothing between 05:05 that day and 01:10 the next |
| Bitcoin's test networks, addresses | 43 addresses of Q, of the 12 words and of the envelope key on testnet3, testnet4 and signet | Never used, so no rehearsal with these keys |
| Strings A and E, GCM internals (hash key, counter blocks, key stream), hashes of all of them | Used as wallet entropy and as raw private keys: 218 Bitcoin and 112 Zenon addresses | Never used |
| The 12 words elsewhere | Bitcoin (BIP44, 49, 84, 86), Ethereum and BSC addresses; Taproot outputs of Q tweaked with puzzle data | Never used |
| The 12 words with a passphrase | 6,842,400 passphrases: the puzzle's words and names, what Zenon and one of its developers wrote, every stretch of the drawing's rows and columns, 668,000 dictionary words and dates, the numbers to 999,999, everything of up to three characters, and one or two words from the wallets' list. Three Zenon accounts for each, compared with 15,243 addresses from the genesis and the chain's first six weeks. For 2.7 million also the first Bitcoin keys, compared with Q. The first addresses of the 15,790 likeliest were also looked up on Zenon, Bitcoin, Ethereum and BNB Smart Chain as they are today | Only the prize wallet, which has no passphrase. A planted one was found. Zenon's own software [makes the seed without one](https://github.com/zenon-network/znn_sdk_dart/blob/26810aff/lib/src/wallet/keystore.dart) |
| The 12 words, other accounts | Two million accounts on Zenon's path, compared with the same addresses. 1,033 of them, 0 to 999 and the puzzle's own numbers, were also looked up. Six million Bitcoin keys on the usual paths, compared with Q | Account 0, the prize wallet, is the only one ever used |
| A second wallet, by brute force | 72,267 seeds: every stretch of 128 to 256 bits in the strings, in any order and direction, the 98 control characters under every two-bit code, and hashes of 147 versions of the drawing. Compared with the 14,130 addresses in Zenon's genesis, and the first `bc1q` address of each looked up on Bitcoin | Only the controls: the prize wallet on Zenon, a well-known test phrase on Bitcoin |

#### Readings of the drawing

| Where | What was tried | Result |
| - | - | - |
| An address written into the drawing | 56 reading orders (rows, columns, slants, fixed steps), forwards and backwards, all characters, the strings alone or the marks alone, against the checksums of Zenon and Bitcoin addresses | None of 246,750 stretches passes; chance would give 0.0005 |
| Second-layer word lists | 133 candidates that pass the BIP39 checksum: windows of the 40-word reading, shifts, reorderings | Only the known solve has a Zenon account |
| The 33 marks in rows 3 to 7 | 1,020 bit streams (six reading orders, every bit assignment), read as text and as four seed words | 272 of 4,320 word sets pass the checksum, chance gives 270; none of their addresses was ever used |
| The q and 1 marks as a choice among the forty words | 312 ways to lay the 40 marks over the 40 words (every order of the strings, six reading orders, each also backwards), taking the words under the ones, under the q's or under the four changed marks. 1,967 lists pass the BIP39 checksum, as many as chance predicts | None was ever used, on Zenon (two accounts each) or on Bitcoin (four types of address) |
| The marks as the rest of the seed | 858 seeds that start with the first eight words. The other 40 bits are the marks, in seven orders, forwards and backwards, with either mark as the one, also mixed with string C, or any 40 bits in a row of the strings. And the other way round: the marks against the real answer's 40 bits, covered with any of 43,982 stretches of the strings, the key, the key stream, hashes and names | None was ever used, on Zenon (three accounts each) or on Bitcoin (four types of address). The marks differ from the answer as much as random bits do |
| The four changed characters in rows 4 to 7 | Their cell numbers as BIP39 words, counted seven ways; 552 keys for the envelope | 40 word sets pass the checksum, none of their addresses was ever used; no key opens it |

#### What people wrote

| Where | What was tried | Result |
| - | - | - |
| Zenon's posts | All 801 in the archive, March 2019 to November 2023, by keyword; October to December 2021 in full | No hint at another message |
| Telegram | Searched by keyword: the 16,525 posts in the project's two public groups from the week the puzzle came out, some 155,000 more of 2021 (the main group from 22 June to the end of the year, the community group from 22 to 29 May, 22 June to 9 July and 1 November to the end of the year), and the 32,659 that two public groups show for the time after the solve, 29 July to 31 December 2026. Also nine smaller public groups around the project, some 70,600 posts from January 2021 to December 2026 | The origin of the first eight words, the wait for the third part, the request for donations and a right guess on the first day; no hint at another message. Nobody says how the drawing was made, and nobody in 2026 speaks as its author |
| Reddit, Bitcointalk, 4chan and two forums | The [thread on r/Bitcoin](https://www.reddit.com/r/Bitcoin/comments/qtk492/someone_tried_to_put_some_ascii_art_into_the/) of 14 November 2021 with its 17 comments; r/Zenon_Network from 25 May 2021 to January 2022, 662 posts and comments; the two Zenon topics on Bitcointalk, 221 posts from 2018 to 2023, in a public archive of it; the community's two forums, HyperCore One and `forum.zenon.org`, by 17 words; 4chan's business board in an open archive (`warosu.org`), by nine searches | Nobody says how the drawing was made. The thread is the earliest place found outside Zenon's groups where the drawing was put together: at 09:39 UTC on the first day a reader had fifteen rows in order, recognized the emblem and couldn't place the four others. In November 2023 six members of the second forum pledged 500 QSR each for a solution. The archive of 4chan has no posts from 8 March 2021 to 28 May 2022; a later one remembers the ASCII in the Taproot block and says no more |
| Another puzzle of that weekend | A community member's [article of 13 November 2021](https://medium.com/@georgezgeorgez/a-message-to-humans-an-aliens-guide-to-lightning-network-watchtower-limitations-and-beyond-96138967fa9b), out 20 hours before the request for donations, ends with a puzzle of its own: 64 hexadecimal digits and the advice to look to the stars. The next day someone [named both in one breath](https://t.me/zenon_community/144646) | Nothing ties them together. The number is none of this puzzle's values, and no transaction on Bitcoin, Ethereum or Zenon. It isn't the plain hash of any of 1.8 million words and phrases either, nor a text under AES with one of them as the key. It looks unsolved |

### An address picked by hand?

The puzzle's own address is `bc1qrnldpdlq9dsfy946m4vqa5mrec8qhdrx363end`. It ends in `end`, and like the prize address,
`z1qrn3jeapt848zxg3akf2ewhrxxwsa945sj798s`, it has `rn` after the q that the format puts there.

- **For it.** 765 of the 2,048 BIP39 words can be written in an address. A random address ends in one of them once in 503,
  in `end` once in 32,768, and has those two letters once in 1,024. A key can be searched for until its address looks
  right: `end` takes some 33,000 tries, seconds for a script, and [ready-made tools](https://github.com/JeanLucPons/VanitySearch)
  existed. The project has a taste for words in addresses: its contracts have stood at
  `z1qxemdeddedxplasmaxxxxxxxxxxxxxxxxsctrp` and `z1qxemdeddedxpyllarxxxxxxxxxxxxxxxsy3fmg` since its first block, ten
  days after the puzzle. But those were typed in, with no key behind them, so nobody had to search for them.
- **Against it.** The pattern was seen first and the odds were worked out afterwards, so they count for less than they
  seem to. The twin is thin: both patterns together cost 34 million tries, and for that effort one gets five equal letters
  at the start instead of two. The address was handed out on the evening before, and the key seems to have been in a wallet program (see [A hint from the tools](#a-hint-from-the-tools)), and such a program doesn't
  choose its addresses; a key from a search would have been imported there. None of Zenon's 801 archived posts shows the
  address.

So it is Conditional. A community group noticed the ending in October 2026 as well. If `end` was picked, it says what the wallet's count of three parts says too: the hunt ends here. It
opens nothing.

### EXIT = 639

Number the canvas cells from 0 (cell = 38 x row + column). Rows 9 and 10 begin at cells 348 and 386,
rows 3 and 4 at cells 132 and 168. The rule 2b - 1 - i turns those four numbers into 527, 563, 603
and 639, which are `draft`, `edit`, `enter` and `exit` on the BIP39 list. The reading takes them as
the four missing words, and cell 639 as the way out of the drawing. It fails:

- The GCM tag proves that the missing words are `wall nation drive smoke`.
- After the eight-word prefix, 3 of the 24 orders of the four words pass the BIP39 checksum (chance
  gives 1.5), and `draft edit enter exit` is one of them. None of the three derives the prize address.
  The addresses they do derive had no blocks, no balance and nothing waiting to be received on
  30 December 2026 (checked on two public Zenon nodes).
- The rule moves printed cells onto blank ones: 527 and 603 are in the empty right margin. Cell 639
  is one of ten commas in column 31.
- 639 is also the last character of a [Reddit comment](https://web.archive.org/web/20211114094625/https://www.reddit.com/r/Bitcoin/comments/qtk492/someone_tried_to_put_some_ascii_art_into_the/hkkj0ij/)
  from 14 November 2021, 09:39:54 UTC, once its line breaks are removed. The comment lists the rows
  in another order, each with four leading spaces fewer, so its last character is the `;` in canvas
  cell 107, not cell 639.

## Data provenance

- `data/data.json`
  - `rows`: the 19 payloads in funding-output order.
  - `txids`: from the puzzle README, matched to rows by payload. Rows 9 and 10 have identical
    payloads and were assigned in order; the page recomputes every txid from the raw hex, and all
    19 match.
  - `raw`: raw transaction hex per funding output, from the archive file "Raw Transaction Hexes.md".
  - `words`: the BIP39 English list.
  - `burn`: block 2 of the prize account, as two public Zenon nodes returned it on 31 December 2026.
  - `greens`: the shade of every letter in the posted picture, columns 6 to 31: `w` for green 218, `.` for 212.
    Measured by `tools/official_picture.py`.

## Sources

- Outside checks of these notes, marked there as automated and AI-assisted: issues [1](https://github.com/edgepillar/709632/issues/1), [2](https://github.com/edgepillar/709632/issues/2), [3](https://github.com/edgepillar/709632/issues/3) and
  [4](https://github.com/edgepillar/709632/issues/4) of this repository, since 31 December 2026. They corrected several statements here. Whatever is used from them was
  worked out again first, or is marked as reported. They hold more controls than these notes repeat.
- Puzzle folder, README, archive and Master Solve:
  https://github.com/TminusZ/zenon-developer-commons/tree/main/docs/research/puzzle
- go-zenon genesis: https://github.com/zenon-network/go-zenon/blob/master/chain/genesis/embedded_genesis_string.go
- HyperCore One forum, 12 seed word treasure hunt: https://forum.hypercore.one/t/12-seed-word-treasure-hunt/421
- Video guides to the first two parts, by a community member: https://www.youtube.com/watch?v=xFs4vUY2Nys
  (29 June 2021) and https://www.youtube.com/watch?v=_5Z-j9iawAE (5 July 2021)
- Archive of the @Zenon_Network posts: https://github.com/ATSocy/Z-INDEX/tree/main/knowledge-base/znn_twitter_archive
- Zenon's articles on the test wallet's quests, 28 May 2021:
  https://medium.com/@zenon.network/zenon-public-incentivized-testnet-overview-591db5fc9bc9 and on steganography, 1 May 2022:
  https://medium.com/@zenon.network/the-new-nft-standard-when-cryptography-meets-steganography-9e356007dcaa
- Visual Studio Code, version 1.62.3 of November 2021. The line height:
  https://github.com/microsoft/vscode/blob/1.62.3/src/vs/editor/common/config/fontInfo.ts, the dark theme:
  https://github.com/microsoft/vscode/blob/1.62.3/extensions/theme-defaults/themes/dark_plus.json, the rules for JavaScript:
  https://github.com/microsoft/vscode/blob/1.62.3/extensions/javascript/syntaxes/JavaScript.tmLanguage.json
- Pitch Black, a theme for it: https://marketplace.visualstudio.com/items?itemName=viktorqvarfordt.vscode-pitch-black-theme.
  shiki 0.9.12 of October 2021: https://www.npmjs.com/package/shiki/v/0.9.12. How Skia thins the edges of letters:
  https://github.com/google/skia/blob/main/src/core/SkMaskGamma.cpp
- bitcoinjs-lib's defaults: https://github.com/bitcoinjs/bitcoinjs-lib/blob/v5.2.0/src/psbt.js and
  https://github.com/bitcoinjs/bitcoinjs-lib/blob/v5.2.0/src/ecpair.js
- The same in Python, python-bitcoin-utils 0.5.4 of 6 September 2021 (it started to shorten R later):
  https://pypi.org/project/bitcoin-utils/0.5.4/
- Electrum's lock time, sequence and short R: https://github.com/spesmilo/electrum/blob/4.1.5/electrum/wallet.py,
  https://github.com/spesmilo/electrum/blob/4.1.5/electrum/transaction.py and
  https://github.com/spesmilo/electrum/blob/4.1.5/electrum/ecc.py. Bitcoin Core on repeated addresses:
  https://github.com/bitcoin/bitcoin/blob/v22.0/src/wallet/rpcwallet.cpp
- How GraphicsMagick picks its filter: http://www.graphicsmagick.org/GraphicsMagick.html, under `-filter`. How lwip shrinks:
  https://github.com/EyalAr/lwip/blob/master/src/lib/cimg/CImg.h (`get_resize`)
- PyCryptodome 3.11.0 of 8 October 2021, its nonce and its manual's example, which prints nonce, ciphertext and tag like this:
  https://github.com/Legrandin/pycryptodome/blob/v3.11.0/lib/Crypto/Cipher/_mode_gcm.py and
  https://github.com/Legrandin/pycryptodome/blob/v3.11.0/Doc/src/cipher/modern.rst. Go's version:
  https://github.com/golang/go/blob/go1.17.3/src/crypto/cipher/gcm.go. btcd's transactions:
  https://github.com/btcsuite/btcd/blob/v0.22.0-beta/wire/msgtx.go
- The addresses of Zenon's contracts: https://github.com/zenon-network/go-zenon/blob/master/common/types/address.go
- b10c on F2Pool and the first Taproot blocks: https://b10c.me/observations/04-p2tr-spends-not-mined
- The project's old homepage with the animated logo, archived on 12 October 2021:
  https://arquivo.pt/wayback/20211012130830/https://zenon.network/legacy/
- The ramp in public converters: https://github.com/hassadee/jsascii (a copy of jsAscii),
  https://github.com/mrdoob/three.js/blob/r134/examples/jsm/effects/AsciiEffect.js,
  https://github.com/qeesung/image2ascii, https://github.com/IonicaBizau/image-to-ascii and
  https://github.com/idevelop/ascii-camera
- The icon that prints rows 4 to 7, archived on 12 October 2021:
  https://arquivo.pt/wayback/20211012141244/https://zenon.network/favicon/apple-touch-icon.png
- The 2020 desktop wallet's splash screen, kept by Software Heritage (commit `5c0550ec`, 25 May 2020,
  `src/qt/res/images/splash.png`):
  https://archive.softwareheritage.org/swh:1:cnt:a14036555f0839b195ef055a5721633aef4cef01/
- The block explorer's logo, archived on 19 October 2021:
  https://arquivo.pt/wayback/20211019074645/https://explore.zenon.network/images/logo.png
- The homepage's intro animation, archived on 2 February 2022:
  https://arquivo.pt/wayback/20220202020343/https://zenon.network/intro.json
- The index of texts on Bitcoin: https://github.com/cirosantilli/bitcoin-inscription-indexer
- Zenon block hashing: https://github.com/zenon-network/go-zenon/blob/master/chain/nom/account_block.go
- Zenon's address format: https://github.com/zenon-network/go-zenon/blob/master/common/types/address.go
