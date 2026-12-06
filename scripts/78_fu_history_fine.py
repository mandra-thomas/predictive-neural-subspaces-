"""FU-A2 (FOLLOWUPS_2026-12-06.md, second round): finer planted-share grid and more plants for the history encoders.

Reuses scripts/75_fu_history.py unchanged (same folds, encoders, decoders, alpha selection; the alpha tables of FU-A
are reused when present, since they are a deterministic function of the unplanted data). Differences from FU-A:
planted shares 0, 0.1, 0.2, 0.3, 0.5, 0.7 and 1% of the total square-root-count variance; 9 plants per share (A41's
seeding extended: plants 0 to 2 are FU-A's and A41's plants, 3 to 8 are new); no real-target decoding (FU-A did it).

Usage: python scripts/78_fu_history_fine.py --eid EID [--n-jobs 16]
       python scripts/78_fu_history_fine.py --analyse
Outputs: results_fu/history_fine/{eid}/cell_s{share}_r{rep}.json (+ alpha.json, done.json); summaries from --analyse.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_v] = "1"

import argparse
import importlib.util
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
_spec = importlib.util.spec_from_file_location("fu75", ROOT / "scripts" / "75_fu_history.py")
m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m)
from pns.config import load_config, load_frozen  # noqa: E402
from pns.transform import sqrt_counts  # noqa: E402

OUT = ROOT / "results_fu" / "history_fine"
SHARES = (0.0, 0.001, 0.002, 0.003, 0.005, 0.007, 0.01)
N_PLANT = 9
PRIMARY = ("rrr_hist5|h60|d5", "rrr_inst|h60|d5")
P_GRID = np.arange(1, 52) / 51.0          # attainable values of the per-cell p (1 + #null >= real) / 51


def run_session(eid, n_jobs):
    from joblib import Parallel, delayed
    cfg = load_config()
    out_dir = OUT / eid
    out_dir.mkdir(parents=True, exist_ok=True)
    pre, trials = m.session_setup(eid, cfg)
    T, p = pre["counts"].shape
    folds = m.fold_layout(T)
    _, ds = m.method_names(p)
    af = out_dir / "alpha.json"
    src = ROOT / "results_fu" / "history" / eid / "alpha.json"
    if not af.exists() and src.exists():
        shutil.copy(src, af)
    if af.exists():
        alpha_tab = json.loads(af.read_text())
    else:
        alpha_tab = m.select_alphas(sqrt_counts(pre["counts"]), cfg, folds)
        af.write_text(json.dumps(alpha_tab))
    m.N_PLANT = N_PLANT
    y_null, plants = m.plants_for(eid, pre)
    assert len(plants) == N_PLANT
    jobs = [delayed(m.run_cell)(eid, cfg, s, r, folds, alpha_tab, ds, pre, trials, y_null, plants, out_dir)
            for s in SHARES for r in range(N_PLANT)]
    Parallel(n_jobs=n_jobs, verbose=3)(jobs)
    git = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip()
    (out_dir / "done.json").write_text(json.dumps({"git": git, "finished": time.strftime("%Y-%m-%d %H:%M:%S"),
                                                   "p": p, "T": T, "ds": ds}))


def matched_threshold(p0):
    """Largest attainable p threshold t with share-0 exceedance (p <= t) at most 0.05."""
    ok = [t for t in P_GRID if np.mean(p0 <= t + 1e-12) <= 0.05]
    return float(max(ok)) if ok else float(P_GRID[0]) - 1.0


def readouts(cells, det_col):
    """Per method: majority detection per (session, share) (more than half of the plants), recovery strength (at
    least half of the sessions), per-session plant-level detection count over the positive shares."""
    import pandas as pd
    maj = cells.groupby(["method", "share", "eid"])[det_col].mean().reset_index()
    maj["majority"] = maj[det_col] > 0.5
    summ = maj.groupby(["method", "share"]).agg(n_sessions=("eid", "nunique"),
                                                n_majority=("majority", "sum")).reset_index()
    rs = {}
    for meth, g in summ[summ.share > 0].groupby("method"):
        ok = g[g.n_majority >= np.ceil(g.n_sessions / 2)]
        rs[meth] = float(ok.share.min()) if len(ok) else float("inf")
    cnt = cells[cells.share > 0].groupby(["method", "eid"])[det_col].sum().unstack("method")
    return summ, rs, cnt


def compare(rs, cnt, a, b):
    from scipy.stats import wilcoxon
    d = (cnt[a] - cnt[b]).dropna()
    p = float(wilcoxon(d, alternative="greater").pvalue) if np.any(d != 0) else 1.0
    step = SHARES.index(rs[b]) - SHARES.index(rs[a]) if np.isfinite(rs[a]) and np.isfinite(rs[b]) else None
    if not np.isfinite(rs[b]) and np.isfinite(rs[a]):
        step = 99
    lower = step is not None and step >= 1
    reading = ("history lowers the share needed" if lower and p < 0.05 else
               "history does not help" if (not lower) and p >= 0.05 else "inconclusive")
    return {"rs_a": rs[a], "rs_b": rs[b], "steps_lower": step, "median_delta": float(d.median()),
            "n_pos": int((d > 0).sum()), "n_neg": int((d < 0).sum()), "n_zero": int((d == 0).sum()),
            "wilcoxon_p_greater": p, "reading": reading}


def analyse():
    import pandas as pd
    rows = []
    for d in sorted(OUT.iterdir()):
        if not d.is_dir():
            continue
        for f in d.glob("cell_*.json"):
            c = json.loads(f.read_text())
            for k, v in c["scores"].items():
                rows.append({"eid": c["eid"], "share": c["share"], "rep": c["rep"], "method": k,
                             "V_planted": c["V_planted"], **v})
    cells = pd.DataFrame(rows)
    cells.to_csv(OUT / "plant_cells.csv.gz", index=False, compression="gzip")
    out = {"n_sessions": int(cells.eid.nunique()), "n_cells": int(len(cells)), "shares": SHARES, "n_plant": N_PLANT}
    fp = cells[cells.share == 0].groupby("method").exceeds.mean()
    out["null_exceed_rate_share0"] = fp.to_dict()
    summ, rs, cnt = readouts(cells, "exceeds")
    summ.merge(fp.rename("null_exceed_rate_share0"), on="method").to_csv(OUT / "plant_summary.csv", index=False)
    cnt.to_csv(OUT / "plant_detect_counts.csv")
    out["recovery_strength"] = rs
    out["primary"] = compare(rs, cnt, *PRIMARY)
    out["primary"]["null_rates"] = {k: float(fp[k]) for k in PRIMARY}
    out["primary"]["flag_miscalibrated"] = {k: bool(fp[k] > 0.15) for k in PRIMARY}
    sec = {}
    for meth in cnt.columns:
        parts = meth.split("|")
        if len(parts) != 3 or parts[0] == "rrr_inst":
            continue
        ref = f"rrr_inst|{parts[1]}|{parts[2]}"
        if ref in cnt.columns:
            sec[meth] = compare(rs, cnt, meth, ref)
    out["secondary_vs_inst"] = sec
    # null-rate-matched secondary: per-method p threshold with share-0 exceedance <= 0.05
    thr = {meth: matched_threshold(g.p.to_numpy()) for meth, g in cells[cells.share == 0].groupby("method")}
    cells["exceeds_matched"] = cells.p <= cells.method.map(thr) + 1e-12
    out["matched_thresholds"] = thr
    out["matched_null_rate"] = cells[cells.share == 0].groupby("method").exceeds_matched.mean().to_dict()
    summ_m, rs_m, cnt_m = readouts(cells, "exceeds_matched")
    summ_m.to_csv(OUT / "plant_summary_matched.csv", index=False)
    out["recovery_strength_matched"] = rs_m
    out["primary_matched"] = compare(rs_m, cnt_m, *PRIMARY)
    (OUT / "summary.json").write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps({k: out[k] for k in ("primary", "primary_matched")}, indent=1, default=float))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--eid")
    ap.add_argument("--n-jobs", type=int, default=16)
    ap.add_argument("--analyse", action="store_true")
    a = ap.parse_args()
    if a.analyse:
        analyse()
    else:
        run_session(a.eid, a.n_jobs)


if __name__ == "__main__":
    main()
