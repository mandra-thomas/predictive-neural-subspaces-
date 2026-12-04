"""A22 simulation gate (AMENDMENTS.md A22). Neural-outcome blind: every pair's real activity is rotated in trial
order (>= 100 trials) before use, so its alignment with the real task is destroyed; known signals are then planted.

  --stage library   per pool pair, pns.a22.gate_session: conditions null (nothing planted), short (stim_2), ideal
                    (ideal prior), long (stim_32), act (act_8), beh (behaviour prior), at the amplitudes GATE_AMPS.
                    Writes results_a22_gate/library/{key}.parquet; finished pairs are skipped (--reverse runs the
                    list backwards so a second process can share the work).
  --stage gate      N_RESAMPLE resamples of 74 mice (with replacement, each mouse with all its pairs): the
                    registered mouse-level test of each confirmatory target in each condition. Writes
                    results_a22_gate/gate.json (rejection rates, eligibility) and profiles.csv (median-over-mice
                    corrected R^2 of every target in every condition: does the timescale profile recover the plant?).

Eligibility (fixed before the library is built): a test is eligible for a positive reading if its rejection rate is
<= 0.10 (alpha 0.05) in every condition where its effect is absent by construction, at both amplitudes; it is
powered if it rejects in >= 0.80 of resamples in its target condition at the realistic amplitude (0.045). A
positive reading from an ineligible test is capped at "inconclusive"; a null reading from an unpowered test is
reported as "not detected, underpowered", never as absence.
"""
import argparse
import json

import numpy as np
import pandas as pd
from scipy.stats import wilcoxon

import importlib.util
from pns.a22 import GATE_AMPS, gate_session
from pns.config import ROOT, load_config, session_seed
from pns.runner import load_npz, log_run

OUT = ROOT / "results_a22_gate"
N_RESAMPLE = 1000
N_MICE = 74
ALPHA = 0.05
# effect absent by construction (false-positive conditions) and present (power condition, sign)
TESTS = {
    "K1_bayes_resid": {"target": "bayes_resid", "sign": +1, "absent": ["null", "short", "long", "act", "beh"],
                       "present": "ideal"},
    "K2_act_resid": {"target": "act_resid", "sign": +1, "absent": ["null", "short", "ideal", "long"],
                     "present": "act"},
    "K3_stim_resid": {"target": "stim_resid", "sign": +1, "absent": ["null", "act"], "present": "short"},
    "K4_long_resid": {"target": "long_resid", "sign": +1, "absent": ["null", "short", "act"], "present": "long"},
    "K5_beh_minus_prior": {"target": "beh_minus_prior", "sign": 0, "absent": ["null"], "present": "beh"},
}

_spec = importlib.util.spec_from_file_location("r34", ROOT / "scripts" / "34_run_A21.py")
R34 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(R34)


def _work(key, path, info):
    f = OUT / "library" / f"{key}.parquet"
    if f.exists():
        return "skipped"
    rng = np.random.default_rng(session_seed(key, load_config()["seed"], "a22gate"))
    df = gate_session(load_npz(path), rng)
    tmp = f.with_suffix(".tmp")
    df.assign(key=key, **info).to_parquet(tmp)
    tmp.rename(f)
    return "done"


def stage_library(cfg, n_jobs, reverse):
    (OUT / "library").mkdir(parents=True, exist_ok=True)
    jobs = R34.jobs_for("pool", cfg)
    if reverse:
        jobs = jobs[::-1]
    from joblib import Parallel, delayed
    res = Parallel(n_jobs=n_jobs, verbose=5)(delayed(_work)(k, p, i) for k, p, i in jobs)
    msg = f"A22 gate library: {len(jobs)} pairs; {res.count('done')} done"
    print(msg)
    log_run(cfg, "41_gate_A22 library", msg)


def _table():
    lib = pd.concat([pd.read_parquet(f) for f in sorted((OUT / "library").glob("*.parquet"))], ignore_index=True)
    piv = lib.pivot_table(index=["key", "subject", "condition", "amp"], columns="target", values="corrected")
    piv["beh_minus_prior"] = piv["beh_prior"] - piv["prior"]
    return lib, piv.reset_index()


def _reject(mouse_vals: np.ndarray, sign: int) -> int:
    """+1 / -1 if the mouse-level Wilcoxon rejects in that direction at ALPHA (one-sided for sign != 0, two-sided
    otherwise), else 0."""
    if sign > 0:
        return int(wilcoxon(mouse_vals, alternative="greater").pvalue < ALPHA)
    p = wilcoxon(mouse_vals).pvalue
    return 0 if p >= ALPHA else int(np.sign(np.median(mouse_vals)))


def stage_gate(cfg):
    lib, piv = _table()
    rng = np.random.default_rng(4122)
    mice = np.array(sorted(piv.subject.unique()))
    out = {"n_pairs": int(piv.key.nunique()), "n_mice": int(len(mice)), "n_resample": N_RESAMPLE,
           "amps": list(GATE_AMPS), "rates": {}, "medians": {}}
    draws = [rng.choice(mice, N_MICE, replace=True) for _ in range(N_RESAMPLE)]
    for (cond, amp), d in piv.groupby(["condition", "amp"]):
        mm = d.groupby("subject")[[t["target"] for t in TESTS.values()]].mean()
        lab = f"{cond}@{amp:g}"
        out["rates"][lab], out["medians"][lab] = {}, {}
        for name, t in TESTS.items():
            v = mm[t["target"]]
            rej = [_reject(v.loc[dr].to_numpy(), t["sign"]) for dr in draws]
            out["rates"][lab][name] = {"pos": float(np.mean(np.array(rej) > 0)),
                                       "neg": float(np.mean(np.array(rej) < 0))}
            out["medians"][lab][name] = float(v.median())
    elig = {}
    for name, t in TESTS.items():
        fpr = {f"{c}@{a:g}": out["rates"][f"{c}@{a:g}"][name]["pos" if t["sign"] > 0 else "pos"]
               + (out["rates"][f"{c}@{a:g}"][name]["neg"] if t["sign"] == 0 else 0.0)
               for c in t["absent"] for a in ([0.0] if c == "null" else GATE_AMPS)}
        pw = out["rates"][f"{t['present']}@{GATE_AMPS[0]:g}"][name]["pos"]
        pw_strong = out["rates"][f"{t['present']}@{GATE_AMPS[1]:g}"][name]["pos"]
        extra = {}
        if t["sign"] == 0:                      # K5 must also detect the opposite direction under the ideal plant
            extra = {"power_ideal_negative": out["rates"][f"ideal@{GATE_AMPS[0]:g}"][name]["neg"]}
        elig[name] = {"max_false_positive": float(max(fpr.values())), "false_positive": fpr,
                      "power_realistic": pw, "power_strong": pw_strong, **extra,
                      "eligible": bool(max(fpr.values()) <= 0.10), "powered": bool(pw >= 0.80)}
    out["eligibility"] = elig
    prof = lib.groupby(["condition", "amp", "target", "subject"]).corrected.mean().groupby(
        ["condition", "amp", "target"]).median().unstack("target")
    prof.to_csv(OUT / "profiles.csv")
    (OUT / "gate.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(elig, indent=1))
    log_run(cfg, "41_gate_A22 gate", json.dumps({k: (v["eligible"], v["powered"]) for k, v in elig.items()}))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--stage", required=True, choices=["library", "gate"])
    ap.add_argument("--n-jobs", type=int, default=4)
    ap.add_argument("--reverse", action="store_true")
    args = ap.parse_args()
    cfg = load_config()
    if args.stage == "library":
        stage_library(cfg, args.n_jobs, args.reverse)
    else:
        stage_gate(cfg)


if __name__ == "__main__":
    main()
