# The block 709632 puzzle: verified facts

Everything here was re-derived from raw data during the build (see `tools/crosscheck.py` and the
page's own verification log) or comes from the sources listed at the end. When a statement rests on
a single secondary source, it says so.

## On chain

- **Block 709632**, the Taproot activation block, mined by F2Pool on 14 November 2021 at
  05:15:27 UTC (the puzzle README's 00:15:27 is US Eastern time). It came about 18 minutes after the
  previous block.
- **Funding transaction** `dd3bbc563197a6cddc78ad4a432dc92ba9c207809fc10db7d2716937d27c5d4d`
  (block 709594): 19 outputs of 75,000 sats each.
- **19 row transactions.** Row N spends funding output N and has two outputs:
  - an OP_RETURN with exactly 38 bytes, which is row N of the drawing;
  - 69,240 sats back to `bc1qrnldpdlq9dsfy946m4vqa5mrec8qhdrx363end`, the P2WPKH of
    hash160 `1cfed0b7e02b609216badd580ed363ce0e0bb466` of
    Q = `0398cf668fe678cc6d8e2b20b5f574c9f398c7f031a1e91e9b85029e4cde597ad7`.
  - Fee 5,760 sats each, vsize 159, about 36 sat/vB. All 19 BIP143 signatures verify under Q.
- **Terminal transaction** `911dcb7435932f64215f8de4058186aef9bfd4356978c95830e77a38b9484083`
  spends the 19 change outputs and writes `ZENON NETWORK` (`6a0d5a454e4f4e204e4554574f524b`).
  Fee 1,008,000 sats, about 744 sat/vB. The package averages about 255 sat/vB, so the child pulled
  the cheap rows into the same block (CPFP).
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
- The first eight words came from earlier quests: `oblige dilemma hurry disorder happy spoil shiver key`.
  With the four new words the BIP39 checksum is `0110` and valid.
- Derivation: PBKDF2-HMAC-SHA512 (2,048 rounds, salt "mnemonic") -> SLIP-0010 ed25519 path
  m/44'/73404'/0' -> Ed25519 public key `6c0acefcdd655294d8fb7472517702b95f1f2170b359fbdf4766b0c5889a9f67`
  -> SHA3-256 -> 0x00 + first 19 bytes = `00e71967a159ea711911ed92acbae3319d0e96b4`
  -> bech32 with prefix "z" -> `z1qrn3jeapt848zxg3akf2ewhrxxwsa945sj798s`.
- The words are public. Anything sent to that address is lost; the page says so next to the boxes.

## The prize

- Zenon's genesis (24 November 2021) assigned the address 474,513,400,000 raw QSR units, that is
  4,745.134 QSR (go-zenon genesis file).
- The puzzle stayed unsolved. A community poll (21 December 2021) chose "Burn" with 201 of 375 votes;
  the burn followed on 23 December 2021 at 14:55:10 UTC (`ac3fb287…`), with its counterpart at
  14:56:10 (`c65cfdc5…`) (Master Solve, forum record).
- The solve was published on 1 August 2026 (puzzle README). TminusZ's Master Solve (6 November 2026,
  174 pages, 8,024 sources) documents the second layer, which is still open.

## Second layer: readings and their status

The Master Solve labels evidence Authenticated / Mechanical / Conditional / Rejected / Open. The page
uses Verified / Mechanical / Conditional / Consistent with chance / Rejected, where "Consistent with
chance" means the apophenia meter finds the pattern often in random encryptions with the same key and
plaintext (only the nonce, and so the bytes, change).

| Reading | What it is | Status on the page |
| - | - | - |
| GCM roles of A, B+C, E | Proven by the tag | Verified |
| Empty rooms | Blank cells joined 4-way: regions 149, 148, 33, 22 | Mechanical |
| T30 mirror | (r, c) -> (30 - r, 37 - c) puts the 22-cell lower room inside the 33-cell upper room exactly, leaving an 11-cell roof (row 11, cols 15-25) | Mechanical, intent unknown |
| qzzq move | Shifting rows 12-15, col 15 (q z z q) by (+3, -3) merges the rooms: 149, 148, 55 | Conditional |
| CONTROL98 parity | 98 control characters (punctuation, q, 1) -> 196 bits; SHA-256 of the first 192 bits starts 1001, and the last 4 bits are 1001 | Mechanical, 1-in-16 odds |
| q and 1 stream | q = 0, 1 = 1 -> 40 bits 0x8221175310; 27 q's and 13 ones | Mechanical |
| q count = E's last byte | 27 = 0x1b | Consistent with chance (~1 in 4 universes show some count match) |
| G3 kernel | E has exactly one byte < 18 (0x09) | Consistent with chance (~1 in 3) |
| 40-word reading (GLOBAL40) | 55 bytes = 440 bits = 40 BIP39 words, starting "already excess color connect" | Mechanical |
| Leftovers | The 22 bits left after 11-bit chunking give "razor nature" | Mechanical (100% of universes have two such words) |
| ART shift | Last entropy byte 102 = "art"; the last four word indices minus 102 give "try make custom scale" | Mechanical |
| Address twin | Both addresses start "qrn" after the separator; the first 11 bits of "qrn" are 7 = "abstract" | Conditional |
| ART IS ABSTRACT BY NATURE | ART, abstract, "By" at the start of A, NATURE from the leftovers | Conditional: the pieces are real, no rule joins them |
| "C is a control field / timer" | C is just the wrapped ciphertext tail | Rejected |
| "Row order must be decoded from the art" | The order is on chain (funding output index) | Rejected |
| "Wallet and SHA-256 paths are falsified" (archive) | That is the actual solution path | Rejected |

The meter's default custom word, `gold`, nods to the Master Solve's FOLLOW GOLD reading. Much of the
older archive applies numerology to what are, cryptographically, random GCM bytes; treat any new
"pattern" as unproven until it beats the meter by a wide margin and has a rule that explains it.

## Data provenance

- `data/data.json`
  - `rows`: the 19 payloads in funding-output order.
  - `txids`: from the puzzle README, matched to rows by payload. Rows 9 and 10 have identical
    payloads and were assigned in order; the page recomputes every txid from the raw hex, and all
    19 match.
  - `raw`: raw transaction hex per funding output, from the archive file "Raw Transaction Hexes.md".
  - `words`: the BIP39 English list.

## Sources

- Puzzle folder, README, archive and Master Solve:
  https://github.com/TminusZ/zenon-developer-commons/tree/main/docs/research/puzzle
- go-zenon genesis: https://github.com/zenon-network/go-zenon/blob/master/chain/genesis/embedded_genesis_string.go
- HyperCore One forum, 12 seed word treasure hunt: https://forum.hypercore.one/t/12-seed-word-treasure-hunt/421
- b10c on F2Pool and the first Taproot blocks: https://b10c.me/observations/04-p2tr-spends-not-mined
