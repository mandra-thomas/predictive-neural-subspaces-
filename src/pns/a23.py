"""A23 (post hoc relative to the registered study; prospectively documented before any pool outcome): a joint latent
model of choices and pre-stimulus population activity.

A22 decoded many candidate history variables with separate decoders and found the history signal clearly, but could
not tell a block belief from a linear memory (underpowered residual tests). A23 asks the same questions with one
model: a single latent history variable z_t, computed from trials < t by a parametric update rule, drives both

  choices   logit P(choice_t = +1) = psychometric(signed contrast_t) + beta * z_t
  activity  x_it = mu_i + w_i * z_t + (slow cosine drift)_i + noise_it,   noise ~ N(0, s_i^2), independent units

so every unit is a rank-1 readout of the same latent, and the mouse's choices constrain the latent trial by trial.
Update-rule families (each latent is z-scored over the analysed trials):

  bayes    two-state block filter on past stimulus sides with switch rate h and evidence gamma (P(side = block side));
           z = 2 P(left block) - 1 before trial t. Plus "ideal": the task's exact ideal prior (pns.prior).
  stim     exponential memory of past stimulus sides, time constant tau
  choice   exponential memory of past choices (coded in stimulus coordinates: +1 = left), time constant tau
  mix      choice memory (tau_a) + kappa * stimulus memory (tau_s), kappa of either sign
  none     no latent (psychometric only / activity = drift + noise)

Every candidate is fitted per training fold in closed form (activity) or by batched Newton (choices) and scored by
held-out log-likelihood. Within a family the parameters are chosen by training-fold likelihood, so the held-out
score of a family pays for its search. Statistics per pair (real sequence and every pseudo-session, the same 100 as
A22's design: pseudo sides from the task generator, pseudo choices from the session's A22 behaviour model):

  J0  held-out activity log-likelihood of the latent selected by the CHOICES, minus that of no latent (the latent is
      selected on the real choices in each training fold; its formula is then evaluated on every pseudo-session)
  J1  held-out activity log-likelihood of the best Bayesian latent minus the best linear latent (both selected on
      activity in the training folds); positive = block belief, negative = linear memory
  J2  held-out activity log-likelihood of the latent selected by ACTIVITY minus the latent selected by CHOICES;
      positive = activity follows a different history variable from the one that biases choices
  size  held-out activity log-likelihood of the activity-selected latent minus no latent (signal size)

all in nats per held-out trial. The per-pair score is the rank against the pseudo-sessions, 0.5 minus the pseudo
p-value (A22 revised version). No function here reads files.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.special import expit

from .a21 import EMBARGO_TRIALS, N_CHUNKS, N_FOLDS, _detrend_fold, _trial_minutes
from .a22 import BEH_C, TAUS, _psych_design, _psych_levels, _zclip, exp_memory, features, task_targets
from .lagged import chunk_folds
from .timescales import cosine_design, epoch_minutes
from .transform import sqrt_counts

TAU_FINE = (1, 1.5, 2, 3, 4, 6, 8, 12, 16, 24, 32, 48, 64)
MIX_KAPPA = (-1.0, -0.5, -0.25, 0.25, 0.5, 1.0)
HAZARDS = (0.2, 0.1, 0.05, 0.025, 0.0125, 0.00625)
GAMMAS = (0.6, 0.7, 0.8, 0.9, 0.95)
SIG2_FLOOR = 0.05                      # floor on a unit's training-fold noise variance (features are z-scored)
N_PSEUDO = 100
NEWTON_ITERS = 25
GATE_AMPS = (0.035, 0.04, 0.045, 0.06, 0.1)  # 0.035 and 0.045 bracket the pool's A22 signal size (note 15); 0.04
                                             # is the reference (interpolated match); 0.06 and 0.1 strong
PLANTS = {"null": None, "short": "stim_2", "ideal": "prior", "long": "stim_32", "act": "act_8",
          "beh": "beh_prior", "behlat": "behlat"}
STATS = ("J0", "J1", "J2", "size", "B1", "JB1")


# ============================================================================ candidates and latents
def candidate_table() -> pd.DataFrame:
    rows = [{"family": "none"}]
    rows += [{"family": "stim", "tau_s": t} for t in TAU_FINE]
    rows += [{"family": "choice", "tau_a": t} for t in TAU_FINE]
    rows += [{"family": "mix", "tau_s": ts, "tau_a": ta, "kappa": k} for ta in TAUS for ts in TAUS for k in MIX_KAPPA]
    rows += [{"family": "bayes", "hazard": h, "gamma": g} for h in HAZARDS for g in GAMMAS]
    rows += [{"family": "ideal"}]
    df = pd.DataFrame(rows)
    for c in ("tau_s", "tau_a", "kappa", "hazard", "gamma"):
        df[c] = df[c].astype(float) if c in df else np.nan
    df["cls"] = df.family.map({"none": "none", "stim": "linear", "choice": "linear", "mix": "linear",
                               "bayes": "bayes", "ideal": "bayes"})
    return df


def bayes_belief(side: np.ndarray, hazards, gammas) -> np.ndarray:
    """(g, m, n): 2 P(left block | sides < t) - 1 under a two-state block model with switch probability h per trial
    and P(side = block side) = gamma, for each (h, gamma) pair; side (m, n) of +1 left / -1 right."""
    side = np.atleast_2d(np.asarray(side, float))
    H = np.asarray(hazards, float)[:, None]
    G = np.asarray(gammas, float)[:, None]
    m, n = side.shape
    b = np.full((len(H), m), 0.5)
    out = np.empty((len(H), m, n))
    for t in range(n):
        out[:, :, t] = b
        left = (side[:, t] > 0)[None]
        lL = np.where(left, G, 1.0 - G)
        lR = np.where(left, 1.0 - G, G)
        post = b * lL / (b * lL + (1.0 - b) * lR)
        b = (1.0 - H) * post + H * (1.0 - post)
    return 2.0 * out - 1.0


def _zcols(Z: np.ndarray) -> np.ndarray:
    """z-score along the trial axis (-2); constant columns become 0."""
    mu = Z.mean(-2, keepdims=True)
    sd = Z.std(-2, keepdims=True)
    return np.where(sd > 1e-10, (Z - mu) / np.where(sd > 1e-10, sd, 1.0), 0.0)


def latents(side_all: np.ndarray, choice_all: np.ndarray, prior_tr: np.ndarray, tr: np.ndarray,
            cand: pd.DataFrame) -> np.ndarray:
    """(m, n_tr, K) z-scored latents of every candidate for every sequence (row 0 real)."""
    m = side_all.shape[0]
    fine = {t: i for i, t in enumerate(TAU_FINE)}
    Ms = np.stack([exp_memory(side_all, t)[:, tr] for t in TAU_FINE], -1)
    Ma = np.stack([exp_memory(choice_all, t)[:, tr] for t in TAU_FINE], -1)
    bay = cand[cand.family == "bayes"]
    Bb = bayes_belief(side_all, bay.hazard.to_numpy(), bay.gamma.to_numpy())[:, :, tr]    # (g, m, n_tr)
    cols = []
    jb = 0
    for r in cand.itertuples():
        if r.family == "none":
            cols.append(np.zeros((m, len(tr))))
        elif r.family == "stim":
            cols.append(Ms[..., fine[r.tau_s]])
        elif r.family == "choice":
            cols.append(Ma[..., fine[r.tau_a]])
        elif r.family == "mix":
            cols.append(Ma[..., fine[r.tau_a]] + r.kappa * Ms[..., fine[r.tau_s]])
        elif r.family == "bayes":
            cols.append(Bb[jb])
            jb += 1
        else:
            cols.append(2.0 * (prior_tr - 0.5))
    return _zcols(np.stack(cols, -1)).astype(np.float32)


# ============================================================================ choice part
def choice_ll(Z: np.ndarray, y: np.ndarray, P: np.ndarray, folds, lam: float = 1.0 / BEH_C,
              iters: int = NEWTON_ITERS) -> tuple[np.ndarray, np.ndarray]:
    """Logistic choice model psychometric + beta z for every sequence and candidate, by batched Newton (L2 penalty
    lam on every weight but the intercept, as pns.decode.logistic_fit with C = 1/lam).
    Z (m, n, K) latents, y (m, n) 0/1 choices, P (m, n, k) psychometric indicators; folds [(train, test)].
    Returns training and held-out log-likelihood sums, each (n_folds, m, K)."""
    m, n, K = Z.shape
    k1 = P.shape[-1] + 1
    d = k1 + 1
    pen = np.r_[0.0, np.ones(k1)] * lam
    tr_ll = np.zeros((len(folds), m, K))
    te_ll = np.zeros((len(folds), m, K))
    for f, (a, b) in enumerate(folds):
        for j in range(m):
            X = np.column_stack([np.ones(n), P[j]])
            Xa, za, ya = X[a], Z[j][a], y[j][a]
            O = (Xa[:, :, None] * Xa[:, None, :]).reshape(len(a), k1 * k1)
            W = np.zeros((K, d))
            for _ in range(iters):
                eta = Xa @ W[:, :k1].T + za * W[:, k1]
                p = expit(eta)
                s = p * (1.0 - p)
                r = ya[:, None] - p
                g = np.empty((K, d))
                g[:, :k1] = (Xa.T @ r).T
                g[:, k1] = (za * r).sum(0)
                g -= W * pen
                Hm = np.empty((K, d, d))
                Hm[:, :k1, :k1] = (O.T @ s).T.reshape(K, k1, k1)
                hb = (Xa.T @ (s * za)).T
                Hm[:, :k1, k1] = hb
                Hm[:, k1, :k1] = hb
                Hm[:, k1, k1] = (s * za * za).sum(0)
                Hm += np.diag(pen + 1e-9)[None]
                step = np.linalg.solve(Hm, g[..., None])[..., 0]
                W += step
                if np.max(np.abs(step)) < 1e-7:
                    break

            def ll(rows):
                e = X[rows] @ W[:, :k1].T + Z[j][rows] * W[:, k1]
                return (y[j][rows][:, None] * e - np.logaddexp(0.0, e)).sum(0)
            tr_ll[f, j] = ll(a)
            te_ll[f, j] = ll(b) if len(b) else 0.0
    return tr_ll, te_ll


def choice_inputs(pre: dict, T: dict) -> tuple[np.ndarray, np.ndarray]:
    """0/1 choices (m, n_tr) and psychometric indicators (m, n_tr, k) for the real and pseudo sequences."""
    tr = T["tr"]
    side_all, choice_all = T["side_all"], T["choice_all"]
    cmag = np.nan_to_num(np.asarray(pre["contrast"], float))
    signed_real = np.asarray(pre["side"], float) * cmag
    levels = _psych_levels(signed_real)
    P = _psych_design(side_all * cmag[None], levels)[:, tr]
    y = (choice_all[:, tr] > 0).astype(float)
    return y, P


# ============================================================================ activity part
def neural_ll(Fd: np.ndarray, Zd: np.ndarray, a: np.ndarray, b: np.ndarray, floor: float = SIG2_FLOOR):
    """Per-unit Gaussian regression of detrended features Fd (n, p) on each detrended latent column of Zd (n, M),
    fitted on rows a, scored on rows b. The readout weights are shrunk by empirical Bayes across units (prior
    w_i ~ N(0, tau^2) per candidate; tau^2 estimated as the mean squared least-squares weight minus its mean
    sampling variance, floored at 0; each weight multiplied by tau^2 / (tau^2 + its sampling variance)), so a
    candidate with no detectable signal has zero weights and the no-latent likelihood. Returns training LL (M,),
    held-out LL (M,), and the no-latent training and held-out LL (scalars)."""
    na, nb = len(a), len(b)
    Fa, Fb, Za, Zb = Fd[a], Fd[b], Zd[a], Zd[b]
    xx_a, xx_b = (Fa ** 2).sum(0), (Fb ** 2).sum(0)
    zz_a, zz_b = (Za ** 2).sum(0), (Zb ** 2).sum(0)
    xz_a, xz_b = Fa.T @ Za, Fb.T @ Zb                                  # (p, M)
    zz = np.maximum(zz_a, 1e-12)
    w = xz_a / zz
    s2_ols = np.maximum(np.maximum(xx_a[:, None] - w * xz_a, 0.0) / na, floor)
    v = s2_ols / zz                                                    # sampling variance of each weight
    tau2 = np.maximum((w ** 2).mean(0) - v.mean(0), 0.0)               # (M,)
    w = w * (tau2 / (tau2 + v))
    rss = np.maximum(xx_a[:, None] - 2 * w * xz_a + w ** 2 * zz_a, 0.0)
    s2 = np.maximum(rss / na, floor)
    c = np.log(2 * np.pi * s2)
    tr = -0.5 * (na * c + rss / s2).sum(0)
    sse = np.maximum(xx_b[:, None] - 2 * w * xz_b + w ** 2 * zz_b, 0.0)
    te = -0.5 * (nb * c + sse / s2).sum(0)
    s20 = np.maximum(xx_a / na, floor)
    c0 = np.log(2 * np.pi * s20)
    return tr, te, float(-0.5 * (na * c0 + xx_a / s20).sum()), float(-0.5 * (nb * c0 + xx_b / s20).sum())


# ============================================================================ statistics
def _take(A: np.ndarray, k: np.ndarray) -> np.ndarray:
    return np.take_along_axis(A, k[..., None], -1)[..., 0]


def summarise(ch_tr, ch_te, nr_tr, nr_te, nr_te0, n_test: int, cand: pd.DataFrame) -> dict:
    """Per-sequence statistics (each (m,), nats per held-out trial) from fold-wise log-likelihoods (F, m, K)."""
    cls = cand.cls.to_numpy()
    ib, il = np.flatnonzero(cls == "bayes"), np.flatnonzero(cls == "linear")
    # The choice-selected latent is selected once, on the REAL choices, and the same formula is evaluated on every
    # pseudo-session (as A22's behaviour prior): re-selecting it on simulated choices would compare latents of
    # different kinds, which lose different amounts of held-out likelihood to overfitting (J0 then sits above its
    # pseudo distribution with nothing planted).
    sel_ch = np.repeat(ch_tr[:, :1].argmax(-1), ch_tr.shape[1], axis=1)
    sel_nr = nr_tr.argmax(-1)
    sel_nb = ib[nr_tr[..., ib].argmax(-1)]
    sel_nl = il[nr_tr[..., il].argmax(-1)]
    sel_cb = ib[ch_tr[..., ib].argmax(-1)]
    sel_cl = il[ch_tr[..., il].argmax(-1)]
    jt = ch_tr + nr_tr
    jte = ch_te + nr_te
    sel_jb = ib[jt[..., ib].argmax(-1)]
    sel_jl = il[jt[..., il].argmax(-1)]
    base = nr_te0[:, None]
    out = {"J0": (_take(nr_te, sel_ch) - base).sum(0),
           "J1": (_take(nr_te, sel_nb) - _take(nr_te, sel_nl)).sum(0),
           "J2": (_take(nr_te, sel_nr) - _take(nr_te, sel_ch)).sum(0),
           "size": (_take(nr_te, sel_nr) - base).sum(0),
           "B1": (_take(ch_te, sel_cb) - _take(ch_te, sel_cl)).sum(0),        # choices: Bayesian minus linear
           "JB1": (_take(jte, sel_jb) - _take(jte, sel_jl)).sum(0)}           # joint: Bayesian minus linear
    return {k: v / n_test for k, v in out.items()}


def stat_table(stats: dict) -> pd.DataFrame:
    rows = []
    for k, v in stats.items():
        real, nul = float(v[0]), v[1:]
        p = float((1 + np.sum(nul >= real)) / (1 + len(nul)))
        rows.append({"stat": k, "real": real, "null_median": float(np.median(nul)),
                     "null_q25": float(np.quantile(nul, 0.25)), "null_q75": float(np.quantile(nul, 0.75)),
                     "p": p, "rank": 0.5 - p, "corrected": real - float(np.median(nul))})
    return pd.DataFrame(rows)


def profile_table(ch_te, nr_te, nr_te0, n_test: int, cand: pd.DataFrame) -> pd.DataFrame:
    """Per candidate: held-out activity gain over no latent (real, pseudo median, corrected) and held-out choice
    log-likelihood relative to the psychometric-only model (real, pseudo median), nats per trial."""
    gain = (nr_te.sum(0) - nr_te0.sum()) / n_test                       # (m, K)
    ch = ch_te.sum(0) / n_test
    ch = ch - ch[:, [0]]                                               # candidate 0 is "none"
    df = cand.copy()
    df["neural_real"], df["neural_null"] = gain[0], np.median(gain[1:], 0)
    df["neural_corrected"] = df.neural_real - df.neural_null
    df["neural_p"] = (1 + (gain[1:] >= gain[0]).sum(0)) / gain.shape[0]
    df["choice_real"], df["choice_null"] = ch[0], np.median(ch[1:], 0)
    return df


# ============================================================================ session analyses
def _setup(pre: dict, rng: np.random.Generator, n_pseudo: int):
    T = task_targets(pre, rng, n_pseudo)
    tr = T["tr"]
    cand = candidate_table()
    prior_tr = np.vstack([T["Y"]["prior"]])                            # (m, n_tr): real row 0, pseudo after
    Z = latents(T["side_all"], T["choice_all"], prior_tr, tr, cand)
    y, P = choice_inputs(pre, T)
    tmin = _trial_minutes(pre)[tr]
    _, _, t0, length = epoch_minutes(pre)
    C = cosine_design(tmin, t0, length)
    folds = chunk_folds(len(tr), N_CHUNKS, N_FOLDS, EMBARGO_TRIALS)
    ch_tr, ch_te = choice_ll(Z, y, P, folds)
    full = np.arange(len(tr))
    ch_full, _ = choice_ll(Z[:1], y[:1], P[:1], [(full, full[:0])])
    k_beh = int(ch_full[0, 0].argmax())
    return T, cand, Z, C, folds, ch_tr, ch_te, k_beh


def _neural_folds(F: list[np.ndarray], Z: np.ndarray, C: np.ndarray, folds, block: int = 4096):
    """Fold-wise activity log-likelihoods for each feature matrix in F (each (n_tr, p)), latent columns processed in
    blocks to bound memory. Returns a list of (tr (F, m, K), te (F, m, K), te0 (F,))."""
    m, n, K = Z.shape
    M = m * K
    Zf = np.ascontiguousarray(Z.transpose(1, 0, 2).reshape(n, M))
    res = [(np.zeros((len(folds), M)), np.zeros((len(folds), M)), np.zeros(len(folds))) for _ in F]
    for f, (a, b) in enumerate(folds):
        Xds = [_detrend_fold(X, C, a) for X in F]
        for s in range(0, M, block):
            Zd = _detrend_fold(Zf[:, s:s + block].astype(float), C, a)
            for i, Xd in enumerate(Xds):
                tr, te, _, te0 = neural_ll(Xd, Zd, a, b)
                res[i][0][f, s:s + block] = tr
                res[i][1][f, s:s + block] = te
                res[i][2][f] = te0
    nf = len(folds)
    return [(r0.reshape(nf, m, K), r1.reshape(nf, m, K), r2) for r0, r1, r2 in res]


def _sel_meta(prof: pd.DataFrame, cand: pd.DataFrame, k_beh: int) -> dict:
    def desc(k):
        r = cand.iloc[int(k)]
        return {"family": r.family, **{c: (None if pd.isna(r[c]) else float(r[c]))
                                       for c in ("tau_s", "tau_a", "kappa", "hazard", "gamma")}}
    best_n = int(prof.neural_corrected.idxmax())
    best_c = int(prof.choice_real.idxmax())
    return {"neural_best": desc(best_n), "choice_best": desc(best_c), "choice_fullfit": desc(k_beh),
            "neural_best_gain": float(prof.neural_corrected.max()), "choice_best_gain": float(prof.choice_real.max())}


def analyse_session(pre: dict, rng: np.random.Generator, n_pseudo: int = N_PSEUDO) -> dict:
    T, cand, Z, C, folds, ch_tr, ch_te, k_beh = _setup(pre, rng, n_pseudo)
    tr = T["tr"]
    n_test = int(sum(len(b) for _, b in folds))
    F = features(pre, tr)[tr]
    (nr_tr, nr_te, nr_te0), = _neural_folds([F], Z, C, folds)
    stats = stat_table(summarise(ch_tr, ch_te, nr_tr, nr_te, nr_te0, n_test, cand))
    prof = profile_table(ch_te, nr_te, nr_te0, n_test, cand)
    meta = {"n_trials": int(len(tr)), "n_test": n_test, "p": int(F.shape[1]), **_sel_meta(prof, cand, k_beh)}
    return {"stats": stats, "profile": prof, "meta": meta}


def gate_session(pre: dict, rng: np.random.Generator, amps=GATE_AMPS, n_pseudo: int = N_PSEUDO,
                 plants: dict = PLANTS) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Simulation gate, as pns.a22.gate_session: real activity rotated in trial order by a random offset (>= 100
    trials), z-scored and clipped, plus amp * z(target) along a random direction with per-unit variance amp^2. The
    choices are the real ones (task data). "behlat" plants the latent the choice model selects on all analysed
    trials. Returns the statistic table and the corrected activity profile of every condition."""
    T, cand, Z, C, folds, ch_tr, ch_te, k_beh = _setup(pre, rng, n_pseudo)
    tr = T["tr"]
    n_test = int(sum(len(b) for _, b in folds))
    S = sqrt_counts(np.asarray(pre["win_pre_stim"], float))
    n_all, p = S.shape
    shift = int(rng.integers(100, max(n_all - 100, 101)))
    Sr = np.roll(S, shift, axis=0)
    bad = ~np.isfinite(Sr)
    if bad.any():
        Sr = np.where(bad, np.nanmean(np.where(np.isfinite(S), S, np.nan), axis=0)[None], Sr)
    Fr = _zclip(Sr, tr)[tr]
    u = rng.standard_normal(p)
    u *= np.sqrt(p) / np.linalg.norm(u)
    conds, Fs = [], []
    for cond, tgt in plants.items():
        for amp in ([0.0] if tgt is None else amps):
            X = Fr.copy()
            if tgt is not None:
                s = Z[0, :, k_beh] if tgt == "behlat" else T["Y"][tgt][0]
                X += amp * ((s - s.mean()) / max(s.std(), 1e-12))[:, None] * u[None]
            conds.append((cond, amp))
            Fs.append(X)
    res = _neural_folds(Fs, Z, C, folds)
    st, pr = [], []
    for (cond, amp), (nr_tr, nr_te, nr_te0) in zip(conds, res):
        st.append(stat_table(summarise(ch_tr, ch_te, nr_tr, nr_te, nr_te0, n_test, cand)).assign(condition=cond,
                                                                                                    amp=amp))
        prof = profile_table(ch_te, nr_te, nr_te0, n_test, cand)
        pr.append(prof[["family", "tau_s", "tau_a", "kappa", "hazard", "gamma", "neural_corrected"]]
                  .assign(condition=cond, amp=amp, cand=np.arange(len(prof))))
    kb = cand.iloc[k_beh]
    meta = {"shift": shift, "behlat_family": kb.family, "behlat_tau_s": kb.tau_s, "behlat_tau_a": kb.tau_a,
            "behlat_kappa": kb.kappa, "behlat_hazard": kb.hazard, "behlat_gamma": kb.gamma}
    return (pd.concat(st, ignore_index=True).assign(**meta),
            pd.concat(pr, ignore_index=True).astype({"neural_corrected": "float32"}))
