"""Shared helpers for the Playwright scripts: a local server for public/ and a browser that works on most machines."""
import asyncio
import functools
import http.server
import json
import os
import shutil
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "public" / "index.html"


class _Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send_error(self, code, message=None, explain=None):
        """Serve 404.html for missing paths, as GitHub Pages does."""
        page = ROOT / "public" / "404.html"
        if code != 404 or not page.is_file():
            return super().send_error(code, message, explain)
        body = page.read_bytes()
        self.send_response(404)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def serve():
    """Serve public/ on a free port. Browsers treat http://localhost as secure, so WebCrypto works."""
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(_Quiet, directory=str(ROOT / "public")))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return f"http://localhost:{httpd.server_port}/"


URL = os.environ.get("SITE_URL") or serve()


async def launch(p, name=None):
    """BROWSER picks chromium (default), firefox or webkit. For Chromium: CHROME_PATH if set, else
    Playwright's bundled build, else a system Chrome/Chromium."""
    name = name or os.environ.get("BROWSER", "chromium")
    if name != "chromium":
        return await getattr(p, name).launch()
    args = ["--no-sandbox"]
    path = os.environ.get("CHROME_PATH")
    if path:
        return await p.chromium.launch(executable_path=path, args=args)
    try:
        return await p.chromium.launch(args=args)
    except Exception as first:
        for exe in map(shutil.which, ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser")):
            if exe:
                return await p.chromium.launch(executable_path=exe, args=args)
        raise RuntimeError("No Chromium found. Run `python3 -m playwright install chromium` "
                           "or set CHROME_PATH to a Chrome/Chromium binary.") from first


async def ask(pg, function, *values):
    """Call a function in the page. The values are written into the call: an old Playwright now and then loses them
    on the way."""
    return await pg.evaluate(f"({function})({', '.join(json.dumps(v) for v in values)})")


async def until(pg, test, arg=None, timeout=30000):
    """Poll a condition. Playwright's own wait_for_function compiles text inside the page, which the page's
    security policy forbids."""
    for _ in range(timeout // 100):
        if await (pg.evaluate(test) if arg is None else ask(pg, test, arg)):
            return
        await asyncio.sleep(0.1)
    raise TimeoutError(f"gave up after {timeout} ms: {test}")


async def ready(pg):
    """Wait until the page has finished its start-up work (verification log and first meter run)."""
    await until(pg, "document.querySelectorAll('#vLog li').length >= 9", timeout=60000)
    await until(pg, "document.querySelector('#mOut').textContent.length > 10", timeout=120000)
