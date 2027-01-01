# Financial Mathematics Seminar
## Can LLMs Trade? A replication of Lopez-Lira (arXiv:2504.10789)

**Original paper:** Alejandro Lopez-Lira, *Can Large Language Models Trade? Testing Financial Theories with LLM Agents in Market Simulations*,
arXiv:2504.10789 ([abstract](https://arxiv.org/abs/2504.10789), [HTML v1](https://arxiv.org/html/2504.10789v1), [PDF](https://arxiv.org/pdf/2504.10789)).
**Original code:** [github.com/alejandroll10/llm_trading_sim](https://github.com/alejandroll10/llm_trading_sim) (included here as the `upstream/` submodule, commit `a09d51b`).

Financial-mathematics seminar project. We re-ran the code of
*"Can Large Language Models Trade? Testing Financial Theories with LLM Agents in Market Simulations"*
(A. Lopez-Lira, arXiv:2504.10789v1) and tested its main result (Section 3.2.3): LLM traders correct an
undervalued price (start at $14) but not an overvalued one (start at $56), fundamental value $28.

**Short version.** With GPT-4o at temperature 0 the convergence from 14 was not reproduced (14 → 16.55),
and from 56 there was not a single trade in 15 rounds. The same asymmetry appears with the author's own
rule-based traders and no AI at all, and changing one line (how the price is recorded in a round with no
trade: best ask → bid/ask midpoint) flips it. Over five seeds at temperature 0.7 the difference between
56 and 14 is not significant (Welch t = 1.13, p = 0.31).

Full write-up (Hebrew): [`docs/summary_he.pdf`](docs/summary_he.pdf). Slides (English): [`deck/deck.pdf`](deck/deck.pdf).

## Contents

| Path | What |
|---|---|
| `docs/summary_he.pdf` | Summary: the paper, what we did, findings, conclusions, improvements (Hebrew) |
| `docs/runs_explained_he.pdf` | Every run explained in detail (Hebrew) |
| `docs/paper_summary_faq_he.pdf` | Paper summary and lecture Q&A (Hebrew) |
| `docs/interim_results_he.md` | Interim results without AI (Hebrew) |
| `deck/deck.pdf`, `deck/deck.html` | Lecture slides, 24 slides (English); `deck/speaker_notes.md` has the notes |
| `deck/source/` | Slide sources; `tools/build_deck.py` rebuilds `deck.html` |
| `repro/setup.sh` | Clones the original simulator at commit `a09d51b`, installs it, adds our changes |
| `repro/run_deterministic.sh` | All runs without an LLM (free, about 1 minute) |
| `repro/run_gpt4o.sh` | All GPT-4o runs (costs about $11 in OpenAI API usage) |
| `repro/scenarios/*.yaml` | Our 13 scenarios |
| `repro/patches/midpoint_price_rule.patch` | Optional midpoint price rule, switched on with `NO_TRADE_PRICE_RULE=midpoint` |
| `repro/config/llm_config.py` | GPT-4o via the OpenAI API (`gpt-4o-2024-11-20`); no key inside |
| `repro/summarize.py` | Prints prices, volumes and final holdings from the run logs |
| `results/deterministic/` | Raw CSVs of the no-AI runs (re-run 19 Dec 2026, identical to the original 3 Dec runs) |
| `results/gpt4o/` | GPT-4o result tables (runs of 5 Dec 2026; raw logs were not kept) |
| `upstream/` | Git submodule: the author's simulator, pinned at commit `a09d51b` (unmodified; `setup.sh` applies our changes locally) |
| `tools/welch_test.py` | Welch t-test and sample-size calculation for the 5-seed runs |
| `tools/build_deck.py`, `tools/build_pdfs.sh` | Rebuild the slide PDF/HTML and the summary PDF |
| `other_simulations/` | Two earlier teaching simulations from the seminar (other papers, see its README) |

## How to reproduce

Requirements: git, Python 3.11 (the pinned numpy 1.26.4 does not build on 3.13), optionally `uv`.

```bash
git clone --recursive https://github.com/eladmashav/financial-mathematics-seminar   # --recursive also fetches the upstream submodule
bash repro/setup.sh            # installs the simulator in ./upstream and adds our files; 258 tests should pass
bash repro/run_deterministic.sh
# GPT-4o (paid): put OPENAI_API_KEY in your environment, never in the repo
export OPENAI_API_KEY=...      
bash repro/run_gpt4o.sh
```

Expected no-AI results (15 rounds, infinite horizon, no short selling):

| Start | Price rule | Final price | Share of gap to 28 closed | Rounds with no trade |
|---|---|---|---|---|
| 56 | original (best ask) | 50.13 | 21% | 13 / 15 |
| 14 | original (best ask) | 23.03 | 64% | 10 / 15 |
| 56 | midpoint | 40.07 | 57% | 10 / 15 |
| 14 | midpoint | 19.00 | 36% | 10 / 15 |

## Notes

- The simulator is included as a git submodule (`upstream/`) that points at https://github.com/alejandroll10/llm_trading_sim,
  commit `a09d51b`, rather than as a copy: the upstream repository has no license file. Our changes are kept
  separately in `repro/` and applied by `setup.sh`.
- Small helper scripts used on 5 Dec 2026 to build the earlier Hebrew deck and PDFs were in a temporary workspace and
  were not kept. Every script that produced a number in the results is included here.
- In the upstream code the paper's model constant is `gpt-oss-120b` (`src/scenarios/paper_scenarios.py`, line 24),
  while the paper text says GPT-4o. We ran GPT-4o.
- The price rule we changed is `calculate_price_from_book` in
  `src/market/orders/order_book/order_book_queries.py` (lines 33-41 at commit `a09d51b`).

## Sources

- Lopez-Lira, A. *Can Large Language Models Trade? Testing Financial Theories with LLM Agents in Market Simulations.* arXiv:2504.10789v1.
- Code: https://github.com/alejandroll10/llm_trading_sim, commit a09d51b.
