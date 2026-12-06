"""A24 (exploratory; AMENDMENTS.md A24): robustness of A23's J0 on the pool.

  --stage run      per pool pair: the session-swap null (pns.a24.swap_session; donors = every session of another mouse
                   on the same stimulus sequence, one region each) and the movement/arousal control
                   (pns.a24.control_session, A23 seed). Writes results_a24/sessions/{key}_swap.parquet and
                   {key}_control.parquet; finished pairs are skipped.
  --stage analyse  sequence-level sign-flip tests and summaries -> results_a24/summary.json, prints it.
"""
import argparse
import importlib.util
import json

import numpy as np
import pandas as pd
from scipy.stats import wilcoxon

from pns.a24 import control_session, swap_session
from pns.config import ROOT, load_config, session_seed
from pns.runner import load_npz, log_run

OUT = ROOT / "results_a24"


def _mod(name, file):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


R34 = _mod("r34", "34_run_A21.py")
G41 = _mod("g41", "41_gate_A22.py")
C35 = _mod("c35", "35_confirm_A21.py")


def donors_for(info, jobs):
    """One pair per donor session: other mice, same stimulus sequence (the first included region of each session)."""
    seen, out = set(), []
    for k, p, i in jobs:
        if i["sequence_id"] == info["sequence_id"] and i["subject"] != info["subject"] and i["eid"] not in seen:
            seen.add(i["eid"])
            out.append((k, p))
    return out


def _work(key, path, info, jobs):
    d = OUT / "sessions"
    if (d / f"{key}_control.parquet").exists():
        return "skipped"
    cfg = load_config()
    pre = load_npz(path)
    sw = swap_session(pre, [(k, load_npz(p)) for k, p in donors_for(info, jobs)])
    sw.assign(key=key, **info).to_parquet(d / f"{key}_swap.parquet")
    ct = control_session(pre, np.random.default_rng(session_seed(key, cfg["seed"], "a23")))
    ct.assign(key=key, **info).to_parquet(d / f"{key}_control.parquet")
    return "done"


def stage_run(cfg, n_jobs):
    (OUT / "sessions").mkdir(parents=True, exist_ok=True)
    jobs = R34.jobs_for("pool", cfg)
    from joblib import Parallel, delayed

    def safe(k, p, i):
        try:
            return _work(k, p, i, jobs)
        except Exception as e:  # noqa: BLE001
            (OUT / "sessions" / f"{k}.error.txt").write_text(f"{type(e).__name__}: {e}")
            return "error"
    res = Parallel(n_jobs=n_jobs, verbose=5)(delayed(safe)(k, p, i) for k, p, i in jobs)
    msg = f"A24 run: {len(jobs)} pairs; {res.count('done')} done, {res.count('error')} errors"
    print(msg)
    log_run(cfg, "49_robust_A23 run", msg)


def seq_test(df, col, rng):
    """Mean over pairs within mouse, then over mice within sequence; one-sided exact sign-flip over sequences."""
    mm = df.groupby(["subject", "sequence_id"])[col].mean().reset_index()
    seq = mm.groupby("sequence_id")[col].mean()
    mouse = df.groupby("subject")[col].mean()
    return {"n_sequences": int(len(seq)), "sequence_mean": float(seq.mean()), "n_sequences_positive": int((seq > 0).sum()),
            "sequence_ci": C35.boot_ci(seq.to_numpy(), rng), "p_signflip": G41.signflip_p(seq.to_numpy(), +1),
            "n_mice": int(len(mouse)), "n_mice_positive": int((mouse > 0).sum()),
            "mouse_wilcoxon_p": float(wilcoxon(mouse.to_numpy(), alternative="greater").pvalue)}


def stage_analyse(cfg):
    d = OUT / "sessions"
    jobs = R34.jobs_for("pool", cfg)
    n_done = len(list(d.glob("*_control.parquet")))
    if n_done != len(jobs):
        raise SystemExit(f"{n_done} of {len(jobs)} pairs done; refusing to analyse")
    sw = pd.concat([pd.read_parquet(f) for f in sorted(d.glob("*_swap.parquet"))], ignore_index=True)
    ct = pd.concat([pd.read_parquet(f) for f in sorted(d.glob("*_control.parquet"))], ignore_index=True)
    rng = np.random.default_rng(4924)
    out = {"n_pairs": int(ct.key.nunique())}

    # swap null, per pair
    g = sw.groupby(["key", "subject", "sequence_id"])
    per = g.apply(lambda x: pd.Series({
        "n_donors": len(x), "real": x.real.mean(),
        "rank": 0.5 - (1 + (x.donor_j0 >= x.real).sum()) / (1 + len(x)),
        "corrected": float((x.real - x.donor_j0).median())}), include_groups=False).reset_index()
    out["swap"] = {"n_pairs": int(len(per)), "median_donors": float(per.n_donors.median()),
                   "pairs_rank_positive": float((per["rank"] > 0).mean()),
                   "corrected_mouse_median": float(per.groupby("subject").corrected.mean().median()),
                   "rank": seq_test(per, "rank", rng), "corrected": seq_test(per, "corrected", rng)}
    per.to_csv(OUT / "swap_pairs.csv", index=False)

    # movement / arousal control
    out["control"] = {}
    for v in ("a23", "control"):
        for s in ("J0", "size"):
            x = ct[(ct.version == v) & (ct.stat == s)]
            out["control"][f"{s}_{v}"] = {
                "raw_positive_pairs": float((x.real > 0).mean()), "raw_median": float(x.real.median()),
                "corrected_mouse_median": float(x.groupby("subject").corrected.mean().median()),
                "rank": seq_test(x, "rank", rng)}
    a = ct[(ct.version == "a23") & (ct.stat == "J0")].set_index("key").real
    stored = pd.concat([pd.read_parquet(ROOT / "results_a23_pool" / "sessions" / f"{k}_stats.parquet")
                        .query("stat == 'J0'").assign(key=k) for k in a.index]).set_index("key").real
    out["reproduction_max_abs_diff_J0"] = float((a - stored.loc[a.index]).abs().max())
    (OUT / "summary.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    log_run(cfg, "49_robust_A23 analyse",
            json.dumps({"swap_p": out["swap"]["rank"]["p_signflip"],
                        "control_J0_p": out["control"]["J0_control"]["rank"]["p_signflip"]}))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--stage", required=True, choices=["run", "analyse"])
    ap.add_argument("--n-jobs", type=int, default=8)
    args = ap.parse_args()
    cfg = load_config()
    stage_run(cfg, args.n_jobs) if args.stage == "run" else stage_analyse(cfg)


if __name__ == "__main__":
    main()
