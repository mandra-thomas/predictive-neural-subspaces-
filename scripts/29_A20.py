"""Amendment A20 (post hoc): the timescale explanation tested where it can be, and the open checks. See AMENDMENTS.md,
A20. Everything writes to results/a20/.

Stages (part numbers as in AMENDMENTS.md A20):
  reanalysis      part 3: power of the registered P2 test and a second interval method; reads committed results only
                  -> power_intervals.json, power_curve.csv
  sim_longlag     part 1: the A18 simulated sessions (same cells' calibrated parameters, seeds 1000-1031) analysed with
                  the long-lag configuration (lags 0.5 s to 4 min) -> sim_longlag_seeds.csv
  sim_longlag_summary  reproduction check against results/a18/sim_seeds.csv, then the pre-set readings
                  -> sim_longlag.json, sim_longlag_cells.csv
  longlag_summary part 2: recordings at long lags on the raw root (results_a20_longlag_raw, scripts 04 and 05 with
                  config_a17_longlag.yaml) and the two drift-removed roots: prior, current side, elapsed time, paired
                  changes from 0.5 s, geometry -> longlag_roots.csv, longlag_geometry.csv, longlag_roots.json
  memory_calibrate, memory_sweep, memory_summary
                  part 4: stimulus memory with longer kernels (history_tau 3 and 6 trials, 20 trials kept), no prior,
                  memory gain re-calibrated to the recorded previous-side AUC -> memory_calibration.json,
                  memory_seeds.csv, memory.json
  lds_refit, lds_summary
                  part 5: the A18 latent model refitted with drift inputs only (no trial-history inputs), plus a
                  positive control -> lds_refit_seeds.csv, lds_refit.json
  lds_real        part 5, only if lds_summary says the refit passed: the refit applied to the recordings
                  -> lds_real.csv, lds_real.json
  infold          part 6: subspaces fitted inside the decoder's training folds (recordings, registered lags)
                  -> infold_sessions.csv, infold.json

Simulation stages use the A18 calibration (results/a18/calibration.json) unchanged; only memory_calibrate fits a new
gain. The registered results and the A17-A19 outputs are read, never written.
"""
import importlib.util
import json
import time

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from scipy import stats as sps
from scipy.stats import binom

from pns.analysis import corrected_scores, paired_null_diff
from pns.config import ROOT, load_config, load_frozen, session_seed
from pns.decode import _standardize, r2_cv
from pns.lagged import contiguous_folds
from pns.pipeline import _trial_targets, preprocess_session, session_S, window_S
from pns.rrr import fit_rrr, pca_basis
from pns.runner import interim_path, load_npz, log_run, setup, write_json
from pns.sim_a18 import analyse_session, calibration_stats, lds_readout, pseudo_priors
from pns.stats import bootstrap_ci, holm, wilcoxon_greater
from pns.synth import simulate_session
from pns.timescales import detrend_pre
from pns.transform import ZScore

OUT = ROOT / "results" / "a20"
A18 = ROOT / "results" / "a18"
LONG_CFG = ROOT / "config_a17_longlag.yaml"
LONG_LAGS = [1, 4, 16, 60, 120, 240, 480]
REG_LAGS = [1, 4, 16, 60]
SEEDS = list(range(1000, 1032))
NEED = 12                     # of 16 tasks: one-sided binomial P(X >= 12 | 16, 0.5) = 0.038
SIM_CELLS = ("nodrift", "favourable", "lowrank_x0.33", "lowrank_x1", "neg_history_strong", "neg_pure")
SIM_COS = ("nodrift", "lowrank_x1")
MEM_TAUS = (3.0, 6.0)
MEM_K = 20
LDS_CELLS = ("favourable", "nodrift", "lowrank_x1", "neg_history_strong", "neg_pure")
DELTAS = np.round(np.arange(0.0, 0.2001, 0.01), 2)


def extra(p):
    p.add_argument("--stage", required=True,
                   choices=["reanalysis", "sim_longlag", "sim_longlag_summary", "longlag_summary", "memory_calibrate",
                            "memory_sweep", "memory_summary", "lds_refit", "lds_summary", "lds_real", "infold"])
    p.add_argument("--seeds", type=int, nargs="*", default=None, help="override seeds (smoke tests only)")
    p.add_argument("--reuse-power-curve", action="store_true",
                   help="reanalysis: read power_curve.csv written by an earlier run of this stage instead of "
                        "recomputing it (same code and seeds; added after the first run crashed after writing it)")


def _s26():
    spec = importlib.util.spec_from_file_location("s26", ROOT / "scripts" / "26_sim_A18.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


S26 = _s26()


def a18_cells():
    return S26.cells(json.loads((A18 / "calibration.json").read_text()))


def sim(seed, k, params, mode, cfg):
    """As scripts/26_sim_A18.py simulate(), but the fixed settings can be overridden (part 4 changes the memory
    kernel). With params that do not repeat a fixed key this is the same call."""
    eid, task, rates = S26.task_of(k, cfg)
    kw = {**S26.FIXED, **params}
    s = simulate_session(seed=seed, task=task, unit_rates_hz=rates, drift_mode=mode, **kw)
    pre = preprocess_session(s["spike_times"], s["spike_clusters"], s["n_units"], s["trials"], s["mask"],
                             s["wheel_t"], s["wheel_v"], cfg)
    sn, pn = pseudo_priors(len(pre["side"]), np.random.default_rng([seed, 99]))
    return eid, s, pre, sn, pn


def task_of_seed(seed):
    return (seed - SEEDS[0]) % 16


def task_level(df, cols):
    d = df.copy()
    d["task"] = task_of_seed(d.seed)
    return d.groupby("task")[cols].mean()


def task_ci(x, rng, n=10000):
    b = x[rng.integers(0, len(x), (n, len(x)))].mean(1)
    return [float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))]


# ============================================================================ part 3: power and intervals
def registered_p2_mice():
    frozen = load_frozen(load_config())
    subj = {s["eid"]: s["subject"] for s in frozen["sessions"]}
    rd = lambda k: pd.concat([pd.read_parquet(ROOT / "results" / k / f"{e}_d5.pqt") for e in subj],
                             ignore_index=True)
    pr = paired_null_diff(rd("decoding"), rd("null"), "prior", "rrr_60", "rrr_1")
    pr["subject"] = pr.eid.map(subj)
    return pr.groupby("subject")["corrected"].mean()


def hodges_lehmann_ci(x, level=0.95):
    """Confidence interval for the pseudo-median from the Walsh averages and the exact Wilcoxon distribution."""
    x = np.sort(np.asarray(x, float))
    n = len(x)
    w = np.sort([(x[i] + x[j]) / 2 for i in range(n) for j in range(i, n)])
    # exact null distribution of the signed-rank statistic
    counts = np.zeros(n * (n + 1) // 2 + 1)
    counts[0] = 1
    for r in range(1, n + 1):
        counts[r:] = counts[r:] + counts[:-r].copy()
    cdf = np.cumsum(counts) / counts.sum()
    k = int(np.searchsorted(cdf, (1 - level) / 2, side="right")) - 1  # largest t with P(T <= t) <= alpha/2
    return [float(w[k]), float(w[len(w) - 1 - k])], float(np.median(w))


def stage_reanalysis(cfg, reuse_curve=False):
    mm = registered_p2_mice()
    x = mm.to_numpy()
    prim = pd.read_csv(ROOT / "results" / "stats" / "d5" / "primary.csv")
    reg = prim[prim.test.str.startswith("P2")].iloc[0]
    p_other = {k: float(prim[prim.test.str.startswith(k)].iloc[0]["p"]) for k in ("P1", "P3")}
    if abs(x.mean() - reg["mean"]) > 1e-12 or abs(wilcoxon_greater(x)["p"] - reg["p"]) > 1e-12:
        raise SystemExit("registered P2 not reproduced; stopping")
    n = len(x)
    out = {"n_mice": n, "registered": {"mean": float(x.mean()), "median": float(np.median(x)), "sd": float(x.std(ddof=1)),
                                        "p": float(reg["p"]), "percentile_ci": [float(reg.ci_lo), float(reg.ci_hi)]}}
    # --- second interval methods
    tq = sps.t.ppf(0.975, n - 1)
    se = x.std(ddof=1) / np.sqrt(n)
    bca = sps.bootstrap((x,), np.mean, n_resamples=10000, method="BCa", random_state=np.random.default_rng(0))
    hl_ci, hl = hodges_lehmann_ci(x)
    out["intervals"] = {"percentile_registered": [float(reg.ci_lo), float(reg.ci_hi)],
                        "t": [float(x.mean() - tq * se), float(x.mean() + tq * se)],
                        "bca": [float(bca.confidence_interval.low), float(bca.confidence_interval.high)],
                        "hodges_lehmann": {"estimate": hl, "ci": hl_ci}}
    # --- coverage of the percentile and t intervals at n = 13, treating the 13 recorded values as the population
    rng = np.random.default_rng(0)
    mu = x.mean()
    cov_p = cov_t = 0
    R, B = 2000, 2000
    for _ in range(R):
        s = rng.choice(x, n, replace=True)
        bm = s[rng.integers(0, n, (B, n))].mean(1)
        lo, hi = np.percentile(bm, [2.5, 97.5])
        cov_p += lo <= mu <= hi
        sse = s.std(ddof=1) / np.sqrt(n)
        cov_t += (s.mean() - tq * sse) <= mu <= (s.mean() + tq * sse)
    out["coverage_estimate"] = {"percentile": cov_p / R, "t": cov_t / R, "outer": R, "inner": B,
                                "note": "recorded mouse values treated as the population (double bootstrap)"}
    if reuse_curve:
        return _finish_reanalysis(cfg, out, pd.read_csv(OUT / "power_curve.csv"))
    # --- power (a): recorded spread, shifted
    rows = []
    rng = np.random.default_rng(0)
    for centre in ("mean", "median"):
        c = x - (x.mean() if centre == "mean" else np.median(x))
        idx = rng.integers(0, n, (10000, n))
        base = c[idx]
        for dlt in DELTAS:
            ps = np.array([sps.wilcoxon(r + dlt, alternative="greater").pvalue for r in base])
            ph = np.array([holm({"P1": p_other["P1"], "P2": p, "P3": p_other["P3"]})["P2"] for p in ps])
            rows.append({"method": f"recorded_spread_{centre}_centred", "delta": float(dlt),
                         "power_raw": float(np.mean(ps < 0.05)), "power_holm": float(np.mean(ph < 0.05))})
    # --- power (b): simulated sessions, 13 distinct tasks, one seed each
    ss = pd.read_csv(A18 / "sim_seeds.csv")
    ss = ss[ss.pipeline == "raw"].copy()
    ss["task"] = task_of_seed(ss.seed)
    sim_info = {}
    for cell in ("nodrift", "favourable", "lowrank_x0.33", "lowrank_x1"):
        g = ss[ss.cell == cell].pivot_table(index="task", columns=ss.seed >= SEEDS[16], values="p2_change")
        vals = g.to_numpy()                                       # (16 tasks, 2 seeds)
        ps = []
        for _ in range(10000):
            t = rng.choice(16, n, replace=False)
            v = vals[t, rng.integers(0, 2, n)]
            ps.append(sps.wilcoxon(v, alternative="greater").pvalue)
        ps = np.array(ps)
        ph = np.array([holm({"P1": p_other["P1"], "P2": p, "P3": p_other["P3"]})["P2"] for p in ps])
        sim_info[cell] = {"mean": float(vals.mean()), "session_sd": float(vals.std(ddof=1)),
                          "power_raw": float(np.mean(ps < 0.05)), "power_holm": float(np.mean(ph < 0.05))}
        rows.append({"method": f"simulated_{cell}", "delta": float(vals.mean()),
                     "power_raw": sim_info[cell]["power_raw"], "power_holm": sim_info[cell]["power_holm"]})
    curve = pd.DataFrame(rows)
    curve.to_csv(OUT / "power_curve.csv", index=False)
    return _finish_reanalysis(cfg, out, curve)


def _finish_reanalysis(cfg, out, curve):
    ss = pd.read_csv(A18 / "sim_seeds.csv")
    ss = ss[ss.pipeline == "raw"]
    out["power_simulated"] = {}
    for cell in ("nodrift", "favourable", "lowrank_x0.33", "lowrank_x1"):
        r = curve[curve.method == f"simulated_{cell}"].iloc[0]
        v = ss[ss.cell == cell].p2_change.to_numpy()
        out["power_simulated"][cell] = {"mean": float(r.delta), "session_sd": float(v.std(ddof=1)),
                                        "power_raw": float(r.power_raw), "power_holm": float(r.power_holm)}
    for centre in ("mean", "median"):
        c = curve[curve.method == f"recorded_spread_{centre}_centred"]
        for col in ("power_raw", "power_holm"):
            hit = c[c[col] >= 0.8]
            out.setdefault("min_delta_power80", {})[f"{centre}_{col}"] = float(hit.delta.min()) if len(hit) else None
        out.setdefault("power_at", {})[centre] = {
            f"{d:.2f}": c.iloc[int(np.argmin(np.abs(c.delta.to_numpy() - d)))][["power_raw", "power_holm"]]
            .astype(float).to_dict() for d in (0.05, 0.1, 0.15, 0.2)}
    write_json(OUT / "power_intervals.json", out)
    print(json.dumps(out, indent=1, default=float))
    log_run(cfg, "29_A20 reanalysis", f"A20 part 3: power and intervals (reads committed results only); "
                                      f"min delta for 80% power (raw, mean-centred) {out['min_delta_power80']['mean_power_raw']}")


# ============================================================================ part 1: simulation at long lags
def longlag_job(cell, mode, params, seed, cfg_long):
    t0 = time.time()
    eid, s, pre, sn, pn = sim(seed, task_of_seed(seed), params, mode, cfg_long)
    base = {"cell": cell, "seed": seed, "task_eid": eid}
    rows = [{**base, "pipeline": "raw",
             **analyse_session(pre, cfg_long, sn, pn, np.random.default_rng([seed, 98]), s["truth"])}]
    if cell in SIM_COS:
        pc = detrend_pre(pre, cfg_long, "cos")
        rows.append({**base, "pipeline": "cos",
                     **analyse_session(pc, cfg_long, sn, pn, np.random.default_rng([seed, 98]), s["truth"])})
    for r in rows:
        r.pop("p2_change", None)            # with these lags it would be 4 min vs 0.5 s; change_60 is the P2 analogue
        r["seconds"] = time.time() - t0
    return rows


def stage_sim_longlag(cfg, n_jobs, seeds):
    cfg_long = load_config(LONG_CFG)
    cells = a18_cells()
    jobs = [(c, *cells[c], s) for c in SIM_CELLS for s in seeds]
    res = Parallel(n_jobs=n_jobs, verbose=5)(delayed(longlag_job)(c, m, p, s, cfg_long) for c, m, p, s in jobs)
    df = pd.DataFrame([r for rows in res for r in rows])
    name = "sim_longlag_seeds.csv" if seeds == SEEDS else "smoke_sim_longlag_seeds.csv"
    df.to_csv(OUT / name, index=False)
    log_run(cfg, "29_A20 sim_longlag", f"A20 part 1: {df.cell.nunique()} cells x {len(seeds)} seeds, {len(df)} rows "
                                       f"-> {name}")


def sim_reproduction(df):
    ref = pd.read_csv(A18 / "sim_seeds.csv")
    cols = [f"{v}_{fs}" for v in ("prior", "priorhist") for fs in
            [f"rrr_{l}" for l in REG_LAGS] + ["pca", "random", "full"]]
    cols += [f"{v}_{fs}" for v in ("cur_side", "elapsed") for fs in [f"rrr_{l}" for l in REG_LAGS] + ["pca", "random"]]
    a = df.set_index(["cell", "pipeline", "seed"])
    b = ref.set_index(["cell", "pipeline", "seed"])
    common = a.index.intersection(b.index)
    diffs = {c: float(np.nanmax(np.abs(a.loc[common, c] - b.loc[common, c]))) for c in cols}
    diffs["change_60_vs_p2_change"] = float(np.nanmax(np.abs(a.loc[common, "change_60"] - b.loc[common, "p2_change"])))
    mx = max(diffs.values())
    return {"rows_compared": int(len(common)), "rows_expected": int(len(a)), "max_abs_diff": mx,
            "passed": bool(len(common) == len(a) and mx < 1e-9), "by_column": diffs}


def stage_sim_longlag_summary(cfg):
    df = pd.read_csv(OUT / "sim_longlag_seeds.csv")
    rep = sim_reproduction(df)
    out = {"reproduction": rep, "lags_bins": LONG_LAGS, "need_tasks": NEED}
    if not rep["passed"]:
        write_json(OUT / "sim_longlag.json", out)
        raise SystemExit(f"reproduction failed: {rep}")
    rng = np.random.default_rng(0)
    rows = []
    sets = [f"rrr_{l}" for l in LONG_LAGS] + ["pca", "random", "full"]
    for (cell, pipe), g in df.groupby(["cell", "pipeline"]):
        cols = [f"prior_{fs}" for fs in sets] + [f"priorhist_{fs}" for fs in sets] + \
               [f"change_{l}" for l in LONG_LAGS[1:]] + \
               [f"{v}_{fs}" for v in ("cur_side", "elapsed") for fs in sets if fs != "full"]
        tk = task_level(g, cols)
        assert len(tk) == 16
        full = tk["prior_full"].to_numpy()
        for c in cols:
            x = tk[c].to_numpy()
            r = {"cell": cell, "pipeline": pipe, "quantity": c, "mean": float(x.mean()), "ci": task_ci(x, rng),
                 "npos_tasks": int((x > 0).sum())}
            if c.startswith("prior_") and c != "prior_full":
                r["fraction_of_full"] = float(x.mean() / full.mean()) if full.mean() > 0 else np.nan
            rows.append(r)
        for long_ in (240, 480):                   # task-level difference 30 s minus the long lag
            d = tk["prior_rrr_60"].to_numpy() - tk[f"prior_rrr_{long_}"].to_numpy()
            rows.append({"cell": cell, "pipeline": pipe, "quantity": f"diff_rrr_60_minus_rrr_{long_}",
                         "mean": float(d.mean()), "ci": task_ci(d, rng), "npos_tasks": int((d > 0).sum()),
                         "nneg_tasks": int((d < 0).sum())})
    cdf = pd.DataFrame(rows)
    cdf.to_csv(OUT / "sim_longlag_cells.csv", index=False)
    Q = {(r.cell, r.pipeline, r.quantity): r for r in cdf.itertuples()}
    long_lags = [120, 240, 480]
    # R1 validity: the no-prior, no-memory cell is not positive at any lag
    r1 = {l: Q[("neg_pure", "raw", f"prior_rrr_{l}")].npos_tasks for l in LONG_LAGS}
    valid = {l: bool(v < NEED) for l, v in r1.items()}
    out["R1_null_npos_by_lag"] = r1
    out["R1_valid_lags"] = valid
    # R2: under the calibrated drift no long horizon carries the prior
    full_x1 = Q[("lowrank_x1", "raw", "prior_full")].mean
    sel = {l: bool(Q[("lowrank_x1", "raw", f"prior_rrr_{l}")].npos_tasks >= NEED and
                   Q[("lowrank_x1", "raw", f"prior_rrr_{l}")].mean >= 0.25 * full_x1) for l in long_lags if valid[l]}
    out["R2_drift_x1"] = {"selected_by_lag": sel,
                          "reading": "contradicted: a long horizon carries the prior under calibrated drift"
                          if any(sel.values()) else "supported: no long horizon carries the prior under calibrated drift"}
    # R3: without drift, does prior content fall beyond the prior's timescale?
    r3 = {}
    for l in (240, 480):
        q = Q[("nodrift", "raw", f"diff_rrr_60_minus_rrr_{l}")]
        r3[l] = {"mean": q.mean, "tasks_30s_higher": q.npos_tasks, "tasks_long_higher": q.nneg_tasks}
    if all(r3[l]["tasks_30s_higher"] >= NEED for l in r3):
        rd3 = "supported: without drift, prior content falls from 30 s to 2 and 4 min"
    elif any(r3[l]["tasks_long_higher"] >= NEED for l in r3):
        rd3 = "contradicted: without drift, a 2 or 4 min horizon carries more prior than 30 s"
    else:
        rd3 = "no clear change between 30 s and 2-4 min without drift"
    out["R3_nodrift_shape"] = {"by_lag": r3, "reading": rd3}
    # descriptive tables for the report
    for cell, pipe in sorted({(c, p) for c, p, _ in Q}):
        out.setdefault("profiles", {})[f"{cell}/{pipe}"] = {
            str(l): {"prior": Q[(cell, pipe, f"prior_rrr_{l}")].mean, "prior_ci": Q[(cell, pipe, f"prior_rrr_{l}")].ci,
                     "npos": Q[(cell, pipe, f"prior_rrr_{l}")].npos_tasks,
                     "cur_side": Q[(cell, pipe, f"cur_side_rrr_{l}")].mean,
                     "elapsed": Q[(cell, pipe, f"elapsed_rrr_{l}")].mean} for l in LONG_LAGS} | {
            "pca": Q[(cell, pipe, "prior_pca")].mean, "random": Q[(cell, pipe, "prior_random")].mean,
            "full": Q[(cell, pipe, "prior_full")].mean}
    rho = pd.read_csv(ROOT / "results" / "a17" / "timescales.csv")
    rcol = {1: "rho_0.5s", 4: "rho_2s", 16: "rho_8s", 60: "rho_30s", 120: "rho_60s", 240: "rho_120s", 480: "rho_240s"}
    rho2 = [float((rho[rcol[l]] ** 2).median()) for l in LONG_LAGS]
    for cell in ("nodrift", "favourable"):
        m = [Q[(cell, "raw", f"prior_rrr_{l}")].mean for l in LONG_LAGS]
        out.setdefault("spearman_prior_vs_rho2", {})[cell] = float(sps.spearmanr(m, rho2).statistic)
    write_json(OUT / "sim_longlag.json", out)
    print(json.dumps({k: out[k] for k in ("reproduction", "R1_valid_lags", "R2_drift_x1", "R3_nodrift_shape")},
                     indent=1, default=str))
    for k, v in out["profiles"].items():
        print(k, {l: round(v[str(l)]["prior"], 3) for l in LONG_LAGS}, "pca", round(v["pca"], 3), "full",
              round(v["full"], 3))
    log_run(cfg, "29_A20 sim_longlag_summary", f"A20 part 1: reproduction {rep['passed']}; R2 '{out['R2_drift_x1']['reading']}'; "
                                               f"R3 '{rd3}'")


# ============================================================================ part 2: recordings at long lags
ROOTS = {"raw": ("results_a20_longlag_raw", "results"), "cos": ("results_a17_longlag_c", "results_detrend_c"),
         "quad": ("results_a17_longlag_q", "results_detrend_q")}


def _read(root, kind, eids):
    return pd.concat([pd.read_parquet(ROOT / root / kind / f"{e}_d5.pqt") for e in eids], ignore_index=True)


def raw_reproduction(eids):
    new, old = ROOTS["raw"]
    out = {"alpha_equal": all(json.loads((ROOT / new / "subspaces" / f"{e}_d5.json").read_text())["alpha"] ==
                              json.loads((ROOT / old / "subspaces" / f"{e}_d5.json").read_text())["alpha"] for e in eids)}
    sets = [f"rrr_{l}" for l in REG_LAGS] + ["pca", "random"]
    for kind in ("decoding", "null"):
        a, b = _read(new, kind, eids), _read(old, kind, eids)
        keys = ["eid", "feature_set", "variable"] + (["pseudo_id"] if kind == "null" else [])
        a, b = a[a.feature_set.isin(sets)], b[b.feature_set.isin(sets)]
        m = a.merge(b, on=keys, suffixes=("_new", "_old"), how="outer", indicator=True)
        out[f"{kind}_rows_matched"] = bool((m["_merge"] == "both").all())
        out[f"{kind}_max_abs_diff"] = float(np.nanmax(np.abs(m.score_new - m.score_old)))
    out["passed"] = bool(out["alpha_equal"] and out["decoding_rows_matched"] and out["null_rows_matched"]
                         and out["decoding_max_abs_diff"] < 1e-9 and out["null_max_abs_diff"] < 1e-9)
    return out


def chance_angle(p, d=5, n=200, rng=None):
    rng = rng or np.random.default_rng(0)
    m = []
    for _ in range(n):
        a, _ = np.linalg.qr(rng.standard_normal((p, d)))
        b, _ = np.linalg.qr(rng.standard_normal((p, d)))
        s = np.clip(np.linalg.svd(a.T @ b, compute_uv=False), -1, 1)
        m.append(np.degrees(np.arccos(s)).mean())
    return float(np.mean(m))


def stage_longlag_summary(cfg):
    frozen = load_frozen(cfg)
    subj = {s["eid"]: s["subject"] for s in frozen["sessions"]}
    eids = list(subj)
    rep = raw_reproduction(eids)
    out = {"raw_reproduction": rep}
    if not rep["passed"]:
        write_json(OUT / "longlag_roots.json", out)
        raise SystemExit(f"raw reproduction failed: {rep}")
    rng = np.random.default_rng(cfg["seed"])
    rows, grows = [], []
    mmean = lambda df, col: df.assign(subject=df.eid.map(subj)).groupby("subject")[col].mean()
    for tag, (root, _) in ROOTS.items():
        real, null = _read(root, "decoding", eids), _read(root, "null", eids)
        cs = corrected_scores(real, null)
        for fs in [f"rrr_{l}" for l in LONG_LAGS] + ["pca", "random"]:
            lag = int(fs.split("_")[1]) if fs.startswith("rrr_") else None
            row = {"root": tag, "feature_set": fs, "lag_s": lag * 0.5 if lag else np.nan}
            for var in ("prior", "cur_side", "elapsed_time"):
                x = cs[(cs.feature_set == fs) & (cs.variable == var)]
                m = mmean(x, "value")
                lo, hi = bootstrap_ci(m.to_numpy(), rng)
                row.update({f"{var}_mean": float(m.mean()), f"{var}_ci_lo": lo, f"{var}_ci_hi": hi})
            if lag and lag != 1:
                for ref in ("rrr_1", "pca"):
                    d = paired_null_diff(real, null, "prior", fs, ref)
                    m = mmean(d, "corrected")
                    w = wilcoxon_greater(m.to_numpy())
                    row.update({f"vs_{ref}_mean": float(m.mean()), f"vs_{ref}_p": w["p"],
                                f"vs_{ref}_mice_pos": int((m > 0).sum())})
            rows.append(row)
        # geometry: within-lag split-half angle and cross-lag angle to the 0.5 s subspace (session alpha, readout basis)
        geo = _read(root, "geometry", eids)
        geo = geo[(geo.alpha_mode == "session") & (geo.basis == "Vin")]
        pmap = {e: json.loads((ROOT / root / "subspaces" / f"{e}_d5.json").read_text()).get("p") for e in eids}
        for l in LONG_LAGS:
            same = geo[(geo.lag_A == l) & (geo.lag_B == l)]
            cross = geo[((geo.lag_A == 1) & (geo.lag_B == l)) | ((geo.lag_A == l) & (geo.lag_B == 1))]
            cross30 = geo[((geo.lag_A == 60) & (geo.lag_B == l)) | ((geo.lag_A == l) & (geo.lag_B == 60))]
            grows.append({"root": tag, "lag_s": l * 0.5,
                          "split_half_same_lag_deg": float(mmean(same, "mean_deg").mean()),
                          "cross_vs_0p5s_deg": float(mmean(cross.groupby("eid", as_index=False).mean_deg.mean(),
                                                           "mean_deg").mean()),
                          "cross_vs_30s_deg": float(mmean(cross30.groupby("eid", as_index=False).mean_deg.mean(),
                                                          "mean_deg").mean())})
        if tag == "raw":
            ch = {e: chance_angle(int(p)) for e, p in pmap.items() if p}
            out["chance_mean_angle_deg"] = float(pd.Series(ch).groupby(pd.Series(ch).index.map(subj)).mean().mean())
    tab, gtab = pd.DataFrame(rows), pd.DataFrame(grows)
    tab.to_csv(OUT / "longlag_roots.csv", index=False)
    gtab.to_csv(OUT / "longlag_geometry.csv", index=False)
    r = tab[(tab.root == "raw") & (tab.feature_set == "rrr_120")].iloc[0]
    out["raw_reading"] = "band selection" if (r.vs_rrr_1_p < 0.05 and r.vs_pca_p < 0.05) else "no band selection"
    out["raw_tests_60s"] = {"vs_0.5s": {"mean": r.vs_rrr_1_mean, "p": r.vs_rrr_1_p},
                            "vs_pca": {"mean": r.vs_pca_mean, "p": r.vs_pca_p}}
    write_json(OUT / "longlag_roots.json", out)
    pd.set_option("display.width", 250)
    print(tab.round(3).to_string(index=False))
    print(gtab.round(1).to_string(index=False))
    print(json.dumps(out, indent=1, default=str))
    log_run(cfg, "29_A20 longlag_summary", f"A20 part 2: raw reproduction {rep['passed']}; raw reading "
                                           f"'{out['raw_reading']}'")


# ============================================================================ part 4: longer stimulus memory
def mem_params(tau, gain):
    lr = json.loads((A18 / "calibration.json").read_text())["lowrank"]["params"]
    return {**lr, "prior_gain": 0.0, "history_gain": float(gain), "history_tau": float(tau), "history_k": MEM_K}


def mem_cal_job(seed, params, cfg):
    _, _, pre, sn, pn = sim(seed, seed - S26.CAL_SEEDS[0], params, "lowrank", cfg)
    return calibration_stats(pre, cfg, sn, pn)


def stage_memory_calibrate(cfg, n_jobs):
    real = json.loads((A18 / "real_targets.json").read_text())["session_median"]
    target = real["full_prev_side_auc"] - 0.5
    out, trace = {"target_prev_side_auc_minus_half": target}, []
    start = json.loads((A18 / "calibration.json").read_text())["neg_history_strong"]["params"]["history_gain"]
    for tau in MEM_TAUS:
        gain = start
        for it in range(S26.MAX_ITER + 1):
            rows = Parallel(n_jobs=n_jobs)(delayed(mem_cal_job)(s, mem_params(tau, gain), cfg) for s in S26.CAL_SEEDS)
            cur = float(np.median([r["full_prev_side_auc"] - 0.5 for r in rows]))
            ratio = cur / target
            trace.append({"tau": tau, "iter": it, "history_gain": gain, "cur": cur, "ratio": ratio,
                          "full_prior_corr_median": float(np.median([r["full_prior_corr"] for r in rows]))})
            print(tau, it, round(gain, 4), round(ratio, 3), flush=True)
            if abs(ratio - 1) <= S26.STOP_TOL or it == S26.MAX_ITER:
                break
            f = 2.0 if cur <= 0 else (target / cur) ** (1.0 * S26.DAMP)
            gain = float(gain * np.clip(f, 0.5, 2.0))
        out[f"tau_{tau:g}"] = {"history_gain": gain, "ratio": ratio, "accepted": bool(abs(ratio - 1) <= S26.ACCEPT_TOL)}
    pd.DataFrame(trace).to_csv(OUT / "memory_calibration_trace.csv", index=False)
    write_json(OUT / "memory_calibration.json", out)
    log_run(cfg, "29_A20 memory_calibrate", f"A20 part 4: {out}")


def mem_job(tau, gain, seed, cfg):
    eid, s, pre, sn, pn = sim(seed, task_of_seed(seed), mem_params(tau, gain), "lowrank", cfg)
    r = {"cell": f"memory_tau{tau:g}", "tau": tau, "seed": seed, "task_eid": eid, **calibration_stats(pre, cfg, sn, pn),
         **analyse_session(pre, cfg, sn, pn, np.random.default_rng([seed, 98]), s["truth"])}
    return r


def stage_memory_sweep(cfg, n_jobs, seeds):
    cal = json.loads((OUT / "memory_calibration.json").read_text())
    jobs = [(tau, cal[f"tau_{tau:g}"]["history_gain"], s) for tau in MEM_TAUS for s in seeds]
    rows = Parallel(n_jobs=n_jobs, verbose=5)(delayed(mem_job)(t, g, s, cfg) for t, g, s in jobs)
    df = pd.DataFrame(rows)
    name = "memory_seeds.csv" if seeds == SEEDS else "smoke_memory_seeds.csv"
    df.to_csv(OUT / name, index=False)
    log_run(cfg, "29_A20 memory_sweep", f"A20 part 4: {len(df)} rows -> {name}")


def stage_memory_summary(cfg):
    real = json.loads((A18 / "real_targets.json").read_text())["session_median"]
    cal = json.loads((OUT / "memory_calibration.json").read_text())
    df = pd.read_csv(OUT / "memory_seeds.csv")
    ref = pd.read_csv(A18 / "sim_seeds.csv")
    ref = ref[(ref.pipeline == "raw") & ref.cell.isin(["neg_history_strong", "nodrift", "lowrank_x1"])]
    both = pd.concat([df, ref], ignore_index=True)
    rng = np.random.default_rng(0)
    tgt, thr = real["full_prior_corr"], real["full_prior_hist_corr"]
    out = {"calibration": cal, "real_full_prior_corr": tgt, "real_hist_controlled": thr, "cells": {}}
    for cell, g in both.groupby("cell"):
        tk = task_level(g, ["prior_full", "priorhist_full", "prior_rrr_1", "prior_rrr_60", "p2_change",
                            "full_prev_side_auc"])
        r = {}
        for c in tk.columns:
            x = tk[c].to_numpy()
            r[c] = {"mean": float(x.mean()), "ci": task_ci(x, rng), "npos_tasks": int((x > 0).sum())}
        r["full_fraction_of_recorded"] = r["prior_full"]["mean"] / tgt
        piv = g.assign(task=task_of_seed(g.seed)).pivot_table(index="task", columns=g.seed >= SEEDS[16],
                                                               values="priorhist_full").to_numpy()
        m = np.median(piv[np.arange(16), rng.integers(0, 2, (20000, 16))], axis=1)
        r["p_median16_hist_le_recorded"] = float(np.mean(m <= thr))
        out["cells"][cell] = r
    for tau in MEM_TAUS:
        c = out["cells"][f"memory_tau{tau:g}"]
        mimic = c["prior_full"]["npos_tasks"] >= NEED and c["prior_full"]["mean"] >= tgt / 2
        escape = c["priorhist_full"]["npos_tasks"] >= NEED
        out[f"tau_{tau:g}_readings"] = {
            "calibrated": cal[f"tau_{tau:g}"]["accepted"],
            "M1_memory_alone_mimics": bool(mimic),
            "M2_escapes_history_control": bool(escape)}
    write_json(OUT / "memory.json", out)
    print(json.dumps(out, indent=1, default=str))
    log_run(cfg, "29_A20 memory_summary", "A20 part 4: " + "; ".join(
        f"tau {t:g}: {out[f'tau_{t:g}_readings']}" for t in MEM_TAUS))


# ============================================================================ part 5: latent model without history inputs
def lds_job(cell, mode, params, seed, history, cfg):
    eid, s, pre, sn, pn = sim(seed, task_of_seed(seed), params, mode, cfg)
    full = calibration_stats(pre, cfg, sn, pn)["full_prior_corr"]
    out = lds_readout(pre, cfg, sn, pn, np.random.default_rng([seed, 97]), history=history)
    out["lds_tau"] = json.dumps(out["lds_tau"])
    return {"cell": cell, "inputs": "drift+history" if history else "drift_only", "seed": seed,
            "task": task_of_seed(seed), "task_eid": eid, "full_prior_regen": full, **out}


def stage_lds_refit(cfg, n_jobs, seeds):
    cells = a18_cells()
    jobs = [(c, *cells[c], s, False) for c in LDS_CELLS for s in seeds] + \
           [("favourable", *cells["favourable"], s, True) for s in seeds]
    rows = Parallel(n_jobs=n_jobs, verbose=5)(delayed(lds_job)(c, m, p, s, h, cfg) for c, m, p, s, h in jobs)
    df = pd.DataFrame(rows)
    name = "lds_refit_seeds.csv" if seeds == SEEDS else "smoke_lds_refit_seeds.csv"
    df.to_csv(OUT / name, index=False)
    log_run(cfg, "29_A20 lds_refit", f"A20 part 5: {len(df)} latent-model fits -> {name}")


def stage_lds_summary(cfg):
    df = pd.read_csv(OUT / "lds_refit_seeds.csv")
    res = {}
    for (cell, inp), g in df.groupby(["cell", "inputs"]):
        tk = g.groupby("task")[["lds_all", "lds_band", "full_prior_regen"]].mean()
        x = tk.lds_all.to_numpy()
        res[f"{cell}/{inp}"] = {"lds_all_mean": float(x.mean()), "lds_all_npos_tasks": int((x > 0).sum()),
                                "lds_all_binom_p": float(binom.sf(int((x > 0).sum()) - 1, 16, 0.5)),
                                "lds_band_mean": float(np.nanmean(tk.lds_band)),
                                "full_mean": float(tk.full_prior_regen.mean()),
                                "n_converged": int(g.lds_converged.sum()), "n": int(len(g))}
    k = lambda c: res[f"{c}/drift_only"]
    fav = k("favourable")
    pos = fav["lds_all_npos_tasks"] >= NEED and fav["lds_all_mean"] >= 0.5 * fav["full_mean"]
    lr, hs, npure = k("lowrank_x1"), k("neg_history_strong"), k("neg_pure")
    b1 = lr["lds_all_npos_tasks"] >= NEED and lr["lds_all_mean"] >= 0.5 * lr["full_mean"]
    b2 = hs["lds_all_npos_tasks"] < NEED and hs["lds_all_mean"] <= 0.25 * lr["lds_all_mean"]
    null_ok = npure["lds_all_npos_tasks"] < NEED
    if not null_ok:
        reading = "readout miscalibrated (null cell positive): stop"
    elif not pos:
        reading = "positive control failed: the refitted model does not recover a strong prior without drift: stop"
    elif b1 and b2:
        reading = "gate passed: apply to the recordings"
    elif b1:
        reading = "recovers a correlated signal but does not separate belief from stimulus memory: stop"
    else:
        reading = "positive control passed but the prior is not retained under calibrated drift: stop"
    out = {"cells": res, "positive_control": bool(pos), "B1_prior_retained": bool(b1),
           "B2_history_not_mimicked": bool(b2), "null_calibrated": bool(null_ok), "reading": reading,
           "proceed_to_recordings": reading.startswith("gate passed")}
    write_json(OUT / "lds_refit.json", out)
    print(json.dumps(out, indent=1))
    log_run(cfg, "29_A20 lds_summary", f"A20 part 5: {reading}")


def lds_real_job(eid, subject, cfg):
    pre = load_npz(interim_path(cfg, eid))
    sn, pn = pseudo_priors(len(pre["side"]), np.random.default_rng(session_seed(eid, cfg["seed"], "null")))
    out = lds_readout(pre, cfg, sn, pn, np.random.default_rng(session_seed(eid, cfg["seed"], "lds_a20")),
                      history=False)
    out["lds_tau"] = json.dumps(out["lds_tau"])
    return {"eid": eid, "subject": subject, **out}


def stage_lds_real(cfg, n_jobs):
    gate = json.loads((OUT / "lds_refit.json").read_text())
    if not gate["proceed_to_recordings"]:
        print("lds_refit did not pass; the latent model is not applied to the recordings:", gate["reading"])
        log_run(cfg, "29_A20 lds_real", f"A20 part 5: not run ({gate['reading']})")
        return
    frozen = load_frozen(cfg)
    rows = Parallel(n_jobs=n_jobs)(delayed(lds_real_job)(s["eid"], s["subject"], cfg) for s in frozen["sessions"])
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "lds_real.csv", index=False)
    m = df.groupby("subject").lds_all.mean()
    w = wilcoxon_greater(m.to_numpy())
    rt = pd.read_csv(A18 / "real_targets.csv")
    out = {"mouse_mean": float(m.mean()), "session_median": float(df.lds_all.median()), "p": w["p"],
           "mice_pos": int((m > 0).sum()), "n_mice": int(len(m)),
           "full_population_session_median": float(rt.full_prior_corr.median()),
           "reading": "latent model finds prior content in the recordings" if w["p"] < 0.05 else "not found"}
    write_json(OUT / "lds_real.json", out)
    print(json.dumps(out, indent=1))
    log_run(cfg, "29_A20 lds_real", f"A20 part 5 recordings: {out['reading']} (p = {w['p']:.3g})")


# ============================================================================ part 6: subspaces fitted inside the folds
def r2_foldwise(Fs, Y, folds, alpha):
    """As pns.decode.r2_cv, but fold k uses its own feature matrix Fs[k] (all trials projected on fold k's subspace)."""
    Y2 = np.asarray(Y, float)
    Y2 = Y2[:, None] if Y2.ndim == 1 else Y2
    sse, sst = np.zeros(Y2.shape[1]), np.zeros(Y2.shape[1])
    for F, (tr, te) in zip(Fs, folds):
        Xtr, Xte = _standardize(F[tr], F[te])
        ym = Y2[tr].mean(0)
        W = np.linalg.solve(Xtr.T @ Xtr + alpha * np.eye(Xtr.shape[1]), Xtr.T @ (Y2[tr] - ym))
        sse += np.sum((Y2[te] - (Xte @ W + ym)) ** 2, axis=0)
        sst += np.sum((Y2[te] - ym) ** 2, axis=0)
    return 1.0 - sse / sst


def infold_session(eid, subject, cfg):
    pre = load_npz(interim_path(cfg, eid))
    meta = json.loads((ROOT / "results" / "subspaces" / f"{eid}_d5.json").read_text())
    fz = load_npz(ROOT / "results" / "subspaces" / f"{eid}_d5.npz")
    alpha = float(meta["alpha"])
    S = session_S(pre)
    valid = np.asarray(pre["valid"], bool)
    edges = np.asarray(pre["edges"], float)
    centres = 0.5 * (edges[:-1] + edges[1:])
    win, tr, _ = _trial_targets(pre, cfg)["prior"]
    spec = cfg["windows"][win]
    t_on = np.asarray(pre[spec["event"]], float)[tr]
    Wraw = window_S(pre, win)[tr]
    nf, ra = cfg["cv"]["n_folds"], cfg["decode"]["ridge_alpha"]
    emb = cfg["cv"]["embargo_bins"] * cfg["binning"]["bin_s"]
    folds = contiguous_folds(len(tr), nf)
    _, pn = pseudo_priors(len(pre["side"]), np.random.default_rng(session_seed(eid, cfg["seed"], "null")))
    prior = np.asarray(pre["prior"], float)
    Y = np.column_stack([prior[tr], pn[:, tr].T])
    # whole-session reference (the registered subspaces): must reproduce results/decoding and results/null
    Zw = ZScore(fz["z_mu"], fz["z_sd"]).transform(Wraw)
    whole = {f"rrr_{l}": fz[f"Vin_full_{l}"] for l in REG_LAGS}
    whole["pca"] = fz["V_pca"]
    scores = {("whole", k): r2_cv(Zw @ V, Y, folds, ra) for k, V in whole.items()}
    # in-fold: each fold's subspaces are fitted with the test fold's time span (plus the embargo) removed
    fold_V = []
    for _, te in folds:
        lo, hi = t_on[te].min() + spec["win"][0] - emb, t_on[te].max() + spec["win"][1] + emb
        seg = np.where(centres < lo, 0, np.where(centres > hi, 1, -1))
        Vk = {}
        for l in REG_LAGS:
            f, zs_l = fit_rrr(S, l, 5, alpha, valid, seg)
            Vk[f"rrr_{l}"] = (f.Vin, zs_l)
        trbins = valid & (seg >= 0)
        zs_p = ZScore.fit(S[trbins])
        Vk["pca"] = (pca_basis(zs_p.transform(S[trbins]), 5), zs_p)
        fold_V.append(Vk)
    for k in whole:
        Fs = [zs.transform(Wraw) @ V for V, zs in (fv[k] for fv in fold_V)]
        scores[("infold", k)] = r2_foldwise(Fs, Y, folds, ra)
    row = {"eid": eid, "subject": subject, "alpha": alpha}
    for (mode, k), sc in scores.items():
        row[f"{mode}_{k}_raw"] = float(sc[0])
        row[f"{mode}_{k}"] = float(sc[0] - np.median(sc[1:]))
    for mode in ("whole", "infold"):
        a, b = scores[(mode, "rrr_60")], scores[(mode, "rrr_1")]
        row[f"{mode}_p2_change"] = float((a[0] - b[0]) - np.median(a[1:] - b[1:]))
    # reproduction of the registered whole-session scores
    reg = pd.read_parquet(ROOT / "results" / "decoding" / f"{eid}_d5.pqt")
    reg = reg[reg.variable == "prior"].set_index("feature_set")["score"]
    row["repro_max_abs_diff"] = float(max(abs(scores[("whole", k)][0] - reg[k]) for k in whole))
    return row


def stage_infold(cfg, n_jobs):
    frozen = load_frozen(cfg)
    rows = Parallel(n_jobs=n_jobs)(delayed(infold_session)(s["eid"], s["subject"], cfg) for s in frozen["sessions"])
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "infold_sessions.csv", index=False)
    out = {"repro_max_abs_diff": float(df.repro_max_abs_diff.max())}
    if out["repro_max_abs_diff"] > 1e-9:
        write_json(OUT / "infold.json", out)
        raise SystemExit(f"whole-session scores not reproduced: {out}")
    rng = np.random.default_rng(0)
    for mode in ("whole", "infold"):
        for k in [f"rrr_{l}" for l in REG_LAGS] + ["pca", "p2_change"]:
            m = df.groupby("subject")[f"{mode}_{k}"].mean()
            lo, hi = bootstrap_ci(m.to_numpy(), rng)
            out.setdefault(mode, {})[k] = {"mouse_mean": float(m.mean()), "ci": [lo, hi],
                                           "session_median": float(df[f"{mode}_{k}"].median()),
                                           "mice_pos": int((m > 0).sum())}
    m = df.groupby("subject")["infold_p2_change"].mean()
    w = wilcoxon_greater(m.to_numpy())
    out["infold_p2"] = {"p": w["p"], "mean": float(m.mean()), "median": w["median"]}
    out["reading"] = ("contradicts: in-fold horizon change positive" if w["p"] < 0.05
                      else "whole-session fitting does not explain the negative P2")
    diff = df.groupby("subject")[[f"whole_{k}" for k in ("rrr_1", "rrr_60", "pca")]].mean().to_numpy() - \
        df.groupby("subject")[[f"infold_{k}" for k in ("rrr_1", "rrr_60", "pca")]].mean().to_numpy()
    out["whole_minus_infold_mouse_mean"] = dict(zip(("rrr_1", "rrr_60", "pca"), map(float, diff.mean(0))))
    write_json(OUT / "infold.json", out)
    print(json.dumps(out, indent=1))
    log_run(cfg, "29_A20 infold", f"A20 part 6: {out['reading']} (p = {w['p']:.3g})")


def main():
    args, cfg, n_jobs = setup(__doc__, extra)
    OUT.mkdir(parents=True, exist_ok=True)
    seeds = args.seeds or SEEDS
    {"reanalysis": lambda: stage_reanalysis(cfg, args.reuse_power_curve),
     "sim_longlag": lambda: stage_sim_longlag(cfg, n_jobs, seeds),
     "sim_longlag_summary": lambda: stage_sim_longlag_summary(cfg),
     "longlag_summary": lambda: stage_longlag_summary(cfg),
     "memory_calibrate": lambda: stage_memory_calibrate(cfg, n_jobs),
     "memory_sweep": lambda: stage_memory_sweep(cfg, n_jobs, seeds),
     "memory_summary": lambda: stage_memory_summary(cfg),
     "lds_refit": lambda: stage_lds_refit(cfg, n_jobs, seeds),
     "lds_summary": lambda: stage_lds_summary(cfg),
     "lds_real": lambda: stage_lds_real(cfg, n_jobs),
     "infold": lambda: stage_infold(cfg, n_jobs)}[args.stage]()


if __name__ == "__main__":
    main()
