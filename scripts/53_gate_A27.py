"""A27 (exploratory; AMENDMENTS.md A27): shared slow-state simulation gate, at every A28 detrend period.

  --stage library  one included pair per session (first region in pool order; 161 pairs): pns.slowstate.gate_pair.
                   Writes results_a27_gate/library/{key}.parquet and meta/{key}.json; finished pairs are skipped.
  --stage gate     rejection rates over 1,000 resamples of 74 mice (sequence-level one-sided sign-flip, alpha 0.05)
                   for J0 vs pseudo, J0 vs swap and Delta, per condition and period; Delta eligibility and power;
                   recording-informed plausibility (variance ratios). Writes results_a27_gate/gate.json, rates.csv.
"""
import argparse
import importlib.util
import json

import numpy as np
import pandas as pd

from pns.config import ROOT, load_config, session_seed
from pns.runner import load_npz, log_run
from pns.slowstate import gate_pair

OUT = ROOT / "results_a27_gate"
STATS = {"rank_pseudo": "J0 vs pseudo (A23)", "rank_swap": "J0 vs swap (A24)", "delta": "Delta past - future"}


def _mod(name, file):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


R34 = _mod("r34", "34_run_A21.py")
G41 = _mod("g41", "41_gate_A22.py")


def pairs(cfg):
    seen, out = set(), []
    for k, p, i in R34.jobs_for("pool", cfg):
        if i["eid"] not in seen:
            seen.add(i["eid"])
            out.append((k, p, i))
    return out


def _work(key, path, info):
    f = OUT / "library" / f"{key}.parquet"
    if f.exists():
        return "skipped"
    rows, meta = gate_pair(load_npz(path), np.random.default_rng(session_seed(key, load_config()["seed"], "a27")))
    pd.DataFrame(rows).assign(key=key, **info).to_parquet(f)
    (OUT / "meta" / f"{key}.json").write_text(json.dumps({k: float(v) for k, v in meta.items()}))
    return "done"


def stage_library(cfg, n_jobs):
    for d in ("library", "meta"):
        (OUT / d).mkdir(parents=True, exist_ok=True)
    jobs = pairs(cfg)
    from joblib import Parallel, delayed

    def safe(k, p, i):
        try:
            return _work(k, p, i)
        except Exception as e:  # noqa: BLE001
            (OUT / "library" / f"{k}.error.txt").write_text(f"{type(e).__name__}: {e}")
            return "error"
    res = Parallel(n_jobs=n_jobs, verbose=5)(delayed(safe)(k, p, i) for k, p, i in jobs)
    msg = f"A27 gate library: {len(jobs)} pairs; {res.count('done')} done, {res.count('error')} errors"
    print(msg)
    log_run(cfg, "53_gate_A27 library", msg)


def stage_gate(cfg):
    lib = pd.concat([pd.read_parquet(f) for f in sorted((OUT / "library").glob("*.parquet"))], ignore_index=True)
    lib["cond"] = lib.apply(lambda r: f"{r.condition}|tau{r.tau_u:g}|b{r.b:g}|a{r.a:g}", axis=1)
    rng = np.random.default_rng(5327)
    mice = np.array(sorted(lib.subject.unique()))
    draws = [rng.choice(mice, G41.N_MICE, replace=True) for _ in range(G41.N_RESAMPLE)]
    rows = []
    for (cond, P), d in lib.groupby(["cond", "period"]):
        mm = d.groupby(["subject", "sequence_id"])[list(STATS)].mean().reset_index().set_index("subject")
        r = {"cond": cond, "period": P, "condition": d.condition.iloc[0], "tau_u": d.tau_u.iloc[0], "b": d.b.iloc[0],
             "a": d.a.iloc[0], "median_real": float(d.real.median()), "median_delta": float(d.delta.median()),
             "median_corr_pseudo": float(d.corr_pseudo.median())}
        for s in STATS:
            rej = np.array([G41._reject_seq(mm.loc[dr].groupby("sequence_id")[s].mean().to_numpy(), +1) for dr in draws])
            r[f"rej_{s}"] = float(np.mean(rej > 0))
        rows.append(r)
    rates = pd.DataFrame(rows)
    rates.to_csv(OUT / "rates.csv", index=False)
    meta = pd.DataFrame([json.loads(f.read_text()) for f in sorted((OUT / "meta").glob("*.json"))])
    plaus = {c: float(meta[c].median()) for c in meta.columns if c.startswith("var_ratio")}
    ref = rates[rates.period == 20.0]
    fp = ref[ref.condition.isin(["null", "S"])]["rej_delta"]
    pw = ref[(ref.condition == "H_sel") & (ref.a == 0.05)]["rej_delta"]
    out = {"n_pairs": int(lib.key.nunique()), "n_mice": int(len(mice)), "plausibility_var_ratio_median": plaus,
           "delta_eligibility": {"max_false_positive_at_20min": float(fp.max()), "eligible": bool(fp.max() <= 0.10),
                                 "power_H_sel_a0.05_at_20min": float(pw.iloc[0]), "powered": bool(pw.iloc[0] >= 0.80)}}
    (OUT / "gate.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    pd.set_option("display.width", 250)
    print(rates[rates.period == 20.0].drop(columns=["cond"]).round(3).to_string(index=False))
    log_run(cfg, "53_gate_A27 gate", json.dumps(out["delta_eligibility"]))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--stage", required=True, choices=["library", "gate"])
    ap.add_argument("--n-jobs", type=int, default=8)
    args = ap.parse_args()
    cfg = load_config()
    stage_library(cfg, args.n_jobs) if args.stage == "library" else stage_gate(cfg)


if __name__ == "__main__":
    main()
