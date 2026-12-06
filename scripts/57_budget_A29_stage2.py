"""A29 stage 2 (exploratory; AMENDMENTS.md, "Follow-ups A30 to A35 and A29 stage 2"): rank sweep at the 30 s lag.

  --stage run      per original MOs session and d = 1..20 (d < p): the registered fit_session (penalty chosen by CV at
                   each rank); from the 30 s subspace, the registered ridge decoder on the pre-stimulus window for the
                   prior and the 4-trial stimulus memory, against 100 pseudo-sessions (same pseudo sides for every d);
                   the budget margin at that rank for each target. Writes results/a29/stage2/{eid}_d{d}.json.
  --stage analyse  predicted (d*) and observed (d_obs) entry ranks per session and target; Spearman with a session
                   bootstrap; the pre-specified readings. Writes results/a29/stage2.csv and stage2.json.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")  # avoid BLAS oversubscription under joblib (no effect on results)

import argparse
import json

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from pns.a22 import exp_memory
from pns.config import ROOT, load_config, load_frozen, session_seed
from pns.decode import r2_cv
from pns.lagged import contiguous_folds
from pns.pipeline import _trial_targets, fit_session, window_S
from pns.prior import bayes_optimal_prior, pseudo_sides
from pns.runner import load_npz, log_run
from pns.transform import ZScore

OUT = ROOT / "results" / "a29" / "stage2"
LAG = 60
DS = range(1, 21)
N_PSEUDO = 100
STIM_TAU = 4


def budget_parts(pre, y_trials_real, y_trials_null):
    """V (pseudo-corrected variance share), rho at LAG, and the lagged covariances (C0, Ct) on continuous bins."""
    counts = np.asarray(pre["counts"], float)
    valid = np.asarray(pre["valid"], bool)
    edges = pre["edges"]
    cen = 0.5 * (edges[:-1] + edges[1:])
    stim = np.asarray(pre["stimOn_times"], float)
    ok_t = np.isfinite(stim)
    k = np.searchsorted(stim[ok_t], cen, side="left")
    inb = (k < ok_t.sum()) & valid
    Z = np.sqrt(counts[inb])
    Z = (Z - Z.mean(0)) / np.maximum(Z.std(0), 1e-6)

    def vshare(y):
        x = np.asarray(y, float)[ok_t][k[inb]]
        x = (x - x.mean()) / x.std()
        r = Z.T @ x / len(x)
        return float(np.sum(r ** 2))
    V = vshare(y_trials_real) - np.mean([vshare(y) for y in y_trials_null])
    x = np.full(len(cen), np.nan)
    good = k < ok_t.sum()
    x[good] = np.asarray(y_trials_real, float)[ok_t][k[good]]
    a, b = x[:-LAG], x[LAG:]
    m = np.isfinite(a) & np.isfinite(b)
    rho = float(np.corrcoef(a[m], b[m])[0, 1])
    Zf = np.sqrt(counts)
    Zf = (Zf - Zf[valid].mean(0)) / np.maximum(Zf[valid].std(0), 1e-6)
    i = np.arange(len(Zf) - LAG)
    keep = valid[i] & valid[i + LAG]
    X, Y = Zf[i[keep]], Zf[i[keep] + LAG]
    X, Y = X - X.mean(0), Y - Y.mean(0)
    return V, rho, X.T @ X / len(X), X.T @ Y / len(X)


def run_session(eid, cfg):
    pre = load_npz(ROOT / "data" / "interim" / f"{eid}.npz")
    p = pre["counts"].shape[1]
    side = np.asarray(pre["side"], float)
    prior = np.asarray(pre["prior"], float)
    stim = exp_memory(side, STIM_TAU)
    rng = np.random.default_rng(session_seed(eid, cfg["seed"], "a29s2_pseudo"))
    sides_null = np.stack([pseudo_sides(len(side), rng)[1] for _ in range(N_PSEUDO)])
    targets = {"prior": (prior, bayes_optimal_prior(sides_null)), "stim4": (stim, exp_memory(sides_null, STIM_TAU))}
    parts = {t: budget_parts(pre, yr, yn[:40]) for t, (yr, yn) in targets.items()}
    _, tr, _ = _trial_targets(pre, cfg)["prior"]
    folds = contiguous_folds(len(tr), cfg["cv"]["n_folds"])
    W = window_S(pre, "pre_stim")
    for d in DS:
        f = OUT / f"{eid}_d{d}.json"
        if f.exists() or d >= p:
            continue
        fits, _, _, meta = fit_session(pre, cfg, d, np.random.default_rng(session_seed(eid, cfg["seed"], f"a29s2_d{d}")))
        Fz = ZScore(fits["z_mu"], fits["z_sd"]).transform(W)[tr] @ fits[f"Vin_full_{LAG}"]
        rec = {"eid": eid, "d": d, "p": int(p), "alpha": float(meta["alpha"])}
        for t, (yr, yn) in targets.items():
            sc = r2_cv(Fz, np.column_stack([yr[tr], yn[:, tr].T]), folds, cfg["decode"]["ridge_alpha"])
            V, rho, C0, Ct = parts[t]
            lam = meta["alpha"] * np.trace(C0) / p
            ev = np.sort(np.linalg.eigvalsh(Ct.T @ np.linalg.solve(C0 + lam * np.eye(p), Ct)))[::-1]
            rec.update({f"{t}_real": float(sc[0]), f"{t}_null_median": float(np.median(sc[1:])),
                        f"{t}_null_p95": float(np.quantile(sc[1:], 0.95)), f"{t}_V": float(V), f"{t}_rho": rho,
                        f"{t}_lam_d": float(ev[d - 1]),
                        f"{t}_margin": float(np.log(rho ** 2 * max(V, 1e-6) / max(ev[d - 1], 1e-12)))})
        f.write_text(json.dumps(rec))
    return eid


def stage_run(cfg, n_jobs):
    OUT.mkdir(parents=True, exist_ok=True)
    from joblib import Parallel, delayed
    eids = [s["eid"] for s in load_frozen(cfg)["sessions"]]
    Parallel(n_jobs=n_jobs, verbose=5)(delayed(run_session)(e, cfg) for e in eids)
    log_run(cfg, "57_budget_A29_stage2 run", f"{len(list(OUT.glob('*.json')))} session x rank files")


def entry_ranks(g, t):
    g = g.sort_values("d")
    ds = g.d.to_numpy()
    above = (g[f"{t}_real"] > g[f"{t}_null_p95"]).to_numpy()
    d_star = next((int(d) for d, m in zip(ds, g[f"{t}_margin"]) if m > 0), 21)
    d_obs = 21
    for j in range(len(ds)):
        if above[j:j + 3].all() and len(above[j:j + 3]) == 3:
            d_obs = int(ds[j])
            break
    return d_star, d_obs


def stage_analyse(cfg):
    df = pd.DataFrame([json.loads(f.read_text()) for f in sorted(OUT.glob("*.json"))])
    df.to_csv(ROOT / "results" / "a29" / "stage2.csv", index=False)
    rng = np.random.default_rng(5292)
    out = {"n_sessions": int(df.eid.nunique()), "n_cells": int(len(df))}
    for t in ("prior", "stim4"):
        er = pd.DataFrame([{"eid": e, "p": int(g.p.iloc[0]), **dict(zip(("d_star", "d_obs"), entry_ranks(g, t)))}
                           for e, g in df.groupby("eid")])
        rho = lambda x: spearmanr(x.d_star, x.d_obs).statistic if x.d_star.nunique() > 1 and x.d_obs.nunique() > 1 else np.nan
        boots = [rho(er.sample(len(er), replace=True, random_state=int(rng.integers(1 << 31)))) for _ in range(2000)]
        ci = [float(np.nanquantile(boots, 0.025)), float(np.nanquantile(boots, 0.975))]
        r = float(rho(er))
        close = float((np.abs(er.d_star - er.d_obs) <= 3).mean())
        if np.isfinite(r) and r > 0 and ci[0] > 0 and close >= 0.5:
            reading = "the budget predicts the entry rank"
        elif ci[0] <= 0 <= ci[1] and ci[1] < 0.3:
            reading = "not predictive"
        else:
            reading = "inconclusive"
        out[t] = {"spearman": r, "spearman_ci": ci, "share_within_3": close,
                  "n_d_star_censored": int((er.d_star == 21).sum()), "n_d_obs_censored": int((er.d_obs == 21).sum()),
                  "entry_ranks": er.to_dict(orient="records"), "reading": reading,
                  "median_corrected_by_d": df.assign(c=df[f"{t}_real"] - df[f"{t}_null_median"]).groupby("d").c.median().round(4).to_dict()}
    (ROOT / "results" / "a29" / "stage2.json").write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps(out, indent=1, default=float))
    log_run(cfg, "57_budget_A29_stage2 analyse", json.dumps({t: out[t]["reading"] for t in ("prior", "stim4")}))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--stage", required=True, choices=["run", "analyse"])
    ap.add_argument("--n-jobs", type=int, default=14)
    args = ap.parse_args()
    cfg = load_config()
    stage_run(cfg, args.n_jobs) if args.stage == "run" else stage_analyse(cfg)


if __name__ == "__main__":
    main()
