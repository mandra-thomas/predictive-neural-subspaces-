"""A26 data (AMENDMENTS.md A26): fetch video-derived movement and arousal data for every pool session, and inventory it.

Per session (one ONE query per session; public IBL data):
  inventory  which of the datasets below exist (any revision), their sizes, and the session's video QC
             (extended_qc videoLeft / videoRight / dlcLeft / dlcRight where present)
  fetch      leftCamera.ROIMotionEnergy.npy, _ibl_leftCamera.times.npy, _ibl_leftCamera.features.pqt (pupil),
             licks.times.npy, _ibl_wheel.position.npy, _ibl_wheel.timestamps.npy (default revision), into the ONE
             cache; the right camera's motion energy, times and features only if the left camera's are missing.
Writes data_pool/meta/movement_inventory.csv (one row per session). Network: public IBL server only. Nothing is
derived from neural data here.
"""
import json

import pandas as pd

from pns.config import ROOT, load_config
from pns.io_ibl import get_one

WANT = {"me_left": "leftCamera.ROIMotionEnergy.npy", "times_left": "_ibl_leftCamera.times.npy",
        "feat_left": "_ibl_leftCamera.features.pqt", "licks": "licks.times.npy",
        "wheel_pos": "_ibl_wheel.position.npy", "wheel_t": "_ibl_wheel.timestamps.npy"}
RIGHT = {"me_right": "rightCamera.ROIMotionEnergy.npy", "times_right": "_ibl_rightCamera.times.npy",
         "feat_right": "_ibl_rightCamera.features.pqt"}
QC_KEYS = ("videoLeft", "videoRight", "dlcLeft", "dlcRight", "_videoLeft_pin_state", "_videoLeft_framerate")


def main():
    cfg = load_config()
    one = get_one(cfg)
    pool = json.loads((ROOT / "data_pool" / "meta" / "pool.json").read_text())
    eids = list(dict.fromkeys(pool["session_order"]))
    inc = set()
    for p in pool["pairs"]:
        st = ROOT / "data_pool" / "interim" / f"{p['eid']}__{p['region']}.status.json"
        if st.exists() and json.loads(st.read_text()).get("included"):
            inc.add(p["eid"])
    eids = [e for e in eids if e in inc]
    rows = []
    for i, eid in enumerate(eids):
        row = {"eid": eid}
        try:
            ds = one.list_datasets(eid, details=True).reset_index()
            names = ds.rel_path.str.split("/").str[-1]
            for k, n in {**WANT, **RIGHT}.items():
                hit = ds[(names == n) & ds.rel_path.str.startswith("alf/")]
                row[f"has_{k}"] = bool(len(hit))
                row[f"size_{k}"] = int(hit.file_size.max()) if len(hit) and hit.file_size.notna().any() else 0
            try:
                qc = one.alyx.rest("sessions", "read", id=eid).get("extended_qc") or {}
                for q in QC_KEYS:
                    if q in qc:
                        row[f"qc_{q}"] = json.dumps(qc[q]) if not isinstance(qc[q], (str, int, float, bool)) else qc[q]
            except Exception as e:  # noqa: BLE001
                row["qc_error"] = type(e).__name__
            fetch = dict(WANT)
            if not (row["has_me_left"] and row["has_times_left"]):
                fetch.update(RIGHT)
            for k, n in fetch.items():
                if not row.get(f"has_{k}"):
                    continue
                try:
                    one.load_dataset(eid, n, collection="alf", download_only=True)
                    row[f"got_{k}"] = True
                except Exception as e:  # noqa: BLE001
                    row[f"got_{k}"] = False
                    row[f"err_{k}"] = f"{type(e).__name__}: {str(e)[:120]}"
        except Exception as e:  # noqa: BLE001
            row["error"] = f"{type(e).__name__}: {str(e)[:200]}"
        rows.append(row)
        print(i + 1, len(eids), eid, flush=True)
    out = ROOT / "data_pool" / "meta" / "movement_inventory.csv"
    pd.DataFrame(rows).to_csv(out, index=False)
    print("wrote", out)


if __name__ == "__main__":
    main()
