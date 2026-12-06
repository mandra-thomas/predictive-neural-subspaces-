"""A34 (exploratory; AMENDMENTS.md, "Follow-ups A30 to A35"): slow-state gate for nonstationary (ramp, step) and
lapse-acting states.

  --stage library  one included pair per session (as A27; 161 pairs): pns.followups.gate_pair_ext.
                   Writes results_a34_gate/library/{key}.parquet and meta/{key}.json; finished pairs are skipped.
  --stage gate     rejection rates over 1,000 resamples of 74 mice (sequence-level one-sided sign-flip, alpha 0.05)
                   for J0 vs pseudo, J0 vs swap (rank and centred), per condition and period; plausibility ratios;
                   the pre-specified reading. Writes results_a34_gate/gate.json, rates.csv.
"""
import argparse
import importlib.util
import json

import numpy as np
import pandas as pd

from pns.config import ROOT, load_config, session_seed
from pns.followups import gate_pair_ext
from pns.runner import load_npz, log_run

OUT = ROOT / "results_a34_gate"
STATS = {"rank_pseudo": "J0 vs pseudo (A23)", "rank_swap": "J0 vs swap, rank (A24)", "c_swap": "J0 vs swap, centred"}


def _mod(name, file):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


G53 = _mod("g53", "53_gate_A27.py")
G41 = G53.G41


def _work(key, path, info):
    f = OUT / "library" / f"{key}.parquet"
    if f.exists():
        return "skipped"
    rows, meta = gate_pair_ext(load_npz(path), np.random.default_rng(session_seed(key, load_config()["seed"], "a34")))
    pd.DataFrame(rows).assign(key=key, **info).to_parquet(f)
    (OUT / "meta" / f"{key}.json").write_text(json.dumps({k: float(v) for k, v in meta.items()}))
    return "done"


def stage_library(cfg, n_jobs, limit=None):
    for d in ("library", "meta"):
        (OUT / d).mkdir(parents=True, exist_ok=True)
    jobs = G53.pairs(cfg)[:limit]
    from joblib import Parallel, delayed

    def safe(k, p, i):
        try:
            return _work(k, p, i)
        except Exception as e:  # noqa: BLE001
            (OUT / "library" / f"{k}.error.txt").write_text(f"{type(e).__name__}: {e}")
            return "error"
    res = Parallel(n_jobs=n_jobs, verbose=5)(delayed(safe)(k, p, i) for k, p, i in jobs)
    msg = f"A34 gate library: {len(jobs)} pairs; {res.count('done')} done, {res.count('error')} errors"
    print(msg)
    log_run(cfg, "62_gate_A34 library", msg)


def stage_gate(cfg):
    lib = pd.concat([pd.read_parquet(f) for f in sorted((OUT / "library").glob("*.parquet"))], ignore_index=True)
    lib["cond"] = lib.apply(lambda r: f"{r.condition}|w{r.w:g}|a{r.a:g}", axis=1)
    rng = np.random.default_rng(5434)
    mice = np.array(sorted(lib.subject.unique()))
    draws = [rng.choice(mice, G41.N_MICE, replace=True) for _ in range(G41.N_RESAMPLE)]
    meta = pd.DataFrame([json.loads(f.read_text()) for f in sorted((OUT / "meta").glob("*.json"))])
    rows = []
    for (cond, P), d in lib.groupby(["cond", "period"]):
        mm = d.groupby(["subject", "sequence_id"])[list(STATS)].mean().reset_index().set_index("subject")
        kind, w = d.condition.iloc[0], d.w.iloc[0]
        r = {"cond": cond, "period": P, "condition": kind, "w": w, "a": d.a.iloc[0],
             "median_real": float(d.real.median()), "median_corr_pseudo": float(d.corr_pseudo.median()),
             "plaus_signed": float(meta[f"var_ratio_{kind}_{w:g}"].median()) if kind != "null" else 1.0,
             "plaus_easy": float(meta[f"easy_ratio_{kind}_{w:g}"].median()) if kind != "null" else 1.0}
        for s in STATS:
            rej = np.array([G41._reject_seq(mm.loc[dr].groupby("sequence_id")[s].mean().to_numpy(), +1) for dr in draws])
            r[f"rej_{s}"] = float(np.mean(rej > 0))
        rows.append(r)
    rates = pd.DataFrame(rows)
    rates.to_csv(OUT / "rates.csv", index=False)
    real_signed, real_easy = float(meta.var_ratio_real.median()), float(meta.easy_ratio_real.median())
    hi_s, hi_e = max(1.5, real_signed), max(1.5, real_easy)
    ref = rates[(rates.period == 20.0) & (rates.a <= 0.1) & (rates.condition != "null")].copy()
    ref["plausible"] = np.where(ref.condition.str.endswith("bias"), ref.plaus_signed.between(1.0, hi_s),
                                ref.plaus_easy.between(1.0, hi_e))
    reading = {}
    for s in STATS:
        bad = ref[ref.plausible & (ref[f"rej_{s}"] > 0.10)]
        reading[s] = {"cannot_distinguish": bool(len(bad)), "offending": bad.cond.tolist(),
                      "max_rej_plausible": float(ref[ref.plausible][f"rej_{s}"].max()) if ref.plausible.any() else None}
    out = {"n_pairs": int(lib.key.nunique()), "n_mice": int(len(mice)),
           "real_ratio_signed_median": real_signed, "real_ratio_easy_median": real_easy,
           "plausible_window_signed": [1.0, hi_s], "plausible_window_easy": [1.0, hi_e],
           "null_rejection_20min": {s: float(rates[(rates.condition == "null") & (rates.period == 20.0)][f"rej_{s}"].iloc[0])
                                    for s in STATS},
           "reading": reading}
    (OUT / "gate.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    pd.set_option("display.width", 250)
    print(rates[rates.period == 20.0].drop(columns=["cond"]).round(3).to_string(index=False))
    log_run(cfg, "62_gate_A34 gate", json.dumps({s: reading[s]["cannot_distinguish"] for s in STATS}))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--stage", required=True, choices=["library", "gate"])
    ap.add_argument("--n-jobs", type=int, default=8)
    ap.add_argument("--limit", type=int, default=None, help="first N pairs only (smoke test)")
    args = ap.parse_args()
    cfg = load_config()
    stage_library(cfg, args.n_jobs, args.limit) if args.stage == "library" else stage_gate(cfg)


if __name__ == "__main__":
    main()
