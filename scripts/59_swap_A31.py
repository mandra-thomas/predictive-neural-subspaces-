"""A31 (exploratory; AMENDMENTS.md, "Follow-ups A30 to A35"): many-donor session swap with the centred score.

  --stage run      per pool pair: J0 with the mouse's own choices against every Brain-Wide Map session of another
                   mouse on the same stimulus sequence (choices from the aggregate trials table, tag
                   2024_Q2_IBL_et_al_BWM), versions p20 (A23), p0 (no detrend) and adj (A26 covariates, A26 primary
                   sessions only); pns.followups.swap_many. Writes results_a31/sessions/{key}.json.
  --stage analyse  sequence-level sign-flip of the centred score (primary: p20), donors per pair, mismatches.
                   Writes results_a31/summary.json.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")  # avoid BLAS oversubscription under joblib (no effect on results)

import argparse
import importlib.util
import json

import numpy as np
import pandas as pd

from pns.config import ROOT, load_config
from pns.followups import donor_table, swap_many
from pns.movement import GROUPS
from pns.runner import load_npz, log_run

OUT = ROOT / "results_a31"


def _mod(name, file):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


R34 = _mod("r34", "34_run_A21.py")
S49 = _mod("s49", "49_robust_A23.py")


def donors_by_sequence(jobs):
    """sequence_id -> list of (eid, {'subject','side','choice'}) for every BWM session on that sequence."""
    from brainwidemap.bwm_loading import bwm_query
    t = pd.read_parquet(ROOT / "data" / "one_cache" / "bwm_tables" / "trials.pqt")
    subj = bwm_query().drop_duplicates("eid").set_index("eid")["subject"]
    table = donor_table(t, subj)
    seqs = {}
    for k, p, i in jobs:
        if i["sequence_id"] not in seqs:
            seqs[i["sequence_id"]] = np.asarray(load_npz(p)["side"], float)
    out = {s: [] for s in seqs}
    for eid, d in table.items():
        for s, side in seqs.items():
            n = min(len(side), len(d["side"]), 90)
            if np.array_equal(d["side"][:n], side[:n]):
                out[s].append((eid, d))
                break
    return out


def stage_run(cfg, n_jobs, limit=None):
    (OUT / "sessions").mkdir(parents=True, exist_ok=True)
    jobs = R34.jobs_for("pool", cfg)[:limit]
    by_seq = donors_by_sequence(R34.jobs_for("pool", cfg))
    (OUT / "donors_per_sequence.json").write_text(json.dumps({s: len(v) for s, v in by_seq.items()}, indent=1))
    cov_ok = pd.read_csv(ROOT / "results_a26" / "coverage.csv").set_index("eid")["all_four"].to_dict()
    from joblib import Parallel, delayed

    def work(k, p, i):
        f = OUT / "sessions" / f"{k}.json"
        if f.exists():
            return "skipped"
        try:
            donors = [(e, d) for e, d in by_seq[i["sequence_id"]] if d["subject"] != i["subject"]]
            cov, cols = None, None
            if cov_ok.get(i["eid"], False):
                cov = pd.read_parquet(ROOT / "data_pool" / "movement" / f"{i['eid']}.parquet")
                cols = [c for g in GROUPS.values() for c in g if c in cov]
            res = swap_many(load_npz(p), donors, cov, cols)
            f.write_text(json.dumps({"key": k, **i, "n_candidates": len(donors), **res}, default=float))
            return "done"
        except Exception as e:  # noqa: BLE001
            (OUT / "sessions" / f"{k}.error.txt").write_text(f"{type(e).__name__}: {e}")
            return "error"
    res = Parallel(n_jobs=n_jobs, verbose=5)(delayed(work)(k, p, i) for k, p, i in jobs)
    msg = f"A31 run: {len(jobs)} pairs; {res.count('done')} done, {res.count('error')} errors"
    print(msg)
    log_run(cfg, "59_swap_A31 run", msg)


def stage_analyse(cfg):
    df = pd.DataFrame([json.loads(f.read_text()) for f in sorted((OUT / "sessions").glob("*.json"))])
    rng = np.random.default_rng(5931)
    out = {"n_pairs": int(len(df)), "n_errors": len(list((OUT / "sessions").glob("*.error.txt")))}
    for v in ("p20", "p0", "adj"):
        if f"{v}_c_swap" not in df:
            continue
        d = df.dropna(subset=[f"{v}_c_swap"])
        r = {"n_pairs": int(len(d)), "n_mice": int(d.subject.nunique()),
             "donors_per_pair_median": float(d[f"{v}_n_donors"].median()),
             "donors_per_pair_range": [int(d[f"{v}_n_donors"].min()), int(d[f"{v}_n_donors"].max())],
             "mismatched_donors_total": int(d[f"{v}_n_mismatch"].sum()), "short_donors_total": int(d[f"{v}_n_short"].sum()),
             "c_swap": S49.seq_test(d, f"{v}_c_swap", rng), "rank_swap": S49.seq_test(d, f"{v}_rank_swap", rng),
             "corr_swap_mouse_median": float(d.groupby("subject")[f"{v}_corr_swap"].mean().median()),
             "per_sequence": d.groupby(["subject", "sequence_id"])[f"{v}_c_swap"].mean().groupby("sequence_id")
                              .agg(["mean", "size"]).round(4).to_dict(orient="index")}
        out[v] = r
    out["reading"] = ("mouse-specific component detected" if out["p20"]["c_swap"]["p_signflip"] < 0.05
                      else "not detected")
    (OUT / "summary.json").write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps(out, indent=1, default=float))
    log_run(cfg, "59_swap_A31 analyse", json.dumps({v: out[v]["c_swap"]["p_signflip"] for v in ("p20", "p0", "adj") if v in out}))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--stage", required=True, choices=["run", "analyse"])
    ap.add_argument("--n-jobs", type=int, default=14)
    ap.add_argument("--limit", type=int, default=None)
    args = ap.parse_args()
    cfg = load_config()
    stage_run(cfg, args.n_jobs, args.limit) if args.stage == "run" else stage_analyse(cfg)


if __name__ == "__main__":
    main()
