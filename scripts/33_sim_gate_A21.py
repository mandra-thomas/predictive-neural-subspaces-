"""A21 Stage 3 (post hoc relative to the registered study; prospectively documented): simulation gate.

Simulated sessions from the A18 simulator (16 recorded MOs tasks, A18 calibrated gains) are run through the A21
session runner (pns.a21.analyse_session). From the per-session horizon slopes, the H1 test (one-sided Wilcoxon over
pseudo-mice of the corrected prior slope under O-CCA-nr) is applied to 1,000 resampled datasets of the pool's size,
for each prior metric (D0, D1, D2, CAP). Rules (fixed in AMENDMENTS.md, A21, before this script was run):
  G0  condition nodrift: O-RRR H1 rejection rate (alpha 0.0167) >= 0.9 for at least one metric
  G1  a metric is eligible if the O-CCA-nr H1 false-positive rate (alpha 0.05) is <= 0.07 in each of
      mem1_strong, mem6 and null
  selection: the eligible metric with the highest O-CCA-nr H1 power (alpha 0.0167) in lowrank_x1 (ties: perunit_x1,
      then the smaller median null interquartile range)
  stop rules: G0 fails -> H1 and H3 stopped; no eligible metric -> the metric with the lowest maximum false-positive
      rate is used and H1/H3 readings are capped at "inconclusive"

Stages: perunit_cal (recalibrate the per-unit regime's prior gain to the recorded full-population prior score),
        sweep (6 conditions x 64 seeds), gate (rates, selection) -> results_a21_sim/
"""
import argparse
import os
import importlib.util
import json
import time

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from scipy.stats import wilcoxon

from pns.a21 import analyse_session
from pns.config import ROOT, load_config
from pns.runner import log_run

# Output-folder suffix for the post hoc fixed rerun (PNS_A21_SUFFIX=_fixed); empty for the committed A21 run.
SUF = os.environ.get("PNS_A21_SUFFIX", "")

OUT = ROOT / f"results_a21_sim{SUF}"
SEEDS = list(range(2100, 2164))                     # 64 seeds: task (seed - 2100) mod 16, 4 per task
CAL_SEEDS = list(range(900, 916))                   # the A18 calibration seeds
N_RESAMPLE = 1000
ALPHA_POWER, ALPHA_FPR = 0.05 / 3, 0.05
METRICS = ("D0", "D1", "D2", "CAP")


def _a18():
    spec = importlib.util.spec_from_file_location("a18", ROOT / "scripts" / "26_sim_A18.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def conditions(perunit_prior_gain: float | None) -> dict:
    cal = json.loads((ROOT / "results" / "a18" / "calibration.json").read_text())
    mem = json.loads((ROOT / "results" / "a20" / "memory_calibration.json").read_text())
    lr, pu = cal["lowrank"]["params"], cal["per_unit"]["params"]
    c = {"nodrift": ("lowrank", {**lr, "drift_gain": 0.0}),
         "lowrank_x1": ("lowrank", dict(lr)),
         "perunit_x1": ("per_unit", {**pu, "prior_gain": perunit_prior_gain or pu["prior_gain"]}),
         "mem1_strong": ("lowrank", dict(cal["neg_history_strong"]["params"])),
         "mem6": ("lowrank", {**lr, "prior_gain": 0.0, "history_gain": float(mem["tau_6"]["history_gain"]),
                              "history_tau": 6.0, "history_k": 20}),
         "null": ("lowrank", {**lr, "prior_gain": 0.0, "history_gain": 0.0})}
    return c


def sim_job(cell, mode, params, seed, cfg, a18):
    t0 = time.time()
    fixed = {k: v for k, v in a18.FIXED.items() if k not in params}
    eid, task, rates = a18.task_of((seed - SEEDS[0]) % 16, cfg)
    from pns.pipeline import preprocess_session
    from pns.synth import simulate_session
    sim = simulate_session(seed=seed, task=task, unit_rates_hz=rates, drift_mode=mode, **fixed, **params)
    pre = preprocess_session(sim["spike_times"], sim["spike_clusters"], sim["n_units"], sim["trials"], sim["mask"],
                             sim["wheel_t"], sim["wheel_v"], cfg)
    out = analyse_session(pre, cfg, np.random.default_rng([seed, 2121]))
    tag = {"cell": cell, "seed": seed, "task_eid": eid}
    sl = out["slopes"].assign(**tag)
    sc = out["scores"].assign(**tag)
    meta = {**tag, **{k: v for k, v in out["meta"].items() if k != "alpha"},
            **{f"alpha_{k}": v for k, v in out["meta"]["alpha"].items()}, "seconds": time.time() - t0}
    return sl, sc, meta


def stage_perunit_cal(cfg, n_jobs):
    a18 = _a18()
    cal = json.loads((ROOT / "results" / "a18" / "calibration.json").read_text())
    target = cal["target"]["full_prior_corr"]
    params = dict(cal["per_unit"]["params"])
    trace = []
    for it in range(5):                                 # at most 4 updates
        rows = Parallel(n_jobs=n_jobs)(delayed(a18.cal_job)(s, params, "per_unit", cfg) for s in CAL_SEEDS)
        cur = float(np.median([r["full_prior_corr"] for r in rows]))
        trace.append({"iter": it, "prior_gain": params["prior_gain"], "full_prior_corr_median": cur,
                      "ratio": cur / target})
        print(trace[-1])
        if abs(cur / target - 1) <= 0.10 or it == 4:
            break
        params["prior_gain"] *= 2.0 if cur <= 0 else (target / cur) ** (0.5 * 0.7)   # the A18 update rule
    res = {"target": target, "trace": trace, "prior_gain": params["prior_gain"],
           "accepted": bool(abs(trace[-1]["ratio"] - 1) <= 0.25)}
    OUT.mkdir(exist_ok=True)
    (OUT / "perunit_calibration.json").write_text(json.dumps(res, indent=1))
    log_run(cfg, "33_sim_gate_A21 perunit_cal", f"A21: per-unit prior gain {params['prior_gain']:.3f}, "
                                                f"ratio {trace[-1]['ratio']:.2f}")


def stage_sweep(cfg, n_jobs):
    a18 = _a18()
    pc = OUT / "perunit_calibration.json"
    pg = json.loads(pc.read_text())["prior_gain"] if pc.exists() else None
    jobs = [(c, m, p, s) for c, (m, p) in conditions(pg).items() for s in SEEDS]
    res = Parallel(n_jobs=n_jobs, verbose=5)(delayed(sim_job)(c, m, p, s, cfg, a18) for c, m, p, s in jobs)
    OUT.mkdir(exist_ok=True)
    pd.concat([r[0] for r in res]).to_parquet(OUT / "sim_slopes.parquet")
    pd.concat([r[1] for r in res]).to_parquet(OUT / "sim_scores.parquet")
    pd.DataFrame([r[2] for r in res]).to_csv(OUT / "sim_meta.csv", index=False)
    log_run(cfg, "33_sim_gate_A21 sweep", f"A21 sweep: {len(jobs)} simulated sessions")


def corrected_slopes(sl: pd.DataFrame) -> pd.DataFrame:
    """Per (cell, seed, objective, target, metric): real slope minus the median pseudo slope, and the H3 difference
    (cca_nr minus rrr) corrected the same way on the paired pseudo slopes."""
    rows = []
    for key, g in sl.groupby(["cell", "seed", "target", "metric"]):
        piv = g.pivot_table(index="pseudo_id", columns="objective", values="slope")
        out = {"cell": key[0], "seed": key[1], "target": key[2], "metric": key[3]}
        for obj in piv.columns:
            v = piv[obj].to_numpy()
            out[obj] = v[0] - np.median(v[1:])
        if {"cca_nr", "rrr"} <= set(piv.columns):
            dd = (piv["cca_nr"] - piv["rrr"]).to_numpy()
            out["h3"] = dd[0] - np.median(dd[1:])
        rows.append(out)
    return pd.DataFrame(rows)


def rejection_rate(x: np.ndarray, n: int, alpha: float, rng, sign: int = 1) -> float:
    x = sign * np.asarray(x)[np.isfinite(x)]
    rej = 0
    for _ in range(N_RESAMPLE):
        s = rng.choice(x, n, replace=True)
        rej += wilcoxon(s, alternative="greater").pvalue < alpha
    return rej / N_RESAMPLE


def stage_gate(cfg):
    pool = json.loads((ROOT / "data_pool" / "meta" / "pool.json").read_text())
    n_mice = pool["summary"]["n_mice"]
    cs = corrected_slopes(pd.read_parquet(OUT / "sim_slopes.parquet"))
    scores = pd.read_parquet(OUT / "sim_scores.parquet")
    rng = np.random.default_rng(2121)
    rates = []
    for (cell, target, metric), g in cs.groupby(["cell", "target", "metric"]):
        sign = -1 if target == "side" else 1
        alpha = ALPHA_POWER if cell in ("nodrift", "lowrank_x1", "perunit_x1") else ALPHA_FPR
        row = {"cell": cell, "target": target, "metric": metric, "alpha": alpha, "n_mice": n_mice,
               "n_sessions": len(g)}
        for col in ("rrr", "rrr_nr", "cca_nr", "h3"):
            if col in g:
                row[f"rate_{col}"] = rejection_rate(g[col].to_numpy(), n_mice, alpha, rng, sign)
                row[f"median_{col}"] = float(np.median(g[col]))
        rates.append(row)
    rates = pd.DataFrame(rates)
    rates.to_csv(OUT / "gate_rates.csv", index=False)
    pr = rates[rates.target == "prior"].set_index(["cell", "metric"])
    g0 = {m: float(pr.loc[("nodrift", m), "rate_rrr"]) for m in METRICS}
    g0_pass = max(g0.values()) >= 0.9
    fpr = {m: max(float(pr.loc[(c, m), "rate_cca_nr"]) for c in ("mem1_strong", "mem6", "null")) for m in METRICS}
    eligible = [m for m in METRICS if fpr[m] <= 0.07]
    nulliqr = (scores[(scores.target == "prior") & (scores.objective == "cca_nr")]
               .assign(iqr=lambda d: d.null_q75 - d.null_q25).groupby("metric")["iqr"].median().to_dict())
    power = {m: float(pr.loc[("lowrank_x1", m), "rate_cca_nr"]) for m in METRICS}
    power_pu = {m: float(pr.loc[("perunit_x1", m), "rate_cca_nr"]) for m in METRICS}
    if eligible:
        chosen = sorted(eligible, key=lambda m: (-power[m], -power_pu[m], nulliqr.get(m, np.inf)))[0]
        capped = False
    else:
        chosen = sorted(METRICS, key=lambda m: fpr[m])[0]
        capped = True
    gate = {"n_mice": n_mice, "G0_rrr_nodrift_rate_by_metric": g0, "G0_passed": bool(g0_pass),
            "max_fpr_cca_by_metric": fpr, "eligible": eligible, "power_lowrank_x1_cca": power,
            "power_perunit_x1_cca": power_pu, "null_iqr_cca_prior": nulliqr, "selected_metric": chosen,
            "readings_capped_inconclusive": capped,
            "H1_H3_stopped": not g0_pass,
            "power_selected_lowrank_x1": power[chosen], "power_selected_perunit_x1": power_pu[chosen]}
    (OUT / "gate.json").write_text(json.dumps(gate, indent=1))
    print(json.dumps(gate, indent=1))
    log_run(cfg, "33_sim_gate_A21 gate", f"A21 gate: G0 {g0_pass}; eligible {eligible}; selected {chosen}; "
                                         f"power {power[chosen]:.2f}")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--stage", required=True, choices=["perunit_cal", "sweep", "gate"])
    ap.add_argument("--n-jobs", type=int, default=14)
    args = ap.parse_args()
    cfg = load_config()
    {"perunit_cal": lambda: stage_perunit_cal(cfg, args.n_jobs), "sweep": lambda: stage_sweep(cfg, args.n_jobs),
     "gate": lambda: stage_gate(cfg)}[args.stage]()


if __name__ == "__main__":
    main()
