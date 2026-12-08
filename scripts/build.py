"""Build app.html (the public app page) from src/app.source.html.

src/app.source.html is the single source of truth for the app. The same file is
published unchanged as the claude.ai artifact; this script adds the website-only
bits (favicon, noindex, link back to the home page, legal links) and writes app.html.

Usage:  python scripts/build.py
"""
import pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
src = (ROOT / "src" / "app.source.html").read_text(encoding="utf-8")
home = (ROOT / "index.html").read_text(encoding="utf-8")
icon = home.split('<link rel="icon"')[1].split(">")[0]  # reuse the home page favicon

REPLACEMENTS = [
    ("<title>Resume Studio</title>",
     '<title>Resume Studio App</title><meta name="robots" content="noindex"><link rel="icon"' + icon + ">"),
    ("<header><h1>Resume Studio</h1>",
     '<header><a href="/" style="text-decoration:none;color:inherit"><h1>Resume Studio</h1></a>'),
    ("Nothing is ever invented about you.</footer>",
     'Nothing is ever invented about you. · <a href="/privacy">Privacy</a> · <a href="/terms">Terms</a></footer>'),
]
for old, new in REPLACEMENTS:
    if old not in src:
        sys.exit(f"build.py: expected text not found in src/app.source.html:\n  {old}")
    src = src.replace(old, new)

(ROOT / "app.html").write_text(src, encoding="utf-8")
print("built app.html from src/app.source.html")
