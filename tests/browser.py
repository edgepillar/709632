"""Shared helpers for the Playwright scripts: page URL and a Chromium that works on most machines."""
import os
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "public" / "index.html"
URL = PAGE.as_uri()

# Requests that may fail in sandboxes without internet; they don't affect behaviour.
IGNORED_CONSOLE = ("fonts.googleapis.com", "fonts.gstatic.com", "ERR_TUNNEL_CONNECTION_FAILED",
                   "ERR_NAME_NOT_RESOLVED", "ERR_INTERNET_DISCONNECTED", "Failed to load resource")


async def launch(p):
    """Use CHROME_PATH if set, else Playwright's bundled Chromium, else a system Chrome/Chromium."""
    args = ["--no-sandbox"]
    path = os.environ.get("CHROME_PATH")
    if path:
        return await p.chromium.launch(executable_path=path, args=args)
    try:
        return await p.chromium.launch(args=args)
    except Exception as first:
        for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser"):
            exe = shutil.which(name)
            if exe:
                return await p.chromium.launch(executable_path=exe, args=args)
        raise RuntimeError("No Chromium found. Run `python3 -m playwright install chromium` "
                           "or set CHROME_PATH to a Chrome/Chromium binary.") from first


async def ready(pg):
    """Wait until the page has finished its start-up work (verification log and first meter run)."""
    await pg.wait_for_function("document.querySelectorAll('#vLog li').length >= 9", timeout=30000)
    await pg.wait_for_function("document.querySelector('#mOut').textContent.length > 10", timeout=60000)
