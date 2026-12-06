"""Fast J0 (used by A26 to A28): the A23 statistic J0 computed only for the candidates the choices select.

J0 = held-out activity log-likelihood of the latent selected, in each training fold, by the choice model on the
"own" choices (pns.a23), minus that of no latent, in nats per held-out trial, for every row of a latent stack (row 0
the own sequence; further rows pseudo-sessions, donors or time-reversed latents evaluated with the SAME candidate
formula). A23 fits all 352 candidates to the activity; J0 needs only the (at most 5) selected ones, so this is much
cheaper and gives identical values (tests/test_j0fast.py; checked against stored A23 results).

Also: time-reversed latents. A latent built from trials AFTER t (the same exponential or Bayesian rule run backwards
in time) cannot be a memory; a slow state shared by activity and choices is symmetric in time, a history
representation is not. No function here reads files.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .a21 import EMBARGO_TRIALS, N_CHUNKS, N_FOLDS
from .a22 import _psych_design, _psych_levels
from .a23 import _neural_folds, _take, candidate_table, choice_ll, latents
from .lagged import chunk_folds
from .prior import bayes_optimal_prior


def folds_for(n: int):
    return chunk_folds(n, N_CHUNKS, N_FOLDS, EMBARGO_TRIALS)


def choice_design(side: np.ndarray, contrast: np.ndarray, choice: np.ndarray, tr: np.ndarray):
    """0/1 choices (n_tr,) and psychometric indicators (n_tr, k) for one sequence, as pns.a23.choice_inputs."""
    cmag = np.nan_to_num(np.asarray(contrast, float))
    signed = np.asarray(side, float) * cmag
    P = _psych_design(signed[None], _psych_levels(signed))[0][tr]
    return (np.asarray(choice, float)[tr] > 0).astype(float), P


def select(side, contrast, choice, prior, tr, folds, cand: pd.DataFrame | None = None) -> np.ndarray:
    """Candidate index selected in each training fold by the choice model on these choices (F,)."""
    cand = candidate_table() if cand is None else cand
    Z = latents(np.asarray(side, float)[None], np.asarray(choice, float)[None],
                np.asarray(prior, float)[tr][None], tr, cand)
    y, P = choice_design(side, contrast, choice, tr)
    ch_tr, _ = choice_ll(Z, y[None], P[None], folds)
    return ch_tr[:, 0].argmax(-1)


def selected_latents(side_all, choice_all, prior_all, tr, sel, reverse: bool = False, cand=None):
    """Latents (m, n_tr, k) of the selected candidates only, and the fold -> column map (F,). prior_all (m, n) is
    used for the 'ideal' candidate; with reverse, every rule runs backwards in time (trials after t)."""
    cand = candidate_table() if cand is None else cand
    ks = np.unique(sel)
    sub = cand.iloc[ks].reset_index(drop=True)
    side_all, choice_all = np.atleast_2d(side_all).astype(float), np.atleast_2d(choice_all).astype(float)
    if reverse:
        n = side_all.shape[1]
        sr, cr = side_all[:, ::-1], choice_all[:, ::-1]
        pr = bayes_optimal_prior(sr) if (sub.family == "ideal").any() else np.zeros_like(sr)
        trr = (n - 1 - tr)[::-1]
        Z = latents(sr, cr, np.atleast_2d(pr)[:, trr], trr, sub)[:, ::-1]
    else:
        Z = latents(side_all, choice_all, np.atleast_2d(prior_all)[:, tr], tr, sub)
    colmap = np.searchsorted(ks, sel)
    return Z, colmap


def j0(F_list, Z, colmap, D, folds) -> list[np.ndarray]:
    """J0 (m,) for each feature matrix in F_list (n_tr, p), latents Z (m, n_tr, k), detrend design D (n_tr, q)."""
    n_test = int(sum(len(b) for _, b in folds))
    out = []
    for nr_tr, nr_te, nr_te0 in _neural_folds(list(F_list), Z, D, folds):
        sel = np.repeat(colmap[:, None], nr_te.shape[1], axis=1)
        out.append((_take(nr_te, sel) - nr_te0[:, None]).sum(0) / n_test)
    return out


def rank(real: float, null: np.ndarray) -> float:
    """0.5 minus the one-sided p of real against null (A22 revised score)."""
    null = np.asarray(null, float)
    return 0.5 - (1 + np.sum(null >= real)) / (1 + len(null))
