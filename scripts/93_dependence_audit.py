"""Dependence audit (post hoc, 7 December): reused stimulus sequences and repeated sessions within mice.

The 16 registered sessions come from 13 mice and use only 5 distinct pre-generated stimulus sequences, so every
quantity derived from the stimuli (the prior, the pseudo-session-corrected prior scores) may be correlated across
sessions that share a sequence. The registered tests average sessions within mice and test the 13 mouse values; the
gate combines 16 session p-values by Fisher's method. Neither assumption is redefined here; these are separate
sensitivity analyses.

Checks
  gatecal   Calibration of the Fisher-combined gate under sequence sharing. For each of R replicates, one pseudo block
            sequence is drawn per real sequence group and used as the "real" target in every session of that group
            (truncated to each session's trial count), scored with the registered gate decoder (Lasso, nested
            interleaved CV, pns.pipeline.gate_session logic) against 200 fresh per-session pseudo-priors; session
            p-values are combined by Fisher. Baseline: the same, with an independent pseudo sequence per session (each
            session's fresh nulls in turn). Reports the false-positive rate at 0.05 and the calibrated p of the observed
            Fisher statistic.
  gatelev   The gate at mouse level (one-sided Wilcoxon on mouse-mean corrected R^2) and sequence level (exact
            sign-flip over the 5 sequence means; smallest attainable one-sided p = 1/32).
  reglev    Registered P1 (intersection of the two floor differences), P2 and P3 recomputed at mouse level
            (reproducing the registered statistics) and at sequence level (sign-flip over 5 sequence means).
  intervals Sequence-level bootstrap intervals for the prior's planted-share equivalent (scripts/92) and for the 50%
            detection shares (A41 cells), alongside the session-level ones.

  extras    (a) A41 planted cells whose corrected score falls below -0.5 (decoder blow-ups) per method and share, and the
            50% detection shares without the sessions that contain them (sensitivity only); (b) the registered drift
            probe applied to every RRR horizon; (c) the cross-validated prior-associated variance at mouse level (sign
            test, mouse-median planted-share equivalent) and sequence level (sign-flip).

Output: results/dependence_audit_2026-12-07/summary.json and CSVs.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import glob  # noqa: E402
import hashlib  # noqa: E402
import itertools  # noqa: E402
import json  # noqa: E402
import sys  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import stats  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
os.chdir(ROOT)
from pns.analysis import paired_null_diff  # noqa: E402
from pns.config import load_config, load_frozen  # noqa: E402
from pns.decode import lasso_nested_r2  # noqa: E402
from pns.pipeline import window_S  # noqa: E402
from pns.prior import bayes_optimal_prior, pseudo_sides  # noqa: E402
from pns.runner import load_npz  # noqa: E402

OUT = ROOT / "results" / "dependence_audit_2026-12-07"
CFG = load_config(ROOT / "config.yaml")
FZ = load_frozen(CFG)["sessions"]
EIDS = [s["eid"] for s in FZ]
SUBJ = {s["eid"]: s["subject"] for s in FZ}


def _seq():
    out = {}
    for e in EIDS:
        z = np.load(ROOT / "data" / "interim" / f"{e}.npz", allow_pickle=True)
        out[e] = hashlib.sha1(np.asarray(z["side"], np.int8)[:400].tobytes()).hexdigest()[:10]
    return pd.Series(out, name="seq")


SEQ = _seq()


def signflip(x, alternative="greater"):
    x = np.asarray(x, float)
    obs = x.mean()
    m = np.array([np.mean(x * np.array(s)) for s in itertools.product((1, -1), repeat=len(x))])
    return float(np.mean(m >= obs) if alternative == "greater" else np.mean(m <= obs))


def fisher(p):
    p = np.clip(np.asarray(p, float), 1e-300, 1)
    return float(-2 * np.log(p).sum())


# ------------------------------------------------------------------ gatecal
def check_gatecal(R=200, n_null=200):
    rng = np.random.default_rng(20261207)
    groups = SEQ.groupby(SEQ).groups
    pre = {e: load_npz(ROOT / "data" / "interim" / f"{e}.npz") for e in EIDS}
    ntr = {e: len(pre[e]["side"]) for e in EIDS}
    shared = {}                                   # eid -> (R, n_trials) shared pseudo priors
    for g, members in groups.items():
        nmax = max(ntr[e] for e in members)
        sides = np.stack([pseudo_sides(nmax, rng)[1] for _ in range(R)])
        for e in members:
            shared[e] = bayes_optimal_prior(sides[:, :ntr[e]])
    rows, P_shared, P_indep = [], [], []
    for e in EIDS:
        p = pre[e]
        mask = np.asarray(p["mask"], bool)
        W = window_S(p, "pre_stim")
        tr = np.flatnonzero(mask & ~np.any(np.isnan(W), axis=1))
        nulls = bayes_optimal_prior(np.stack([pseudo_sides(ntr[e], rng)[1] for _ in range(n_null)]))
        Y = np.column_stack([shared[e][:, tr].T, nulls[:, tr].T])
        r2 = lasso_nested_r2(W[tr], Y, CFG["gate"]["n_folds"], np.random.default_rng(int(rng.integers(2**31))))
        sh, nu = r2[:R], r2[R:]
        p_sh = (1 + (nu[None, :] >= sh[:, None]).sum(1)) / (1 + n_null)
        p_in = np.array([(1 + np.sum(np.delete(nu, j) >= nu[j])) / n_null for j in range(R)])  # j vs other 199
        P_shared.append(p_sh)
        P_indep.append(p_in)
        print("gatecal", e[:8], "mean p shared %.3f indep %.3f" % (p_sh.mean(), p_in.mean()), flush=True)
    P_shared, P_indep = np.array(P_shared), np.array(P_indep)          # (16, R)
    chi_sh = np.array([fisher(P_shared[:, r]) for r in range(R)])
    chi_in = np.array([fisher(P_indep[:, r]) for r in range(R)])
    df = 2 * len(EIDS)
    obs_p = [json.loads((ROOT / "results" / "gate" / f"{e}.json").read_text())["p"] for e in EIDS]
    chi_obs = fisher(obs_p)
    pd.DataFrame({"chi2_shared": chi_sh, "chi2_indep": chi_in}).to_csv(OUT / "gatecal_replicates.csv", index=False)
    return {"R": R, "observed_fisher_p_nominal": float(stats.chi2.sf(chi_obs, df)),
            "fpr_nominal_0.05_shared": float(np.mean(stats.chi2.sf(chi_sh, df) < 0.05)),
            "fpr_nominal_0.05_indep": float(np.mean(stats.chi2.sf(chi_in, df) < 0.05)),
            "calibrated_p_observed_shared": float((1 + np.sum(chi_sh >= chi_obs)) / (1 + R)),
            "calibrated_p_observed_indep": float((1 + np.sum(chi_in >= chi_obs)) / (1 + R)),
            "max_chi2_shared": float(chi_sh.max()), "chi2_observed": chi_obs,
            "q95_chi2_shared": float(np.quantile(chi_sh, 0.95)), "q95_chi2_indep": float(np.quantile(chi_in, 0.95)),
            "chi2_crit_nominal": float(stats.chi2.isf(0.05, df))}


# ------------------------------------------------------------------ gatelev
def check_gatelev():
    g = pd.DataFrame([{"eid": e, **json.loads((ROOT / "results" / "gate" / f"{e}.json").read_text())} for e in EIDS])
    g["subject"], g["seq"] = g.eid.map(SUBJ), g.eid.map(SEQ)
    m = g.groupby("subject").corrected.mean()
    s = g.groupby("seq").corrected.mean()
    per_seq = g.groupby("seq").agg(n=("eid", "size"), n_sig=("p", lambda x: int((x < 0.05).sum())),
                                   mean_corr=("corrected", "mean"))
    per_seq.to_csv(OUT / "gate_by_sequence.csv")
    return {"mouse_wilcoxon_p": float(stats.wilcoxon(m, alternative="greater").pvalue), "mice_positive": int((m > 0).sum()),
            "n_mice": int(len(m)), "sequence_signflip_p": signflip(s.to_numpy()), "sequences_positive": int((s > 0).sum()),
            "n_sequences": int(len(s)), "sig_sessions_by_sequence": per_seq.n_sig.astype(int).tolist(),
            "sessions_by_sequence": per_seq.n.astype(int).tolist()}


# ------------------------------------------------------------------ reglev
def check_reglev():
    real = pd.concat([pd.read_parquet(f) for f in glob.glob(str(ROOT / "results/decoding/*_d5.pqt"))])
    null = pd.concat([pd.read_parquet(f) for f in glob.glob(str(ROOT / "results/null/*_d5.pqt"))])
    out = {}
    for name, (var, a, b) in {"P2": ("prior", "rrr_60", "rrr_1"), "P3": ("cur_side", "rrr_1", "rrr_60")}.items():
        t = paired_null_diff(real, null, var, a, b).set_index("eid")
        t["subject"], t["seq"] = t.index.map(SUBJ), t.index.map(SEQ)
        m, s = t.groupby("subject").corrected.mean(), t.groupby("seq").corrected.mean()
        out[name] = {"mouse_wilcoxon_p": float(stats.wilcoxon(m, alternative="greater").pvalue),
                     "mice_predicted_sign": int((m > 0).sum()),
                     "sequence_signflip_p": signflip(s.to_numpy()), "sequences_predicted_sign": int((s > 0).sum()),
                     "sequence_means": [float(x) for x in s.to_numpy()]}
    geo = pd.read_csv(ROOT / "results/stats/d5/geometry_sessions.csv")
    geo["seq"] = geo.eid.map(SEQ)
    s = geo.groupby("seq")[["diff_short", "diff_long"]].mean()
    pa, pb = signflip(s.diff_short.to_numpy()), signflip(s.diff_long.to_numpy())
    out["P1"] = {"sequence_signflip_p_iut": max(pa, pb), "sequences_above_both": int((s.min(1) > 0).sum()),
                 "sequence_means_long": [float(x) for x in s.diff_long.to_numpy()]}
    out["note"] = "5 sequences: smallest attainable one-sided sign-flip p is 1/32 = 0.031"
    return out


# ------------------------------------------------------------------ intervals
def check_intervals(B=2000):
    import statsmodels.api as sm
    rng = np.random.default_rng(11)
    cal = pd.read_csv(ROOT / "results/restructure_2026-12-07/calib_sessions.csv").set_index("eid")
    c = pd.read_csv(ROOT / "results_sim/a41/plant_cells.csv")
    c = c[c.share > 0].copy()
    c["ls"] = np.log10(c.share)
    seqs = SEQ.loc[EIDS]
    useq = seqs.unique()

    def ed50(d, col):
        X = sm.add_constant(d.ls.values)
        try:
            a, b = sm.GLM(d[col].astype(float).values, X,
                          family=sm.families.Binomial(link=sm.families.links.Probit())).fit().params
            return float(10 ** (-a / b))
        except Exception:
            return np.nan

    out = {}
    draws = [np.concatenate([seqs.index[seqs == s].values for s in rng.choice(useq, len(useq))]) for _ in range(B)]
    for nm in ("eq_cv", "eq_ins"):
        bs = [float(np.median(cal.loc[ks, nm])) for ks in draws]
        out[f"{nm}_median_seqboot95"] = [float(x) for x in np.percentile(bs, [2.5, 97.5])]
    for col in ("rrr_30s_exceeds", "rrr_0.5s_exceeds", "pca_exceeds"):
        bs = [ed50(pd.concat([c[c.eid == k] for k in ks]), col) for ks in draws[:400]]
        out[f"ed50_{col}_seqboot95"] = [float(x) for x in np.nanpercentile(bs, [2.5, 97.5])]
    out["n_sequences"] = int(len(useq))
    out["sessions_per_sequence"] = sorted(seqs.value_counts().astype(int).tolist(), reverse=True)
    return out


def check_extras():
    import statsmodels.api as sm
    out = {}
    c = pd.read_csv(ROOT / "results_sim/a41/plant_cells.csv")
    bad = {}
    for m in ("rrr_30s", "rrr_0.5s", "pca"):
        x = c[c[f"{m}_corrected"] < -0.5]
        bad[m] = {str(k): int(v) for k, v in x.groupby("share").size().items()}
    out["a41_blowup_cells_lt_-0.5"] = bad
    eb = sorted(set(c.loc[(c.rrr_30s_corrected < -0.5) | (c["rrr_0.5s_corrected"] < -0.5), "eid"]))
    out["a41_blowup_sessions"] = [e[:8] for e in eb]
    out["a41_min_corrected"] = {m: float(c[f"{m}_corrected"].min()) for m in ("rrr_30s", "rrr_0.5s", "pca")}
    d = c[(c.share > 0) & ~c.eid.isin(eb)].copy()
    d["ls"] = np.log10(d.share)
    for m in ("rrr_30s", "rrr_0.5s", "pca"):
        X = sm.add_constant(d.ls.values)
        a_, b_ = sm.GLM(d[f"{m}_exceeds"].astype(float).values, X,
                        family=sm.families.Binomial(link=sm.families.links.Probit())).fit().params
        out[f"ed50_without_blowup_sessions_{m}"] = float(10 ** (-a_ / b_))
    ss = pd.read_csv(ROOT / "results/stats/d5/session_scores.csv")
    flags = {}
    for fs in ("rrr_1", "rrr_4", "rrr_16", "rrr_60"):
        n = 0
        for _, g in ss.groupby("eid"):
            get = lambda f, v, col="score": float(g[(g.feature_set == f) & (g.variable == v)][col].iloc[0])  # noqa: E731
            n += int(get(fs, "elapsed_time") > max(get("pca", "elapsed_time"), get("random", "elapsed_time"))
                     and not get(fs, "prior", "p") < 0.05)
        flags[fs] = n
    out["drift_flag_by_horizon"] = flags
    cal = pd.read_csv(ROOT / "results/restructure_2026-12-07/calib_sessions.csv")
    m = cal.groupby("subject")[["V_cv", "eq_cv"]].mean()
    sq = cal.groupby("seq").V_cv.mean()
    out["cv_mouse_level"] = {"mice_positive": int((m.V_cv > 0).sum()), "n_mice": int(len(m)),
                             "sign_test_p": float(stats.binomtest(int((m.V_cv > 0).sum()), len(m), 0.5,
                                                                  "greater").pvalue),
                             "mouse_median_eq": float(m.eq_cv.median())}
    out["cv_sequence_level"] = {"sequences_positive": int((sq > 0).sum()), "signflip_p": signflip(sq.to_numpy())}
    return out


def check_gatecal_spread():
    """Spread of the replicate Fisher statistics (shared vs independent) and a Clopper-Pearson interval for the
    shared-sequence false-positive rate; reads gatecal_replicates.csv written by check_gatecal."""
    r = pd.read_csv(OUT / "gatecal_replicates.csv")
    df = 2 * len(EIDS)
    k = int((stats.chi2.sf(r.chi2_shared, df) < 0.05).sum())
    ci = stats.binomtest(k, len(r)).proportion_ci(method="exact")
    return {"sd_chi2_shared": float(r.chi2_shared.std()), "sd_chi2_indep": float(r.chi2_indep.std()),
            "mean_chi2_shared": float(r.chi2_shared.mean()), "mean_chi2_indep": float(r.chi2_indep.mean()),
            "fpr_shared_count": k, "fpr_shared_ci95": [float(ci.low), float(ci.high)]}


def check_paired_ed50(B=1000):
    """Paired comparison of 50% detection shares between methods: each session-bootstrap resample is shared by all
    methods, so differences are paired. Also the fitted per-plant detection probability at the prior's planted-share
    equivalent (cross-validated median and upper 95% end, scripts/92)."""
    import statsmodels.api as sm
    c = pd.read_csv(ROOT / "results_sim/a41/plant_cells.csv")
    c = c[c.share > 0].copy()
    c["ls"] = np.log10(c.share)
    cv = json.loads((ROOT / "results/restructure_2026-12-07/summary.json").read_text())["calib"]["cv"]
    meths = ("rrr_30s", "rrr_0.5s", "pca")

    def fit(d, m):
        X = sm.add_constant(d.ls.values)
        return sm.GLM(d[f"{m}_exceeds"].astype(float).values, X,
                      family=sm.families.Binomial(link=sm.families.links.Probit())).fit().params

    out = {}
    for m in meths:
        a_, b_ = fit(c, m)
        for lab, x in (("median", cv["median_eq"]), ("upper", cv["boot95_eq"][1])):
            out[f"p_detect_{m}_at_prior_{lab}"] = float(stats.norm.cdf(a_ + b_ * np.log10(x)))
    rng = np.random.default_rng(5)
    eids = np.array(EIDS)
    D = {k: [] for k in ("30s_minus_pca", "30s_minus_0.5s", "0.5s_minus_pca")}
    for _ in range(B):
        d = pd.concat([c[c.eid == k] for k in rng.choice(eids, len(eids))])
        e = {}
        for m in meths:
            a_, b_ = fit(d, m)
            e[m] = 10 ** (-a_ / b_)
        D["30s_minus_pca"].append(e["rrr_30s"] - e["pca"])
        D["30s_minus_0.5s"].append(e["rrr_30s"] - e["rrr_0.5s"])
        D["0.5s_minus_pca"].append(e["rrr_0.5s"] - e["pca"])
    for k, v in D.items():
        v = np.array(v)
        out[f"diff_{k}_boot95"] = [float(x) for x in np.percentile(v, [2.5, 97.5])]
        out[f"diff_{k}_frac_below_0"] = float(np.mean(v < 0))
    return out


def check_rawr2():
    """Raw held-out R^2 and null percentiles of the registered prior decoding (results/stats/d5/session_scores.csv,
    registered decoder, 200 pseudo-sessions) for the main representations, the full-population reference with the
    same decoder (results/a16/sessions_d5.csv) and the registered gate decoder (results/gate); the registered P2
    statistic's median and mean (results/stats/d5/primary.csv)."""
    ss = pd.read_csv(ROOT / "results/stats/d5/session_scores.csv")
    out = {}
    for fs in ("rrr_1", "rrr_60", "pca", "random"):
        g = ss[(ss.feature_set == fs) & (ss.variable == "prior")]
        out[fs] = {"n": int(len(g)), "raw_r2_median": float(g.score.median()),
                   "raw_r2_negative": int((g.score < 0).sum()), "raw_r2_min": float(g.score.min()),
                   "null_percentile_median": float(g.percentile.median()),
                   "sessions_p_lt_0.05": int((g.p < 0.05).sum()), "corrected_median": float(g.corrected.median())}
    a16 = pd.read_csv(ROOT / "results/a16/sessions_d5.csv")
    out["fullpop_same_decoder"] = {"raw_r2_median": float(a16.ridge_full_raw.median()),
                                   "raw_r2_negative": int((a16.ridge_full_raw < 0).sum()),
                                   "corrected_median": float(a16.ridge_full_corr.median()),
                                   "corrected_max": float(a16.ridge_full_corr.max()),
                                   "eid_max": str(a16.loc[a16.ridge_full_corr.idxmax(), "eid"])[:8],
                                   "raw_at_max": float(a16.loc[a16.ridge_full_corr.idxmax(), "ridge_full_raw"])}
    a16["subject"] = a16.eid.map(SUBJ)
    m = a16.groupby("subject").ridge_full_corr.mean()
    m2 = a16[a16.ridge_full_corr < a16.ridge_full_corr.max()].groupby("subject").ridge_full_corr.mean()
    out["fullpop_same_decoder"].update({"mouse_mean": float(m.mean()), "mouse_mean_without_max_session": float(m2.mean())})
    g = pd.DataFrame([json.loads((ROOT / "results" / "gate" / f"{e}.json").read_text()) for e in EIDS])
    out["gate_lasso"] = {"raw_r2_median": float(g.r2.median()), "raw_r2_negative": int((g.r2 < 0).sum()),
                         "null_percentile_median": float(g.percentile.median())}
    pr = pd.read_csv(ROOT / "results/stats/d5/primary.csv")
    p2 = pr[pr.test.str.startswith("P2")].iloc[0]
    out["P2"] = {"mean": float(p2["mean"]), "median": float(p2["median"])}
    return out


def check_offset():
    """Zero-share offset of the like-for-like 30 s comparison (scripts/92): observed minus the mean, and minus the
    median, of each session's three unplanted plants; the 1% comparison with the median of three."""
    b = pd.read_csv(ROOT / "results/restructure_2026-12-07/bound_observed.csv").set_index("eid")
    c = pd.read_csv(ROOT / "results_sim/a41/plant_cells.csv")
    out = {}
    for share in (0.0, 0.005, 0.01):
        g = c[c.share == share]
        for agg in ("mean", "median"):
            pl = g.groupby("eid").rrr_30s_corrected.agg(agg)
            d = (b.obs_30s - pl).dropna()
            m = d.groupby(b.subject).mean()
            out[f"share{share}_{agg}"] = {"mouse_median_diff": float(m.median()), "mice_negative": int((m < 0).sum()),
                                          "p_less": float(stats.wilcoxon(m, alternative="less").pvalue)}
    z = c[c.share == 0]
    out["planted_share0_corrected"] = {"median": float(z.rrr_30s_corrected.median()),
                                       "mean": float(z.rrr_30s_corrected.mean())}
    out["observed_30s_corrected"] = {"median": float(b.obs_30s.median()), "mean": float(b.obs_30s.mean())}
    return out


def check_gate_alpha():
    """Rejection rates of the A21 simulation gate's H1 test (selected decoder D1, CCA after nuisance removal) for every
    condition at one common alpha, recomputed with scripts/33's rejection_rate from the saved simulated slopes
    (results_a21_sim/sim_slopes.parquet). The saved gate_rates.csv reports prior conditions at 0.05/3 (power) and
    no-prior conditions at 0.05 (false-positive rate)."""
    import importlib.util as iu
    sp = iu.spec_from_file_location("g33", ROOT / "scripts" / "33_sim_gate_A21.py")
    g = iu.module_from_spec(sp)
    sp.loader.exec_module(g)
    cs = g.corrected_slopes(pd.read_parquet(ROOT / "results_a21_sim" / "sim_slopes.parquet"))
    out = {}
    for cell in ("nodrift", "perunit_x1", "lowrank_x1", "null", "mem1_strong", "mem6"):
        x = cs[(cs.cell == cell) & (cs.target == "prior") & (cs.metric == "D1")]["cca_nr"].to_numpy()
        r = {}
        for lab, a in (("0.0167", 0.05 / 3), ("0.05", 0.05)):
            r[lab] = float(g.rejection_rate(x, 74, a, np.random.default_rng(2121)))
        out[cell] = r
    return out


def check_pool_overlap():
    """Overlap of stimulus sequences between the registered sample and the confirmatory pool (first 400 sides hashed,
    as SEQ)."""
    reg = set(SEQ.values)
    seqs = {}
    for f in sorted((ROOT / "data_pool" / "interim").glob("*.npz")):
        z = np.load(f, allow_pickle=True)
        if "side" not in z.files:
            continue
        seqs[f.stem[:36]] = hashlib.sha1(np.asarray(z["side"], np.int8)[:400].tobytes()).hexdigest()[:10]
    ps = pd.Series(seqs)
    shared = ps[ps.isin(reg)]
    return {"pool_sessions": int(len(ps)), "pool_sequences": int(ps.nunique()),
            "registered_sequences_in_pool": int(len(reg & set(ps.values))), "registered_sequences": len(reg),
            "pool_sessions_on_registered_sequences": int(len(shared)),
            "per_registered_sequence": {k: int(v) for k, v in shared.value_counts().items()}}


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    which = sys.argv[1:] or ["gatelev", "reglev", "intervals", "gatecal"]
    path = OUT / "summary.json"
    res = json.loads(path.read_text()) if path.exists() else {}
    for w in which:
        res[w] = {"gatecal": check_gatecal, "gatelev": check_gatelev, "reglev": check_reglev,
                  "intervals": check_intervals, "extras": check_extras,
                  "gatecal_spread": check_gatecal_spread, "paired_ed50": check_paired_ed50,
                  "rawr2": check_rawr2, "offset": check_offset,
                  "gate_alpha": check_gate_alpha,
                  "pool_overlap": check_pool_overlap}[w]()
        path.write_text(json.dumps(res, indent=1, default=float))
        print(w, json.dumps(res[w], indent=1, default=float), flush=True)
