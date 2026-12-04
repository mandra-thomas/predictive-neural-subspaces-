"""A22 (post hoc relative to the registered study; prospectively documented before any pool outcome): which history
kernel does pre-stimulus population activity carry?

A21 showed that horizon selection cannot separate a block belief from a memory of recent stimuli. In this task the
Bayes-optimal block prior is itself close to a short memory of past stimulus sides (its correlation with an
exponential memory of time constant 4 trials is about 0.93; a linear combination of exponential memories with time
constants 1 to 64 trials explains about 90% of its variance). A22 therefore asks, with the full population and no
subspace selection, which function of the trial history the activity follows:

  ideal prior     Bayes-optimal P(left) given past stimulus sides (pns.prior)
  behaviour prior history term of a logistic choice model fitted to the mouse's own choices (exponential memories of
                  past sides and past choices, time constants chosen by cross-validated likelihood); task and
                  behaviour only, never neural data
  stim_tau        exponential memory of past stimulus sides, tau in TAUS trials
  act_tau         exponential memory of the mouse's past choices, tau in TAUS trials
  bayes_resid     ideal prior minus its least-squares fit on every stim_tau and act_tau (the Bayesian, nonlinear
                  part: saturation and block-length dependence)
  act_resid       act_4 minus its fit on every stim_tau (choice memory beyond stimulus memory; driven by errors)
  stim_resid      stim_4 minus its fit on every act_tau (stimulus memory beyond choice memory)
  long_resid      stim_32 minus its fit on stim and act memories with tau <= 8 (memory longer than ~8 trials)

Every target is computed on the real sequence and on N_PSEUDO pseudo-sessions (pseudo block structure and sides from
the task generator, pseudo choices simulated from the session's fitted behaviour model with the real contrast
magnitudes), residualised the same way, and decoded with the same cross-validated ridge decoder (20 contiguous chunks
in 5 folds, 3-trial embargo, features detrended inside each training fold on the slow cosine basis with the fixed
ridge). The corrected score is the real out-of-fold R^2 minus the median pseudo R^2.

No function here reads files. `gate_session` plants known signals into time-rotated real activity for the simulation
gate (scripts/40_gate_A22.py).
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.signal import lfilter

from .a21 import EMBARGO_TRIALS, N_CHUNKS, N_FOLDS, _detrend_fold, _trial_minutes
from .decode import _standardize, logistic_fit
from .lagged import chunk_folds, contiguous_folds
from .prior import bayes_optimal_prior, pseudo_sides
from .timescales import cosine_design, epoch_minutes
from .transform import ZScore, sqrt_counts

TAUS = (1, 2, 4, 8, 16, 32, 64)        # exponential memory time constants, trials
SHORT_TAUS = (1, 2, 4, 8)
RESID_TAU = 4                          # act_resid / stim_resid use the memory at this tau (the ideal prior's scale)
LONG_TAU = 32
HIST_MIN = 30                          # first analysed trial (memories with long tau need a history)
N_PSEUDO = 100
ALPHAS = np.logspace(1.5, 5, 8)        # ridge penalties searched by inner CV (z-scored features, X'X ~ n); below ~30
                                       # a few non-stationary trials can blow up held-out predictions (gate calibration)
CLIP_Z = 4.0                           # z-scored features clipped at +-4 SD
BEH_C = 10.0                          # L2 logistic C for the behaviour model (weak penalty)
SWITCH_WIN = (-10, 30)                 # trials around a block switch for the aligned trajectories
PLANTS = {"null": None, "short": "stim_2", "ideal": "prior", "long": "stim_32", "act": "act_8", "beh": "beh_prior"}
CONFIRM_TARGETS = ("bayes_resid", "act_resid", "stim_resid", "long_resid")
GATE_AMPS = (0.045, 0.06)              # planted amplitude: realistic (median corrected R^2 ~0.01-0.02, as the
                                       # development set's ideal prior) and strong (~0.06-0.1)


# ============================================================================ history variables
def exp_memory(x: np.ndarray, tau: float) -> np.ndarray:
    """Memory before trial t of x on trials < t: m[t] = a m[t-1] + (1 - a) x[t-1], m[0] = 0, a = exp(-1/tau)."""
    a = np.exp(-1.0 / tau)
    return lfilter([0.0, 1.0 - a], [1.0, -a], np.asarray(x, float), axis=-1)


def memory_basis(x: np.ndarray, taus=TAUS) -> np.ndarray:
    """(..., n, len(taus)) exponential memories of x."""
    return np.stack([exp_memory(x, t) for t in taus], axis=-1)


def _resid(y: np.ndarray, X: np.ndarray) -> np.ndarray:
    """Row-wise least-squares residual of y (m, n) on [1, X] (m, n, k)."""
    out = np.empty_like(y)
    for b in range(y.shape[0]):
        H = np.column_stack([np.ones(y.shape[1]), X[b]])
        out[b] = y[b] - H @ np.linalg.lstsq(H, y[b], rcond=None)[0]
    return out


# ============================================================================ behaviour model
def _psych_levels(signed: np.ndarray) -> np.ndarray:
    lv = np.unique(np.abs(signed[signed != 0]))
    return np.r_[-lv[::-1], lv]


def _psych_design(signed: np.ndarray, levels: np.ndarray) -> np.ndarray:
    """One indicator per nonzero signed contrast level (zero contrast is the intercept)."""
    return (np.asarray(signed)[..., None] == levels).astype(float)


def _loglik(X, y, w, b) -> float:
    z = X @ w + b
    return float(np.sum(y * z - np.logaddexp(0.0, z)))


def fit_behaviour(pre: dict, taus=TAUS) -> dict:
    """Logistic models of P(choice = +1) on signed-contrast indicators plus a history term, fitted on trials
    t >= HIST_MIN. Families: none; ideal (logit of the ideal prior); stim (one stim_tau); act (one act_tau); both
    (stim_tau_s and act_tau_a). Model and tau are compared by 5-fold contiguous cross-validated log-likelihood per
    trial. Returns the CV table, the best model, and the fitted 'both' model used for the behaviour prior and for
    simulating pseudo-session choices."""
    side = np.asarray(pre["side"], float)
    choice = np.asarray(pre["choice"], float)
    signed = side * np.nan_to_num(np.asarray(pre["contrast"], float))
    prior = np.clip(np.asarray(pre["prior"], float), 1e-3, 1 - 1e-3)
    n = len(side)
    tr = np.arange(HIST_MIN, n)
    levels = _psych_levels(signed)
    P = _psych_design(signed, levels)[tr]
    y = (choice[tr] > 0).astype(float)
    Ms, Ma = memory_basis(side, taus)[tr], memory_basis(choice, taus)[tr]
    cands = {("none", 0, 0): np.zeros((len(tr), 0)),
             ("ideal", 0, 0): np.log(prior / (1 - prior))[tr, None]}
    for i, ts in enumerate(taus):
        cands[("stim", ts, 0)] = Ms[:, [i]]
        cands[("act", 0, ts)] = Ma[:, [i]]
        for j, ta in enumerate(taus):
            cands[("both", ts, ta)] = np.column_stack([Ms[:, i], Ma[:, j]])
    folds = contiguous_folds(len(tr), 5)
    rows = []
    for (fam, ts, ta), H in cands.items():
        X = np.column_stack([P, H])
        ll = 0.0
        for a, b in folds:
            Xa, Xb = _standardize(X[a], X[b])
            w, c = logistic_fit(Xa, y[a], BEH_C)
            ll += _loglik(Xb, y[b], w, c)
        rows.append({"family": fam, "tau_s": ts, "tau_a": ta, "cv_ll": ll / len(tr)})
    cv = pd.DataFrame(rows)
    best = cv.loc[cv.cv_ll.idxmax()].to_dict()
    bb = cv[cv.family == "both"].loc[lambda d: d.cv_ll.idxmax()]
    ts, ta = int(bb.tau_s), int(bb.tau_a)
    X = np.column_stack([P, exp_memory(side, ts)[tr], exp_memory(choice, ta)[tr]])
    # fit unstandardised (with the same weak penalty) so the weights apply directly to simulated sequences
    w, c = logistic_fit(X, y, BEH_C)
    k = len(levels)
    return {"cv": cv, "best": best, "levels": levels, "w_psych": w[:k], "bias": float(c),
            "tau_s": ts, "tau_a": ta, "w_s": float(w[k]), "w_a": float(w[k + 1]),
            "ll_none": float(cv[cv.family == "none"].cv_ll.iloc[0]),
            "ll_ideal": float(cv[cv.family == "ideal"].cv_ll.iloc[0]),
            "ll_stim": float(cv[cv.family == "stim"].cv_ll.max()),
            "ll_act": float(cv[cv.family == "act"].cv_ll.max()),
            "ll_both": float(bb.cv_ll),
            "tau_stim_only": int(cv[cv.family == "stim"].loc[lambda d: d.cv_ll.idxmax()].tau_s),
            "tau_act_only": int(cv[cv.family == "act"].loc[lambda d: d.cv_ll.idxmax()].tau_a)}


def simulate_choices(beh: dict, side: np.ndarray, contrast: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Choices (m, n) of +-1 from the fitted 'both' model, for side sequences (m, n) and contrast magnitudes (n,)."""
    side = np.atleast_2d(side)
    m, n = side.shape
    signed = side * np.nan_to_num(np.asarray(contrast, float))[None]
    base = _psych_design(signed, beh["levels"]) @ beh["w_psych"] + beh["bias"]
    base = base + beh["w_s"] * exp_memory(side, beh["tau_s"])
    a = np.exp(-1.0 / beh["tau_a"])
    mem = np.zeros(m)
    out = np.empty((m, n))
    u = rng.random((m, n))
    for t in range(n):
        z = base[:, t] + beh["w_a"] * mem
        out[:, t] = np.where(u[:, t] < 1.0 / (1.0 + np.exp(-z)), 1.0, -1.0)
        mem = a * mem + (1 - a) * out[:, t]
    return out


def beh_prior(beh: dict, side: np.ndarray, choice: np.ndarray) -> np.ndarray:
    return beh["w_s"] * exp_memory(side, beh["tau_s"]) + beh["w_a"] * exp_memory(choice, beh["tau_a"])


# ============================================================================ targets
def task_targets(pre: dict, rng: np.random.Generator, n_pseudo: int = N_PSEUDO) -> dict:
    """Real (row 0) and pseudo-session targets on the analysed trials; task and behaviour only."""
    n = len(pre["side"])
    side = np.asarray(pre["side"], float)
    choice = np.asarray(pre["choice"], float)
    beh = fit_behaviour(pre)
    ps = [pseudo_sides(n, rng) for _ in range(n_pseudo)]
    side_all = np.vstack([side] + [x[1] for x in ps])
    pl_all = np.vstack([np.asarray(pre["probabilityLeft"], float)] + [x[0] for x in ps])
    choice_all = np.vstack([choice, simulate_choices(beh, side_all[1:], pre["contrast"], rng)])
    prior_all = np.vstack([np.asarray(pre["prior"], float), bayes_optimal_prior(side_all[1:])])

    mask = np.asarray(pre["mask"], bool)
    win = np.asarray(pre["win_pre_stim"], float)
    idx = np.arange(n)
    tr = idx[mask & np.isfinite(win).all(1) & (idx >= HIST_MIN)]

    Bs, Ba = memory_basis(side_all)[:, tr], memory_basis(choice_all)[:, tr]
    ti = {t: i for i, t in enumerate(TAUS)}
    short = [ti[t] for t in SHORT_TAUS]
    Y = {"prior": prior_all[:, tr], "beh_prior": beh_prior(beh, side_all, choice_all)[:, tr]}
    for t, i in ti.items():
        Y[f"stim_{t}"] = Bs[..., i]
        Y[f"act_{t}"] = Ba[..., i]
    Y["bayes_resid"] = _resid(prior_all[:, tr], np.concatenate([Bs, Ba], -1))
    Y["act_resid"] = _resid(Ba[..., ti[RESID_TAU]], Bs)
    Y["stim_resid"] = _resid(Bs[..., ti[RESID_TAU]], Ba)
    Y["long_resid"] = _resid(Bs[..., ti[LONG_TAU]], np.concatenate([Bs[..., short], Ba[..., short]], -1))
    resid_share = {k: float(Y[k][0].var() / Y[src][0].var()) for k, src in
                   (("bayes_resid", "prior"), ("act_resid", f"act_{RESID_TAU}"),
                    ("stim_resid", f"stim_{RESID_TAU}"), ("long_resid", f"stim_{LONG_TAU}"))}
    return {"tr": tr, "Y": Y, "beh": beh, "pl": pl_all[0], "resid_share": resid_share,
            "side_all": side_all, "choice_all": choice_all}


def _zclip(S: np.ndarray, tr: np.ndarray) -> np.ndarray:
    """z-score on the rows tr, then clip at +-CLIP_Z (a burst of a few trials otherwise dominates a linear
    decoder's held-out predictions)."""
    return np.clip(ZScore.fit(S[tr]).transform(S), -CLIP_Z, CLIP_Z)


def features(pre: dict, tr: np.ndarray) -> np.ndarray:
    """Pre-stimulus window, square-root counts, z-scored on the analysed trials and clipped (all trials returned)."""
    return _zclip(sqrt_counts(np.asarray(pre["win_pre_stim"], float)), tr)


# ============================================================================ decoder
def _ridge_path(Xa: np.ndarray, Ya: np.ndarray, Xb: np.ndarray, alphas: np.ndarray) -> np.ndarray:
    """Predictions (n_alpha, nb, m) on Xb of ridge fits on (Xa, Ya), Ya centred, one per alpha (via the SVD)."""
    try:
        U, s, Vt = np.linalg.svd(Xa, full_matrices=False)
    except np.linalg.LinAlgError:                                      # rare gesdd failure: slower, robust driver
        import scipy.linalg
        U, s, Vt = scipy.linalg.svd(Xa, full_matrices=False, lapack_driver="gesvd")
    UtY = U.T @ Ya                                                     # (k, m)
    XbV = Xb @ Vt.T                                                    # (nb, k)
    return np.stack([XbV @ ((s / (s ** 2 + a))[:, None] * UtY) for a in alphas])


def ridge_cv(F: np.ndarray, Y: np.ndarray, folds, C: np.ndarray, alphas: np.ndarray = None, return_base: bool = False):
    """Out-of-fold predictions (n, m) and pooled R^2 (m,) of a ridge decoder. Features are detrended inside each
    training fold on [1, C] (pns.a21._detrend_fold, fixed ridge) and centred on the training trials; the ridge
    penalty is chosen separately for every target column (real and pseudo alike) by 4-fold contiguous inner
    cross-validation on the training trials. Embargoed trials are never predicted. With return_base, also the
    training-fold target mean added to each held-out prediction: with contiguous folds and a blocked target it moves
    against the held-out chunk's block, so the readout itself is pred - base."""
    alphas = ALPHAS if alphas is None else alphas
    n, m = Y.shape
    pred = np.full((n, m), np.nan)
    base = np.full((n, m), np.nan)
    sse, sst = np.zeros(m), np.zeros(m)
    for tr, te in folds:
        Fd = _detrend_fold(F, C, tr)
        mu = Fd[tr].mean(0)                    # centre only: features are z-scored once on all analysed trials;
        Xtr, Xte = Fd[tr] - mu, Fd[te] - mu    # re-scaling per fold blows up units nearly silent in a fold
        Ytr = Y[tr]
        inner = np.zeros((len(alphas), m))
        for a, b in contiguous_folds(len(tr), 4):
            ma = Xtr[a].mean(0)
            Xa, Xb = Xtr[a] - ma, Xtr[b] - ma
            ya = Ytr[a].mean(0)
            P = _ridge_path(Xa, Ytr[a] - ya, Xb, alphas) + ya
            inner += np.sum((P - Ytr[b][None]) ** 2, axis=1)
        pick = inner.argmin(0)                                         # (m,)
        ym = Ytr.mean(0)
        P = _ridge_path(Xtr, Ytr - ym, Xte, alphas)                    # (n_alpha, n_te, m)
        pred[te] = P[pick, :, np.arange(m)].T + ym
        base[te] = ym
        sse += np.sum((Y[te] - pred[te]) ** 2, 0)
        sst += np.sum((Y[te] - ym) ** 2, 0)
    with np.errstate(invalid="ignore", divide="ignore"):
        r2 = np.where(sst > 1e-12, 1 - sse / sst, np.nan)
    return (pred, r2, base) if return_base else (pred, r2)


def score_targets(F: np.ndarray, T: dict, pre: dict) -> tuple[pd.DataFrame, np.ndarray]:
    """Corrected R^2 of every target. Returns the score table and the real out-of-fold prior readout (prediction
    minus the training-fold mean, see ridge_cv)."""
    tr = T["tr"]
    tmin = _trial_minutes(pre)[tr]
    _, _, t0, length = epoch_minutes(pre)
    C = cosine_design(tmin, t0, length)
    folds = chunk_folds(len(tr), N_CHUNKS, N_FOLDS, EMBARGO_TRIALS)
    names = list(T["Y"])
    m1 = T["Y"][names[0]].shape[0]
    Ycat = np.hstack([T["Y"][k].T for k in names])                     # (n_tr, n_targets * m1)
    pred, r2, base = ridge_cv(F[tr], Ycat, folds, C, return_base=True)
    rows = []
    for j, k in enumerate(names):
        v = r2[j * m1:(j + 1) * m1]
        real, nul = v[0], v[1:][np.isfinite(v[1:])]
        rows.append({"target": k, "real": float(real),
                     "null_median": float(np.median(nul)) if len(nul) else np.nan,
                     "null_q25": float(np.quantile(nul, 0.25)) if len(nul) else np.nan,
                     "null_q75": float(np.quantile(nul, 0.75)) if len(nul) else np.nan,
                     "p": float((1 + np.sum(nul >= real)) / (1 + len(nul))) if len(nul) else np.nan})
    df = pd.DataFrame(rows)
    df["corrected"] = df["real"] - df["null_median"]
    j0 = names.index("prior") * m1
    return df, pred[:, j0] - base[:, j0]


def switch_aligned(pred: np.ndarray, T: dict, win=SWITCH_WIN) -> pd.DataFrame:
    """Mean over real biased-to-biased block switches of the held-out prior prediction and of candidate targets,
    each z-scored over the analysed trials and signed so that +1 points towards the new block's likely side."""
    tr = T["tr"]
    pl = T["pl"]
    pos = {t: i for i, t in enumerate(tr)}
    sw = [t for t in range(1, len(pl)) if pl[t] != pl[t - 1] and pl[t - 1] != 0.5 and pl[t] != 0.5]
    series = {"neural": pred}
    for k in ("prior", "beh_prior", "stim_1", "stim_4", "stim_16", "stim_64", "act_4"):
        series[k] = T["Y"][k][0]
    z = {k: (v - np.nanmean(v)) / max(np.nanstd(v), 1e-12) for k, v in series.items()}
    rows = []
    for off in range(win[0], win[1] + 1):
        for k, v in z.items():
            vals = [np.sign(pl[t] - 0.5) * v[pos[t + off]] for t in sw if (t + off) in pos and np.isfinite(v[pos[t + off]])]
            rows.append({"offset": off, "series": k, "value": float(np.mean(vals)) if vals else np.nan,
                         "n": len(vals)})
    return pd.DataFrame(rows).assign(n_switches=len(sw))


# ============================================================================ session analyses
def analyse_session(pre: dict, rng: np.random.Generator, n_pseudo: int = N_PSEUDO) -> dict:
    T = task_targets(pre, rng, n_pseudo)
    F = features(pre, T["tr"])
    scores, pred = score_targets(F, T, pre)
    beh = T["beh"]
    meta = {"n_trials": int(len(T["tr"])), "p": int(F.shape[1]),
            **{f"beh_{k}": beh[k] for k in ("tau_s", "tau_a", "w_s", "w_a", "ll_none", "ll_ideal", "ll_stim",
                                            "ll_act", "ll_both", "tau_stim_only", "tau_act_only")},
            "beh_best_family": beh["best"]["family"],
            **{f"share_{k}": v for k, v in T["resid_share"].items()}}
    return {"scores": scores, "switch": switch_aligned(pred, T), "behaviour": beh["cv"], "meta": meta}


def gate_session(pre: dict, rng: np.random.Generator, amps=GATE_AMPS, n_pseudo: int = N_PSEUDO,
                 plants: dict = PLANTS) -> pd.DataFrame:
    """Simulation gate: real activity rotated in trial order by a random offset (>= 100 trials; destroys its
    alignment with the task but keeps its drift and noise structure), z-scored and clipped like real features, plus
    a planted signal amp * z(target) along a random direction (per-unit variance amp^2 on the z-scored features).
    Every condition and amplitude shares the rotation, the direction and the pseudo-sessions. Returns the score table
    of every condition (amp 0 for the unplanted null)."""
    T = task_targets(pre, rng, n_pseudo)
    tr = T["tr"]
    S = sqrt_counts(np.asarray(pre["win_pre_stim"], float))
    n_all, p = S.shape
    shift = int(rng.integers(100, max(n_all - 100, 101)))
    Sr = np.roll(S, shift, axis=0)
    bad = ~np.isfinite(Sr)                       # windows the real analysis excludes can rotate into the analysed set:
    if bad.any():                                # give them the unit's mean (a trial with no information)
        Sr = np.where(bad, np.nanmean(np.where(np.isfinite(S), S, np.nan), axis=0)[None], Sr)
    Fr = _zclip(Sr, tr)
    u = rng.standard_normal(p)
    u *= np.sqrt(p) / np.linalg.norm(u)
    out = []
    for cond, tgt in plants.items():
        for amp in ([0.0] if tgt is None else amps):
            F = Fr.copy()
            if tgt is not None:
                s = T["Y"][tgt][0]
                F[tr] += amp * ((s - s.mean()) / max(s.std(), 1e-12))[:, None] * u[None]
            sc, _ = score_targets(F, T, pre)
            out.append(sc.assign(condition=cond, amp=amp))
    meta = {"shift": shift, "beh_tau_s": T["beh"]["tau_s"], "beh_tau_a": T["beh"]["tau_a"],
            "beh_w_s": T["beh"]["w_s"], "beh_w_a": T["beh"]["w_a"]}
    return pd.concat(out, ignore_index=True).assign(**meta)
