"""Follow-ups A30, A31, A34 and A35 (exploratory; AMENDMENTS.md, "Follow-ups A30 to A35 and A29 stage 2").

A30  pose covariates from a DeepLabCut table, and J0 with a nuisance set that includes squares (pose_covariates,
     j0_versions).
A31  session swap against many donors with the centred score (swap_many).
A34  slow-state gate for nonstationary (ramp, step) and lapse-acting states (gate_pair_ext).
A35  two-latent simulation: which latent does a rank-1 predictive subspace recover (phase_cell, predicted_winner).

No function here reads files.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.signal import lfilter
from scipy.stats import norm

from .a21 import _detrend_fold
from .a22 import HIST_MIN, _psych_design, _zclip, exp_memory, features, fit_behaviour, task_targets
from .a23 import _take, candidate_table, neural_ll
from .j0fast import folds_for, j0, rank, select, selected_latents
from .movement import ITI, MAX_LEN_MISMATCH, PRE, _frame_window_mean
from .prior import bayes_optimal_prior
from .slowstate import N_PSEUDO, _z, analysed_trials, ar1, designs, signed_error_var, simulate
from .transform import sqrt_counts


def centred(real: float, donors) -> float:
    """(donors below real - donors above real) / (2 n): mean 0 under exchangeability, whatever n."""
    d = np.asarray(donors, float)
    return float((np.sum(d < real) - np.sum(d > real)) / (2 * len(d)))


# ============================================================================ A30 pose covariates
LIK = 0.9
POSE_SPEED = ("paw_l", "paw_r", "nose_tip")
POSE_POS = ("paw_l", "paw_r", "nose_tip")
LAG_COLS = ("me_pre", "pupil_pre", "lick_pre", "wvel_pre", "wspeed_pre", "paw_l_speed_pre", "paw_r_speed_pre",
            "nose_tip_speed_pre")
POSE_PRIMARY = ("paw_l_speed_pre", "paw_l_speed_iti", "paw_r_speed_pre", "paw_r_speed_iti", "nose_tip_speed_pre",
                "nose_tip_speed_iti")


def pose_covariates(stim_on: np.ndarray, t: np.ndarray | None, dlc: pd.DataFrame | None) -> tuple[pd.DataFrame, dict]:
    """Per-trial pose covariates (NaN where missing) and an availability record. t: camera frame times."""
    s = np.asarray(stim_on, float)
    n = len(s)
    av = {"dlc": False}
    if t is None or dlc is None:
        return pd.DataFrame(index=np.arange(n)), av
    lt, ld = len(t), len(dlc)
    if abs(lt - ld) > MAX_LEN_MISMATCH * max(lt, ld):
        av["dlc_len_mismatch"] = (lt, ld)
        return pd.DataFrame(index=np.arange(n)), av
    k = min(lt, ld)
    t = np.asarray(t[:k], float)
    dlc = dlc.iloc[:k]
    av["dlc"] = True
    cov = {}

    def pt(name):
        x = dlc[f"{name}_x"].to_numpy(float).copy()
        y = dlc[f"{name}_y"].to_numpy(float).copy()
        bad = dlc[f"{name}_likelihood"].to_numpy(float) < LIK
        x[bad], y[bad] = np.nan, np.nan
        return x, y

    dt = np.r_[np.nan, np.diff(t)]
    dt = np.where(dt > 0, dt, np.nan)
    for name in POSE_SPEED:
        x, y = pt(name)
        sp = np.r_[np.nan, np.hypot(np.diff(x), np.diff(y))] / dt
        for w, (a, b) in (("pre", PRE), ("iti", ITI)):
            cov[f"{name}_speed_{w}"] = _frame_window_mean(t, sp, s + a, s + b)
    tongue = ((dlc["tongue_end_l_likelihood"].to_numpy(float) >= LIK)
              | (dlc["tongue_end_r_likelihood"].to_numpy(float) >= LIK)).astype(float)
    for w, (a, b) in (("pre", PRE), ("iti", ITI)):
        cov[f"tongue_{w}"] = _frame_window_mean(t, tongue, s + a, s + b)
    for name in POSE_POS:
        x, y = pt(name)
        cov[f"{name}_x_pre"] = _frame_window_mean(t, x, s + PRE[0], s + PRE[1])
        cov[f"{name}_y_pre"] = _frame_window_mean(t, y, s + PRE[0], s + PRE[1])
    return pd.DataFrame({c: np.asarray(v, float) for c, v in cov.items()}, index=np.arange(n)), av


def add_lags(df: pd.DataFrame) -> pd.DataFrame:
    """Previous trial's value of each LAG_COLS column present (named prev_*)."""
    out = df.copy()
    for c in LAG_COLS:
        if c in df:
            out[f"prev_{c}"] = np.r_[np.nan, df[c].to_numpy(float)[:-1]]
    return out


def j0_nuisance(F, Z, colmap, C, X, folds, square: bool = False):
    """As pns.movement.j0_perfold, with the option to add the squares of the fold-standardised covariates."""
    m, n, K = Z.shape
    Zf = np.ascontiguousarray(Z.transpose(1, 0, 2).reshape(n, m * K)).astype(float)
    te = np.zeros((len(folds), m * K))
    te0 = np.zeros(len(folds))
    for f, (a, b) in enumerate(folds):
        if X is None or X.shape[1] == 0:
            D = C
        else:
            mu, sd = X[a].mean(0), X[a].std(0)
            sd = np.where(sd > 1e-12, sd, 1.0)
            Xs = (X - mu) / sd
            D = np.column_stack([C, Xs] + ([Xs ** 2 - (Xs[a] ** 2).mean(0)] if square else []))
        _, te[f], _, te0[f] = neural_ll(_detrend_fold(F, D, a), _detrend_fold(Zf, D, a), a, b)
    te = te.reshape(len(folds), m, K)
    n_test = int(sum(len(b) for _, b in folds))
    return (_take(te, np.repeat(colmap[:, None], m, axis=1)) - te0[:, None]).sum(0) / n_test


def j0_versions(pre: dict, cov: pd.DataFrame, versions: dict, rng: np.random.Generator, min_frac: float = 0.9,
                min_trials: int = 200) -> dict:
    """J0 against A23's pseudo-sessions (pass the A23 seed) for each version name -> (columns, square), on identical
    trials. A column is used only if finite on at least min_frac of the A23 trials; the used columns are recorded."""
    cand = candidate_table()
    side, contrast = np.asarray(pre["side"], float), np.asarray(pre["contrast"], float)
    prior, choice = np.asarray(pre["prior"], float), np.asarray(pre["choice"], float)
    T = task_targets(pre, rng, N_PSEUDO)
    tr0 = T["tr"]
    usable = {c for c in cov.columns if np.isfinite(cov[c].to_numpy(float)[tr0]).mean() >= min_frac}
    vers = {v: ([c for c in cols if c in usable], sq) for v, (cols, sq) in versions.items()}
    allc = sorted({c for cols, _ in vers.values() for c in cols})
    ok = np.isfinite(cov[allc].to_numpy(float)[tr0]).all(1) if allc else np.ones(len(tr0), bool)
    tr = tr0[ok]
    out = {"n_trials_a23": int(len(tr0)), "n_trials": int(len(tr)), "usable": sorted(usable),
           "dropped": sorted(set(cov.columns) - usable)}
    if len(tr) < min_trials:
        return {**out, "skipped": True}
    folds = folds_for(len(tr))
    prior_all = np.vstack([prior, bayes_optimal_prior(T["side_all"][1:])])
    sel = select(side, contrast, choice, prior, tr, folds, cand)
    Z, cm = selected_latents(T["side_all"], T["choice_all"], prior_all, tr, sel, cand=cand)
    F = features(pre, tr)[tr]
    C = designs(pre, tr, (20.0,))[20.0]
    for v, (cols, sq) in vers.items():
        X = cov[cols].to_numpy(float)[tr] if cols else None
        j = j0_nuisance(F, Z, cm, C, X, folds, square=sq)
        out[f"{v}_n_cov"] = len(cols) * (2 if sq else 1)
        out[f"{v}_real"] = float(j[0])
        out[f"{v}_rank_pseudo"] = rank(j[0], j[1:])
        out[f"{v}_corr_pseudo"] = float(j[0] - np.median(j[1:]))
    return out


# ============================================================================ A31 many-donor swap
def donor_table(trials: pd.DataFrame, subjects: pd.Series) -> dict:
    """eid -> {'subject', 'side', 'choice'} from the BWM aggregate trials table (all trials, in time order)."""
    from .prior import side_from_contrasts
    out = {}
    for eid, g in trials.groupby("eid", sort=False):
        g = g.sort_values("intervals_0")
        out[eid] = {"subject": subjects.get(eid), "side": side_from_contrasts(g.contrastLeft.to_numpy(float),
                                                                              g.contrastRight.to_numpy(float)),
                    "choice": g.choice.to_numpy(float)}
    return out


def swap_many(pre: dict, donors: list[tuple[str, dict]], cov: pd.DataFrame | None = None,
              cols: list[str] | None = None) -> dict:
    """Centred, rank and corrected swap scores of J0 for versions p20 (A23), p0 (no detrend) and, with cov, adj
    (A26 covariates, A26 identical-trial rule). Donor J0 and real J0 are computed on the common trials (A24)."""
    cand = candidate_table()
    side, contrast = np.asarray(pre["side"], float), np.asarray(pre["contrast"], float)
    prior, choice = np.asarray(pre["prior"], float), np.asarray(pre["choice"], float)
    n = len(side)
    mask = np.asarray(pre["mask"], bool)
    idx = np.arange(n)
    tr0 = idx[mask & np.isfinite(np.asarray(pre["win_pre_stim"], float)).all(1) & (idx >= HIST_MIN)]
    variants = [("p20", 20.0, None), ("p0", 0.0, None)]
    if cov is not None and cols:
        variants.append(("adj", 20.0, cov[cols].to_numpy(float)))
    out = {}
    for name, P, Xall in variants:
        tr = tr0 if Xall is None else tr0[np.isfinite(Xall[tr0]).all(1)]
        if len(tr) < 200:
            out[f"{name}_skipped"] = True
            continue
        folds = folds_for(len(tr))
        sel = select(side, contrast, choice, prior, tr, folds, cand)
        pairs, n_mismatch, n_short = [], 0, 0
        for dkey, d in donors:
            nb = len(d["side"])
            trd = tr[tr < nb]
            if len(trd) < 200:
                n_short += 1
                continue
            nn = int(trd[-1]) + 1
            if not np.array_equal(np.asarray(d["side"], float)[:nn], side[:nn]):
                n_mismatch += 1
                continue
            if len(trd) == len(tr):
                fd, seld = folds, sel
            else:
                fd = folds_for(len(trd))
                seld = select(side[:nn], contrast[:nn], choice[:nn], prior[:nn], trd, fd, cand)
            Zs, cms = selected_latents(np.tile(side[:nn], (2, 1)),
                                       np.vstack([choice[:nn], np.asarray(d["choice"], float)[:nn]]),
                                       np.tile(prior[:nn], (2, 1)), trd, seld, cand=cand)
            Fd = features(pre, trd)[trd]
            Dd = designs(pre, trd, (P,))[P]
            jv = (j0_nuisance(Fd, Zs, cms, Dd, Xall[trd], fd) if Xall is not None else j0([Fd], Zs, cms, Dd, fd)[0])
            pairs.append((jv[0], jv[1]))
        out.update({f"{name}_n_donors": len(pairs), f"{name}_n_mismatch": n_mismatch, f"{name}_n_short": n_short,
                    f"{name}_n_trials": int(len(tr))})
        if pairs:
            a = np.array(pairs)
            out[f"{name}_c_swap"] = float((np.sum(a[:, 1] < a[:, 0]) - np.sum(a[:, 1] > a[:, 0])) / (2 * len(a)))
            out[f"{name}_rank_swap"] = float(0.5 - (1 + np.sum(a[:, 1] >= a[:, 0])) / (1 + len(a)))
            out[f"{name}_corr_swap"] = float(np.median(a[:, 0] - a[:, 1]))
    return out


# ============================================================================ A34 gate extension
PERIODS_EXT = (0.0, 20.0, 5.0)
AMPS_EXT = (0.05, 0.1, 0.2)
BS_EXT = (0.5, 1.0)
LAMS = (0.2, 0.4)
N_DONORS_EXT = 20
STEP_WIDTH = 25.0


def state(kind: str, n: int, rng) -> np.ndarray:
    """Standardised state: 'ramp' (linear), 'step' (tanh at a uniform trial in the middle half), 'ar' (AR(1), 100)."""
    if kind == "ramp":
        return _z(np.arange(n, dtype=float))
    if kind == "step":
        t0 = rng.integers(n // 4, 3 * n // 4)
        return _z(np.tanh((np.arange(n) - t0) / STEP_WIDTH))
    return ar1(n, 100, rng)


def simulate_lapse(beh: dict, side, contrast, p_lapse, rng) -> np.ndarray:
    """pns.slowstate.simulate with a per-trial lapse probability (m, n): with that probability the choice is a fair
    coin; the choice-history memory is updated with the choice actually made."""
    side = np.atleast_2d(side)
    m, n = side.shape
    signed = side * np.nan_to_num(np.asarray(contrast, float))[None]
    base = _psych_design(signed, beh["levels"]) @ beh["w_psych"] + beh["bias"]
    base = base + beh["w_s"] * exp_memory(side, beh["tau_s"])
    pl = np.broadcast_to(np.atleast_2d(p_lapse), (m, n))
    a = np.exp(-1.0 / beh["tau_a"])
    mem = np.zeros(m)
    out = np.empty((m, n))
    u, lap, coin = rng.random((m, n)), rng.random((m, n)), rng.random((m, n))
    for t in range(n):
        z = base[:, t] + beh["w_a"] * mem
        c = np.where(u[:, t] < 1.0 / (1.0 + np.exp(-z)), 1.0, -1.0)
        out[:, t] = np.where(lap[:, t] < pl[:, t], np.where(coin[:, t] < 0.5, 1.0, -1.0), c)
        mem = a * mem + (1 - a) * out[:, t]
    return out


def easy_error_var(choice, side, contrast, tr, tau=64):
    e = ((np.asarray(choice, float) != np.asarray(side, float))
         & (np.nan_to_num(np.asarray(contrast, float)) >= 0.5)).astype(float)
    return float(exp_memory(e, tau)[tr].var())


def _states_choices(kind, w, beh, side, contrast, n, m, rng):
    """m simulated choice rows and their states for one condition family."""
    shape = {"ramp_bias": "ramp", "step_bias": "step", "lapse_ar": "ar", "lapse_ramp": "ramp"}[kind]
    U = np.stack([state(shape, n, rng) for _ in range(m)])
    if kind.endswith("bias"):
        return simulate(beh, np.tile(side, (m, 1)), contrast, w * U, rng), U
    if kind == "lapse_ar":
        pl = w * norm.cdf(U)
    else:
        pl = np.tile(w * np.arange(n) / max(n - 1, 1), (m, 1))
    return simulate_lapse(beh, np.tile(side, (m, 1)), contrast, pl, rng), U


def gate_pair_ext(pre: dict, rng: np.random.Generator, periods=PERIODS_EXT) -> tuple[list[dict], dict]:
    cand = candidate_table()
    side = np.asarray(pre["side"], float)
    contrast = np.asarray(pre["contrast"], float)
    prior = np.asarray(pre["prior"], float)
    n = len(side)
    tr = analysed_trials(pre)
    folds = folds_for(len(tr))
    Ds = designs(pre, tr, periods)
    beh0 = fit_behaviour(pre)
    S = sqrt_counts(np.asarray(pre["win_pre_stim"], float))
    shift = int(rng.integers(100, max(n - 100, 101)))
    Sr = np.roll(S, shift, axis=0)
    bad = ~np.isfinite(Sr)
    if bad.any():
        Sr = np.where(bad, np.nanmean(np.where(np.isfinite(S), S, np.nan), axis=0)[None], Sr)
    Fr = _zclip(Sr, tr)[tr]
    p = Fr.shape[1]
    vdir = rng.standard_normal(p)
    vdir *= np.sqrt(p) / np.linalg.norm(vdir)
    meta = {"shift": shift, "n_trials": int(len(tr)), "p": int(p)}
    sim0 = simulate(beh0, np.tile(side, (20, 1)), contrast, np.zeros((20, n)), rng)
    v0 = np.mean([signed_error_var(c, side, tr) for c in sim0])
    e0 = np.mean([easy_error_var(c, side, contrast, tr) for c in sim0])
    meta["var_ratio_real"] = signed_error_var(pre["choice"], side, tr) / v0
    meta["easy_ratio_real"] = easy_error_var(pre["choice"], side, contrast, tr) / e0
    fams = [("null", 0.0)] + [(k, b) for k in ("ramp_bias", "step_bias") for b in BS_EXT] + \
           [(k, lam) for k in ("lapse_ar", "lapse_ramp") for lam in LAMS]
    rows = []
    for kind, w in fams:
        if kind == "null":
            ch = simulate(beh0, side[None], contrast, np.zeros((1, n)), rng)[0]
            u = None
            chd = simulate(beh0, np.tile(side, (N_DONORS_EXT, 1)), contrast, np.zeros((N_DONORS_EXT, n)), rng)
        else:
            chs, U = _states_choices(kind, w, beh0, side, contrast, n, 1 + N_DONORS_EXT, rng)
            ch, u, chd = chs[0], U[0], chs[1:]
            meta[f"var_ratio_{kind}_{w:g}"] = signed_error_var(ch, side, tr) / v0
            meta[f"easy_ratio_{kind}_{w:g}"] = easy_error_var(ch, side, contrast, tr) / e0
        T = task_targets(dict(pre, choice=ch), rng, N_PSEUDO)
        prior_all = np.vstack([prior, bayes_optimal_prior(T["side_all"][1:])])
        sel = select(side, contrast, ch, prior, tr, folds, cand)
        Z, cm = selected_latents(T["side_all"], T["choice_all"], prior_all, tr, sel, cand=cand)
        Zd, _ = selected_latents(np.tile(side, (N_DONORS_EXT, 1)), chd, np.tile(prior, (N_DONORS_EXT, 1)), tr, sel,
                                 cand=cand)
        Zall = np.concatenate([Z, Zd], 0)
        conds = [(0.0, Fr)] if u is None else [(a, Fr + a * _z(u[tr])[:, None] * vdir[None]) for a in AMPS_EXT]
        for P, D in Ds.items():
            res = j0([F for _, F in conds], Zall, cm, D, folds)
            for (a, _), jv in zip(conds, res):
                real, pseudo, don = jv[0], jv[1:N_PSEUDO + 1], jv[N_PSEUDO + 1:]
                rows.append({"condition": kind, "w": w, "a": a, "period": P, "real": float(real),
                             "rank_pseudo": rank(real, pseudo), "corr_pseudo": float(real - np.median(pseudo)),
                             "rank_swap": rank(real, don), "c_swap": centred(real, don)})
    return rows, meta


# ============================================================================ A35 two-latent simulation
def _ar1_fast(n, tau, rng):
    a = np.exp(-1.0 / tau)
    burn = int(5 * tau)
    e = rng.standard_normal(n + burn) * np.sqrt(1 - a * a)
    x = lfilter([1.0], [1.0, -a], e)[burn:]
    return (x - x.mean()) / x.std()


def _top_rrr(X0, X1, lam):
    p = X0.shape[1]
    C0, C01 = X0.T @ X0 / len(X0), X0.T @ X1 / len(X0)
    A = np.linalg.solve(C0 + lam * np.eye(p), C01)
    M = C01.T @ A
    w, V = np.linalg.eigh((M + M.T) / 2)
    return A @ V[:, -1]


def _top_cca(X0, X1, lam):
    p = X0.shape[1]
    C0, C1, C01 = X0.T @ X0 / len(X0), X1.T @ X1 / len(X1), X0.T @ X1 / len(X0)

    def isqrt(C):
        w, V = np.linalg.eigh(C + lam * np.eye(p))
        return V @ np.diag(w ** -0.5) @ V.T
    W0, W1 = isqrt(C0), isqrt(C1)
    U, _, _ = np.linalg.svd(W0 @ C01 @ W1)
    return W0 @ U[:, 0]


def _top_pca(X0):
    w, V = np.linalg.eigh(X0.T @ X0 / len(X0))
    return V[:, -1]


def predicted_eigs(var_z, var_d, tau_z, tau_d, h, var_d_eff=None):
    """Population eigenvalue each component contributes (orthogonal loadings, unit noise): rrr, cca, pca."""
    out = {}
    for name, (vz, vd) in {"rrr": (var_z, var_d), "cca": (var_z, var_d), "pca": (var_z, var_d),
                           "rrr_proxy": (var_z, var_d if var_d_eff is None else var_d_eff)}.items():
        rz, rd = np.exp(-h / tau_z), np.exp(-h / tau_d)
        if name.startswith("rrr"):
            ez, ed = (vz * rz) ** 2 / (vz + 1), (vd * rd) ** 2 / (vd + 1)
        elif name == "cca":
            ez, ed = vz * rz / (vz + 1), vd * rd / (vd + 1)
        else:
            ez, ed = vz, vd
        out[name] = (ez, ed)
    return out


def phase_cell(var_ratio, tau_z, tau_d, h, c, T, seed, p=60, var_d=2.0, lam_frac=1e-3) -> dict:
    """Recovery of z per method: the learned projection's population R^2 for z over the best single projection's
    (primary, rec_*), and the held-out corr^2 with z over the same ceiling (secondary, ho_*)."""
    rng = np.random.default_rng(seed)
    var_z = var_ratio * var_d
    a = rng.standard_normal(p)
    a /= np.linalg.norm(a)
    o = rng.standard_normal(p)
    o -= (o @ a) * a
    o /= np.linalg.norm(o)
    b = c * a + np.sqrt(1 - c * c) * o
    z, d = _ar1_fast(T, tau_z, rng), _ar1_fast(T, tau_d, rng)
    X = np.sqrt(var_z) * z[:, None] * a + np.sqrt(var_d) * d[:, None] * b + rng.standard_normal((T, p))
    proxy = d + rng.standard_normal(T)
    half = T // 2
    Xa, Xb = X[:half], X[half:]
    mu = Xa.mean(0)
    Xa, Xb = Xa - mu, Xb - mu
    lam = lam_frac * np.trace(Xa.T @ Xa / half) / p
    Sig = var_z * np.outer(a, a) + var_d * np.outer(b, b) + np.eye(p)
    r2max = float(var_z * a @ np.linalg.solve(Sig, a))
    pa = proxy[:half] - proxy[:half].mean()
    beta = Xa.T @ pa / (pa @ pa)
    Xa_p, Xb_p = Xa - np.outer(pa, beta), Xb - np.outer(proxy[half:] - proxy[:half].mean(), beta)
    W = {"rrr": _top_rrr(Xa[:-h], Xa[h:], lam), "cca": _top_cca(Xa[:-h], Xa[h:], lam), "pca": _top_pca(Xa),
         "rrr_proxy": _top_rrr(Xa_p[:-h], Xa_p[h:], lam)}
    # population covariance of the proxy-residualised activity (cov(X, proxy) = sqrt(var_d) b, var(proxy) = 2)
    cxp = np.sqrt(var_d) * b
    Sig_p = Sig - np.outer(cxp, beta) - np.outer(beta, cxp) + 2.0 * np.outer(beta, beta)
    out = {"r2max": r2max}
    for k, w in W.items():
        S_k = Sig_p if k == "rrr_proxy" else Sig
        out[f"rec_{k}"] = float(var_z * (w @ a) ** 2 / (w @ S_k @ w) / r2max)        # primary: population R^2
        s = (Xb_p if k == "rrr_proxy" else Xb) @ w
        r = np.corrcoef(s, z[half:])[0, 1]
        out[f"ho_{k}"] = float(r * r / r2max)                                          # secondary: held-out
    return out
