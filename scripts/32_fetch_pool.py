"""A21 (post hoc, prospectively documented): download and preprocess the confirmatory pool.

For each session of data_pool/meta/pool.json, in the frozen order, and each listed region: load the region's good
units, the trial table, the BWM mask and the wheel (pns.io_ibl.load_session), preprocess exactly as
scripts/02_preprocess.py does (pns.pipeline.preprocess_session), apply the same inclusion checks, and write
data_pool/interim/{eid}__{region}.npz plus a .status.json. Computes no outcome. Resumable: finished pairs are
skipped. Network errors are retried 3 times with backoff; persistent failures are written to the status file with
the reason. If the ONE cache grows past --max-cache-gb, raw spike files of sessions already preprocessed are deleted.
"""
import argparse
import json
import shutil
import time
import traceback
from pathlib import Path

import numpy as np

from pns.config import ROOT, load_config
from pns.runner import log_run, write_json

POOL = ROOT / "data_pool"


def dir_gb(p: Path) -> float:
    return sum(f.stat().st_size for f in p.rglob("*") if f.is_file()) / 1e9


def process_session(eid: str, pairs: list[dict], cfg: dict, max_cache_gb: float) -> list[dict]:
    from pns.io_ibl import get_one, load_session
    from pns.pipeline import preprocess_session
    out_dir = POOL / "interim"
    out_dir.mkdir(parents=True, exist_ok=True)
    inc = cfg["inclusion"]
    todo = [p for p in pairs if not (out_dir / f"{eid}__{p['region']}.status.json").exists()]
    res = []
    if not todo:
        return [{"eid": eid, "region": p["region"], "skipped": True} for p in pairs]
    one = None
    for p in todo:
        region = p["region"]
        stem = out_dir / f"{eid}__{region}"
        status = None
        for attempt in range(3):
            try:
                one = one or get_one(cfg)
                raw = load_session(one, cfg, eid, p["pids"].split(","), region)
                pre = preprocess_session(raw["spike_times"], raw["spike_clusters"], raw["n_units"], raw["trials"],
                                         raw["mask"], raw["wheel_t"], raw["wheel_v"], cfg)
                n_trials, n_units = int(pre["mask"].sum()), int(pre["counts"].shape[1])
                reasons = []
                if n_trials < inc["min_trials"]:
                    reasons.append(f"masked trials {n_trials} < {inc['min_trials']}")
                if n_units < inc["min_units"]:
                    reasons.append(f"units after rate filter {n_units} < {inc['min_units']}")
                if not pre["prior_pleft_corr"] > 0:
                    reasons.append(f"prior/probabilityLeft corr {pre['prior_pleft_corr']:.2f} <= 0")
                np.savez_compressed(stem.with_suffix(".npz"), **pre)
                status = {"included": not reasons, "reason": "; ".join(reasons), "n_trials_masked": n_trials,
                          "n_units": n_units, "T_bins": int(pre["counts"].shape[0]),
                          "prior_pleft_corr": pre["prior_pleft_corr"], "median_trial_s": pre["median_trial_s"],
                          "subject": p["subject"], "sequence_id": p["sequence_id"]}
                break
            except AssertionError as e:      # brainwidemap truncate_to_pass could not make the session pass
                status = {"included": False, "reason": f"truncate_to_pass: {e}"}
                break
            except ValueError as e:          # e.g. no good units in region after loading
                status = {"included": False, "reason": f"ValueError: {e}"}
                break
            except Exception as e:           # network or server errors: retry with backoff
                status = {"included": False, "reason": f"failed after retries: {type(e).__name__}: {e}",
                          "tb": traceback.format_exc()[-2000:]}
                one = None
                time.sleep(30 * (attempt + 1))
        write_json(stem.with_suffix(".status.json"), status)
        res.append({"eid": eid, "region": region, **{k: status[k] for k in ("included", "reason")}})
    cache = Path(cfg["paths"]["one_cache"])
    if max_cache_gb and dir_gb(cache) > max_cache_gb:
        try:
            from pns.io_ibl import get_one as _g
            sp = (one or _g(cfg)).eid2path(eid)
            for f in Path(sp).rglob("spikes.*"):
                f.unlink()
        except Exception:
            pass
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--n-jobs", type=int, default=4)
    ap.add_argument("--limit", type=int, default=None, help="only the first N sessions in the frozen order")
    ap.add_argument("--max-cache-gb", type=float, default=300.0)
    ap.add_argument("--reverse", action="store_true",
                    help="walk the frozen order from the end (for a second, parallel downloader)")
    args = ap.parse_args()
    cfg = load_config()
    pool = json.loads((POOL / "meta" / "pool.json").read_text())
    by_eid = {}
    for p in pool["pairs"]:
        by_eid.setdefault(p["eid"], []).append(p)
    order = pool["session_order"][: args.limit] if args.limit else pool["session_order"]
    if args.reverse:
        order = order[::-1]
    from joblib import Parallel, delayed
    t0 = time.time()
    out = Parallel(n_jobs=args.n_jobs, backend="loky")(
        delayed(process_session)(e, by_eid[e], cfg, args.max_cache_gb) for e in order)
    flat = [r for rs in out for r in rs]
    n_inc = sum(1 for r in flat if r.get("included"))
    n_skip = sum(1 for r in flat if r.get("skipped"))
    msg = (f"A21 pool fetch: {len(order)} sessions, {len(flat)} pairs: {n_inc} newly included, {n_skip} already done, "
           f"{len(flat) - n_inc - n_skip} excluded or failed; {time.time() - t0:.0f} s")
    print(msg)
    log_run(cfg, "32_fetch_pool", msg)


if __name__ == "__main__":
    main()
