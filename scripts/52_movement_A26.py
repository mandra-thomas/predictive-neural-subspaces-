"""A26 (exploratory; AMENDMENTS.md A26): movement- and arousal-adjusted J0.

  --stage build    per pool session: locate its folder (one ONE query, public server), read the files fetched by
                   51_fetch_movement.py, build the per-trial covariates (pns.movement.covariates). Writes
                   data_pool/movement/{eid}.parquet and results_a26/coverage.csv (availability per session).
  --stage run      per pool pair: unadjusted and adjusted J0 on identical trials, against A23's pseudo-sessions and the
                   A24 swap donors (pns.movement.adjusted_pair), with all of the session's available covariates.
                   Writes results_a26/sessions/{key}.json.
  --stage analyse  primary sample (sessions with motion energy, pupil, licks and signed wheel) and secondary sample
                   (all pairs): sequence-level tests, per-mouse change, trial and session losses -> results_a26/summary.json
"""
import argparse
import importlib.util
import json

import numpy as np
import pandas as pd

from pns.config import ROOT, load_config, session_seed
from pns.movement import GROUPS, adjusted_pair, covariates, load_session_files
from pns.runner import load_npz, log_run

OUT = ROOT / "results_a26"
COV = ROOT / "data_pool" / "movement"


def _mod(name, file):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


R34 = _mod("r34", "34_run_A21.py")
S49 = _mod("s49", "49_robust_A23.py")


def stage_build(cfg):
    from pns.io_ibl import get_one
    one = get_one(cfg)
    COV.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = R34.jobs_for("pool", cfg)
    first = {}
    for k, p, i in jobs:
        first.setdefault(i["eid"], (k, p, i))
    rows = []
    for eid, (k, p, i) in first.items():
        path = one.eid2path(eid)
        files = load_session_files(path) if path is not None else {}
        df, av = covariates(load_npz(p), files)
        df.to_parquet(COV / f"{eid}.parquet")
        rec = {"eid": eid, "subject": i["subject"], "path_found": path is not None, **{k2: (json.dumps(v) if isinstance(v, tuple) else v)
                                                                                      for k2, v in av.items()}}
        for c in df.columns:
            rec[f"finite_{c}"] = float(np.isfinite(df[c]).mean())
        rows.append(rec)
        print(eid, av.get("camera"), av.get("all_four"), flush=True)
    cov = pd.DataFrame(rows)
    cov.to_csv(OUT / "coverage.csv", index=False)
    log_run(cfg, "52_movement_A26 build", f"{len(cov)} sessions; all four modalities in {int(cov.all_four.sum())}")


def _work(key, path, info, jobs):
    f = OUT / "sessions" / f"{key}.json"
    if f.exists():
        return "skipped"
    cfg = load_config()
    cov = pd.read_parquet(COV / f"{info['eid']}.parquet")
    cols = [c for g in GROUPS.values() for c in g if c in cov]
    donors = [(k, load_npz(p)) for k, p in S49.donors_for(info, jobs)]
    res = adjusted_pair(load_npz(path), cov, cols, np.random.default_rng(session_seed(key, cfg["seed"], "a23")), donors)
    f.write_text(json.dumps({"key": key, **info, "cols": cols, **res}, default=float))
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
    msg = f"A26 run: {len(jobs)} pairs; {res.count('done')} done, {res.count('error')} errors"
    print(msg)
    log_run(cfg, "52_movement_A26 run", msg)


def stage_analyse(cfg):
    df = pd.DataFrame([json.loads(f.read_text()) for f in sorted((OUT / "sessions").glob("*.json"))])
    cov = pd.read_csv(OUT / "coverage.csv")
    df = df.merge(cov[["eid", "all_four"]], on="eid", how="left")
    rng = np.random.default_rng(5226)
    out = {"n_pairs": int(len(df)), "n_pairs_skipped": int(df.get("skipped", pd.Series(False)).fillna(False).sum()),
           "coverage": {"sessions": int(len(cov)), "all_four": int(cov.all_four.sum()),
                        **{f"has_{g}": int(cov[g].sum()) for g in GROUPS if g in cov},
                        "camera": cov.camera.value_counts(dropna=False).to_dict()},
           "trials_kept_fraction_median": float((df.n_trials / df.n_trials_a23).median())}
    d0 = df[~df.get("skipped", pd.Series(False, index=df.index)).fillna(False).astype(bool)]
    for name, d in (("primary", d0[d0.all_four.fillna(False).astype(bool)]), ("secondary", d0)):
        r = {"n_pairs": int(len(d)), "n_sessions": int(d.eid.nunique()), "n_mice": int(d.subject.nunique())}
        for v in ("unadj", "adj"):
            r[v] = {"raw_positive_pairs": float((d[f"{v}_real"] > 0).mean()),
                    "raw_mouse_median": float(d.groupby("subject")[f"{v}_real"].mean().median()),
                    "corr_pseudo_mouse_median": float(d.groupby("subject")[f"{v}_corr_pseudo"].mean().median()),
                    "corr_swap_mouse_median": float(d.groupby("subject")[f"{v}_corr_swap"].mean().median()),
                    "rank_pseudo": S49.seq_test(d, f"{v}_rank_pseudo", rng),
                    "rank_swap": S49.seq_test(d.dropna(subset=[f"{v}_rank_swap"]), f"{v}_rank_swap", rng),
                    "c_swap_post_hoc": S49.seq_test(d.dropna(subset=[f"{v}_c_swap"]), f"{v}_c_swap", rng)}
        ch = d.assign(dc=d.adj_corr_pseudo - d.unadj_corr_pseudo).groupby("subject").dc.mean()
        r["change_corr_pseudo_mouse_median"] = float(ch.median())
        r["substantially_reduced"] = bool(r["adj"]["corr_pseudo_mouse_median"] < 0.5 * r["unadj"]["corr_pseudo_mouse_median"])
        out[name] = r
    (OUT / "summary.json").write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps(out, indent=1, default=float))
    log_run(cfg, "52_movement_A26 analyse", json.dumps({k: (out[k]["adj"]["rank_pseudo"]["p_signflip"],
                                                            out[k]["adj"]["rank_swap"]["p_signflip"])
                                                        for k in ("primary", "secondary")}))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--stage", required=True, choices=["build", "run", "analyse"])
    ap.add_argument("--n-jobs", type=int, default=8)
    args = ap.parse_args()
    cfg = load_config()
    {"build": lambda: stage_build(cfg), "run": lambda: stage_run(cfg, args.n_jobs),
     "analyse": lambda: stage_analyse(cfg)}[args.stage]()


if __name__ == "__main__":
    main()
