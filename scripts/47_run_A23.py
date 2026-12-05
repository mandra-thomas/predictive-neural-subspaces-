"""A23 (post hoc, prospectively documented; AMENDMENTS.md A23): the joint latent model on real sessions.

  --set pool  every included pool pair -> results_a23_pool/sessions/ (only after the A23 entry and the gate,
              scripts/46_gate_A23.py, are committed)

Per pair: {key}_stats.parquet (J0, J1, J2, size, B1, JB1: real, pseudo quantiles, p, rank, corrected),
{key}_profile.parquet (every candidate latent: held-out activity gain real / pseudo median / corrected, held-out
choice log-likelihood gain), {key}_meta.json. Finished pairs are skipped. Prints counts only.
"""
import argparse
import importlib.util
import time

import numpy as np

from pns.a23 import analyse_session
from pns.config import ROOT, load_config, session_seed
from pns.runner import load_npz, log_run, write_json

_spec = importlib.util.spec_from_file_location("r34", ROOT / "scripts" / "34_run_A21.py")
R34 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(R34)


def work(key, path, info, out_dir):
    if (out_dir / f"{key}_meta.json").exists():
        return "skipped"
    t0 = time.time()
    res = analyse_session(load_npz(path), np.random.default_rng(session_seed(key, load_config()["seed"], "a23")))
    for name in ("stats", "profile"):
        res[name].assign(key=key, **info).to_parquet(out_dir / f"{key}_{name}.parquet")
    write_json(out_dir / f"{key}_meta.json", {"key": key, **info, **res["meta"], "seconds": time.time() - t0})
    return "done"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--set", required=True, choices=["pool"])
    ap.add_argument("--n-jobs", type=int, default=8)
    args = ap.parse_args()
    cfg = load_config()
    if not (ROOT / "results_a23_gate" / "gate.json").exists():
        raise SystemExit("results_a23_gate/gate.json missing: run 46_gate_A23.py first")
    out_dir = ROOT / f"results_a23_{args.set}" / "sessions"
    out_dir.mkdir(parents=True, exist_ok=True)
    jobs = R34.jobs_for(args.set, cfg)
    from joblib import Parallel, delayed

    def safe(k, p, i):
        try:
            return work(k, p, i, out_dir)
        except Exception as e:  # noqa: BLE001
            write_json(out_dir / f"{k}_error.json", {"key": k, "error": f"{type(e).__name__}: {e}"})
            return "error"
    res = Parallel(n_jobs=args.n_jobs, verbose=5)(delayed(safe)(k, p, i) for k, p, i in jobs)
    counts = {s: res.count(s) for s in ("done", "skipped", "error")}
    msg = f"A23 {args.set}: {len(jobs)} pairs available; {counts}"
    print(msg)
    log_run(cfg, f"47_run_A23 {args.set}", msg)


if __name__ == "__main__":
    main()
