#!/usr/bin/env bash
# Smoke test the live site. Exits non-zero on any failure.
# Usage: bash scripts/smoke.sh [base-url]      (default https://getresumestudio.com)
set -uo pipefail
cd "$(dirname "$0")/.."
B="${1:-https://getresumestudio.com}"
fail=0
ok(){ printf "  ok    %s\n" "$1"; }
bad(){ printf "  FAIL  %s\n" "$1"; fail=1; }

echo "Smoke test: $B"
for p in / /app /privacy /terms /og.png /robots.txt; do
  code=$(curl -sL -o /dev/null -w "%{http_code}" "$B$p?smoke=$RANDOM")
  [ "$code" = 200 ] && ok "$p $code" || bad "$p returned $code"
done
for p in /src/app.source.html /scripts/build.py /DESIGN.md; do
  code=$(curl -sL -o /dev/null -w "%{http_code}" "$B$p")
  [ "$code" = 404 ] && ok "$p hidden (404)" || bad "$p should be 404, got $code"
done

# The live home page must be the version in this folder
want=$(grep -o "<title>[^<]*" index.html | head -1)
have=$(curl -s "$B/?smoke=$RANDOM" | grep -o "<title>[^<]*" | head -1)
[ "$want" = "$have" ] && ok "live title matches local index.html" || bad "live title differs: '${have#<title>}' vs local '${want#<title>}'"

# AI endpoint: allowed origin works, foreign origin is refused
r=$(curl -s -X POST "$B/api/ask" -H "Content-Type: application/json" -H "Origin: $B" \
  -d '{"prompt":"Act as a recruiter. Return JSON only: {\"title\":\"\"} for: SOC Analyst I, Splunk SIEM.","tier":"quick"}')
echo "$r" | grep -q '"text"' && ok "/api/ask answered" || bad "/api/ask: $r"
r=$(curl -s -X POST "$B/api/ask" -H "Content-Type: application/json" -H "Origin: https://example.com" -d '{"prompt":"x"}')
echo "$r" | grep -q "Forbidden origin" && ok "/api/ask refuses other origins" || bad "origin lock: $r"

[ $fail = 0 ] && echo "smoke test passed" || echo "smoke test FAILED"
exit $fail
