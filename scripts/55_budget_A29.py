"""A29 stage 1 (exploratory; AMENDMENTS.md A29): does the variance budget predict the decoded prior score of rank-d
lagged-RRR subspaces, across sessions, lags and d in {3, 5, 10}? Existing results only (no new fits).

Per original MOs session: V (pseudo-corrected population variance the prior explains, continuous bins, 40 pseudo
priors), rho(L) (the prior's autocorrelation at each lag), and the eigenvalues of C_L^T (C_0 + lam I)^-1 C_L with the
frozen penalty of each rank's fit (results/subspaces/{eid}_d{d}.json, alpha; RidgePath convention lam = alpha * tr(C_0) / p).
Margin m(d, L) = log(rho(L)^2 max(V, 1e-6) / lambda_d(L)). Observed: corrected prior score of rrr_L at rank d
(results/stats/d{d}/session_scores.csv). Writes results/a29/stage1.csv and stage1.json.
"""
import json

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from pns.config import ROOT, load_config, load_frozen
from pns.prior import bayes_optimal_prior, pseudo_sides
from pns.runner import load_npz, log_run

OUT = ROOT / "results" / "a29"
LAGS = (1, 4, 16, 60)
DS = (3, 5, 10)


def session_budget(eid, rng):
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

    def vshare(prior_trials):
        x = prior_trials[ok_t][k[inb]]
        x = (x - x.mean()) / x.std()
        r = Z.T @ x / len(x)
        return float(np.sum(r ** 2))

    n = len(d["side"])
    V = vshare(np.asarray(d["prior"], float)) - np.mean([vshare(bayes_optimal_prior(pseudo_sides(n, rng)[1]))
                                                          for _ in range(40)])
    x = np.full(len(cen), np.nan)
    good = k < ok_t.sum()
    x[good] = np.asarray(d["prior"], float)[ok_t][k[good]]
    Zf = np.sqrt(counts)
    Zf = (Zf - Zf[valid].mean(0)) / np.maximum(Zf[valid].std(0), 1e-6)
    p = Zf.shape[1]
    rows = []
    for L in LAGS:
        a, b = x[:-L], x[L:]
        m = np.isfinite(a) & np.isfinite(b)
        rho = float(np.corrcoef(a[m], b[m])[0, 1])
        i = np.arange(len(Zf) - L)
        keep = valid[i] & valid[i + L]
        X, Y = Zf[i[keep]], Zf[i[keep] + L]
        X, Y = X - X.mean(0), Y - Y.mean(0)
        C0, Ct = X.T @ X / len(X), X.T @ Y / len(X)
        for dd, meta in metas.items():
            lam = meta["alpha"] * np.trace(C0) / p
            ev = np.sort(np.linalg.eigvalsh(Ct.T @ np.linalg.solve(C0 + lam * np.eye(p), Ct)))[::-1]
            if dd <= p:
                rows.append({"eid": eid, "lag": L, "d": dd, "V": V, "rho": rho, "lam_d": float(ev[dd - 1]),
                             "margin": float(np.log(rho ** 2 * max(V, 1e-6) / max(ev[dd - 1], 1e-12)))})
    return rows


def boot_ci(f, df, rng, n=2000):
    eids = df.eid.unique()
    vals = []
    for _ in range(n):
        pick = rng.choice(eids, len(eids), replace=True)
        b = pd.concat([df[df.eid == e] for e in pick])
        vals.append(f(b))
    return [float(np.nanquantile(vals, 0.025)), float(np.nanquantile(vals, 0.975))]


def main():
    cfg = load_config()
    OUT.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(5529)
    rows = []
    for s in load_frozen(cfg)["sessions"]:
        rows += session_budget(s["eid"], rng)
    bud = pd.DataFrame(rows)
    obs = []
    for dd in DS:
        sc = pd.read_csv(ROOT / "results" / "stats" / f"d{dd}" / "session_scores.csv")
        sc = sc[(sc.variable == "prior") & sc.feature_set.isin([f"rrr_{L}" for L in LAGS] + ["random"])]
        for e, g in sc.groupby("eid"):
            rnd = g[g.feature_set == "random"].corrected
            for L in LAGS:
                r = g[g.feature_set == f"rrr_{L}"]
                if len(r):
                    obs.append({"eid": e, "lag": L, "d": dd, "observed": float(r.corrected.iloc[0]),
                                "random": float(rnd.iloc[0]) if len(rnd) else np.nan})
    df = bud.merge(pd.DataFrame(obs), on=["eid", "lag", "d"])
    df.to_csv(OUT / "stage1.csv", index=False)
    rho_all = lambda b: spearmanr(b.margin, b.observed).statistic
    dem = lambda b: spearmanr(b.margin - b.groupby("eid")["margin"].transform("mean"),
                              b.observed - b.groupby("eid")["observed"].transform("mean")).statistic
    pos, neg = df[df.margin > 0], df[df.margin <= 0]
    out = {"n_cells": int(len(df)), "n_sessions": int(df.eid.nunique()), "cells_margin_positive": int(len(pos)),
           "spearman": float(rho_all(df)), "spearman_ci": boot_ci(rho_all, df, rng),
           "spearman_within_session": float(dem(df)), "spearman_within_session_ci": boot_ci(dem, df, rng),
           "share_beats_random_margin_pos": float((pos.observed > pos.random).mean()) if len(pos) else None,
           "share_beats_random_margin_neg": float((neg.observed > neg.random).mean()) if len(neg) else None,
           "median_V_pct_of_units": float((df.drop_duplicates("eid").V).median())}
    (OUT / "stage1.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    log_run(cfg, "55_budget_A29 stage1", json.dumps({k: out[k] for k in ("spearman", "spearman_ci")}))


if __name__ == "__main__":
    main()
