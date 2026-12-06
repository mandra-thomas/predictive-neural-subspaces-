"""A30 post hoc no-squares version (AMENDMENTS.md, "A30: numerical failure of the full version, and a post hoc
no-squares version"). The pre-specified full version broke numerically through its squared covariates; this reruns
every pair with the same covariates (A26, pose, lags) without squares, plus unadj and a26 as a reproduction check,
and applies A30's statistics and readings (stage_analyse of scripts/58_pose_A30.py) with this version as "full".
Writes results_a30/nosq/sessions/*.json and results_a30/nosq/summary.json.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse
import importlib.util
import json

import numpy as np
import pandas as pd

from pns.config import ROOT, load_config, session_seed
from pns.followups import j0_versions
from pns.runner import load_npz

spec = importlib.util.spec_from_file_location("s58", ROOT / "scripts" / "58_pose_A30.py")
S58 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S58)
OUT = ROOT / "results_a30" / "nosq"


def _work(key, path, info):
    f = OUT / "sessions" / f"{key}.json"
    if f.exists():
        return "skipped"
    cfg = load_config()
    cov = pd.read_parquet(S58.POSE / f"{info['eid']}.parquet")
    a26 = [c for c in S58.A26_COLS if c in cov]
    full = list(cov.columns)
    res = j0_versions(load_npz(path), cov, {"unadj": ([], False), "a26": (a26, False), "full": (full, False)},
                      np.random.default_rng(session_seed(key, cfg["seed"], "a23")))
    f.write_text(json.dumps({"key": key, **info, **res, "full_is_nosq": True}, default=float))
    return "done"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--stage", required=True, choices=["run", "analyse"])
    ap.add_argument("--n-jobs", type=int, default=14)
    args = ap.parse_args()
    cfg = load_config()
    if args.stage == "run":
        (OUT / "sessions").mkdir(parents=True, exist_ok=True)
        from joblib import Parallel, delayed

        def safe(k, p, i):
            try:
                return _work(k, p, i)
            except Exception as e:  # noqa: BLE001
                (OUT / "sessions" / f"{k}.error.txt").write_text(f"{type(e).__name__}: {e}")
                return "error"
        jobs = S58.R34.jobs_for("pool", cfg)
        res = Parallel(n_jobs=args.n_jobs, verbose=5)(delayed(safe)(k, p, i) for k, p, i in jobs)
        print(f"A30 nosq run: {len(jobs)} pairs; {res.count('done')} done, {res.count('error')} errors")
    else:
        S58.OUT = OUT
        S58.stage_analyse(cfg)


if __name__ == "__main__":
    main()
