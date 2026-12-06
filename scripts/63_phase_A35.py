"""A35 (exploratory pilot; AMENDMENTS.md, "Follow-ups A30 to A35"): which of two AR(1) latents does a rank-1
predictive subspace recover? Simulation only (pns.followups.phase_cell).

Grid: variance ratio (9 log steps 1e-3..10, nuisance variance 2) x tau_z (5, 20, 80) x tau_d 500 x horizon (1, 4, 16,
60) x loading cosine (0, 0.5) x T (5,000, 20,000) x 10 seeds; methods RRR, CCA, PCA, RRR after a noisy nuisance proxy.
Writes results/a35/cells.csv (one row per cell and seed) and summary.json (agreement of the population eigenvalue
rule with normalised recovery > 0.5, per method and setting; proxy effect).
"""
import itertools
import json

import numpy as np
import pandas as pd

from pns.config import ROOT, load_config
from pns.followups import phase_cell, predicted_eigs
from pns.runner import log_run

OUT = ROOT / "results" / "a35"
RATIOS = np.logspace(-3, 1, 9)
TAU_Z = (5, 20, 80)
TAU_D = 500
HS = (1, 4, 16, 60)
CS = (0.0, 0.5)
TS = (5000, 20000)
SEEDS = range(10)
VAR_D = 2.0
METHODS = ("rrr", "cca", "pca", "rrr_proxy")


def run_one(args):
    r, tz, h, c, T, s = args
    seed = int(np.random.SeedSequence([5535, int(round(np.log10(r) * 100)) + 1000, tz, h, int(c * 10), T, s]).generate_state(1)[0])
    out = phase_cell(r, tz, TAU_D, h, c, T, seed, var_d=VAR_D)
    pe = predicted_eigs(r * VAR_D, VAR_D, tz, TAU_D, h, var_d_eff=VAR_D / 2)
    row = {"ratio": r, "tau_z": tz, "h": h, "c": c, "T": T, "seed": s, **out}
    for m in METHODS:
        row[f"pred_{m}"] = bool(pe[m][0] > pe[m][1])
        row[f"log_margin_{m}"] = float(np.log(pe[m][0] / pe[m][1]))
    return row


def main():
    cfg = load_config()
    OUT.mkdir(parents=True, exist_ok=True)
    from joblib import Parallel, delayed
    grid = list(itertools.product(RATIOS, TAU_Z, HS, CS, TS, SEEDS))
    rows = Parallel(n_jobs=12, verbose=2)(delayed(run_one)(g) for g in grid)
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "cells.csv", index=False)
    cell = df.groupby(["ratio", "tau_z", "h", "c", "T"]).mean(numeric_only=True).reset_index()
    summ = {"n_cells": int(len(cell)), "n_rows": int(len(df)), "agreement": {}, "recovered_fraction": {}}
    for m in METHODS:
        rec = cell[f"rec_{m}"] > 0.5
        pred = cell[f"pred_{m}"] > 0.5
        for (c, T), g in cell.groupby(["c", "T"]):
            k = f"c{c:g}_T{T}"
            summ["agreement"].setdefault(m, {})[k] = float(((g[f"rec_{m}"] > 0.5) == (g[f"pred_{m}"] > 0.5)).mean())
            summ["recovered_fraction"].setdefault(m, {})[k] = float((g[f"rec_{m}"] > 0.5).mean())
    a = summ["agreement"]
    summ["reading"] = {m: ("rule predicts finite-sample recovery" if a[m]["c0_T20000"] >= 0.9 else "rule does not predict")
                       for m in METHODS}
    summ["proxy_moves_boundary"] = {k: bool(summ["recovered_fraction"]["rrr_proxy"][k] - summ["recovered_fraction"]["rrr"][k] >= 0.1)
                                    for k in summ["recovered_fraction"]["rrr"]}
    (OUT / "summary.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps(summ, indent=1))
    log_run(cfg, "63_phase_A35", json.dumps(summ["reading"]))


if __name__ == "__main__":
    main()
