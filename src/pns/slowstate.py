"""A27 (shared slow-state simulation gate) and A28 (drift-removal sensitivity), AMENDMENTS.md. Both use the fast J0
of pns.j0fast. No function here reads files.

A27, per pair: real pre-stimulus activity rotated in trial order (>= 100 trials); choices simulated from the session's
A22 behaviour model plus b * u_t in the logit, u an AR(1) slow state across trials with time constant tau_u;
planted activity signals along one random direction: the slow state itself (S), a genuine history representation of
the simulated choices (H_sel: the latent the choice model selects on all trials; H_short: a 2-trial choice memory),
or both (SH). For each condition and each detrend period: J0 (raw), its rank against 100 pseudo-sessions (A23
procedure, behaviour refitted to the simulated choices), its rank against 20 swap donors (independent simulations
with their own slow state), and Delta = J0(past) - J0(future).

A28, per real pair: the same statistics on the real data at each detrend period (pseudo-sessions = A23's, swap donors
= A24's, i.e. other mice's real choices on the same sequence).
"""
from __future__ import annotations

import numpy as np

from .a21 import _trial_minutes
from .a22 import _psych_design, _zclip, exp_memory, features, fit_behaviour, task_targets
from .a23 import candidate_table
from .j0fast import folds_for, j0, rank, select, selected_latents
from .prior import bayes_optimal_prior
from .timescales import cosine_design, epoch_minutes
from .transform import sqrt_counts

TAU_U = (30, 100, 300)
AMPS_S = (0.05, 0.1, 0.2)
BS = (0.5, 1.0)
AMPS_H = (0.05, 0.1)
SH = (100, 0.1, 0.5, 0.05)          # tau_u, a_S, b, a_H
PERIODS = (0.0, 20.0, 10.0, 5.0, 2.5)  # minimum cosine period in minutes; 0 = intercept only (no drift removal)
N_PSEUDO = 100
N_DONORS = 20


def ar1(n: int, tau: float, rng: np.random.Generator) -> np.ndarray:
    a = np.exp(-1.0 / tau)
    e = rng.standard_normal(n + int(5 * tau))
    x = np.empty_like(e)
    x[0] = e[0]
    for t in range(1, len(e)):
        x[t] = a * x[t - 1] + np.sqrt(1 - a * a) * e[t]
    x = x[-n:]
    return (x - x.mean()) / x.std()


def simulate(beh: dict, side: np.ndarray, contrast: np.ndarray, offset: np.ndarray, rng) -> np.ndarray:
    """pns.a22.simulate_choices with an extra additive logit offset (m, n)."""
    side = np.atleast_2d(side)
    m, n = side.shape
    signed = side * np.nan_to_num(np.asarray(contrast, float))[None]
    base = _psych_design(signed, beh["levels"]) @ beh["w_psych"] + beh["bias"]
    base = base + beh["w_s"] * exp_memory(side, beh["tau_s"]) + np.atleast_2d(offset)
    a = np.exp(-1.0 / beh["tau_a"])
    mem = np.zeros(m)
    out = np.empty((m, n))
    u = rng.random((m, n))
    for t in range(n):
        z = base[:, t] + beh["w_a"] * mem
        out[:, t] = np.where(u[:, t] < 1.0 / (1.0 + np.exp(-z)), 1.0, -1.0)
        mem = a * mem + (1 - a) * out[:, t]
    return out


def designs(pre: dict, tr: np.ndarray, periods=PERIODS) -> dict:
    tmin = _trial_minutes(pre)[tr]
    _, _, t0, length = epoch_minutes(pre)
    return {P: (np.zeros((len(tr), 0)) if P == 0 else cosine_design(tmin, t0, length, min_period=P)) for P in periods}


def analysed_trials(pre: dict) -> np.ndarray:
    mask = np.asarray(pre["mask"], bool)
    win = np.asarray(pre["win_pre_stim"], float)
    idx = np.arange(len(mask))
    return idx[mask & np.isfinite(win).all(1) & (idx >= 30)]


def _z(x):
    x = np.asarray(x, float)
    return (x - x.mean()) / max(x.std(), 1e-12)


def signed_error_var(choice, side, tr, tau=64):
    return float(exp_memory(np.asarray(choice, float) - np.asarray(side, float), tau)[tr].var())


# ============================================================================ A27 gate
def gate_pair(pre: dict, rng: np.random.Generator, periods=PERIODS) -> tuple[list[dict], dict]:
    cand = candidate_table()
    side = np.asarray(pre["side"], float)
    contrast = np.asarray(pre["contrast"], float)
    prior = np.asarray(pre["prior"], float)
    n = len(side)
    tr = analysed_trials(pre)
    folds = folds_for(len(tr))
    full = [(np.arange(len(tr)), np.arange(0))]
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
    U = {tau: ar1(n, tau, rng) for tau in TAU_U}
    meta = {"shift": shift, "n_trials": int(len(tr)), "p": int(p)}
    sim0 = simulate(beh0, np.tile(side, (20, 1)), contrast, np.zeros((20, n)), rng)
    v0 = np.mean([signed_error_var(c, side, tr) for c in sim0])
    meta["var_ratio_real"] = signed_error_var(pre["choice"], side, tr) / v0
    sets = [(None, 0.0)] + [(tau, b) for tau in TAU_U for b in BS]
    rows = []
    for tau, b in sets:
        off = np.zeros(n) if tau is None else b * U[tau]
        ch = simulate(beh0, side[None], contrast, off[None], rng)[0]
        if tau is not None:
            meta[f"var_ratio_tau{tau}_b{b:g}"] = signed_error_var(ch, side, tr) / v0
        T = task_targets(dict(pre, choice=ch), rng, N_PSEUDO)
        prior_all = np.vstack([prior, bayes_optimal_prior(T["side_all"][1:])])
        sel = select(side, contrast, ch, prior, tr, folds, cand)
        k_full = int(select(side, contrast, ch, prior, tr, full, cand)[0])
        Z, cm = selected_latents(T["side_all"], T["choice_all"], prior_all, tr, sel, cand=cand)
        offd = np.zeros((N_DONORS, n)) if tau is None else b * np.stack([ar1(n, tau, rng) for _ in range(N_DONORS)])
        chd = simulate(beh0, np.tile(side, (N_DONORS, 1)), contrast, offd, rng)
        Zd, _ = selected_latents(np.tile(side, (N_DONORS, 1)), chd, np.tile(prior, (N_DONORS, 1)), tr, sel, cand=cand)
        Zf, _ = selected_latents(side, ch, prior[None], tr, sel, reverse=True, cand=cand)
        Zall = np.concatenate([Z, Zd, Zf], 0)
        h_sel = _z(selected_latents(side, ch, prior[None], tr, np.array([k_full]), cand=cand)[0][0, :, 0])
        h_short = _z(exp_memory(ch, 2)[tr])
        s_lat = None if tau is None else _z(U[tau][tr])
        conds = []
        if tau is None:
            conds.append(("null", {}, 0.0, 0.0))
            for a in AMPS_H:
                conds.append(("H_sel", {"h": (a, h_sel)}, 0.0, a))
                conds.append(("H_short", {"h": (a, h_short)}, 0.0, a))
        else:
            for a in AMPS_S:
                conds.append(("S", {"s": (a, s_lat)}, a, 0.0))
            if (tau, b) == (SH[0], SH[2]):
                conds.append(("SH", {"s": (SH[1], s_lat), "h": (SH[3], h_sel)}, SH[1], SH[3]))
        Fl = []
        for _, pl, _, _ in conds:
            X = Fr.copy()
            for a, lat in pl.values():
                X += a * lat[:, None] * vdir[None]
            Fl.append(X)
        for P, D in Ds.items():
            res = j0(Fl, Zall, cm, D, folds)
            for (name, _, a_s, a_h), jv in zip(conds, res):
                real, pseudo, don, fut = jv[0], jv[1:N_PSEUDO + 1], jv[N_PSEUDO + 1:N_PSEUDO + 1 + N_DONORS], jv[-1]
                rows.append({"condition": name, "tau_u": np.nan if tau is None else tau, "b": b,
                             "a": a_s if name in ("S", "SH") else a_h, "a_h": a_h, "period": P, "real": float(real),
                             "rank_pseudo": rank(real, pseudo), "corr_pseudo": float(real - np.median(pseudo)),
                             "rank_swap": rank(real, don), "corr_swap": float(real - np.median(don)),
                             "future": float(fut), "delta": float(real - fut)})
    return rows, meta


# ============================================================================ A28 real data
def real_pair(pre: dict, rng: np.random.Generator, donors: list[tuple[str, dict]], periods=PERIODS) -> list[dict]:
    """Pass the A23 seed as rng (reproduces A23's pseudo-sessions); donors as A24 (other mice, same sequence)."""
    cand = candidate_table()
    side = np.asarray(pre["side"], float)
    contrast = np.asarray(pre["contrast"], float)
    prior = np.asarray(pre["prior"], float)
    choice = np.asarray(pre["choice"], float)
    T = task_targets(pre, rng, N_PSEUDO)
    tr = T["tr"]
    folds = folds_for(len(tr))
    prior_all = np.vstack([prior, bayes_optimal_prior(T["side_all"][1:])])
    sel = select(side, contrast, choice, prior, tr, folds, cand)
    Z, cm = selected_latents(T["side_all"], T["choice_all"], prior_all, tr, sel, cand=cand)
    Zf, _ = selected_latents(side, choice, prior[None], tr, sel, reverse=True, cand=cand)
    F = features(pre, tr)[tr]
    Ds = designs(pre, tr, periods)
    out = {P: {} for P in periods}
    for P, D in Ds.items():
        (jv,) = j0([F], np.concatenate([Z, Zf], 0), cm, D, folds)
        out[P].update(real=float(jv[0]), rank_pseudo=rank(jv[0], jv[1:-1]), corr_pseudo=float(jv[0] - np.median(jv[1:-1])),
                      future=float(jv[-1]), delta=float(jv[0] - jv[-1]))
    # swap donors (A24): on the trials both sessions have; selection redone when the trial set changes
    sw = {P: [] for P in periods}
    for dkey, dpre in donors:
        nb = len(dpre["side"])
        trd = tr[tr < nb]
        if len(trd) < 200:
            continue
        nn = int(trd[-1]) + 1
        if not np.array_equal(np.asarray(dpre["side"], float)[:nn], side[:nn]):
            raise ValueError(f"donor {dkey}: stimulus sequence differs")
        if len(trd) == len(tr):
            fd, seld = folds, sel
        else:
            fd = folds_for(len(trd))
            seld = select(side[:nn], contrast[:nn], choice[:nn], prior[:nn], trd, fd, cand)
        Zs, cms = selected_latents(np.tile(side[:nn], (2, 1)),
                                   np.vstack([choice[:nn], np.asarray(dpre["choice"], float)[:nn]]),
                                   np.tile(prior[:nn], (2, 1)), trd, seld, cand=cand)
        Fd = features(pre, trd)[trd]
        Dd = designs(pre, trd, periods)
        for P in periods:
            (jv,) = j0([Fd], Zs, cms, Dd[P], fd)
            sw[P].append((jv[0], jv[1]))
    rows = []
    for P in periods:
        r = {"period": P, **out[P], "n_donors": len(sw[P])}
        if sw[P]:
            a = np.array(sw[P])
            r["rank_swap"] = float(0.5 - (1 + np.sum(a[:, 1] >= a[:, 0])) / (1 + len(a)))
            r["corr_swap"] = float(np.median(a[:, 0] - a[:, 1]))
            r["c_swap"] = float((np.sum(a[:, 1] < a[:, 0]) - np.sum(a[:, 1] > a[:, 0])) / (2 * len(a)))  # centred, null mean 0 (A24 note)
        rows.append(r)
    return rows
