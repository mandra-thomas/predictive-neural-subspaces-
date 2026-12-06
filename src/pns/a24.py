"""A24 (exploratory; AMENDMENTS.md A24): robustness of A23's J0, written after two outside reviews of A23.

J0 is the held-out activity log-likelihood of the latent selected by the mouse's choices, minus that of no latent
(pns.a23). A23 judged it against pseudo-sessions whose choices are simulated from a stationary behaviour model, and its
gate rotated the activity in time, which breaks any slow trend shared by the choices and the activity. Two checks:

  swap      the session-swap null. All sessions of one stimulus sequence share the same sides and contrasts trial by
            trial, so another mouse's real choices on the same sequence are a null with real choice statistics (slow
            bias drift included) and identical stimuli. For each donor session (another mouse, same sequence) J0 is
            computed with the donor's choices in place of the real ones, on the trials both sessions have, with the
            same folds; the candidate is the one the REAL choices select in each training fold (as in A23). Because
            the donor's choices share the stimulus history, this null removes the part of J0 any mouse's choices on
            this sequence would give: it tests the mouse's OWN choice history beyond what the stimuli impose.
  control   movement and arousal covariates partialled out inside each training fold, from the activity and the
            latents alike, together with A23's slow cosine drift: mean wheel speed over the pre-stimulus window, mean
            wheel speed over the 2 s before it, and the previous trial's log reaction time. J0 is recomputed with and
            without them against A23's own 100 pseudo-sessions (same seed, so the uncontrolled J0 reproduces A23).

No function here reads files.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .a21 import EMBARGO_TRIALS, N_CHUNKS, N_FOLDS, _trial_minutes
from .a22 import features
from .a23 import _neural_folds, _setup, _take, candidate_table, choice_inputs, choice_ll, latents, stat_table
from .lagged import chunk_folds
from .slowmode import bin_centres
from .timescales import cosine_design, epoch_minutes

PRE_WIN = (-0.6, -0.1)        # pre-stimulus window (s from stimulus onset), as A22/A23
ITI_WIN = (-2.6, -0.6)        # the 2 s before it
COVARIATES = ("wheel_pre", "wheel_iti", "prev_log_rt")


# ============================================================================ covariates
def _bin_mean(t_bins: np.ndarray, x: np.ndarray, starts: np.ndarray, stops: np.ndarray) -> np.ndarray:
    """Mean of x over bins whose centre lies in [start, stop) for each trial; NaN where none."""
    lo = np.searchsorted(t_bins, starts, side="left")
    hi = np.searchsorted(t_bins, stops, side="left")
    cs = np.r_[0.0, np.cumsum(np.nan_to_num(x))]
    cn = np.r_[0, np.cumsum(np.isfinite(x))]
    n = cn[hi] - cn[lo]
    return np.where(n > 0, (cs[hi] - cs[lo]) / np.maximum(n, 1), np.nan)


def covariates(pre: dict) -> np.ndarray:
    """(n_trials, 3) wheel speed before the stimulus, wheel speed in the preceding 2 s, previous trial's log RT.
    Missing values are filled with the column median; columns are z-scored over all trials."""
    t = bin_centres(pre)
    w = np.asarray(pre["wheel_speed"], float)
    s = np.asarray(pre["stimOn_times"], float)
    rt = np.asarray(pre["firstMovement_times"], float) - s
    log_rt = np.log(np.clip(rt, 0.05, 30.0))
    prev = np.r_[np.nan, log_rt[:-1]]
    X = np.column_stack([_bin_mean(t, w, s + PRE_WIN[0], s + PRE_WIN[1]),
                         _bin_mean(t, w, s + ITI_WIN[0], s + ITI_WIN[1]), prev])
    med = np.nanmedian(X, 0)
    X = np.where(np.isfinite(X), X, med[None])
    sd = X.std(0)
    return (X - X.mean(0)) / np.where(sd > 1e-12, sd, 1.0)


# ============================================================================ J0 from fold-wise likelihoods
def j0_from(ch_tr_real: np.ndarray, nr_te: np.ndarray, nr_te0: np.ndarray, n_test: int) -> np.ndarray:
    """J0 (m,) with the candidate selected per fold on the REAL choices (ch_tr_real (F, K)), as pns.a23.summarise."""
    sel = np.repeat(ch_tr_real.argmax(-1)[:, None], nr_te.shape[1], axis=1)       # (F, m)
    return (_take(nr_te, sel) - nr_te0[:, None]).sum(0) / n_test


def raw_gain_best(nr_tr: np.ndarray, nr_te: np.ndarray, nr_te0: np.ndarray, n_test: int) -> np.ndarray:
    """'size' (m,): held-out gain of the latent selected on activity in each training fold, over no latent."""
    return (_take(nr_te, nr_tr.argmax(-1)) - nr_te0[:, None]).sum(0) / n_test


# ============================================================================ control
def control_session(pre: dict, rng: np.random.Generator, n_pseudo: int = 100) -> pd.DataFrame:
    """J0 and size with and without the movement/arousal covariates, against A23's pseudo-sessions (pass the A23
    seed). Rows: stat in {J0, size} x version in {a23, control}, with pns.a23.stat_table columns."""
    T, cand, Z, C, folds, ch_tr, ch_te, k_beh = _setup(pre, rng, n_pseudo)
    tr = T["tr"]
    n_test = int(sum(len(b) for _, b in folds))
    F = features(pre, tr)[tr]
    Cc = np.column_stack([C, covariates(pre)[tr]])
    rows = []
    for version, D in (("a23", C), ("control", Cc)):
        (nr_tr, nr_te, nr_te0), = _neural_folds([F], Z, D, folds)
        st = {"J0": j0_from(ch_tr[:, 0], nr_te, nr_te0, n_test), "size": raw_gain_best(nr_tr, nr_te, nr_te0, n_test)}
        rows.append(stat_table(st).assign(version=version))
    return pd.concat(rows, ignore_index=True)


# ============================================================================ swap
def swap_session(pre: dict, donors: list[tuple[str, dict]]) -> pd.DataFrame:
    """J0 with the real choices and with each donor's choices (same stimulus sequence, another mouse), on the
    analysed trials that both sessions have. One row per donor: real, donor, n_trials."""
    cand = candidate_table()
    side = np.asarray(pre["side"], float)
    choice = np.asarray(pre["choice"], float)
    mask = np.asarray(pre["mask"], bool)
    win = np.asarray(pre["win_pre_stim"], float)
    idx = np.arange(len(side))
    tr_all = idx[mask & np.isfinite(win).all(1) & (idx >= 30)]
    tmin_all = _trial_minutes(pre)
    _, _, t0, length = epoch_minutes(pre)
    out = []
    for dkey, dpre in donors:
        nb = len(dpre["side"])
        if not np.array_equal(dpre["side"][: min(nb, len(side))], side[: min(nb, len(side))]):
            raise ValueError(f"donor {dkey}: stimulus sequence differs")
        tr = tr_all[tr_all < nb]
        if len(tr) < 200:
            continue
        n = int(tr[-1]) + 1
        side_all = np.vstack([side[:n], side[:n]])
        choice_all = np.vstack([choice[:n], np.asarray(dpre["choice"], float)[:n]])
        prior = np.asarray(pre["prior"], float)[tr]
        Z = latents(side_all, choice_all, np.vstack([prior, prior]), tr, cand)
        Tl = {"tr": tr, "side_all": side_all, "choice_all": choice_all}
        sub = {k: (np.asarray(pre[k])[:n] if np.ndim(pre[k]) and len(pre[k]) == len(side) else pre[k])
               for k in ("side", "contrast")}
        y, P = choice_inputs(sub, Tl)
        folds = chunk_folds(len(tr), N_CHUNKS, N_FOLDS, EMBARGO_TRIALS)
        ch_tr, _ = choice_ll(Z[:1], y[:1], P[:1], folds)
        C = cosine_design(tmin_all[tr], t0, length)
        F = features(pre, tr)[tr]
        (nr_tr, nr_te, nr_te0), = _neural_folds([F], Z, C, folds)
        n_test = int(sum(len(b) for _, b in folds))
        j = j0_from(ch_tr[:, 0], nr_te, nr_te0, n_test)
        out.append({"donor": dkey, "real": float(j[0]), "donor_j0": float(j[1]), "n_trials": int(len(tr))})
    return pd.DataFrame(out)
