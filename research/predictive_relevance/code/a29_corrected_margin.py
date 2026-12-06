"""Post hoc, read-only check of the A29 variance-budget margin (not part of the registered or pre-specified analyses).

The A29 margin is m = log(rho^2 V / lambda_d), with V = ||a||^2 the (pseudo-corrected) variance the prior explains in
z-scored activity, a = Cov(Z, y) for standardised prior y. For a rank-one signal y_t a, its own contribution to the
operator C_L^T C_l^{-1} C_L is rank one with eigenvalue rho^2 ||a||^2 (a^T C_l^{-1} a) (MATHEMATICAL_FRAMEWORK.md
Sec. 4; verify_framework.py V3). a^T C_l^{-1} a is the ridge population R^2 of y from instantaneous activity, so the
A29 margin omits a factor R^2_lam <= 1 and is optimistic by log(1 / R^2_lam).

This script recomputes stage 1 with the corrected margin m* = log(rho^2 V R^2_lam / lambda_d). It reuses script 55's
session_budget logic (same bins, z-scoring, lags, frozen penalties), adds R^2_lam (pseudo-corrected the same way as
V, with 40 pseudo priors), and merges with results/a29/stage1.csv for the observed scores. It writes only to
research/predictive_relevance/code/out/. Run with the project environment from the repository root:
    OMP_NUM_THREADS=1 python research/predictive_relevance/code/a29_corrected_margin.py
"""
import json
import os
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from pns.config import ROOT, load_config, load_frozen
from pns.prior import bayes_optimal_prior, pseudo_sides
from pns.runner import load_npz

OUT = Path(__file__).resolve().parent / "out"
LAGS = (1, 4, 16, 60)
DS = (3, 5, 10)


def session(eid, rng):
    d = load_npz(ROOT / "data" / "interim" / f"{eid}.npz")
    metas = {dd: json.loads(p.read_text()) for dd in DS
             if (p := ROOT / "results" / "subspaces" / f"{eid}_d{dd}.json").exists() and "alpha" in json.loads(p.read_text())}
    counts = np.asarray(d["counts"], float)
    valid = np.asarray(d["valid"], bool)
    edges = d["edges"]
    cen = 0.5 * (edges[:-1] + edges[1:])
    stim = np.asarray(d["stimOn_times"], float)
    ok_t = np.isfinite(stim)
    k = np.searchsorted(stim[ok_t], cen, side="left")
    inb = (k < ok_t.sum()) & valid
    Z = np.sqrt(counts[inb])
    Z = (Z - Z.mean(0)) / np.maximum(Z.std(0), 1e-6)
    p = Z.shape[1]
    Cz = Z.T @ Z / len(Z)

    def parts(prior_trials, alpha):
        x = prior_trials[ok_t][k[inb]]
        x = (x - x.mean()) / x.std()
        r = Z.T @ x / len(x)
        lam = alpha * np.trace(Cz) / p
        return float(r @ r), float(r @ np.linalg.solve(Cz + lam * np.eye(p), r))

    n = len(d["side"])
    pseudo = [bayes_optimal_prior(pseudo_sides(n, rng)[1]) for _ in range(40)]
    real = np.asarray(d["prior"], float)
    x = np.full(len(cen), np.nan)
    good = k < ok_t.sum()
    x[good] = real[ok_t][k[good]]
    Zf = np.sqrt(counts)
    Zf = (Zf - Zf[valid].mean(0)) / np.maximum(Zf[valid].std(0), 1e-6)
    rows = []
    for dd, meta in metas.items():
        if dd > p:
            continue
        V_r, R2_r = parts(real, meta["alpha"])
        nul = np.array([parts(np.asarray(y, float), meta["alpha"]) for y in pseudo])
        V, R2 = V_r - nul[:, 0].mean(), R2_r - nul[:, 1].mean()
        for L in LAGS:
            a, b = x[:-L], x[L:]
            m = np.isfinite(a) & np.isfinite(b)
            rho = float(np.corrcoef(a[m], b[m])[0, 1])
            i = np.arange(len(Zf) - L)
            keep = valid[i] & valid[i + L]
            X, Y = Zf[i[keep]], Zf[i[keep] + L]
            X, Y = X - X.mean(0), Y - Y.mean(0)
            C0, Ct = X.T @ X / len(X), X.T @ Y / len(X)
            lam = meta["alpha"] * np.trace(C0) / p
            ev = np.sort(np.linalg.eigvalsh(Ct.T @ np.linalg.solve(C0 + lam * np.eye(p), Ct)))[::-1]
            rows.append({"eid": eid, "lag": L, "d": dd, "p": p, "V_raw": V_r, "R2_raw": R2_r, "V": V, "R2lam": R2,
                         "rho": rho, "lam_d": float(ev[dd - 1]),
                         "margin_a29": float(np.log(rho ** 2 * max(V, 1e-6) / max(ev[dd - 1], 1e-12))),
                         "margin_corrected": float(np.log(rho ** 2 * max(V, 1e-6) * max(R2, 1e-6) / max(ev[dd - 1], 1e-12)))})
    return rows


def boot(f, df, rng, n=2000):
    eids = df.eid.unique()
    vals = []
    for _ in range(n):
        s = rng.choice(eids, len(eids))
        b = pd.concat([df[df.eid == e] for e in s])
        vals.append(f(b))
    return [float(np.nanpercentile(vals, 2.5)), float(np.nanpercentile(vals, 97.5))]


def main():
    OUT.mkdir(exist_ok=True)
    cfg = load_config()
    rng = np.random.default_rng(20261206)
    rows = []
    for s in load_frozen(cfg)["sessions"]:
        rows += session(s["eid"], rng)
    new = pd.DataFrame(rows)
    old = pd.read_csv(ROOT / "results" / "a29" / "stage1.csv")[["eid", "lag", "d", "margin", "observed", "random"]]
    df = new.merge(old, on=["eid", "lag", "d"])
    df.to_csv(OUT / "a29_corrected_margin.csv", index=False)
    sp = lambda col: (lambda b: spearmanr(b[col], b.observed).statistic)
    summ = {"n_cells": int(len(df)),
            "check_reproduces_a29_margin_maxabsdiff": float(np.max(np.abs(df.margin_a29 - df.margin))),
            "median_R2lam_pseudo_corrected": float(df.drop_duplicates(["eid", "d"]).R2lam.median()),
            "median_log_overstatement": float(np.median(df.margin_a29 - df.margin_corrected)),
            "cells_positive_a29": int((df.margin_a29 > 0).sum()),
            "cells_positive_corrected": int((df.margin_corrected > 0).sum()),
            "spearman_a29": float(sp("margin_a29")(df)), "spearman_a29_ci": boot(sp("margin_a29"), df, rng),
            "spearman_corrected": float(sp("margin_corrected")(df)),
            "spearman_corrected_ci": boot(sp("margin_corrected"), df, rng)}
    (OUT / "a29_corrected_margin.json").write_text(json.dumps(summ, indent=2))
    print(json.dumps(summ, indent=2))


if __name__ == "__main__":
    main()
