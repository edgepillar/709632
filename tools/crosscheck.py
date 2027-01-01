#!/usr/bin/env python3
"""Independent re-derivation of every fact the page proves, in plain Python (no browser).

Use it as an oracle when you change the page's in-browser crypto: both must agree.
Needs: cryptography (AES-GCM, Ed25519). Optional: ecdsa (signature check is skipped without it).

Usage: python3 tools/crosscheck.py
"""
import base64
import datetime
import hashlib
import hmac
import itertools
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
D = json.loads((ROOT / "data" / "data.json").read_text(encoding="utf-8"))
ROWS, TXIDS, RAW, WORDS = D["rows"], D["txids"], D["raw"], D["words"].split()

FUND = "dd3bbc563197a6cddc78ad4a432dc92ba9c207809fc10db7d2716937d27c5d4d"
BTCADDR = "bc1qrnldpdlq9dsfy946m4vqa5mrec8qhdrx363end"
TARGET = "z1qrn3jeapt848zxg3akf2ewhrxxwsa945sj798s"
fails = 0


def ok(name, cond, detail=""):
    global fails
    fails += not cond
    print(("PASS " if cond else "FAIL ") + name + (f"  [{detail}]" if detail else ""))


def dsha(b):
    return hashlib.sha256(hashlib.sha256(b).digest()).digest()


def ripemd160(m):
    try:
        return hashlib.new("ripemd160", m).digest()
    except ValueError:  # OpenSSL 3 builds may lack it; small pure-Python fallback
        import struct
        rl = lambda x, n: ((x << n) | (x >> (32 - n))) & 0xFFFFFFFF
        f = [lambda x, y, z: x ^ y ^ z, lambda x, y, z: (x & y) | (~x & z), lambda x, y, z: (x | ~y) ^ z,
             lambda x, y, z: (x & z) | (y & ~z), lambda x, y, z: x ^ (y | ~z)]
        KL, KR = [0, 0x5A827999, 0x6ED9EBA1, 0x8F1BBCDC, 0xA953FD4E], [0x50A28BE6, 0x5C4DD124, 0x6D703EF3, 0x7A6D76E9, 0]
        RL = [0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,7,4,13,1,10,6,15,3,12,0,9,5,2,14,11,8,3,10,14,4,9,15,8,1,2,7,0,6,13,11,5,12,1,9,11,10,0,8,12,4,13,3,7,15,14,5,6,2,4,0,5,9,7,12,2,10,14,1,3,8,11,6,15,13]
        RR = [5,14,7,0,9,2,11,4,13,6,15,8,1,10,3,12,6,11,3,7,0,13,5,10,14,15,8,12,4,9,1,2,15,5,1,3,7,14,6,9,11,8,12,2,10,0,4,13,8,6,4,1,3,11,15,0,5,12,2,13,9,7,10,14,12,15,10,4,1,5,8,7,6,2,13,14,0,3,9,11]
        SL = [11,14,15,12,5,8,7,9,11,13,14,15,6,7,9,8,7,6,8,13,11,9,7,15,7,12,15,9,11,7,13,12,11,13,6,7,14,9,13,15,14,8,13,6,5,12,7,5,11,12,14,15,14,15,9,8,9,14,5,6,8,6,5,12,9,15,5,11,6,8,13,12,5,12,13,14,11,8,5,6]
        SR = [8,9,9,11,13,15,15,5,7,7,8,11,14,14,12,6,9,13,15,7,12,8,9,11,7,7,12,7,6,15,13,11,9,7,15,11,8,6,6,14,12,13,5,14,13,13,7,5,15,5,8,11,14,14,6,14,6,9,12,9,12,5,15,8,8,5,12,9,12,5,14,6,8,13,6,5,15,13,11,11]
        msg = m + b"\x80" + b"\x00" * ((55 - len(m)) % 64) + struct.pack("<Q", 8 * len(m))
        h = [0x67452301, 0xEFCDAB89, 0x98BADCFE, 0x10325476, 0xC3D2E1F0]
        for o in range(0, len(msg), 64):
            X = struct.unpack("<16I", msg[o:o + 64])
            al, bl, cl, dl, el = h
            ar, br, cr, dr, er = h
            for j in range(80):
                t = (rl((al + f[j // 16](bl, cl, dl) + X[RL[j]] + KL[j // 16]) & 0xFFFFFFFF, SL[j]) + el) & 0xFFFFFFFF
                al, el, dl, cl, bl = el, dl, rl(cl, 10), bl, t
                t = (rl((ar + f[4 - j // 16](br, cr, dr) + X[RR[j]] + KR[j // 16]) & 0xFFFFFFFF, SR[j]) + er) & 0xFFFFFFFF
                ar, er, dr, cr, br = er, dr, rl(cr, 10), br, t
            h = [(h[1] + cl + dr) & 0xFFFFFFFF, (h[2] + dl + er) & 0xFFFFFFFF, (h[3] + el + ar) & 0xFFFFFFFF,
                 (h[4] + al + br) & 0xFFFFFFFF, (h[0] + bl + cr) & 0xFFFFFFFF]
        return struct.pack("<5I", *h)


CH = "qpzry9x8gf2tvdw0s3jn54khce6mua7l"


def bech32(hrp, data5):
    def pm(v):
        g, c = [0x3B6A57B2, 0x26508E6D, 0x1EA119FA, 0x3D4233DD, 0x2A1462B3], 1
        for x in v:
            b, c = c >> 25, ((c & 0x1FFFFFF) << 5) ^ x
            for i in range(5):
                c ^= g[i] if (b >> i) & 1 else 0
        return c
    p = pm([ord(x) >> 5 for x in hrp] + [0] + [ord(x) & 31 for x in hrp] + data5 + [0] * 6) ^ 1
    return hrp + "1" + "".join(CH[x] for x in data5 + [(p >> 5 * (5 - i)) & 31 for i in range(6)])


def to5(b):
    acc = bits = 0
    out = []
    for x in b:
        acc, bits = (acc << 8) | x, bits + 8
        while bits >= 5:
            bits -= 5
            out.append((acc >> bits) & 31)
    if bits:
        out.append((acc << (5 - bits)) & 31)
    return out


def varint(b, i):
    v = b[i]
    if v < 0xFD:
        return v, i + 1
    n = {0xFD: 2, 0xFE: 4, 0xFF: 8}[v]
    return int.from_bytes(b[i + 1:i + 1 + n], "little"), i + 1 + n


def parse(h):
    b = bytes.fromhex(h)
    seg = b[4] == 0 and b[5] == 1
    i = 6 if seg else 4
    body = i
    nin, i = varint(b, i)
    ins = []
    for _ in range(nin):
        op = b[i:i + 36]; i += 36
        sl, i = varint(b, i); i += sl
        seq = b[i:i + 4]; i += 4
        ins.append((op, seq))
    nout, i = varint(b, i)
    o0, outs = i, []
    for _ in range(nout):
        val = int.from_bytes(b[i:i + 8], "little"); i += 8
        sl, i = varint(b, i); outs.append((val, b[i:i + sl])); i += sl
    out_bytes, end = b[o0:i], i
    wit = []
    if seg:
        for _ in range(nin):
            n, i = varint(b, i); items = []
            for _ in range(n):
                l, i = varint(b, i); items.append(b[i:i + l]); i += l
            wit.append(items)
    lock = b[i:i + 4]
    legacy = b[:4] + b[body:end] + lock
    return dict(ver=b[:4], ins=ins, outs=outs, out_bytes=out_bytes, wit=wit, lock=lock, txid=dsha(legacy)[::-1].hex())


# 1. Chain data
txs = [parse(h) for h in RAW]
ok("19 raw txs: 1 input, 2 outputs, 2-item witness",
   all(len(t["ins"]) == 1 and len(t["outs"]) == 2 and len(t["wit"][0]) == 2 for t in txs))
ok("txids from raw hex match data.txids", [t["txid"] for t in txs] == TXIDS)
ok("row N spends funding output N",
   all(t["ins"][0][0][:32][::-1].hex() == FUND and int.from_bytes(t["ins"][0][0][32:], "little") == v for v, t in enumerate(txs)))
ok("OP_RETURN payloads are the 38-byte rows",
   all(t["outs"][0][1][:2] == b"\x6a\x26" and t["outs"][0][1][2:].decode() == ROWS[v] for v, t in enumerate(txs)))
Q = txs[0]["wit"][0][1]
h160 = ripemd160(hashlib.sha256(Q).digest())
ok("change outputs pay hash160(Q)", all(t["outs"][1][1] == b"\x00\x14" + h160 for t in txs), h160.hex())
ok("bech32 of hash160(Q)", bech32("bc", [0] + to5(h160)) == BTCADDR)
spell = [w for w in WORDS if set(w) <= set(CH)]
odds = 1 / sum(32.0 ** -len(w) for w in spell)
ok("it ends in \"end\" and starts like the prize address; one random address in 503 ends in a BIP39 word",
   BTCADDR[-3:] == "end" and "end" in spell and BTCADDR[3:6] == TARGET[2:5] == "qrn" and (len(spell), round(odds)) == (765, 503),
   f"{len(spell)} of 2,048 words fit an address")

# 1b. A message on testnet3 from 23 May 2021 (docs/PUZZLE.md, "A rehearsal on the test network?") and the second donation of
# 13 November 2021 ("The evening before")
MESSAGE = parse(
    "010000000001010f5eff22ea2dfc7b850c7e111745bd0fb51a1e59f7bcf717200475348edaa9040000000000fdffffff030000000000000000156a1357494e4e"
    "45522054414b455320495420414c4c40420f000000000016001447bbdb29dcfc5533bcb6d8e4fc95fec5ee13f77cca4c240000000000160014fbff96c6e9068e"
    "2ce515f2f70cd850c7b57ebf01024730440220219f65c063778fa94a9077c5de6c2638110a1d126d86080895eaec73a2cd273e02201bb7bdbd970abe8f50a0e6"
    "a56583ebcf768a4ca87e92f9c1db3eb91202d257420121031e893d2e6e47f3953070e7f8c3a2bb37e8a7e3d5f483b296bf302dc0e622646f00000000")
DONATION = parse(
    "01000000000101383f3b3217caa854db814254d5876719c9f83a149829af2a7009a0db15ba31e70000000000fdffffff0220a10700000000001600141cfed0b7"
    "e02b609216badd580ed363ce0e0bb4669474090000000000160014eaaec7739875cab8eefd4839b7e58374f743df4f02483045022100d729dd590f8c9c7a5ba2"
    "e2276b8a8b3e642285b03ee4c04a459b634bcc9b2c080220328c2fac5b38115dac37fbb5aaceaa9635ed21ddca8951395413811a66320b3e012102f2d39d748f"
    "fb00c5d01d600a6d8d2a43590d0ff19fe55ac11cf36fe92d69649d00000000")
ok("the test network's WINNER TAKES IT ALL", MESSAGE["txid"] == "55004f76f5dfb9935c7fee3575c780a4e70063072373811e80e40c5e443dafb0"
   and MESSAGE["outs"][0] == (0, b"\x6a\x13WINNER TAKES IT ALL"))
ok("the second donation pays 500,000 sats to Q", DONATION["txid"] == "61a9906aec4b0e4dba47ad3ba0666d3132d69a0f847b5d804ff48f9737d2ee02"
   and DONATION["outs"][0] == (500000, b"\x00\x14" + h160))
ok("the rows look like a script's work: version 2, lock time 0, sequence 0xffffffff, R values left as they fall", all(
   (t["ver"], t["lock"], t["ins"][0][1]) == (b"\2\0\0\0", bytes(4), b"\xff" * 4) for t in txs) and sum(t["wit"][0][0][3] == 33 for t in txs) == 8,
   "8 of 19 long")
# 1c. The funding transaction, 13 November 2021, 23:51 UTC (docs/PUZZLE.md, "A hint from the tools")
FUNDING = parse(
    "0200000000010202eed237978ff44f805d7b840f9ad632316d66a03bad47ba4d0e4bec6a90a9610000000000feffffff84ae01707517cdde3bf85290c8589f2d"
    "8b5cf14e85728d011a39f3d63cd9c1ea2000000000feffffff13f8240100000000001600141cfed0b7e02b609216badd580ed363ce0e0bb466f8240100000000"
    "001600141cfed0b7e02b609216badd580ed363ce0e0bb466f8240100000000001600141cfed0b7e02b609216badd580ed363ce0e0bb466f82401000000000016"
    "00141cfed0b7e02b609216badd580ed363ce0e0bb466f8240100000000001600141cfed0b7e02b609216badd580ed363ce0e0bb466f824010000000000160014"
    "1cfed0b7e02b609216badd580ed363ce0e0bb466f8240100000000001600141cfed0b7e02b609216badd580ed363ce0e0bb466f8240100000000001600141cfe"
    "d0b7e02b609216badd580ed363ce0e0bb466f8240100000000001600141cfed0b7e02b609216badd580ed363ce0e0bb466f8240100000000001600141cfed0b7"
    "e02b609216badd580ed363ce0e0bb466f8240100000000001600141cfed0b7e02b609216badd580ed363ce0e0bb466f8240100000000001600141cfed0b7e02b"
    "609216badd580ed363ce0e0bb466f8240100000000001600141cfed0b7e02b609216badd580ed363ce0e0bb466f8240100000000001600141cfed0b7e02b6092"
    "16badd580ed363ce0e0bb466f8240100000000001600141cfed0b7e02b609216badd580ed363ce0e0bb466f8240100000000001600141cfed0b7e02b609216ba"
    "dd580ed363ce0e0bb466f8240100000000001600141cfed0b7e02b609216badd580ed363ce0e0bb466f8240100000000001600141cfed0b7e02b609216badd58"
    "0ed363ce0e0bb466f8240100000000001600141cfed0b7e02b609216badd580ed363ce0e0bb46602473044022037074dff1d00eeb401f5f12f2242440bc7b79c"
    "3f2d3ff904ebd812efa067670e022031af4a52f75174246fe5d571b048a294aae57ebc6b8d7cc03f363ce5ae0e662b01210398cf668fe678cc6d8e2b20b5f574"
    "c9f398c7f031a1e91e9b85029e4cde597ad702473044022055dc29c6e056b224a3c35d081df280deb3c287ca19e83483d108f9d7fba4a0ad02207fb7599d6a09"
    "2eb72eb73fb22fdf851fcf98b347adba373da45a4b9a1844d29601210398cf668fe678cc6d8e2b20b5f574c9f398c7f031a1e91e9b85029e4cde597ad7d9d30a"
    "00")
ok("the funding transaction pays 19 times 75,000 sats back to Q", FUNDING["txid"] == FUND and FUNDING["outs"] == [(75000, b"\x00\x14" + h160)] * 19
   and all(w[1] == Q for w in FUNDING["wit"]))
ok("it is built the way wallet programs do it, unlike the rows: lock time 709,593, sequence 0xfffffffe, short R values",
   (FUNDING["ver"], int.from_bytes(FUNDING["lock"], "little")) == (b"\2\0\0\0", 709593)
   and all(seq == b"\xfe\xff\xff\xff" for _, seq in FUNDING["ins"]) and all(w[0][3] == 32 for w in FUNDING["wit"]))
ok("it spends the two donations, the first of which was posted in the project's chat group", {op[:32][::-1].hex() for op, _ in FUNDING["ins"]}
   == {"eac1d93cd6f3391a018d72854ef15c8b2d9f58c89052f83bdecd17757001ae84", DONATION["txid"]})
try:
    from ecdsa import SECP256k1, BadSignatureError, VerifyingKey
    from ecdsa.util import sigdecode_der
    vk, good = VerifyingKey.from_string(Q, curve=SECP256k1), 0
    for t in txs:
        op, seq = t["ins"][0]
        pre = (t["ver"] + dsha(op) + dsha(seq) + op + b"\x19\x76\xa9\x14" + h160 + b"\x88\xac"
               + (75000).to_bytes(8, "little") + seq + dsha(t["out_bytes"]) + t["lock"] + (1).to_bytes(4, "little"))
        try:
            vk.verify_digest(t["wit"][0][0][:-1], dsha(pre), sigdecode=sigdecode_der); good += 1
        except BadSignatureError:
            pass
    ok("BIP143 signatures valid under Q (75,000-sat inputs)", good == 19, f"{good}/19")
except ImportError:
    print("SKIP signatures (pip install ecdsa)")
flat = "".join(ROWS).encode()
ok("722-byte canvas SHA-256", hashlib.sha256(flat).hexdigest().startswith("869020c3e598955b"))
ok("741-byte canvas SHA-256", hashlib.sha256("".join(r + "\n" for r in ROWS).encode()).hexdigest().startswith("96534d9faf3b6260"))

# 2. Envelope
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat

A, B, C, E = ROWS[0][7:31], ROWS[1][7:31], ROWS[2][7:15], ROWS[8][7:31]
nonce, ct, tag = base64.b64decode(A), base64.b64decode(B + C), base64.b64decode(E)
ok("envelope sizes 16/23/16", (len(nonce), len(ct), len(tag)) == (16, 23, 16))
pt = AESGCM(hashlib.sha256(b"Taproot").digest()).decrypt(nonce, ct + tag, None).decode()
ok("SHA-256('Taproot') decrypts", pt == "wall nation drive smoke", pt)
try:
    AESGCM(hashlib.sha256(b"taproot").digest()).decrypt(nonce, ct + tag, None); ok("'taproot' rejected", False)
except InvalidTag:
    ok("'taproot' rejected", True)

# 3. Wallet
PREFIX = "oblige dilemma hurry disorder happy spoil shiver key".split()


def checksum(words):
    """Entropy, checksum bits in the 12 words, and the bits SHA-256 asks for."""
    bits = "".join(f"{WORDS.index(w):011b}" for w in words)
    ent = int(bits[:128], 2).to_bytes(16, "big")
    return ent, bits[128:], f"{hashlib.sha256(ent).digest()[0] >> 4:04b}"


def secret(words, passphrase=""):
    """Ed25519 private key at m/44'/73404'/0'."""
    seed = hashlib.pbkdf2_hmac("sha512", " ".join(words).encode(), b"mnemonic" + passphrase.encode(), 2048)
    I = hmac.new(b"ed25519 seed", seed, hashlib.sha512).digest()
    k, c = I[:32], I[32:]
    for i in (44, 73404, 0):
        I = hmac.new(c, b"\x00" + k + (i | 0x80000000).to_bytes(4, "big"), hashlib.sha512).digest()
        k, c = I[:32], I[32:]
    return Ed25519PrivateKey.from_private_bytes(k)


def wallet(words, passphrase=""):
    """Its public key and Zenon address."""
    pub = secret(words, passphrase).public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)
    return pub, bech32("z", to5(b"\x00" + hashlib.sha3_256(pub).digest()[:19]))


ent, have, want = checksum(PREFIX + pt.split())
ok("BIP39 checksum 0110", have == want == "0110")
pub, addr = wallet(PREFIX + pt.split())
ok("Ed25519 public key", pub.hex().startswith("6c0acefcdd655294"), pub.hex())
ok("Zenon address", addr == TARGET, addr)
ok("with the passphrase Taproot the same words give another wallet", wallet(PREFIX + pt.split(), "Taproot")[1] == "z1qqccucvz26puayy89cq4lt2w8dj3860ravhyhv")

# 4. Second-layer mechanics
fb = [base64.b64decode(x) for x in (A, B, C, E)]
allbits = "".join(f"{x:08b}" for f in fb for x in f)
g40 = [WORDS[int(allbits[i:i + 11], 2)] for i in range(0, 440, 11)]
ok("40-word reading starts 'already excess color connect'", g40[:4] == ["already", "excess", "color", "connect"], " ".join(g40[:4]))
res = "".join((lambda s: s[len(s) // 11 * 11:])("".join(f"{x:08b}" for x in f)) for f in fb)
ok("leftover 22 bits = razor nature", [WORDS[int(res[:11], 2)], WORDS[int(res[11:], 2)]] == ["razor", "nature"])
ok("ART = last entropy byte 102", ent[-1] == 102 and WORDS[102] == "art")
ok("indices - 102 = try make custom scale", [WORDS[(WORDS.index(w) - 102) % 2048] for w in pt.split()] == "try make custom scale".split())

# 5. The rejected EXIT = 639 reading (docs/PUZZLE.md)
exit4 = "draft edit enter exit".split()
cells = sorted(2 * b - 1 - i for b in (348, 386) for i in (132, 168))
ok("cells 527, 563, 603, 639 spell draft edit enter exit", cells == [527, 563, 603, 639] and [WORDS[i] for i in cells] == exit4)
canvas = "".join(ROWS)
ok("527 and 603 are blank; 639 is one of ten commas in column 31",
   canvas[527] == canvas[603] == " " and canvas[639] == "," and sum(r[31] == "," for r in ROWS) == 10)
good = [p for p in itertools.permutations(exit4) if len(set(checksum(PREFIX + list(p))[1:])) == 1]
ok("3 of the 24 orders pass the checksum, draft edit enter exit among them", len(good) == 3 and tuple(exit4) in good, len(good))
ok("none of them derives the prize address", all(wallet(PREFIX + list(p))[1] != TARGET for p in good))
layout = [9, 3, 4, 5, 6, 7, *range(10, 19), 1, 0, 8, 2]  # row order of the Reddit comment
comment = "".join(ROWS[r][4:] for r in layout).rstrip()
ok("the Reddit comment has 640 characters and ends on canvas cell 107",
   len(comment) == 640 and comment[-1] == canvas[107] == ";" and layout[-1] * 38 + 4 + (len(comment) - 1) % 34 == 107)

# 6. The drawing comes from an image-to-text converter (docs/PUZZLE.md)
# The ZN emblem as straight lines on a 50 x 80 grid, the stock 15-character ramp, and where the emblem
# sits under the cells: x, width, y and height of a cell. The same constants are in src/template.html.
EMBLEM = [(0, 0), (50, 0), (50, 10), (18, 30), (50, 30), (50, 80), (40, 80), (10, 53.75), (10, 80), (0, 80), (0, 30), (32, 10), (0, 10)]
GAP = [(10, 40), (40, 40), (40, 66.25)]
STOCK, X, W, Y, H = " .,:;i1tfLCG08@", -13.67, 2.04, -5.64, 4.251


def clip(poly, axis, at, side):
    """Keep the part of a polygon where side * (coordinate - at) >= 0."""
    out = []
    for a, b in zip(poly[-1:] + poly[:-1], poly):
        ina, inb = side * (a[axis] - at) >= 0, side * (b[axis] - at) >= 0
        if ina != inb:
            u = (at - a[axis]) / (b[axis] - a[axis])
            out.append((a[0] + u * (b[0] - a[0]), a[1] + u * (b[1] - a[1])))
        if inb:
            out.append(b)
    return out


def ink(r, c, dx=0.0):
    """Share of cell (r, c) that the emblem covers; dx moves the emblem right by that many columns."""
    def area(p):
        for axis, at, side in ((0, X + (c - dx) * W, 1), (0, X + (c - dx + 1) * W, -1), (1, Y + r * H, 1), (1, Y + (r + 1) * H, -1)):
            p = clip(p, axis, at, side)
        return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p[-1:] + p[:-1], p))) / 2
    return (area(EMBLEM) - area(GAP)) / (W * H)


def convert(r, dx=0.0):
    """One row of converter output with the letters renamed: the solid f becomes z, other letters q."""
    row = "".join(STOCK[int(8 * ink(r, c, dx) + 0.5)] for c in range(38))
    return "".join("z" if ch == "f" else "q" if ch.isalpha() else ch for ch in row)


made = {r: convert(r) for r in range(8, 19)}
miss = [(r, c) for r in range(11, 19) for c in range(38) if made[r][c] != ROWS[r][c]]
ok("the converter redraws rows 11 to 18: 303 of 304 characters", miss == [(17, 20)], f"misses {miss}, inked {ink(17, 20):.4f}")
ok("row 9 and the two edge characters of row 8 follow without tuning",
   made[9] == ROWS[9] and (made[8][6], made[8][31]) == (ROWS[8][6], ROWS[8][31]) == (",", "."))
moved = sum(convert(r, 0.1)[c] == ROWS[r][c] for r in range(11, 19) for c in range(38))
ok("moving the emblem by a tenth of a column breaks the match", moved < 290, f"{moved} of 304")
field = {(0, c) for c in range(7, 31)} | {(1, c) for c in range(7, 31)} | {(2, c) for c in range(7, 15)} | {(8, c) for c in range(7, 31)}
marks = [(r, ROWS[r][c]) for r in range(19) for c in range(38) if (r, c) not in field and ROWS[r][c] in ".,:;1q"]
ok("59 of the 98 control characters and 22 of the 40 q/1 marks sit in rows 8 to 18", len(marks) == 98
   and sum(r > 7 for r, _ in marks) == 59 and [sum(ch in "1q" and r > n for r, ch in marks) for n in (-1, 7)] == [40, 22])
hand = [ch for r, ch in marks if 3 <= r <= 7]
ok("rows 3 to 7 hold 18 q/1 marks and 15 punctuation marks: 48 bits at most", (sum(ch in "1q" for ch in hand), len(hand)) == (18, 33))


# A straight stroke in one flat colour has two edges, and a converter fades both alike, whatever its filter, ramp, brightness,
# crop and size: read inwards the steps never fall, and the right edge is the left one mirrored and shifted.
STEPS = {" ": (0,), ".": (1,), ",": (2,), ":": (3,), ";": (4,), "q": (5, 7), "1": (6,), "z": (8,)}  # z stands for 8 and all above


def fades(rows, span, lo, hi):
    """The edges that start from a blank between columns lo and hi, each read inwards up to its first z."""
    out = []
    for r in span:
        for c in range(lo, hi + 1):
            for d in (1, -1):
                if rows[r][c] == " " and lo <= c + d <= hi and rows[r][c + d] != " ":
                    n = next(n for n in range(1, 9) if rows[r][c + n * d] == "z")
                    out.append((r, "".join(rows[r][c + k * d] for k in range(n + 1))))
    return out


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


def clashes(edges):
    return [(r, s) for i, (r, a) in enumerate(edges) for s, b in edges[i + 1:] if clash(a, b)]


ODD = {(4, 24): "q", (5, 21): "q", (6, 18): "q", (7, 15): "1"}
plain = ["".join("z" if (r, c) in ODD else ch for c, ch in enumerate(row)) for r, row in enumerate(ROWS)]
n_edges, z_edges = fades(ROWS, range(11, 19), 12, 25), fades(ROWS, range(4, 8), 0, 37)
found = clashes(z_edges)
ok("in rows 5, 6 and 7 the two edges of a flat stroke contradict each other", len(z_edges) == 8
   and [r for r, s in found if r == s] == [5, 6, 7] and all(ROWS[r][c] == ch for (r, c), ch in ODD.items()), f"{len(found)} of 28 pairs of edges")
ok("nothing contradicts once four characters are z, nor along the N's diagonal", not clashes(fades(plain, range(4, 8), 0, 37))
   and len(n_edges) == 9 and not clashes(n_edges), "28 and 36 pairs of edges")
ok("rows 5, 6 and 7 consist of the same characters, thanks to the four", len({"".join(sorted(ROWS[r])) for r in (5, 6, 7)}) == 1
   and len({"".join(sorted(plain[r])) for r in (5, 6, 7)}) == 2)
count = [[sum(rows[r][c] == ch for r in range(19) for c in range(38) if (r, c) not in field) for ch in "q1"] for rows in (ROWS, plain)]
ok("40 marks for the 40 words in the strings; without the four they are 24 q's and 12 ones", count == [[27, 13], [24, 12]]
   and len(nonce + ct + tag) * 8 == 40 * 11, count)
ok("every Zenon address starts with z1q; row 7 reads z1qq, thanks to one of the four", all(
   bech32("z", to5(bytes([kind]) + rest * 19)).startswith("z1q") for kind in (0, 1) for rest in (b"\0", b"\xff"))
   and [(r, row.find("z1q")) for r, row in enumerate(ROWS) if "z1q" in row] == [(7, 14)] and ROWS[7][14:18] == "z1qq" and "z1q" not in plain[7])
texts = ["".join(ROWS), "".join(row[c] for c in range(38) for row in ROWS)]
texts = ["".join(ch for ch in s.lower() if ch in CH) for t in texts for s in (t, t[::-1])]
ok("but no address is written in the drawing, by rows or columns, forwards or backwards", not any(
   bech32("z", [CH.index(ch) for ch in s[i:i + 32]]) == "z1" + s[i:i + 38] for s in texts for i in range(len(s) - 37)), f"{sum(len(s) - 37 for s in texts)} stretches")
ok("half a turn puts the N's triangle on its notch (the T30 mirror)",
   sorted((50 - x, 120 - y) for x, y in GAP) == [(10, 53.75), (10, 80), (40, 80)])

# 6b. Rows 4 to 7 fit a second run: the thinner logo of the site's icon, flatter cells, a Lanczos-3 filter (the page does the same)
THIN = ([(49.98, 0), (0, 0), (0, 9.83), (32.16, 9.83), (0, 29.82), (0, 80.21), (8.72, 80.21), (8.72, 55.06), (41.11, 80.21), (50, 80.21),
           (50, 31.18), (16.41, 31.18), (49.98, 9.69)], [(41.11, 40.93), (41.13, 67.15), (8.72, 40.97), (8.72, 40.93)])
X2, W2, Y2, H2 = -8.115, 1.943, -3.331, 3.745


def lanczos(t):
    sinc = lambda u: math.sin(math.pi * u) / (math.pi * u) if u else 1.0
    return sinc(t) * sinc(t / 3) if abs(t) < 3 else 0.0


total = [0.0]
for i in range(1, 6001):
    total.append(total[-1] + (lanczos(i / 1000 - 3.001) + lanczos(i / 1000 - 3)) / 2)


def upto(t):
    """Running total of the filter from -3 to t, as a share of the whole."""
    u = (max(-3.0, min(3.0, t)) + 3) * 1000
    i = min(5999, int(u))
    return (total[i] + (u - i) * (total[i + 1] - total[i])) / total[-1]


def second(r):
    v, weights = [0.0] * 38, 0.0
    for j in range(240):
        d = (j + 0.5) / 40 - 3
        w, y = lanczos(d), Y2 + (r + 0.5 + d) * H2
        xs = sorted(a[0] + (y - a[1]) / (b[1] - a[1]) * (b[0] - a[0]) for q in THIN for a, b in zip(q[-1:] + q[:-1], q) if (a[1] <= y) != (b[1] <= y))
        weights += w
        for left_x, right_x in zip(xs[::2], xs[1::2]):
            for c in range(38):
                m = X2 + (c + 0.5) * W2
                v[c] += w * (upto((right_x - m) / W2) - upto((left_x - m) / W2))
    row = "".join(STOCK[max(0, int(8 * x / weights + 0.5))] for x in v)
    return "".join("q" if ch in "it" else "z" if ch.isalpha() else ch for ch in row)


high = {r: second(r) for r in range(4, 8)}
miss = [(r, c) for r in high for c in range(38) if high[r][c] != ROWS[r][c]]
ok("a second run redraws rows 4 to 7: 148 of 152 characters", len(miss) == 4, miss)
ok("its four misses are the same four, the last z of each row", miss == list(ODD) and all(high[r][c] == "z" != high[r][c + 1] for r, c in miss))
printed = {**made, **high}  # row 3 isn't counted: only its middle was kept
both = {**{r: second(r) for r in range(4, 8)}, **{r: convert(r) for r in range(8, 19)}}
ok("from row 4 down the converter prints zqq only where the four odd characters are, so one search-and-replace reaches them all",
   [(r, c) for r in both for c in range(36) if "".join(both[r])[c:c + 3] == "zqq"] == list(ODD))
own = [ROWS[r][c] for r in printed for c in range(38) if (r, c) not in field and ROWS[r][c] in ".,:;1q" and printed[r][c] == ROWS[r][c]]
ok("83 of the 98 control characters and 34 of the 40 q/1 marks are printed by the converter as they are", (len(own), sum(ch in "1q" for ch in own)) == (83, 34))
left = [ROWS[r][c] for r in range(19) for c in range(38) if (r, c) not in field and ROWS[r][c] in ".,:;1q" and printed.get(r, " " * 38)[c] != ROWS[r][c]]
ok("the 15 that are left hold 24 bits at most", (len(left), sum(1 if ch in "1q" else 2 for ch in left)) == (15, 24))

# 6c. The 40 marks as two block heights, 8221 and 175310. The headers are from the main network; their heights are from explorers
def number(mark):
    """The marks as one hexadecimal number, q = 0 and 1 = 1, with this mark at (17, 20)."""
    return f"""{int("".join("0" if (mark if (r, c) == (17, 20) else ROWS[r][c]) == "q" else "1" for r in range(19) for c in range(38)
                   if (r, c) not in field and ROWS[r][c] in "q1"), 2):010x}"""


ways = [1]  # ways to deal ones to ten hex digits below 10: one 0, four digits with one 1, four with two, one with three
for _ in range(10):
    ways = [sum(ways[i - j] * n for j, n in enumerate((1, 4, 4, 1)) if 0 <= i - j < len(ways)) for i in range(len(ways) + 3)]
ok("the marks read as 0x8221175310; one string in ten with 13 ones among 40 has no letter either",
   number("q") == "8221175310" and round(math.comb(40, 13) / ways[13], 1) == 10.5)
ok("with the converter's own mark at (17, 20) the second height is 175314", made[17][20] == "1" and number("1") == "8221175314")
TIMES = {
    "2009-03-21 12:47:33": "01000000937fe3ff929a4d2c7f20c68668bdc8bb9d1f2ed5826a8f37dca01c980000000069fd61546d0d649dae82a586dc275484808dc53290d6aa30a57a7eb232827736e5e1c449ffff001d002a1010",
    "2012-04-12 02:21:20": "010000001b462405bb742e6fb0b808150c1d1a947c08722d7d0d88d016020000000000003c9e6182384af756a5a7c2c44028f78a07a480ea0eb09737ae91eee279696c1c203c864f7e500a1a5369115b",
    "2012-04-12 02:36:37": "0100000020dbdf69eb76b7d84b718d18e331db0a3f57d996e57346ec1501000000000000e56d9c0d63e7900dbd672c30d687214bf6dd2be06523c2afb692582a7cffa98eb53f864f7e500a1a0bee0f0f"}
heads = {when: bytes.fromhex(h) for when, h in TIMES.items()}
ok("blocks 8221, 175310 and 175314 carry the times 12:47:33, 02:21:20 and 02:36:37, with valid proof of work", all(
   datetime.datetime.fromtimestamp(int.from_bytes(h[68:72], "little"), datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S") == when
   and int.from_bytes(dsha(h), "little") < int.from_bytes(h[72:75], "little") * 256 ** (h[75] - 3) for when, h in heads.items()))

# 6d. Zenon's genesis names a Bitcoin block: ExtraData from the genesis file, the block's header from the main network
EXTRA = "000000000000000000004dd040595540d43ce8ff5946eeaa403fb13d0e582d8f#We are all Satoshi#Don't trust. Verify"
HEAD = bytes.fromhex("006000200a58be4228b9cbdfa2e7298f542e3f804a2c9618faac0b000000000000000000ed01ff3844dfeddf01d41ac3949fb7ec80989b335ed3fdee3dbbba5e2f9c1e8ef9c99c61ea690c1750bde4af")
ok("Zenon's genesis names Bitcoin block 710,968 of 23 November 2021, the 1,337th from 709,632 on", dsha(HEAD)[::-1].hex() == EXTRA.split("#")[0]
   and datetime.datetime.fromtimestamp(int.from_bytes(HEAD[68:72], "little"), datetime.timezone.utc) == datetime.datetime(2021, 11, 23, 11, 1, 13, tzinfo=datetime.timezone.utc)
   and len(range(709632, 710968 + 1)) == 1337)

# 7. The block that burned the prize on Zenon: rebuild its hash, check its signature under the derived key
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

BURN = D["burn"]


def unbech(s):
    acc = bits = 0
    out = []
    for ch in s[s.rindex("1") + 1:-6]:
        acc, bits = (acc << 5) | CH.index(ch), bits + 5
        if bits >= 8:
            bits -= 8
            out.append((acc >> bits) & 255)
    return bytes(out)


def zenon_hash(b):
    u64, h3 = (lambda n: n.to_bytes(8, "big")), (lambda x: hashlib.sha3_256(x).digest())
    return h3(b"".join([
        u64(b["version"]), u64(b["chainIdentifier"]), u64(b["blockType"]), bytes.fromhex(b["previousHash"]), u64(b["height"]),
        bytes.fromhex(b["momentumAcknowledged"]["hash"]), u64(b["momentumAcknowledged"]["height"]), unbech(b["address"]),
        unbech(b["toAddress"]), int(b["amount"]).to_bytes(32, "big"), unbech(b["tokenStandard"]), bytes.fromhex(b["fromBlockHash"]),
        h3(b"".join(bytes.fromhex(d["hash"]) for d in b["descendantBlocks"])), h3(base64.b64decode(b["data"])),
        u64(b["fusedPlasma"]), u64(b["difficulty"]), bytes.fromhex(b["nonce"])]))


digest = zenon_hash(BURN)
ok("the burn block's hash", digest.hex() == BURN["hash"], BURN["hash"][:16])
ok("it sends the whole prize from the prize address and calls Burn()", BURN["address"] == TARGET and BURN["amount"] == "474513400000"
   and base64.b64decode(BURN["data"]) == hashlib.sha3_256(b"Burn()").digest()[:4])
try:
    Ed25519PublicKey.from_public_bytes(pub).verify(base64.b64decode(BURN["signature"]), digest); signed = True
except InvalidSignature:
    signed = False
ok("the key from the twelve words signed it", signed and base64.b64decode(BURN["publicKey"]) == pub, pub.hex()[:16])
ok("signing it again gives the same signature, so nothing is hidden in it", secret(PREFIX + pt.split()).sign(digest) == base64.b64decode(BURN["signature"]))

# 8. The two greens of the picture posted on 15 November 2021 (measured by tools/official_picture.py)
tint = {(r, c): g for r, row in enumerate(D["greens"]) for c, g in enumerate(row, 6) if g != " "}
words = {(r, c) for r, row in enumerate(ROWS) for m in re.finditer(r"[A-Za-z]\w*", row) for c in range(*m.span())}
ok("the two greens cover every printed character, 296 and 74", set(tint) == {(r, c) for r in range(19) for c in range(38) if ROWS[r][c] != " "}
   and [list(tint.values()).count(g) for g in "w."] == [296, 74], len(tint))
ok("a code editor's rule explains them all: one green inside words, the other outside", all((g == "w") == (k in words) for k, g in tint.items()))

# 9. A second text in the envelope, for another key. AES-GCM doesn't forbid that, but it takes 16 bytes that may turn into noise
# (https://eprint.iacr.org/2019/016). Here the four words fill all 23.
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes


def mul(x, y):
    """A product in the field that GCM's tag is made in, with 2^128 elements."""
    z = 0
    for i in range(127, -1, -1):
        z ^= y if x >> i & 1 else 0
        y = y >> 1 ^ (0xE1 << 120 if y & 1 else 0)
    return z


def power(x, n):
    out = 1 << 127  # the field's one
    while n:
        out, x, n = mul(out, x) if n & 1 else out, mul(x, x), n >> 1
    return out


def tagger(word):
    """The two numbers that make a tag from a ciphertext, for a key word and the puzzle's nonce."""
    aes = Cipher(algorithms.AES(hashlib.sha256(word).digest()), modes.ECB()).encryptor()
    h = int.from_bytes(aes.update(bytes(16)), "big")
    return h, int.from_bytes(aes.update(mul(mul(int.from_bytes(nonce, "big"), h) ^ 128, h).to_bytes(16, "big")), "big")


def tagged(c, h, s):
    x = mul(mul(mul(int.from_bytes(c[:16], "big"), h) ^ int.from_bytes(c[16:].ljust(16, b"\0"), "big"), h) ^ 8 * len(c), h)
    return (x ^ s).to_bytes(16, "big")


(h1, s1), (h2, s2) = tagger(b"Taproot"), tagger(b"another key")
ok("the tag, worked out by hand", tagged(ct, h1, s1) == tag, tag.hex()[:16])
first = mul(mul(int.from_bytes(ct[16:].ljust(16, b"\0"), "big"), power(h1, 2) ^ power(h2, 2)) ^ mul(8 * len(ct), h1 ^ h2) ^ s1 ^ s2,
            power(power(h1, 3) ^ power(h2, 3), 2**128 - 2)).to_bytes(16, "big")
two = first + ct[16:] + tagged(first + ct[16:], h1, s1)
both = [AESGCM(hashlib.sha256(w).digest()).decrypt(nonce, two, None) for w in (b"Taproot", b"another key")]
ok("with the puzzle's nonce a text can be sealed for two keys, but its first 16 bytes are noise", both[0][16:] == pt.encode()[16:] and not both[0][:16].isascii(), both[0])
spread = {0: 1}  # how many phrases of four words have how many letters
for _ in range(4):
    spread = {n: sum(k * sum(len(w) == n - m for w in WORDS) for m, k in spread.items()) for n in range(3, 33)}
phrases = spread[len(ct) - 3] / 16  # with three blanks, and a checksum that fits the eight known words
tries = 8 * len(ct + tag) - math.log2(phrases) - len(ct) * math.log2(95)
ok("a second text of printable characters takes more than 2^120 nonces and keys", tries > 120, f"2^{tries:.1f}")

print("\nALL PASS" if not fails else f"\n{fails} FAILED")
sys.exit(1 if fails else 0)
