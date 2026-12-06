"""Methods study (METHODS_STUDY.md, A36 to A43): linear-Gaussian latent models, exact population objectives,
recovery metrics, finite-sample simulation and the analytic eigenvalue rule.

Model.  s_{t+1} = A s_t + eta_t, Cov(eta) = Q (K latents);  x_t = L s_t + eps_t, Cov(eps) = R (p units).
Optional extra observed channels y_t = L_extra s_t + e_t, Cov(e) = R_extra, independent of eps (proxies, labels).

Exact population moments (stationary):
    Sigma_s solves Sigma = A Sigma A^T + Q (scipy.linalg.solve_discrete_lyapunov)
    E[s_t s_{t+h}^T] = Sigma_s (A^h)^T (h >= 0),  = A^{-h} Sigma_s (h < 0)
    C(h) = E[x_t x_{t+h}^T] = L E[s_t s_{t+h}^T] L^T (+ R at h = 0),  E[x_t s_{t+h}^T] = L E[s_t s_{t+h}^T]

Objectives (input space; C_l = C_in + lam I, lam = lam_frac tr C_in / p):
    M_h = C_l^{-1/2} C(h) C_out,l^{-beta/2},  G_h = M_h M_h^T,  encoder W = C_l^{-1/2} U_k (U_k top-k of G)
beta = 0 is ridge RRR (identity output weighting; same input-side span as pns.rrr.RidgePath.rrr), beta = 1 is CCA
(singular values of M_h are the canonical correlations), multi-horizon G = sum_h w_h G_h.

All encoders are computed from a moments object (population: PopMoments; finite sample: EmpMoments), so the same
code gives the population optimum and the learned estimate.

Isotropic-noise models can be reduced exactly to the K-dimensional span of the loadings (Model.reduced): every
covariance outside that span is sigma^2 I with zero lagged covariance and zero covariance with s, so objectives,
recovery and predictive performance are identical, while eigenvalues far below machine precision relative to the
largest one are still ranked correctly. lam is kept at its full-space value (lam_base).
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field, replace

import numpy as np
from scipy.linalg import solve_discrete_lyapunov
from scipy.signal import lfilter

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")


# ============================================================================ linear algebra helpers
def sym(M):
    return (M + M.T) / 2


def psd_power(C, a, floor=1e-300):
    w, V = np.linalg.eigh(sym(C))
    w = np.clip(w, floor, None)
    return (V * w ** a) @ V.T


def orth_cols(W, rtol=1e-10):
    """Orthonormal basis of span(W) (drops numerically dependent columns)."""
    U, s, _ = np.linalg.svd(W, full_matrices=False)
    if s.size == 0 or s[0] == 0:
        return U[:, :0]
    return U[:, s > rtol * s[0]]


# ============================================================================ model
@dataclass
class Model:
    A: np.ndarray
    Q: np.ndarray
    L: np.ndarray
    R: object = 1.0                      # scalar (isotropic), vector (diagonal) or p x p
    names: tuple = ()
    roles: tuple = ()                    # "relevant" / "nuisance" / other
    L_extra: np.ndarray | None = None    # q x K
    R_extra: object = None               # scalar, vector or q x q
    lam_base_override: float | None = None   # tr C(0) / p of the full model (set by reduced())
    p_full: int | None = None
    basis: np.ndarray | None = None      # p_full x p (set by reduced())
    _Sigma: np.ndarray | None = field(default=None, repr=False)

    def __post_init__(self):
        self.A = np.atleast_2d(np.asarray(self.A, float))
        self.Q = np.atleast_2d(np.asarray(self.Q, float))
        self.L = np.asarray(self.L, float)
        if not self.names:
            self.names = tuple(f"s{i}" for i in range(self.K))
        if not self.roles:
            self.roles = tuple("relevant" if i == 0 else "nuisance" for i in range(self.K))
        if np.max(np.abs(np.linalg.eigvals(self.A))) >= 1:
            raise ValueError("A is not stable")

    # ---- sizes
    @property
    def K(self):
        return self.A.shape[0]

    @property
    def p(self):
        return self.L.shape[0]

    @property
    def q(self):
        return 0 if self.L_extra is None else self.L_extra.shape[0]

    @property
    def isotropic(self):
        return np.ndim(self.R) == 0

    @property
    def noise_var(self):
        if not self.isotropic:
            raise ValueError("noise is not isotropic")
        return float(self.R)

    # ---- latent moments
    @property
    def Sigma_s(self):
        if self._Sigma is None:
            S = solve_discrete_lyapunov(self.A, self.Q)
            self._Sigma = sym(S)
        return self._Sigma

    @property
    def var_s(self):
        return np.diag(self.Sigma_s).copy()

    def Ss(self, h):
        """E[s_t s_{t+h}^T]."""
        if h >= 0:
            return self.Sigma_s @ np.linalg.matrix_power(self.A, h).T
        return np.linalg.matrix_power(self.A, -h) @ self.Sigma_s

    # ---- observation moments
    @staticmethod
    def _cov_of(R, n):
        if R is None:
            return np.zeros((n, n))
        if np.ndim(R) == 0:
            return float(R) * np.eye(n)
        if np.ndim(R) == 1:
            return np.diag(np.asarray(R, float))
        return np.asarray(R, float)

    def noise_cov(self, aug=False):
        N = self._cov_of(self.R, self.p)
        if aug and self.q:
            Ne = self._cov_of(self.R_extra, self.q)
            N = np.block([[N, np.zeros((self.p, self.q))], [np.zeros((self.q, self.p)), Ne]])
        return N

    def L_aug(self, aug=False):
        return np.vstack([self.L, self.L_extra]) if (aug and self.q) else self.L

    def C(self, h=0, aug=False):
        """E[x_t x_{t+h}^T] (augmented with the extra channels if aug)."""
        La = self.L_aug(aug)
        out = La @ self.Ss(h) @ La.T
        if h == 0:
            out = sym(out) + self.noise_cov(aug)
        return out

    def Cxs(self, h=0, aug=False):
        """E[x_t s_{t+h}^T]."""
        return self.L_aug(aug) @ self.Ss(h)

    @property
    def lam_base(self):
        """tr C(0) / p (x channels only; full-space value for reduced models)."""
        if self.lam_base_override is not None:
            return self.lam_base_override
        return float(np.trace(self.C(0))) / self.p

    def r2_ceiling(self):
        """R^2 of each latent from all of x (x channels only)."""
        C0, Cxs = self.C(0), self.Cxs(0)
        return np.einsum("ij,ij->j", Cxs, np.linalg.solve(C0, Cxs)) / self.var_s

    # ---- exact reduction to span(L)
    def reduced(self):
        if not self.isotropic or self.q:
            raise ValueError("reduction needs isotropic noise and no extra channels")
        B, _ = np.linalg.qr(self.L)
        return replace(self, L=B.T @ self.L, lam_base_override=self.lam_base, p_full=self.p, basis=B,
                       _Sigma=self._Sigma)

    def with_extra(self, L_extra, R_extra):
        return replace(self, L_extra=np.atleast_2d(L_extra), R_extra=R_extra)

    def rescaled(self, target_var):
        """Rescale latents so their marginal variances equal target_var (loadings unchanged)."""
        d = np.sqrt(np.asarray(target_var, float) / self.var_s)
        D, Di = np.diag(d), np.diag(1 / d)
        return replace(self, A=D @ self.A @ Di, Q=D @ self.Q @ D, _Sigma=None)


# ---- constructors
def make_loadings(p, K, rng, cos01=0.0, others="random"):
    """Unit-norm loadings (p x K). Column 0 random; column 1 has cosine cos01 with column 0; columns >= 2 are
    'random' (independent Gaussian directions, not orthogonalised) or 'orthogonal' (mutually orthogonal to all).
    With others='orthogonal' and cos01=0 the loadings are orthonormal."""
    Z = rng.standard_normal((p, K))
    if others == "orthogonal":
        B, _ = np.linalg.qr(Z)
        L = B.copy()
        if K > 1:
            L[:, 1] = cos01 * B[:, 0] + np.sqrt(1 - cos01 ** 2) * B[:, 1]
        return L
    L = Z / np.linalg.norm(Z, axis=0)
    a = L[:, 0]
    if K > 1:
        o = Z[:, 1] - (Z[:, 1] @ a) * a
        o /= np.linalg.norm(o)
        L[:, 1] = cos01 * a + np.sqrt(1 - cos01 ** 2) * o
    return L


def loadings_from_gram(p, gram, rng):
    """p x K loadings with Gram matrix L^T L = gram (random orientation)."""
    gram = np.asarray(gram, float)
    B, _ = np.linalg.qr(rng.standard_normal((p, gram.shape[0])))
    return B @ np.linalg.cholesky(gram).T


def ar1_model(taus, variances, L, noise=1.0, names=(), roles=(), innov_corr=None):
    """Independent (or innovation-correlated) AR(1) latents with marginal variances `variances` when
    innov_corr is None. innov_corr: K x K correlation of the innovations; then the latents are rescaled so the
    marginal variances are exactly `variances`."""
    taus, variances = np.asarray(taus, float), np.asarray(variances, float)
    a = np.exp(-1.0 / taus)
    q = variances * (1 - a ** 2)
    Q = np.diag(q)
    if innov_corr is not None:
        sq = np.sqrt(q)
        Q = np.asarray(innov_corr, float) * np.outer(sq, sq)
    m = Model(A=np.diag(a), Q=Q, L=L, R=noise, names=tuple(names), roles=tuple(roles))
    if innov_corr is not None:
        m = m.rescaled(variances)
    return m


def coupled_model(taus, variances, L, coupling, noise=1.0, names=(), roles=()):
    """A = diag(exp(-1/tau)) + coupling (K x K off-diagonal matrix: A[i, j] = effect of s_j on s_{i,t+1});
    Q diagonal; latents rescaled to the stated marginal variances."""
    a = np.exp(-1.0 / np.asarray(taus, float))
    A = np.diag(a) + np.asarray(coupling, float)
    m = Model(A=A, Q=np.diag(1 - a ** 2), L=L, R=noise, names=tuple(names), roles=tuple(roles))
    return m.rescaled(variances)


# ============================================================================ moments providers
class PopMoments:
    """Exact stationary moments of a model (inputs and targets share C(0))."""

    def __init__(self, model: Model, aug=False):
        self.m, self.aug = model, aug
        self._c = {}
        self.p = model.p + (model.q if aug else 0)
        self.lam_base = model.lam_base if not aug else float(np.trace(model.C(0, aug=True))) / self.p
        self.pad = (model.p_full - model.p, model.noise_var) if model.p_full else None

    def _C(self, h):
        if h not in self._c:
            self._c[h] = self.m.C(h, aug=self.aug)
        return self._c[h]

    def cin(self, h=0):
        return self._C(0)

    def cout(self, h=0):
        return self._C(0)

    def cross(self, h):
        return self._C(h)

    def c0(self):
        return self._C(0)


class EmpMoments:
    """Empirical moments from training trajectories (see empirical_moments)."""

    def __init__(self, d):
        self.d = d
        self.p = d["p"]
        self.pad = None

    @property
    def lam_base(self):
        return float(np.trace(self.c0())) / self.p

    def cin(self, h=0):
        return self.d["cin"][h] if h in self.d["cin"] else self.d["c0"]

    def cout(self, h=0):
        return self.d["cout"][h] if h in self.d["cout"] else self.d["c0"]

    def cross(self, h):
        return self.d["cross"][h]

    def c0(self):
        return self.d["c0"]

    def n_pairs(self, h):
        return self.d["n_pairs"][h]

    def lam_base_h(self, h):
        return float(np.trace(self.cin(h))) / self.p


def _lam(mom, lam_frac, h=None):
    if isinstance(mom, EmpMoments) and h is not None:
        return lam_frac * mom.lam_base_h(h)
    return lam_frac * mom.lam_base


# ============================================================================ objectives and encoders
def _whitened_cross(mom, h, lam_frac, beta):
    lam = _lam(mom, lam_frac, h)
    Ri = psd_power(mom.cin(h) + lam * np.eye(mom.p), -0.5)
    M = Ri @ mom.cross(h)
    if beta:
        Co = mom.cout(h)
        lam_o = lam_frac * float(np.trace(Co)) / mom.p if isinstance(mom, EmpMoments) else lam
        M = M @ psd_power(Co + lam_o * np.eye(mom.p), -beta / 2)
    return M, Ri


def _top(M, Ri, k):
    U, s, _ = np.linalg.svd(M, full_matrices=False)
    return Ri @ U[:, :k], s ** 2


def objective_eigs(mom, h, lam_frac=0.0, beta=0.0):
    """Eigenvalues of G_h (descending) and the encoder basis C_l^{-1/2} U (all directions)."""
    M, Ri = _whitened_cross(mom, h, lam_frac, beta)
    U, s, _ = np.linalg.svd(M, full_matrices=False)
    return s ** 2, Ri @ U, U


def enc_rrr(mom, h, k, lam_frac=0.0):
    M, Ri = _whitened_cross(mom, h, lam_frac, 0.0)
    return _top(M, Ri, k)[0]


def enc_cca(mom, h, k, lam_frac=0.0):
    M, Ri = _whitened_cross(mom, h, lam_frac, 1.0)
    return _top(M, Ri, k)[0]


def enc_pw(mom, h, k, beta, lam_frac=0.0):
    M, Ri = _whitened_cross(mom, h, lam_frac, beta)
    return _top(M, Ri, k)[0]


def enc_pca(mom, k):
    w, V = np.linalg.eigh(sym(mom.c0()))
    return V[:, np.argsort(w)[::-1][:k]]


def enc_pca_rrr(mom, h, k, m=10, lam_frac=0.0):
    """RRR of P^T x_{t+h} on P^T x_t, P the top-m principal directions of C(0) (input and output restricted).
    For a reduced population model the m - K discarded-noise principal directions are pure noise (variance
    sigma^2, no lagged covariance), so they only enter lam (accounted for via mom.pad)."""
    w, V = np.linalg.eigh(sym(mom.c0()))
    P = V[:, np.argsort(w)[::-1][:min(m, mom.p)]]
    Cin, Cx, Co = P.T @ mom.cin(h) @ P, P.T @ mom.cross(h) @ P, P.T @ mom.cout(h) @ P
    tr = float(np.trace(Cin))
    if mom.pad is not None and m > P.shape[1]:
        tr += (m - P.shape[1]) * mom.pad[1]
    lam = lam_frac * tr / m
    Ri = psd_power(Cin + lam * np.eye(P.shape[1]), -0.5)
    return P @ _top(Ri @ Cx, Ri, k)[0]


def multi_G_stack(mom, hs, lam_frac=0.0, weights="uniform", beta=0.0):
    """Stacked whitened cross-covariances [sqrt(w_h) M_h] with a common input covariance (that of the largest
    horizon, = C(0) in the population). weights: 'uniform', 'invvar' (w_h = 1 / tr G_h) or an array."""
    hmax = max(hs)
    lam = _lam(mom, lam_frac, hmax)
    Ri = psd_power(mom.cin(hmax) + lam * np.eye(mom.p), -0.5)
    Ms = []
    for h in hs:
        M = Ri @ mom.cross(h)
        if beta:
            Co = mom.cout(h)
            M = M @ psd_power(Co + lam_frac * float(np.trace(Co)) / mom.p * np.eye(mom.p), -beta / 2)
        Ms.append(M)
    if isinstance(weights, str):
        if weights == "uniform":
            w = np.ones(len(hs))
        elif weights == "invvar":
            w = np.array([1.0 / np.sum(M * M) for M in Ms])
        else:
            raise ValueError(weights)
    else:
        w = np.asarray(weights, float)
    return np.hstack([np.sqrt(wi) * M for wi, M in zip(w, Ms)]), Ri, w


def enc_multi(mom, hs, k, lam_frac=0.0, weights="uniform"):
    M, Ri, _ = multi_G_stack(mom, hs, lam_frac, weights)
    return _top(M, Ri, k)[0]


def enc_separate(mom, hs, ks, lam_frac=0.0):
    """Concatenation of separate rank-k_h RRR encoders (total dimension sum ks; may be rank deficient)."""
    return np.hstack([enc_rrr(mom, h, kh, lam_frac) for h, kh in zip(hs, ks)])


# ============================================================================ metrics
def r2_latents(W, Cxx, Cxs, var_s):
    """R^2 of every latent from the projection W^T x (population or any covariance set)."""
    Wo = orth_cols(W)
    if Wo.shape[1] == 0:
        return np.zeros(Cxs.shape[1])
    c = Wo.T @ Cxs
    return np.einsum("ij,ij->j", c, np.linalg.solve(Wo.T @ Cxx @ Wo, c)) / var_s


def recovery(model: Model, W, aug=None):
    """Normalised recovery of every latent (population): R^2 from W^T x over R^2 from all of x. If W has
    p + q rows it acts on the augmented observation (ceiling stays x-only, so it can exceed 1)."""
    if aug is None:
        aug = W.shape[0] != model.p
    r2 = r2_latents(W, model.C(0, aug=aug), model.Cxs(0, aug=aug), model.var_s)
    return r2 / model.r2_ceiling()


def pred_perf(model: Model, W, h):
    """Share of the full-rank linearly predictable variance at horizon h captured by W^T x_t."""
    C0, Ch = model.C(0), model.C(h)
    Wo = orth_cols(W)
    num = np.trace(Ch.T @ Wo @ np.linalg.solve(Wo.T @ C0 @ Wo, Wo.T @ Ch))
    den = np.trace(Ch.T @ np.linalg.solve(C0, Ch))
    return float(num / den)


def chance_recovery(model: Model, k, n_draws=200, rng=None):
    """Normalised recovery of every latent for n_draws random Gaussian p x k encoders (full-space p).
    Isotropic-noise models (reduced or not) use the exact Gram-matrix form, so p_full is respected."""
    rng = rng if rng is not None else np.random.default_rng(10_000)
    ceil = model.r2_ceiling()
    out = np.empty((n_draws, model.K))
    if model.isotropic:
        p_full = model.p_full or model.p
        B, Rr = np.linalg.qr(model.L)                   # L = B Rr; B^T W and the complement are independent
        sg = np.where(np.diag(Rr) < 0, -1.0, 1.0)       # canonical signs: identical draws for full and reduced
        B, Rr = B * sg, sg[:, None] * Rr
        r = B.shape[1]
        S, s2 = model.Sigma_s, model.noise_var
        for i in range(n_draws):
            G1 = rng.standard_normal((r, k))
            G2 = rng.standard_normal((p_full - r, k))
            WtW = G1.T @ G1 + G2.T @ G2
            WL = G1.T @ Rr
            Cxx = WL @ S @ WL.T + s2 * WtW
            c = WL @ S
            out[i] = np.einsum("ij,ij->j", c, np.linalg.solve(Cxx, c)) / model.var_s / ceil
    else:
        C0, Cxs = model.C(0), model.Cxs(0)
        for i in range(n_draws):
            out[i] = r2_latents(rng.standard_normal((model.p, k)), C0, Cxs, model.var_s) / ceil
    return out


def subspace_distance(W, Wstar):
    """1 - ||P_W P_W*||_F^2 / k (Euclidean projectors; k = dim W*)."""
    A, B = orth_cols(W), orth_cols(Wstar)
    return float(1 - np.sum((A.T @ B) ** 2) / B.shape[1])


# ============================================================================ simulation
def _sqrtm_psd(C):
    w, V = np.linalg.eigh(sym(np.atleast_2d(C)))
    return V * np.sqrt(np.clip(w, 0, None))


def simulate_latents(model: Model, T, rng):
    """One stationary trajectory (T x K), started from N(0, Sigma_s) (no burn-in needed)."""
    K = model.K
    E = rng.standard_normal((T, K)) @ _sqrtm_psd(model.Q).T
    E[0] = _sqrtm_psd(model.Sigma_s) @ rng.standard_normal(K)
    A = model.A
    if np.allclose(A, np.diag(np.diag(A))):
        S = np.empty((T, K))
        for j in range(K):
            S[:, j] = lfilter([1.0], [1.0, -A[j, j]], E[:, j])
        return S
    lam, V = np.linalg.eig(A)
    if np.linalg.cond(V) < 1e6:
        Y = np.linalg.solve(V, E.T.astype(complex)).T
        for j in range(K):
            Y[:, j] = lfilter([1.0], [1.0, -lam[j]], Y[:, j])
        return np.real(Y @ V.T)
    S = np.empty((T, K))
    S[0] = E[0]
    for t in range(1, T):
        S[t] = A @ S[t - 1] + E[t]
    return S


def _noise(R, T, n, rng):
    if R is None:
        return 0.0
    if np.ndim(R) == 0:
        return np.sqrt(float(R)) * rng.standard_normal((T, n))
    if np.ndim(R) == 1:
        return rng.standard_normal((T, n)) * np.sqrt(np.asarray(R, float))
    return rng.standard_normal((T, n)) @ _sqrtm_psd(R).T


def simulate(model: Model, T, rng, aug=False):
    """(X, S): X (T x p, or p + q with aug), S (T x K)."""
    S = simulate_latents(model, T, rng)
    X = S @ model.L.T + _noise(model.R, T, model.p, rng)
    if aug and model.q:
        Y = S @ model.L_extra.T + _noise(model.R_extra, T, model.q, rng)
        X = np.hstack([X, Y])
    return X, S


def simulate_many(model: Model, n_traj, T, rng, aug=False):
    return [simulate(model, T, rng, aug) for _ in range(n_traj)]


# ============================================================================ empirical moments
def empirical_moments(Xs, hs, center="pooled", common_inputs=False):
    """Lagged moments from independent trajectories Xs (list of n_i x p arrays).

    For each horizon h, inputs are x_t and targets x_{t+h} with both in the same trajectory (n_i - h pairs per
    trajectory; with common_inputs, n_i - max(hs) pairs for every h, so multi-horizon objectives share inputs).
    center: 'pooled' (inputs and targets centred by their own means over all training pairs, as pns.rrr) or
    'per_traj' (each trajectory centred separately; absorbs within-window slow variance).
    Returns EmpMoments with cin[h], cout[h], cross[h], c0 (lag-0 covariance, pooled centring) and n_pairs[h]."""
    p = Xs[0].shape[1]
    H = max(hs) if hs else 0
    acc = {h: dict(S01=np.zeros((p, p)), S00=np.zeros((p, p)), S11=np.zeros((p, p)),
                   s0=np.zeros(p), s1=np.zeros(p), n=0) for h in hs}
    Sall, sall, nall = np.zeros((p, p)), np.zeros(p), 0
    for X in Xs:
        n = len(X)
        XtX, sx = X.T @ X, X.sum(0)
        Sall += XtX
        sall += sx
        nall += n
        for h in hs:
            if common_inputs:
                lo1, hi1 = h, n - H + h
                hi0 = n - H
            else:
                lo1, hi1, hi0 = h, n, n - h
            npair = hi0
            if npair <= 0:
                continue
            X0, X1 = X[:hi0], X[lo1:hi1]
            S00 = XtX - X[hi0:].T @ X[hi0:]
            S11 = XtX - X[:lo1].T @ X[:lo1] - X[hi1:].T @ X[hi1:]
            S01 = X0.T @ X1
            s0, s1 = X0.sum(0), X1.sum(0)
            a = acc[h]
            if center == "per_traj":
                m0, m1 = s0 / npair, s1 / npair
                S00 = S00 - npair * np.outer(m0, m0)
                S11 = S11 - npair * np.outer(m1, m1)
                S01 = S01 - npair * np.outer(m0, m1)
                s0, s1 = 0 * s0, 0 * s1
            a["S00"] += S00
            a["S11"] += S11
            a["S01"] += S01
            a["s0"] += s0
            a["s1"] += s1
            a["n"] += npair
    d = {"p": p, "cin": {}, "cout": {}, "cross": {}, "n_pairs": {}}
    for h in hs:
        a = acc[h]
        N = a["n"]
        d["n_pairs"][h] = N
        if N == 0:
            continue
        m0, m1 = a["s0"] / N, a["s1"] / N
        d["cin"][h] = sym(a["S00"] / N - np.outer(m0, m0))
        d["cout"][h] = sym(a["S11"] / N - np.outer(m1, m1))
        d["cross"][h] = a["S01"] / N - np.outer(m0, m1)
    mu = sall / nall
    d["c0"] = sym(Sall / nall - np.outer(mu, mu))
    d["n"] = nall
    return EmpMoments(d)


@dataclass
class RawMoments:
    """Raw (uncentred) lag-0 sums of x and s over a set of trajectories."""
    n: int
    sx: np.ndarray
    ss: np.ndarray
    Sxx: np.ndarray
    Sxs: np.ndarray
    Sss: np.ndarray

    @classmethod
    def from_data(cls, Xs, Ss):
        p, K = Xs[0].shape[1], Ss[0].shape[1]
        out = cls(0, np.zeros(p), np.zeros(K), np.zeros((p, p)), np.zeros((p, K)), np.zeros((K, K)))
        for X, S in zip(Xs, Ss):
            out.n += len(X)
            out.sx += X.sum(0)
            out.ss += S.sum(0)
            out.Sxx += X.T @ X
            out.Sxs += X.T @ S
            out.Sss += S.T @ S
        return out

    def about(self, mx, ms):
        """Second moments about the given means (sums, not averages)."""
        n = self.n
        Sxx = self.Sxx - np.outer(self.sx, mx) - np.outer(mx, self.sx) + n * np.outer(mx, mx)
        Sxs = self.Sxs - np.outer(self.sx, ms) - np.outer(mx, self.ss) + n * np.outer(mx, ms)
        Sss = self.Sss - np.outer(self.ss, ms) - np.outer(ms, self.ss) + n * np.outer(ms, ms)
        return Sxx, Sxs, Sss


def readout_r2(W, train: RawMoments, test: RawMoments | None = None):
    """R^2 of every latent from a linear readout of W^T x (with intercept) fitted on `train`, scored on `test`
    (out of sample, reference = training mean) or on `train` itself when test is None (in-sample)."""
    mx, ms = train.sx / train.n, train.ss / train.n
    Sxx, Sxs, _ = train.about(mx, ms)
    Wo = orth_cols(W)
    F, c = Wo.T @ Sxx @ Wo, Wo.T @ Sxs
    beta = np.linalg.lstsq(F, c, rcond=None)[0]           # k x K
    ev = test if test is not None else train
    Txx, Txs, Tss = ev.about(mx, ms)
    sse = np.diag(Tss) - 2 * np.einsum("ij,ij->j", beta, Wo.T @ Txs) + np.einsum("ij,ij->j", beta, Wo.T @ Txx @ Wo @ beta)
    return 1 - sse / np.diag(Tss)


# ============================================================================ analytic rule
def rule_eigs(method, variances, rho_h, noise, lam=0.0):
    """Per-latent eigenvalue of the objective for independent latents with orthonormal loadings and white
    isotropic noise: rrr (sigma^2 rho^h)^2 / (sigma^2 + noise + lam); cca sigma^2 rho^h / (sigma^2 + noise + lam)
    (a canonical correlation, i.e. the singular value of the whitened cross-covariance, with the output side
    ridge-regularised by the same lam); pca sigma^2 + noise."""
    v, r = np.asarray(variances, float), np.asarray(rho_h, float)
    if method == "rrr":
        return (v * r) ** 2 / (v + noise + lam)
    if method == "cca":
        return v * r / (v + noise + lam)
    if method == "pca":
        return v + noise
    raise ValueError(method)


def rule_rank_ok(method, variances, rho_h, noise, lam, k, j=0):
    """True if latent j's rule eigenvalue ranks within the top k of the K latent eigenvalues."""
    e = rule_eigs(method, variances, rho_h, noise, lam)
    return int(np.sum(e > e[j])) < k


def boundary_search(f, lo=-6.0, hi=4.0, n_grid=41, tol=1e-4, thr=0.5):
    """Boundary of {x : f(x) >= thr} on [lo, hi] (x = log10 ratio). Returns dict with
    boundary: the smallest x such that f >= thr at every grid point above it (bisection-refined), -inf if f >= thr
    everywhere, +inf if f < thr at the top; n_cross: number of sign changes on the grid (> 1 = non-monotone);
    crossings: all bisection-refined crossings."""
    xs = np.linspace(lo, hi, n_grid)
    vals = np.array([f(x) for x in xs])
    ok = vals >= thr
    idx = np.nonzero(ok[1:] != ok[:-1])[0]
    crossings = []
    for i in idx:
        a, b = xs[i], xs[i + 1]
        fa_ok = ok[i]
        while b - a > tol:
            c = (a + b) / 2
            if (f(c) >= thr) == fa_ok:
                a = c
            else:
                b = c
        crossings.append((a + b) / 2)
    if ok.all():
        bnd = -np.inf
    elif not ok[-1]:
        bnd = np.inf
    else:
        last_bad = np.nonzero(~ok)[0].max()
        j = list(idx).index(last_bad)
        bnd = crossings[j]
    return {"boundary": bnd, "n_cross": len(idx), "crossings": crossings, "grid": xs, "vals": vals}
