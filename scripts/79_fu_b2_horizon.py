"""FU-B2 (FOLLOWUPS_2026-12-06.md, second round): why half-sessions showed a 30 s advantage that A41's full sessions
did not.

Three planting conditions, the registered pipeline (fit_session_fast) refitted on every planted copy, the planted
latent decoded with the registered ridge decoder on the pre-stimulus window from the 30 s and 0.5 s RRR subspaces and
PCA (d = 5), against A41's 50 pseudo-priors:
  full_raw  full sessions, A41 planting: Gaussian loading in square-root-count coordinates, share of the raw
            square-root-count variance (plants 0 to 2 are A41's exactly)
  full_z    full sessions, FU-B planting: Gaussian loading in z-scored coordinates, share of the z-scored variance
  half_z    each registered half-session separately, FU-B planting (FU-B's random-loading condition, new loadings)
6 plants per share (pseudo-priors: A41's seeding extended to r = 0..5), shares 0, 0.2, 0.5, 1, 2 and 5%.

Usage: python scripts/79_fu_b2_horizon.py --session J [--n-jobs 16]; --analyse
Outputs: results_fu/b2/{cond}/{unit}/s{share}_r{rep}.json; summaries from --analyse.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_v] = "1"

import argparse
import importlib.util
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from pns import predsim_ext as px  # noqa: E402
from pns.config import load_config, load_frozen, session_seed  # noqa: E402
from pns.decode import r2_cv  # noqa: E402
from pns.lagged import contiguous_folds  # noqa: E402
from pns.pipeline import _trial_targets, window_S  # noqa: E402
from pns.prior import bayes_optimal_prior, pseudo_sides  # noqa: E402
from pns.rrr import pca_basis  # noqa: E402
from pns.runner import load_npz  # noqa: E402
from pns.transform import ZScore, sqrt_counts  # noqa: E402

_s = importlib.util.spec_from_file_location("fu76", ROOT / "scripts" / "76_fu_loadings.py")
b = importlib.util.module_from_spec(_s)
_s.loader.exec_module(b)

OUT = ROOT / "results_fu" / "b2"
SHARES = (0.0, 0.002, 0.005, 0.01, 0.02, 0.05)
N_PLANT, N_NULL = 6, 50
CONDS = ("full_raw", "full_z", "half_z")
METHODS = ("rrr_30s", "rrr_0.5s", "pca")
PRIMARY = ("rrr_30s", "rrr_0.5s")
P_GRID = np.arange(1, 52) / 51.0


def plants(eid, n_tr, p):
    """A41's seeding extended: pseudo-prior y_r and raw Gaussian loading u_r from session_seed(eid, r, 'a41_plant')."""
    out = []
    for r in range(N_PLANT):
        rng = np.random.default_rng(session_seed(eid, r, "a41_plant"))
        y = bayes_optimal_prior(pseudo_sides(n_tr, rng)[1])
        u = rng.standard_normal(p)
        out.append((y, u / np.linalg.norm(u)))
    return out


def zdir(eid, salt, r, p):
    g = np.random.default_rng(session_seed(eid, r, salt)).standard_normal(p)
    return g / np.linalg.norm(g)


def cell(cond, unit, pre_u, share, r, y, direction, y_null, cfg, out_dir):
    f = out_dir / f"s{share}_r{r}.json"
    if f.exists():
        return
    S0, W0 = sqrt_counts(pre_u["counts"]), sqrt_counts(pre_u["win_pre_stim"])
    valid = np.asarray(pre_u["valid"], bool)
    p = S0.shape[1]
    yb = px.bins_from_trials(pre_u, y)
    mu = yb[valid].mean()
    tot_raw = float(np.sum(np.var(S0[valid], 0)))
    pre2 = dict(pre_u)
    if share == 0:
        u_raw, a = np.zeros(p), 0.0
    elif cond == "full_raw":
        u_raw = direction
        a = np.sqrt(share * tot_raw / np.var(yb[valid]))
    else:
        sd = np.maximum(S0[valid].std(0), 1e-6)
        u_raw = sd * direction
        a = np.sqrt(share * p / np.var(yb[valid]))
    pre2["S_resid"] = S0 + a * np.outer(yb - mu, u_raw)
    pre2["Swin_resid_pre_stim"] = W0 + a * np.outer(y - mu, u_raw)
    t0 = time.time()
    fits, _, _, meta = b.fit_session_fast(pre2, cfg, 5)
    zs = ZScore(fits["z_mu"], fits["z_sd"])
    Z = zs.transform(pre2["S_resid"])
    bases = {"rrr_30s": fits["Vin_full_60"], "rrr_0.5s": fits["Vin_full_1"], "pca": pca_basis(Z[valid], 5)}
    _, tr, _ = _trial_targets(pre2, cfg)["prior"]
    folds = contiguous_folds(len(tr), cfg["cv"]["n_folds"])
    Wz = zs.transform(window_S(pre2, "pre_stim"))[tr]
    raw_share = float(a ** 2 * np.var(yb[valid]) * np.sum(u_raw ** 2) / tot_raw)
    z_share = float(a ** 2 * np.var(yb[valid]) * np.sum((u_raw / fits["z_sd"]) ** 2) / p)
    rec = {"cond": cond, "unit": unit, "share": share, "rep": r, "p": p, "amp": float(a), "raw_share": raw_share,
           "z_share": z_share, "alpha": float(meta["alpha"]), "n_trials": int(len(tr))}
    for nm, V in bases.items():
        sc = r2_cv(Wz @ V, np.column_stack([y[tr], y_null[:, tr].T]), folds, cfg["decode"]["ridge_alpha"])
        nul = sc[1:]
        p95 = float(np.quantile(nul, 0.95))
        rec[nm] = {"real": float(sc[0]), "null_median": float(np.median(nul)), "null_p95": p95,
                   "exceeds": bool(sc[0] > p95), "corrected": float(sc[0] - np.median(nul)),
                   "p": float((1 + np.sum(nul >= sc[0])) / (1 + len(nul)))}
    rec["seconds"] = time.time() - t0
    f.write_text(json.dumps(rec))


def run_session(j, n_jobs):
    from joblib import Parallel, delayed
    cfg = load_config()
    eid = [s["eid"] for s in load_frozen(cfg)["sessions"]][j]
    pre = load_npz(ROOT / "data" / "interim" / f"{eid}.npz")
    n_tr, p = len(pre["side"]), pre["counts"].shape[1]
    rng_n = np.random.default_rng(session_seed(eid, 0, "a41_null"))
    y_null = bayes_optimal_prior(np.stack([pseudo_sides(n_tr, rng_n)[1] for _ in range(N_NULL)]))
    pl = plants(eid, n_tr, p)
    tasks = []
    for cond in ("full_raw", "full_z"):
        d = OUT / cond / eid
        d.mkdir(parents=True, exist_ok=True)
        for s in SHARES:
            for r in range(N_PLANT):
                if s == 0 and cond == "full_z":
                    continue                                  # share 0 is identical for both full conditions
                dirn = pl[r][1] if cond == "full_raw" else zdir(eid, "fu_b2_z", r, p)
                tasks.append((cond, eid, pre, s, r, pl[r][0], dirn, y_null, d))
    for h in (0, 1):
        pre_h, tm = b.half_pre(pre, h)
        unit = f"{eid}_h{h}"
        d = OUT / "half_z" / unit
        d.mkdir(parents=True, exist_ok=True)
        for s in SHARES:
            for r in range(N_PLANT):
                tasks.append(("half_z", unit, pre_h, s, r, pl[r][0][tm], zdir(eid, f"fu_b2_half{h}", r, p),
                              y_null[:, tm], d))
    Parallel(n_jobs=n_jobs, verbose=3)(delayed(cell)(c, u, pu, s, r, y, dr, yn, cfg, d)
                                       for c, u, pu, s, r, y, dr, yn, d in tasks)
    git = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip()
    (OUT / f"done_{eid}.json").write_text(json.dumps({"git": git, "finished": time.strftime("%Y-%m-%d %H:%M:%S")}))


def matched_threshold(p0):
    ok = [t for t in P_GRID if np.mean(p0 <= t + 1e-12) <= 0.05]
    return float(max(ok)) if ok else 0.0


def analyse():
    import pandas as pd
    from scipy.stats import wilcoxon
    rows = []
    for f in OUT.glob("*/*/s*.json"):
        c = json.loads(f.read_text())
        for meth in METHODS:
            rows.append({k: c[k] for k in ("cond", "unit", "share", "rep", "p", "amp", "raw_share", "z_share")}
                        | {"method": meth, **{f"m_{k}": v for k, v in c[meth].items()}})
    df = pd.DataFrame(rows)
    df["eid"] = df.unit.str.split("_h").str[0]
    # share 0 for full_z is the full_raw share-0 fit (identical data)
    z0 = df[(df.cond == "full_raw") & (df.share == 0)].assign(cond="full_z")
    df = pd.concat([df, z0], ignore_index=True)
    df.to_csv(OUT / "cells.csv.gz", index=False, compression="gzip")
    out = {}
    for cond, g in df.groupby("cond"):
        r = {"n_units": int(g.unit.nunique())}
        thr = {meth: matched_threshold(gg.m_p.to_numpy()) for meth, gg in g[g.share == 0].groupby("method")}
        g = g.copy()
        g["exc_matched"] = g.m_p <= g.method.map(thr) + 1e-12
        r["null_rate"] = g[g.share == 0].groupby("method").m_exceeds.mean().to_dict()
        r["matched_thresholds"] = thr
        r["matched_null_rate"] = g[g.share == 0].groupby("method").exc_matched.mean().to_dict()
        for lab, col in (("standard", "m_exceeds"), ("matched", "exc_matched")):
            maj = g[g.share > 0].groupby(["method", "share", "unit"])[col].mean().reset_index()
            maj["majority"] = maj[col] > 0.5
            summ = maj.groupby(["method", "share"]).agg(n_units=("unit", "nunique"),
                                                        n_majority=("majority", "sum")).reset_index()
            rs = {}
            for meth, gg in summ.groupby("method"):
                ok = gg[gg.n_majority >= np.ceil(gg.n_units / 2)]
                rs[meth] = float(ok.share.min()) if len(ok) else float("inf")
            cnt = g[g.share > 0].groupby(["method", "eid"])[col].sum().unstack("method")
            dl = (cnt[PRIMARY[0]] - cnt[PRIMARY[1]]).dropna()
            pw = float(wilcoxon(dl, alternative="greater").pvalue) if np.any(dl != 0) else 1.0
            pos = [s for s in SHARES if s > 0]
            steps = (pos.index(rs[PRIMARY[1]]) if np.isfinite(rs[PRIMARY[1]]) else len(pos)) - \
                    (pos.index(rs[PRIMARY[0]]) if np.isfinite(rs[PRIMARY[0]]) else len(pos))
            adv = bool(steps >= 1 and pw < 0.05)
            r[lab] = {"recovery_strength": rs, "steps_30s_lower": int(steps), "median_delta_plants": float(dl.median()),
                      "n_pos": int((dl > 0).sum()), "n_neg": int((dl < 0).sum()), "wilcoxon_p_greater": pw,
                      "horizon_specific_advantage": adv,
                      "table": summ.pivot(index="method", columns="share", values="n_majority").to_dict()}
        out[cond] = r
    adv = {c: out[c]["standard"]["horizon_specific_advantage"] for c in out}
    advm = {c: out[c]["matched"]["horizon_specific_advantage"] for c in out}
    att = []
    if adv.get("half_z") and not adv.get("full_z"):
        att.append("session length (halving) is necessary for the advantage")
    if adv.get("full_z") and not adv.get("full_raw"):
        att.append("the share definition and loading coordinates produce the advantage")
    for c in out:
        if adv[c] and not advm[c]:
            att.append(f"the null-rate difference accounts for the advantage in {c}")
    if all(adv.values()):
        att.append("the advantage appears in all three conditions: A41's no-advantage reading does not reproduce "
                   "with 6 plants and the plant-level statistic")
    if not any(adv.values()):
        att.append("no condition shows the advantage: FU-B's half-session result does not reproduce")
    out["advantage_standard"], out["advantage_matched"], out["attribution"] = adv, advm, att
    # reproduction check (rule 3): full_raw plants 0..2, 30 s subspace, against A41's stored decisions
    a41f = ROOT / "results_sim" / "a41" / "plant_cells.csv"
    if a41f.exists():
        a41c = pd.read_csv(a41f)[["eid", "rep", "share", "rrr_30s_exceeds"]]
        mine = df[(df.cond == "full_raw") & (df.method == "rrr_30s") & (df.rep < 3) &
                  (df.share.isin([0.005, 0.01, 0.02, 0.05]))][["eid", "rep", "share", "m_exceeds"]]
        j = mine.merge(a41c, on=["eid", "rep", "share"])
        agree = float((j.m_exceeds == j.rrr_30s_exceeds).mean()) if len(j) else float("nan")
        out["a41_reproduction"] = {"n_cells": int(len(j)), "agreement": agree, "pass": bool(agree >= 0.95)}
    (OUT / "summary.json").write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps({"advantage_standard": adv, "advantage_matched": advm, "attribution": att}, indent=1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--session", type=int)
    ap.add_argument("--n-jobs", type=int, default=16)
    ap.add_argument("--analyse", action="store_true")
    a = ap.parse_args()
    if a.analyse:
        analyse()
    else:
        run_session(a.session, a.n_jobs)


if __name__ == "__main__":
    main()
