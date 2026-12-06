"""Extensions of pns.predsim for A39 to A43 of the methods study (METHODS_STUDY.md). pns.predsim is not modified.

Contents
- MomentSet: a generic moments object (lag-0 input/output covariances, lagged cross-covariances, covariance with the
  latents) that works with predsim's encoder functions. Used for transformed inputs (A40: residualised, conditional,
  innovations, differences), windowed nonstationary moments (A39 e-h, A43 drift) and pooled environments (A43).
  Coordinates are those of the span of the loadings (exact reduction for isotropic white noise, as Model.reduced);
  lam_base keeps its full-space value tr C_in(full) / p_full, and the per-dimension noise variance outside the span
  ("pad") is stored for PCA->RRR and for chance.
- recovery / chance for MomentSet (chance with the exact Gram-matrix form of a full-space Gaussian encoder).
- windowed moments: Monte Carlo of mean-removed window covariances (A39), exact windowed autocovariances of AR(1)
  and random-walk processes (A43).
- common-direction objective (A43).
- A41 helpers (planting into real sessions; the budget vshare on arbitrary activity).
- A42: small numpy MLPs with manual backprop and Adam.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import numpy as np

from . import predsim as ps


# ============================================================================ generic moments
class MomentSet:
    """Population-style moments in reduced coordinates.

    c0 : r x r lag-0 covariance of the (input) observation; cross[h] : r x r E[u_t v_{t+h}^T] for input u, target v;
    cin_ / cout_ : lag-0 covariance of input / target (default c0); Cxs : r x K covariance of the *input* with the
    latents; var_s : K latent variances; lam_base : tr C_in / p over the full space; pad = (p_full - r, noise
    variance per dimension outside the span) for the input.
    """

    def __init__(self, c0, cross, Cxs=None, var_s=None, cin=None, cout=None, p_full=None, pad_var=1.0,
                 pad_var_out=None):
        self._c0 = ps.sym(np.asarray(c0, float))
        self._cross = {int(h): np.asarray(v, float) for h, v in cross.items()}
        self._cin = ps.sym(np.asarray(cin, float)) if cin is not None else self._c0
        self._cout = ps.sym(np.asarray(cout, float)) if cout is not None else self._cin
        self.Cxs = None if Cxs is None else np.asarray(Cxs, float)
        self.var_s = None if var_s is None else np.asarray(var_s, float)
        self.p = self._c0.shape[0]
        self.p_full = p_full or self.p
        self.pad_var = float(pad_var)
        self.pad_var_out = float(pad_var if pad_var_out is None else pad_var_out)
        n_out = self.p_full - self.p
        self.lam_base = (float(np.trace(self._cin)) + n_out * self.pad_var) / self.p_full
        self.pad = (n_out, self.pad_var) if n_out > 0 else None

    def cin(self, h=0):
        return self._cin

    def cout(self, h=0):
        return self._cout

    def cross(self, h):
        return self._cross[int(h)]

    def c0(self):
        return self._cin


def enc_cca_ext(mom: MomentSet, h, k, lam_frac=0.0):
    """CCA with the output-side ridge computed from the output covariance's own full-space trace (differs from
    the input side only when input and output covariances differ, e.g. never in the A39 use)."""
    lam = lam_frac * mom.lam_base
    Ri = ps.psd_power(mom.cin(h) + lam * np.eye(mom.p), -0.5)
    n_out = mom.p_full - mom.p
    lam_o = lam_frac * (float(np.trace(mom.cout(h))) + n_out * mom.pad_var_out) / mom.p_full
    M = Ri @ mom.cross(h) @ ps.psd_power(mom.cout(h) + lam_o * np.eye(mom.p), -0.5)
    U, s, _ = np.linalg.svd(M, full_matrices=False)
    return Ri @ U[:, :k]


def recovery_from(C0, Cxs, var_s, W, ceil=None):
    """Normalised recovery of every latent from W^T x given lag-0 covariance C0 and Cov(x, s) (same coordinates).
    ceil: R^2 from all of x (computed from C0, Cxs if None)."""
    r2 = ps.r2_latents(W, C0, Cxs, var_s)
    if ceil is None:
        ceil = np.einsum("ij,ij->j", Cxs, np.linalg.solve(C0, Cxs)) / var_s
    return r2 / ceil


def ceiling_from(C0, Cxs, var_s):
    return np.einsum("ij,ij->j", Cxs, np.linalg.solve(C0, Cxs)) / var_s


def chance_from(C0r, Cxsr, var_s, p_full, pad_var, k, n_draws=200, rng=None, ceil=None):
    """Random-subspace recovery for Gaussian p_full x k encoders, exact Gram form: x = (in-span r coordinates with
    covariance C0r, out-of-span isotropic noise pad_var independent of s). Returns (n_draws, K)."""
    rng = rng if rng is not None else np.random.default_rng(10_000)
    r = C0r.shape[0]
    if ceil is None:
        ceil = ceiling_from(C0r, Cxsr, var_s)
    out = np.empty((n_draws, Cxsr.shape[1]))
    for i in range(n_draws):
        G1 = rng.standard_normal((r, k))
        G2 = rng.standard_normal((p_full - r, k))
        Cxx = G1.T @ C0r @ G1 + pad_var * (G2.T @ G2)
        c = G1.T @ Cxsr
        out[i] = np.einsum("ij,ij->j", c, np.linalg.solve(Cxx, c)) / var_s / ceil
    return out


def pred_perf_from(C0, Ch, W):
    Wo = ps.orth_cols(W)
    num = np.trace(Ch.T @ Wo @ np.linalg.solve(Wo.T @ C0 @ Wo, Wo.T @ Ch))
    den = np.trace(Ch.T @ np.linalg.solve(C0, Ch))
    return float(num / den)


def rule_ok(method, var, rho_h, noise, lam, k, j=0):
    return ps.rule_rank_ok(method, var, rho_h, noise, lam, k, j)


# ============================================================================ windowed moments
def window_lagcov(U, hs, S=None):
    """Mean-removed lagged covariances of one window U (T x r): {h: E_w[(u_t - m0)(u_{t+h} - m1)^T]} with the
    pairs (t, t+h) inside the window (n = T - h pairs; h = 0 uses all T). If S (T x K) is given also returns the
    lag-0 covariance of U with S and of S with itself."""
    T = len(U)
    out = {}
    for h in hs:
        a, b = U[:T - h], U[h:]
        a = a - a.mean(0)
        b = b - b.mean(0)
        out[h] = a.T @ b / len(a)
    if S is None:
        return out
    Uc, Sc = U - U.mean(0), S - S.mean(0)
    return out, Uc.T @ Sc / T, Sc.T @ Sc / T


def ar1_window_autocov(var, tau, T, h):
    """Exact expected mean-removed window autocovariance at lag h of a stationary AR(1) with marginal variance
    var and time constant tau, window of T steps (n = T - h pairs; means of inputs and targets removed separately):
    gamma(h) - (1/n^2) sum_{m=-(n-1)}^{n-1} (n - |m|) gamma(m + h)."""
    rho = np.exp(-1.0 / tau)
    n = T - h
    m = np.arange(-(n - 1), n)
    g = var * rho ** np.abs(m + h)
    return float(var * rho ** h - np.sum((n - np.abs(m)) * g) / n ** 2)


def rw_window_autocov(step_var, T, h):
    """Exact expected mean-removed window autocovariance at lag h of a random walk r_t = sum_{i<=t} e_i
    (Var e = step_var), window of T steps starting at t = 1 (n = T - h pairs). Cov(r_s, r_t) = step_var min(s, t).
    E = (1/n) sum_t min(t, t+h) - (1/n^2) sum_{s=1..n} sum_{t=1..n} min(s, t + h), times step_var."""
    n = T - h
    t = np.arange(1, n + 1, dtype=float)
    first = np.mean(t)                                   # min(t, t+h) = t
    # sum_{u=h+1}^{n+h} min(s, u) for s = 1..n
    s = t
    lo, hi = h + 1, n + h
    # u <= s part: u from lo to min(s, hi) (empty when s < lo)
    top = np.minimum(s, hi)
    cnt_le = np.clip(top - lo + 1, 0, None)
    sum_le = np.where(cnt_le > 0, (lo + top) * cnt_le / 2, 0.0)
    cnt_gt = n - cnt_le
    inner = sum_le + s * cnt_gt
    return float(step_var * (first - inner.sum() / n ** 2))


def rw_step_for_window_var(target_var, T):
    """Step variance such that the expected mean-removed window variance of a T-step random walk equals target."""
    return target_var / rw_window_autocov(1.0, T, 0)


# ============================================================================ common-direction objective (A43)
def common_direction(Gs, n_starts=20, rng=None, iters=2000, tol=1e-10):
    """argmax_u sum_e log(u^T G_e u / u^T u) (scale-invariant), by L-BFGS on unnormalised u from n_starts random
    Gaussian starts. Returns (unit u, best value, values of all starts)."""
    from scipy.optimize import minimize
    rng = rng if rng is not None else np.random.default_rng(10_000)
    G = np.stack([ps.sym(g) for g in Gs])
    E, r = G.shape[0], G.shape[1]

    def negf(u):
        Gu = G @ u                                   # E x r
        q = Gu @ u
        nn = u @ u
        if np.any(q <= 0):
            return np.inf, np.zeros_like(u)
        val = np.sum(np.log(q)) - E * np.log(nn)
        grad = 2 * np.sum(Gu / q[:, None], 0) - 2 * E * u / nn
        return -val, -grad

    best, vals = None, []
    for _ in range(n_starts):
        u0 = rng.standard_normal(r)
        u0 /= np.linalg.norm(u0)
        res = minimize(negf, u0, jac=True, method="L-BFGS-B", options={"maxiter": iters, "gtol": tol})
        u = res.x / np.linalg.norm(res.x)
        v = -negf(u)[0]
        vals.append(v)
        if best is None or v > best[1]:
            best = (u, v)
    return best[0], best[1], np.array(vals)


# ============================================================================ A41 helpers
def bin_trial_index(pre):
    """For every continuous bin, the index (into the trials with finite stimOn) of the trial whose stimOn is the
    first at or after the bin centre (as budget_parts in scripts/57); bins after the last stimOn get the last trial.
    Returns (k_all, ok_t, inb) with inb = bins before the last stimOn (as budget_parts) and valid."""
    edges = pre["edges"]
    cen = 0.5 * (edges[:-1] + edges[1:])
    stim = np.asarray(pre["stimOn_times"], float)
    ok_t = np.isfinite(stim)
    k = np.searchsorted(stim[ok_t], cen, side="left")
    inb = (k < ok_t.sum()) & np.asarray(pre["valid"], bool)
    return np.minimum(k, ok_t.sum() - 1), ok_t, inb


def vshare_on(S, y_trials, pre, y_null=None):
    """The budget function of scripts/57 (budget_parts vshare) applied to arbitrary activity S (bins x p, in
    sqrt-count units): sum over units of the squared correlation between the z-scored unit and the trial target
    mapped to bins (bins before the last stimOn, valid). With y_null (m x n_trials) returns the pseudo-corrected
    value V = vshare(y) - mean vshare(null). Divide by p for a share of the total z-scored variance."""
    k, ok_t, inb = bin_trial_index(pre)
    Z = np.asarray(S, float)[inb]
    Z = (Z - Z.mean(0)) / np.maximum(Z.std(0), 1e-6)

    def vs(y):
        x = np.asarray(y, float)[ok_t][k[inb]]
        x = (x - x.mean()) / x.std()
        r = Z.T @ x / len(x)
        return float(np.sum(r ** 2))
    v = vs(y_trials)
    if y_null is None:
        return v
    return v - float(np.mean([vs(y) for y in y_null]))


def bins_from_trials(pre, y_trials):
    """Trial values mapped to every continuous bin (bin_trial_index convention)."""
    k, ok_t, _ = bin_trial_index(pre)
    return np.asarray(y_trials, float)[ok_t][k]


# ============================================================================ A42: numpy MLPs
class Adam:
    def __init__(self, params, lr=1e-3, b1=0.9, b2=0.999, eps=1e-8):
        self.p, self.lr, self.b1, self.b2, self.eps = params, lr, b1, b2, eps
        self.m = [np.zeros_like(x) for x in params]
        self.v = [np.zeros_like(x) for x in params]
        self.t = 0

    def step(self, grads):
        self.t += 1
        for x, g, m, v in zip(self.p, grads, self.m, self.v):
            m *= self.b1
            m += (1 - self.b1) * g
            v *= self.b2
            v += (1 - self.b2) * g * g
            mh = m / (1 - self.b1 ** self.t)
            vh = v / (1 - self.b2 ** self.t)
            x -= self.lr * mh / (np.sqrt(vh) + self.eps)


def _glorot(rng, n_in, n_out):
    return rng.standard_normal((n_in, n_out)) * np.sqrt(2.0 / (n_in + n_out))


class Block:
    """Linear map (n_in -> n_out) or 1-hidden-layer tanh MLP (n_in -> hidden -> n_out)."""

    def __init__(self, n_in, n_out, hidden, rng):
        self.hidden = hidden
        if hidden:
            self.params = [_glorot(rng, n_in, hidden), np.zeros(hidden), _glorot(rng, hidden, n_out), np.zeros(n_out)]
        else:
            self.params = [_glorot(rng, n_in, n_out), np.zeros(n_out)]

    def forward(self, X):
        if self.hidden:
            W1, b1, W2, b2 = self.params
            H = np.tanh(X @ W1 + b1)
            return H @ W2 + b2, (X, H)
        W, b = self.params
        return X @ W + b, (X,)

    def backward(self, cache, dY):
        """Gradients of the parameters and of the input, given dLoss/dOutput."""
        if self.hidden:
            W1, b1, W2, b2 = self.params
            X, H = cache
            gW2, gb2 = H.T @ dY, dY.sum(0)
            dH = (dY @ W2.T) * (1 - H ** 2)
            gW1, gb1 = X.T @ dH, dH.sum(0)
            return [gW1, gb1, gW2, gb2], dH @ W1.T
        W, b = self.params
        (X,) = cache
        return [X.T @ dY, dY.sum(0)], dY @ W.T


class EncDec:
    """x_in (n_in) -> encoder -> bottleneck (k) -> head -> prediction (n_out). MSE loss (mean over samples and
    outputs)."""

    def __init__(self, n_in, n_out, k, enc_hidden, head_hidden, rng):
        self.enc = Block(n_in, k, enc_hidden, rng)
        self.head = Block(k, n_out, head_hidden, rng)

    @property
    def params(self):
        return self.enc.params + self.head.params

    def encode(self, X):
        return self.enc.forward(X)[0]

    def predict(self, X):
        Z, _ = self.enc.forward(X)
        return self.head.forward(Z)[0]

    def loss_grad(self, X, Y):
        Z, ce = self.enc.forward(X)
        P, ch = self.head.forward(Z)
        R = P - Y
        n = R.size
        loss = float(np.sum(R * R) / n)
        dP = 2 * R / n
        gh, dZ = self.head.backward(ch, dP)
        ge, _ = self.enc.backward(ce, dZ)
        return loss, ge + gh

    def loss(self, X, Y):
        R = self.predict(X) - Y
        return float(np.mean(R * R))


def train(model, X, Y, epochs=150, batch=256, lr=1e-3, rng=None, X_val=None, Y_val=None):
    """Adam on minibatch MSE. Returns per-epoch training loss (full pass, after the epoch)."""
    rng = rng if rng is not None else np.random.default_rng(10_000)
    opt = Adam(model.params, lr)
    n = len(X)
    hist = []
    for _ in range(epochs):
        idx = rng.permutation(n)
        for s in range(0, n, batch):
            b = idx[s:s + batch]
            _, g = model.loss_grad(X[b], Y[b])
            opt.step(g)
        hist.append(model.loss(X, Y))
    return np.array(hist)


class MLPProbe:
    """Small MLP regression probe (1 hidden layer of 32 tanh units, Adam, fixed epochs) on standardised features."""

    def __init__(self, n_in, rng, hidden=32):
        self.net = Block(n_in, 1, hidden, rng)
        self.rng = rng

    def fit(self, X, y, epochs=60, batch=256, lr=3e-3):
        self.mx, self.sx = X.mean(0), X.std(0) + 1e-12
        self.my, self.sy = y.mean(), y.std() + 1e-12
        Xs, ys = (X - self.mx) / self.sx, ((y - self.my) / self.sy)[:, None]
        opt = Adam(self.net.params, lr)
        n = len(Xs)
        for _ in range(epochs):
            idx = self.rng.permutation(n)
            for s in range(0, n, batch):
                b = idx[s:s + batch]
                P, cache = self.net.forward(Xs[b])
                g, _ = self.net.backward(cache, 2 * (P - ys[b]) / len(b))
                opt.step(g)
        return self

    def predict(self, X):
        return self.net.forward((X - self.mx) / self.sx)[0][:, 0] * self.sy + self.my
