"""Population quantities for linear-Gaussian latent dynamical systems and linear predictive objectives.

Independent of src/pns (written from the derivations in MATHEMATICAL_FRAMEWORK.md) so that it can serve as an
independent check of the project's simulation code. numpy only.

Conventions (match the project's):
    s_{t+1} = A s_t + eta_t,   Cov(eta) = Q,   x_t = L s_t + eps_t,   Cov(eps) = R (default n I)
    C(0) = Cov(x_t) = L S L^T + R,    S solves S = A S A^T + Q
    C(h) = E[x_t x_{t+h}^T] = L S (A^h)^T L^T     (h >= 1)
    C_l  = C(0) + lam I
Ridge reduced-rank regression of x_{t+h} on x_t, x_hat = B x_t:
    M = C_l^{-1/2} C(h) = U diag(s) V^T
    encoder (row space of B)    = span(C_l^{-1/2} U_k)  = span(C_l^{-1} C(h) V_k)
    output  (column space of B) = span(V_k) = top-k eigenvectors of C(h)^T C_l^{-1} C(h)
    B* = V_k V_k^T C(h)^T C_l^{-1}
    population risk  E||x_{t+h} - B* x_t||^2 + lam ||B*||_F^2 = tr C(0) - sum_{j<=k} s_j^2
"""
from __future__ import annotations

import numpy as np


def sym(M):
    return 0.5 * (M + M.T)


def msqrt_inv(C):
    w, V = np.linalg.eigh(sym(C))
    return (V / np.sqrt(w)) @ V.T


def mpow(C, beta):
    w, V = np.linalg.eigh(sym(C))
    return (V * w ** beta) @ V.T


def lyap(A, Q, iters=200):
    """Stationary covariance S = A S A^T + Q by doubling (A stable)."""
    S, Ak = Q.copy(), A.copy()
    for _ in range(iters):
        S_new = S + Ak @ S @ Ak.T
        Ak = Ak @ Ak
        if np.max(np.abs(S_new - S)) < 1e-15 * max(1.0, np.max(np.abs(S_new))):
            S = S_new
            break
        S = S_new
    return sym(S)


class LDS:
    def __init__(self, A, Q, L, R=None, noise=1.0):
        self.A, self.Q, self.L = np.asarray(A, float), np.asarray(Q, float), np.asarray(L, float)
        p = self.L.shape[0]
        self.R = noise * np.eye(p) if R is None else np.asarray(R, float)
        self.S = lyap(self.A, self.Q)

    @property
    def p(self):
        return self.L.shape[0]

    def C(self, h):
        if h == 0:
            return sym(self.L @ self.S @ self.L.T + self.R)
        return self.L @ self.S @ np.linalg.matrix_power(self.A, h).T @ self.L.T

    def cov_xs(self):
        """Cov(x_t, s_t) = L S (p x K)."""
        return self.L @ self.S

    def simulate(self, T, rng, burn=None):
        K = self.A.shape[0]
        burn = burn if burn is not None else 5 * int(np.ceil(1 / (1 - max(abs(np.linalg.eigvals(self.A))) + 1e-12)))
        burn = min(burn, 20000)
        Lq = np.linalg.cholesky(self.Q + 1e-14 * np.eye(K))
        Lr = np.linalg.cholesky(self.R)
        s = np.linalg.cholesky(self.S + 1e-14 * np.eye(K)) @ rng.standard_normal(K)
        Sx = np.empty((T, K))
        for t in range(T):
            Sx[t] = s
            s = self.A @ s + Lq @ rng.standard_normal(K)
        X = Sx @ self.L.T + rng.standard_normal((T, self.p)) @ Lr.T
        return X, Sx


def diag_ar1_lds(var, tau, L, noise=1.0):
    """Independent AR(1) latents with marginal variances var and time constants tau; rho = exp(-1/tau)."""
    rho = np.exp(-1.0 / np.asarray(tau, float))
    var = np.asarray(var, float)
    return LDS(np.diag(rho), np.diag(var * (1 - rho ** 2)), L, noise=noise)


# ---------------------------------------------------------------- objectives

def rrr_population(C0, Ch, k, lam=0.0, out_weight=None):
    """Weighted ridge RRR in population. out_weight = Gamma (p x p, PSD) weights the output error:
    minimise E[(y - Bx)^T Gamma (y - Bx)] + lam ||Gamma^{1/2} B||_F^2 over rank(B) <= k.
    Gamma = I: RRR (redundancy analysis). Gamma = Cy^{-1}: CCA. Returns dict with encoder (p x k, orthonormal
    basis of the input-side span), output span, singular values, and B."""
    p = C0.shape[0]
    Cl = C0 + lam * np.eye(p)
    Cl_mh = msqrt_inv(Cl)
    G = np.eye(p) if out_weight is None else out_weight
    Gh = mpow(G, 0.5)
    M = Cl_mh @ Ch @ Gh                          # whitened-input, weighted-output cross-covariance
    U, s, Vt = np.linalg.svd(M)
    Uk, Vk = U[:, :k], Vt[:k].T
    enc = Cl_mh @ Uk                             # encoder directions in observation coordinates
    out = Gh @ Vk if out_weight is None else np.linalg.solve(Gh, Vk)   # output directions in observation coords
    B = (np.linalg.solve(Gh, Vk) @ Vk.T @ Gh.T @ Ch.T @ np.linalg.inv(Cl)) if out_weight is not None \
        else Vk @ Vk.T @ Ch.T @ np.linalg.inv(Cl)
    return {"enc": orth(enc), "enc_raw": enc, "out": orth(out), "s": s, "B": B, "U": U, "V": Vt.T}


def cca_population(C0, Ch, k, lam=0.0, lam_out=None):
    lam_out = lam if lam_out is None else lam_out
    p = C0.shape[0]
    return rrr_population(C0, Ch, k, lam, out_weight=np.linalg.inv(C0 + lam_out * np.eye(p)))


def partial_white_population(C0, Ch, k, lam, beta):
    p = C0.shape[0]
    return rrr_population(C0, Ch, k, lam, out_weight=mpow(C0 + lam * np.eye(p), -beta))


def multi_horizon_population(C0, Chs, weights, k, lam=0.0):
    """Shared encoder W, separate unconstrained linear heads per horizon, weighted squared error. With heads
    optimised out, the objective is sum_h w_h tr[(W^T C_l W)^{-1} W^T C_h C_h^T W] -> top-k eigvecs of
    sum_h w_h C_l^{-1/2} C_h C_h^T C_l^{-1/2}, mapped back by C_l^{-1/2}. (Same C_l for all horizons:
    stationarity.)"""
    p = C0.shape[0]
    Cl_mh = msqrt_inv(C0 + lam * np.eye(p))
    G = sum(w * Cl_mh @ Ch @ Ch.T @ Cl_mh for w, Ch in zip(weights, Chs))
    ev, U = np.linalg.eigh(sym(G))
    idx = np.argsort(ev)[::-1]
    return {"enc": orth(Cl_mh @ U[:, idx[:k]]), "ev": ev[idx]}


def pca_population(C0, k):
    ev, U = np.linalg.eigh(sym(C0))
    return {"enc": U[:, np.argsort(ev)[::-1][:k]]}


# ---------------------------------------------------------------- metrics

def orth(W):
    Q, _ = np.linalg.qr(W)
    return Q


def r2_latent(W, C0, cxs, var_s, j):
    """Population R^2 of latent j from W^T x (W p x k)."""
    c = W.T @ cxs[:, j]
    return float(c @ np.linalg.solve(W.T @ C0 @ W, c) / var_s[j])


def recovery(W, C0, cxs, var_s, j):
    """Normalised recovery: R^2(s_j | W^T x) / R^2(s_j | x)."""
    full = float(cxs[:, j] @ np.linalg.solve(C0, cxs[:, j]) / var_s[j])
    return r2_latent(W, C0, cxs, var_s, j) / full


def principal_angles_deg(A, B):
    s = np.linalg.svd(orth(A).T @ orth(B), compute_uv=False)
    return np.degrees(np.arccos(np.clip(s, -1, 1)))


def proj(W):
    Q = orth(W)
    return Q @ Q.T
