"""FU-A (FOLLOWUPS_2026-12-06.md): history-based predictive encoders on the 16 registered MOs sessions.

Question: does giving the encoder temporal history lower the planted share at which a prior-like latent is detected
(relative to instantaneous RRR at the same bottleneck rank), and does it change the reading for the real prior?

Every encoder is fitted INSIDE the training part of a 5-fold contiguous split of the session's bins, with a protected
interval around each test block (test block widened by the history support HMAX before it and the embargo EMB on
both sides); encoder training samples, z-scoring bins and decoder training trials all lie outside it. The ridge
penalty of each encoder is chosen by an inner 3-fold purged CV of held-out predictive R^2 inside the training part,
on the unplanted data, and reused for planted copies.

Inputs (all z-scored per fold with the per-unit mean and SD of the training bins):
  inst    x_t                                       (p)
  smooth  causal exponential filter, tau 16 bins     (p)        support HMAX bins, weights sum to 1
  hist5   [x_t, x_{t-1}, ..., x_{t-4}]               (5p)
  basis   [x_t, f_4(x)_t, f_16(x)_t, f_48(x)_t]      (4p)       exponential filters, support HMAX
Outputs: x_{t+h} (p) or the future block [x_{t+h}, ..., x_{t+h+4}] (5p); h in {1, 60} bins (0.5 s, 30 s).
Encoders (rank d in {2, 5, 10}; d = 10 only when p > 40, the registered rule):
  rrr_inst, rrr_smooth, rrr_hist5, rrr_basis     ridge RRR of x_{t+h} on the input (identity output weighting)
  pf_rrr, pf_cca                                  past (hist5) -> future block, RRR and ridge-regularised CCA
  pca                                             top-d principal directions of inst (no horizon)
  inst_enc_smooth_read                            the rrr_inst encoder applied to the smooth input (readout control)
  full_inst, full_basis                           supervised ceilings: ridge decoder from all of inst / basis
                                                   (penalty per target by inner CV on training trials)
Decoding at a per-trial anchor bin (pre: last bin ending <= stimOn - 0.1 s; post: bin containing stimOn + 0.25 s),
ridge (alpha 1, standardised features) for continuous targets, logistic (C 1) AUC for the current side, pooled over
the 5 folds; the null is a set of pseudo-session targets scored with the identical features.

Targets: planted pseudo-priors (A41 planting machinery and seeds: 3 plants per share, random unit loadings, share of
the total sqrt-count variance), 50 A41 null pseudo-priors; the real prior, a 4-trial stimulus memory and the current
side (post anchor), each against 200 pseudo-sessions.

Usage: python scripts/75_fu_history.py --eid EID [--n-jobs 8] [--smoke]
       python scripts/75_fu_history.py --analyse
Outputs: results_fu/history/{eid}/alpha.json, cell_s{share}_r{rep}.json, real.json; summary files from --analyse.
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
from scipy.signal import lfilter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from pns import predsim_ext as px  # noqa: E402
from pns.a22 import exp_memory  # noqa: E402
from pns.config import load_config, load_frozen, session_seed  # noqa: E402
from pns.decode import auc_score, logistic_fit  # noqa: E402
from pns.pipeline import _trial_targets  # noqa: E402
from pns.prior import bayes_optimal_prior, pseudo_sides  # noqa: E402
from pns.runner import load_npz  # noqa: E402
from pns.transform import SD_FLOOR, sqrt_counts  # noqa: E402

OUT = ROOT / "results_fu" / "history"
HS = (1, 60)
DS = (2, 5, 10)
SHARES = (0.0, 0.0005, 0.001, 0.002, 0.005, 0.01, 0.02, 0.05)
N_PLANT, N_NULL_PLANT, N_NULL_REAL = 3, 50, 200
HMAX = 60                 # history support (bins): all inputs use at most the last 60 bins (30 s)
EMB = 10                  # embargo (bins), as the registered cv.embargo_bins
TAU_SMOOTH = 16
BASIS_TAUS = (4, 16, 48)
L_HIST = 5
F_BLOCK = 5
N_FOLDS, N_INNER = 5, 3
RIDGE_DEC, C_DEC = 1.0, 1.0
CEIL_ALPHAS = (0.1, 1.0, 10.0, 100.0, 1e3, 1e4)
D10_MIN_P = 41
RRR_HEADS = (("rrr_inst", "inst", "x"), ("rrr_smooth", "smooth", "x"), ("rrr_hist5", "hist5", "x"),
             ("rrr_basis", "basis", "x"), ("pf_rrr", "hist5", "block"))


# ---------------------------------------------------------------- representations
def exp_kernel(tau, n=HMAX):
    w = np.exp(-np.arange(n) / tau)
    return w / w.sum()


def causal(S, w):
    return lfilter(w, [1.0], S, axis=0)


def shifted(S, j):
    out = np.empty_like(S)
    out[j:] = S[: len(S) - j]
    out[:j] = np.nan
    return out


def reps_raw(S):
    """Raw (sqrt-count unit) representations; each is a list of p-column blocks (z-scored per fold with the
    per-unit mean and SD, which commutes with unit-sum filters and shifts)."""
    sm = causal(S, exp_kernel(TAU_SMOOTH))
    return {"inst": [S], "smooth": [sm], "hist5": [shifted(S, j) for j in range(L_HIST)],
            "basis": [S] + [causal(S, exp_kernel(t)) for t in BASIS_TAUS]}


def zrep(blocks, mu, sd, rows):
    return np.hstack([(b[rows] - mu) / sd for b in blocks])


def out_rows(Z, t, h, kind):
    if kind == "x":
        return Z[t + h]
    return np.hstack([Z[t + h + j] for j in range(F_BLOCK)])


# ---------------------------------------------------------------- folds
def fold_layout(T):
    bounds = np.linspace(0, T, N_FOLDS + 1).round().astype(int)
    hmax = max(HS)
    t_all = np.arange(HMAX - 1, T - hmax - F_BLOCK + 1)          # usable input times (all horizons and outputs)
    folds = []
    for k in range(N_FOLDS):
        s, e = bounds[k], bounds[k + 1]
        lo, hi = s - HMAX + 1 - EMB, e + EMB                     # protected interval
        span_lo, span_hi = t_all - HMAX + 1, t_all + hmax + F_BLOCK - 1
        tr = t_all[(span_hi < lo) | (span_lo >= hi)]
        zbins = np.r_[np.arange(0, max(lo, 0)), np.arange(min(hi, T), T)]
        folds.append({"k": k, "s": int(s), "e": int(e), "lo": int(lo), "hi": int(hi), "t_train": tr, "zbins": zbins})
    return folds


def anchor_split(anchors, fold):
    """Decoder trial split: test = anchors in [s, e); train = anchors whose history window avoids the protected
    interval."""
    a = anchors
    test = (a >= fold["s"]) & (a < fold["e"])
    train = ((a < fold["lo"]) | (a - HMAX + 1 >= fold["hi"])) & ~test
    return np.flatnonzero(train), np.flatnonzero(test)


# ---------------------------------------------------------------- encoders
def ridge_svd(X):
    xm = X.mean(0)
    Xc = X - xm
    U, s, Wt = np.linalg.svd(Xc, full_matrices=False)
    return {"xm": xm, "U": U, "s": s, "Wt": Wt, "trace": float(np.sum(s ** 2)), "q": X.shape[1]}


def rrr_basis_from(sv, Y, alpha, dmax):
    """Ridge RRR as pns.rrr.RidgePath.rrr: returns the orthonormal input-side basis (nested in d via QR of B_R V_d),
    plus what is needed to predict (B_R, V, ym)."""
    lam = alpha * sv["trace"] / sv["q"]
    ym = Y.mean(0)
    UtY = sv["U"].T @ (Y - ym)
    BR = sv["Wt"].T @ ((sv["s"] / (sv["s"] ** 2 + lam))[:, None] * UtY)
    XB = sv["s"][:, None] * (sv["Wt"] @ BR)
    G = XB.T @ XB + lam * (BR.T @ BR)
    ev, evec = np.linalg.eigh(G)
    V = evec[:, np.argsort(ev)[::-1][:dmax]]
    Q, _ = np.linalg.qr(BR @ V)
    return Q, BR, V, ym


def cca_basis_from(sv, Y, alpha, dmax):
    """Ridge-regularised CCA (lam_x = alpha tr(X'X)/q_x, lam_y = alpha tr(Y'Y)/q_y); input-side basis
    C_xx,l^{-1/2} U_k, orthonormalised (nested in d)."""
    lam_x = alpha * sv["trace"] / sv["q"]
    Yc = Y - Y.mean(0)
    Cyy = Yc.T @ Yc
    lam_y = alpha * float(np.trace(Cyy)) / Y.shape[1]
    wy, Vy = np.linalg.eigh(Cyy + lam_y * np.eye(Y.shape[1]))
    Ryi = (Vy / np.sqrt(np.maximum(wy, 1e-300))) @ Vy.T
    # C_xx,l^{-1/2} = Wt^T diag(1/sqrt(s^2+lam)) Wt (n > q_x here, so no complement)
    dx = 1.0 / np.sqrt(sv["s"] ** 2 + lam_x)
    UtY = sv["U"].T @ Yc                                     # Xc^T Yc = Wt^T diag(s) UtY
    M = (dx * sv["s"])[:, None] * UtY @ Ryi                  # in the Wt row basis
    Um, _, _ = np.linalg.svd(M, full_matrices=False)
    E = sv["Wt"].T @ (dx[:, None] * Um[:, :dmax])
    Q, _ = np.linalg.qr(E)
    return Q


def pca_from(sv, dmax):
    return sv["Wt"][:dmax].T


def inner_alpha(Xtr, Ytr, t_tr, h, alphas, d=5):
    """Inner purged CV (N_INNER contiguous chunks of the training times) of pooled held-out predictive R^2 of
    rank-d ridge RRR; returns the best alpha."""
    order = np.argsort(t_tr)
    chunks = np.array_split(order, N_INNER)
    sse = np.zeros(len(alphas))
    sst = 0.0
    for ch in chunks:
        if len(ch) < 50:
            continue
        a_lo, a_hi = t_tr[ch].min() - HMAX + 1 - EMB, t_tr[ch].max() + h + F_BLOCK - 1 + EMB
        span_lo, span_hi = t_tr - HMAX + 1, t_tr + h + F_BLOCK - 1
        trm = (span_hi < a_lo) | (span_lo > a_hi)
        if trm.sum() < 100:
            continue
        sv = ridge_svd(Xtr[trm])
        ym = Ytr[trm].mean(0)
        Yte, Xte = Ytr[ch], Xtr[ch]
        sst += float(np.sum((Yte - ym) ** 2))
        UtY = sv["U"].T @ (Ytr[trm] - ym)
        for ai, a in enumerate(alphas):
            lam = a * sv["trace"] / sv["q"]
            BR = sv["Wt"].T @ ((sv["s"] / (sv["s"] ** 2 + lam))[:, None] * UtY)
            XB = sv["s"][:, None] * (sv["Wt"] @ BR)
            G = XB.T @ XB + lam * (BR.T @ BR)
            ev, evec = np.linalg.eigh(G)
            V = evec[:, np.argsort(ev)[::-1][:d]]
            pred = (Xte - sv["xm"]) @ (BR @ V @ V.T) + ym
            sse[ai] += float(np.sum((Yte - pred) ** 2))
    if sst == 0:
        return float(alphas[len(alphas) // 2])
    return float(alphas[int(np.argmax(1 - sse / sst))])


# ---------------------------------------------------------------- decoding
def _std(Ftr, Fte):
    m, s = Ftr.mean(0), Ftr.std(0)
    s[s < 1e-12] = 1.0
    return (Ftr - m) / s, (Fte - m) / s


def ridge_fold(Ftr, Fte, Ytr, Yte, alpha):
    Xtr, Xte = _std(Ftr, Fte)
    ym = Ytr.mean(0)
    k = Xtr.shape[1]
    W = np.linalg.solve(Xtr.T @ Xtr + alpha * np.eye(k), Xtr.T @ (Ytr - ym))
    pred = Xte @ W + ym
    return np.sum((Yte - pred) ** 2, 0), np.sum((Yte - ym) ** 2, 0)


def ridge_ceiling_fold(Ftr, Fte, Ytr, Yte, t_tr):
    """Full-dimensional ridge with the penalty chosen per target column by inner contiguous 3-fold CV on the
    training trials (in anchor-time order)."""
    Xtr, Xte = _std(Ftr, Fte)
    n = len(Xtr)
    order = np.argsort(t_tr)
    chunks = np.array_split(order, 3)
    err = np.zeros((len(CEIL_ALPHAS), Ytr.shape[1]))
    for ch in chunks:
        m = np.ones(n, bool)
        m[ch] = False
        Xa, Ya = Xtr[m], Ytr[m]
        xm, ym = Xa.mean(0), Ya.mean(0)
        U, s, Wt = np.linalg.svd(Xa - xm, full_matrices=False)
        UtY = U.T @ (Ya - ym)
        for ai, a in enumerate(CEIL_ALPHAS):
            W = Wt.T @ ((s / (s ** 2 + a))[:, None] * UtY)
            err[ai] += np.sum((Ytr[ch] - ((Xtr[ch] - xm) @ W + ym)) ** 2, 0)
    best = np.argmin(err, 0)
    xm, ym = Xtr.mean(0), Ytr.mean(0)
    U, s, Wt = np.linalg.svd(Xtr - xm, full_matrices=False)
    UtY = U.T @ (Ytr - ym)
    pred = np.empty_like(Yte, dtype=float)
    for ai, a in enumerate(CEIL_ALPHAS):
        cols = np.flatnonzero(best == ai)
        if len(cols):
            W = Wt.T @ ((s / (s ** 2 + a))[:, None] * UtY[:, cols])
            pred[:, cols] = (Xte - xm) @ W + ym[cols]
    return np.sum((Yte - pred) ** 2, 0), np.sum((Yte - ym) ** 2, 0)


def auc_fold(Ftr, Fte, ytr, yte):
    """AUC of a logistic decoder for each column of ytr/yte (+-1 coded); nan if a class is missing."""
    Xtr, Xte = _std(Ftr, Fte)
    out = np.full(ytr.shape[1], np.nan)
    for c in range(ytr.shape[1]):
        a, b = (ytr[:, c] > 0).astype(float), (yte[:, c] > 0).astype(float)
        if a.min() == a.max() or b.min() == b.max():
            continue
        w, b0 = logistic_fit(Xtr, a, C_DEC)
        out[c] = auc_score(b, Xte @ w + b0)
    return out


# ---------------------------------------------------------------- session setup
def anchors_for(pre):
    edges = pre["edges"]
    st = np.asarray(pre["stimOn_times"], float)
    T = len(edges) - 1
    a_pre = np.searchsorted(edges, st - 0.1, side="right") - 2      # last bin with right edge <= stimOn - 0.1
    a_post = np.searchsorted(edges, st + 0.25, side="right") - 1    # bin containing stimOn + 0.25
    ok = np.isfinite(st)
    a_pre = np.where(ok, a_pre, -1)
    a_post = np.where(ok, a_post, -1)
    good_pre = ok & (a_pre >= HMAX - 1) & (a_pre < T)
    good_post = ok & (a_post >= HMAX - 1) & (a_post < T)
    return a_pre, a_post, good_pre, good_post


def session_setup(eid, cfg):
    pre = load_npz(ROOT / "data" / "interim" / f"{eid}.npz")
    if not np.asarray(pre["valid"], bool).all():
        raise ValueError("FU-A assumes all bins valid (true for the 16 registered sessions)")
    tt = _trial_targets(pre, cfg)
    a_pre, a_post, gpre, gpost = anchors_for(pre)
    tr_prior = np.array([i for i in tt["prior"][1] if gpre[i]])
    tr_side = np.array([i for i in tt["cur_side"][1] if gpost[i]])
    return pre, {"prior": (tr_prior, a_pre[tr_prior]), "side": (tr_side, a_post[tr_side])}


def plants_for(eid, pre):
    """Exactly the A41 plant latents, loadings and null pseudo-priors (same seeds)."""
    n_tr = len(pre["side"])
    rng_n = np.random.default_rng(session_seed(eid, 0, "a41_null"))
    y_null = bayes_optimal_prior(np.stack([pseudo_sides(n_tr, rng_n)[1] for _ in range(N_NULL_PLANT)]))
    plants = []
    for r in range(N_PLANT):
        rng = np.random.default_rng(session_seed(eid, r, "a41_plant"))
        y = bayes_optimal_prior(pseudo_sides(n_tr, rng)[1])
        u = rng.standard_normal(pre["counts"].shape[1])
        plants.append((y, u / np.linalg.norm(u)))
    return y_null, plants


def planted_S(pre, y, u, share):
    S0 = sqrt_counts(pre["counts"])
    if share == 0:
        return S0, 0.0
    valid = np.asarray(pre["valid"], bool)
    tot = float(np.sum(np.var(S0[valid], 0)))
    yb = px.bins_from_trials(pre, y)
    a = np.sqrt(share * tot / np.var(yb[valid]))
    return S0 + a * np.outer(yb - yb[valid].mean(), u), float(a)


# ---------------------------------------------------------------- the core: fit all encoders, decode all targets
def method_names(p):
    ds = [d for d in DS if d < p and (d < 10 or p >= D10_MIN_P)]
    names = []
    for h in HS:
        for nm, _, _ in RRR_HEADS:
            names += [(f"{nm}|h{h}", d) for d in ds]
        names += [(f"pf_cca|h{h}", d) for d in ds]
        names += [(f"inst_enc_smooth_read|h{h}", d) for d in ds]
    names += [("pca", d) for d in ds]
    names += [("full_inst", 0), ("full_basis", 0)]
    return names, ds


def select_alphas(S, cfg, folds):
    """Per (fold, head, horizon): inner-CV alpha on the given (unplanted) activity."""
    alphas = cfg["model"]["alphas"]
    raw = reps_raw(S)
    out = {}
    for f in folds:
        mu = S[f["zbins"]].mean(0)
        sd = np.maximum(S[f["zbins"]].std(0), SD_FLOOR)
        Z = (S - mu) / sd
        t = f["t_train"]
        Xs = {r: zrep(raw[r], mu, sd, t) for r in ("inst", "smooth", "hist5", "basis")}
        for nm, rep, kind in RRR_HEADS:
            for h in HS:
                out[f"{f['k']}|{nm}|h{h}"] = inner_alpha(Xs[rep], out_rows(Z, t, h, kind), t, h, alphas)
    return out


def encode_and_decode(S, pre, folds, alpha_tab, targets, ds, null_kind):
    """targets: dict name -> (trial idx, anchors, Y (n_trials_sel x m) or for 'auc' +-1 matrix, kind 'r2'/'auc').
    Returns {target: {method|d: scores array (m,)}}."""
    raw = reps_raw(S)
    dmax = max(ds)
    acc = {}
    for f in folds:
        mu = S[f["zbins"]].mean(0)
        sd = np.maximum(S[f["zbins"]].std(0), SD_FLOOR)
        Z = (S - mu) / sd
        t = f["t_train"]
        enc = {}
        svs = {}
        for rep in ("inst", "smooth", "hist5", "basis"):
            svs[rep] = ridge_svd(zrep(raw[rep], mu, sd, t))
        for nm, rep, kind in RRR_HEADS:
            for h in HS:
                a = alpha_tab[f"{f['k']}|{nm}|h{h}"]
                Q, _, _, _ = rrr_basis_from(svs[rep], out_rows(Z, t, h, kind), a, dmax)
                enc[f"{nm}|h{h}"] = (rep, Q)
        for h in HS:
            a = alpha_tab[f"{f['k']}|pf_rrr|h{h}"]
            enc[f"pf_cca|h{h}"] = ("hist5", cca_basis_from(svs["hist5"], out_rows(Z, t, h, "block"), a, dmax))
            enc[f"inst_enc_smooth_read|h{h}"] = ("smooth", enc[f"rrr_inst|h{h}"][1])
        enc["pca"] = ("inst", pca_from(svs["inst"], dmax))
        for tname, (tr_idx, anchors, Y, kind) in targets.items():
            itr, ite = anchor_split(anchors, f)
            if len(ite) == 0 or len(itr) < 20:
                continue
            feats = {rep: zrep(raw[rep], mu, sd, anchors) for rep in ("inst", "smooth", "hist5", "basis")}
            res = acc.setdefault(tname, {})
            for key, (rep, Q) in enc.items():
                for d in ds:
                    if d > Q.shape[1]:
                        continue
                    F = feats[rep] @ Q[:, :d]
                    k2 = f"{key}|d{d}"
                    if kind == "r2":
                        a, b = ridge_fold(F[itr], F[ite], Y[itr], Y[ite], RIDGE_DEC)
                        r = res.setdefault(k2, [0.0, 0.0])
                        r[0] = r[0] + a
                        r[1] = r[1] + b
                    else:
                        res.setdefault(k2, []).append(auc_fold(F[itr], F[ite], Y[itr], Y[ite]))
            for cname, rep in (("full_inst", "inst"), ("full_basis", "basis")):
                F = feats[rep]
                if kind == "r2":
                    a, b = ridge_ceiling_fold(F[itr], F[ite], Y[itr], Y[ite], anchors[itr])
                    r = res.setdefault(cname, [0.0, 0.0])
                    r[0] = r[0] + a
                    r[1] = r[1] + b
    out = {}
    for tname, res in acc.items():
        kind = targets[tname][3]
        out[tname] = {k2: (1.0 - v[0] / v[1]) if kind == "r2" else np.nanmean(np.stack(v), 0)
                      for k2, v in res.items()}
    return out


def summarise_scores(sc):
    """sc: (m,) with column 0 the real (or planted) target and the rest its null."""
    real, nul = float(sc[0]), sc[1:]
    nul = nul[np.isfinite(nul)]
    p95 = float(np.quantile(nul, 0.95))
    return {"real": real, "null_median": float(np.median(nul)), "null_p95": p95, "exceeds": bool(real > p95),
            "corrected": real - float(np.median(nul)), "p": float((1 + np.sum(nul >= real)) / (1 + len(nul)))}


# ---------------------------------------------------------------- per-session driver
def run_cell(eid, cfg, share, rep, folds, alpha_tab, ds, pre, trials, y_null, plants, out_dir):
    f = out_dir / f"cell_s{share}_r{rep}.json"
    if f.exists():
        return
    y, u = plants[rep]
    S, amp = planted_S(pre, y, u, share)
    tr, anc = trials["prior"]
    Y = np.column_stack([y[tr], y_null[:, tr].T])
    t0 = time.time()
    res = encode_and_decode(S, pre, folds, alpha_tab, {"plant": (tr, anc, Y, "r2")}, ds, "plant")
    rec = {"eid": eid, "share": share, "rep": rep, "amp": amp, "seconds": time.time() - t0,
           "n_trials": int(len(tr)),
           "V_planted": px.vshare_on(S, y, pre, y_null[:40]) if share > 0 else None,
           "scores": {k: summarise_scores(v) for k, v in res["plant"].items()}}
    f.write_text(json.dumps(rec))


def run_real(eid, cfg, folds, alpha_tab, ds, pre, trials, out_dir):
    f = out_dir / "real.json"
    if f.exists():
        return
    rng = np.random.default_rng(session_seed(eid, 0, "fu_hist_real_null"))
    n_tr = len(pre["side"])
    sides_null = np.stack([pseudo_sides(n_tr, rng)[1] for _ in range(N_NULL_REAL)])
    prior_null = bayes_optimal_prior(sides_null)
    side = np.asarray(pre["side"], float)
    stim4, stim4_null = exp_memory(side, 4), exp_memory(sides_null, 4)
    trp, ancp = trials["prior"]
    trs, ancs = trials["side"]
    targets = {
        "prior": (trp, ancp, np.column_stack([pre["prior"][trp], prior_null[:, trp].T]), "r2"),
        "stim4": (trp, ancp, np.column_stack([stim4[trp], stim4_null[:, trp].T]), "r2"),
        "cur_side": (trs, ancs, np.column_stack([side[trs], sides_null[:, trs].T]), "auc"),
    }
    S = sqrt_counts(pre["counts"])
    t0 = time.time()
    res = encode_and_decode(S, pre, folds, alpha_tab, targets, ds, "real")
    rec = {"eid": eid, "seconds": time.time() - t0, "n_trials_prior": int(len(trp)), "n_trials_side": int(len(trs))}
    for tname, r in res.items():
        rec[tname] = {k: summarise_scores(v) for k, v in r.items()}
        # P2/P3-style paired horizon contrasts per encoder family (30 s minus 0.5 s for continuous targets,
        # 0.5 s minus 30 s for the current side), corrected by the median of the same paired null difference
        con = {}
        for k in r:
            if "|h60|" in k:
                k1 = k.replace("|h60|", "|h1|")
                if k1 in r:
                    diff = r[k] - r[k1] if tname != "cur_side" else r[k1] - r[k]
                    con[k.replace("|h60|", "|")] = {"raw": float(diff[0]),
                                                     "corrected": float(diff[0] - np.nanmedian(diff[1:]))}
        rec[tname + "_contrast"] = con
    f.write_text(json.dumps(rec))


def run_session(eid, n_jobs, smoke=False):
    from joblib import Parallel, delayed
    cfg = load_config()
    out_dir = OUT / ("smoke" if smoke else "") / eid
    out_dir.mkdir(parents=True, exist_ok=True)
    pre, trials = session_setup(eid, cfg)
    if smoke:                                          # tiny: first 2,400 bins and the trials inside them
        global N_NULL_REAL
        T0 = 2400
        pre = dict(pre)
        pre["counts"], pre["valid"], pre["edges"] = pre["counts"][:T0], pre["valid"][:T0], pre["edges"][:T0 + 1]
        cfg["model"]["alphas"] = cfg["model"]["alphas"][::6]
        for k in trials:
            tr, an = trials[k]
            keep = an < T0 - 1
            trials[k] = (tr[keep], an[keep])
        N_NULL_REAL = 20
    T, p = pre["counts"].shape
    folds = fold_layout(T)
    _, ds = method_names(p)
    af = out_dir / "alpha.json"
    if af.exists():
        alpha_tab = json.loads(af.read_text())
    else:
        t0 = time.time()
        alpha_tab = select_alphas(sqrt_counts(pre["counts"]), cfg, folds)
        alpha_tab["_seconds"] = time.time() - t0
        af.write_text(json.dumps(alpha_tab))
    y_null, plants = plants_for(eid, pre)
    shares = (0.0, 0.01) if smoke else SHARES
    reps = range(1) if smoke else range(N_PLANT)
    jobs = [delayed(run_cell)(eid, cfg, s, r, folds, alpha_tab, ds, pre, trials, y_null, plants, out_dir)
            for s in shares for r in reps]
    jobs.append(delayed(run_real)(eid, cfg, folds, alpha_tab, ds, pre, trials, out_dir))
    Parallel(n_jobs=n_jobs, verbose=5)(jobs)
    git = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip()
    (out_dir / "done.json").write_text(json.dumps({"git": git, "finished": time.strftime("%Y-%m-%d %H:%M:%S"),
                                                   "p": p, "T": T, "ds": ds, "smoke": smoke}))


# ---------------------------------------------------------------- analysis (pre-specified readouts)
def analyse():
    import pandas as pd
    from scipy.stats import wilcoxon
    cfg = load_config()
    fr = load_frozen(cfg)["sessions"]
    subj = {s["eid"]: s["subject"] for s in fr}
    rows = []
    for d in sorted(OUT.iterdir()):
        if not d.is_dir() or d.name == "smoke":
            continue
        for f in d.glob("cell_*.json"):
            c = json.loads(f.read_text())
            for k, v in c["scores"].items():
                rows.append({"eid": c["eid"], "share": c["share"], "rep": c["rep"], "method": k,
                             "V_planted": c["V_planted"], **v})
    cells = pd.DataFrame(rows)
    cells.to_csv(OUT / "plant_cells.csv", index=False)
    n_ses = cells.eid.nunique()
    # per session and share: majority (>= 2 of 3 plants) detection
    maj = cells.groupby(["method", "share", "eid"]).exceeds.mean().reset_index()
    maj["majority"] = maj.exceeds > 0.5
    summ = maj.groupby(["method", "share"]).agg(n_sessions=("eid", "nunique"),
                                                n_majority=("majority", "sum")).reset_index()
    fp = cells[cells.share == 0].groupby("method").exceeds.mean().rename("null_exceed_rate_share0")
    summ = summ.merge(fp, on="method", how="left")
    summ.to_csv(OUT / "plant_summary.csv", index=False)
    rs = {}
    for m, g in summ[summ.share > 0].groupby("method"):
        ok = g[g.n_majority >= np.ceil(g.n_sessions / 2)]
        rs[m] = float(ok.share.min()) if len(ok) else float("inf")
    # per-session detection count (number of positive shares with majority detection)
    cnt = maj[maj.share > 0].groupby(["method", "eid"]).majority.sum().unstack("method")
    out = {"n_sessions": int(n_ses), "recovery_strength": rs,
           "null_exceed_rate_share0": fp.to_dict()}
    prim_a, prim_b = "rrr_hist5|h60|d5", "rrr_inst|h60|d5"
    comps = {}
    for m in cnt.columns:
        base = m.split("|")
        if m.startswith(("full_", "pca", "rrr_inst|")):
            continue
        ref = f"rrr_inst|{base[1]}|{base[2]}" if len(base) == 3 else None
        if ref in cnt.columns:
            dlt = (cnt[m] - cnt[ref]).dropna()
            p = float(wilcoxon(dlt, alternative="greater").pvalue) if np.any(dlt != 0) else 1.0
            comps[m] = {"ref": ref, "median_delta_count": float(dlt.median()), "n_pos": int((dlt > 0).sum()),
                        "n_neg": int((dlt < 0).sum()), "wilcoxon_p_greater": p,
                        "rs_method": rs.get(m), "rs_ref": rs.get(ref)}
    out["paired_vs_inst"] = comps
    out["primary"] = comps.get(prim_a)
    cnt.to_csv(OUT / "plant_detect_counts.csv")
    # real targets
    rr = []
    con = []
    for d in sorted(OUT.iterdir()):
        f = d / "real.json"
        if not f.exists() or d.name == "smoke":
            continue
        r = json.loads(f.read_text())
        for tname in ("prior", "stim4", "cur_side"):
            for k, v in r.get(tname, {}).items():
                rr.append({"eid": r["eid"], "subject": subj[r["eid"]], "target": tname, "method": k, **v})
            for k, v in r.get(tname + "_contrast", {}).items():
                con.append({"eid": r["eid"], "subject": subj[r["eid"]], "target": tname, "method": k, **v})
    real = pd.DataFrame(rr)
    real.to_csv(OUT / "real_cells.csv", index=False)
    cdf = pd.DataFrame(con)
    cdf.to_csv(OUT / "real_contrasts.csv", index=False)
    grp = {}
    for (tname, m), g in real.groupby(["target", "method"]):
        mouse = g.groupby("subject").corrected.mean()
        p = float(wilcoxon(mouse, alternative="greater").pvalue) if np.any(mouse != 0) else 1.0
        grp[f"{tname}::{m}"] = {"n_mice": int(len(mouse)), "median_corrected": float(mouse.median()),
                                "n_mice_pos": int((mouse > 0).sum()), "wilcoxon_p_greater": p,
                                "n_sessions_exceed": int(g.exceeds.sum()), "n_sessions": int(len(g))}
    out["real_group"] = grp
    cgrp = {}
    for (tname, m), g in cdf.groupby(["target", "method"]):
        mouse = g.groupby("subject").corrected.mean()
        p = float(wilcoxon(mouse, alternative="greater").pvalue) if np.any(mouse != 0) else 1.0
        cgrp[f"{tname}::{m}"] = {"n_mice": int(len(mouse)), "median": float(mouse.median()),
                                 "wilcoxon_p_greater": p}
    out["real_contrast_group"] = cgrp
    (OUT / "summary.json").write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps({"recovery_strength": rs, "primary": out["primary"]}, indent=1, default=float))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--eid")
    ap.add_argument("--n-jobs", type=int, default=8)
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--analyse", action="store_true")
    a = ap.parse_args()
    if a.analyse:
        analyse()
    else:
        run_session(a.eid, a.n_jobs, a.smoke)


if __name__ == "__main__":
    main()
