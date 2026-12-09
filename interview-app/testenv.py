"""Shared setup for the interview app tests, so they run from any clone of the repo.

Environment variables (all optional):
  APP_HTML   the app page to test (default: index.html next to this file)
  BANK_JSON  the problem bank (default: the first that exists of bank/problems.json,
             /mnt/project-files/problem-bank/problems.json and bank/problems.example.json).
             Some tests need a real bank: several DSA, AI and behavioral entries.
  TEST_OUT   folder for the generated test pages (default: <temp dir>/mir-tests)
  CHROME     Chrome or Chromium binary (default: /usr/bin/google-chrome if it exists,
             otherwise Playwright's own Chromium from `playwright install chromium`)
"""
import os, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
APP = Path(os.environ.get("APP_HTML") or HERE / "index.html").resolve()


def _bank():
    if os.environ.get("BANK_JSON"):
        return Path(os.environ["BANK_JSON"]).resolve()
    for p in (ROOT / "bank" / "problems.json",
              Path("/mnt/project-files/problem-bank/problems.json"),
              ROOT / "bank" / "problems.example.json"):
        if p.is_file():
            return p
    raise SystemExit("No problem bank found. Set BANK_JSON to a problems.json file.")


BANK = _bank()
OUT = Path(os.environ.get("TEST_OUT") or Path(tempfile.gettempdir()) / "mir-tests").resolve()
OUT.mkdir(parents=True, exist_ok=True)
os.chdir(OUT)  # the tests write and read their generated pages (l.html and variants) here


def url(name):
    """file:// URL of a generated test page."""
    return (OUT / name).as_uri()


def chrome():
    """Keyword arguments for chromium.launch()."""
    c = os.environ.get("CHROME") or ("/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else "")
    return {"executable_path": c} if c else {}
