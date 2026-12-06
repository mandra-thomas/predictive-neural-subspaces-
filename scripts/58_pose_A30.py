"""A30 (exploratory; AMENDMENTS.md, "Follow-ups A30 to A35"): J0 with a fuller movement model.

  --stage build    per pool session: pose covariates from the DeepLabCut table of A26's camera (pns.followups.
                   pose_covariates), joined to A26's covariates (data_pool/movement), plus previous-trial values
                   (add_lags). Writes data_pool/pose/{eid}.parquet and results_a30/coverage.csv.
  --stage run      per pool pair, on identical trials: unadjusted, A26 covariates, and the full set (A26 + pose + lags,
                   with squares), against A23's pseudo-sessions (A23 seed); a covariate is used only if finite on at
                   least 90% of the A23 trials. Writes results_a30/sessions/{key}.json.
  --stage analyse  primary sample (motion energy, pupil, licks, signed wheel and the three pose speeds all usable)
                   and secondary (all pairs): sequence-level tests and the pre-specified readings ->
                   results_a30/summary.json.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")  # avoid BLAS oversubscription under joblib (no effect on results)

import argparse
import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd

from pns.config import ROOT, load_config, session_seed
from pns.followups import POSE_PRIMARY, add_lags, j0_versions, pose_covariates
from pns.movement import GROUPS, _latest
from pns.runner import load_npz, log_run

OUT = ROOT / "results_a30"
POSE = ROOT / "data_pool" / "pose"
A26_COLS = [c for g in GROUPS.values() for c in g]
PRIMARY_NEED = ["me_pre", "me_iti", "pupil_pre", "lick_pre", "lick_iti", "wvel_pre", "wvel_iti", *POSE_PRIMARY]


def _mod(name, file):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


R34 = _mod("r34", "34_run_A21.py")
S49 = _mod("s49", "49_robust_A23.py")


def stage_build(cfg):
    POSE.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    inv = pd.concat([pd.read_csv(f) for f in sorted((ROOT / "data_pool" / "meta").glob("dlc_inventory_*.csv"))])
    inv = inv.drop_duplicates("eid").set_index("eid")
    first = {}
    for k, p, i in R34.jobs_for("pool", cfg):
        first.setdefault(i["eid"], (k, p, i))
    rows = []
    for eid, (k, p, i) in first.items():
        pre = load_npz(p)
        base = pd.read_parquet(ROOT / "data_pool" / "movement" / f"{eid}.parquet")
        t, dlc, side = None, None, None
        if eid in inv.index and bool(inv.loc[eid, "ok"]):
            side = inv.loc[eid, "camera"]
            dp = Path(inv.loc[eid, "path"])
            sp = dp
            while sp.name != "alf":
                sp = sp.parent
            tf = _latest(sp.parent, f"_ibl_{side}Camera.times.npy")
            t = None if tf is None else np.load(tf)
            dlc = pd.read_parquet(dp)
        pose, av = pose_covariates(pre["stimOn_times"], t, dlc)
        df = add_lags(pd.concat([base, pose], axis=1))
        df.to_parquet(POSE / f"{eid}.parquet")
        rows.append({"eid": eid, "subject": i["subject"], "camera": side, **{a: (json.dumps(v) if isinstance(v, tuple) else v)
                                                                           for a, v in av.items()},
                     **{f"finite_{c}": float(np.isfinite(df[c]).mean()) for c in df.columns}})
        print(eid, av, flush=True)
    pd.DataFrame(rows).to_csv(OUT / "coverage.csv", index=False)
    log_run(cfg, "58_pose_A30 build", f"{len(rows)} sessions; DLC in {int(pd.DataFrame(rows).dlc.sum())}")


def _work(key, path, info):
    f = OUT / "sessions" / f"{key}.json"
    if f.exists():
        return "skipped"
    cfg = load_config()
    cov = pd.read_parquet(POSE / f"{info['eid']}.parquet")
    a26 = [c for c in A26_COLS if c in cov]
    full = list(cov.columns)
    res = j0_versions(load_npz(path), cov, {"unadj": ([], False), "a26": (a26, False), "full": (full, True)},
                      np.random.default_rng(session_seed(key, cfg["seed"], "a23")))
    f.write_text(json.dumps({"key": key, **info, **res}, default=float))
    return "done"


def stage_run(cfg, n_jobs):
    (OUT / "sessions").mkdir(parents=True, exist_ok=True)
    jobs = R34.jobs_for("pool", cfg)
    from joblib import Parallel, delayed

    def safe(k, p, i):
        try:
            return _work(k, p, i)
        except Exception as e:  # noqa: BLE001
            (OUT / "sessions" / f"{k}.error.txt").write_text(f"{type(e).__name__}: {e}")
            return "error"
    res = Parallel(n_jobs=n_jobs, verbose=5)(delayed(safe)(k, p, i) for k, p, i in jobs)
    msg = f"A30 run: {len(jobs)} pairs; {res.count('done')} done, {res.count('error')} errors"
    print(msg)
    log_run(cfg, "58_pose_A30 run", msg)


def stage_analyse(cfg):
    df = pd.DataFrame([json.loads(f.read_text()) for f in sorted((OUT / "sessions").glob("*.json"))])
    rng = np.random.default_rng(5830)
    skipped = df.get("skipped", pd.Series(False, index=df.index)).fillna(False).astype(bool)
    out = {"n_pairs": int(len(df)), "n_skipped": int(skipped.sum()),
           "n_errors": len(list((OUT / "sessions").glob("*.error.txt"))),
           "trials_kept_fraction_median": float((df.n_trials / df.n_trials_a23).median())}
    d0 = df[~skipped]
    prim = d0[d0.usable.apply(lambda u: all(c in u for c in PRIMARY_NEED))]
    for name, d in (("primary", prim), ("secondary", d0)):
        r = {"n_pairs": int(len(d)), "n_sessions": int(d.eid.nunique()), "n_mice": int(d.subject.nunique()),
             "median_n_cov_full": float(d.full_n_cov.median())}
        for v in ("unadj", "a26", "full"):
            r[v] = {"raw_positive_pairs": float((d[f"{v}_real"] > 0).mean()),
                    "raw_mouse_median": float(d.groupby("subject")[f"{v}_real"].mean().median()),
                    "corr_pseudo_mouse_median": float(d.groupby("subject")[f"{v}_corr_pseudo"].mean().median()),
                    "rank_pseudo": S49.seq_test(d, f"{v}_rank_pseudo", rng)}
        r["survives_full"] = bool(r["full"]["rank_pseudo"]["p_signflip"] < 0.05)
        r["further_reduced"] = bool(r["full"]["corr_pseudo_mouse_median"] < 0.5 * r["a26"]["corr_pseudo_mouse_median"])
        out[name] = r
    out["dropped_columns_count"] = pd.Series([c for u in d0.dropped for c in u]).value_counts().to_dict()
    (OUT / "summary.json").write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps(out, indent=1, default=float))
    log_run(cfg, "58_pose_A30 analyse", json.dumps({k: (out[k]["survives_full"], out[k]["further_reduced"])
                                                    for k in ("primary", "secondary")}))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--stage", required=True, choices=["build", "run", "analyse"])
    ap.add_argument("--n-jobs", type=int, default=14)
    args = ap.parse_args()
    cfg = load_config()
    {"build": lambda: stage_build(cfg), "run": lambda: stage_run(cfg, args.n_jobs),
     "analyse": lambda: stage_analyse(cfg)}[args.stage]()


if __name__ == "__main__":
    main()
