#!/usr/bin/env bash
# Build, check, deploy to Vercel production, then prove the new version is live.
# Usage: bash scripts/deploy.sh
#
# Why the verification: Vercel keeps serving the previous version when a deploy
# fails, so "the site loads" proves nothing. We check the deploy's own status,
# then run the smoke test, which compares the live page with this folder.
set -euo pipefail
cd "$(dirname "$0")/.."
python scripts/build.py
python scripts/check.py

log=$(mktemp)
if ! npx vercel deploy --prod --yes 2>&1 | tee "$log"; then
  echo "DEPLOY FAILED (see output above). The previous version is still live."; exit 1
fi
if grep -qE '"status": "error"|deploy_failed|^Error:' "$log"; then
  echo "DEPLOY FAILED (see output above). The previous version is still live."; exit 1
fi
grep -o "Production URL: [^\"]*" "$log" || true
sleep 5
bash scripts/smoke.sh
