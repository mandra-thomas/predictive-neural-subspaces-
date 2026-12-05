"""A22 gate, supplementary power at the pool's own signal size (post hoc, after the A22 pool outcome; AMENDMENTS.md
note 15). Reading rules are unchanged; this measures how much the K5 "powered" label is worth.

The registered "realistic" amplitude (0.045) was calibrated on 24 rotated pairs to give a median planted corrected R^2
of about 0.01 to 0.02; over the full gate library it gave a median (over mice) of 0.041 for the planted ideal prior
and 0.038 for the planted behaviour prior, against 0.015 and 0.018 decoded from the real pool. This script plants the
two signals K5 is about (behaviour prior; ideal prior, for the opposite direction) at smaller amplitudes into the same
kind of rotated activity (new rotations: seed salt "a22gate_matched"), and reports, at each amplitude, the median
planted corrected R^2 and K5's rejection rates under both versions of the test (1,000 resamples of 74 mice).

  --stage library   writes results_a22_gate/library_matched/{key}.parquet (resumable)
  --stage power     writes results_a22_gate/power_matched.json
"""
import argparse
import importlib.util
import json

import numpy as np
import pandas as pd

from pns.a22 import PLANTS, gate_session
from pns.config import ROOT, load_config, session_seed
from pns.runner import load_npz, log_run

OUT = ROOT / "results_a22_gate"
AMPS = (0.025, 0.03, 0.035)
COND = {k: PLANTS[k] for k in ("beh", "ideal")}

_spec = importlib.util.spec_from_file_location("g41", ROOT / "scripts" / "41_gate_A22.py")
G41 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G41)


def _work(key, path, info):
    f = OUT / "library_matched" / f"{key}.parquet"
    if f.exists():
        return "skipped"
    rng = np.random.default_rng(session_seed(key, load_config()["seed"], "a22gate_matched"))
    df = gate_session(load_npz(path), rng, amps=AMPS, plants=COND)
    tmp = f.with_suffix(".tmp")
    df.assign(key=key, **info).to_parquet(tmp)
    tmp.rename(f)
    return "done"


def stage_library(cfg, n_jobs):
    (OUT / "library_matched").mkdir(parents=True, exist_ok=True)
    from joblib import Parallel, delayed

    def safe(k, p, i):
        try:
            return _work(k, p, i)
        except Exception as e:  # noqa: BLE001
            (OUT / "library_matched" / f"{k}.error.txt").write_text(f"{type(e).__name__}: {e}")
            return "error"
    jobs = G41.R34.jobs_for("pool", cfg)
    res = Parallel(n_jobs=n_jobs, verbose=5)(delayed(safe)(k, p, i) for k, p, i in jobs)
    msg = f"A22 matched-size gate library: {len(jobs)} pairs; {res.count('done')} done, {res.count('error')} errors"
    print(msg)
    log_run(cfg, "45_gate_A22_matched library", msg)


def stage_power(cfg):
    lib = pd.concat([pd.read_parquet(f) for f in sorted((OUT / "library_matched").glob("*.parquet"))],
                    ignore_index=True)
    lib["rank"] = 0.5 - lib["p"]
    rng = np.random.default_rng(4123)
    t = G41.TESTS["K5_beh_minus_prior"]
    out = {"amps": list(AMPS), "n_resample": G41.N_RESAMPLE,
           "pool_reference": {"prior_mouse_median": 0.015, "beh_prior_mouse_median": 0.018}, "rows": []}
    for score, level in (("corrected", "mouse"), ("rank", "sequence")):
        piv = lib.pivot_table(index=["key", "subject", "sequence_id", "condition", "amp"], columns="target",
                              values=score)
        piv["beh_minus_prior"] = piv["beh_prior"] - piv["prior"]
        piv = piv.reset_index()
        mice = np.array(sorted(piv.subject.unique()))
        draws = [rng.choice(mice, G41.N_MICE, replace=True) for _ in range(G41.N_RESAMPLE)]
        for (cond, amp), d in piv.groupby(["condition", "amp"]):
            mm = d.groupby(["subject", "sequence_id"])[["beh_minus_prior", "prior", "beh_prior"]].mean().reset_index()
            mm = mm.set_index("subject")
            rej = []
            for dr in draws:
                sub = mm.loc[dr]
                if level == "mouse":
                    rej.append(G41._reject(sub[t["target"]].to_numpy(), 0))
                else:
                    rej.append(G41._reject_seq(sub.groupby("sequence_id")[t["target"]].mean().to_numpy(), 0))
            rej = np.array(rej)
            mouse_cor = (lib[(lib.condition == cond) & (lib.amp == amp)]
                         .groupby(["subject", "target"]).corrected.mean().unstack("target").median())
            out["rows"].append({"version": "registered" if level == "mouse" else "revised", "condition": cond,
                                "amp": float(amp), "reject_pos": float(np.mean(rej > 0)),
                                "reject_neg": float(np.mean(rej < 0)),
                                "planted_prior_mouse_median": float(mouse_cor["prior"]),
                                "planted_beh_prior_mouse_median": float(mouse_cor["beh_prior"])})
    (OUT / "power_matched.json").write_text(json.dumps(out, indent=1))
    print(pd.DataFrame(out["rows"]).round(3).to_string())
    log_run(cfg, "45_gate_A22_matched power", json.dumps(out["rows"]))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--stage", required=True, choices=["library", "power"])
    ap.add_argument("--n-jobs", type=int, default=12)
    args = ap.parse_args()
    cfg = load_config()
    stage_library(cfg, args.n_jobs) if args.stage == "library" else stage_power(cfg)


if __name__ == "__main__":
    main()
