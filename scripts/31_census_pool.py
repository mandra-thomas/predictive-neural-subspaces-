"""A21 (post hoc, prospectively documented): census of the confirmatory Brain-Wide Map pool.

Offline: reads the cached aggregate tables (data/one_cache/bwm_tables) and the packaged BWM session list.
Lists every (session, Beryl region) pair with >= 20 good units (QC = 1), >= 400 masked trials, region not
root/void, and EXCLUDES every session of the 13 development mice (subjects in data/meta/frozen.json), so the pool
shares no mouse with anything analysed before A21. Adds a stimulus-sequence id (hash of the first 400 trials' sides and
contrasts) so that sessions sharing a pre-generated sequence can be grouped.

Writes data_pool/meta/pool.json and pool.csv (refuses to overwrite without --force). The processing order is a
seeded permutation of sessions, fixed here, so that a partial run is not selected on anything.
"""
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from pns.config import ROOT, git_hash, load_config, load_frozen
from pns.runner import log_run

MIN_UNITS, MIN_TRIALS, SEED, PREFIX = 20, 400, 21, 400


def sequence_ids(trials: pd.DataFrame) -> pd.Series:
    """eid -> 10-character hash of the first PREFIX trials' stimulus sides and contrasts (unmasked). IBL sessions
    replay pre-generated sequences truncated at different lengths, so only a common prefix identifies the sequence
    (checked: on the 16 development sessions this recovers the 5 groups found from data/interim)."""
    out = {}
    for eid, df in trials.groupby("eid", sort=False):
        cl = df["contrastLeft"].to_numpy(dtype=float)[:PREFIX]
        cr = df["contrastRight"].to_numpy(dtype=float)[:PREFIX]
        side = np.where(~np.isnan(cl), 1, -1)
        con = np.where(~np.isnan(cl), cl, cr)
        key = side.astype(np.int8).tobytes() + np.round(np.nan_to_num(con), 4).astype(np.float32).tobytes()
        out[eid] = hashlib.sha1(key).hexdigest()[:10]
    return pd.Series(out, name="sequence_id")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    cfg = load_config()
    out_dir = ROOT / "data_pool" / "meta"
    out_dir.mkdir(parents=True, exist_ok=True)
    if (out_dir / "pool.json").exists() and not args.force:
        raise SystemExit("data_pool/meta/pool.json exists: the pool is frozen.")

    from brainwidemap.bwm_loading import bwm_query, filter_sessions, filter_units_region
    tables = Path(cfg["paths"]["one_cache"]) / "bwm_tables"
    tp, cp = tables / "trials.pqt", tables / "clusters.pqt"
    bwm = bwm_query()
    eids = filter_sessions(bwm["eid"].unique(), trials_table=tp, min_trials=MIN_TRIALS)
    units = filter_units_region(eids, clusters_table=cp, mapping="Beryl", min_qc=1.0,
                                min_units_sessions=(MIN_UNITS, 1))
    units = units[~units["Beryl"].isin(["root", "void"])]
    rows = (units.groupby(["eid", "Beryl"])
            .agg(n_units=("cluster_id", "size"), pids=("pid", lambda s: ",".join(sorted(set(s)))))
            .reset_index().rename(columns={"Beryl": "region"}))
    rows = rows[rows["n_units"] >= MIN_UNITS]
    meta = bwm.drop_duplicates("eid").set_index("eid")[["subject", "lab", "date"]]
    rows = rows.join(meta, on="eid")
    tdf = pd.read_parquet(tp)
    n_trials = tdf[tdf["bwm_include"]].groupby("eid").size().rename("n_trials_table")
    rows = rows.join(n_trials, on="eid")
    seq = sequence_ids(tdf[tdf["eid"].isin(rows["eid"].unique())])
    rows = rows.join(seq, on="eid")

    dev_subjects = sorted({s["subject"] for s in load_frozen(cfg)["sessions"]})
    n_before = rows["eid"].nunique()
    rows = rows[~rows["subject"].isin(dev_subjects)]
    rows["n_probes"] = rows["pids"].str.count(",") + 1
    too_many = rows["n_probes"] > 2
    rows = rows[~too_many]

    sess = np.array(sorted(rows["eid"].unique()))
    order = np.random.default_rng(SEED).permutation(sess)
    rank = {e: i for i, e in enumerate(order)}
    rows["order"] = rows["eid"].map(rank)
    rows = rows.sort_values(["order", "region"]).reset_index(drop=True)
    rows.to_csv(out_dir / "pool.csv", index=False)

    summary = {"n_pairs": int(len(rows)), "n_sessions": int(rows["eid"].nunique()),
               "n_mice": int(rows["subject"].nunique()), "n_regions": int(rows["region"].nunique()),
               "n_sequences": int(rows["sequence_id"].nunique()),
               "n_sessions_before_dev_exclusion": int(n_before), "dev_subjects_excluded": dev_subjects,
               "pairs_dropped_more_than_2_probes": int(too_many.sum())}
    doc = {"created": dt.datetime.now().isoformat(timespec="seconds"), "git": git_hash(),
           "rule": f">= {MIN_UNITS} good units (QC 1) in a Beryl region (not root/void), >= {MIN_TRIALS} masked "
                   "trials, no session of a development mouse, at most 2 probes",
           "seed": SEED, "summary": summary, "session_order": order.tolist(),
           "pairs": rows[["eid", "region", "pids", "subject", "lab", "n_units", "n_trials_table", "sequence_id",
                          "order"]].to_dict("records")}
    (out_dir / "pool.json").write_text(json.dumps(doc, indent=1, default=str))
    print(json.dumps(summary, indent=1))
    log_run(cfg, "31_census_pool", f"A21 pool: {summary}")


if __name__ == "__main__":
    main()
