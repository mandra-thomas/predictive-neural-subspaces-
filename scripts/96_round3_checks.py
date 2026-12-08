"""Checks for the third pre-submission review (7 December 2026, post hoc). No new experiment: each check reads saved
results or code and recomputes a value the report quotes, so that it has a saved source.

  psid_pct   Supervised PSID (sup_all, results_fu/psid2/cells.csv.gz) on the null-percentile scale used in
             scripts/94 check_psid: per mouse, the mean over sessions of one minus the per-session null p; for each
             target, the median over mice, the number of mice above 0.5, and the one-sided Wilcoxon test over mice of
             (percentile - 0.5) > 0.
  a41_p2     Registered P2 statistic (30 s minus 0.5 s corrected prior score) on the A41 injections
             (results_sim/a41/plant_cells.csv): per mouse, the mean over plants and sessions at each planted share;
             median over mice, mice positive, and the one-sided Wilcoxon test over mice > 0. The group test of the
             main injections, for comparison with the follow-up's slow plant.
  a38_grid   Size of the widened A38 demonstration search (scripts/66_a38_multihorizon.py demo_search): the number
             of (fast, fast variance, slow, slow variance, relevant time constant, relevant variance) combinations
             with fast < relevant < slow, counted from the grid in that function.

Run: nice -n 10 /opt/miniconda3/envs/pns/bin/python scripts/96_round3_checks.py
Output: results/review_checks_2026-12-07/round3.json
"""
import itertools
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "review_checks_2026-12-07"
OUT.mkdir(parents=True, exist_ok=True)
FZ = json.load(open(ROOT / "data" / "meta" / "frozen.json"))["sessions"]
SUBJ = {s["eid"]: s["subject"] for s in FZ}


def check_psid_pct():
    c = pd.read_csv(ROOT / "results_fu" / "psid2" / "cells.csv.gz")
    c = c[c.method == "sup_all"].copy()
    c["pct"] = 1 - c.p
    m = c.groupby(["subject", "target"]).pct.mean().unstack()
    out = {}
    for t in m.columns:
        v = m[t].dropna() - 0.5
        out[t] = {"median_percentile": float(v.median() + 0.5), "n_mice": int(len(v)),
                  "n_above_half": int((v > 0).sum()),
                  "wilcoxon_p_one_sided": float(stats.wilcoxon(v, alternative="greater").pvalue)}
    return out


def check_a41_p2():
    c = pd.read_csv(ROOT / "results_sim" / "a41" / "plant_cells.csv")
    c["subject"] = c.eid.map(SUBJ)
    c["p2"] = c["rrr_30s_corrected"] - c["rrr_0.5s_corrected"]
    out = {}
    for s, g in c.groupby("share"):
        mm = g.groupby(["subject", "eid"]).p2.mean().groupby("subject").mean()
        out[f"{s:g}"] = {"median_over_mice": float(mm.median()), "n_mice": int(len(mm)),
                         "n_positive": int((mm > 0).sum()),
                         "wilcoxon_p_one_sided": float(stats.wilcoxon(mm, alternative="greater").pvalue)}
    return out


def check_a38_grid():
    n = 0
    for tf, vf, ts, vs_, tz in itertools.product((1.0, 2.0, 3.0, 5.0), (1.0, 2.0, 4.0, 8.0, 16.0, 32.0),
                                                (500.0, 1000.0, 2000.0), (0.25, 0.5, 1.0, 2.0, 4.0),
                                                (2.5, 3.0, 3.5, 4.0, 5.0, 7.0, 10.0, 20.0, 40.0, 80.0)):
        if tf < tz < ts:
            n += len(np.logspace(-1.5, 1.5, 61))
    hits = pd.read_csv(ROOT / "results_sim" / "a38" / "demo_search_hits.csv")
    return {"n_combinations": n, "n_hits_saved": int(len(hits))}


if __name__ == "__main__":
    out = {"psid_pct": check_psid_pct(), "a41_p2": check_a41_p2(), "a38_grid": check_a38_grid()}
    (OUT / "round3.json").write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=2))
