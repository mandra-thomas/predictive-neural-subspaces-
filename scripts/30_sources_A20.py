"""A20 sources (post hoc, task data only; no neural data): committed sources for statistics of the task quoted in the
report and the working documents that had none.

Per session, on the trial sequence (trials with a stimulus time, as script 23's trial-indexed timescale):
  - integrated timescale (pns.timescales.integrated_timescale, to the first zero crossing) of the ideal observer's
    prior (reproduces results/a17/timescales.json trial_indexed), of the true block probability (probabilityLeft),
    and of the prior with the block probability regressed out (the within-block updating alone)
  - correlations among the prior, the block probability and the mean of the previous 5 stimulus sides
  - effective number of independent prior values, n_trials / (2 tau)
Writes results/a20/task_sources.csv and results/a20/task_sources.json.
"""
import numpy as np
import pandas as pd

from pns.config import ROOT, load_frozen
from pns.runner import interim_path, load_npz, log_run, setup, write_json
from pns.timescales import integrated_timescale

MAX_LAG_TRIALS = 300                  # as scripts/23_timescales_A17.py
OUT = ROOT / "results" / "a20"


def main():
    args, cfg, _ = setup(__doc__)
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for s in load_frozen(cfg)["sessions"]:
        pre = load_npz(interim_path(cfg, s["eid"]))
        ok = np.isfinite(np.asarray(pre["stimOn_times"], float))
        pi = np.asarray(pre["prior"], float)[ok]
        blk = np.asarray(pre["probabilityLeft"], float)[ok]
        side = np.asarray(pre["side"], float)[ok]
        prev5 = np.array([side[max(0, k - 5):k].mean() if k else 0.0 for k in range(len(side))])
        X = np.column_stack([np.ones_like(blk), blk])
        within = pi - X @ np.linalg.lstsq(X, pi, rcond=None)[0]
        tau = {k: integrated_timescale(v, 1.0, MAX_LAG_TRIALS)[0] for k, v in
               (("prior", pi), ("block", blk), ("prior_within_block", within))}
        c = np.corrcoef([pi, blk, prev5])
        rows.append({"eid": s["eid"], "subject": s["subject"], "n_trials": int(ok.sum()),
                     **{f"tau_{k}_trials": v for k, v in tau.items()},
                     "corr_prior_block": c[0, 1], "corr_prior_prev5": c[0, 2], "corr_block_prev5": c[1, 2],
                     "within_block_var_frac": float(within.var() / pi.var()),
                     "n_eff_prior": float(ok.sum() / (2 * tau["prior"]))})
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "task_sources.csv", index=False)
    cols = [c for c in df.columns if c not in ("eid", "subject")]
    out = {"n_sessions": len(df), "median": {c: float(df[c].median()) for c in cols},
           "iqr": {c: [float(df[c].quantile(0.25)), float(df[c].quantile(0.75))] for c in cols}}
    write_json(OUT / "task_sources.json", out)
    print(pd.Series(out["median"]).round(3).to_string())
    log_run(cfg, "30_sources_A20", "A20 sources (task data only): timescales of prior, block probability and "
                                   "within-block prior; correlations with the last-5-sides mean; effective n")


if __name__ == "__main__":
    main()
