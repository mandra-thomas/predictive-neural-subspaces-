"""A44 (exploratory; METHODS_STUDY.md, A44): follow-ups of A32 on existing data.

Per original MOs session with a spontaneous period (14): the slow mode (registered d = 5 fit, 30 s subspace, first
column, signed to rise over the task) projected in 30 s windows continuously from the task start through the end of
the spontaneous period (A13 full-session spikes, registered bin size, task z-scoring).
  1 breakpoint     hinge model a + b t + c max(0, t - tau), tau searched over task end +- 10 min (30 s steps)
  2 per trial      within the task, window change of the mode ~ 1 + trials in window + wheel movement in window
  3 duration       spontaneous slope over the first 5 min vs the full period
  4 pseudo-bound.  slow direction refitted on the first 60% of task bins; plateau statistic (slope after - slope before,
                   L windows each) at every boundary in the last 40% vs at the real task end (spontaneous slope minus
                   last-L-task-window slope)
  5 amplitude      per-unit spontaneous vs task slopes along each amplitude class's own task-slope direction (A13 classes)
  6 movement       wheel movement and motion energy per window, task vs rest; within-task correlation with mode change
Writes results/a44/sessions.csv, pseudo_boundaries.csv, windows.csv, summary.json.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "2")

import json

import numpy as np
import pandas as pd
from scipy.stats import binomtest, wilcoxon

from pns.binning import bin_edges, bin_spikes
from pns.config import ROOT, load_config, load_frozen, session_seed
from pns.pipeline import fit_session
from pns.runner import load_npz, log_run
from pns.transform import sqrt_counts

OUT = ROOT / "results" / "a44"
LAG = 60
WIN = 30.0


def slope(y, t):
    ok = np.isfinite(y)
    return float(np.polyfit(t[ok], y[ok], 1)[0]) if ok.sum() >= 4 else np.nan


def unit_slopes(W, t):
    ok = np.isfinite(W).all(1)
    tt = t[ok] - t[ok].mean()
    return (tt @ (W[ok] - W[ok].mean(0))) / (tt @ tt)


def window_mean(tb, X, ok, ew):
    idx = np.searchsorted(ew, tb, side="right") - 1
    out = np.full((len(ew) - 1,) + X.shape[1:], np.nan)
    for w in range(len(ew) - 1):
        g = (idx == w) & ok
        if g.sum() >= 30:
            out[w] = X[g].mean(0)
    return out


def sign_v(fits, Z, ok, tb, ew_task):
    v = np.asarray(fits[f"Vin_full_{LAG}"])[:, 0]
    v = v / np.linalg.norm(v)
    s = window_mean(tb, Z @ v, ok, ew_task)
    t = np.arange(len(s), dtype=float)
    g = np.isfinite(s)
    return v * (1.0 if np.corrcoef(s[g], t[g])[0, 1] >= 0 else -1.0)


def hinge_fit(t, y, taus):
    best = (np.inf, np.nan, np.nan, np.nan)
    ok = np.isfinite(y)
    for tau in taus:
        if (t[ok] > tau).sum() < 3 or (t[ok] <= tau).sum() < 3:
            continue
        X = np.column_stack([np.ones(ok.sum()), t[ok], np.maximum(0, t[ok] - tau)])
        b, res, *_ = np.linalg.lstsq(X, y[ok], rcond=None)
        sse = float(np.sum((y[ok] - X @ b) ** 2))
        if sse < best[0]:
            best = (sse, tau, b[1], b[1] + b[2])
    return best[1:]


def movement_windows(mov, ew):
    out = {}
    if mov.get("wheel_t") and isinstance(mov["wheel_t"], str):
        wt, wp = np.load(mov["wheel_t"]), np.load(mov["wheel_pos"])
        d = np.abs(np.diff(wp))
        idx = np.searchsorted(ew, wt[1:], side="right") - 1
        out["wheel"] = np.array([d[idx == w].sum() for w in range(len(ew) - 1)])
    if mov.get("me") and isinstance(mov["me"], str) and isinstance(mov.get("cam_t"), str):
        me, ct = np.load(mov["me"]), np.load(mov["cam_t"])
        k = min(len(me), len(ct))
        if abs(len(me) - len(ct)) <= 0.01 * max(len(me), len(ct)):
            idx = np.searchsorted(ew, ct[:k], side="right") - 1
            vals = np.asarray(me[:k], float)
            out["me"] = np.array([np.nanmean(vals[idx == w]) if (idx == w).any() else np.nan for w in range(len(ew) - 1)])
    return out


def session(eid, pp, mov, cfg):
    pre = load_npz(ROOT / "data" / "interim" / f"{eid}.npz")
    a = np.load(ROOT / "data" / "interim" / "a13" / f"{eid}.npz")
    fz = dict(np.load(ROOT / "results" / "subspaces" / f"{eid}_d5.npz"))
    p = pre["counts"].shape[1]
    ut, ui = a["unit_t"], a["unit_idx"].astype(np.int64)
    bin_s = cfg["binning"]["bin_s"]
    e_task = pre["edges"]
    t_end, s0, s1 = e_task[-1], pp["spontaneousActivity_start"], pp["spontaneousActivity_stop"]
    E = bin_edges(e_task[0], s1, bin_s)
    tb = 0.5 * (E[:-1] + E[1:])
    S = sqrt_counts(bin_spikes(ut, ui, p, E))
    nt = len(pre["valid"])
    assert np.allclose(E[:len(e_task)], e_task), "continuous bins do not extend the registered task bins"
    assert np.array_equal(bin_spikes(ut, ui, p, e_task), pre["counts"])
    ok = np.zeros(len(tb), bool)
    ok[:nt] = np.asarray(pre["valid"], bool)
    in_sp = (tb >= s0) & (tb < s1)
    ok |= in_sp
    gap = (tb >= t_end) & (tb < s0)
    ok |= gap
    ew = e_task[0] + np.arange(0, (s1 - e_task[0]) + WIN, WIN)
    tw = 0.5 * (ew[:-1] + ew[1:])
    ew_task = e_task[0] + np.arange(0, (t_end - e_task[0]) + 1e-9, WIN)
    Z = (S - fz["z_mu"]) / fz["z_sd"]
    v = sign_v(fz, Z[:nt], ok[:nt], tb[:nt], ew_task)
    m = window_mean(tb, Z @ v, ok, ew)
    sd_task = float(np.nanstd(m[tw < t_end]))
    tmin = (tw - t_end) / 60.0
    task_w, sp_w = tw < t_end, (tw >= s0) & (ew[1:] <= s1 + 1e-9)
    L = int(sp_w.sum())
    row = {"eid": eid, "n_spont_windows": L, "gap_min": float((s0 - t_end) / 60)}
    # 1 breakpoint
    sel = (tmin >= -20) & ((tw < t_end) | sp_w | ((tw >= t_end) & (tw < s0)))
    tau, b_before, b_after = hinge_fit(tmin[sel], m[sel] / sd_task, np.arange(-10, 10.01, 0.5))
    row.update(breakpoint_min=float(tau), slope_before=float(b_before), slope_after=float(b_after),
               abrupt=bool(abs(tau) <= 2))
    # 2 per trial vs per minute (task windows)
    stim = np.asarray(pre["stimOn_times"], float)
    ntr = np.array([np.sum((stim >= ew[w]) & (stim < ew[w + 1])) for w in range(len(tw))], float)
    mw = movement_windows(mov, ew)
    wheel_bins = np.asarray(pre["wheel_speed"], float)
    wb = window_mean(tb[:nt], np.nan_to_num(wheel_bins), np.ones(nt, bool), ew)
    dm = np.diff(m / sd_task)
    idx = np.flatnonzero(task_w[:-1] & task_w[1:] & np.isfinite(dm))
    X = np.column_stack([np.ones(len(idx)), (ntr[idx] - ntr[idx].mean()) / max(ntr[idx].std(), 1e-9),
                         (wb[idx] - np.nanmean(wb[idx])) / max(np.nanstd(wb[idx]), 1e-9)])
    X = np.nan_to_num(X)
    beta = np.linalg.lstsq(X, dm[idx], rcond=None)[0]
    row.update(drift_per_min=float(beta[0] * 2), trial_coef=float(beta[1]), wheel_coef=float(beta[2]),
               trials_per_window_cv=float(ntr[idx].std() / ntr[idx].mean()))
    # 3 duration
    tsp = tmin[sp_w]
    row.update(spont_slope_full=slope(m[sp_w] / sd_task, tsp),
               spont_slope_first5=slope((m[sp_w] / sd_task)[:10], tsp[:10]),
               task_slope_last=slope((m[task_w] / sd_task)[-L:], tmin[task_w][-L:]))
    # 4 cross-fitted pseudo-boundaries
    q = dict(pre)
    val = np.asarray(pre["valid"], bool).copy()
    cut = int(0.6 * nt)
    val[cut:] = False
    q["valid"] = val
    fc, *_ = fit_session(q, cfg, 5, np.random.default_rng(session_seed(eid, cfg["seed"], "a44_cf")))
    Zc = (S - fc["z_mu"]) / fc["z_sd"]
    vc = sign_v(fc, Zc[:cut], np.ones(cut, bool), tb[:cut], ew_task[ew_task <= tb[cut - 1] + WIN])
    mc = window_mean(tb, Zc @ vc, ok, ew)
    sdc = float(np.nanstd(mc[task_w]))
    mc = mc / sdc
    tw_task_idx = np.flatnonzero(task_w)
    last40 = tw_task_idx[tw[tw_task_idx] >= tb[cut]]
    pb = []
    for j in range(len(last40)):
        bnd = last40[j]
        before, after = np.arange(bnd - L, bnd), np.arange(bnd, bnd + L)
        if before[0] < last40[0] or after[-1] > last40[-1]:
            continue
        pb.append({"eid": eid, "boundary_window": int(bnd),
                   "plateau": slope(mc[after], tmin[after]) - slope(mc[before], tmin[before])})
    real_plateau = slope(mc[sp_w], tsp) - slope(mc[task_w][-L:], tmin[task_w][-L:])
    pv = np.array([r["plateau"] for r in pb])
    row.update(real_plateau_cf=float(real_plateau), n_pseudo=int(len(pv)),
               pct_real_in_pseudo=float(np.mean(pv <= real_plateau)) if len(pv) else np.nan,
               spont_slope_cf=slope(mc[sp_w], tsp))
    # 5 amplitude classes
    u = pd.read_csv(ROOT / "results" / "a13" / f"units_{eid}.csv")
    Zw = window_mean(tb, Z, ok, ew)
    ts_task, ts_sp = unit_slopes(Zw[task_w], tmin[task_w]), unit_slopes(Zw[sp_w], tsp)
    for name, g in (("amp_stable", u.amp_stable.to_numpy(bool)), ("amp_unstable", ~u.amp_stable.to_numpy(bool))):
        if g.sum() >= 5:
            d = ts_task[g] / np.linalg.norm(ts_task[g])
            row[f"ratio_{name}"] = float(ts_sp[g] @ d / np.linalg.norm(ts_task[g]))
            row[f"n_{name}"] = int(g.sum())
    # 6 movement
    for k, val_w in mw.items():
        row[f"{k}_task_last10"] = float(np.nanmean(val_w[task_w][-20:]))
        row[f"{k}_spont"] = float(np.nanmean(val_w[sp_w]))
        j = idx[np.isfinite(val_w[idx])]
        row[f"{k}_corr_dmode_task"] = float(np.corrcoef(val_w[j], dm[j])[0, 1]) if len(j) > 10 else np.nan
    wins = pd.DataFrame({"eid": eid, "t_min_from_task_end": tmin, "mode_sd": m / sd_task, "mode_cf_sd": mc,
                         "n_trials": ntr, "phase": np.where(task_w, "task", np.where(sp_w, "spont", "gap")),
                         **{k: v_ for k, v_ in mw.items()}})
    return row, pb, wins


def main():
    cfg = load_config()
    OUT.mkdir(parents=True, exist_ok=True)
    pp = pd.read_csv(ROOT / "data" / "meta" / "passive_periods.csv").set_index("eid")
    mv = pd.read_csv(ROOT / "data" / "meta" / "movement0_inventory.csv").set_index("eid")
    rows, pbs, wins = [], [], []
    for s in load_frozen(cfg)["sessions"]:
        e = s["eid"]
        if e not in pp.index or not np.isfinite(pp.loc[e].get("spontaneousActivity_start", np.nan)):
            continue
        r, pb, w = session(e, pp.loc[e], mv.loc[e].to_dict() if e in mv.index else {}, cfg)
        rows.append({**r, "subject": s["subject"]})
        pbs += pb
        wins.append(w)
        print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in rows[-1].items()}, flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "sessions.csv", index=False)
    pd.DataFrame(pbs).to_csv(OUT / "pseudo_boundaries.csv", index=False)
    pd.concat(wins).to_csv(OUT / "windows.csv", index=False)
    n = len(df)
    bt = lambda k: float(binomtest(int(k), n, 0.5, alternative="greater").pvalue)
    p_trial, p_int = bt((df.trial_coef > 0).sum()), bt((df.drift_per_min > 0).sum())
    if p_trial < 0.05 and p_int >= 0.05:
        r2 = "advances per trial"
    elif p_int < 0.05 and p_trial >= 0.05:
        r2 = "advances with time"
    else:
        r2 = "not separable"
    pct = df.pct_real_in_pseudo.dropna()
    both = df.dropna(subset=["ratio_amp_stable", "ratio_amp_unstable"])
    out = {"n_sessions": n,
           "1_breakpoint": {"abrupt_sessions": int(df.abrupt.sum()), "median_breakpoint_min": float(df.breakpoint_min.median()),
                            "reading": "abrupt at task end" if df.abrupt.sum() >= 9 else "not abrupt at task end (rule)",
                            "median_slope_before": float(df.slope_before.median()), "median_slope_after": float(df.slope_after.median())},
           "2_per_trial": {"trial_coef_positive": int((df.trial_coef > 0).sum()), "p_trial": p_trial,
                           "intercept_positive": int((df.drift_per_min > 0).sum()), "p_intercept": p_int,
                           "wheel_coef_positive": int((df.wheel_coef > 0).sum()), "reading": r2,
                           "median_trials_per_window_cv": float(df.trials_per_window_cv.median())},
           "3_duration": {"median_first5": float(df.spont_slope_first5.median()), "median_full": float(df.spont_slope_full.median()),
                          "median_task_last": float(df.task_slope_last.median())},
           "4_pseudo_boundaries": {"n_sessions_with_pseudo": int(len(pct)), "median_percentile": float(pct.median()),
                                   "below_half": int((pct < 0.5).sum()),
                                   "sign_test_p": float(binomtest(int((pct < 0.5).sum()), len(pct), 0.5, alternative="greater").pvalue) if len(pct) else None,
                                   "median_spont_slope_cf": float(df.spont_slope_cf.median())},
           "5_amplitude": {"n_sessions": int(len(both)), "median_ratio_stable": float(both.ratio_amp_stable.median()),
                           "median_ratio_unstable": float(both.ratio_amp_unstable.median()),
                           "wilcoxon_p_two_sided": float(wilcoxon(both.ratio_amp_stable, both.ratio_amp_unstable).pvalue) if len(both) >= 5 else None},
           "6_movement": {k: float(df[k].median()) for k in df.columns if k.startswith(("wheel_", "me_"))}}
    (OUT / "summary.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    log_run(cfg, "72_a44_spont_followup", json.dumps({"1": out["1_breakpoint"]["reading"], "2": r2}))


if __name__ == "__main__":
    main()
