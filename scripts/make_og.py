"""Render the 1200x630 social share image (og.png) from design/og-src.html.

Uses Microsoft Edge (or Chrome) in headless mode, then optimises the PNG with Pillow.
Usage:  python scripts/make_og.py
"""
import pathlib, shutil, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CANDIDATES = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    shutil.which("google-chrome") or "", shutil.which("chromium") or "", shutil.which("msedge") or "",
]
browser = next((c for c in CANDIDATES if c and pathlib.Path(c).exists()), None)
if not browser:
    sys.exit("make_og.py: no Edge/Chrome found")

out = ROOT / "og.png"
src = (ROOT / "design" / "og-src.html").as_uri()
subprocess.run([browser, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--virtual-time-budget=5000",
                "--force-device-scale-factor=1", "--window-size=1200,630", f"--screenshot={out}", src], check=True)
try:
    from PIL import Image
    im = Image.open(out)
    assert im.size == (1200, 630), im.size
    im.convert("RGB").save(out, optimize=True)
except ImportError:
    print("Pillow not installed; skipped optimisation")
print(f"wrote {out} ({out.stat().st_size // 1024} KB)")
