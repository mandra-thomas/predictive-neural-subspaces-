"""A21 Stages 4 and 5 (post hoc relative to the registered study; prospectively documented): run the A21 session
analysis (pns.a21.analyse_session) on real sessions.

  --set dev   the 16 development MOs sessions (data/interim/{eid}.npz) -> results_a21_dev/sessions/
  --set pool  every included pair of the frozen pool (data_pool/interim/{eid}__{region}.npz, status included) ->
              results_a21_pool/sessions/, in the frozen session order

Per pair it writes {key}_scores.parquet, {key}_slopes.parquet, {key}_spectra.parquet and {key}_meta.json. Finished
pairs are skipped. It prints and logs counts only, never an outcome summary (A21 rule 5).
"""
import argparse
import os
import json
import time

import numpy as np

from pns.a21 import analyse_session
from pns.config import ROOT, load_config, load_frozen, session_seed
from pns.runner import load_npz, log_run, write_json

# Output-folder suffix for the post hoc fixed rerun (PNS_A21_SUFFIX=_fixed); empty for the committed A21 run.
SUF = os.environ.get("PNS_A21_SUFFIX", "")


def jobs_for(which: str, cfg: dict) -> list[tuple[str, str, dict]]:
    if which == "dev":
        return [(s["eid"], ROOT / "data" / "interim" / f"{s['eid']}.npz",
                 {"subject": s["subject"], "region": "MOs"}) for s in load_frozen(cfg)["sessions"]]
    pool = json.loads((ROOT / "data_pool" / "meta" / "pool.json").read_text())
    rank = {e: i for i, e in enumerate(pool["session_order"])}
    out = []
    for p in sorted(pool["pairs"], key=lambda q: (rank[q["eid"]], q["region"])):
        key = f"{p['eid']}__{p['region']}"
        st = ROOT / "data_pool" / "interim" / f"{key}.status.json"
        if st.exists() and json.loads(st.read_text()).get("included"):
            out.append((key, ROOT / "data_pool" / "interim" / f"{key}.npz",
                        {"subject": p["subject"], "region": p["region"], "sequence_id": p["sequence_id"],
                         "eid": p["eid"]}))
    return out


def work(key, path, info, out_dir, cfg):
    if (out_dir / f"{key}_meta.json").exists():
        return "skipped"
    t0 = time.time()
    pre = load_npz(path)
    res = analyse_session(pre, cfg, np.random.default_rng(session_seed(key, cfg["seed"], "a21")))
    for name in ("scores", "slopes", "spectra"):
        res[name].assign(key=key, **info).to_parquet(out_dir / f"{key}_{name}.parquet")
    write_json(out_dir / f"{key}_meta.json", {"key": key, **info, **res["meta"], "seconds": time.time() - t0})
    return "done"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--set", required=True, choices=["dev", "pool"])
    ap.add_argument("--n-jobs", type=int, default=14)
    args = ap.parse_args()
    cfg = load_config()
    out_dir = ROOT / f"results_a21_{args.set}{SUF}" / "sessions"
    out_dir.mkdir(parents=True, exist_ok=True)
    jobs = jobs_for(args.set, cfg)
    from joblib import Parallel, delayed

    def safe(k, p, i):
        try:
            return work(k, p, i, out_dir, cfg)
        except Exception as e:  # noqa: BLE001
            write_json(out_dir / f"{k}_error.json", {"key": k, "error": f"{type(e).__name__}: {e}"})
            return "error"
    res = Parallel(n_jobs=args.n_jobs, verbose=5)(delayed(safe)(k, p, i) for k, p, i in jobs)
    counts = {s: res.count(s) for s in ("done", "skipped", "error")}
    msg = f"A21 {args.set}: {len(jobs)} pairs available; {counts}"
    print(msg)
    log_run(cfg, f"34_run_A21 {args.set}", msg)


if __name__ == "__main__":
    main()
