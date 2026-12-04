"""A21 (post hoc relative to the registered study; prospectively documented): redesigned horizon test.

Pieces (see AMENDMENTS.md, A21, and reports/overnight_plan_2026-12-03.md):
  nuisance_residualize   remove slow (cosine, periods >= 20 min) and trial-locked (event GLM) components from the
                         continuous bins and, with the same coefficients, from the trial windows
  objectives             O-RRR (registered lagged RRR, variance-ranked), O-RRR-nr (the same on nuisance-removed data),
                         O-CCA-nr (lagged ridge canonical correlation on nuisance-removed data, ranked by persistence)
  targets                prior (Bayes-optimal), block_resid (block probability minus a linear function of the last 6
                         sides), hist6 (mean of the last 6 sides), side (current side, AUC gained over a choice model)
  decoders / metrics     D0 registered (ridge, 5 contiguous folds); D1 chunked (20 contiguous chunks round-robin into
                         5 folds, 3-trial embargo, features detrended on a cosine basis fitted on training trials);
                         D2 fold-centred correlation (D1 predictions, correlation after centring each fold);
                         CAP cross-fitted coding-direction capture (D1 folds and detrending)
  analyse_session        everything for one session, with pseudo-session targets shared across objectives, horizons
                         and metrics; returns per-lag scores and per-target horizon slopes (real and every pseudo)

No function here reads files. Real-data use is governed by the A21 pre-registration.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .decode import _standardize, auc_score, logistic_fit, r2_cv
from .geometry import cov_matched_random, orth
from .lagged import chunk_folds, contiguous_folds, lagged_pairs, purged_folds
from .pipeline import EVENTS, _event_design
from .prior import bayes_optimal_prior, pseudo_sides
from .rrr import RidgePath, pca_basis
from .timescales import cosine_design, epoch_minutes
from .transform import ZScore, sqrt_counts

LAGS = [1, 2, 4, 8, 16, 30, 60, 120, 240, 480]          # 0.5 s ... 4 min (bins of 0.5 s)
SLOPE_LAGS = [1, 2, 4, 8, 16, 30, 60, 120]              # 0.5 s ... 60 s: the primary slope range
ALPHA_LAGS = [1, 4, 16, 60]                             # ridge multiplier chosen over the registered lags (D4 rule)
RRR_ALPHAS = np.logspace(-3, 3, 13)                     # registered grid
CCA_ALPHAS = np.logspace(-3, 1, 9)
D = 5
N_PSEUDO = 100
HIST_K = 6
N_CHUNKS, N_FOLDS, EMBARGO_TRIALS = 20, 5, 3
RIDGE_DEC = 1.0                                         # registered decoder ridge
# In-fold detrend ridge on the cosine coefficients (fix of 4 December 2026, post hoc). The A21 confirmatory run used
# an unpenalised fit (0.0), which extrapolates when decoded trials stop minutes before the end of the recording epoch
# that the cosine basis spans (AMENDMENTS.md, A21 result note, deviation 2). Set to 0.0 to reproduce the committed
# results_a21_* outputs; 1.0 matches the nuisance-removal ridge.
DETREND_RIDGE = 1.0
C_LOGIT = 1.0                                           # registered logistic C
# Per-fold feature scaling (fix of 4 December 2026, post hoc). "all": centre on the training trials, scale by the SD
# over every analysed trial (unsupervised, no label information). "train": scale by the training-fold SD, as in the
# A21 confirmatory run; a subspace feature that is nearly constant in a training fold then has inflated held-out
# values (test/train SD ratios up to 50 in pool pair a7763417 MV, R^2 -14 at 0.5 s). Set to "train" (and
# DETREND_RIDGE to 0.0) to reproduce the committed results_a21_* outputs.
FOLD_SCALE = "all"
OBJECTIVES = ("rrr", "rrr_nr", "cca_nr")
R2_TARGETS = ("prior", "block_resid", "hist6")
R2_METRICS = ("D0", "D1", "D2", "CAP")


# ============================================================================ nuisance removal
def nuisance_design(pre: dict, times_s: np.ndarray) -> np.ndarray:
    """Cosine basis of elapsed time (periods >= 20 min, over the valid epoch) and the A11 event design."""
    _, _, t0, length = epoch_minutes(pre)
    C = cosine_design(np.asarray(times_s, float) / 60.0, t0, length)
    events = {e: np.asarray(pre[e], dtype=float) for e in EVENTS}
    return np.hstack([C, _event_design(np.asarray(times_s, float), events)])


def nuisance_residualize(pre: dict, cfg: dict, ridge: float = 1.0) -> tuple[np.ndarray, dict, float]:
    """Residual sqrt counts after removing the nuisance design (ridge fit on valid bins). The same coefficients are
    applied to each trial window, with the design evaluated at the window centre. Uses no task labels."""
    edges = pre["edges"]
    centres = 0.5 * (edges[:-1] + edges[1:])
    valid = np.asarray(pre["valid"], bool)
    S = sqrt_counts(pre["counts"])
    Dm = nuisance_design(pre, centres)
    dm, sm = Dm[valid].mean(0), S[valid].mean(0)
    Dc, Sc = Dm[valid] - dm, S[valid] - sm
    beta = np.linalg.solve(Dc.T @ Dc + ridge * np.eye(Dm.shape[1]), Dc.T @ Sc)
    S_nr = S - (Dm - dm) @ beta
    win = {}
    for name, spec in cfg["windows"].items():
        ev_t = np.asarray(pre[spec["event"]], float) + 0.5 * (spec["win"][0] + spec["win"][1])
        W = sqrt_counts(pre[f"win_{name}"])
        ok = np.isfinite(ev_t)
        Dw = np.zeros((len(ev_t), Dm.shape[1]))
        Dw[ok] = nuisance_design(pre, ev_t[ok])
        win[name] = W - (Dw - dm) @ beta
    r2 = float(1 - np.sum((Sc - Dc @ beta) ** 2) / np.sum(Sc ** 2))
    return S_nr, win, r2


# ============================================================================ objectives
def _inv_sqrt(C: np.ndarray) -> np.ndarray:
    w, V = np.linalg.eigh(C)
    return (V / np.sqrt(np.maximum(w, 1e-12))) @ V.T


def cca_fit(X: np.ndarray, Y: np.ndarray, d: int, alpha: float):
    """Ridge CCA between X (n, p) and Y (n, q). lambda = alpha * tr(C) / p on each side.
    Returns (A, B, canonical correlations, x mean, y mean); A and B are the (unnormalised) canonical weights."""
    xm, ym = X.mean(0), Y.mean(0)
    Xc, Yc = X - xm, Y - ym
    n = len(X)
    Cxx, Cyy, Cxy = Xc.T @ Xc / n, Yc.T @ Yc / n, Xc.T @ Yc / n
    Cxx = Cxx + alpha * np.trace(Cxx) / Cxx.shape[0] * np.eye(Cxx.shape[0])
    Cyy = Cyy + alpha * np.trace(Cyy) / Cyy.shape[0] * np.eye(Cyy.shape[0])
    Wx, Wy = _inv_sqrt(Cxx), _inv_sqrt(Cyy)
    U, s, Vt = np.linalg.svd(Wx @ Cxy @ Wy)
    return Wx @ U[:, :d], Wy @ Vt[:d].T, s[:d], xm, ym


def _heldout_cc(Xte, Yte, A, B, xm, ym) -> float:
    a, b = (Xte - xm) @ A, (Yte - ym) @ B
    a, b = a - a.mean(0), b - b.mean(0)
    den = np.sqrt((a ** 2).sum(0) * (b ** 2).sum(0))
    return float(np.mean(np.where(den > 0, (a * b).sum(0) / np.where(den > 0, den, 1), 0.0)))


def select_alpha(Z: np.ndarray, valid: np.ndarray, kind: str, d: int, cfg: dict) -> float:
    """One ridge multiplier per session shared by all horizons (D4 rule), chosen over ALPHA_LAGS with purged
    contiguous folds. kind 'rrr': held-out rank-d R^2 (z-scoring per fold as registered); 'cca': held-out mean
    canonical correlation of the top d pairs."""
    nf, emb = cfg["cv"]["n_folds"], cfg["cv"]["embargo_bins"]
    grid = RRR_ALPHAS if kind == "rrr" else CCA_ALPHAS
    scores = np.zeros((len(ALPHA_LAGS), len(grid)))
    for li, lag in enumerate(ALPHA_LAGS):
        i, j = lagged_pairs(len(Z), lag, valid)
        if kind == "rrr":
            sse, sst = np.zeros(len(grid)), 0.0
        for tr, te in purged_folds(i, j, nf, emb):
            if len(te) == 0 or len(tr) < 10:
                continue
            Xtr, Ytr, Xte, Yte = Z[i[tr]], Z[j[tr]], Z[i[te]], Z[j[te]]
            if kind == "rrr":
                path = RidgePath(Xtr, Ytr)
                sst += np.sum((Yte - Ytr.mean(0)) ** 2)
                for ai, a in enumerate(grid):
                    sse[ai] += np.sum((Yte - path.rrr(path.lam(a), d).predict(Xte)) ** 2)
            else:
                for ai, a in enumerate(grid):
                    A, B, _, xm, ym = cca_fit(Xtr, Ytr, d, a)
                    scores[li, ai] += _heldout_cc(Xte, Yte, A, B, xm, ym) / nf
        if kind == "rrr":
            scores[li] = 1 - sse / sst
    return float(grid[int(np.argmax(scores.mean(0)))])


def fit_objective(Z: np.ndarray, valid: np.ndarray, lag: int, kind: str, d: int, alpha: float):
    """Readout basis (p, d), orthonormal, and the spectrum: RRR predicted-variance shares (of the future activity's
    total variance) or canonical correlations."""
    i, j = lagged_pairs(len(Z), lag, valid)
    X, Y = Z[i], Z[j]
    if kind == "rrr":
        path = RidgePath(X, Y)
        f = path.rrr(path.lam(alpha), d)
        Yhat = (X - f.xm) @ (f.B @ f.Vout)            # predicted future activity in the d output directions
        spec = np.sort(np.sum((Yhat - Yhat.mean(0)) ** 2, axis=0))[::-1] / np.sum((Y - Y.mean(0)) ** 2)
        return f.Vin, spec
    A, _, s, _, _ = cca_fit(X, Y, d, alpha)
    return orth(A), s


# ============================================================================ targets
def history_matrix(side: np.ndarray, tr: np.ndarray, k: int = HIST_K) -> np.ndarray:
    """(..., n_tr, k): sides on trials t-1 ... t-k for each selected trial t (requires t >= k)."""
    return np.stack([side[..., tr - j] for j in range(1, k + 1)], axis=-1)


def block_resid(p_left: np.ndarray, side: np.ndarray, tr: np.ndarray) -> np.ndarray:
    """Block probability minus its least-squares linear prediction from the last HIST_K sides (with intercept),
    fitted on the selected trials. p_left, side: (n,) or (m, n). Uses task variables only."""
    pl, sd = np.atleast_2d(p_left), np.atleast_2d(side)
    out = np.empty((pl.shape[0], len(tr)))
    for b in range(pl.shape[0]):
        H = np.column_stack([np.ones(len(tr)), history_matrix(sd[b], tr)])
        y = pl[b, tr]
        out[b] = y - H @ np.linalg.lstsq(H, y, rcond=None)[0]
    return out[0] if np.ndim(p_left) == 1 else out


def hist_mean(side: np.ndarray, tr: np.ndarray) -> np.ndarray:
    return history_matrix(side, tr).mean(-1)


# ============================================================================ decoders and metrics
def _detrend_fold(F: np.ndarray, C: np.ndarray, tr: np.ndarray, ridge: float | None = None) -> np.ndarray:
    """Remove, from every row of F, its fit on [1, C] estimated on rows tr only: ridge on the cosine coefficients
    (DETREND_RIDGE unless given; the intercept is not penalised), plain least squares if the ridge is 0."""
    ridge = DETREND_RIDGE if ridge is None else ridge
    H = np.column_stack([np.ones(len(C)), C])
    if ridge <= 0:
        beta = np.linalg.lstsq(H[tr], F[tr], rcond=None)[0]
    else:
        P = ridge * np.eye(H.shape[1])
        P[0, 0] = 0.0
        beta = np.linalg.solve(H[tr].T @ H[tr] + P, H[tr].T @ F[tr])
    return F - H @ beta


def _scale_fold(F: np.ndarray, tr: np.ndarray, te: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Training-centred features of the training and test rows, scaled per FOLD_SCALE."""
    m = F[tr].mean(0)
    s = (F if FOLD_SCALE == "all" else F[tr]).std(0)
    s = np.where(s < 1e-12, 1.0, s)
    return (F[tr] - m) / s, (F[te] - m) / s


def r2_family(F: np.ndarray, Y: np.ndarray, folds, C: np.ndarray, alpha: float = RIDGE_DEC) -> dict:
    """D1 (pooled out-of-fold R^2) and D2 (fold-centred correlation) for features F (n, k) and targets Y (n, m),
    with features detrended inside each training fold on the cosine basis C (n, c)."""
    n, m = Y.shape
    pred = np.full((n, m), np.nan)
    sse, sst = np.zeros(m), np.zeros(m)
    for tr, te in folds:
        Fd = _detrend_fold(F, C, tr)
        Xtr, Xte = _scale_fold(Fd, tr, te)
        ym = Y[tr].mean(0)
        k = Xtr.shape[1]
        W = np.linalg.solve(Xtr.T @ Xtr + alpha * np.eye(k), Xtr.T @ (Y[tr] - ym))
        p = Xte @ W + ym
        pred[te] = p
        sse += np.sum((Y[te] - p) ** 2, 0)
        sst += np.sum((Y[te] - ym) ** 2, 0)
    num, a2, b2 = np.zeros(m), np.zeros(m), np.zeros(m)
    for _, te in folds:
        pc, yc = pred[te] - pred[te].mean(0), Y[te] - Y[te].mean(0)
        num += (pc * yc).sum(0)
        a2 += (pc ** 2).sum(0)
        b2 += (yc ** 2).sum(0)
    with np.errstate(invalid="ignore", divide="ignore"):
        corr = np.where(a2 * b2 > 0, num / np.sqrt(a2 * b2), 0.0)
    return {"D1": 1 - sse / sst, "D2": corr}


def coding_directions(Wz: np.ndarray, Y: np.ndarray, folds, C: np.ndarray) -> list[np.ndarray]:
    """Per fold: unit-norm coding directions (p, m) of each target column, from the training trials of the
    activity Wz (n, p) detrended on [1, C] (fit on the training trials)."""
    out = []
    for tr, _ in folds:
        Wd = _detrend_fold(Wz, C, tr)[tr]
        Wd = Wd - Wd.mean(0)
        w = Wd.T @ (Y[tr] - Y[tr].mean(0))
        out.append(w / np.maximum(np.linalg.norm(w, axis=0, keepdims=True), 1e-12))
    return out


def capture(V: np.ndarray, dirs: list[np.ndarray]) -> np.ndarray:
    """Mean over folds of the squared norm of each direction's projection on the orthonormal basis V (p, k)."""
    return np.mean([np.sum((V.T @ w) ** 2, axis=0) for w in dirs], axis=0)


def auc_gain_cv(F: np.ndarray, y01: np.ndarray, cov: np.ndarray, folds, C: np.ndarray, base: float | None = None,
                c_logit: float = C_LOGIT) -> tuple[float, float]:
    """Mean per-fold AUC of [cov, F] minus that of [cov] alone (L2 logistic, registered C). Features detrended in
    each training fold on [1, C]. Returns (gain, base AUC); pass base to reuse the covariate-only AUC."""
    full, cov_only = [], []
    for tr, te in folds:
        ytr, yte = y01[tr], y01[te]
        if ytr.min() == ytr.max() or yte.min() == yte.max():
            continue
        Fd = _detrend_fold(F, C, tr)
        Xtr, Xte = _scale_fold(np.column_stack([cov, Fd]), tr, te)
        w, b = logistic_fit(Xtr, ytr, c_logit)
        full.append(auc_score(yte, Xte @ w + b))
        if base is None:
            c_tr, c_te = _standardize(cov[tr, None], cov[te, None])
            w0, b0 = logistic_fit(c_tr, ytr, c_logit)
            cov_only.append(auc_score(yte, c_te @ w0 + b0))
    if not full:
        return np.nan, np.nan
    b_auc = base if base is not None else float(np.mean(cov_only))
    return float(np.mean(full)) - b_auc, b_auc


# ============================================================================ session analysis
def _trial_minutes(pre: dict, event: str = "stimOn_times") -> np.ndarray:
    return np.asarray(pre[event], float) / 60.0


def _slope(values: np.ndarray, lags_s: np.ndarray) -> np.ndarray:
    """Least-squares slope of values (n_lags, m) on log2(lag seconds)."""
    x = np.log2(lags_s)
    x = x - x.mean()
    return (x[:, None] * (values - values.mean(0))).sum(0) / (x ** 2).sum()


def analyse_session(pre: dict, cfg: dict, rng: np.random.Generator, d: int = D, n_pseudo: int = N_PSEUDO,
                    lags: list[int] = LAGS) -> dict:
    """Fit every objective at every horizon, score every target and metric against shared pseudo-session targets.

    Returns {"scores": DataFrame (objective, lag, target, metric, real, null_median, null_q25, null_q75, p),
             "slopes": DataFrame (objective, target, metric, pseudo_id 0 = real, slope),
             "spectra": DataFrame (objective, lag, k, value), "meta": dict}.
    """
    bin_s = cfg["binning"]["bin_s"]
    valid = np.asarray(pre["valid"], bool)
    S = sqrt_counts(pre["counts"])
    T, p = S.shape
    if d >= p:
        raise ValueError(f"d={d} must be < units p={p}")
    S_nr, win_nr, nr_r2 = nuisance_residualize(pre, cfg)
    zs, zs_nr = ZScore.fit(S[valid]), ZScore.fit(S_nr[valid])
    Z, Z_nr = zs.transform(S), zs_nr.transform(S_nr)
    win_raw = {w: zs.transform(sqrt_counts(pre[f"win_{w}"])) for w in ("pre_stim", "post_stim")}
    win_n = {w: zs_nr.transform(win_nr[w]) for w in ("pre_stim", "post_stim")}

    # ---- objectives
    alpha = {"rrr": select_alpha(Z, valid, "rrr", d, cfg), "rrr_nr": select_alpha(Z_nr, valid, "rrr", d, cfg),
             "cca_nr": select_alpha(Z_nr, valid, "cca", d, cfg)}
    coords = {"rrr": "raw", "rrr_nr": "nr", "cca_nr": "nr"}
    bases, spec_rows = {}, []
    for obj in OBJECTIVES:
        Zo = Z if coords[obj] == "raw" else Z_nr
        for lag in lags:
            V, spec = fit_objective(Zo, valid, lag, "rrr" if obj.startswith("rrr") else "cca", d, alpha[obj])
            bases[(obj, lag)] = (V, coords[obj])
            spec_rows += [{"objective": obj, "lag": lag, "k": k + 1, "value": float(v)} for k, v in enumerate(spec)]
    bases[("pca", np.nan)] = (pca_basis(Z[valid], d), "raw")
    bases[("pca_nr", np.nan)] = (pca_basis(Z_nr[valid], d), "nr")
    bases[("random", np.nan)] = (cov_matched_random(np.cov(Z[valid].T), d, rng), "raw")

    # ---- pseudo-session task sequences (shared by everything below)
    n = len(pre["side"])
    sides = np.asarray(pre["side"], float)
    pl = np.asarray(pre["probabilityLeft"], float)
    ps = [pseudo_sides(n, rng) for _ in range(n_pseudo)]
    pl_all = np.vstack([pl] + [x[0] for x in ps])                    # (1 + n_pseudo, n)
    side_all = np.vstack([sides] + [x[1] for x in ps])
    prior_all = np.vstack([np.asarray(pre["prior"], float), bayes_optimal_prior(side_all[1:])])

    mask = np.asarray(pre["mask"], bool)
    idx = np.arange(n)
    fin_pre = np.isfinite(win_raw["pre_stim"]).all(1) & np.isfinite(win_n["pre_stim"]).all(1)
    tr_r2 = idx[mask & fin_pre & (idx >= HIST_K)]
    tr_block = tr_r2[tr_r2 >= 90]
    contrast = np.nan_to_num(np.asarray(pre["contrast"], float))
    choice = np.asarray(pre["choice"], float)
    fin_post = np.isfinite(win_raw["post_stim"]).all(1) & np.isfinite(win_n["post_stim"]).all(1)
    tr_side = idx[mask & fin_post & (contrast > 0) & np.isin(choice, (-1, 1))]

    targets = {"prior": (tr_r2, prior_all[:, tr_r2].T),
               "hist6": (tr_r2, hist_mean(side_all, tr_r2).T),
               "block_resid": (tr_block, block_resid(pl_all, side_all, tr_block).T)}
    tmin = _trial_minutes(pre)
    _, _, t0, length = epoch_minutes(pre)

    rows = []
    store = {}                                                        # (obj, lag, target, metric) -> (1 + n_pseudo,)
    for tname, (tr, Y) in targets.items():
        C = cosine_design(tmin[tr], t0, length)
        cfolds = chunk_folds(len(tr), N_CHUNKS, N_FOLDS, EMBARGO_TRIALS)
        kfolds = contiguous_folds(len(tr), N_FOLDS)
        dirs = {"raw": coding_directions(win_raw["pre_stim"][tr], Y, cfolds, C),
                "nr": coding_directions(win_n["pre_stim"][tr], Y, cfolds, C)}
        for (obj, lag), (V, crd) in bases.items():
            Wz = win_raw["pre_stim"] if crd == "raw" else win_n["pre_stim"]
            F = Wz[tr] @ V
            sc = {"D0": r2_cv(F, Y, kfolds, RIDGE_DEC), **r2_family(F, Y, cfolds, C), "CAP": capture(V, dirs[crd])}
            for met, v in sc.items():
                store[(obj, lag, tname, met)] = np.asarray(v, float)

    # side: AUC gained over a choice-only model, post-stimulus window
    tr = tr_side
    C = cosine_design(tmin[tr], t0, length)
    cfolds = chunk_folds(len(tr), N_CHUNKS, N_FOLDS, EMBARGO_TRIALS)
    Ys = (side_all[:, tr] > 0).astype(float)                          # (1 + n_pseudo, n_tr)
    cov = choice[tr]
    base = [auc_gain_cv(np.zeros((len(tr), 0)), Ys[b], cov, cfolds, C)[1] for b in range(len(Ys))]
    for (obj, lag), (V, crd) in bases.items():
        Wz = win_raw["post_stim"] if crd == "raw" else win_n["post_stim"]
        F = Wz[tr] @ V
        store[(obj, lag, "side", "GAIN")] = np.array([auc_gain_cv(F, Ys[b], cov, cfolds, C, base=base[b])[0]
                                                      for b in range(len(Ys))])

    for (obj, lag, tname, met), v in store.items():
        real, nul = v[0], v[1:]
        nul = nul[np.isfinite(nul)]
        rows.append({"objective": obj, "lag": lag, "target": tname, "metric": met, "real": float(real),
                     "null_median": float(np.median(nul)) if len(nul) else np.nan,
                     "null_q25": float(np.quantile(nul, 0.25)) if len(nul) else np.nan,
                     "null_q75": float(np.quantile(nul, 0.75)) if len(nul) else np.nan,
                     "p": float((1 + np.sum(nul >= real)) / (1 + len(nul))) if len(nul) else np.nan})
    scores = pd.DataFrame(rows)
    scores["corrected"] = scores["real"] - scores["null_median"]

    # ---- horizon slopes (real and every pseudo), over SLOPE_LAGS
    slope_rows = []
    sl = [lg for lg in SLOPE_LAGS if lg in lags]
    lags_s = np.array(sl, float) * bin_s
    for obj in OBJECTIVES:
        for (tname, met) in {(k[2], k[3]) for k in store if k[0] == obj}:
            M = np.vstack([store[(obj, lg, tname, met)] for lg in sl])      # (n_lags, 1 + n_pseudo)
            s = _slope(M, lags_s)
            slope_rows += [{"objective": obj, "target": tname, "metric": met, "pseudo_id": b, "slope": float(x)}
                           for b, x in enumerate(s)]
    slopes = pd.DataFrame(slope_rows)

    # ---- feasibility budget: prior's pseudo-corrected share of pre-stimulus variance, per coordinate system
    budget = {}
    for crd, Wz in (("raw", win_raw["pre_stim"]), ("nr", win_n["pre_stim"])):
        Wt = Wz[tr_r2] - Wz[tr_r2].mean(0)
        tot = np.sum(Wt ** 2)
        Yc = prior_all[:, tr_r2].T - prior_all[:, tr_r2].T.mean(0)
        B = Wt.T @ Yc / np.sum(Yc ** 2, 0)                            # (p, m) per-target regression weights
        share = np.sum(Yc ** 2, 0) * np.sum(B ** 2, 0) / tot
        budget[f"prior_share_{crd}"] = float(share[0] - np.median(share[1:]))
    meta = {"T": int(T), "p": int(p), "d": int(d), "alpha": alpha, "nuisance_r2": nr_r2,
            "n_trials_r2": int(len(tr_r2)), "n_trials_block": int(len(tr_block)), "n_trials_side": int(len(tr_side)),
            **budget}
    return {"scores": scores, "slopes": slopes, "spectra": pd.DataFrame(spec_rows), "meta": meta}
