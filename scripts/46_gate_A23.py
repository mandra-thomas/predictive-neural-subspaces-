"""A23 simulation gate (AMENDMENTS.md A23). Neural-outcome blind: every pool pair's real activity is rotated in trial
order (>= 100 trials) before use, so its alignment with the task is destroyed; known latents are then planted. The
choices are the real ones (task data).

  --stage library   per pool pair, pns.a23.gate_session: conditions null, short (stim_2), ideal (ideal prior), long
                    (stim_32), act (act_8), beh (A22 behaviour prior), behlat (the latent the A23 choice model
                    selects on all analysed trials), at the amplitudes GATE_AMPS. Writes
                    results_a23_gate/library/{key}.parquet and profiles/{key}.parquet; finished pairs are skipped.
  --stage gate      1,000 resamples of 74 mice (with replacement, each mouse with all its pairs): every test in every
                    condition. Per pair the rank score (0.5 minus the pseudo-session p-value), mean over pairs within
                    mouse, then over mice within stimulus sequence; exact sign-flip test over the sequence means
                    (pns: scripts/41_gate_A22.py signflip_p), alpha 0.05. Writes results_a23_gate/gate.json and
                    medians.csv (median over mice of every statistic in every condition).

Eligibility and power (fixed before the library is built):
  J0 (one-sided > 0)  false positive: null.                               power: behlat
  J1 (two-sided)      positive reading, false positive: null, short, long, act, beh, behlat; power: ideal
                      negative reading, false positive: null, ideal;                       power: beh
  J2 (one-sided > 0)  false positive: null, behlat.                       power: ideal
A reading is eligible if its false-positive rate is <= 0.10 in every listed condition at every amplitude; powered
if its power is >= 0.80 at the reference amplitude 0.04 (the interpolated match to the pool's A22 signal size;
0.035 and 0.045 bracket it and are reported with it).
"""
import argparse
import importlib.util
import json

import numpy as np
import pandas as pd

from pns.a23 import GATE_AMPS, gate_session
from pns.config import ROOT, load_config, session_seed
from pns.runner import load_npz, log_run

OUT = ROOT / "results_a23_gate"
REF_AMP = 0.04
TESTS = {
    "J0": {"sign": +1, "absent_pos": ["null"], "present_pos": "behlat"},
    "J1": {"sign": 0, "absent_pos": ["null", "short", "long", "act", "beh", "behlat"], "present_pos": "ideal",
           "absent_neg": ["null", "ideal"], "present_neg": "beh"},
    "J2": {"sign": +1, "absent_pos": ["null", "behlat"], "present_pos": "ideal"},
}


def _mod(name, file):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


R34 = _mod("r34", "34_run_A21.py")
G41 = _mod("g41", "41_gate_A22.py")


def _work(key, path, info):
    f = OUT / "library" / f"{key}.parquet"
    if f.exists():
        return "skipped"
    rng = np.random.default_rng(session_seed(key, load_config()["seed"], "a23gate"))
    st, pr = gate_session(load_npz(path), rng)
    for df, d in ((st, "library"), (pr, "profiles")):
        g = OUT / d / f"{key}.parquet"
        tmp = g.with_suffix(".tmp")
        df.assign(key=key, **info).to_parquet(tmp)
        tmp.rename(g)
    return "done"


def stage_library(cfg, n_jobs, reverse):
    for d in ("library", "profiles"):
        (OUT / d).mkdir(parents=True, exist_ok=True)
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
    msg = f"A23 gate library: {len(jobs)} pairs; {res.count('done')} done, {res.count('error')} errors"
    print(msg)
    log_run(cfg, "46_gate_A23 library", msg)


def load_library():
    lib = pd.concat([pd.read_parquet(f) for f in sorted((OUT / "library").glob("*.parquet"))], ignore_index=True)
    return lib


def rates(lib, draws, stats=("J0", "J1", "J2")):
    """Rejection rates {condition@amp: {stat: {pos, neg}}} under the sequence-level sign-flip test."""
    piv = lib.pivot_table(index=["key", "subject", "sequence_id", "condition", "amp"], columns="stat",
                          values="rank").reset_index()
    out = {}
    for (cond, amp), d in piv.groupby(["condition", "amp"]):
        mm = d.groupby(["subject", "sequence_id"])[list(stats)].mean().reset_index().set_index("subject")
        lab = f"{cond}@{amp:g}"
        out[lab] = {}
        for s in stats:
            sign = TESTS[s]["sign"] if s in TESTS else +1
            rej = np.array([G41._reject_seq(mm.loc[dr].groupby("sequence_id")[s].mean().to_numpy(), sign)
                            for dr in draws])
            out[lab][s] = {"pos": float(np.mean(rej > 0)), "neg": float(np.mean(rej < 0))}
    return out


def eligibility(r, amps=GATE_AMPS):
    lab = lambda c, a: f"{c}@{0 if c == 'null' else a:g}"
    el = {}
    for name, t in TESTS.items():
        e = {}
        for side in ("pos", "neg"):
            if f"absent_{side}" not in t:
                continue
            fp = {lab(c, a): r[lab(c, a)][name][side] for c in t[f"absent_{side}"] for a in amps}
            pw = {f"{a:g}": r[lab(t[f'present_{side}'], a)][name][side] for a in amps}
            e[side] = {"false_positive": fp, "max_false_positive": float(max(fp.values())),
                       "eligible": bool(max(fp.values()) <= 0.10), "power": pw,
                       "power_ref": pw[f"{REF_AMP:g}"], "powered": bool(pw[f"{REF_AMP:g}"] >= 0.80),
                       "power_condition": t[f"present_{side}"]}
        el[name] = e
    return el


def stage_gate(cfg):
    lib = load_library()
    rng = np.random.default_rng(4623)
    mice = np.array(sorted(lib.subject.unique()))
    draws = [rng.choice(mice, G41.N_MICE, replace=True) for _ in range(G41.N_RESAMPLE)]
    r = rates(lib, draws)
    el = eligibility(r)
    med = (lib.groupby(["condition", "amp", "stat", "subject"])[["rank", "corrected"]].mean()
           .groupby(["condition", "amp", "stat"]).median().unstack("stat"))
    med.columns = [f"{a}_{b}" for a, b in med.columns]
    med.to_csv(OUT / "medians.csv")
    out = {"n_pairs": int(lib.key.nunique()), "n_mice": int(len(mice)), "n_resample": G41.N_RESAMPLE,
           "amps": list(GATE_AMPS), "ref_amp": REF_AMP, "rates": r, "eligibility": el,
           "behlat_family_counts": lib.drop_duplicates("key").behlat_family.value_counts().to_dict()}
    (OUT / "gate.json").write_text(json.dumps(out, indent=1))
    brief = {k: {s: (v["max_false_positive"], v["power_ref"], v["eligible"], v["powered"]) for s, v in e.items()}
             for k, e in el.items()}
    print(json.dumps(brief, indent=1))
    print(med.round(4).to_string())
    log_run(cfg, "46_gate_A23 gate", json.dumps(brief))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--stage", required=True, choices=["library", "gate"])
    ap.add_argument("--n-jobs", type=int, default=8)
    ap.add_argument("--reverse", action="store_true")
    args = ap.parse_args()
    cfg = load_config()
    stage_library(cfg, args.n_jobs, args.reverse) if args.stage == "library" else stage_gate(cfg)


if __name__ == "__main__":
    main()
