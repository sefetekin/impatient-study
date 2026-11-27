"""
analyse.py - main analysis for the impatient robot study.

Reads every results/P*.csv (practice rows and test files P90+ are skipped), then for
each measure (median RT, accuracy, lure rate):
  1. per-participant value in each condition (timeouts count as wrong, left out of RT)
  2. Friedman test across calm / impatient / busy
  3. Wilcoxon signed-rank tests: impatient vs calm, impatient vs busy, busy vs calm,
     Holm-corrected within the measure
  4. effect size r (matched-pairs rank-biserial correlation) with a 95% CI from
     5,000 bootstrap resamples of participants

Run from the study folder:
    ../../venv.nosync/bin/python analyse.py
Needs scipy once:  ../../venv.nosync/bin/pip install scipy
"""
import csv
import glob
import os
import re

import numpy as np
from scipy import stats

CONDS = ["calm", "impatient", "busy"]
PAIRS = [("impatient", "calm"), ("impatient", "busy"), ("busy", "calm")]
SKIP_FROM = 90          # participant numbers >= this are test runs
N_BOOT = 5000
rng = np.random.default_rng(1)


def load():
    """{participant: [row, ...]} for the main (non-practice) answers."""
    data = {}
    for path in sorted(glob.glob("results/P*.csv")):
        p = int(re.findall(r"\d+", os.path.basename(path))[0])
        if p >= SKIP_FROM:
            continue
        rows = [r for r in csv.DictReader(open(path)) if r["practice"] == "0"]
        if rows:
            data[p] = rows
    return data


def per_participant(data):
    """Three arrays (participants x conditions): median RT, accuracy %, lure %."""
    rt, acc, lure = [], [], []
    for p, rows in sorted(data.items()):
        r1, r2, r3 = [], [], []
        for c in CONDS:
            rc = [r for r in rows if r["condition"] == c]
            times = [float(r["rt_s"]) for r in rc if r["timeout"] == "0"]
            r1.append(np.median(times) if times else np.nan)
            r2.append(100 * np.mean([int(r["correct"]) for r in rc]))
            r3.append(100 * np.mean([int(r["lure_chosen"]) for r in rc]))
        rt.append(r1); acc.append(r2); lure.append(r3)
    return {"Median RT (s)": np.array(rt), "Accuracy (%)": np.array(acc), "Lure chosen (%)": np.array(lure)}


def rank_biserial(a, b):
    """Matched-pairs rank-biserial r: +1 = a always higher than b, -1 = always lower."""
    d = a - b
    d = d[d != 0]
    if len(d) == 0:
        return 0.0
    ranks = stats.rankdata(np.abs(d))
    return (ranks[d > 0].sum() - ranks[d < 0].sum()) / ranks.sum()


def boot_ci(a, b):
    n = len(a)
    rs = [rank_biserial(a[i], b[i]) for i in (rng.integers(0, n, n) for _ in range(N_BOOT))]
    return np.percentile(rs, [2.5, 97.5])


def holm(ps):
    """Holm-adjusted p-values, in the original order."""
    order = np.argsort(ps)
    adj, running = np.empty(len(ps)), 0.0
    for k, i in enumerate(order):
        running = max(running, min(1.0, (len(ps) - k) * ps[i]))
        adj[i] = running
    return adj


def main():
    data = load()
    print(f"{len(data)} participants: {sorted(data)}")
    n_all = sum(len(r) for r in data.values())
    n_to = sum(r["timeout"] == "1" for rows in data.values() for r in rows)
    n_fast = sum(float(r["rt_s"]) < 2 for rows in data.values() for r in rows)
    print(f"{n_all} answers, {n_to} timeouts ({100 * n_to / n_all:.1f}%), "
          f"{n_fast} before the cues at 2 s ({100 * n_fast / n_all:.1f}%)\n")

    for name, m in per_participant(data).items():
        m = m[~np.isnan(m).any(axis=1)]                    # drop anyone missing a condition
        print(f"=== {name}  (n = {len(m)})")
        for j, c in enumerate(CONDS):
            print(f"  {c:<10} mean {m[:, j].mean():7.2f}  SD {m[:, j].std(ddof=1):6.2f}")
        chi, p = stats.friedmanchisquare(*m.T)
        print(f"  Friedman chi2(2) = {chi:.2f}, p = {p:.4f}")
        res = []
        for a, b in PAIRS:
            x, y = m[:, CONDS.index(a)], m[:, CONDS.index(b)]
            w = stats.wilcoxon(x, y)
            res.append((a, b, w.statistic, w.pvalue, rank_biserial(x, y), boot_ci(x, y)))
        for (a, b, W, p, r, ci), ph in zip(res, holm([t[3] for t in res])):
            print(f"  {a} vs {b}: W = {W:.1f}, p = {p:.4f}, p_Holm = {ph:.4f}, "
                  f"r = {r:.2f}, 95% CI [{ci[0]:.2f}, {ci[1]:.2f}]")
        print()


if __name__ == "__main__":
    main()
