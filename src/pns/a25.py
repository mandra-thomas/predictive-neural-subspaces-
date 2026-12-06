"""A25 (exploratory; AMENDMENTS.md A25): is the drop in elapsed-time decoding in the strict stable-unit subset a
matter of unit count or of which units are kept?

A13/A14 found that in the 5 original MOs sessions with >= 20 units stable in both firing rate (A12 rule) and spike
amplitude (|Spearman(amplitude, time)| < 0.5), the 30 s subspace decodes elapsed time with R^2 0.49 against 0.73 with
all units, and PCA falls similarly. Here the stable subset is compared with random subsets of exactly the same size
drawn (a) from all units, (b) from rate-stable units only, (c) from the units that are not stable in both. Each subset
goes through the registered pipeline unchanged (pns.pipeline.fit_session, d = 5, then the registered continuous-target
decoder for elapsed time). No function here reads files.
"""
from __future__ import annotations

import numpy as np

from .decode import r2_cv
from .lagged import chunk_folds
from .pipeline import fit_session, session_S
from .transform import ZScore


def subset(pre: dict, sel: np.ndarray) -> dict:
    """The session restricted to the units in the boolean or index array sel (counts and every trial window)."""
    q = dict(pre)
    q["counts"] = pre["counts"][:, sel]
    for k in [k for k in q if k.startswith("win_")]:
        q[k] = q[k][..., sel]
    return q


def elapsed_scores(pre: dict, cfg: dict, rng: np.random.Generator, d: int = 5) -> dict:
    """Elapsed-time R^2 from the longest-lag RRR subspace and from PCA, as the registered decode_session."""
    fits, *_ = fit_session(pre, cfg, d, rng)
    Z = ZScore(fits["z_mu"], fits["z_sd"]).transform(session_S(pre))
    e = pre["edges"]
    y = 0.5 * (e[:-1] + e[1:]) - e[0]
    ok = np.flatnonzero(np.asarray(pre["valid"], bool))
    folds = chunk_folds(len(ok), cfg["cv"]["n_chunks_continuous"], cfg["cv"]["n_folds"], cfg["cv"]["embargo_bins"])
    long_ = int(fits["lags"][-1])
    return {name: float(r2_cv(Z[ok] @ V, y[ok], folds, cfg["decode"]["ridge_alpha"]))
            for name, V in ((f"rrr_{long_}", fits[f"Vin_full_{long_}"]), ("pca", fits["V_pca"]))}


def draws(pool: np.ndarray, n: int, k: int, rng: np.random.Generator) -> list[np.ndarray]:
    """k random subsets of size n from the unit indices in pool (empty if the pool is too small)."""
    pool = np.asarray(pool)
    return [] if len(pool) < n else [np.sort(rng.choice(pool, n, replace=False)) for _ in range(k)]
