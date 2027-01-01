#!/usr/bin/env python3
"""Does everything outside this repository still do what the page needs? Run it now and then, it takes about a minute.

- The live pages and the small files for search engines are the ones in public/.
- Both Bitcoin explorers give the 19 transactions exactly as they stand in data/data.json, and let the page read them.
- Both Zenon nodes give the prize account with the burn block as it stands there, and let the page ask.
- Every link on the page and in the notes still opens, and none leads to another site than it says. Some sites turn scripts
  away; those are listed, so that somebody can open them by hand. Links to web.archive.org are left out: it answers slowly.

Needs only Python and a connection. It sends nothing but these requests.

Usage: python3 tests/live.py
"""
import concurrent.futures
import hashlib
import html
import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://709632.com"
DATA = json.loads((ROOT / "data" / "data.json").read_text(encoding="utf-8"))
PAGE = (ROOT / "public" / "index.html").read_text(encoding="utf-8")
NOTES = (ROOT / "public" / "notes.html").read_text(encoding="utf-8")
SMALL = ("robots.txt", "sitemap.xml", "indexnow-709632.txt")
POLICY = re.search(r"connect-src ([^;]+);", PAGE)[1].split()
SAME = {"youtu.be": "youtube.com", "twitter.com": "x.com"}  # names that belong together
failed = 0


def check(name, ok, detail=""):
    global failed
    failed += not ok
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail else ""), flush=True)


def fetch(url, data=None, method=None, origin=False, tries=3):
    """The answer's address, headers and body."""
    head = {"User-Agent": "Mozilla/5.0 (compatible; link check)", "Accept": "*/*"}
    if origin:
        head["Origin"] = SITE
    if data is not None:
        head["Content-Type"] = "application/json"
    if method == "OPTIONS":
        head.update({"Access-Control-Request-Method": "POST", "Access-Control-Request-Headers": "content-type"})
    for n in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data=data, method=method, headers=head), timeout=30) as r:
                return r.geturl(), r.headers, r.read()
        except urllib.error.HTTPError as e:
            if e.code < 500 and e.code != 429 or n + 1 == tries:
                raise
        except OSError:
            if n + 1 == tries:
                raise
        time.sleep(3 * (n + 1))


def readable(headers):
    return headers.get("Access-Control-Allow-Origin") in ("*", SITE)


def owner(url):
    """The last two parts of a host name."""
    name = ".".join(urlsplit(url).hostname.split(".")[-2:])
    return SAME.get(name, name)


def explorer(host):
    try:
        got = [fetch(f"{host}/api/tx/{t}/hex", origin=True) for t in DATA["txids"]]
        same = sum(body.decode().strip() == raw for (_, _, body), raw in zip(got, DATA["raw"]))
        check(f"{host} has the 19 transactions, and the page may read them", same == 19 and all(readable(h) for _, h, _ in got), f"{same} of 19")
    except OSError as e:
        check(f"{host} has the 19 transactions, and the page may read them", False, str(e))


def node(host):
    burn = DATA["burn"]
    ask = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "ledger.getAccountBlocksByHeight", "params": [burn["address"], 1, 50]}).encode()
    try:
        _, leave, _ = fetch(host, method="OPTIONS", origin=True)
        _, headers, body = fetch(host, data=ask, origin=True)
        blocks = json.loads(body)["result"]["list"]
        second = next(b for b in blocks if b["height"] == 2)
        same = all(second[k] == burn[k] for k in ("hash", "signature", "publicKey", "amount", "toAddress", "previousHash", "data"))
        check(f"{host} has the burn block, and the page may ask", same and readable(leave) and readable(headers), f"{len(blocks)} blocks")
    except (OSError, KeyError, TypeError, StopIteration, ValueError) as e:
        check(f"{host} has the burn block, and the page may ask", False, repr(e))


def link(url):
    """None if it is fine, else what is wrong, and whether a person has to look."""
    try:
        there, _, body = fetch(url)
    except urllib.error.HTTPError as e:
        return (f"{e.code}, turns scripts away", True) if e.code in (401, 403, 429) else (str(e.code), False)
    except OSError as e:
        return str(e), False
    if owner(there) != owner(url):
        return f"leads to {urlsplit(there).hostname}", False
    if re.fullmatch(r"https://t\.me/\w+/\d+", url) and b"tgme_widget_message_error" in fetch(url + "?embed=1&mode=tme")[2]:
        return "the post is gone", False
    return None


def main():
    for name, path, text in (("page", "/", PAGE), ("notes page", "/notes", NOTES)):
        live = hashlib.sha256(fetch(SITE + path)[2]).hexdigest()
        mine = hashlib.sha256(text.encode()).hexdigest()
        check(f"the live {name} is the one in public/", live == mine, f"{live[:12]} and {mine[:12]}")
    odd = [n for n in SMALL if fetch(f"{SITE}/{n}")[2] != (ROOT / "public" / n).read_bytes()]
    check("search engines get the files that are in public/", not odd, ", ".join(odd) or ", ".join(SMALL))
    for host in POLICY:
        (node if ":" in host.split("//")[1] else explorer)(host)
    links = sorted({html.unescape(u) for u in re.findall(r"""href=["'](https?://[^"$]+?)["'][ >]""", PAGE + NOTES)} - {""})
    links = [u for u in links if not u.startswith("https://web.archive.org/")]
    with concurrent.futures.ThreadPoolExecutor(8) as pool:
        found = dict(zip(links, pool.map(link, links)))
    bad = [f"{u}: {w[0]}" for u, w in found.items() if w and not w[1]]
    check(f"the {len(links)} links open, and none leads elsewhere", not bad, "; ".join(bad))
    for u, w in found.items():
        if w and w[1]:
            print(f"look yourself: {u} ({w[0]})")
    print("\nALL PASS" if not failed else f"\n{failed} FAILED")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
