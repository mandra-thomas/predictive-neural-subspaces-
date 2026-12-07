"""FU-B3 (FOLLOWUPS_2026-12-06.md, third round): why does halving the session help the 30 s subspace relative to the
0.5 s subspace and PCA?

FU-B2's planting (Gaussian loading in z-scored coordinates, z-scored share), detection rule (majority = at least 4 of 6
plants), shares (0, 0.2, 0.5, 1, 2, 5%) and nulls (A41's 50 pseudo-priors) are used unchanged, with the registered
pipeline (fit_session_fast) refitted on every planted copy. Conditions (units per session):
  C100   the full session (1)                     = FU-B2 full_z (same loadings and plants: reproduction check)
  C75    the first and the last 75% (2, overlapping)
  C50    the two registered halves (2)              = FU-B2 half_z (reproduction check)
  C25    the four quarters (4)
  I50    interleaved halves: alternating 480-bin (4 min) chunks; unit a keeps the even chunks, unit b the odd ones (2).
         Implemented by marking the other chunks invalid, so no lagged pair crosses a seam (chunks exceed the longest
         lag); decoded trials are those whose pre-stimulus window lies in a kept chunk
  F100s  the full session planted with pseudo-priors whose blocks are half as long (block lengths 10 to 50, scale 30;
         ideal prior for that block law, scripts/44_task_identifiability.ideal_prior), with a null of 50 pseudo-priors
         of the same law; same loadings as C100 (1)
Per unit (unplanted registered fit): valid bins, decoded trials, the slow mode's share of the z-scored variance (first
column of the 30 s basis, as A41), the rank of that direction in the unit's principal components (the component with
the largest |cosine|), and the number of blocks the plants traverse (distinct runs of the pseudo block probability
over the unit's decoded trials, mean over the 6 plants); per plant, the lag-60-bin autocorrelation of the planted latent.

Usage: python scripts/83_fu_b3_segments.py --session J [--n-jobs 16]; --analyse
Outputs: results_fu/b3/{cond}/{unit}/s{share}_r{rep}.json, results_fu/b3/units/{unit}.json; summaries from --analyse.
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
from pns.pipeline import _trial_targets  # noqa: E402
from pns.prior import bayes_optimal_prior, pseudo_p_left, pseudo_sides  # noqa: E402
from pns.rrr import pca_basis  # noqa: E402
from pns.runner import load_npz  # noqa: E402
from pns.slowmode import slow_direction  # noqa: E402
from pns.transform import sqrt_counts  # noqa: E402


def _mod(name, file):
    s = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    mod = importlib.util.module_from_spec(s)
    s.loader.exec_module(mod)
    return mod


b2 = _mod("fu79", "79_fu_b2_horizon.py")
t44 = _mod("t44", "44_task_identifiability.py")

OUT = ROOT / "results_fu" / "b3"
SHARES = b2.SHARES
N_PLANT, N_NULL = 6, 50
CHUNK = 480
SHORT = dict(factor=30, min_=10, max_=50)
CONDS = ("C100", "C75", "C50", "C25", "I50", "F100s")
FRACTION = {"C100": 1.0, "C75": 0.75, "C50": 0.5, "C25": 0.25, "I50": 0.5, "F100s": 1.0}
PRIMARY = ("rrr_30s", "rrr_0.5s")


def seg_pre(pre, b0, b1):
    """Contiguous bins [b0, b1) and the trials whose pre-stimulus window lies inside them (as 76.half_pre)."""
    edges = pre["edges"]
    st = np.asarray(pre["stimOn_times"], float)
    tm = np.isfinite(st) & (st >= edges[b0] + 0.6) & (st < edges[b1])
    out = dict(pre)
    out["counts"] = pre["counts"][b0:b1]
    out["valid"] = np.asarray(pre["valid"], bool)[b0:b1]
    out["wheel_speed"] = pre["wheel_speed"][b0:b1]
    out["edges"] = edges[b0:b1 + 1]
    for k in b2.b.TRIAL_KEYS:
        out[k] = pre[k][tm]
    return out, tm


def interleaved_pre(pre, parity):
    """Full-length arrays; bins outside the kept chunks invalid; trials kept only if their pre-stimulus window lies in
    a kept chunk (both window ends' bins valid)."""
    T = len(pre["counts"])
    keep = ((np.arange(T) // CHUNK) % 2) == parity
    out = dict(pre)
    out["valid"] = np.asarray(pre["valid"], bool) & keep
    edges = pre["edges"]
    st = np.asarray(pre["stimOn_times"], float)
    ok = np.isfinite(st)
    b_lo = np.clip(np.searchsorted(edges, st - 0.6, side="right") - 1, 0, T - 1)
    b_hi = np.clip(np.searchsorted(edges, st - 0.1, side="right") - 1, 0, T - 1)
    tm = ok & out["valid"][b_lo] & out["valid"][b_hi]
    out["mask"] = np.asarray(pre["mask"], bool) & tm
    return out, tm


def plants_short(eid, n_tr, p):
    out = []
    for r in range(N_PLANT):
        rng = np.random.default_rng(session_seed(eid, r, "fu_b3_short"))
        side = pseudo_sides(n_tr, rng, **SHORT)[1]
        out.append(t44.ideal_prior(side[None], 0.8, 10, 30, 50)[0])
    rng = np.random.default_rng(session_seed(eid, 0, "fu_b3_short_null"))
    null = t44.ideal_prior(np.stack([pseudo_sides(n_tr, rng, **SHORT)[1] for _ in range(N_NULL)]), 0.8, 10, 30, 50)
    return out, null


def block_runs(eid, n_tr, tm_sel, short=False):
    """Mean over plants of the number of distinct runs of the plant's block probability over the selected trials."""
    n = []
    for r in range(N_PLANT):
        rng = np.random.default_rng(session_seed(eid, r, "fu_b3_short" if short else "a41_plant"))
        pl = pseudo_p_left(n_tr, rng, **(SHORT if short else {}))
        v = pl[tm_sel]
        n.append(int(1 + np.sum(v[1:] != v[:-1])) if len(v) else 0)
    return float(np.mean(n))


def unit_covariates(cond, unit, pre_u, tm_sel, eid, cfg, short=False):
    f = OUT / "units" / f"{cond}__{unit}.json"
    if f.exists():
        return
    pre2 = dict(pre_u)
    pre2["S_resid"] = sqrt_counts(pre_u["counts"])
    pre2["Swin_resid_pre_stim"] = sqrt_counts(pre_u["win_pre_stim"])
    fits, _, _, meta = b2.b.fit_session_fast(pre2, cfg, 5)
    valid = np.asarray(pre_u["valid"], bool)
    Z = (pre2["S_resid"] - fits["z_mu"]) / fits["z_sd"]
    v = slow_direction(fits, 60)
    zv = Z[valid]
    tot = float(np.sum(np.var(zv, 0)))
    slow_share = float(np.var(zv @ v) / tot)
    P = pca_basis(zv, min(10, zv.shape[1] - 1))
    slow_rank = int(np.argmax(np.abs(P.T @ v)) + 1)
    _, tr, _ = _trial_targets(pre2, cfg)["prior"]
    n_tr_full = len(np.asarray(tm_sel))
    sel = np.zeros(n_tr_full, bool)
    sel[np.flatnonzero(tm_sel)[tr] if len(tm_sel) != len(pre_u["side"]) else tr] = True
    rec = {"cond": cond, "unit": unit, "eid": eid, "n_valid_bins": int(valid.sum()), "n_trials": int(len(tr)),
           "slow_share": slow_share, "slow_rank_pca": slow_rank, "alpha": float(meta["alpha"]),
           "n_blocks": block_runs(eid, n_tr_full, sel, short)}
    f.write_text(json.dumps(rec))


def run_session(j, n_jobs):
    from joblib import Parallel, delayed
    cfg = load_config()
    eid = [s["eid"] for s in load_frozen(cfg)["sessions"]][j]
    pre = load_npz(ROOT / "data" / "interim" / f"{eid}.npz")
    n_tr, p = len(pre["side"]), pre["counts"].shape[1]
    T = len(pre["counts"])
    rng_n = np.random.default_rng(session_seed(eid, 0, "a41_null"))
    y_null = bayes_optimal_prior(np.stack([pseudo_sides(n_tr, rng_n)[1] for _ in range(N_NULL)]))
    pl = b2.plants(eid, n_tr, p)
    ys, ynull_s = plants_short(eid, n_tr, p)
    (OUT / "units").mkdir(parents=True, exist_ok=True)
    units = []                                   # (cond, unit, pre_u, tm, y list, y_null, loading salt)
    units.append(("C100", eid, pre, np.ones(n_tr, bool), [y for y, _ in pl], y_null, "fu_b2_z"))
    units.append(("F100s", eid, pre, np.ones(n_tr, bool), ys, ynull_s, "fu_b2_z"))
    for h in (0, 1):
        pu, tm = b2.b.half_pre(pre, h)
        units.append(("C50", f"{eid}_h{h}", pu, tm, [y for y, _ in pl], y_null, f"fu_b2_half{h}"))
    for k, (f0, f1) in enumerate(((0.0, 0.75), (0.25, 1.0))):
        pu, tm = seg_pre(pre, int(round(f0 * T)), int(round(f1 * T)))
        units.append(("C75", f"{eid}_s{k}", pu, tm, [y for y, _ in pl], y_null, f"fu_b3_c75_{k}"))
    for k in range(4):
        pu, tm = seg_pre(pre, int(round(k * T / 4)), int(round((k + 1) * T / 4)))
        units.append(("C25", f"{eid}_q{k}", pu, tm, [y for y, _ in pl], y_null, f"fu_b3_c25_{k}"))
    for par in (0, 1):
        pu, tm = interleaved_pre(pre, par)
        units.append(("I50", f"{eid}_i{par}", pu, tm, [y for y, _ in pl], y_null, f"fu_b3_i50_{par}"))
    tasks, cov_tasks = [], []
    for cond, unit, pu, tm, ylist, yn, salt in units:
        d = OUT / cond / unit
        d.mkdir(parents=True, exist_ok=True)
        full_arrays = len(pu["side"]) == n_tr
        sub = (lambda y: y) if full_arrays else (lambda y, tm=tm: y[..., tm])
        cov_tasks.append((cond, unit, pu, tm, cond == "F100s"))
        for s in SHARES:
            for r in range(N_PLANT):
                tasks.append(("half_z", unit, pu, s, r, sub(ylist[r]), b2.zdir(eid, salt, r, p), sub(yn), d))
    Parallel(n_jobs=n_jobs, verbose=3)(
        [delayed(unit_covariates)(c, u, pu, tm, eid, cfg, sh) for c, u, pu, tm, sh in cov_tasks] +
        [delayed(b2.cell)(c, u, pu, s, r, y, dr, yn, cfg, d) for c, u, pu, s, r, y, dr, yn, d in tasks])
    # plant autocorrelation at 60 bins (descriptive), full session
    acf = {}
    for nm, ylist in (("ibl", [y for y, _ in pl]), ("short", ys)):
        a = []
        for y in ylist:
            yb = px.bins_from_trials(pre, y)
            a.append(float(np.corrcoef(yb[:-60], yb[60:])[0, 1]))
        acf[nm] = a
    git = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip()
    (OUT / f"done_{eid}.json").write_text(json.dumps({"git": git, "acf60": acf,
                                                      "finished": time.strftime("%Y-%m-%d %H:%M:%S")}))


# ---------------------------------------------------------------- analysis
def analyse():
    import pandas as pd
    from scipy.stats import spearmanr, wilcoxon
    rows = []
    for cond in CONDS:
        for f in (OUT / cond).glob("*/s*.json"):
            c = json.loads(f.read_text())
            for meth in b2.METHODS:
                rows.append({"cond": cond, "unit": c["unit"], "share": c["share"], "rep": c["rep"], "method": meth,
                             "exceeds": c[meth]["exceeds"], "p": c[meth]["p"], "z_share": c["z_share"],
                             "raw_share": c["raw_share"]})
    df = pd.DataFrame(rows)
    df["eid"] = df.unit.str.split("_").str[0]
    df.to_csv(OUT / "cells.csv.gz", index=False, compression="gzip")
    units = pd.DataFrame([json.loads(f.read_text()) for f in (OUT / "units").glob("*.json")])
    out = {"n_cells": int(len(df))}
    # reproduction check against FU-B2 (C100 = full_z incl. its share-0 cells from full_raw; C50 = half_z)
    b2c = pd.read_csv(ROOT / "results_fu" / "b2" / "cells.csv.gz")
    rep = {}
    for mine, theirs in (("C100", "full_z"), ("C50", "half_z")):
        a = df[df.cond == mine][["unit", "share", "rep", "method", "exceeds"]]
        b = b2c[b2c.cond == theirs][["unit", "share", "rep", "method", "m_exceeds"]]
        j = a.merge(b, on=["unit", "share", "rep", "method"])
        rep[mine] = {"n_cells": int(len(j)), "agreement": float((j.exceeds == j.m_exceeds).mean()) if len(j) else None}
    out["reproduction"] = rep
    out["reproduction_pass"] = bool(all(v["agreement"] is not None and v["agreement"] >= 0.95 for v in rep.values()))
    pos = [s for s in SHARES if s > 0]
    cond_res = {}
    for cond, g in df.groupby("cond"):
        thr = {meth: b2.matched_threshold(gg.p.to_numpy()) for meth, gg in g[g.share == 0].groupby("method")}
        g = g.assign(exc_matched=g.p <= g.method.map(thr) + 1e-12)
        r = {"n_units": int(g.unit.nunique()), "null_rate": g[g.share == 0].groupby("method").exceeds.mean().to_dict()}
        for lab, col in (("standard", "exceeds"), ("matched", "exc_matched")):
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
            steps = (pos.index(rs[PRIMARY[1]]) if np.isfinite(rs[PRIMARY[1]]) else len(pos)) - \
                    (pos.index(rs[PRIMARY[0]]) if np.isfinite(rs[PRIMARY[0]]) else len(pos))
            r[lab] = {"recovery_strength": rs, "steps_30s_lower": int(steps), "n_pos": int((dl > 0).sum()),
                      "n_neg": int((dl < 0).sum()), "wilcoxon_p_greater": pw,
                      "advantage": bool(steps >= 1 and pw < 0.05),
                      "table": summ.pivot(index="method", columns="share", values="n_majority").to_dict()}
        cond_res[cond] = r
    out["conditions"] = cond_res
    adv = {c: cond_res[c]["standard"]["advantage"] for c in cond_res}
    # per-unit advantage: plant-level detections 30 s minus 0.5 s (and minus PCA) over the positive shares
    pu = df[df.share > 0].groupby(["cond", "unit", "method"]).exceeds.sum().unstack("method").reset_index()
    pu["delta"] = pu["rrr_30s"] - pu["rrr_0.5s"]
    pu["delta_pca"] = pu["rrr_30s"] - pu["pca"]
    pu = pu.merge(units, on=["cond", "unit"], how="left")
    pu["eid"] = pu.unit.str.split("_").str[0]
    pu["fraction"] = pu.cond.map(FRACTION)
    pu.to_csv(OUT / "units_delta.csv", index=False)
    ses = pu.groupby(["cond", "eid"]).delta.mean().unstack("cond")
    out["median_session_delta"] = ses.median().to_dict()
    out["unit_descriptives"] = pu.groupby("cond")[["n_valid_bins", "n_trials", "n_blocks", "slow_share",
                                                   "slow_rank_pca"]].median().to_dict()
    d_fc = (ses["F100s"] - ses["C100"]).dropna()
    f_two = float(wilcoxon(d_fc).pvalue) if np.any(d_fc != 0) else 1.0
    f_less = float(wilcoxon(d_fc, alternative="less").pvalue) if np.any(d_fc != 0) else 1.0
    out["F100s_vs_C100"] = {"median_diff": float(d_fc.median()), "p_two_sided": f_two, "p_less": f_less}
    cont = pu[pu.cond.isin(["C25", "C50", "C75", "C100"])]
    ci = pu[pu.cond.isin(["C25", "C50", "C75", "C100", "I50"])]
    sp = lambda a, b: tuple(float(x) for x in spearmanr(a, b))  # noqa: E731
    out["spearman"] = {"delta_vs_fraction_contiguous": sp(cont.delta, cont.fraction),
                       "delta_vs_log_bins": sp(ci.delta, np.log(ci.n_valid_bins)),
                       "delta_vs_blocks": sp(ci.delta, ci.n_blocks),
                       "delta_vs_slow_share": sp(ci.delta, ci.slow_share)}
    S = out["spearman"]
    a_ok = adv.get("I50", False) and not adv.get("C100", False) and f_two >= 0.05
    b_ok = f_less < 0.05 and not adv.get("I50", False) and S["delta_vs_blocks"][0] < 0 and S["delta_vs_blocks"][1] < 0.05
    c_ok = (not adv.get("I50", False)) and S["delta_vs_fraction_contiguous"][0] < 0 and \
        S["delta_vs_fraction_contiguous"][1] < 0.05 and S["delta_vs_slow_share"][0] < 0 and \
        S["delta_vs_slow_share"][1] < 0.05 and f_two >= 0.05
    out["mechanisms"] = {"a_bins_estimation_noise": bool(a_ok), "b_number_of_blocks": bool(b_ok),
                         "c_drift_share": bool(c_ok)}
    out["reading"] = [k for k, v in out["mechanisms"].items() if v] or ["none of the three mechanisms is supported"]
    out["advantage_by_condition"] = adv
    (OUT / "summary.json").write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps({k: out[k] for k in ("reproduction", "advantage_by_condition", "median_session_delta",
                                          "F100s_vs_C100", "spearman", "mechanisms", "reading")}, indent=1, default=float))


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
