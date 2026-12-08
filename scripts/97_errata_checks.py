"""Checks for the errata revision (8 December 2026, post hoc). No new experiment: each check reads saved results and
recomputes a value the report quotes, so that it has a saved source.

  upper_p    Fitted per-plant detection probability (A41, results_sim/a41/plant_cells.csv) at the upper ends of the
             session-bootstrap intervals of both planted-share equivalents of the prior-associated variance
             (results/restructure_2026-12-07/summary.json, calib), for the unfloored probit and for the probit with
             its floor fixed at the detection rule's null rate, fitted exactly as in scripts/94 check_floor.
  mouse30    Group-level detection of the injections by the 30 s subspace: per mouse, the mean over sessions and plants
             of the corrected 30 s plant score at each share; one-sided Wilcoxon over the 13 mice (> 0), mice positive.
             Distinct from the P2 horizon contrast (scripts/96 a41_p2).
  calib      Sessions whose cross-validated planted-share equivalent is at least 0.3%: the equivalent
             (results/restructure_2026-12-07/calib_sessions.csv), the number of the session's three 30 s plants
             detected at 0.2%, 0.5% and 1%, and the real prior's registered 30 s null percentile and p
             (results/stats/d5/session_scores.csv; detection means percentile above 0.95).
  h2         Confirmatory H2: median slope over mice (results_a21_pool/confirm.json) and the implied change across the
             0.5 to 60 s range (slope times log2(120) doublings; the median scales exactly).

Run: nice -n 10 /opt/miniconda3/envs/pns/bin/python scripts/97_errata_checks.py
Output: results/review_checks_2026-12-07/errata_2026-12-08.json
"""
import importlib.util as iu
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "review_checks_2026-12-07"
spec = iu.spec_from_file_location("fc94", ROOT / "scripts" / "94_final_checks.py")
fc94 = iu.module_from_spec(spec)
spec.loader.exec_module(fc94)
SUBJ = fc94.SUBJ


def check_upper_p():
    g = float(json.loads((ROOT / "results/audit_2026-12-07/summary.json").read_text())["fpr"]["rate_50_nulls"])
    cal = json.loads((ROOT / "results/restructure_2026-12-07/summary.json").read_text())["calib"]
    pts = {"cv_upper": cal["cv"]["boot95_eq"][1], "ins_upper": cal["ins"]["boot95_eq"][1]}
    c = pd.read_csv(ROOT / "results_sim/a41/plant_cells.csv")
    c = c[c.share > 0].copy()
    x = np.log10(c.share.to_numpy())
    out = {"floor": g, "points_planted_share": pts}
    for m in ("rrr_30s", "rrr_0.5s", "pca"):
        y = c[f"{m}_exceeds"].astype(float).to_numpy()
        a, b = fc94._floor_fit(y, x, g)
        a0, b0 = fc94._plain_fit(y, x)
        out[m] = {f"{kind}_p_at_{k}": float(v) for k, p in pts.items() for kind, v in
                  (("floored", g + (1 - g) * stats.norm.cdf(a + b * np.log10(p))),
                   ("plain", stats.norm.cdf(a0 + b0 * np.log10(p))))}
    return out


def check_mouse30():
    c = pd.read_csv(ROOT / "results_sim/a41/plant_cells.csv")
    c["subject"] = c.eid.map(SUBJ)
    out = {}
    for s, g in c.groupby("share"):
        mm = g.groupby(["subject", "eid"]).rrr_30s_corrected.mean().groupby("subject").mean()
        out[f"{s:g}"] = {"median_over_mice": float(mm.median()), "n_positive": int((mm > 0).sum()),
                         "n_mice": int(len(mm)),
                         "wilcoxon_p_one_sided": float(stats.wilcoxon(mm, alternative="greater").pvalue)}
    return out


def check_calib():
    cs = pd.read_csv(ROOT / "results/restructure_2026-12-07/calib_sessions.csv")
    pc = pd.read_csv(ROOT / "results_sim/a41/plant_cells.csv")
    sc = pd.read_csv(ROOT / "results/stats/d5/session_scores.csv")
    sc = sc[(sc.variable == "prior") & (sc.feature_set == "rrr_60")]
    out = []
    for _, r in cs[cs.eq_cv >= 0.003].sort_values("eq_cv", ascending=False).iterrows():
        p = pc[pc.eid == r.eid]
        real = sc[sc.eid == r.eid].iloc[0]
        out.append({"eid": r.eid, "subject": r.subject, "eq_cv": float(r.eq_cv), "eq_ins": float(r.eq_ins),
                    "plants_detected_30s": {f"{s:g}": int(p[p.share == s].rrr_30s_exceeds.sum())
                                            for s in (0.002, 0.005, 0.01)},
                    "n_plants_per_share": int((p.share == 0.005).sum()),
                    "real_prior_30s_percentile": float(real.percentile), "real_prior_30s_p": float(real.p)})
    return out


def check_h2():
    conf = json.loads((ROOT / "results_a21_pool/confirm.json").read_text())
    m = float(conf["H2"]["mouse_median"])
    return {"mouse_median_slope_per_doubling": m, "n_doublings_0p5_to_60s": float(np.log2(120)),
            "implied_change_0p5_to_60s": m * float(np.log2(120)),
            "n_predicted_sign": conf["H2"]["n_predicted_sign"], "p_holm": conf["H2"]["p_holm"]}


if __name__ == "__main__":
    out = {"upper_p": check_upper_p(), "mouse30": check_mouse30(), "calib": check_calib(), "h2": check_h2()}
    (OUT / "errata_2026-12-08.json").write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=2))
