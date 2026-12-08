"""Pre-deploy checks: JavaScript syntax, secrets, placeholders and required files.

Usage:  python scripts/check.py      (exit code 1 on any failure)
Needs Node.js on PATH for the syntax check.
"""
import pathlib, re, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
fail = False

def bad(msg):
    global fail
    fail = True
    print("FAIL", msg)

# 1. Inline <script> blocks parse
for name in ["index.html", "app.html", "src/app.source.html"]:
    html = (ROOT / name).read_text(encoding="utf-8")
    for i, js in enumerate(re.findall(r"<script>(.*?)</script>", html, re.S)):
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
            f.write(js)
        r = subprocess.run(["node", "--check", f.name], capture_output=True, text=True)
        if r.returncode:
            bad(f"{name} script #{i}: {r.stderr.strip().splitlines()[-1]}")
r = subprocess.run(["node", "--check", str(ROOT / "api" / "ask.js")], capture_output=True, text=True)
if r.returncode:
    bad("api/ask.js: " + r.stderr.strip())

# 2. No API keys committed anywhere
for p in ROOT.rglob("*"):
    if p.is_file() and not any(x in p.parts for x in ("node_modules", ".git", ".vercel")) and p.suffix in {".html", ".js", ".py", ".md", ".json", ".txt", ".example"}:
        if re.search(r"sk-ant-[A-Za-z0-9_-]{10,}", p.read_text(encoding="utf-8", errors="ignore")):
            bad(f"possible API key in {p.relative_to(ROOT)}")

# 3. app.html is up to date with the source
built = (ROOT / "app.html").read_text(encoding="utf-8")
if "Resume Studio App" not in built:
    bad("app.html looks unbuilt; run python scripts/build.py")

# 4. Reminders (warnings only)
for name in ["privacy.html", "terms.html"]:
    if "[your contact email]" in (ROOT / name).read_text(encoding="utf-8"):
        print("WARN", f"{name} still has the [your contact email] placeholder")

for need in ["index.html", "app.html", "privacy.html", "terms.html", "og.png", "robots.txt", "vercel.json", "api/ask.js"]:
    if not (ROOT / need).exists():
        bad(f"missing {need}")

print("checks failed" if fail else "all checks passed")
sys.exit(1 if fail else 0)
