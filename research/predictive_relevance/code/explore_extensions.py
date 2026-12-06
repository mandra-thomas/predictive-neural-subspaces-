"""Exploratory numerical observations for MATHEMATICAL_FRAMEWORK.md (Sections 6 to 9). Not theorems; each block states
what it computes. Small and single-threaded. Writes code/out/explore_extensions.json.

  E1  proxies: (a) a temporally smoothed (Wiener) proxy of a slow nuisance; (b) a contaminated proxy q = g z + d + e:
      where does same-time residualisation help or harm recovery of z?
  E2  multi-horizon at matched capacity: shared rank-2 vs separate rank-1 + rank-1 (neither dominates).
  E3  nonstationary nuisance: per-window recovery vs recovery at the expected windowed covariance (random-walk drift).
  E4  indirect influence: a low-variance latent driving a high-variance latent; RRR vs PCA.
  E5  finite sample: does a strong slow nuisance (also inside the rank budget) slow the estimation of a weak latent?
  E6  exact per-window recovery probability under a random-walk nuisance from the Brownian functional (predicts E3).
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np
from scipy.signal import lfilter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from linalg_core import LDS, diag_ar1_lds, msqrt_inv, multi_horizon_population, recovery, rrr_population, sym, orth

OUT = HERE / "out"
RES = {}


def rnd_orth(p, K, rng):
    return np.linalg.qr(rng.standard_normal((p, K)))[0]


# ------------------------------------------------------------------------------------------------ E1
def e1():
    out = {}
    # (a) Wiener-smoothed proxy of a slow AR(1) nuisance: residual u = d - F q, F = S_d / (S_d + S_e) (two-sided).
    nfft = 2 ** 20
    w = 2 * np.pi * np.arange(nfft) / nfft
    vd, n, h = 2.0, 1.0, 4
    rows = []
    for td in (50.0, 500.0, 5000.0):
        rd = np.exp(-1 / td)
        Sd = (1 - rd ** 2) / np.abs(1 - rd * np.exp(-1j * w)) ** 2          # unit-variance AR(1) spectrum
        for ve in (1.0, 4.0):
            Se = ve * np.ones_like(w)
            Su = Sd * Se / (Sd + Se)
            gam = np.real(np.fft.ifft(Su))                                    # autocovariance of the residual
            r2_raw = 1 / (1 + ve)
            r2_smooth = 1 - gam[0]
            eig_none = (vd * rd ** h) ** 2 / (vd + n)
            eig_raw = (vd * (1 - r2_raw) ** 2 * rd ** h) ** 2 / (vd * (1 - r2_raw) + n)
            eig_smooth = (vd * gam[h]) ** 2 / (vd * gam[0] + n)
            rows.append({"tau_d": td, "proxy_noise_var": ve, "reliability_raw": round(r2_raw, 4),
                         "reliability_smoothed": round(float(r2_smooth), 4), "nuis_eig_unadjusted": eig_none,
                         "nuis_eig_raw_proxy": eig_raw, "nuis_eig_smoothed_proxy": float(eig_smooth)})
    out["smoothed_proxy"] = rows
    # (b) contaminated proxy, same-time residualisation at both ends; rank-1 RRR, h = 4, orthogonal loadings
    rng = np.random.default_rng(21)
    p, n, h = 20, 1.0, 4
    tz, td = 20.0, 500.0
    rz, rd = np.exp(-1 / tz), np.exp(-1 / td)
    ab = rnd_orth(p, 2, rng)
    a, b = ab[:, 0], ab[:, 1]
    vd = 2.0
    grid = []
    for ratio in (0.03, 0.1, 0.3, 1.0, 3.0):
        vz = ratio * vd
        for ve in (0.1, 1.0):
            for g in (0.0, 0.25, 0.5, 1.0, 2.0):
                Lf = np.vstack([np.column_stack([np.sqrt(vz) * a, np.sqrt(vd) * b]), [g, 1.0]])
                m = LDS(np.diag([rz, rd]), np.diag([1 - rz ** 2, 1 - rd ** 2]), Lf, R=np.diag(np.r_[n * np.ones(p), ve]))
                C0f, Chf = m.C(0), m.C(h)
                X, Q = slice(0, p), p
                beta = C0f[X, Q] / C0f[Q, Q]
                C0r = C0f[X, X] - np.outer(beta, C0f[Q, X])
                Chr = Chf[X, X] - np.outer(beta, Chf[Q, X]) - np.outer(Chf[X, Q], beta) + Chf[Q, Q] * np.outer(beta, beta)
                cxs = m.cov_xs()[X]                     # Cov(x, (z, d)); latents unit variance here
                cxs_r = cxs - np.outer(beta, m.cov_xs()[Q])   # Cov(x_res, (z, d))
                W0 = rrr_population(C0f[X, X], Chf[X, X], 1)["enc"]
                W1 = rrr_population(C0r, Chr, 1)["enc"]
                ceil = float(cxs[:, 0] @ np.linalg.solve(C0f[X, X], cxs[:, 0]))      # x-only ceiling
                r2 = lambda W, C, c: float((W.T @ c) @ np.linalg.solve(W.T @ C @ W, W.T @ c))
                grid.append({"ratio": ratio, "proxy_noise_var": ve, "g": g,
                             "corr_q_z": round(g / np.sqrt(g * g + 1 + ve), 3),
                             "rec_z_unadjusted": round(r2(W0, C0f[X, X], cxs[:, 0]) / ceil, 3),
                             "rec_z_residualised": round(r2(W1, C0r, cxs_r[:, 0]) / ceil, 3)})
    out["contaminated_proxy"] = grid
    RES["E1"] = out
    print("E1 smoothed proxy:")
    for r in rows:
        print("  ", r)
    print("E1 contaminated proxy (rec_z unadjusted -> residualised):")
    for r in grid:
        print("  ", r)


# ------------------------------------------------------------------------------------------------ E2
def e2():
    """Commuting case, three latents. Shared rank-2 encoder for {h1, h2} vs concatenated rank-1 encoders at h1 and h2."""
    rng = np.random.default_rng(22)
    p, n = 30, 1.0
    L = rnd_orth(p, 3, rng)
    cases = {
        # z top at h2 only; d1 and d2 large in aggregate -> separate recovers z, shared does not
        "separate_wins": (np.array([0.5, 4.0, 3.0]), np.array([300.0, 8.0, 10.0])),
        # V6-like: z second everywhere, first in aggregate -> shared recovers z and one nuisance; separate gets both nuisances
        "shared_wins": (np.array([0.55, 3.0, 0.35]), np.array([40.0, 6.0, 2000.0])),
    }
    res = {}
    for name, (var, tau) in cases.items():
        m = diag_ar1_lds(var, tau, L, noise=n)
        H = (1, 64) if name == "separate_wins" else (8, 16)
        shared = multi_horizon_population(m.C(0), [m.C(h) for h in H], [1.0, 1.0], 2)["enc"]
        sep = np.hstack([rrr_population(m.C(0), m.C(h), 1)["enc"] for h in H])
        res[name] = {"horizons": H,
                     "shared_rank2_rec": [round(recovery(shared, m.C(0), m.cov_xs(), var, j), 3) for j in range(3)],
                     "separate_1+1_rec": [round(recovery(sep, m.C(0), m.cov_xs(), var, j), 3) for j in range(3)]}
    RES["E2"] = res
    print("E2 matched capacity (recovery of z, d1, d2):", json.dumps(res))


# ------------------------------------------------------------------------------------------------ E3
def e3():
    """Random-walk nuisance d on a fixed loading b, stationary z on a, isotropic white noise; window T, mean removed.
    Per window: covariances built from the window's own latent autocovariances (noise treated as exactly white so
    only the nuisance's non-ergodicity is examined). Compare recovery at the mean covariance (the 'expected windowed
    covariance' estimand) with the distribution of per-window recoveries."""
    rng = np.random.default_rng(23)
    p, n, h, T, nwin = 20, 1.0, 4, 20000, 300
    tz = 20.0
    rz = np.exp(-1 / tz)
    ab = rnd_orth(p, 2, rng)
    a, b = ab[:, 0], ab[:, 1]
    # step SD chosen so the expected window variance of d is 2: q (T^2 - 1) / (6 T) = 2
    q = 2.0 * 6 * T / (T ** 2 - 1)
    res = {}
    for vz in (0.05, 0.2, 0.6, 1.0, 1.5, 2.5):
        recs, S0s, Shs = [], [], []
        for _ in range(nwin):
            e = rng.standard_normal(T) * np.sqrt(1 - rz ** 2)
            e[0] = rng.standard_normal()
            z = np.sqrt(vz) * lfilter([1.0], [1.0, -rz], e)
            d = np.cumsum(rng.standard_normal(T) * np.sqrt(q))
            S = np.column_stack([z, d])
            S = S - S.mean(0)
            S0 = S.T @ S / T
            Sh = S[:-h].T @ S[h:] / (T - h)
            S0s.append(S0); Shs.append(Sh)
            L = np.column_stack([a, b])
            C0 = L @ S0 @ L.T + n * np.eye(p)
            Ch = L @ Sh @ L.T
            W = rrr_population(C0, Ch, 1)["enc"]
            cz = L @ S0[:, 0]
            recs.append(((W.T @ cz) ** 2 / (W.T @ C0 @ W)).item() / float(cz @ np.linalg.solve(C0, cz)))
        L = np.column_stack([a, b])
        S0m, Shm = np.mean(S0s, 0), np.mean(Shs, 0)
        C0, Ch = L @ S0m @ L.T + n * np.eye(p), L @ Shm @ L.T
        W = rrr_population(C0, Ch, 1)["enc"]
        cz = L @ S0m[:, 0]
        rec_mean = ((W.T @ cz) ** 2 / (W.T @ C0 @ W)).item() / float(cz @ np.linalg.solve(C0, cz))
        dvar = np.array([s[1, 1] for s in S0s])
        res[f"vz={vz}"] = {"rec_at_expected_cov": round(rec_mean, 3), "mean_per_window_rec": round(float(np.mean(recs)), 3),
                           "share_windows_recovered": round(float(np.mean(np.array(recs) > 0.5)), 3),
                           "window_var_d_mean": round(float(dvar.mean()), 3), "window_var_d_cv": round(float(dvar.std() / dvar.mean()), 3)}
    RES["E3"] = res
    print("E3 random-walk nuisance, per-window vs expected-covariance recovery:", json.dumps(res, indent=1))


# ------------------------------------------------------------------------------------------------ E4
def e4():
    """Indirect influence. z (variance 0.3, tau 30) drives a fast observed latent w (w_{t+1} = 0.5 w_t + kappa z_t +
    noise); a slow nuisance d (variance 2, tau 500); orthogonal loadings, unit isotropic noise. As kappa grows, z's
    lagged cross-covariance with future activity grows while its own variance is fixed. Rank-1 recovery of z by PCA
    and by RRR at h = 1, 4, 16. (A first version with var_z = 0.02 showed no effect at any kappa: a latent that is
    barely decodable from x_t cannot serve as a predictor, whatever its causal influence; see Sec. 4.)"""
    rng = np.random.default_rng(24)
    p = 20
    Lo = rnd_orth(p, 3, rng)
    res = []
    for kappa in (0.0, 0.5, 1.0, 2.0, 4.0):
        rz, rw, rd = np.exp(-1 / 30), 0.5, np.exp(-1 / 500)
        A = np.array([[rz, 0, 0], [kappa, rw, 0], [0, 0, rd]])
        Q = np.diag([0.3 * (1 - rz ** 2), 0.3, 2.0 * (1 - rd ** 2)])
        m = LDS(A, Q, Lo)
        varS = np.diag(m.S)
        row = {"kappa": kappa, "var_z": round(varS[0], 3), "var_w": round(varS[1], 3), "var_d": round(varS[2], 3)}
        ev, U = np.linalg.eigh(m.C(0))
        row["rec_z_PCA1"] = round(recovery(U[:, [-1]], m.C(0), m.cov_xs(), varS, 0), 3)
        for h in (1, 4, 16):
            row[f"rec_z_RRR_h{h}"] = round(recovery(rrr_population(m.C(0), m.C(h), 1)["enc"], m.C(0), m.cov_xs(), varS, 0), 3)
        res.append(row)
    RES["E4"] = res
    print("E4 indirect influence:", json.dumps(res))


# ------------------------------------------------------------------------------------------------ E5
def e5():
    """Finite sample. Weak z (var 0.3, tau 20) on a; optionally strong slow d (var 2, tau 500) on b (orthogonal).
    Rank budget includes everything that is present (k = 1 without d, k = 2 with d), so in population z is always
    recovered; the question is whether d slows the estimation of z's direction. p = 40, h = 4, lam_frac 1e-3.
    Metric: population normalised recovery of z by the learned encoder."""
    rng = np.random.default_rng(25)
    p, n, h = 40, 1.0, 4
    ab = rnd_orth(p, 2, rng)
    out = {}
    for with_d in (False, True):
        var = np.array([0.3, 2.0]) if with_d else np.array([0.3])
        tau = np.array([20.0, 500.0]) if with_d else np.array([20.0])
        L = ab[:, :len(var)]
        m = diag_ar1_lds(var, tau, L, noise=n)
        k = len(var)
        rho = np.exp(-1 / tau)
        for N in (1000, 4000, 16000, 64000):
            recs = []
            for s in range(10):
                E = rng.standard_normal((len(var), N)) * np.sqrt(var[:, None] * (1 - rho[:, None] ** 2))
                E[:, 0] = rng.standard_normal(len(var)) * np.sqrt(var)
                S = np.vstack([lfilter([1.0], [1.0, -r], e) for r, e in zip(rho, E)]).T
                X = S @ L.T + rng.standard_normal((N, p)) * np.sqrt(n)
                Xa, Xb = X[:-h] - X[:-h].mean(0), X[h:] - X[h:].mean(0)
                C0 = Xa.T @ Xa / len(Xa)
                Ch = Xa.T @ Xb / len(Xa)
                lam = 1e-3 * np.trace(C0) / p
                W = rrr_population(C0, Ch, k, lam)["enc"]
                recs.append(recovery(W, m.C(0), m.cov_xs(), var, 0))
            out[f"with_d={with_d},N={N}"] = {"median": round(float(np.median(recs)), 3), "min": round(float(np.min(recs)), 3)}
    RES["E5"] = out
    print("E5 finite sample:", json.dumps(out, indent=1))


# ------------------------------------------------------------------------------------------------ E6
def e6():
    """Exact prediction of E3's per-window recovery probability from the Brownian functional
    Q = int_0^1 (W - Wbar)^2 = sum_k xi_k^2 / (pi^2 k^2). A window's nuisance variance is V_w = 12 Q x (mean 2), its
    lag-4 autocovariance ~ V_w (h << T), and rank-1 RRR recovers z iff V_w^2 / (V_w + n) < (v_z rho_z^4)^2 / (v_z + n)."""
    rng = np.random.default_rng(26)
    K, M = 400, 400000
    lam = 1 / (np.pi ** 2 * np.arange(1, K + 1) ** 2)
    Q = np.full(M, 1 / 6 - lam.sum())
    for l in lam:
        Q += l * rng.standard_normal(M) ** 2
    rz, h, n = np.exp(-1 / 20), 4, 1.0
    out = {"Q_mean": float(Q.mean()), "Q_sd": float(Q.std())}
    for vz in (0.6, 1.0, 1.5, 2.5):
        ez = (vz * rz ** h) ** 2 / (vz + n)
        vstar = (ez + np.sqrt(ez ** 2 + 4 * ez * n)) / 2
        out[f"vz={vz}"] = round(float(np.mean(12 * Q < vstar)), 3)
    RES["E6"] = out
    print("E6 predicted per-window recovery probability:", json.dumps(out))


if __name__ == "__main__":
    for f in (sys.argv[1:] or ["e1", "e2", "e3", "e4", "e5", "e6"]):
        globals()[f]()
    OUT.mkdir(exist_ok=True)
    (OUT / "explore_extensions.json").write_text(json.dumps(RES, indent=1, default=float))
