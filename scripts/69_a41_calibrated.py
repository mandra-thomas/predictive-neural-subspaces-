"""A41 (METHODS_STUDY.md): empirically calibrated simulations. Is the registered P2 null (no prior in the 30 s
subspace) quantitatively what a planted latent of the prior's strength would show, under the recordings' own
nuisance structure?

--part params   descriptive parameters of the 16 original MOs sessions (data/interim, results/subspaces d5 fits):
                units, bins, trials; 30 s-window slow share; the slow mode's variance share, autocorrelation (0.5 s to
                10 min), e-folding time and spectral slope; residual variance; effective sample sizes; the prior's
                and the 4-trial stimulus memory's pseudo-corrected variance share V (the budget function of
                scripts/57, budget_parts vshare, 40 pseudo priors; reported as V / p, a share of the total z-scored
                variance) and autocorrelation; wheel speed's in-sample R^2 on the top 5 principal components.
                Writes results_sim/a41/params.csv and params_summary.json.
--part plant    planting in real activity: a pseudo-session Bayes-optimal prior is added along a random unit loading
                to the square-root counts (continuous bins, mapped by trial as in budget_parts, and pre-stimulus
                windows), with planted share 0.05% to 10% of the total sqrt-count variance (plus 0: calibration of
                the null), 3 plants per session (the same 3 plant latents and loadings at every share). The
                registered fit_session (d = 5) is run unchanged; the planted variable is decoded from the 30 s
                subspace, the 0.5 s subspace and PCA (and, as a privileged reference, the planted direction itself)
                with the registered ridge decoder on the pre-stimulus window,
                against 50 unplanted pseudo-priors. Per (session, plant, share): scores, null median and 95th
                percentile, the angle between the planted loading (z-scored coordinates) and each subspace, and the
                planted latent's V measured with the same budget function as the real prior's V.
                Writes results_sim/a41/plant/{eid}_r{rep}_s{share}.json (restartable).
--part synth    synthetic ranges (predsim-style linear-Gaussian simulation, parameters drawn log-uniformly within
                the part-1 session ranges; see the A41 amendment): planted prior-like block latent, RRR at the 30 s
                lag (d = 5), the same decoder and pseudo-prior null on a 1-bin pre-trial feature.
--part analyse  per-share summaries, the recovery strength, the pre-specified consistency rule.
Usage: python scripts/69_a41_calibrated.py --part {params,plant,synth,analyse} [--n-jobs 3] [--pilot]
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_v] = "1"

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.signal import welch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from pns import predsim as ps  # noqa: E402
from pns import predsim_ext as px  # noqa: E402
from pns.a22 import exp_memory  # noqa: E402
from pns.config import load_config, load_frozen, session_seed  # noqa: E402
from pns.decode import r2_cv  # noqa: E402
from pns.lagged import contiguous_folds  # noqa: E402
from pns.pipeline import _trial_targets, fit_session, window_S  # noqa: E402
from pns.prior import bayes_optimal_prior, pseudo_sides  # noqa: E402
from pns.runner import load_npz  # noqa: E402
from pns.slowmode import bin_centres, slow_direction, window_edges, window_means  # noqa: E402
from pns.transform import ZScore, sqrt_counts  # noqa: E402

OUT = ROOT / "results_sim" / "a41"
LAG = 60
SHARES = (0.0005, 0.001, 0.002, 0.005, 0.01, 0.02, 0.05, 0.1)
N_PLANT, N_NULL, N_NULL_V = 3, 50, 40
ACF_LAGS = (1, 2, 4, 10, 20, 60, 120, 240, 600, 1200)
REAL_V_SPEC = 0.0021                       # RESULTS.md "Variance budget": median 0.21%
FEATS = {"rrr_30s": f"Vin_full_{LAG}", "rrr_0.5s": "Vin_full_1", "pca": "V_pca"}


def log(msg, sfx=""):
    line = f"{time.strftime('%Y-%m-%d %H:%M:%S')} {msg}"
    print(line, flush=True)
    with open(OUT / f"log{sfx}.txt", "a") as f:
        f.write(line + "\n")


def eids(cfg):
    return [s["eid"] for s in load_frozen(cfg)["sessions"]]


def load_pre(eid):
    return load_npz(ROOT / "data" / "interim" / f"{eid}.npz")


def acf_valid(x, valid, lags):
    out = []
    for L in lags:
        a, b = x[:-L], x[L:]
        m = valid[:-L] & valid[L:] & np.isfinite(a) & np.isfinite(b)
        out.append(float(np.corrcoef(a[m], b[m])[0, 1]) if m.sum() > 10 else np.nan)
    return np.array(out)


# ---------------------------------------------------------------- part 1
def session_params(eid, cfg):
    pre = load_pre(eid)
    fz = np.load(ROOT / "results" / "subspaces" / f"{eid}_d5.npz")
    fits = {k: fz[k] for k in fz.files}
    meta = json.loads((ROOT / "results" / "subspaces" / f"{eid}_d5.json").read_text())
    S = sqrt_counts(pre["counts"])
    valid = np.asarray(pre["valid"], bool)
    T, p = S.shape
    Z = (S - fits["z_mu"]) / fits["z_sd"]
    tot = float(np.sum(np.var(Z[valid], 0)))
    ew = window_edges(pre)
    Zw = window_means(bin_centres(pre), Z, valid, ew)
    okw = np.all(np.isfinite(Zw), 1)
    slow30_share = float(np.sum(np.var(Zw[okw], 0)) / tot)
    v = slow_direction(fits, LAG)
    s = Z @ v
    sv = s[valid]
    slow_mode_share = float(np.var(sv) / tot)
    acf = acf_valid(s, valid, ACF_LAGS)
    full_acf = acf_valid(s, valid, range(1, 2401, 1))
    efold = float(np.argmax(full_acf < np.exp(-1)) + 1) if np.any(full_acf < np.exp(-1)) else np.inf
    sf = np.where(valid, s - sv.mean(), 0.0)
    f, Pxx = welch(sf, fs=2.0, nperseg=min(2400, T))
    band = (f >= 1 / 600) & (f <= 0.1)
    slope = float(np.polyfit(np.log10(f[band]), np.log10(Pxx[band]), 1)[0])
    rng = np.random.default_rng(session_seed(eid, 0, "a41_params"))
    n_tr = len(pre["side"])
    sides_null = np.stack([pseudo_sides(n_tr, rng)[1] for _ in range(N_NULL_V)])
    prior_null = bayes_optimal_prior(sides_null)
    side = np.asarray(pre["side"], float)
    V_prior = px.vshare_on(S, pre["prior"], pre, prior_null)
    V_stim4 = px.vshare_on(S, exp_memory(side, 4), pre, exp_memory(sides_null, 4))
    pb = px.bins_from_trials(pre, pre["prior"])
    prior_acf = acf_valid(pb, valid, ACF_LAGS)
    rho1_slow, rho1_prior = acf[0], prior_acf[0]
    ws = np.asarray(pre["wheel_speed"], float)
    okw2 = valid & np.isfinite(ws)
    F = np.c_[np.ones(okw2.sum()), Z[okw2] @ fits["V_pca"]]
    beta = np.linalg.lstsq(F, ws[okw2], rcond=None)[0]
    res = ws[okw2] - F @ beta
    wheel_r2 = float(1 - res @ res / np.sum((ws[okw2] - ws[okw2].mean()) ** 2))
    row = {"eid": eid, "p": p, "T_bins": T, "n_valid_bins": int(valid.sum()), "n_trials": n_tr,
           "n_trials_masked": int(np.sum(pre["mask"])), "alpha": float(meta["alpha"]),
           "bins_per_trial": float(valid.sum() / n_tr), "slow30_share": slow30_share,
           "slow_mode_share": slow_mode_share, "residual_share": 1 - slow30_share,
           "slow_mode_efold_bins": efold, "slow_mode_spectral_slope": slope,
           "neff_slow_mode": float(valid.sum() * (1 - rho1_slow ** 2) / (1 + rho1_slow ** 2)),
           "neff_prior_bins": float(valid.sum() * (1 - rho1_prior ** 2) / (1 + rho1_prior ** 2)),
           "V_prior": V_prior, "V_prior_share": V_prior / p, "V_stim4": V_stim4, "V_stim4_share": V_stim4 / p,
           "prior_acf_lag60": float(prior_acf[ACF_LAGS.index(60)]), "wheel_r2_top5pc": wheel_r2}
    row.update({f"slow_acf_{L}": a for L, a in zip(ACF_LAGS, acf)})
    row.update({f"prior_acf_{L}": a for L, a in zip(ACF_LAGS, prior_acf)})
    return row


def part_params(cfg, n_jobs):
    from joblib import Parallel, delayed
    rows = Parallel(n_jobs=n_jobs)(delayed(session_params)(e, cfg) for e in eids(cfg))
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "params.csv", index=False)
    num = df.drop(columns=["eid"])
    summ = {c: {"min": float(num[c].min()), "q25": float(num[c].quantile(0.25)), "median": float(num[c].median()),
                "q75": float(num[c].quantile(0.75)), "max": float(num[c].max())} for c in num.columns}
    (OUT / "params_summary.json").write_text(json.dumps(summ, indent=1))
    log(f"params: {len(df)} sessions; median V_prior_share {df.V_prior_share.median():.5f}, "
        f"median slow30_share {df.slow30_share.median():.3f}")


# ---------------------------------------------------------------- part 2
def plant_inputs(eid, cfg):
    pre = load_pre(eid)
    n_tr = len(pre["side"])
    rng_n = np.random.default_rng(session_seed(eid, 0, "a41_null"))
    y_null = bayes_optimal_prior(np.stack([pseudo_sides(n_tr, rng_n)[1] for _ in range(N_NULL)]))
    plants = []
    for r in range(N_PLANT):
        rng = np.random.default_rng(session_seed(eid, r, "a41_plant"))
        y = bayes_optimal_prior(pseudo_sides(n_tr, rng)[1])
        u = rng.standard_normal(pre["counts"].shape[1])
        plants.append((y, u / np.linalg.norm(u)))
    return pre, y_null, plants


def angle_to(V, u):
    Q = ps.orth_cols(V)
    c = min(1.0, float(np.linalg.norm(Q.T @ u)))
    return float(np.degrees(np.arccos(c)))


def fit_session_fast(pre, cfg, d, rng=None):
    """The outputs of pns.pipeline.fit_session that part 2 uses (alpha, z-scoring, Vin_full per lag, V_pca),
    computed by the same code path without the parts that cannot affect them: alpha is selected from the RRR CV
    curves only (the RRR curve does not depend on the other methods or on rng), and the split-half fits, geometry,
    estimator table, random subspace and random floor are skipped. Verified identical to fit_session
    (scripts/69 --part verify_fast). Used from 2026-12-06 ~05:55 for the remaining planting fits (compute)."""
    from pns.pipeline import check_lags, session_S
    from pns.rrr import cv_lagged, fit_rrr, pca_basis
    S = session_S(pre)
    valid = np.asarray(pre["valid"], dtype=bool)
    T, p = S.shape
    lags = list(cfg["lags_bins"])
    alphas = cfg["model"]["alphas"]
    nf, emb = cfg["cv"]["n_folds"], cfg["cv"]["embargo_bins"]
    alpha_lags = [int(x) for x in cfg["model"].get("alpha_lags", lags)]
    check_lags(T, lags, valid, nf, emb, cfg["cv"]["half_gap_bins"])
    cv = {lag: cv_lagged(S, lag, d, alphas, nf, emb, valid, methods=("rrr",))["rrr"] for lag in alpha_lags}
    a_idx = int(np.argmax(np.stack([cv[lag] for lag in alpha_lags]).mean(0)))
    alpha = float(alphas[a_idx])
    zs = ZScore.fit(S[valid])
    Z = zs.transform(S)
    fits = {"z_mu": zs.mu, "z_sd": zs.sd, "alpha": alpha, "lags": np.array(lags), "d": d}
    for lag in lags:
        f, _ = fit_rrr(S, lag, d, alpha, valid, zscore=zs)
        fits[f"Vin_full_{lag}"], fits[f"Vout_full_{lag}"] = f.Vin, f.Vout
    fits["V_pca"] = pca_basis(Z[valid], d)
    return fits, None, None, {"alpha": alpha, "fast": True}


FAST = os.environ.get("A41_FAST", "0") == "1"


def run_plant(eid, cfg, share, reps, pilot=False):
    d_out = OUT / ("plant_pilot" if pilot else "plant")
    todo = [r for r in reps if not (d_out / f"{eid}_r{r}_s{share}.json").exists()]
    if not todo:
        return
    pre, y_null, plants = plant_inputs(eid, cfg)
    S0 = sqrt_counts(pre["counts"])
    W0 = sqrt_counts(pre["win_pre_stim"])
    valid = np.asarray(pre["valid"], bool)
    p = S0.shape[1]
    tot = float(np.sum(np.var(S0[valid], 0)))
    _, tr, _ = _trial_targets(pre, cfg)["prior"]
    folds = contiguous_folds(len(tr), cfg["cv"]["n_folds"])
    fit_cache = None
    for r in todo:
        y, u = plants[r]
        yb = px.bins_from_trials(pre, y)
        mu = yb[valid].mean()
        a = np.sqrt(share * tot / np.var(yb[valid])) if share > 0 else 0.0
        pre2 = dict(pre)
        pre2["S_resid"] = S0 + a * np.outer(yb - mu, u)
        pre2["Swin_resid_pre_stim"] = W0 + a * np.outer(y - mu, u)
        if share > 0 or fit_cache is None:
            t0 = time.time()
            fitter = fit_session_fast if FAST else fit_session
            fits, _, _, meta = fitter(pre2, cfg, 5, np.random.default_rng(session_seed(eid, cfg["seed"], "a41_fit")))
            fit_s = time.time() - t0
            if share == 0:
                fit_cache = (fits, meta, fit_s)
        else:
            fits, meta, fit_s = fit_cache
        Wz = ZScore(fits["z_mu"], fits["z_sd"]).transform(window_S(pre2, "pre_stim"))[tr]
        uz = u / fits["z_sd"]
        uz /= np.linalg.norm(uz)
        rec = {"eid": eid, "rep": r, "share": share, "p": p, "alpha": float(meta["alpha"]), "amp": float(a),
               "fast_fit": bool(meta.get("fast", False)),
               "fit_seconds": fit_s, "n_trials_decoded": int(len(tr)),
               "V_planted": px.vshare_on(pre2["S_resid"], y, pre, y_null[:N_NULL_V]),
               "V_planted_raw": px.vshare_on(pre2["S_resid"], y, pre),
               "V_real_prior_after_plant": px.vshare_on(pre2["S_resid"], pre["prior"], pre, y_null[:N_NULL_V])}
        rec["V_planted_share"] = rec["V_planted"] / p
        bases = {nm: fits[key] for nm, key in FEATS.items()}
        bases["oracle_dir"] = uz[:, None]              # privileged reference: the planted direction itself
        for nm, V in bases.items():
            F = Wz @ V
            sc = r2_cv(F, np.column_stack([y[tr], y_null[:, tr].T]), folds, cfg["decode"]["ridge_alpha"])
            rec.update({f"{nm}_real": float(sc[0]), f"{nm}_null_median": float(np.median(sc[1:])),
                        f"{nm}_null_p95": float(np.quantile(sc[1:], 0.95)),
                        f"{nm}_exceeds": bool(sc[0] > np.quantile(sc[1:], 0.95)),
                        f"{nm}_corrected": float(sc[0] - np.median(sc[1:])),
                        f"{nm}_angle_deg": angle_to(V, uz)})
        d_out.mkdir(parents=True, exist_ok=True)
        (d_out / f"{eid}_r{r}_s{share}.json").write_text(json.dumps(rec))


def part_plant(cfg, n_jobs, pilot):
    from joblib import Parallel, delayed
    ee = eids(cfg)
    shares = (0.0,) + SHARES
    if pilot:
        ee, shares = ee[:2], (0.0, 0.01, 0.1)
    tasks = [(e, s) for s in shares for e in ee]           # low shares first? no: every session at each share
    sfx = "_pilot" if pilot else ""
    log(f"plant start: {len(ee)} sessions x {len(shares)} shares x {N_PLANT} plants", sfx)
    Parallel(n_jobs=n_jobs, verbose=5)(delayed(run_plant)(e, cfg, s, range(N_PLANT), pilot) for e, s in tasks)
    log("plant done", sfx)


def verify_fast(cfg):
    """fit_session_fast against fit_session on a planted session (smallest session, share 2%, plant 0)."""
    prm = pd.read_csv(OUT / "params.csv")
    eid = prm.sort_values("p").eid.iloc[0]
    pre, _, plants = plant_inputs(eid, cfg)
    y, u = plants[0]
    S0, W0 = sqrt_counts(pre["counts"]), sqrt_counts(pre["win_pre_stim"])
    valid = np.asarray(pre["valid"], bool)
    yb = px.bins_from_trials(pre, y)
    mu = yb[valid].mean()
    a = np.sqrt(0.02 * float(np.sum(np.var(S0[valid], 0))) / np.var(yb[valid]))
    pre2 = dict(pre)
    pre2["S_resid"] = S0 + a * np.outer(yb - mu, u)
    pre2["Swin_resid_pre_stim"] = W0 + a * np.outer(y - mu, u)
    rng = lambda: np.random.default_rng(session_seed(eid, cfg["seed"], "a41_fit"))
    f1, _, _, m1 = fit_session(pre2, cfg, 5, rng())
    f2, _, _, m2 = fit_session_fast(pre2, cfg, 5, rng())
    out = {"eid": eid, "alpha": [m1["alpha"], m2["alpha"]]}
    for k in ["z_mu", "z_sd", "V_pca"] + [f"Vin_full_{L}" for L in cfg["lags_bins"]]:
        out[k] = float(np.max(np.abs(np.asarray(f1[k]) - np.asarray(f2[k]))))
    (OUT / "verify_fast.json").write_text(json.dumps(out, indent=1))
    print(out)


# ---------------------------------------------------------------- part 3 (synthetic)
SYN_SEEDS = range(20)


def synth_params(rng, prm):
    def lu(col):
        lo, hi = prm[col].min(), prm[col].max()
        return float(np.exp(rng.uniform(np.log(lo), np.log(hi))))
    return {"p": int(round(lu("p"))), "T": int(round(lu("n_valid_bins"))), "slow_share": lu("slow30_share"),
            "tau_slow": lu("slow_tau_bins"), "bins_per_trial": lu("bins_per_trial"), "alpha": lu("alpha")}


def run_synth(seed, prm, cfg, mixture, pilot=False):
    d_out = OUT / ("synth_pilot" if pilot else "synth")
    f = d_out / f"seed{seed}_{'mix' if mixture else 'ar1'}.json"
    if f.exists():
        return
    rng = np.random.default_rng([4141, seed, int(mixture)])
    sp = synth_params(rng, prm)
    p, T, bpt = sp["p"], sp["T"], sp["bins_per_trial"]
    n_tr = int(T // bpt)
    tstart = np.round(np.arange(n_tr) * bpt).astype(int)
    trial_of_bin = np.minimum(np.searchsorted(tstart, np.arange(T), side="right") - 1 + 1, n_tr - 1)
    # bin b belongs to the next trial start at or after it (budget_parts convention); prior constant per trial
    y_null = bayes_optimal_prior(np.stack([pseudo_sides(n_tr, rng)[1] for _ in range(N_NULL)]))
    y = bayes_optimal_prior(pseudo_sides(n_tr, rng)[1])
    L = ps.make_loadings(p, 3, rng, 0.0, "random")         # planted, slow AR(1), slow random walk loadings
    noise_var = 1.0 - sp["slow_share"]
    vs = sp["slow_share"] * p
    a = np.exp(-1.0 / sp["tau_slow"])
    if mixture:
        v_ar, v_rw = vs / 2, vs / 2
    else:
        v_ar, v_rw = vs, 0.0
    e = rng.standard_normal(T) * np.sqrt(v_ar * (1 - a ** 2))
    e[0] = rng.standard_normal() * np.sqrt(v_ar)
    from scipy.signal import lfilter
    d_ar = lfilter([1.0], [1.0, -a], e)
    d_rw = np.cumsum(rng.standard_normal(T)) * np.sqrt(px.rw_step_for_window_var(1.0, T) * v_rw) if v_rw else 0 * d_ar
    base = np.outer(d_ar, L[:, 1]) + np.outer(d_rw, L[:, 2]) + rng.standard_normal((T, p)) * np.sqrt(noise_var)
    yb = y[trial_of_bin]
    yb_c = yb - yb.mean()
    tot = float(np.sum(np.var(base, 0)))
    pre_bins = np.clip(tstart[1:] - 1, 0, T - 1)              # the bin just before each trial start (trials 1..)
    trials = np.arange(1, n_tr)
    folds = contiguous_folds(len(trials), cfg["cv"]["n_folds"])
    out = {"seed": seed, "mixture": mixture, **sp, "n_trials": n_tr, "rows": []}
    for share in (0.0,) + SHARES:
        amp = np.sqrt(share * tot / np.var(yb_c)) if share else 0.0
        X = base + amp * np.outer(yb_c, L[:, 0])
        Zs = (X - X.mean(0)) / X.std(0)
        mom = ps.empirical_moments([Zs], [LAG])
        W = ps.enc_rrr(mom, LAG, 5, sp["alpha"])
        Wp = ps.enc_pca(mom, 5)
        rec = {"share": share}
        for nm, V in (("rrr_30s", W), ("pca", Wp)):
            F = Zs[pre_bins] @ V
            sc = r2_cv(F, np.column_stack([y[trials], y_null[:, trials].T]), folds, cfg["decode"]["ridge_alpha"])
            rec.update({f"{nm}_real": float(sc[0]), f"{nm}_null_p95": float(np.quantile(sc[1:], 0.95)),
                        f"{nm}_null_median": float(np.median(sc[1:])),
                        f"{nm}_exceeds": bool(sc[0] > np.quantile(sc[1:], 0.95))})
            # population-style normalised recovery of the planted latent by the learned subspace (lag-0 moments)
            sd = X.std(0)
            Lz = np.c_[L[:, 0] * amp, L[:, 1], L[:, 2]] / sd[:, None]
            var_lat = np.array([np.var(yb_c), v_ar, max(np.var(d_rw), 1e-12)])
            C0 = (Lz * var_lat) @ Lz.T + np.diag(noise_var / sd ** 2)
            Cxs = Lz * var_lat
            if share:
                rec[f"{nm}_poprec"] = float(px.recovery_from(C0, Cxs, var_lat, V)[0])
        out["rows"].append(rec)
    d_out.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(out))


def part_synth(cfg, n_jobs, pilot):
    from joblib import Parallel, delayed
    prm = pd.read_csv(OUT / "params.csv")
    # slow-component time constant: AR(1) fit to the slow mode's autocorrelation between 30 s and 10 min (the
    # ratio removes the instantaneous drop from the fast part of the projection; e-folding is beyond 20 min in
    # 15 of 16 sessions). Decided after part 1, before any synthetic or planting result.
    prm["slow_tau_bins"] = -(1200 - 60) / np.log(prm.slow_acf_1200 / prm.slow_acf_60)
    seeds = [10_000, 10_001] if pilot else list(SYN_SEEDS)
    sfx = "_pilot" if pilot else ""
    log(f"synth start: {len(seeds)} seeds x 2 nuisance models", sfx)
    Parallel(n_jobs=n_jobs, verbose=5)(delayed(run_synth)(s, prm, cfg, m, pilot) for s in seeds for m in (False, True))
    log("synth done", sfx)


# ---------------------------------------------------------------- analyse
def summarise(df, feats, unit_cols):
    rows = []
    for s, g in df.groupby("share"):
        r = {"share": s, "n": len(g)}
        for nm in feats:
            ses = g.groupby(unit_cols)[f"{nm}_exceeds"].mean()
            r[f"{nm}_share_units_majority"] = float((ses > 0.5).mean())
            r[f"{nm}_share_all"] = float(g[f"{nm}_exceeds"].mean())
            r[f"{nm}_median_corrected"] = float((g[f"{nm}_real"] - g[f"{nm}_null_median"]).median())
            if f"{nm}_angle_deg" in g:
                r[f"{nm}_median_angle"] = float(g[f"{nm}_angle_deg"].median())
            if f"{nm}_poprec" in g:
                r[f"{nm}_median_poprec"] = float(g[f"{nm}_poprec"].median())
        if "V_planted_share" in g:
            r["median_V_planted_share"] = float(g.V_planted_share.median())
        rows.append(r)
    return pd.DataFrame(rows)


def recovery_strength(summ, col):
    pos = summ[(summ.share > 0) & (summ[col] >= 0.5)]
    return float(pos.share.min()) if len(pos) else np.inf


def part_analyse(cfg):
    out = {}
    prm = pd.read_csv(OUT / "params.csv")
    real_V = float(prm.V_prior_share.median())
    out["real_prior_V_share_median_recomputed"] = real_V
    out["real_prior_V_share_spec"] = REAL_V_SPEC
    files = sorted((OUT / "plant").glob("*.json"))
    if files:
        df = pd.DataFrame([json.loads(f.read_text()) for f in files])
        df.to_csv(OUT / "plant_cells.csv", index=False)
        summ = summarise(df, list(FEATS) + ["oracle_dir"], ["eid"])
        summ.to_csv(OUT / "plant_summary.csv", index=False)
        rs = recovery_strength(summ, "rrr_30s_share_units_majority")
        rs_all = recovery_strength(summ, "rrr_30s_share_all")
        vrow = summ[summ.share == rs]
        rs_V = float(vrow.median_V_planted_share.iloc[0]) if len(vrow) else np.inf
        out["plant"] = {"n_cells": int(len(df)), "n_sessions": int(df.eid.nunique()),
                        "recovery_strength_planted_share": rs,
                        "recovery_strength_planted_share_all_plants": rs_all,
                        "recovery_strength_in_budget_V_share": rs_V,
                        "consistency_primary (budget V units; real median V recomputed)":
                            "consistent" if real_V < rs_V else "inconsistent",
                        "consistency_spec_value (0.21% vs budget V units)":
                            "consistent" if REAL_V_SPEC < rs_V else "inconsistent",
                        "consistency_planted_share_units (0.21% vs planted share)":
                            "consistent" if REAL_V_SPEC < rs else "inconsistent",
                        "null_calibration_exceed_rate_share0": float(df[df.share == 0].rrr_30s_exceeds.mean())
                        if (df.share == 0).any() else None,
                        "summary": summ.to_dict(orient="records")}
    files = sorted((OUT / "synth").glob("*.json"))
    if files:
        rows = []
        for f in files:
            d = json.loads(f.read_text())
            for r in d["rows"]:
                rows.append({k: v for k, v in d.items() if k != "rows"} | r)
        sy = pd.DataFrame(rows)
        sy.to_csv(OUT / "synth_cells.csv", index=False)
        out["synth"] = {}
        for mix, g in sy.groupby("mixture"):
            summ = summarise(g, ["rrr_30s", "pca"], ["seed"])
            summ.to_csv(OUT / f"synth_summary_{'mix' if mix else 'ar1'}.csv", index=False)
            out["synth"]["mixture" if mix else "ar1"] = {
                "recovery_strength": recovery_strength(summ, "rrr_30s_share_units_majority"),
                "summary": summ.to_dict(orient="records")}
    (OUT / "summary.json").write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps({k: (v if k not in ("plant", "synth") else {kk: vv for kk, vv in v.items() if kk != "summary"})
                      for k, v in out.items()}, indent=1, default=float))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", required=True, choices=["params", "plant", "synth", "analyse", "verify_fast"])
    ap.add_argument("--n-jobs", type=int, default=3)
    ap.add_argument("--pilot", action="store_true")
    args = ap.parse_args()
    cfg = load_config()
    OUT.mkdir(parents=True, exist_ok=True)
    git = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip()
    conf = OUT / "config.json"
    c = json.loads(conf.read_text()) if conf.exists() else {}
    c[args.part + ("_pilot" if args.pilot else "")] = {"git": git, "started": time.strftime("%Y-%m-%d %H:%M:%S"),
                                                       "shares": SHARES, "n_plant": N_PLANT, "n_null": N_NULL,
                                                       "n_null_V": N_NULL_V, "lag_bins": LAG, "d": 5,
                                                       "acf_lags_bins": ACF_LAGS}
    conf.write_text(json.dumps(c, indent=1))
    if args.part == "params":
        part_params(cfg, args.n_jobs)
    elif args.part == "plant":
        part_plant(cfg, args.n_jobs, args.pilot)
    elif args.part == "synth":
        part_synth(cfg, args.n_jobs, args.pilot)
    elif args.part == "verify_fast":
        verify_fast(cfg)
    else:
        part_analyse(cfg)


if __name__ == "__main__":
    main()
