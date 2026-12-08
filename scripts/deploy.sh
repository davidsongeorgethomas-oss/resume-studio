#!/usr/bin/env bash
# Build, check and deploy the site to Vercel production.
# Usage: bash scripts/deploy.sh
set -euo pipefail
cd "$(dirname "$0")/.."
python scripts/build.py
python scripts/check.py
npx vercel deploy --prod --yes
