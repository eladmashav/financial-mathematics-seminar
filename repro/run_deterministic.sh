#!/usr/bin/env bash
# All runs that need no LLM and no API key (free, exactly reproducible).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT/upstream"
PY=.venv/bin/python

# Stage 2: mechanism edge cases (simple deterministic traders)
for s in edge_normal edge_no_cash edge_no_shares edge_one_sided edge_scarce_cash; do
  $PY src/run_base_sim.py "$s"
done

# Stage 3a: the paper's infinite-horizon test (Sec. 3.2.3) with rule-based traders, original price rule (best ask)
$PY src/run_base_sim.py det_above
$PY src/run_base_sim.py det_below

# Stage 3b: same traders, midpoint rule for no-trade rounds
NO_TRADE_PRICE_RULE=midpoint $PY src/run_base_sim.py det_above_mid
NO_TRADE_PRICE_RULE=midpoint $PY src/run_base_sim.py det_below_mid

$PY "$ROOT/repro/summarize.py" edge_normal edge_no_cash edge_no_shares edge_one_sided edge_scarce_cash \
    det_above det_below det_above_mid det_below_mid
