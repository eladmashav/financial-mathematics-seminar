#!/usr/bin/env bash
# Rebuilds deck/deck.html + deck/deck.pdf and docs/summary_he.pdf with headless Chrome (fonts load from Google Fonts).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; cd "$ROOT"
CHROME="${CHROME:-google-chrome}"
python3 tools/build_deck.py deck/source deck
"$CHROME" --headless=new --no-sandbox --disable-gpu --virtual-time-budget=15000 --no-pdf-header-footer \
  --print-to-pdf=deck/deck.pdf "file://$ROOT/deck/deck.html"
"$CHROME" --headless=new --no-sandbox --disable-gpu --virtual-time-budget=15000 --no-pdf-header-footer \
  --print-to-pdf=docs/summary_he.pdf "file://$ROOT/docs/summary_he.source.html"
