"""A29 stage 2, post hoc secondary (AMENDMENTS.md, "A29 stage 2, post hoc secondary: decodability-corrected margin").

Adds the decodability factor R2_lam = r^T (C_z + lam_d I)^{-1} r (pseudo-corrected with the same 40 pseudo targets as
stage 2's V) to stage 2's registered margin, m* = m + log R2_lam, and applies stage 2's entry-rank rules and readings
with m* in place of m. Reads results/a29/stage2/*.json (alpha and margin per rank); no refitting.
Writes results/a29/stage2_corrected.csv and stage2_corrected.json.
"""
import json
import os

os.environ.setdefault("OMP_NUM_THREADS", "1")
import importlib.util

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from pns.a22 import exp_memory
from pns.config import ROOT, load_config, load_frozen, session_seed
from pns.prior import bayes_optimal_prior, pseudo_sides
from pns.runner import load_npz

spec = importlib.util.spec_from_file_location("s57", ROOT / "scripts" / "57_budget_A29_stage2.py")
S57 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S57)


def r2lam_session(eid, cfg, alphas):
    pre = load_npz(ROOT / "data" / "interim" / f"{eid}.npz")
    side = np.asarray(pre["side"], float)
    prior = np.asarray(pre["prior"], float)
    stim = exp_memory(side, S57.STIM_TAU)
    rng = np.random.default_rng(session_seed(eid, cfg["seed"], "a29s2_pseudo"))  # as stage 2
    sides_null = np.stack([pseudo_sides(len(side), rng)[1] for _ in range(S57.N_PSEUDO)])
    targets = {"prior": (prior, bayes_optimal_prior(sides_null)),
               "stim4": (stim, exp_memory(sides_null, S57.STIM_TAU))}
    counts = np.asarray(pre["counts"], float)
    valid = np.asarray(pre["valid"], bool)
    edges = pre["edges"]
    cen = 0.5 * (edges[:-1] + edges[1:])
    st = np.asarray(pre["stimOn_times"], float)
    ok_t = np.isfinite(st)
    k = np.searchsorted(st[ok_t], cen, side="left")
    inb = (k < ok_t.sum()) & valid
    Z = np.sqrt(counts[inb])
    Z = (Z - Z.mean(0)) / np.maximum(Z.std(0), 1e-6)
    p = Z.shape[1]
    Cz = Z.T @ Z / len(Z)

    def rvec(y):
        x = np.asarray(y, float)[ok_t][k[inb]]
        x = (x - x.mean()) / x.std()
        return Z.T @ x / len(x)

    rows = []
    for t, (yr, yn) in targets.items():
        r_real = rvec(yr)
        r_null = [rvec(y) for y in yn[:40]]  # the same 40 pseudo targets as stage 2's V
        for d, alpha in alphas.items():
            lam = alpha * np.trace(Cz) / p
            M = Cz + lam * np.eye(p)
            q = lambda r: float(r @ np.linalg.solve(M, r))
            r2_real = q(r_real)
            r2_null = float(np.mean([q(r) for r in r_null]))
            rows.append({"eid": eid, "target": t, "d": d, "R2lam_raw": r2_real, "R2lam_null_mean": r2_null,
                         "R2lam": r2_real - r2_null})
    return rows


def readings(er):
    rng = np.random.default_rng(5292)  # as stage 2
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
    return {"spearman": r, "spearman_ci": ci, "share_within_3": close,
            "n_d_star_censored": int((er.d_star == 21).sum()), "n_d_obs_censored": int((er.d_obs == 21).sum()),
            "reading": reading}


def main():
    cfg = load_config()
    s2 = pd.DataFrame([json.loads(f.read_text()) for f in sorted(S57.OUT.glob("*.json"))])
    rows = []
    for s in load_frozen(cfg)["sessions"]:
        g = s2[s2.eid == s["eid"]]
        rows += r2lam_session(s["eid"], cfg, dict(zip(g.d.astype(int), g.alpha)))
    R = pd.DataFrame(rows)
    out = {"n_sessions": int(s2.eid.nunique()), "n_cells": int(len(s2))}
    df = s2.copy()
    for t in ("prior", "stim4"):
        rt = R[R.target == t].set_index(["eid", "d"]).R2lam
        df[f"{t}_R2lam"] = [rt.get((e, d), np.nan) for e, d in zip(df.eid, df.d)]
        df[f"{t}_margin_corrected"] = df[f"{t}_margin"] + np.log(np.maximum(df[f"{t}_R2lam"], 1e-6))
        er = []
        for e, g in df.groupby("eid"):
            d_star, d_obs = S57.entry_ranks(g, t)
            d_star_c, _ = S57.entry_ranks(g.assign(**{f"{t}_margin": g[f"{t}_margin_corrected"]}), t)
            er.append({"eid": e, "p": int(g.p.iloc[0]), "d_star": d_star_c, "d_star_registered": d_star, "d_obs": d_obs})
        er = pd.DataFrame(er)
        out[t] = {**readings(er), "entry_ranks": er.to_dict(orient="records"),
                  "median_R2lam": float(df.drop_duplicates(["eid", "d"])[f"{t}_R2lam"].median()),
                  "median_log_overstatement": float(np.median(df[f"{t}_margin"] - df[f"{t}_margin_corrected"])),
                  "cells_margin_positive_registered": int((df[f"{t}_margin"] > 0).sum()),
                  "cells_margin_positive_corrected": int((df[f"{t}_margin_corrected"] > 0).sum())}
    df.to_csv(ROOT / "results" / "a29" / "stage2_corrected.csv", index=False)
    (ROOT / "results" / "a29" / "stage2_corrected.json").write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps({t: {k: v for k, v in out[t].items() if k != "entry_ranks"} for t in ("prior", "stim4")},
                     indent=1, default=float))


if __name__ == "__main__":
    main()
