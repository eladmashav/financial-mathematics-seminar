#!/usr/bin/env bash
# Sets up the original Lopez-Lira simulator at the exact commit we used, and adds our files.
# Usage: bash repro/setup.sh        (run from the repository root)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/.." && pwd)"
UP="$ROOT/upstream"
COMMIT=a09d51b48ff7ac02b127e0fdcf0cc530f9ead90d

if [ ! -e "$UP/.git" ]; then
  if [ -f "$ROOT/.gitmodules" ] && git -C "$ROOT" rev-parse >/dev/null 2>&1; then
    git -C "$ROOT" submodule update --init upstream     # repo cloned without --recursive
  else
    git clone https://github.com/alejandroll10/llm_trading_sim.git "$UP"
  fi
fi
git -C "$UP" checkout -q "$COMMIT"

# 1) Python 3.11 env with the exact pinned versions (numpy 1.26.4 does not build on 3.13)
cd "$UP"
if command -v uv >/dev/null; then
  uv venv -q -p python3.11 .venv
  uv pip install -q -p .venv -r requirements.txt pytest
else
  python3.11 -m venv .venv
  .venv/bin/pip install -q -r requirements.txt pytest
fi

# 2) Our LLM config (GPT-4o through the OpenAI API, no key inside)
cp "$HERE/config/llm_config.py" src/llm_config.py

# 3) Our scenarios (picked up automatically from src/scenarios/configs/)
cp "$HERE"/scenarios/*.yaml src/scenarios/configs/

# 4) Optional midpoint price rule (off unless NO_TRADE_PRICE_RULE=midpoint)
git apply --check "$HERE/patches/midpoint_price_rule.patch" 2>/dev/null \
  && git apply "$HERE/patches/midpoint_price_rule.patch" || echo "midpoint patch already applied"

.venv/bin/pytest -q | tail -1   # expected: 258 passed
echo "Setup done. Next: bash repro/run_deterministic.sh"
