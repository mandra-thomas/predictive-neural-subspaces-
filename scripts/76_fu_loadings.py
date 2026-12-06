"""FU-B (FOLLOWUPS_2026-12-06.md): expanded empirical sensitivity of the registered pipeline (extends A41).

Part 1 (--half i, i = 0..31: session i // 2, evaluation half i % 2). Every session is split into its two registered
halves (pns.lagged.session_halves, 60-bin gap). In the evaluation half a pseudo-session prior (A41 seeds) is
planted along a loading of one of seven types, defined as a unit vector in the evaluation half's z-scored
coordinates (planted raw direction = sd_eval * v):
  random       Gaussian direction
  sparse       Gaussian weights on max(3, round(0.1 p)) random units, zero elsewhere
  dense        equal magnitude, random signs on every unit
  prior_est    the real prior's loading estimated on the OTHER half: the per-unit correlation between z-scored
               activity and the prior mapped to bins (the budget function's r vector)
  slow_aligned the session-time (slow) mode estimated on the other half: first column of its registered 30 s RRR
               basis (pns.slowmode.slow_direction)
  slow_orth    a Gaussian direction orthogonalised against that slow mode
  sub_orth     a Gaussian direction orthogonalised against the other half's whole 5-dimensional 30 s subspace
The planted share is the planted latent's share of the total z-scored variance of the half (target z-share
0.1% to 5%, plus 0). The amplitude, the share of raw sqrt-count variance and the budget V (pns.predsim_ext.vshare_on,
as A41) are recorded separately. The registered pipeline (fit_session_fast, verified identical to fit_session for
these outputs) is run on the planted half; the planted latent is decoded from the 0.5 s and 30 s RRR subspaces and
PCA at d = 2, 5, 10 (10 only when p > 40; alpha from the registered d = 5 selection) with the registered ridge
decoder on the pre-stimulus window, against 50 pseudo-priors (A41 null seeds).

Part 2 (--session j, j = 0..15): horizon-difference sensitivity on full sessions. Two plants of matched variance along
the same A41 random loading: "slow" = an A41 pseudo-prior (block structure, autocorrelated across trials), "fast" =
the same values permuted across trials (no across-trial autocorrelation). Shares (A41 raw definition) 0.5% to 10%,
3 plants. The registered P2 statistic is computed per plant: [R^2(30 s) - R^2(0.5 s)] minus the median of the same
paired difference over the 50 matched pseudo targets (pseudo-priors, permuted the same way for the fast plant).

Usage: python scripts/76_fu_loadings.py --half I | --session J [--n-jobs 8] [--smoke]; --analyse
Outputs: results_fu/loadings/part1/{eid}_h{half}/..., results_fu/loadings/part2/{eid}/..., summaries from --analyse.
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
from pns import predsim as ps  # noqa: E402
from pns import predsim_ext as px  # noqa: E402
from pns.config import load_config, load_frozen, session_seed  # noqa: E402
from pns.decode import r2_cv  # noqa: E402
from pns.lagged import contiguous_folds, session_halves  # noqa: E402
from pns.pipeline import _trial_targets, window_S  # noqa: E402
from pns.prior import bayes_optimal_prior, pseudo_sides  # noqa: E402
from pns.rrr import fit_rrr, pca_basis  # noqa: E402
from pns.runner import load_npz  # noqa: E402
from pns.slowmode import slow_direction  # noqa: E402
from pns.transform import ZScore, sqrt_counts  # noqa: E402

_spec = importlib.util.spec_from_file_location("a41", ROOT / "scripts" / "69_a41_calibrated.py")
a41 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(a41)
fit_session_fast = a41.fit_session_fast

OUT = ROOT / "results_fu" / "loadings"
LOADINGS = ("random", "sparse", "dense", "prior_est", "slow_aligned", "slow_orth", "sub_orth")
ZSHARES = (0.0, 0.001, 0.002, 0.005, 0.01, 0.02, 0.05)
P2_SHARES = (0.005, 0.01, 0.02, 0.05, 0.1)
N_PLANT, N_NULL = 3, 50
LAGS = (1, 60)
DS = (2, 5, 10)
D10_MIN_P = 41
HALF_GAP = 60


def eids(cfg):
    return [s["eid"] for s in load_frozen(cfg)["sessions"]]


TRIAL_KEYS = ("side", "prior", "contrast", "mask", "choice", "feedbackType", "probabilityLeft", "stimOn_times",
              "firstMovement_times", "feedback_times", "win_pre_stim", "win_post_stim", "win_choice", "win_feedback")


def half_pre(pre, h):
    """Sub-session for registered half h: its bins, and the trials whose stimOn lies inside them. Trial-level
    values (prior, pseudo-priors) are those of the full session, subset."""
    T = len(pre["counts"])
    seg = session_halves(T, HALF_GAP)
    b = np.flatnonzero(seg == h)
    b0, b1 = int(b.min()), int(b.max())
    edges = pre["edges"]
    st = np.asarray(pre["stimOn_times"], float)
    tm = np.isfinite(st) & (st >= edges[b0] + 0.6) & (st < edges[b1 + 1])
    out = {k: v for k, v in pre.items()}
    out["counts"] = pre["counts"][b0:b1 + 1]
    out["valid"] = np.asarray(pre["valid"], bool)[b0:b1 + 1]
    out["wheel_speed"] = pre["wheel_speed"][b0:b1 + 1]
    out["edges"] = edges[b0:b1 + 2]
    for k in TRIAL_KEYS:
        out[k] = pre[k][tm]
    return out, tm


def unit(v):
    return v / np.linalg.norm(v)


def loading_vectors(eid, h, pre_e, pre_o, fits_o, cfg):
    """z-coordinate unit loadings for the evaluation half (3 per type; deterministic types repeat)."""
    p = pre_e["counts"].shape[1]
    rng = np.random.default_rng(session_seed(eid, h, "fu_loadings"))
    v_slow = slow_direction(fits_o, 60)
    Q30 = ps.orth_cols(fits_o["Vin_full_60"])
    # prior loading estimated on the other half (z-scored with the other half's whole-half z-scoring)
    So = sqrt_counts(pre_o["counts"])
    Zo = (So - fits_o["z_mu"]) / fits_o["z_sd"]
    k, ok_t, inb = px.bin_trial_index(pre_o)
    yb = np.asarray(pre_o["prior"], float)[ok_t][k[inb]]
    yb = (yb - yb.mean()) / yb.std()
    Zi = Zo[inb]
    Zi = (Zi - Zi.mean(0)) / np.maximum(Zi.std(0), 1e-6)
    r_prior = Zi.T @ yb / len(yb)
    out = {}
    for L in LOADINGS:
        vs = []
        for r in range(N_PLANT):
            g = rng.standard_normal(p)
            if L == "random":
                v = g
            elif L == "sparse":
                m = max(3, int(round(0.1 * p)))
                v = np.zeros(p)
                idx = rng.choice(p, m, replace=False)
                v[idx] = g[idx]
            elif L == "dense":
                v = np.sign(g)
            elif L == "prior_est":
                v = r_prior.copy()
            elif L == "slow_aligned":
                v = v_slow.copy()
            elif L == "slow_orth":
                v = g - (g @ v_slow) * v_slow
            elif L == "sub_orth":
                v = g - Q30 @ (Q30.T @ g)
            vs.append(unit(v))
        out[L] = vs
    desc = {"cos_prior_est_slow": float(abs(unit(r_prior) @ v_slow)),
            "prior_est_norm_r": float(np.linalg.norm(r_prior))}
    return out, v_slow, desc


def decode_bases(fits, pre2, S2, cfg, ds):
    """Registered bases at d = 5 plus d = 2 / 10 refits at the registered alpha (same z-scoring)."""
    zs = ZScore(fits["z_mu"], fits["z_sd"])
    valid = np.asarray(pre2["valid"], bool)
    Z = zs.transform(S2)
    bases = {}
    for d in ds:
        for lag in LAGS:
            if d == 5:
                V = fits[f"Vin_full_{lag}"]
            else:
                f, _ = fit_rrr(S2, lag, d, fits["alpha"], valid, zscore=zs)
                V = f.Vin
            bases[f"rrr_{'30s' if lag == 60 else '0.5s'}|d{d}"] = V
        bases[f"pca|d{d}"] = pca_basis(Z[valid], d)
    return bases, zs


def angle_to(V, u):
    Q = ps.orth_cols(V)
    c = min(1.0, float(np.linalg.norm(Q.T @ u)))
    return float(np.degrees(np.arccos(c)))


def run_half(idx, n_jobs, smoke=False):
    from joblib import Parallel, delayed
    cfg = load_config()
    ee = eids(cfg)
    eid, h = ee[idx // 2], idx % 2
    pre = load_npz(ROOT / "data" / "interim" / f"{eid}.npz")
    n_tr = len(pre["side"])
    rng_n = np.random.default_rng(session_seed(eid, 0, "a41_null"))
    y_null_full = bayes_optimal_prior(np.stack([pseudo_sides(n_tr, rng_n)[1] for _ in range(N_NULL)]))
    ys_full = [bayes_optimal_prior(pseudo_sides(n_tr, np.random.default_rng(session_seed(eid, r, "a41_plant")))[1])
               for r in range(N_PLANT)]
    pre_e, tm_e = half_pre(pre, h)
    pre_o, _ = half_pre(pre, 1 - h)
    out_dir = OUT / ("smoke" if smoke else "") / "part1" / f"{eid}_h{h}"
    out_dir.mkdir(parents=True, exist_ok=True)
    fo = out_dir / "other_half_fit.npz"
    if fo.exists():
        fits_o = dict(np.load(fo))
    else:
        fits_o, _, _, _ = fit_session_fast(pre_o, cfg, 5)
        np.savez(fo, **{k: np.asarray(v) for k, v in fits_o.items()})
    loads, v_slow, desc = loading_vectors(eid, h, pre_e, pre_o, fits_o, cfg)
    (out_dir / "loadings.json").write_text(json.dumps({"desc": desc, "loadings": {k: [list(map(float, v)) for v in vs]
                                                                                  for k, vs in loads.items()}}))
    p = pre_e["counts"].shape[1]
    ds = [d for d in DS if d < p and (d < 10 or p >= D10_MIN_P)]
    y_null = y_null_full[:, tm_e]
    ys = [y[tm_e] for y in ys_full]
    shares = (0.0, 0.01) if smoke else ZSHARES
    Ls = ("random", "prior_est") if smoke else LOADINGS
    tasks = [(0.0, "none", r) for r in range(1 if smoke else N_PLANT)]
    tasks += [(s, L, r) for s in shares if s > 0 for L in Ls for r in range(1 if smoke else N_PLANT)]
    Parallel(n_jobs=n_jobs, verbose=3)(delayed(plant_half_cell)(eid, h, s, L, r, pre_e, ys[r], y_null,
                                                                  loads.get(L, [None] * N_PLANT)[r], v_slow, cfg,
                                                                  ds, out_dir) for s, L, r in tasks)
    git = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip()
    (out_dir / "done.json").write_text(json.dumps({"git": git, "finished": time.strftime("%Y-%m-%d %H:%M:%S"),
                                                   "p": p, "ds": ds}))


_FIT0 = {}


def plant_half_cell(eid, h, share, L, r, pre_e, y, y_null, v, v_slow, cfg, ds, out_dir):
    f = out_dir / f"s{share}_{L}_r{r}.json"
    if f.exists():
        return
    S0 = sqrt_counts(pre_e["counts"])
    W0 = sqrt_counts(pre_e["win_pre_stim"])
    valid = np.asarray(pre_e["valid"], bool)
    p = S0.shape[1]
    sd_e = np.maximum(S0[valid].std(0), 1e-6)
    pre2 = dict(pre_e)
    yb = px.bins_from_trials(pre_e, y)
    mu = yb[valid].mean()
    if share > 0:
        a = np.sqrt(share * p / np.var(yb[valid]))       # z-share: a^2 var(y) ||v||^2 / p, ||v|| = 1
        u_raw = sd_e * v
        pre2["S_resid"] = S0 + a * np.outer(yb - mu, u_raw)
        pre2["Swin_resid_pre_stim"] = W0 + a * np.outer(y - mu, u_raw)
        raw_share = float(a ** 2 * np.var(yb[valid]) * np.sum(u_raw ** 2) / np.sum(np.var(S0[valid], 0)))
    else:
        a, u_raw, raw_share = 0.0, None, 0.0
        pre2["S_resid"], pre2["Swin_resid_pre_stim"] = S0, W0
    t0 = time.time()
    fits, _, _, meta = fit_session_fast(pre2, cfg, 5)
    bases, zs = decode_bases(fits, pre2, pre2["S_resid"], cfg, ds)
    _, tr, _ = _trial_targets(pre2, cfg)["prior"]
    folds = contiguous_folds(len(tr), cfg["cv"]["n_folds"])
    Wz = zs.transform(window_S(pre2, "pre_stim"))[tr]
    rec = {"eid": eid, "half": h, "share_z": share, "loading": L, "rep": r, "p": p, "amp": float(a),
           "raw_share": raw_share, "alpha": float(meta["alpha"]), "n_trials": int(len(tr)),
           "V_planted": px.vshare_on(pre2["S_resid"], y, pre_e, y_null[:40]) if share > 0 else None,
           "cos_slow_other_half": float(abs(v @ v_slow)) if v is not None else None}
    if v is not None:
        vz = unit(u_raw / fits["z_sd"])
    for nm, V in bases.items():
        F = Wz @ V
        sc = r2_cv(F, np.column_stack([y[tr], y_null[:, tr].T]), folds, cfg["decode"]["ridge_alpha"])
        p95 = float(np.quantile(sc[1:], 0.95))
        rec[nm] = {"real": float(sc[0]), "null_median": float(np.median(sc[1:])), "null_p95": p95,
                   "exceeds": bool(sc[0] > p95), "corrected": float(sc[0] - np.median(sc[1:])),
                   "angle_deg": angle_to(V, vz) if v is not None else None}
    rec["seconds"] = time.time() - t0
    f.write_text(json.dumps(rec))


# ---------------------------------------------------------------- part 2: horizon difference
def run_p2(j, n_jobs, smoke=False):
    from joblib import Parallel, delayed
    cfg = load_config()
    eid = eids(cfg)[j]
    pre, y_null, plants = a41_inputs(eid)
    n_tr = len(pre["side"])
    rng = np.random.default_rng(session_seed(eid, 0, "fu_p2_perm"))
    perms = [rng.permutation(n_tr) for _ in range(N_PLANT)]
    null_perm = np.stack([y_null[b][rng.permutation(n_tr)] for b in range(N_NULL)])
    out_dir = OUT / ("smoke" if smoke else "") / "part2" / eid
    out_dir.mkdir(parents=True, exist_ok=True)
    shares = (0.05,) if smoke else P2_SHARES
    tasks = [(s, kind, r) for s in shares for kind in ("slow", "fast") for r in range(1 if smoke else N_PLANT)]
    Parallel(n_jobs=n_jobs, verbose=3)(delayed(p2_cell)(eid, s, kind, r, pre, plants[r], perms[r], y_null,
                                                         null_perm, cfg, out_dir) for s, kind, r in tasks)
    git = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip()
    (out_dir / "done.json").write_text(json.dumps({"git": git, "finished": time.strftime("%Y-%m-%d %H:%M:%S")}))


def a41_inputs(eid):
    pre = load_npz(ROOT / "data" / "interim" / f"{eid}.npz")
    n_tr = len(pre["side"])
    rng_n = np.random.default_rng(session_seed(eid, 0, "a41_null"))
    y_null = bayes_optimal_prior(np.stack([pseudo_sides(n_tr, rng_n)[1] for _ in range(N_NULL)]))
    plants = []
    for r in range(N_PLANT):
        rng = np.random.default_rng(session_seed(eid, r, "a41_plant"))
        y = bayes_optimal_prior(pseudo_sides(n_tr, rng)[1])
        u = rng.standard_normal(pre["counts"].shape[1])
        plants.append((y, u / np.linalg.norm(u)))
    return pre, y_null, plants


def p2_cell(eid, share, kind, r, pre, plant, perm, y_null, null_perm, cfg, out_dir):
    f = out_dir / f"s{share}_{kind}_r{r}.json"
    if f.exists():
        return
    y, u = plant
    yn = y_null
    if kind == "fast":
        y, yn = y[perm], null_perm
    S0, W0 = sqrt_counts(pre["counts"]), sqrt_counts(pre["win_pre_stim"])
    valid = np.asarray(pre["valid"], bool)
    tot = float(np.sum(np.var(S0[valid], 0)))
    yb = px.bins_from_trials(pre, y)
    mu = yb[valid].mean()
    a = np.sqrt(share * tot / np.var(yb[valid]))
    pre2 = dict(pre)
    pre2["S_resid"] = S0 + a * np.outer(yb - mu, u)
    pre2["Swin_resid_pre_stim"] = W0 + a * np.outer(y - mu, u)
    t0 = time.time()
    fits, _, _, meta = fit_session_fast(pre2, cfg, 5)
    zs = ZScore(fits["z_mu"], fits["z_sd"])
    _, tr, _ = _trial_targets(pre2, cfg)["prior"]
    folds = contiguous_folds(len(tr), cfg["cv"]["n_folds"])
    Wz = zs.transform(window_S(pre2, "pre_stim"))[tr]
    Y = np.column_stack([y[tr], yn[:, tr].T])
    sc = {lag: r2_cv(Wz @ fits[f"Vin_full_{lag}"], Y, folds, cfg["decode"]["ridge_alpha"]) for lag in LAGS}
    diff = sc[60] - sc[1]
    acf = lambda x, L: float(np.corrcoef(x[:-L], x[L:])[0, 1])   # noqa: E731
    rec = {"eid": eid, "share": share, "kind": kind, "rep": r, "amp": float(a), "alpha": float(meta["alpha"]),
           "acf_lag60_bins": acf(yb, 60), "acf_lag1_bins": acf(yb, 1),
           "r2_30s": float(sc[60][0]), "r2_0.5s": float(sc[1][0]),
           "corr_30s": float(sc[60][0] - np.median(sc[60][1:])), "corr_0.5s": float(sc[1][0] - np.median(sc[1][1:])),
           "p2_raw": float(diff[0]), "p2_corrected": float(diff[0] - np.median(diff[1:])),
           "exceeds_30s": bool(sc[60][0] > np.quantile(sc[60][1:], 0.95)),
           "exceeds_0.5s": bool(sc[1][0] > np.quantile(sc[1][1:], 0.95)), "seconds": time.time() - t0}
    f.write_text(json.dumps(rec))


# ---------------------------------------------------------------- analysis
def analyse():
    import pandas as pd
    from scipy.stats import wilcoxon
    cfg = load_config()
    subj = {s["eid"]: s["subject"] for s in load_frozen(cfg)["sessions"]}
    rows = []
    for f in (OUT / "part1").glob("*/s*.json"):
        c = json.loads(f.read_text())
        for k, v in c.items():
            if isinstance(v, dict):
                rows.append({kk: c[kk] for kk in ("eid", "half", "share_z", "loading", "rep", "p", "amp", "raw_share",
                                                  "V_planted", "cos_slow_other_half")} | {"method": k, **v})
    out = {}
    if rows:
        df = pd.DataFrame(rows)
        df.to_csv(OUT / "part1_cells.csv", index=False)
        null = df[df.share_z == 0]
        fp = null.groupby("method").exceeds.mean().to_dict()
        out["null_exceed_rate_share0"] = fp
        pos = df[df.share_z > 0].copy()
        pos["unit"] = pos.eid + "_h" + pos.half.astype(str)
        pos["V_share"] = pos.V_planted / pos.p
        maj = pos.groupby(["loading", "method", "share_z", "unit", "eid"]).exceeds.mean().reset_index()
        maj["majority"] = maj.exceeds > 0.5
        summ = maj.groupby(["loading", "method", "share_z"]).agg(n_units=("unit", "nunique"),
                                                                 n_majority=("majority", "sum")).reset_index()
        med = pos.groupby(["loading", "method", "share_z"]).agg(
            median_raw_share=("raw_share", "median"), median_amp=("amp", "median"),
            median_V_share=("V_share", "median"),
            median_corrected=("corrected", "median"), median_angle=("angle_deg", "median")).reset_index()
        summ = summ.merge(med, on=["loading", "method", "share_z"])
        summ.to_csv(OUT / "part1_summary.csv", index=False)
        rs = {}
        for (L, m), g in summ.groupby(["loading", "method"]):
            ok = g[g.n_majority >= np.ceil(g.n_units / 2)]
            rs[f"{L}::{m}"] = {"rs_zshare": float(ok.share_z.min()) if len(ok) else float("inf"),
                               "V_share_at_rs": float(ok.sort_values("share_z").median_V_share.iloc[0])
                               if len(ok) else float("inf"),
                               "raw_share_at_rs": float(ok.sort_values("share_z").median_raw_share.iloc[0])
                               if len(ok) else float("inf")}
        out["recovery_strength"] = rs
        # paired comparison with the random loading: per-session count of (half, share) cells majority-detected
        cnt = maj.groupby(["loading", "method", "eid"]).majority.sum().reset_index()
        comp = {}
        for (L, m), g in cnt[cnt.loading != "random"].groupby(["loading", "method"]):
            ref = cnt[(cnt.loading == "random") & (cnt.method == m)].set_index("eid").majority
            dlt = (g.set_index("eid").majority - ref).dropna()
            p = float(wilcoxon(dlt).pvalue) if np.any(dlt != 0) else 1.0
            comp[f"{L}::{m}"] = {"median_delta": float(dlt.median()), "n_pos": int((dlt > 0).sum()),
                                 "n_neg": int((dlt < 0).sum()), "wilcoxon_p_two_sided": p}
        out["vs_random"] = comp
        # horizon specificity (d = 5): 30 s against 0.5 s RRR, same per-session counts, one-sided
        hz = {}
        for L, g in cnt.groupby("loading"):
            a = g[g.method == "rrr_30s|d5"].set_index("eid").majority
            b = g[g.method == "rrr_0.5s|d5"].set_index("eid").majority
            dlt = (a - b).dropna()
            p = float(wilcoxon(dlt, alternative="greater").pvalue) if np.any(dlt != 0) else 1.0
            hz[L] = {"median_delta_30s_minus_05s": float(dlt.median()), "wilcoxon_p_greater": p,
                     "rs_30s": rs.get(f"{L}::rrr_30s|d5", {}).get("rs_zshare"),
                     "rs_05s": rs.get(f"{L}::rrr_0.5s|d5", {}).get("rs_zshare")}
        out["horizon_specificity"] = hz
        # A41 consistency rule on the prior-estimated loading (registered 30 s RRR, d = 5)
        prm = ROOT / "results_sim" / "a41" / "params.csv"
        real_v = float(pd.read_csv(prm).V_prior_share.median()) if prm.exists() else 0.0019
        v_rs = rs.get("prior_est::rrr_30s|d5", {}).get("V_share_at_rs", float("inf"))
        out["consistency_prior_est"] = {"real_prior_median_V_share": real_v, "rs_V_share": v_rs,
                                        "reading": "consistent" if real_v < v_rs else "inconsistent"}
        desc = []
        for f in (OUT / "part1").glob("*/loadings.json"):
            desc.append({"unit": f.parent.name, **json.loads(f.read_text())["desc"]})
        out["loading_desc"] = pd.DataFrame(desc).describe().to_dict() if desc else {}
    rows = [json.loads(f.read_text()) for f in (OUT / "part2").glob("*/s*.json")]
    if rows:
        d2 = pd.DataFrame(rows)
        d2["subject"] = d2.eid.map(subj)
        d2.to_csv(OUT / "part2_cells.csv", index=False)
        res = {}
        for s, g in d2.groupby("share"):
            r = {}
            for kind in ("slow", "fast"):
                m = g[g.kind == kind].groupby("eid").agg(p2=("p2_corrected", "mean"), subject=("subject", "first"))
                mouse = m.groupby("subject").p2.mean()
                r[kind] = {"median_mouse_p2": float(mouse.median()), "n_mice_pos": int((mouse > 0).sum()),
                           "n_mice": int(len(mouse)),
                           "wilcoxon_p_greater": float(wilcoxon(mouse, alternative="greater").pvalue),
                           "acf60_median": float(g[g.kind == kind].acf_lag60_bins.median()),
                           "share_exceed_30s": float(g[g.kind == kind].exceeds_30s.mean()),
                           "share_exceed_0.5s": float(g[g.kind == kind]["exceeds_0.5s"].mean())}
            ms = g.groupby(["subject", "kind"]).p2_corrected.mean().unstack()
            dl = ms["slow"] - ms["fast"]
            r["slow_minus_fast"] = {"median": float(dl.median()), "n_pos": int((dl > 0).sum()),
                                    "wilcoxon_p_greater": float(wilcoxon(dl, alternative="greater").pvalue)}
            res[str(s)] = r
        out["part2"] = res
        det = [float(s) for s, r in res.items() if r["slow"]["wilcoxon_p_greater"] < 0.05]
        dis = [float(s) for s, r in res.items() if r["slow_minus_fast"]["wilcoxon_p_greater"] < 0.05]
        out["part2_reading"] = {"smallest_share_P2_detects_slow": min(det) if det else None,
                                "smallest_share_P2_discriminates_slow_from_fast": min(dis) if dis else None}
    (OUT / "summary.json").write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps({k: v for k, v in out.items() if k in ("recovery_strength", "part2_reading")}, indent=1,
                     default=float))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--half", type=int)
    ap.add_argument("--session", type=int)
    ap.add_argument("--n-jobs", type=int, default=8)
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--analyse", action="store_true")
    a = ap.parse_args()
    if a.analyse:
        analyse()
    elif a.half is not None:
        run_half(a.half, a.n_jobs, a.smoke)
    else:
        run_p2(a.session, a.n_jobs, a.smoke)


if __name__ == "__main__":
    main()
