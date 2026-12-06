"""A26 (exploratory; AMENDMENTS.md A26): movement- and arousal-adjusted J0.

Per-trial covariates from video-derived and behavioural data (windows relative to stimulus onset: pre -0.6 to -0.1 s,
iti -2.6 to -0.6 s): motion energy (pre, iti), pupil diameter (pre), lick counts (pre, iti), signed wheel velocity
(pre, iti), unsigned wheel speed (pre, iti; A24) and the previous trial's log reaction time (A24). Missing-data rules
are those of the A26 specification. The adjusted J0 removes the covariates inside each training fold (standardised with
training-fold statistics, coefficients fitted on training trials, jointly with A23's cosine drift basis), from the
features and the latents alike. No function here reads files except load_session_files (given explicit paths).
"""
from __future__ import annotations

import glob
from pathlib import Path

import numpy as np
import pandas as pd

from .a21 import _detrend_fold, _trial_minutes
from .a22 import features, task_targets
from .a23 import _take, candidate_table, neural_ll
from .a24 import _bin_mean
from .j0fast import folds_for, rank, select, selected_latents
from .prior import bayes_optimal_prior
from .slowstate import designs
from .slowmode import bin_centres

PRE, ITI = (-0.6, -0.1), (-2.6, -0.6)
MIN_FRAC_FRAMES = 0.5
MAX_LEN_MISMATCH = 0.01
GROUPS = {"me": ("me_pre", "me_iti"), "pupil": ("pupil_pre",), "licks": ("lick_pre", "lick_iti"),
          "wheel_signed": ("wvel_pre", "wvel_iti"), "base": ("wspeed_pre", "wspeed_iti", "prev_log_rt")}


def _latest(session_path: Path, name: str):
    """The file in alf/ or its newest revision folder (#YYYY-MM-DD#)."""
    hits = sorted(glob.glob(str(session_path / "alf" / name)) + glob.glob(str(session_path / "alf" / "#*#" / name)))
    if not hits:
        return None
    rev = [h for h in hits if "#" in Path(h).parent.name]
    return Path(sorted(rev)[-1] if rev else hits[0])


def load_session_files(session_path: Path) -> dict:
    out = {}
    for side in ("left", "right"):
        me, t, fe = (_latest(session_path, f"{side}Camera.ROIMotionEnergy.npy"),
                     _latest(session_path, f"_ibl_{side}Camera.times.npy"),
                     _latest(session_path, f"_ibl_{side}Camera.features.pqt"))
        out[side] = {"me": None if me is None else np.load(me), "t": None if t is None else np.load(t),
                     "feat": None if fe is None else pd.read_parquet(fe)}
    lk = _latest(session_path, "licks.times.npy")
    wp, wt = _latest(session_path, "_ibl_wheel.position.npy"), _latest(session_path, "_ibl_wheel.timestamps.npy")
    out["licks"] = None if lk is None else np.load(lk)
    out["wheel"] = None if (wp is None or wt is None) else (np.load(wt), np.load(wp))
    return out


def _frame_window_mean(t, x, starts, stops):
    """Mean of x over frames with t in [start, stop); NaN if fewer than MIN_FRAC_FRAMES of the expected frames are
    finite."""
    fps = 1.0 / np.median(np.diff(t))
    lo, hi = np.searchsorted(t, starts), np.searchsorted(t, stops)
    fin = np.isfinite(x)
    cs, cn = np.r_[0.0, np.cumsum(np.where(fin, x, 0.0))], np.r_[0, np.cumsum(fin)]
    n = cn[hi] - cn[lo]
    need = MIN_FRAC_FRAMES * (stops - starts) * fps
    return np.where(n >= need, (cs[hi] - cs[lo]) / np.maximum(n, 1), np.nan)


def covariates(pre: dict, files: dict) -> tuple[pd.DataFrame, dict]:
    """Per-trial covariate table (n_trials rows; NaN where missing) and an availability record."""
    s = np.asarray(pre["stimOn_times"], float)
    n = len(s)
    cov, av = {}, {}
    cam = None
    for side in ("left", "right"):
        c = files.get(side) or {}
        if c.get("me") is not None and c.get("t") is not None:
            lm, lt = len(c["me"]), len(c["t"])
            if abs(lm - lt) <= MAX_LEN_MISMATCH * max(lm, lt):
                cam = (side, c)
                break
            av[f"{side}_len_mismatch"] = (lm, lt)
    av["camera"] = None if cam is None else cam[0]
    if cam is not None:
        side, c = cam
        k = min(len(c["me"]), len(c["t"]))
        t, me = np.asarray(c["t"][:k], float), np.asarray(c["me"][:k], float)
        for w, (a, b) in (("pre", PRE), ("iti", ITI)):
            cov[f"me_{w}"] = _frame_window_mean(t, me, s + a, s + b)
        fe = c.get("feat")
        if fe is not None and "pupilDiameter_smooth" in fe and len(fe) >= k * (1 - MAX_LEN_MISMATCH):
            pup = np.asarray(fe["pupilDiameter_smooth"], float)[:k]
            cov["pupil_pre"] = _frame_window_mean(t[:len(pup)], pup, s + PRE[0], s + PRE[1])
            av["pupil"] = True
        else:
            av["pupil"] = False
    if files.get("licks") is not None:
        lk = np.sort(np.asarray(files["licks"], float))
        for w, (a, b) in (("pre", PRE), ("iti", ITI)):
            cov[f"lick_{w}"] = (np.searchsorted(lk, s + b) - np.searchsorted(lk, s + a)).astype(float)
    if files.get("wheel") is not None:
        wt, wp = (np.asarray(x, float) for x in files["wheel"])
        for w, (a, b) in (("pre", PRE), ("iti", ITI)):
            cov[f"wvel_{w}"] = (np.interp(s + b, wt, wp) - np.interp(s + a, wt, wp)) / (b - a)
    tb = bin_centres(pre)
    ws = np.asarray(pre["wheel_speed"], float)
    for w, (a, b) in (("pre", PRE), ("iti", ITI)):
        cov[f"wspeed_{w}"] = _bin_mean(tb, ws, s + a, s + b)
    rt = np.asarray(pre["firstMovement_times"], float) - s
    cov["prev_log_rt"] = np.r_[np.nan, np.log(np.clip(rt, 0.05, 30.0))[:-1]]
    df = pd.DataFrame({k: np.asarray(v, float) for k, v in cov.items()}, index=np.arange(n))
    for g, cols in GROUPS.items():
        av[g] = all(c in df for c in cols)
    av["all_four"] = all(av[g] for g in ("me", "pupil", "licks", "wheel_signed"))
    return df, av


def j0_perfold(F: np.ndarray, Z: np.ndarray, colmap: np.ndarray, C: np.ndarray, X: np.ndarray | None, folds):
    """J0 (m,) with the cosine design C and, if X is given, covariates X (n, q) standardised with training-fold
    statistics and removed with C inside each training fold (features and latents alike)."""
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
            D = np.column_stack([C, (X - mu) / sd])
        _, te[f], _, te0[f] = neural_ll(_detrend_fold(F, D, a), _detrend_fold(Zf, D, a), a, b)
    te = te.reshape(len(folds), m, K)
    n_test = int(sum(len(b) for _, b in folds))
    return (_take(te, np.repeat(colmap[:, None], m, axis=1)) - te0[:, None]).sum(0) / n_test


def adjusted_pair(pre: dict, cov: pd.DataFrame, cols: list[str], rng: np.random.Generator,
                  donors: list[tuple[str, dict]]) -> dict:
    """Unadjusted and adjusted J0 on identical trials (A23 trials with every column in cols finite), against A23's
    pseudo-sessions (pass the A23 seed) and the A24 swap donors."""
    cand = candidate_table()
    side, contrast = np.asarray(pre["side"], float), np.asarray(pre["contrast"], float)
    prior, choice = np.asarray(pre["prior"], float), np.asarray(pre["choice"], float)
    T = task_targets(pre, rng, 100)
    tr0 = T["tr"]
    Xall = cov[cols].to_numpy(float) if cols else np.zeros((len(side), 0))
    ok = np.isfinite(Xall[tr0]).all(1)
    tr = tr0[ok]
    out = {"n_trials_a23": int(len(tr0)), "n_trials": int(len(tr)), "n_cov": len(cols)}
    if len(tr) < 200:
        return {**out, "skipped": True}
    folds = folds_for(len(tr))
    prior_all = np.vstack([prior, bayes_optimal_prior(T["side_all"][1:])])
    sel = select(side, contrast, choice, prior, tr, folds, cand)
    Z, cm = selected_latents(T["side_all"], T["choice_all"], prior_all, tr, sel, cand=cand)
    F = features(pre, tr)[tr]
    C = designs(pre, tr, (20.0,))[20.0]
    X = Xall[tr]
    for v, XX in (("unadj", None), ("adj", X)):
        j = j0_perfold(F, Z, cm, C, XX, folds)
        out[f"{v}_real"] = float(j[0])
        out[f"{v}_rank_pseudo"] = rank(j[0], j[1:])
        out[f"{v}_corr_pseudo"] = float(j[0] - np.median(j[1:]))
    sw = {"unadj": [], "adj": []}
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
        Cd = designs(pre, trd, (20.0,))[20.0]
        for v, XX in (("unadj", None), ("adj", Xall[trd])):
            j = j0_perfold(Fd, Zs, cms, Cd, XX, fd)
            sw[v].append((j[0], j[1]))
    out["n_donors"] = len(sw["adj"])
    for v in ("unadj", "adj"):
        if sw[v]:
            a = np.array(sw[v])
            out[f"{v}_rank_swap"] = float(0.5 - (1 + np.sum(a[:, 1] >= a[:, 0])) / (1 + len(a)))
            out[f"{v}_corr_swap"] = float(np.median(a[:, 0] - a[:, 1]))
            out[f"{v}_c_swap"] = float((np.sum(a[:, 1] < a[:, 0]) - np.sum(a[:, 1] > a[:, 0])) / (2 * len(a)))
    return out
