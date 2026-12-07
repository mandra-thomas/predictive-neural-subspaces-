"""FU-PSID2 (FOLLOWUPS_2026-12-06.md, third round): what does supervised PSID's "detection" of the real prior reflect?

Supervised PSID (n1 = 1 of nx = 5 states, i = 5 block rows), refitted for every pseudo-session target exactly as in
FU-PSID (scripts/80_fu_psid.py, whose functions are reused unchanged: folds, z-scoring, fitting, filtering, decoding),
on the 16 registered sessions, with four targets, each against the same 200 pseudo-sessions as FU-PSID's real prior
(FU-A's null seeds "fu_hist_real_null"; every pseudo target is derived from the same pseudo-session's sides):
  prior        the Bayes-optimal block prior (reference; reruns FU-PSID's real-prior analysis)
  prev_side    the previous trial's stimulus side (+1 / -1)
  stim4        the 4-trial exponential stimulus memory (pns.a22.exp_memory(side, 4), A22's definition)
  prior_resid  the prior residualised on the seven exponential stimulus memories (time constants 1 to 64 trials) with
               an intercept, by least squares over the session's trials (the residualisation of note 15 /
               scripts/44_task_identifiability.py, applied per session; the same for every pseudo-session)
Unsupervised PSID (one fit per fold) decodes the same targets as a secondary reference.

Usage: python scripts/82_fu_psid2.py --part session --eid EID [--n-jobs 16]; --part analyse
Outputs: results_fu/psid2/{eid}.json; results_fu/psid2/summary.json and cells.csv.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_v] = "1"

import argparse
import importlib.util
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / ".pylib"))
from pns import predsim_ext as px  # noqa: E402
from pns.a22 import _resid, exp_memory, memory_basis  # noqa: E402
from pns.config import load_config, load_frozen, session_seed  # noqa: E402
from pns.prior import bayes_optimal_prior, pseudo_sides  # noqa: E402
from pns.transform import sqrt_counts  # noqa: E402

_s = importlib.util.spec_from_file_location("fu80", ROOT / "scripts" / "80_fu_psid.py")
p80 = importlib.util.module_from_spec(_s)
_s.loader.exec_module(p80)
m = p80.m                                     # scripts/75_fu_history.py, as loaded by script 80

OUT = ROOT / "results_fu" / "psid2"
TARGETS = ("prior", "prev_side", "stim4", "prior_resid")
N_NULL = 200
CHUNK = 50


def target_matrix(side, prior):
    """(m, n) trial targets for each name from sides (m, n) and priors (m, n)."""
    prev = np.concatenate([np.zeros((side.shape[0], 1)), side[:, :-1]], axis=1)
    stim4 = exp_memory(side, 4)
    resid = _resid(prior, memory_basis(side))
    return {"prior": prior, "prev_side": prev, "stim4": stim4, "prior_resid": resid}


def run_session(eid, n_jobs):
    from joblib import Parallel, delayed
    f_out = OUT / f"{eid}.json"
    if f_out.exists():
        return
    cfg = load_config()
    OUT.mkdir(parents=True, exist_ok=True)
    pre, trials = m.session_setup(eid, cfg)
    T = len(pre["counts"])
    folds = m.fold_layout(T)
    tr, anc = trials["prior"]
    keep = tr >= 1                                   # previous side needs a previous trial
    tr, anc = tr[keep], anc[keep]
    rng = np.random.default_rng(session_seed(eid, 0, "fu_hist_real_null"))   # FU-A / FU-PSID null seeds
    n_tr = len(pre["side"])
    sides_null = np.stack([pseudo_sides(n_tr, rng)[1] for _ in range(N_NULL)])
    prior_null = bayes_optimal_prior(sides_null)
    side = np.asarray(pre["side"], float)
    real = target_matrix(side[None], np.asarray(pre["prior"], float)[None])
    null = target_matrix(sides_null, prior_null)
    cols, names = [], []
    for t in TARGETS:
        cols.append(np.vstack([real[t], null[t]]).T)     # (n_tr, 1 + N_NULL)
        names += [(t, j) for j in range(1 + N_NULL)]
    Ytrial = np.hstack(cols)
    Tb = np.column_stack([px.bins_from_trials(pre, Ytrial[:, c]) for c in range(Ytrial.shape[1])])
    Ysel = Ytrial[tr]
    S = sqrt_counts(pre["counts"])
    ncol = Ytrial.shape[1]
    chunks = [np.arange(a, min(a + CHUNK, ncol)) for a in range(0, ncol, CHUNK)]
    tasks = [("unsup", k, np.arange(ncol)) for k in range(len(folds))]
    tasks += [("sup", k, c) for k in range(len(folds)) for c in chunks]
    t0 = time.time()
    res = Parallel(n_jobs=n_jobs, verbose=3)(
        delayed(p80.fold_task)(S, folds, k, Tb[:, c], anc, Ysel[:, c], kind) for kind, k, c in tasks)
    acc = {(kind, feat): np.full((len(folds), 2, ncol), np.nan) for kind, feat in
           (("unsup", "all"), ("sup", "all"), ("sup", "rel"))}
    n_fail = 0
    for (kind, k, c), r in zip(tasks, res):
        for feat in (("all",) if kind == "unsup" else ("all", "rel")):
            acc[(kind, feat)][k][:, c] = r[feat]
        n_fail += r["n_fail"]
    rec = {"eid": eid, "n_trials": int(len(tr)), "seconds": time.time() - t0, "n_fail_sup": int(n_fail)}
    for (kind, feat), A in acc.items():
        st = np.nansum(A, 0)
        sc = 1 - st[0] / st[1]
        for t in TARGETS:
            idx = [i for i, (nm, _) in enumerate(names) if nm == t]
            rec[f"{t}|{kind}_{feat}"] = m.summarise_scores(sc[idx])
    git = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip()
    rec["git"] = git
    f_out.write_text(json.dumps(rec, default=float))


def analyse():
    import pandas as pd
    from scipy.stats import wilcoxon
    subj = {s["eid"]: s["subject"] for s in load_frozen(load_config())["sessions"]}
    rows = []
    for f in sorted(OUT.glob("*-*.json")):
        c = json.loads(f.read_text())
        for k, v in c.items():
            if "|" in k:
                t, meth = k.split("|")
                rows.append({"eid": c["eid"], "subject": subj[c["eid"]], "target": t, "method": meth, **v})
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "cells.csv", index=False)
    out = {"n_sessions": int(df.eid.nunique())}
    res = {}
    for (t, meth), g in df.groupby(["target", "method"]):
        mouse = g.groupby("subject").corrected.mean()
        p = float(wilcoxon(mouse, alternative="greater").pvalue) if np.any(mouse != 0) else 1.0
        res[f"{t}|{meth}"] = {"n_mice": int(len(mouse)), "median_corrected_mouse": float(mouse.median()),
                              "n_mice_pos": int((mouse > 0).sum()), "wilcoxon_p_greater": p,
                              "detected": bool(p < 0.05), "n_sessions_exceed_p95": int(g.exceeds.sum()),
                              "median_raw_r2": float(g.real.median()), "n_sessions_raw_r2_pos": int((g.real > 0).sum()),
                              "median_null_median_r2": float(g.null_median.median())}
    out["by_target"] = res
    # paired comparisons of the prior with each other target (mouse means of corrected R^2), primary method
    comp = {}
    for meth in ("sup_all", "sup_rel", "unsup_all"):
        mm = df[df.method == meth].groupby(["subject", "target"]).corrected.mean().unstack()
        for t in ("prev_side", "stim4", "prior_resid"):
            d = (mm["prior"] - mm[t]).dropna()
            comp[f"prior_minus_{t}|{meth}"] = {"median": float(d.median()), "n_pos": int((d > 0).sum()),
                                               "wilcoxon_p_greater": float(wilcoxon(d, alternative="greater").pvalue)
                                               if np.any(d != 0) else 1.0}
    out["prior_vs_others"] = comp
    # pre-specified readings (primary method sup_all)
    R = {t: res[f"{t}|sup_all"] for t in TARGETS}
    prior_det = R["prior"]["detected"]
    mem_det = R["stim4"]["detected"] or R["prev_side"]["detected"]
    mem_ge = any(R[t]["detected"] and R[t]["median_corrected_mouse"] >= R["prior"]["median_corrected_mouse"]
                 for t in ("stim4", "prev_side"))
    prior_gt_stim4 = comp["prior_minus_stim4|sup_all"]["wilcoxon_p_greater"] < 0.05
    stim4_det = R["stim4"]["detected"]
    r_spec = prior_det and not mem_det and prior_gt_stim4
    r_mem = prior_det and (mem_ge or (stim4_det and not prior_gt_stim4))
    if not prior_det:
        readings = ["the FU-PSID detection of the prior does not reproduce"]
    elif r_spec:
        readings = ["specific to the prior"]
    elif r_mem:
        readings = ["matched or exceeded by stimulus memory"]
    else:
        readings = ["intermediate: prior detected, but neither specific nor matched by stimulus memory"]
    readings.append("beyond memory: residualised prior detected" if R["prior_resid"]["detected"] else
                    "no evidence beyond memory: residualised prior not detected")
    out["readings"] = readings
    (OUT / "summary.json").write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps({"readings": readings, "by_target": {k: v for k, v in res.items() if k.endswith("sup_all")}},
                     indent=1, default=float))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", required=True, choices=["session", "analyse"])
    ap.add_argument("--eid")
    ap.add_argument("--n-jobs", type=int, default=16)
    a = ap.parse_args()
    if a.part == "session":
        run_session(a.eid, a.n_jobs)
    else:
        analyse()


if __name__ == "__main__":
    main()
