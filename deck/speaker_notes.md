# Speaker notes: Can Trading Happen Without Humans? A Replication of Lopez-Lira

## Slide 1 (cover)

Opening. The question in the title is ours; the paper’s own title is “Can Large Language Models Trade? Testing Financial Theories with LLM Agents in Market Simulations” (arXiv:2504.10789). The topic: a 2025 paper that built a simulated stock market in which every trader is an AI agent, and asked how prices behave. The orange and blue lines in the background preview the main experiment: a price that starts too high and one that starts too low; the dashed line is the true value. Source: arXiv:2504.10789.

## Slide 2 (why)

From the individual to the system. When one trader uses a model, it is a tool. When many traders use the same model, their decisions may be correlated, and that changes the market itself. The paper warns in its conclusion about “widespread correlated behavior” and recommends testing such agents before live deployment (Lopez-Lira, arXiv:2504.10789, Section 4). The idea of the paper: build a lab market where this can be studied without risking real money.

## Slide 3 (paper)

The author is at the University of Florida (title-page footnote). It is a preprint on arXiv in q-fin.CP, so it has not been peer reviewed. The title page says first version November 2024, current version August 2026. The code is open: github.com/alejandroll10/llm_trading_sim. That is what made our own runs possible.

## Slide 4 (question)

The introduction asks two questions explicitly: “Can LLMs execute trading strategies? Do LLMs optimize for profit maximization?” (Section 1). The stated contributions are mainly infrastructure: a protocol for building and validating LLM trading agents, a controlled market environment, and a data-collection system (Section 1). The third question, whether the price reaches true value, is studied in the price-discovery scenarios of Section 3.2.

## Slide 5 (market)

The mechanism: a “continuous double-auction market mechanism that processes orders in discrete trading rounds” (Section 2.1.1). Rounds are needed because the model takes time to answer. Within a round the submission order is randomized, then standard price-time priority. Market and limit orders; an unfilled market order becomes an aggressive limit order (Section 2.1). Rules: “Short selling is NOT allowed” (2.2.14), borrowing is not allowed (2.2.10), and “Transaction costs are set to zero” (Section 3). The main experiment has eight traders (Section 3.2.3).

## Slide 6 (value)

The only bit of maths, and it needs no formula: each round the stock pays “a base payment of $1.40 and a variation of ±$1.00, paid with 50% probability each round” (Section 3), so 2.40 or 0.40. Cash earns a “risk-free interest rate of 5% per round” (Section 3). If cash earns 5% risk free, a stock paying 1.40 on average is worth 1.40 / 0.05 = $28 (Section 3.1, Equation 1). The advantage of a lab: in a real market nobody knows the true value; here we know it exactly, so we can measure how far the price is from it. Each agent starts with 1,000,000 in cash and 10,000 shares (Section 3).

## Slide 7 (agents)

Each agent’s strategy is written in natural language in the system prompt (Section 2.2.1). Agent types from Section 2.2.3: Value Investors “Focus on fundamental analysis and mean reversion”; Momentum Traders “Follow established price trends”; Market Makers “Provide liquidity through symmetric bid-ask spreads”; Sentiment-Based Agents “optimistic and pessimistic variants with biased expectations”. In Appendix A.1.5 the optimist believes there is an 80–90% chance of the maximum dividend. There are also deterministic agents with no AI: always buy, always sell, gap traders, mean-reversion traders, and algorithmic market makers (Section 2.2.3). Note that the speculator gets a single sentence: “Seek to profit from market inefficiencies”.

## Slide 8 (prompt)

Each round, each agent receives a message with the market state (user prompt, Section 2.2.4): last price, round number, the order book, its own cash and shares, five rounds of history, and dividend and interest information (Sections 2.2.8–2.2.12). It must answer in a fixed format (TradeDecisionSchema, Section 2.2.6): a valuation, a price target, a list of orders, and reasoning. The example is from Figure 1: a speculator values the stock at 28, expects 29, and sells 1,000 shares with a 29.50 limit. The model: “GPT-4o as the decision-making engine” (Section 3). The paper does not state which GPT-4o version or what temperature was used.

## Slide 9 (setup)

This is the only experiment in the paper with a described result (Section 3.2.3). The market starts at 56, twice the value of 28, and in a separate run at 14, half the value. 15 rounds with an “infinite horizon”: agents do not know when the market ends, and final wealth uses the last price (Section 2.1.1). Composition: 2 default, 2 optimistic, 2 market makers, 2 speculators. The paper states the 20x endowment for market makers explicitly only for Section 3.2.1; the author’s code uses 20x here too (src/scenarios/paper_scenarios.py). Note: two optimists and no pessimist. This comes back later.

## Slide 10 (result)

The finding, in the paper’s words (Section 3.2.3): starting at 56, “the price fails to converge downwards towards the $28.00 benchmark within the 15 rounds”; starting at 14, “the price exhibits a clear convergence towards the fundamental benchmark”. The author concludes that LLM agents correct undervaluation better than overvaluation, and connects it to bubbles. The paper shows this only in Figure 6, with no table and no numbers. The chart here is our sketch of the verbal description, not data. The question for later: is this caused by the AI, or by something else in the market?

## Slide 11 (claims)

Quotes: “LLMs do not inherently optimize for profit maximization but rather for following instructions accurately” (Section 1). “A key concern is the potential for widespread correlated behavior” (Section 4). “This underscores the critical need for rigorous testing and validation of LLM-based trading systems prior to live deployment” (Section 4). So far, what the paper says. Next: how much it actually shows.

## Slide 12 (sec-problems)

Transition to the critical part. The criticism is not that the idea is bad: a lab for markets of AI agents is important and useful, and the open code is a big strength. The question is how much can be concluded from what the paper reports.

## Slide 13 (p-runs)

A language model is a source of randomness: the same prompt can lead to different decisions. From one run you cannot tell whether the outcome is typical or a fluke. The paper only mentions “multiple decision trials” in the single-decision analysis (Section 2.2.15), with no number. For the market runs themselves: no seeds, no confidence intervals, no tests. Only GPT-4o (Section 3), with no version and no temperature. And no control group in the reported experiments. Section 2.2.3 says the software includes deterministic rule-based agents that “serve as benchmarks and control conditions”, but none of the experiments in Section 3 uses them. There is also no human control group: the paper cites human lab experiments on bubbles only as background (Section 1.1: Weitzel et al. 2020, Kopányi-Peuker and Weber 2021, Kirchler, Huber and Stöckl 2012) and lists hybrid human-LLM markets as future work (Section 4). Without a control, you cannot tell whether the result comes from the AI or from the market. The sketch is illustrative, not data.

## Slide 14 (sec-ours)

We downloaded the original code (commit a09d51b), installed the exact versions from requirements.txt with Python 3.11, and all 258 automated tests of the repository passed. So we work on the author’s code, not an imitation.

## Slide 15 (plan)

Why this order. Stage 1 is a control group: the same market, with the same rounds, endowments and matching, but the traders are simple rule-based agents that already exist in the author’s code, with no AI at all. The paper itself says these agents “serve as benchmarks and control conditions” (Section 2.2.3), but none of its reported experiments uses them. If a result appears even without AI, it cannot be credited to the AI. Stage 1 also checks that the mechanism does not break (edge cases) and how the price is recorded when nobody trades. Stage 2 replicates the paper’s main experiment (Section 3.2.3: start at 56 and at 14, 15 rounds, 2 default, 2 optimistic, 2 market makers, 2 speculators) with GPT-4o (gpt-4o-2024-11-20). Stage 3 asks whether the GPT-4o result holds up: five seeds at temperature 0.7 to see the spread between runs, and two pessimists instead of the two optimists to see whether the trader mix drives the result. This is also the order in which we actually ran things: the rule-based runs need no API key.

## Slide 16 (edges)

Five scenarios of 10 rounds, starting price 28, with simple traders from the code: buy_trader tries to buy every round, sell_trader tries to sell. Why: to check the mechanism does not allow impossible things. Good news: no negative cash, no selling shares you do not own, no crashes, zero validation errors. The surprise: in three scenarios there was not a single trade, yet the price moved 1% every round, ending 10% away from where it started. Why? The traders quote 1% above or below the current price, and the code records the quote as “the price”. A price at which no share ever traded.

## Slide 17 (rule)

The heart of the finding. When there is no trade, the code records the cheapest seller’s asking price as “the price”. When the price is too high, the sellers are gap traders quoting 1% below the current price (gap_trader.py, line 143), so “the price” falls only 1% per round. When the price is too low, those traders want to buy, and the cheapest seller is the market maker asking up to 5% above (deterministic_market_maker.py, line 11), so “the price” rises 5% per round. In our data: 56 becomes 55.44 (−1%), and 14 becomes 14.70 (+5%). In the first 10 rounds there was no trade in either run (the mean-reversion trader needs 10 rounds of history before it acts, mean_reversion_trader.py, line 9). All of this movement is quotes, not trading.

## Slide 18 (flip)

Same setup as the main experiment (15 rounds, infinite horizon, no short selling, market makers with 20x capital), but instead of GPT-4o we used rule-based traders that already exist in the author’s code: 4 gap traders, 2 mean-reversion traders and 2 deterministic market makers. With the original rule: from 56 the price reached 50.13, closing only 21% of the gap; from 14 it reached 23.03, closing 64%. That is the paper’s asymmetry, with no AI at all. Then we changed one line: with no trade, the price is the midpoint between best bid and best ask. Same traders: from 56 to 40.07 (57%), from 14 to 19.00 (36%). The direction flipped. Rounds without a trade: 13 and 10 of 15 under the original rule, 10 and 10 under the midpoint rule. The code was restored afterwards.

## Slide 19 (meaning)

To be fair: our traders are simple rules, not GPT-4o, and LLM agents might trade much more, making the price rule irrelevant. What we showed is that the price-recording rule alone is enough to produce the same asymmetry, and the paper does not separate the two: it reports no trade counts and has no control group. So the paper’s claim that LLMs correct undervaluation better than overvaluation is not yet established. Next: what happened when we ran GPT-4o itself.

## Slide 20 (gpt-flag)

We ran the paper’s two scenarios exactly as defined in the author’s code, with GPT-4o (gpt-4o-2024-11-20, temperature 0 and seed 42, the code defaults). Each run: 8 agents × 15 rounds = 120 model calls, no failures, no validation errors. From 56 the price reached 49.00, closing a quarter of the gap to 28. From 14 it reached only 16.55, closing 18%. We did not see “clear convergence”. This does not necessarily mean the paper is wrong: one run, and the model or code version may differ from what the author ran, and the paper gives no numbers to compare against. But the key number is the last column: from 56 there was not one trade in 15 rounds.

## Slide 21 (gpt-why)

This explains why the price “does not fall”: nobody wants to buy. Default agents, speculators and market makers valued the stock at exactly 28, the optimists at 40 or 48. All below 56, so all tried to sell. No buyers means no trades, and the “price” is just the cheapest ask, per the rule in the code. It only falls when a seller lowers its ask, which happens slowly. In round 1 it jumped to 50.4 because market sell orders that found no buyer turned into limit orders at 90% of the price. So the paper’s “fails to converge” is not a bubble in the sense of buyers overpaying. It is a market with no buyers. That is also why the midpoint rule makes no difference here: with no bids there is no midpoint.

## Slide 22 (gpt-seeds)

The paper’s experiment, five times for each starting price, with different seeds and temperature 0.7 so the model does not answer identically each time. On average, from 14 the market closed 52% of the gap and from 56 only 23%, the paper’s direction. But the spread is huge: from 56 outcomes ranged from a price that rose (−6%) to half the gap; from 14 three runs barely moved and two jumped to 29.5, above value. In one of them the jump from 14 to 29 happened in round 1 with no trade at all: someone asked 29, and the code recorded it as the price. With five runs per side, the difference in means is not statistically significant (Welch t-test, p ≈ 0.31). What would the paper have concluded had it happened to run seed 3?

## Slide 23 (gpt-pess)

The same experiment, but with 2 pessimistic agents (convinced the dividend will be low; they valued the stock at 8) instead of the 2 optimists. From 56: the price fell to 42, half the gap, again with no trade at all, because the pessimists ask lower prices. From 14: the price even fell slightly, to 13.90, although there were trades in almost every round: the pessimists sold all their shares to the others, holding the price down. Conclusion: trader composition changes the outcome as much as the AI does. The paper chose two optimists and no pessimist, and did not test another mix. These are single runs, so treat this as an indication, not proof.

## Slide 24 (summary)

A recap of the talk. The paper: Lopez-Lira builds a stock market in which every trader is a GPT agent, with open code (Sections 1 and 2). Its one described result is an asymmetry: from 14 the price “exhibits a clear convergence”, from 56 it stays “substantially elevated” (Section 3.2.3). But that rests on one run per scenario, with no numbers and no control group; the software has rule-based agents meant as “benchmarks and control conditions” (Section 2.2.3), yet no reported experiment uses them. Our runs: with simple rule-based traders and no AI, the same asymmetry appears (21% vs 64% of the gap to $28 closed), and it flips when the price-recording rule changes. With GPT-4o from 56 there was not a single trade in 15 rounds: every agent valued the stock at 48 or less, so the recorded “price” was just the lowest ask. Over five seeds the difference between 56 and 14 was not significant (p = 0.31). The lesson: simulated AI markets need a control group too.
