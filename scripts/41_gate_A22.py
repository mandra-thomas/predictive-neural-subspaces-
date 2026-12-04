"""A22 simulation gate (AMENDMENTS.md A22). Neural-outcome blind: every pair's real activity is rotated in trial
order (>= 100 trials) before use, so its alignment with the real task is destroyed; known signals are then planted.

  --stage library   per pool pair, pns.a22.gate_session: conditions null (nothing planted), short (stim_2), ideal
                    (ideal prior), long (stim_32), act (act_8), beh (behaviour prior), at the amplitudes GATE_AMPS.
                    Writes results_a22_gate/library/{key}.parquet; finished pairs are skipped (--reverse runs the
                    list backwards so a second process can share the work).
  --stage gate      N_RESAMPLE resamples of 74 mice (with replacement, each mouse with all its pairs): each test in
                    each condition, in two versions: "registered" (corrected R^2, mouse means, mouse-level Wilcoxon)
                    and "revised" (rank score 0.5 - p, sequence means, exact sign-flip over the 12 sequences; added
                    after the first gate run showed the mouse-level test miscalibrated, before any pool outcome).
                    Writes results_a22_gate/gate.json and profiles_{corrected,rank}.csv (median over mice of every
                    target in every condition).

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
    def safe(k, p, i):
        try:
            return _work(k, p, i)
        except Exception as e:  # noqa: BLE001
            (OUT / "library" / f"{k}.error.txt").write_text(f"{type(e).__name__}: {e}")
            return "error"
    res = Parallel(n_jobs=n_jobs, verbose=5)(delayed(safe)(k, p, i) for k, p, i in jobs)
    msg = f"A22 gate library: {len(jobs)} pairs; {res.count('done')} done, {res.count('error')} errors"
    print(msg)
    log_run(cfg, "41_gate_A22 library", msg)


def _table(score="corrected"):
    """Per-pair scores, wide by target. score "corrected" (registered: real minus median pseudo R^2) or "rank"
    (revised after the gate: 0.5 minus the pseudo-session p-value, symmetric about 0 under the null)."""
    lib = pd.concat([pd.read_parquet(f) for f in sorted((OUT / "library").glob("*.parquet"))], ignore_index=True)
    lib["rank"] = 0.5 - lib["p"]
    piv = lib.pivot_table(index=["key", "subject", "sequence_id", "condition", "amp"], columns="target", values=score)
    piv["beh_minus_prior"] = piv["beh_prior"] - piv["prior"]
    return lib, piv.reset_index()


_SIGNS = np.array(np.meshgrid(*[[-1.0, 1.0]] * 12)).reshape(12, -1).T    # all 4096 sign patterns of 12 sequences


def signflip_p(x: np.ndarray, sign: int) -> float:
    """Exact sign-flip p over sequence means (one-sided towards sign, two-sided if sign == 0)."""
    x = np.asarray(x, float)
    null = _SIGNS[:, : len(x)] @ x / len(x)
    obs = x.mean()
    if sign > 0:
        return float(np.mean(null >= obs - 1e-12))
    return float(np.mean(np.abs(null) >= abs(obs) - 1e-12))


def _reject_seq(seq_vals: np.ndarray, sign: int) -> int:
    p = signflip_p(seq_vals, sign)
    if p >= ALPHA:
        return 0
    return 1 if sign > 0 else int(np.sign(np.mean(seq_vals)))


def _reject(mouse_vals: np.ndarray, sign: int) -> int:
    """+1 / -1 if the mouse-level Wilcoxon rejects in that direction at ALPHA (one-sided for sign != 0, two-sided
    otherwise), else 0."""
    if sign > 0:
        return int(wilcoxon(mouse_vals, alternative="greater").pvalue < ALPHA)
    p = wilcoxon(mouse_vals).pvalue
    return 0 if p >= ALPHA else int(np.sign(np.median(mouse_vals)))


def _rates(piv, draws, level):
    rates, medians = {}, {}
    for (cond, amp), d in piv.groupby(["condition", "amp"]):
        mm = d.groupby(["subject", "sequence_id"])[[t["target"] for t in TESTS.values()]].mean().reset_index()
        mm = mm.set_index("subject")
        lab = f"{cond}@{amp:g}"
        rates[lab], medians[lab] = {}, {}
        for name, t in TESTS.items():
            rej = []
            for dr in draws:
                sub = mm.loc[dr]
                if level == "mouse":
                    rej.append(_reject(sub[t["target"]].to_numpy(), t["sign"]))
                else:
                    rej.append(_reject_seq(sub.groupby("sequence_id")[t["target"]].mean().to_numpy(), t["sign"]))
            rej = np.array(rej)
            rates[lab][name] = {"pos": float(np.mean(rej > 0)), "neg": float(np.mean(rej < 0))}
            medians[lab][name] = float(mm[t["target"]].median())
    return rates, medians


def _eligibility(rates):
    elig = {}
    for name, t in TESTS.items():
        fpr = {f"{c}@{a:g}": rates[f"{c}@{a:g}"][name]["pos"] + (rates[f"{c}@{a:g}"][name]["neg"] if t["sign"] == 0 else 0.0)
               for c in t["absent"] for a in ([0.0] if c == "null" else GATE_AMPS)}
        pw = rates[f"{t['present']}@{GATE_AMPS[0]:g}"][name]["pos"]
        extra = {}
        if t["sign"] == 0:                      # K5 must also detect the opposite direction under the ideal plant
            extra = {"power_ideal_negative": rates[f"ideal@{GATE_AMPS[0]:g}"][name]["neg"]}
        elig[name] = {"max_false_positive": float(max(fpr.values())), "false_positive": fpr, "power_realistic": pw,
                      "power_strong": rates[f"{t['present']}@{GATE_AMPS[1]:g}"][name]["pos"], **extra,
                      "eligible": bool(max(fpr.values()) <= 0.10), "powered": bool(pw >= 0.80)}
    return elig


def stage_gate(cfg):
    """Two versions. "registered": per-pair corrected R^2, mouse means, mouse-level Wilcoxon (as pre-registered).
    "revised" (added after the first gate run, before any pool outcome; AMENDMENTS.md A22 gate note): per-pair rank
    score, sequence means, exact sign-flip test over the 12 stimulus sequences."""
    rng = np.random.default_rng(4122)
    out = {"n_resample": N_RESAMPLE, "amps": list(GATE_AMPS)}
    for variant, score, level in (("registered", "corrected", "mouse"), ("revised", "rank", "sequence")):
        lib, piv = _table(score)
        mice = np.array(sorted(piv.subject.unique()))
        draws = [rng.choice(mice, N_MICE, replace=True) for _ in range(N_RESAMPLE)]
        rates, medians = _rates(piv, draws, level)
        out[variant] = {"score": score, "level": level, "rates": rates, "medians": medians,
                        "eligibility": _eligibility(rates)}
        out["n_pairs"], out["n_mice"] = int(piv.key.nunique()), int(len(mice))
    out["eligibility"] = out["registered"]["eligibility"]
    for score in ("corrected", "rank"):
        lib, _ = _table(score)
        val = "corrected" if score == "corrected" else "rank"
        prof = lib.groupby(["condition", "amp", "target", "subject"])[val].mean().groupby(
            ["condition", "amp", "target"]).median().unstack("target")
        prof.to_csv(OUT / f"profiles_{score}.csv")
    (OUT / "gate.json").write_text(json.dumps(out, indent=1))
    brief = {v: {k: (e["max_false_positive"], e["power_realistic"], e["eligible"], e["powered"])
                 for k, e in out[v]["eligibility"].items()} for v in ("registered", "revised")}
    print(json.dumps(brief, indent=1))
    log_run(cfg, "41_gate_A22 gate", json.dumps(brief))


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
