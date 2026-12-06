"""A28 (exploratory; AMENDMENTS.md A28): drift-removal sensitivity of J0 on all pool pairs, every detrend period.

  --stage run      pns.slowstate.real_pair per pair (A23 seed; A24 donors). Writes results_a28/sessions/{key}.parquet.
  --stage analyse  per period: raw J0, sequence-level tests of the pseudo rank, swap rank and Delta, medians; side by
                   side with the A27 control rejection rates at the same period. Writes results_a28/summary.json.
"""
import argparse
import importlib.util
import json

import numpy as np
import pandas as pd

from pns.config import ROOT, load_config, session_seed
from pns.runner import load_npz, log_run
from pns.slowstate import PERIODS, real_pair

OUT = ROOT / "results_a28"


def _mod(name, file):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


R34 = _mod("r34", "34_run_A21.py")
G41 = _mod("g41", "41_gate_A22.py")
S49 = _mod("s49", "49_robust_A23.py")


def _work(key, path, info, jobs):
    f = OUT / "sessions" / f"{key}.parquet"
    if f.exists():
        return "skipped"
    cfg = load_config()
    donors = [(k, load_npz(p)) for k, p in S49.donors_for(info, jobs)]
    rows = real_pair(load_npz(path), np.random.default_rng(session_seed(key, cfg["seed"], "a23")), donors)
    pd.DataFrame(rows).assign(key=key, **info).to_parquet(f)
    return "done"


def stage_run(cfg, n_jobs):
    (OUT / "sessions").mkdir(parents=True, exist_ok=True)
    jobs = R34.jobs_for("pool", cfg)
    from joblib import Parallel, delayed

    def safe(k, p, i):
        try:
            return _work(k, p, i, jobs)
        except Exception as e:  # noqa: BLE001
            (OUT / "sessions" / f"{k}.error.txt").write_text(f"{type(e).__name__}: {e}")
            return "error"
    res = Parallel(n_jobs=n_jobs, verbose=5)(delayed(safe)(k, p, i) for k, p, i in jobs)
    msg = f"A28 run: {len(jobs)} pairs; {res.count('done')} done, {res.count('error')} errors"
    print(msg)
    log_run(cfg, "54_drift_A28 run", msg)


def stage_analyse(cfg):
    df = pd.concat([pd.read_parquet(f) for f in sorted((OUT / "sessions").glob("*.parquet"))], ignore_index=True)
    rng = np.random.default_rng(5428)
    out = {"n_pairs": int(df.key.nunique()), "periods": {}}
    for P, d in df.groupby("period"):
        r = {"raw_positive_pairs": float((d.real > 0).mean()), "raw_mouse_median": float(d.groupby("subject").real.mean().median()),
             "corr_pseudo_mouse_median": float(d.groupby("subject").corr_pseudo.mean().median()),
             "corr_swap_mouse_median": float(d.groupby("subject").corr_swap.mean().median()),
             "delta_mouse_median": float(d.groupby("subject").delta.mean().median())}
        for s in ("rank_pseudo", "rank_swap", "c_swap", "delta"):
            r[s] = S49.seq_test(d.dropna(subset=[s]), s, rng)
        out["periods"][f"{P:g}"] = r
    gate = ROOT / "results_a27_gate" / "rates.csv"
    if gate.exists():
        g = pd.read_csv(gate)
        out["controls"] = {f"{P:g}": {row.cond: {"rej_pseudo": row.rej_rank_pseudo, "rej_swap": row.rej_rank_swap,
                                                 "rej_delta": row.rej_delta} for row in gg.itertuples()}
                           for P, gg in g.groupby("period")}
    (OUT / "summary.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k != "controls"}, indent=1))
    log_run(cfg, "54_drift_A28 analyse", json.dumps({P: (v["rank_pseudo"]["p_signflip"], v["rank_swap"]["p_signflip"])
                                                     for P, v in out["periods"].items()}))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--stage", required=True, choices=["run", "analyse"])
    ap.add_argument("--n-jobs", type=int, default=8)
    args = ap.parse_args()
    cfg = load_config()
    stage_run(cfg, args.n_jobs) if args.stage == "run" else stage_analyse(cfg)


if __name__ == "__main__":
    main()
