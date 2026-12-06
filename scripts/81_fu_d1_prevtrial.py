"""FU-D1 (FOLLOWUPS_2026-12-06.md, second round): previous-trial events as covariates for the history association
(claim 8b, A23's J0).

Per pool pair (74 mice, 456 pairs; A23's pairs and seeds), on identical trials, J0 against A23's pseudo-sessions
(pns.followups.j0_versions, as A30) for four covariate versions:
  unadj     none (reproduction on the version-common trials)
  prev      the previous trial's signed contrast (side x contrast), side, choice, feedback and choice x feedback
  a26       A26's movement and arousal covariates (data_pool/movement)
  a26_prev  both
Covariates enter the per-fold nuisance design that is regressed out of activity and latents alike (as in A26 and A30),
and the same real covariates are used for every pseudo-session latent. A column is used only if finite on at least 90%
of the A23 trials.

Usage: python scripts/81_fu_d1_prevtrial.py --stage run --task K --n-tasks N [--n-jobs 16]; --stage analyse
Outputs: results_fu/d1/sessions/{key}.json, results_fu/d1/summary.json.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from pns.config import load_config, session_seed  # noqa: E402
from pns.followups import j0_versions  # noqa: E402
from pns.runner import load_npz  # noqa: E402

_s = importlib.util.spec_from_file_location("s58", ROOT / "scripts" / "58_pose_A30.py")
S58 = importlib.util.module_from_spec(_s)
_s.loader.exec_module(S58)

OUT = ROOT / "results_fu" / "d1"
PREV = ["prev_signed_contrast", "prev_side", "prev_choice", "prev_feedback", "prev_choice_x_feedback"]


def prev_covariates(pre) -> pd.DataFrame:
    side = np.asarray(pre["side"], float)
    con = np.nan_to_num(np.asarray(pre["contrast"], float), nan=0.0)
    ch = np.asarray(pre["choice"], float)
    fb = np.asarray(pre["feedbackType"], float)
    lag = lambda x: np.r_[np.nan, x[:-1]]  # noqa: E731
    return pd.DataFrame({"prev_signed_contrast": lag(side * con), "prev_side": lag(side), "prev_choice": lag(ch),
                         "prev_feedback": lag(fb), "prev_choice_x_feedback": lag(ch * fb)})


def work(key, path, info):
    f = OUT / "sessions" / f"{key}.json"
    if f.exists():
        return "skipped"
    cfg = load_config()
    pre = load_npz(path)
    mv = pd.read_parquet(ROOT / "data_pool" / "movement" / f"{info['eid']}.parquet")
    prev = prev_covariates(pre)
    if len(mv) != len(prev):
        raise ValueError(f"movement rows {len(mv)} != trials {len(prev)}")
    cov = pd.concat([mv.reset_index(drop=True), prev], axis=1)
    a26 = [c for c in S58.A26_COLS if c in cov]
    res = j0_versions(pre, cov, {"unadj": ([], False), "prev": (PREV, False), "a26": (a26, False),
                                 "a26_prev": (a26 + PREV, False)},
                      np.random.default_rng(session_seed(key, cfg["seed"], "a23")))
    f.write_text(json.dumps({"key": key, **info, **res}, default=float))
    return "done"


def stage_run(task, n_tasks, n_jobs):
    from joblib import Parallel, delayed
    cfg = load_config()
    (OUT / "sessions").mkdir(parents=True, exist_ok=True)
    jobs = S58.R34.jobs_for("pool", cfg)[task::n_tasks]

    def safe(k, p, i):
        try:
            return work(k, p, i)
        except Exception as e:  # noqa: BLE001
            (OUT / "sessions" / f"{k}.error.txt").write_text(f"{type(e).__name__}: {e}")
            return "error"
    res = Parallel(n_jobs=n_jobs, verbose=3)(delayed(safe)(k, p, i) for k, p, i in jobs)
    print(f"task {task}: {len(jobs)} pairs; {res.count('done')} done, {res.count('error')} errors")


def stage_analyse():
    cfg = load_config()
    n_all = len(S58.R34.jobs_for("pool", cfg))
    df = pd.DataFrame([json.loads(f.read_text()) for f in sorted((OUT / "sessions").glob("*.json"))])
    rng = np.random.default_rng(8181)
    skipped = df.get("skipped", pd.Series(False, index=df.index)).fillna(False).astype(bool)
    out = {"n_pairs_expected": n_all, "n_pairs": int(len(df)), "n_skipped": int(skipped.sum()),
           "n_errors": len(list((OUT / "sessions").glob("*.error.txt"))),
           "trials_kept_fraction_median": float((df.n_trials / df.n_trials_a23).median())}
    d = df[~skipped]
    out["prev_columns_dropped"] = pd.Series([c for u in d.dropped for c in u if c in PREV]).value_counts().to_dict()
    r = {"n_pairs": int(len(d)), "n_sessions": int(d.eid.nunique()), "n_mice": int(d.subject.nunique())}
    for v in ("unadj", "prev", "a26", "a26_prev"):
        r[v] = {"corr_pseudo_mouse_median": float(d.groupby("subject")[f"{v}_corr_pseudo"].mean().median()),
                "raw_mouse_median": float(d.groupby("subject")[f"{v}_real"].mean().median()),
                "rank_pseudo": S58.S49.seq_test(d, f"{v}_rank_pseudo", rng)}
    r["prev_survives"] = bool(r["prev"]["rank_pseudo"]["p_signflip"] < 0.05)
    r["a26_prev_survives"] = bool(r["a26_prev"]["rank_pseudo"]["p_signflip"] < 0.05)
    for v in ("prev", "a26_prev"):
        base = "unadj" if v == "prev" else "a26"
        r[f"{v}_fraction_of_{base}"] = (r[v]["rank_pseudo"]["sequence_mean"] /
                                         r[base]["rank_pseudo"]["sequence_mean"])
    out["all_pairs"] = r
    (OUT / "summary.json").write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps(out, indent=1, default=float))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True, choices=["run", "analyse"])
    ap.add_argument("--task", type=int, default=0)
    ap.add_argument("--n-tasks", type=int, default=1)
    ap.add_argument("--n-jobs", type=int, default=16)
    a = ap.parse_args()
    if a.stage == "run":
        stage_run(a.task, a.n_tasks, a.n_jobs)
    else:
        stage_analyse()


if __name__ == "__main__":
    main()
