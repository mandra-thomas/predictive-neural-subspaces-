"""Post hoc checks from the 7 December adversarial audit (reports/audit_2026-12-07.md).

Every number the course report cites from the audit is computed here from saved outputs or stored fits; nothing is
refitted except the registered P3 decoder (same fits, windows, trials, folds and penalty) with choice added. Light:
runs in under a minute on one thread. Output: results/audit_2026-12-07/summary.json and p3_sessions.csv.

Checks
  p3      Registered P3 window: share of trials with movement onset inside it, share correct; side and choice AUC from
          the stored rank-5 subspaces at 0.5 s and 30 s; side AUC gained over a choice-only model; error-trial AUC of
          the registered side decoder (side and choice disagree). Real scores only (no pseudo-session correction).
  priorV  Session-bootstrap 95% interval of the median prior-associated variance (A41 params.csv) and the
          per-cell SD of the planted-variance estimate at planted share zero (A41 plant_cells.csv).
  fub     FU-B part 1, the prior's own loading, 30 s rank 5: linear interpolation of majority detection (16 of 32
          halves) in budget units.
  gate    A21 gate: prior-slope rejection rates with a real prior with and without drift, and with no prior.
  a36     Share of non-trivial, finite overlap cells in which random subspaces reach 0.5 at the exact boundary.
  a44     Session-time mode: per-window change regressed on centred trial counts (the A44 time term is then the mean
          change); per-trial against per-minute model fit; hinge breakpoints at the search limit.
  beh     Behaviour (A22): stimulus memory alone against the ideal prior alone, per session.
  fpr     Nominal per-plant false-positive rate of "real > np.quantile(50 nulls, 0.95)" under exchangeability.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from pns.decode import _standardize, auc_cv, auc_score, logistic_fit  # noqa: E402
from pns.lagged import contiguous_folds  # noqa: E402
from pns.pipeline import window_S  # noqa: E402
from pns.transform import ZScore  # noqa: E402

OUT = ROOT / "results" / "audit_2026-12-07"


def mouse_wilcoxon(df, col, alternative="greater"):
    m = df.groupby("subject")[col].mean()
    return float(stats.wilcoxon(m, alternative=alternative).pvalue), int((m > 0).sum()), int(len(m))


def check_p3():
    fz = json.loads((ROOT / "data/meta/frozen.json").read_text())
    subj = {s["eid"]: s["subject"] for s in fz["sessions"]}
    rows = []
    for e, s in subj.items():
        pre = dict(np.load(ROOT / f"data/interim/{e}.npz", allow_pickle=True))
        fits = dict(np.load(ROOT / f"results/subspaces/{e}_d5.npz", allow_pickle=True))
        W = ZScore(fits["z_mu"], fits["z_sd"]).transform(window_S(pre, "post_stim"))
        mask = pre["mask"].astype(bool)
        c = np.nan_to_num(pre["contrast"])
        fin = ~np.any(np.isnan(pre["win_post_stim"]), 1)
        ch = pre["choice"]
        tr = np.arange(len(mask))[mask & fin & (c > 0) & np.isin(ch, (-1, 1))]
        folds = contiguous_folds(len(tr), 5)
        side, choice = pre["side"][tr], ch[tr]
        rt = (pre["firstMovement_times"] - pre["stimOn_times"])[tr]
        corr = choice == side
        r = {"eid": e, "subject": s, "n_trials": len(tr), "n_error": int((~corr).sum()),
             "move_in_window": float(np.nanmean((rt >= 0) & (rt < 0.5))), "correct": float(corr.mean())}
        y = (side > 0).astype(float)
        for lag, name in ((1, "0.5s"), (60, "30s")):
            F = W[tr] @ fits[f"Vin_full_{lag}"]
            r[f"side_{name}"] = auc_cv(F, side, folds, 1.0)
            r[f"choice_{name}"] = auc_cv(F, choice, folds, 1.0)
            r[f"sidegain_{name}"] = (auc_cv(np.column_stack([choice, F]), side, folds, 1.0)
                                     - auc_cv(choice[:, None], side, folds, 1.0))
            sc = np.full(len(tr), np.nan)
            for a, b in folds:
                Xa, Xb = _standardize(F[a], F[b])
                w, c0 = logistic_fit(Xa, y[a], 1.0)
                sc[b] = Xb @ w + c0
            err = ~corr
            r[f"side_error_auc_{name}"] = (auc_score(y[err], sc[err])
                                           if err.sum() > 5 and len(set(y[err])) > 1 else np.nan)
            r[f"side_correct_auc_{name}"] = auc_score(y[corr], sc[corr])
        rows.append(r)
    d = pd.DataFrame(rows)
    d.to_csv(OUT / "p3_sessions.csv", index=False)
    out = {"median_move_in_window": float(d.move_in_window.median()), "median_correct": float(d.correct.median())}
    for k in ("side", "choice", "sidegain"):
        d[f"{k}_drop"] = d[f"{k}_0.5s"] - d[f"{k}_30s"]
        p, npos, n = mouse_wilcoxon(d, f"{k}_drop")
        out[k] = {"mouse_mean_0.5s": float(d.groupby("subject")[f"{k}_0.5s"].mean().mean()),
                  "mouse_mean_30s": float(d.groupby("subject")[f"{k}_30s"].mean().mean()),
                  "drop_p_one_sided": p, "mice_drop_positive": npos, "n_mice": n}
    e = d.dropna(subset=["side_error_auc_0.5s"])
    out["error_trials_0.5s"] = {"n_sessions": int(len(e)), "below_half": int((e["side_error_auc_0.5s"] < 0.5).sum()),
                                "median_error_auc": float(e["side_error_auc_0.5s"].median()),
                                "median_correct_auc": float(e["side_correct_auc_0.5s"].median())}
    return out


def check_prior_v():
    v = pd.read_csv(ROOT / "results_sim/a41/params.csv")["V_prior_share"].to_numpy()
    rng = np.random.default_rng(20261207)
    boot = np.array([np.median(rng.choice(v, len(v))) for _ in range(20000)])
    cells = pd.read_csv(ROOT / "results_sim/a41/plant_cells.csv")
    z = cells[cells.share == 0]
    return {"median": float(np.median(v)), "mean": float(v.mean()), "n_positive": int((v > 0).sum()), "n": len(v),
            "boot95_median": [float(x) for x in np.percentile(boot, [2.5, 97.5])],
            "share0_sd_V_planted_share": float(z.V_planted_share.std()), "n_share0_cells": int(len(z))}


def check_fub():
    s = pd.read_csv(ROOT / "results_fu/loadings/part1_summary.csv")
    g = s[(s.loading == "prior_est") & (s.method == "rrr_30s|d5")].sort_values("share_z")
    half = g.n_units.iloc[0] / 2
    i = int(np.flatnonzero(g.n_majority.to_numpy() >= half)[0])
    lo, hi = g.iloc[i - 1], g.iloc[i]
    f = (half - lo.n_majority) / (hi.n_majority - lo.n_majority)
    v = lo.median_V_share + f * (hi.median_V_share - lo.median_V_share)
    return {"grid_lo": [float(lo.share_z), int(lo.n_majority), float(lo.median_V_share)],
            "grid_hi": [float(hi.share_z), int(hi.n_majority), float(hi.median_V_share)],
            "interp_V_share_at_half": float(v)}


def check_gate():
    g = pd.read_csv(ROOT / "results_a21_sim/gate_rates.csv")
    g = g[(g.target == "prior") & g.cell.isin(["nodrift", "lowrank_x1", "null", "mem6"])]
    return {f"{r.cell}|{r.metric}": {"rate_cca_nr": r.rate_cca_nr, "median_cca_nr": r.median_cca_nr,
                                     "rate_rrr_raw": r.rate_rrr, "median_rrr_raw": r.median_rrr,
                                     "rate_rrr_nr": r.rate_rrr_nr, "median_rrr_nr": r.median_rrr_nr}
            for r in g.itertuples()}


def check_a36():
    d = pd.read_csv(ROOT / "results_sim/a36/cells.csv")
    x = d[(~d.trivial_k_ge_K) & np.isfinite(d.exact_log10_boundary) & np.isfinite(d.rule_log10_boundary)
          & (d.cos01 > 0) & d.method.isin(["rrr", "cca"])]
    out = {}
    for m, g in x.groupby("method"):
        out[m] = {"n": int(len(g)), "chance_q95_ge_half": int((g.chance_q95_at_boundary >= 0.5).sum())}
    nd3 = d[(~d.trivial_k_ge_K) & d.design.isin(["nd3_c0", "nd3_c0.5"]) & d.diff_exact_minus_rule.notna()]
    out["rule_optimistic_nd3"] = {m: {"n_above_0.01": int((g.diff_exact_minus_rule > 0.01).sum()),
                                      "max": float(g.diff_exact_minus_rule.max())}
                                  for m, g in nd3.groupby("method")}
    return out


def check_a44():
    w = pd.read_csv(ROOT / "results/a44/windows.csv")
    rows = []
    for eid, g in w.groupby("eid", sort=False):
        t = g[g.phase == "task"]
        m, n = t.mode_sd.to_numpy(), t.n_trials.to_numpy()
        dm, n0 = np.diff(m), n[:-1]
        ok = np.isfinite(dm)
        dm, n0 = dm[ok], n0[ok]
        rss_min = ((dm - dm.mean()) ** 2).sum()
        k = (n0 @ dm) / (n0 @ n0)
        rss_tr = ((dm - k * n0) ** 2).sum()
        rows.append({"eid": eid, "per_trial_better": bool(rss_tr < rss_min)})
    d = pd.DataFrame(rows)
    s = pd.read_csv(ROOT / "results/a44/sessions.csv")
    return {"n_sessions": int(len(d)), "per_trial_model_better": int(d.per_trial_better.sum()),
            "breakpoints_at_search_limit": int(np.isclose(s.breakpoint_min, -10.0).sum()),
            "n_breakpoints": int(s.breakpoint_min.notna().sum())}


def check_beh():
    d = pd.read_csv(ROOT / "results_a22_pool/behaviour.csv").drop_duplicates("eid")
    x = d.beh_ll_stim - d.beh_ll_ideal
    best = d[["beh_ll_stim", "beh_ll_act", "beh_ll_both"]].max(1)
    return {"n_sessions": int(len(d)), "stim_beats_ideal": int((x > 0).sum()), "median_stim_minus_ideal": float(x.median()),
            "choice_beats_ideal": int((d.beh_ll_act > d.beh_ll_ideal).sum()),
            "best_beats_ideal": int((best > d.beh_ll_ideal).sum())}


def check_fpr():
    rng = np.random.default_rng(7)
    x = rng.standard_normal((200000, 51))
    return {"rate_50_nulls": float(np.mean(x[:, 0] > np.quantile(x[:, 1:], 0.95, axis=1))),
            "binom_p_5_of_48": float(stats.binomtest(5, 48, 0.067, alternative="greater").pvalue)}


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    res = {"p3": check_p3(), "priorV": check_prior_v(), "fub": check_fub(), "gate": check_gate(),
           "a36": check_a36(), "a44": check_a44(), "beh": check_beh(), "fpr": check_fpr()}
    (OUT / "summary.json").write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps(res, indent=1, default=float))
