"""A32 (exploratory; AMENDMENTS.md, "Follow-ups A30 to A35"): does the session-time mode continue through the
spontaneous period recorded after the task?

Per original MOs session with a passive-period table (data/meta/passive_periods.csv): the A13 full-session spikes of
the analysed units (checked against the registered counts), binned at the registered bin size over the spontaneous
period, sqrt-transformed and z-scored with the task's statistics; the registered d = 5 fit (results/subspaces).
Measures (spontaneous period; and every task stretch of the same number of 30 s windows, slid by one window):
  slope        slope per minute of the slow-mode projection (30 s windows) / SD of the task's window values
  unit_cons    Spearman across units of per-unit z-activity slopes (stretch) vs per-unit slopes over the whole task
  carry        corr(decoded, actual elapsed time) within the stretch, decoder = ridge on the task bins (30 s subspace)
Writes results/a32/sessions.csv, task_windows.csv and summary.json.
"""
import json

import numpy as np
import pandas as pd
from scipy.stats import binomtest, spearmanr

from pns.binning import bin_edges, bin_spikes
from pns.config import ROOT, load_config, load_frozen
from pns.runner import load_npz, log_run
from pns.slowmode import WIN_S, bin_centres, slow_mode, window_edges, window_means
from pns.transform import sqrt_counts

OUT = ROOT / "results" / "a32"
LAG = 60


def unit_slopes(Wm, tmin):
    ok = np.isfinite(Wm).all(1)
    if ok.sum() < 4:
        return np.full(Wm.shape[1], np.nan)
    t = tmin[ok] - tmin[ok].mean()
    return (t @ (Wm[ok] - Wm[ok].mean(0))) / (t @ t)


def slope(x, tmin):
    ok = np.isfinite(x)
    return float(np.polyfit(tmin[ok], x[ok], 1)[0]) if ok.sum() >= 4 else np.nan


def ridge_fit(X, y, alpha):
    mu, ym = X.mean(0), y.mean()
    Xc = X - mu
    b = np.linalg.solve(Xc.T @ Xc + alpha * np.eye(X.shape[1]), Xc.T @ (y - ym))
    return lambda Z: (Z - mu) @ b + ym


def session(eid, pp, cfg):
    pre = load_npz(ROOT / "data" / "interim" / f"{eid}.npz")
    a = np.load(ROOT / "data" / "interim" / "a13" / f"{eid}.npz")
    fz = dict(np.load(ROOT / "results" / "subspaces" / f"{eid}_d5.npz"))
    p = pre["counts"].shape[1]
    ut, ui = a["unit_t"], a["unit_idx"].astype(np.int64)
    chk = bin_spikes(ut, ui, p, pre["edges"])
    assert np.array_equal(chk, pre["counts"]), f"{eid}: A13 spikes do not reproduce the registered counts"
    bin_s = cfg["binning"]["bin_s"]
    S = sqrt_counts(pre["counts"])
    valid = np.asarray(pre["valid"], bool)
    sw, v, sign = slow_mode(pre, fz, S, LAG)
    sd_task = float(np.nanstd(sw))
    Z = (S - fz["z_mu"]) / fz["z_sd"]
    ew = window_edges(pre)
    tb = bin_centres(pre)
    Zw = window_means(tb, Z, valid, ew)                                   # task windows x units
    tw_min = (0.5 * (ew[:-1] + ew[1:]) - ew[0]) / 60
    task_unit = unit_slopes(Zw, tw_min)
    # decoder on task bins
    V = fz[f"Vin_full_{LAG}"]
    y = tb - pre["edges"][0]
    dec = ridge_fit(Z[valid] @ V, y[valid], cfg["decode"]["ridge_alpha"])
    # spontaneous period
    t0, t1 = pp["spontaneousActivity_start"], pp["spontaneousActivity_stop"]
    es = bin_edges(t0, t1, bin_s)
    Ss = sqrt_counts(bin_spikes(ut, ui, p, es))
    Zs = (Ss - fz["z_mu"]) / fz["z_sd"]
    tbs = 0.5 * (es[:-1] + es[1:])
    ews = t0 + np.arange(0, (t1 - t0) - WIN_S + 1e-9, WIN_S)
    ews = np.r_[ews, ews[-1] + WIN_S]
    okb = np.ones(len(tbs), bool)
    sws = window_means(tbs, Zs @ v, okb, ews)
    Zsw = window_means(tbs, Zs, okb, ews)
    tws = (0.5 * (ews[:-1] + ews[1:]) - ews[0]) / 60
    nW = len(sws)
    ys = tbs - pre["edges"][0]
    row = {"eid": eid, "p": int(p), "n_windows_spont": int(nW), "gap_min": float((t0 - pre["edges"][-1]) / 60),
           "slope": slope(sws, tws) / sd_task,
           "unit_cons": float(spearmanr(unit_slopes(Zsw, tws), task_unit, nan_policy="omit").statistic),
           "carry": float(np.corrcoef(dec(Zs @ V), ys)[0, 1]),
           "task_slope_whole": slope(sw, tw_min) / sd_task,
           "level_spont_minus_taskend_sd": float((np.nanmean(sws) - np.nanmean(sw[-nW:])) / sd_task)}
    # within-task stretches of the same length
    tr_rows = []
    for s0 in range(0, len(sw) - nW + 1):
        sl = slice(s0, s0 + nW)
        if np.isfinite(sw[sl]).sum() < max(4, nW // 2):
            continue
        b = (tb >= ew[s0]) & (tb < ew[s0 + nW]) & valid
        tr_rows.append({"eid": eid, "start_window": s0, "slope": slope(sw[sl], tw_min[sl]) / sd_task,
                        "unit_cons": float(spearmanr(unit_slopes(Zw[sl], tw_min[sl]), task_unit, nan_policy="omit").statistic),
                        "carry": float(np.corrcoef(dec(Z[b] @ V), y[b])[0, 1]) if b.sum() > 10 else np.nan})
    return row, tr_rows


def main():
    cfg = load_config()
    OUT.mkdir(parents=True, exist_ok=True)
    pp = pd.read_csv(ROOT / "data" / "meta" / "passive_periods.csv").set_index("eid")
    rows, trw = [], []
    for s in load_frozen(cfg)["sessions"]:
        e = s["eid"]
        if e not in pp.index or not np.isfinite(pp.loc[e].get("spontaneousActivity_start", np.nan)):
            continue
        r, t = session(e, pp.loc[e], cfg)
        rows.append({**r, "subject": s["subject"]})
        trw += t
        print(rows[-1], flush=True)
    df, tw = pd.DataFrame(rows), pd.DataFrame(trw)
    df.to_csv(OUT / "sessions.csv", index=False)
    tw.to_csv(OUT / "task_windows.csv", index=False)
    n = len(df)
    ref = tw.groupby("eid")[["slope", "unit_cons", "carry"]].median()
    below = int((df.set_index("eid").unit_cons < ref.unit_cons.reindex(df.eid)).sum())
    sg = {m: float(binomtest(int((df[m] > 0).sum()), n, 0.5, alternative="greater").pvalue) for m in ("slope", "unit_cons", "carry")}
    if sg["slope"] < 0.05 and sg["unit_cons"] < 0.05:
        reading = "the mode continues outside the task"
    elif sg["slope"] >= 0.05 and sg["unit_cons"] >= 0.05 and below >= 10:
        reading = "it does not continue"
    else:
        reading = "mixed"
    out = {"n_sessions": n, "n_mice": int(df.subject.nunique()),
           "positive": {m: int((df[m] > 0).sum()) for m in ("slope", "unit_cons", "carry")},
           "sign_test_p": sg, "median": {m: float(df[m].median()) for m in ("slope", "unit_cons", "carry", "task_slope_whole")},
           "task_stretch_median_of_medians": {m: float(ref[m].median()) for m in ref},
           "sessions_unit_cons_below_task_median": below, "reading": reading}
    (OUT / "summary.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    log_run(cfg, "60_spont_A32", reading)


if __name__ == "__main__":
    main()
