"""Welch t-test on the share of the gap to $28 closed, GPT-4o, 5 seeds per start price (temperature 0.7).
Usage: python tools/welch_test.py results/gpt4o/seeds_temp07.csv
Expected: t = 1.13, df ~ 5.3, p = 0.31
"""
import csv, statistics as st, sys
from scipy import stats
rows = list(csv.DictReader(open(sys.argv[1] if len(sys.argv) > 1 else "results/gpt4o/seeds_temp07.csv")))
a = [float(r["start56_gap_closed_pct"]) for r in rows]
b = [float(r["start14_gap_closed_pct"]) for r in rows]
print(f"start 56: mean {st.mean(a):.1f}%  sd {st.stdev(a):.1f}%")
print(f"start 14: mean {st.mean(b):.1f}%  sd {st.stdev(b):.1f}%")
t = stats.ttest_ind(b, a, equal_var=False)
print(f"Welch t = {t.statistic:.2f}, df = {t.df:.1f}, p = {t.pvalue:.2f}")
# sample size per group for 80% power, alpha 5%, to detect a 30-point difference
sd = ((st.stdev(a) ** 2 + st.stdev(b) ** 2) / 2) ** 0.5
print(f"pooled sd {sd:.1f}; n per group for d=30: {2 * (1.96 + 0.84) ** 2 * sd ** 2 / 30 ** 2:.0f}")
