"""Data for the follow-ups A30 to A35 (AMENDMENTS.md, "Follow-ups A30 to A35"). Public IBL server only; nothing here
reads neural data except to check file lengths.

  --part passive   _ibl_passivePeriods.intervalsTable.csv for the 16 original MOs sessions (A33).
  --part dlc       the DeepLabCut table (_ibl_{side}Camera.dlc.pqt) for every pool session, from the camera A26 used
                   (results_a26/coverage.csv); writes data_pool/meta/dlc_inventory.csv (A30).
  --part movement0  wheel and left-camera motion energy of the 16 original sessions (A44).
  --part sort0     the original (pre-2024) pykilosort output of every MOs probe of the 16 sessions: spikes.times,
                   spikes.clusters, spikes.amps, spikes.depths, clusters.channels, channels.brainLocationIds_ccf_2017
                   and clusters.metrics, all from revision 2024-03-12 (which ONE resolves to the un-revisioned
                   files, except the metrics, recomputed for this sorting in #2024-03-12# and checked to have one row
                   per cluster; checked on 6 December: 811 clusters against 1088 in the 2024-05-06 re-sort). Writes
                   data/meta/sort0_inventory.csv (A34).
"""
import argparse
import json

import numpy as np
import pandas as pd

from pns.config import ROOT, load_config, load_frozen
from pns.io_ibl import get_one

SORT0_REV = "2024-03-12"
SORT0_FILES = ("spikes.times.npy", "spikes.clusters.npy", "spikes.amps.npy", "spikes.depths.npy",
               "clusters.channels.npy", "channels.brainLocationIds_ccf_2017.npy", "clusters.metrics.pqt")


def part_passive(one, cfg):
    rows = []
    for s in load_frozen(cfg)["sessions"]:
        try:
            pp = one.load_dataset(s["eid"], "_ibl_passivePeriods.intervalsTable.csv")
            pp = pp.set_index(pp.columns[0])
            rows.append({"eid": s["eid"], **{f"{c}_{r}": float(pp.loc[r, c]) for c in pp.columns for r in pp.index}})
        except Exception as e:  # noqa: BLE001
            rows.append({"eid": s["eid"], "error": f"{type(e).__name__}: {e}"})
        print(rows[-1], flush=True)
    pd.DataFrame(rows).to_csv(ROOT / "data" / "meta" / "passive_periods.csv", index=False)


def part_dlc(one, cfg, shard=0, n_shards=1):
    cov = pd.read_csv(ROOT / "results_a26" / "coverage.csv").iloc[shard::n_shards]
    inv = ROOT / "data_pool" / "meta" / (f"dlc_inventory_{shard}.csv" if n_shards > 1 else "dlc_inventory.csv")
    rows = []
    for _, r in cov.iterrows():
        side = r.camera if isinstance(r.camera, str) else "left"
        row = {"eid": r.eid, "camera": side}
        try:
            p = one.load_dataset(r.eid, f"_ibl_{side}Camera.dlc.pqt", download_only=True)
            row["path"], row["ok"] = str(p), True
        except Exception as e:  # noqa: BLE001
            row["ok"], row["error"] = False, f"{type(e).__name__}: {e}"
        rows.append(row)
        print(len(rows), row.get("ok"), r.eid, flush=True)
        pd.DataFrame(rows).to_csv(inv, index=False)


def part_sort0(one, cfg):
    rows = []
    for s in load_frozen(cfg)["sessions"]:
        for pid in str(s["pids"]).split(","):
            row = {"eid": s["eid"], "pid": pid}
            try:
                eid, pname = one.pid2eid(pid)
                coll = f"alf/{pname}/pykilosort"
                row["collection"] = coll
                for f in SORT0_FILES:
                    p = one.load_dataset(eid, f, collection=coll, revision=SORT0_REV, download_only=True)
                    if "#" in str(p.parent.name) and not (f == "clusters.metrics.pqt" and SORT0_REV in p.parent.name):
                        raise RuntimeError(f"{f}: resolved to a revision folder {p.parent.name}")
                    row[f] = str(p)
                n_cl = len(np.load(row["clusters.channels.npy"]))
                n_met = len(pd.read_parquet(row["clusters.metrics.pqt"]))
                if n_cl != n_met:
                    raise RuntimeError(f"metrics rows {n_met} != clusters {n_cl}")
                row["n_clusters"] = n_cl
                row["ok"] = True
            except Exception as e:  # noqa: BLE001
                row["ok"], row["error"] = False, f"{type(e).__name__}: {e}"
            rows.append(row)
            print(row.get("ok"), s["eid"], pid, row.get("error", ""), flush=True)
            pd.DataFrame(rows).to_csv(ROOT / "data" / "meta" / "sort0_inventory.csv", index=False)


def part_movement0(one, cfg):
    """A44: wheel and left-camera motion energy (default revision) for the 16 original sessions."""
    rows = []
    for s in load_frozen(cfg)["sessions"]:
        row = {"eid": s["eid"]}
        for k, f in (("wheel_pos", "_ibl_wheel.position.npy"), ("wheel_t", "_ibl_wheel.timestamps.npy"),
                     ("me", "leftCamera.ROIMotionEnergy.npy"), ("cam_t", "_ibl_leftCamera.times.npy")):
            try:
                row[k] = str(one.load_dataset(s["eid"], f, download_only=True))
            except Exception as e:  # noqa: BLE001
                row[k] = None
                row[f"{k}_error"] = f"{type(e).__name__}: {e}"
        rows.append(row)
        print(row, flush=True)
    pd.DataFrame(rows).to_csv(ROOT / "data" / "meta" / "movement0_inventory.csv", index=False)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--part", required=True, choices=["passive", "dlc", "sort0", "movement0"])
    ap.add_argument("--shard", type=int, default=0)
    ap.add_argument("--n-shards", type=int, default=1)
    args = ap.parse_args()
    cfg = load_config()
    one = get_one(cfg)
    if args.part == "dlc":
        part_dlc(one, cfg, args.shard, args.n_shards)
    else:
        {"passive": part_passive, "sort0": part_sort0, "movement0": part_movement0}[args.part](one, cfg)


if __name__ == "__main__":
    main()
