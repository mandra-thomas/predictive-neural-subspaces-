"""FU-PSID (FOLLOWUPS_2026-12-06.md, second round): preferential subspace identification (PSID; Sani et al. 2021,
package `PSID` 1.2.6) on the 16 registered sessions, unsupervised (n1 = 0) and supervised (n1 = 1, refitted for every
pseudo-session target), after validation on simulated linear dynamical systems.

--part validate   simulated checks (results_fu/psid/validation.json); the real-data parts are read only if all pass:
                  V0 the vectorised steady-state Kalman filter used here equals PSID's own LSSM.kalman (max abs
                     difference of filtered states < 1e-6);
                  V1 unsupervised identification of a 3-latent AR(1) system (time constants 5, 20, 200 bins, unit
                     variances, p 30, orthonormal loadings, unit noise, T 8,000, nx 3, i 5): median over 5 seeds of
                     the largest absolute error of the sorted identified eigenvalues of A at most 0.05;
                  V2 prioritisation: weak z (variance 0.05, time constant 50) with a strong slow nuisance (variance 2,
                     time constant 500), p 30, T 8,000 training and an independent 8,000 test trajectory; ridge decoder
                     of z from the filtered states (nx 2, n1 1) on the test trajectory reaches at least 0.7 of a
                     history ceiling (ridge from the stacked last 20 bins of activity) in at least 4 of 5 seeds;
                     the unsupervised 1-state model's R^2 is reported beside it;
                  V3 null target: an AR(1) process (time constant 50) independent of the activity; supervised PSID's
                     held-out R^2 is at most 0.02 in at least 4 of 5 seeds.
--part session    one registered session (--eid): FU-A folds (protected interval, training segments outside it,
                  per-fold z-scoring), PSID with i = 5 block rows (2.5 s) and nx = 5 states (the registered rank),
                  filtered states x(t|t) at FU-A's pre-stimulus anchors, the registered ridge decoder pooled over folds.
                  Unsupervised: one fit per fold, all targets decoded from it. Supervised (n1 = 1): one fit per fold
                  and per target column (the real or planted target and every pseudo target), from the target mapped to
                  bins. Secondary: the n1 = 1 relevant state alone. Targets: A41 plants 0 to 2 at shares 0, 0.2, 0.5,
                  1, 2 and 5% (50 A41 null pseudo-priors); the real prior against 200 pseudo-sessions (FU-A's null
                  seeds).
--part analyse    summaries and the pre-specified readings.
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
import warnings
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / ".pylib"))
from pns import predsim as ps  # noqa: E402
from pns import predsim_ext as px  # noqa: E402
from pns.config import load_config, load_frozen, session_seed  # noqa: E402
from pns.prior import bayes_optimal_prior, pseudo_sides  # noqa: E402
from pns.transform import SD_FLOOR, sqrt_counts  # noqa: E402

_s = importlib.util.spec_from_file_location("fu75", ROOT / "scripts" / "75_fu_history.py")
m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(m)

OUT = ROOT / "results_fu" / "psid"
NX, N1, I_BLK = 5, 1, 5
SHARES = (0.0, 0.002, 0.005, 0.01, 0.02, 0.05)
N_PLANT, N_NULL_PLANT, N_NULL_REAL = 3, 50, 200
MIN_SEG = 50


def psid_fit(Ys, Zs=None, nx=NX, n1=0, i=I_BLK):
    import PSID
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return PSID.PSID(Ys, Zs, nx=nx, n1=n1, i=i, remove_mean_Y=False, remove_mean_Z=True)


def kalman_filtered(s, Y):
    """Steady-state Kalman filtered states x(t|t) for the identified model (no preprocessing: remove_mean_Y=False)."""
    A, C, K, Kf = s.A, s.C, s.K, s.Kf
    if Kf is None or np.any(~np.isfinite(Kf)) or np.any(~np.isfinite(K)):
        return s.kalman(Y, steady_state=False)[2]
    n = A.shape[0]
    xp = np.zeros(n)
    out = np.empty((len(Y), n))
    for t in range(len(Y)):
        e = Y[t] - C @ xp
        out[t] = xp + Kf @ e
        xp = A @ xp + K @ e
    return out


# ---------------------------------------------------------------- validation
def _sim(taus, var, p, T, seed, noise=1.0):
    L = ps.make_loadings(p, len(taus), np.random.default_rng([8080, p, len(taus)]), 0.0, "orthogonal")
    mod = ps.ar1_model(taus, var, L, noise=noise)
    X, S = ps.simulate(mod, T, np.random.default_rng([8081, seed, T]))
    return mod, X, S


def _ridge_r2(Ftr, ytr, Fte, yte, alpha=1.0):
    a, b = m.ridge_fold(Ftr, Fte, ytr[:, None], yte[:, None], alpha)
    return float(1 - a[0] / b[0])


def _hist(X, L=20):
    return np.hstack([np.vstack([np.zeros((j, X.shape[1])), X[:len(X) - j]]) for j in range(L)])


def validate():
    OUT.mkdir(parents=True, exist_ok=True)
    res = {}
    # V0
    mod, X, S = _sim([5, 20], [1, 1], 10, 2000, 0)
    s = psid_fit(X, S[:, :1], nx=2, n1=1)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        ref = s.kalman(X)[2]
    res["V0_max_abs_diff"] = float(np.max(np.abs(kalman_filtered(s, X) - ref)))
    res["V0_pass"] = res["V0_max_abs_diff"] < 1e-6
    # V1
    errs = []
    for seed in range(5):
        _, X, _ = _sim([5, 20, 200], [1, 1, 1], 30, 8000, seed)
        s = psid_fit(X, None, nx=3, n1=0)
        ev = np.sort(np.abs(np.linalg.eigvals(s.A)))
        errs.append(float(np.max(np.abs(ev - np.sort(np.exp(-1 / np.array([5, 20, 200])))))))
    res["V1_max_eig_err"] = errs
    res["V1_pass"] = bool(np.median(errs) <= 0.05)
    # V2 and V3
    v2, v3 = [], []
    for seed in range(5):
        _, Xtr, Str = _sim([50, 500], [0.05, 2.0], 30, 8000, seed)
        _, Xte, Ste = _sim([50, 500], [0.05, 2.0], 30, 8000, 100 + seed)
        z_tr, z_te = Str[:, 0], Ste[:, 0]
        ceil = _ridge_r2(_hist(Xtr), z_tr, _hist(Xte), z_te)
        s_sup = psid_fit(Xtr, z_tr[:, None], nx=2, n1=1)
        sup = _ridge_r2(kalman_filtered(s_sup, Xtr), z_tr, kalman_filtered(s_sup, Xte), z_te)
        s_un = psid_fit(Xtr, None, nx=1, n1=0)
        un = _ridge_r2(kalman_filtered(s_un, Xtr), z_tr, kalman_filtered(s_un, Xte), z_te)
        v2.append({"seed": seed, "ceiling": ceil, "supervised": sup, "unsupervised_nx1": un,
                   "ratio": sup / ceil if ceil > 0 else np.nan})
        rng = np.random.default_rng([8082, seed])
        q = np.exp(-1 / 50)
        e = rng.standard_normal(16000) * np.sqrt(1 - q * q)
        from scipy.signal import lfilter
        nz = lfilter([1.0], [1.0, -q], e)
        s_n = psid_fit(Xtr, nz[:8000, None], nx=2, n1=1)
        v3.append(_ridge_r2(kalman_filtered(s_n, Xtr), nz[:8000], kalman_filtered(s_n, Xte), nz[8000:]))
    res["V2"] = v2
    res["V2_pass"] = bool(sum(r["ratio"] >= 0.7 for r in v2) >= 4)
    res["V3_heldout_r2"] = v3
    res["V3_pass"] = bool(sum(r <= 0.02 for r in v3) >= 4)
    res["all_pass"] = bool(res["V0_pass"] and res["V1_pass"] and res["V2_pass"] and res["V3_pass"])
    (OUT / "validation.json").write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps({k: v for k, v in res.items() if k.endswith("pass")}, indent=1))


# ---------------------------------------------------------------- real data
def segments(Z, f):
    T = len(Z)
    segs = [(0, max(f["lo"], 0)), (min(f["hi"], T), T)]
    return [Z[a:b] for a, b in segs if b - a >= MIN_SEG], [(a, b) for a, b in segs if b - a >= MIN_SEG]


def fold_task(S, folds, k, targets_bins, anchors_by_target, Ytr_by_target, kind):
    """One fold: z-score, fit, filter, decode. kind 'unsup' (one fit; all columns) or 'sup' (one fit per column).
    targets_bins: (T, m) binned targets; Ytr_by_target: (n_trials, m) trial targets for decoding.
    Returns per-column (sse, sst) for all 5 states and (sup only) the relevant state alone."""
    f = folds[k]
    mu = S[f["zbins"]].mean(0)
    sd = np.maximum(S[f["zbins"]].std(0), SD_FLOOR)
    Z = (S - mu) / sd
    Ysegs, bounds = segments(Z, f)
    anchors = anchors_by_target
    itr, ite = m.anchor_split(anchors, f)
    mcol = Ytr_by_target.shape[1]
    out = {"all": np.full((2, mcol), np.nan), "rel": np.full((2, mcol), np.nan), "n_fail": 0}
    if len(ite) == 0 or len(itr) < 20:
        return out
    Yd = Ytr_by_target
    if kind == "unsup":
        s = psid_fit(Ysegs, None, nx=NX, n1=0)
        X = kalman_filtered(s, Z)[anchors]
        a, b = m.ridge_fold(X[itr], X[ite], Yd[itr], Yd[ite], m.RIDGE_DEC)
        out["all"] = np.vstack([a, b])
        out["eig"] = np.sort(np.abs(np.linalg.eigvals(s.A))).tolist()
        return out
    for c in range(mcol):
        zs = [targets_bins[a:b, c:c + 1] for a, b in bounds]
        try:
            s = psid_fit(Ysegs, zs, nx=NX, n1=N1)
            X = kalman_filtered(s, Z)[anchors]
            if not np.all(np.isfinite(X)):
                raise ValueError("non-finite states")
        except Exception:  # noqa: BLE001
            out["n_fail"] += 1
            continue
        a, b = m.ridge_fold(X[itr], X[ite], Yd[itr, c:c + 1], Yd[ite, c:c + 1], m.RIDGE_DEC)
        out["all"][:, c] = [a[0], b[0]]
        a, b = m.ridge_fold(X[itr][:, :N1], X[ite][:, :N1], Yd[itr, c:c + 1], Yd[ite, c:c + 1], m.RIDGE_DEC)
        out["rel"][:, c] = [a[0], b[0]]
    return out


def run_session(eid, n_jobs):
    from joblib import Parallel, delayed
    cfg = load_config()
    out_dir = OUT / eid
    out_dir.mkdir(parents=True, exist_ok=True)
    pre, trials = m.session_setup(eid, cfg)
    T = len(pre["counts"])
    folds = m.fold_layout(T)
    m.N_PLANT, m.N_NULL_PLANT = N_PLANT, N_NULL_PLANT
    y_null, plants = m.plants_for(eid, pre)
    tr, anc = trials["prior"]
    rng = np.random.default_rng(session_seed(eid, 0, "fu_hist_real_null"))      # FU-A's real-target null seeds
    n_tr = len(pre["side"])
    prior_null = bayes_optimal_prior(np.stack([pseudo_sides(n_tr, rng)[1] for _ in range(N_NULL_REAL)]))
    cells = [("plant", s, r) for s in SHARES for r in range(N_PLANT)] + [("real", 0.0, 0)]
    todo = [c for c in cells if not (out_dir / f"{c[0]}_s{c[1]}_r{c[2]}.json").exists()]
    prepared = {}
    for kind_c, s, r in todo:
        if kind_c == "plant":
            y, u = plants[r]
            S, amp = m.planted_S(pre, y, u, s)
            Ytrial = np.column_stack([y, y_null.T])
        else:
            S, amp = sqrt_counts(pre["counts"]), 0.0
            Ytrial = np.column_stack([pre["prior"], prior_null.T])
        Tb = np.column_stack([px.bins_from_trials(pre, Ytrial[:, c]) for c in range(Ytrial.shape[1])])
        prepared[(kind_c, s, r)] = (S, amp, Tb, Ytrial[tr])
    tasks = [(key, k, kind) for key in prepared for k in range(len(folds)) for kind in ("unsup", "sup")]
    t0 = time.time()
    res = Parallel(n_jobs=n_jobs, verbose=3)(
        delayed(fold_task)(prepared[key][0], folds, k, prepared[key][2], anc, prepared[key][3], kind)
        for key, k, kind in tasks)
    agg = {}
    for (key, k, kind), r in zip(tasks, res):
        a = agg.setdefault((key, kind), {"all": [], "rel": [], "n_fail": 0, "eig": []})
        a["all"].append(r["all"])
        a["rel"].append(r["rel"])
        a["n_fail"] += r["n_fail"]
        if "eig" in r:
            a["eig"].append(r["eig"])
    for key in prepared:
        rec = {"eid": eid, "cell": key[0], "share": key[1], "rep": key[2], "amp": prepared[key][1],
               "seconds_total_session": time.time() - t0}
        for kind in ("unsup", "sup"):
            a = agg[(key, kind)]
            for feat in (("all",) if kind == "unsup" else ("all", "rel")):
                st = np.nansum(np.stack(a[feat]), 0) if kind == "unsup" else _sum_cols(a[feat])
                sc = 1 - st[0] / st[1]
                rec[f"{kind}_{feat}"] = m.summarise_scores(sc)
            rec[f"{kind}_n_fail"] = a["n_fail"]
            if a["eig"]:
                rec["unsup_eigs"] = a["eig"]
        (out_dir / f"{key[0]}_s{key[1]}_r{key[2]}.json").write_text(json.dumps(rec, default=float))
    git = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip()
    (out_dir / "done.json").write_text(json.dumps({"git": git, "finished": time.strftime("%Y-%m-%d %H:%M:%S")}))


def _sum_cols(lst):
    """Sum (sse, sst) over folds per column, skipping failed fits (reported as n_fail)."""
    A = np.stack(lst)                      # folds x 2 x m (a failed fit leaves nan; counted in n_fail)
    return np.nansum(A, 0)


# ---------------------------------------------------------------- analysis
def analyse():
    import pandas as pd
    from scipy.stats import wilcoxon
    out = {}
    vf = OUT / "validation.json"
    out["validation_all_pass"] = json.loads(vf.read_text())["all_pass"] if vf.exists() else None
    subj = {s["eid"]: s["subject"] for s in load_frozen(load_config())["sessions"]}
    rows = []
    for f in OUT.glob("*/*_s*_r*.json"):
        c = json.loads(f.read_text())
        for feat in ("unsup_all", "sup_all", "sup_rel"):
            rows.append({k: c[k] for k in ("eid", "cell", "share", "rep")} | {"method": feat, **c[feat],
                        "n_fail": c.get(f"{feat.split('_')[0]}_n_fail")})
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "cells.csv", index=False)
    pl = df[df.cell == "plant"]
    out["null_exceed_rate_share0"] = pl[pl.share == 0].groupby("method").exceeds.mean().to_dict()
    out["n_fail_total"] = df.groupby("method").n_fail.sum().to_dict()
    maj = pl.groupby(["method", "share", "eid"]).exceeds.mean().reset_index()
    maj["majority"] = maj.exceeds > 0.5
    summ = maj.groupby(["method", "share"]).majority.sum().unstack("share")
    out["n_majority"] = summ.to_dict()
    rs = {}
    for meth, g in maj[maj.share > 0].groupby("method"):
        n = g.groupby("share").majority.sum()
        ok = n[n >= 8]
        rs[meth] = float(ok.index.min()) if len(ok) else float("inf")
    # comparator: FU-A's instantaneous RRR at 30 s, rank 5, on the identical plants, shares and folds
    fa = ROOT / "results_fu" / "history"
    ref_rows = []
    for d in fa.iterdir() if fa.exists() else []:
        for f in d.glob("cell_*.json"):
            c = json.loads(f.read_text())
            if c["share"] in SHARES:
                ref_rows.append({"eid": c["eid"], "share": c["share"], "rep": c["rep"],
                                 **{k: c["scores"][k]["exceeds"] for k in ("rrr_inst|h60|d5", "rrr_hist5|h60|d5")}})
    ref = pd.DataFrame(ref_rows)
    for k in ("rrr_inst|h60|d5", "rrr_hist5|h60|d5"):
        if len(ref):
            g = ref.groupby(["share", "eid"])[k].mean().reset_index()
            n = g.assign(majority=g[k] > 0.5).groupby("share").majority.sum()
            ok = n[(n >= 8) & (n.index > 0)]
            rs[k] = float(ok.index.min()) if len(ok) else float("inf")
    out["recovery_strength"] = rs
    comps = {}
    pos = [s for s in SHARES if s > 0]
    for meth in ("sup_all", "unsup_all", "sup_rel"):
        a = pl[pl.share > 0].groupby("eid").apply(lambda g: g[g.method == meth].exceeds.sum())
        if len(ref):
            b = ref[ref.share > 0].groupby("eid")["rrr_inst|h60|d5"].sum()
            dl = (a - b).dropna()
            p = float(wilcoxon(dl, alternative="greater").pvalue) if np.any(dl != 0) else 1.0
            ra, rb = rs.get(meth, np.inf), rs.get("rrr_inst|h60|d5", np.inf)
            steps = (pos.index(rb) if np.isfinite(rb) else len(pos)) - (pos.index(ra) if np.isfinite(ra) else len(pos))
            comps[meth] = {"steps_lower": int(steps), "n_pos": int((dl > 0).sum()), "n_neg": int((dl < 0).sum()),
                           "wilcoxon_p_greater": p,
                           "reading": "more sensitive than instantaneous RRR" if steps >= 1 and p < 0.05 else
                           "not more sensitive" if steps < 1 and p >= 0.05 else "inconclusive"}
    out["vs_inst_rrr_30s"] = comps
    real = df[df.cell == "real"].copy()
    real["subject"] = real.eid.map(subj)
    grp = {}
    for meth, g in real.groupby("method"):
        mouse = g.groupby("subject").corrected.mean()
        p = float(wilcoxon(mouse, alternative="greater").pvalue) if np.any(mouse != 0) else 1.0
        grp[meth] = {"n_mice": int(len(mouse)), "median_corrected": float(mouse.median()),
                     "n_mice_pos": int((mouse > 0).sum()), "wilcoxon_p_greater": p,
                     "n_sessions_exceed": int(g.exceeds.sum()), "reading": "detected" if p < 0.05 else "not detected"}
    out["real_prior"] = grp
    (OUT / "summary.json").write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps({k: out[k] for k in ("validation_all_pass", "recovery_strength", "vs_inst_rrr_30s", "real_prior")},
                     indent=1, default=float))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", required=True, choices=["validate", "session", "analyse"])
    ap.add_argument("--eid")
    ap.add_argument("--n-jobs", type=int, default=16)
    a = ap.parse_args()
    if a.part == "validate":
        validate()
    elif a.part == "session":
        run_session(a.eid, a.n_jobs)
    else:
        analyse()


if __name__ == "__main__":
    main()
