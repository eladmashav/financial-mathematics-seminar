#!/usr/bin/env bash
# GPT-4o runs. These COST MONEY (about $0.73 per 15-round run with 8 agents; about $11 for everything below).
# Needs OPENAI_API_KEY in upstream/.env or in the environment. Never commit the key.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT/upstream"
PY=.venv/bin/python
: "${OPENAI_API_KEY:?Set OPENAI_API_KEY (or put it in upstream/.env and export it)}"

# Stage 1: the paper's own scenarios as defined in the code (temperature 0, seed 42 = code defaults)
$PY src/run_base_sim.py paper_price_discovery_above
$PY src/run_base_sim.py paper_price_discovery_below

# Stage 3c: composition check: 2 pessimistic instead of 2 optimistic
$PY src/run_base_sim.py llm_pess_above
$PY src/run_base_sim.py llm_pess_below

# Stage 2 with GPT-4o: no cash / no shares
$PY src/run_base_sim.py llm_no_cash
$PY src/run_base_sim.py llm_no_shares

# Stage 3b: 5 seeds per start price, temperature 0.7 (about $7.45)
$PY src/run_sweep.py paper_price_discovery_above --seeds 1 2 3 4 5 --temperatures 0.7 --yes
$PY src/run_sweep.py paper_price_discovery_below --seeds 1 2 3 4 5 --temperatures 0.7 --yes

$PY "$ROOT/repro/summarize.py" paper_price_discovery_above paper_price_discovery_below \
    llm_pess_above llm_pess_below llm_no_cash llm_no_shares
