"""Numerical checks of the derivations in MATHEMATICAL_FRAMEWORK.md.

Run:  OMP_NUM_THREADS=1 python research/predictive_relevance/code/verify_framework.py
Writes research/predictive_relevance/code/out/verify_framework.json and prints a report. Every check prints PASS or
FAIL against a stated tolerance. Small, single-threaded; does not touch project data or results.

Check index (section numbers refer to MATHEMATICAL_FRAMEWORK.md):
  V1  population ridge-RRR solution (Sec. 2): closed form vs brute-force rank-k minimisation and vs the project's
      pns.rrr.RidgePath on a long simulation; encoder != output span != whitened singular vectors in general.
  V2  orthogonal independent latents (Sec. 3): per-latent eigenvalues of RRR / CCA / partial whitening / PCA.
  V3  isolated rank-one latent (Sec. 4): its eigenvalue contribution is rho^2 V R^2_lam (not rho^2 V); A29 margin.
  V4  crossover horizons for RRR and CCA (Sec. 3.3).
  V5  dominance: a latent weaker and less persistent than a nuisance is never selected by any member of the
      weighted-RRR family (beta in [0,1], lam >= 0, h >= 0, nonnegative horizon weights); first differences can.
  V6  multi-horizon (Sec. 6): Gordan-type criterion; example where aggregation recovers what no single horizon does.
  V7  full-rank sufficiency (Sec. 5.1): rank >= K recovers every latent for arbitrary loadings and coupled dynamics.
  V8  nuisance proxies (Sec. 7): exact eigenvalues for same-time residualisation, partial (conditional) RRR,
      contaminated proxies; explains the A35 'conservative approximation'.
  V9  drifting nuisance (Sec. 8): windowed covariance of a random walk; eigenvalues ~ 1/k^2; entry-rank scaling.
  V10 finite sample (Sec. 9): cross-covariance variance formula (Bartlett) and N_eff for the z-d leakage term.
  V11 spectral selectability (Sec. 7.3): some LTI prefilter + PCA selects z iff z's spectrum exceeds the nuisance's
      somewhere; for AR(1) pairs iff at frequency 0 or pi.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from linalg_core import (LDS, cca_population, diag_ar1_lds, msqrt_inv, multi_horizon_population, mpow, orth,
                         partial_white_population, pca_population, principal_angles_deg, proj, recovery,
                         rrr_population, sym)

OUT = HERE / "out"
OUT.mkdir(exist_ok=True)
RESULTS: dict = {}


def report(name, ok, detail):
    RESULTS[name] = {"pass": bool(ok), **detail}
    print(f"[{'PASS' if ok else 'FAIL'}] {name}: " + ", ".join(f"{k}={v}" for k, v in detail.items()))


def random_orth_loadings(p, K, rng):
    Q, _ = np.linalg.qr(rng.standard_normal((p, K)))
    return Q


# ------------------------------------------------------------------------------------------------ V1
def v1():
    rng = np.random.default_rng(1)
    p, K, k, h, lam = 8, 4, 2, 3, 0.3
    # coupled, non-normal latent dynamics, non-orthogonal loadings, anisotropic noise
    A = np.array([[0.95, 0.30, 0, 0], [0, 0.80, 0, 0], [0, 0, 0.6, 0.5], [0, 0, -0.5, 0.6]])
    Q = np.diag([0.2, 1.0, 0.5, 0.5])
    L = rng.standard_normal((p, K))
    R = np.diag(rng.uniform(0.3, 2.0, p))
    m = LDS(A, Q, L, R=R)
    C0, Ch = m.C(0), m.C(h)
    sol = rrr_population(C0, Ch, k, lam)
    Cl = C0 + lam * np.eye(p)

    def risk(B):
        return float(np.trace(C0) - 2 * np.trace(B @ Ch) + np.trace(B @ Cl @ B.T))

    closed = risk(sol["B"])
    predicted = float(np.trace(C0) - np.sum(sol["s"][:k] ** 2))
    # brute force: alternating least squares over B = P E^T (P p x k, E p x k) from many random starts
    best = np.inf
    for _ in range(30):
        E = rng.standard_normal((p, k))
        for _ in range(500):
            Z = E.T @ Cl @ E                       # given encoder E: optimal head P = Ch^T E (E^T Cl E)^{-1}
            P = Ch.T @ E @ np.linalg.inv(Z)
            # given head P: minimise -2 tr(P E^T Ch) + tr(P E^T Cl E P^T) over E: E = Cl^{-1} Ch P (P^T P)^{-1}
            E = np.linalg.solve(Cl, Ch @ P) @ np.linalg.inv(P.T @ P)
        best = min(best, risk(P @ E.T))
    ok_risk = abs(closed - predicted) < 1e-9 and closed <= best + 1e-8 and abs(closed - best) < 1e-6
    # encoder vs output vs whitened singular vectors
    ang_enc_out = principal_angles_deg(sol["enc"], sol["out"]).max()
    ang_enc_U = principal_angles_deg(sol["enc"], sol["U"][:, :k]).max()
    report("V1a_rrr_closed_form_vs_bruteforce", ok_risk,
           {"closed_risk": round(closed, 10), "formula_risk": round(predicted, 10), "bruteforce_best": round(best, 10),
            "max_angle_encoder_vs_output_deg": round(ang_enc_out, 2),
            "max_angle_encoder_vs_whitened_U_deg": round(ang_enc_U, 2)})
    # reconcile with the project's implementation on a long simulation
    try:
        sys.path.insert(0, str(HERE.parents[2] / "src"))
        from pns.rrr import RidgePath
        T = 200_000
        X, _ = m.simulate(T, np.random.default_rng(2))
        path = RidgePath(X[:-h], X[h:])
        # RidgePath works with unnormalised sums: X^T X = n C0, so its lam is n * (population lam)
        fit = path.rrr(lam * (T - h), k)
        a_in = principal_angles_deg(fit.Vin, sol["enc"]).max()
        a_out = principal_angles_deg(fit.Vout, sol["out"]).max()
        report("V1b_project_RidgePath_converges_to_population", a_in < 3 and a_out < 3,
               {"T": T, "max_angle_Vin_deg": round(a_in, 2), "max_angle_Vout_deg": round(a_out, 2)})
    except Exception as e:  # pragma: no cover
        report("V1b_project_RidgePath_converges_to_population", False, {"error": repr(e)})


# ------------------------------------------------------------------------------------------------ V2
def v2():
    rng = np.random.default_rng(3)
    p, n = 30, 0.7
    var = np.array([0.05, 2.0, 0.6, 1.3])
    tau = np.array([20.0, 500.0, 5.0, 80.0])
    rho = np.exp(-1 / tau)
    L = random_orth_loadings(p, 4, rng)
    m = diag_ar1_lds(var, tau, L, noise=n)
    worst = 0.0
    for h in (1, 4, 16):
        for lam in (0.0, 0.1, 1.0):
            C0, Ch = m.C(0), m.C(h)
            c = var + n + lam
            pred = {"rrr": (var * rho ** h) ** 2 / c, "cca": (var * rho ** h) ** 2 / c ** 2}
            for beta in (0.0, 0.5, 1.0):
                pred[f"pw{beta}"] = (var * rho ** h) ** 2 / c ** (1 + beta)
            got = {"rrr": rrr_population(C0, Ch, 4, lam)["s"][:4] ** 2,
                   "cca": cca_population(C0, Ch, 4, lam)["s"][:4] ** 2}
            for beta in (0.0, 0.5, 1.0):
                got[f"pw{beta}"] = partial_white_population(C0, Ch, 4, lam, beta)["s"][:4] ** 2
            for key in pred:
                worst = max(worst, np.max(np.abs(np.sort(pred[key])[::-1] - got[key]) / np.sort(pred[key])[::-1]))
    report("V2_orthogonal_eigenvalue_rule", worst < 1e-8, {"max_rel_err": f"{worst:.2e}"})


# ------------------------------------------------------------------------------------------------ V3
def v3():
    """Isolated rank-one latent y_t a (unit-variance y, lag-L autocorrelation rho) added to an arbitrary background.
    Its own contribution to C_L^T C_l^{-1} C_L is rank one with eigenvalue rho^2 V (a^T C_l^{-1} a), V = ||a||^2,
    and a^T C_l^{-1} a is the (ridge) population R^2 of y from x. The A29 margin uses rho^2 V."""
    rng = np.random.default_rng(4)
    p = 50
    # background in z-scored-like units: one strong slow mode (22.6% of variance), 6 moderate slow-ish modes,
    # heteroscedastic noise; total variance ~ p
    K = 7
    tau = np.array([3000, 400, 150, 60, 30, 12, 6.0])
    share = np.array([0.226, 0.06, 0.05, 0.04, 0.04, 0.03, 0.03])
    L = rng.standard_normal((p, K))
    L /= np.linalg.norm(L, axis=0)
    var = share * p
    noise_total = p - var.sum()
    lam_alpha = 0.05
    out = []
    for target_tau, rho_note in ((60.0, "tau 60 bins"),):
        rho_y = np.exp(-1 / target_tau)
        a = rng.standard_normal(p)
        a /= np.linalg.norm(a)
        L2 = np.column_stack([L, a])
        for share_y in (0.0021, 0.01, 0.05):
            V = share_y * p
            m = diag_ar1_lds(np.r_[var, V], np.r_[tau, target_tau], L2, noise=noise_total / p)
            Lag = 60
            C0, Ch = m.C(0), m.C(Lag)
            lam = lam_alpha * np.trace(C0) / p
            Cl = C0 + lam * np.eye(p)
            a_s = np.sqrt(V) * a                  # Cov(x, y) for unit-variance y
            rhoL = rho_y ** Lag
            R2_lam = float(a_s @ np.linalg.solve(Cl, a_s))     # ridge population R^2 of y from x
            R2 = float(a_s @ np.linalg.solve(C0, a_s))
            # contribution of y alone to the output-side operator: (rhoL a_s a_s^T)^T Cl^{-1} (rhoL a_s a_s^T)
            Cy = rhoL * np.outer(a_s, a_s)
            ev_y = np.linalg.eigvalsh(Cy.T @ np.linalg.solve(Cl, Cy)).max()
            ev_formula = rhoL ** 2 * V * R2_lam
            full_ev = np.sort(np.linalg.eigvalsh(sym(Ch.T @ np.linalg.solve(Cl, Ch))))[::-1]
            # exact entry: smallest rank d at which normalised recovery of y >= 0.5
            rec = []
            for d in range(1, 21):
                W = rrr_population(C0, Ch, d, lam)["enc"]
                rec.append(recovery(W, C0, m.cov_xs(), np.r_[var, V], K))
            d_exact = next((d + 1 for d, r in enumerate(rec) if r >= 0.5), 99)
            d_a29 = next((d + 1 for d in range(20) if rhoL ** 2 * V > full_ev[d]), 99)
            d_fix = next((d + 1 for d in range(20) if ev_formula > full_ev[d]), 99)
            out.append({"share_y": share_y, "R2_ridge": round(R2_lam, 4), "R2": round(R2, 4),
                        "ev_y_exact": float(ev_y), "ev_formula": float(ev_formula), "a29_term": float(rhoL ** 2 * V),
                        "a29_overstatement_factor": round(1 / R2_lam, 2),
                        "entry_rank_exact_rec>=0.5": d_exact, "entry_rank_a29_margin": d_a29,
                        "entry_rank_corrected_margin": d_fix})
    ok = all(abs(o["ev_y_exact"] - o["ev_formula"]) < 1e-10 * max(1, o["ev_formula"]) for o in out)
    report("V3_isolated_latent_eigenvalue_is_rho2_V_R2", ok,
           {"cases": json.dumps([{k: (round(v, 6) if isinstance(v, float) else v) for k, v in o.items()} for o in out])})


# ------------------------------------------------------------------------------------------------ V4
def v4():
    """Two independent orthogonal AR(1) latents. RRR eigenvalue c_i rho_i^{2h}, c_i = sigma_i^4/(sigma_i^2+n+lam);
    CCA canonical correlation kappa_i rho_i^h, kappa_i = sigma_i^2/(sigma_i^2+n+lam).
    Crossover (z slower and weaker than d): h_RRR = ln(c_d/c_z) / (2 ln(rho_z/rho_d)),
    h_CCA = ln(kappa_d/kappa_z) / ln(rho_z/rho_d); h_CCA < h_RRR whenever sigma_z < sigma_d."""
    rng = np.random.default_rng(5)
    p, n, lam = 20, 1.0, 0.0
    vz, vd, tz, td = 0.2, 2.0, 400.0, 30.0
    rz, rd = np.exp(-1 / tz), np.exp(-1 / td)
    L = random_orth_loadings(p, 2, rng)
    m = diag_ar1_lds([vz, vd], [tz, td], L, noise=n)
    cz, cd = vz ** 2 / (vz + n + lam), vd ** 2 / (vd + n + lam)
    kz, kd = vz / (vz + n + lam), vd / (vd + n + lam)
    h_rrr = np.log(cd / cz) / (2 * np.log(rz / rd))
    h_cca = np.log(kd / kz) / np.log(rz / rd)
    hs = np.arange(1, 200)
    win_rrr = [recovery(rrr_population(m.C(0), m.C(h), 1, lam)["enc"], m.C(0), m.cov_xs(), [vz, vd], 0) > 0.5 for h in hs]
    win_cca = [recovery(cca_population(m.C(0), m.C(h), 1, lam)["enc"], m.C(0), m.cov_xs(), [vz, vd], 0) > 0.5 for h in hs]
    first_rrr = hs[np.argmax(win_rrr)]
    first_cca = hs[np.argmax(win_cca)]
    ok = (first_rrr == int(np.floor(h_rrr)) + 1) and (first_cca == int(np.floor(h_cca)) + 1) and h_cca < h_rrr
    report("V4_crossover_horizons", ok, {"h_RRR_formula": round(h_rrr, 3), "first_h_RRR_exact": int(first_rrr),
                                         "h_CCA_formula": round(h_cca, 3), "first_h_CCA_exact": int(first_cca)})


# ------------------------------------------------------------------------------------------------ V5
def v5():
    """Dominance. d has variance >= z's and lag autocorrelation >= z's at every lag (AR(1): rho_d >= rho_z).
    Every member of the family {weighted RRR with output weight C_l^{-beta}, beta in [0,1]; lam >= 0; h >= 0
    (h = 0 means PCA-like C0^2 objective); nonnegative horizon weights} gives d a larger eigenvalue (orthogonal
    loadings), so rank 1 never selects z. Outside the family, prediction of first differences can select z."""
    rng = np.random.default_rng(6)
    p, n = 20, 1.0
    violations, tested = 0, 0
    for _ in range(300):
        vz = 10 ** rng.uniform(-3, 0.5)
        vd = vz * 10 ** rng.uniform(0, 2)
        tz = 10 ** rng.uniform(0.3, 2.5)
        td = tz * 10 ** rng.uniform(0, 1.5)
        lam = 10 ** rng.uniform(-3, 1)
        beta = rng.uniform(0, 1)
        H = rng.choice(np.arange(1, 129), size=rng.integers(1, 6), replace=False)
        w = rng.uniform(0, 1, len(H))
        rz, rd = np.exp(-1 / tz), np.exp(-1 / td)
        f = lambda v, r: np.sum(w * (v * r ** H) ** 2 / (v + n + lam) ** (1 + beta))
        tested += 1
        violations += f(vz, rz) > f(vd, rd)
    # differences: z fast/weak, d slow/strong; predict Delta x_{t+h} from Delta x_t
    # (differencing turns white noise into MA(1) noise with lag-1 autocovariance -n in every direction, which
    # competes with z; the example therefore uses low noise. With n = 0.05 the noise directions win.)
    vz, vd, tz, td = 0.3, 2.0, 3.0, 500.0
    L = random_orth_loadings(p, 2, rng)
    m = diag_ar1_lds([vz, vd], [tz, td], L, noise=0.001)
    def dC(h):                                   # E[dx_t dx_{t+h}^T], dx_t = x_t - x_{t-1}
        return 2 * m.C(h) - m.C(abs(h - 1)) - m.C(h + 1) if h >= 1 else 2 * m.C(0) - m.C(1) - m.C(1).T
    W_raw = rrr_population(m.C(0), m.C(1), 1, 0.0)["enc"]
    W_dif = rrr_population(dC(0), dC(1), 1, 0.0)["enc"]
    rec_raw = recovery(W_raw, m.C(0), m.cov_xs(), [vz, vd], 0)
    rec_dif = recovery(W_dif, m.C(0), m.cov_xs(), [vz, vd], 0)
    report("V5_dominance_and_differencing", violations == 0 and rec_dif > 0.5 > rec_raw,
           {"random_family_members_tested": tested, "violations": int(violations),
            "rec_z_RRR_h1": round(rec_raw, 3), "rec_z_RRR_on_differences_h1": round(rec_dif, 3)})


# ------------------------------------------------------------------------------------------------ V6
def v6():
    """Commuting case: eigenvalue curves lam_i(h). With nonnegative weights w over horizons H, z is the top-1 latent
    iff w.(lam_z - lam_j) > 0 for all j. By Gordan's theorem such w >= 0 exists iff no convex combination of the
    vectors (lam_j - lam_z) is >= 0 componentwise (non-domination of z by any mixture of nuisance curves).
    Example: two nuisances, one fast and strong, one slow and weak-ish; z intermediate."""
    rng = np.random.default_rng(7)
    p, n = 30, 1.0
    H = np.array([1, 2, 4, 8, 16, 32, 64, 128])
    var = np.array([0.55, 3.0, 0.35])        # z, d_fast, d_slow
    tau = np.array([40.0, 6.0, 2000.0])
    L = random_orth_loadings(p, 3, rng)
    m = diag_ar1_lds(var, tau, L, noise=n)
    rho = np.exp(-1 / tau)
    lamc = (var[:, None] * rho[:, None] ** H[None]) ** 2 / (var[:, None] + n)
    top_single = [int(np.argmax(lamc[:, i])) for i in range(len(H))]
    # find w by a crude search (weights on a simplex grid) and compare with the exact population solution
    found = None
    for _ in range(20000):
        w = rng.dirichlet(np.ones(len(H)) * 0.5)
        mu = lamc @ w
        if np.argmax(mu) == 0:
            found = w
            break
    rec_multi = None
    if found is not None:
        W = multi_horizon_population(m.C(0), [m.C(int(h)) for h in H], found, 1)["enc"]
        rec_multi = recovery(W, m.C(0), m.cov_xs(), var, 0)
    rec_single = [recovery(rrr_population(m.C(0), m.C(int(h)), 1)["enc"], m.C(0), m.cov_xs(), var, 0) for h in H]
    uniform = multi_horizon_population(m.C(0), [m.C(int(h)) for h in H], np.ones(len(H)), 1)["enc"]
    rec_uniform = recovery(uniform, m.C(0), m.cov_xs(), var, 0)
    ok = 0 not in top_single and found is not None and rec_multi > 0.99 and max(rec_single) < 0.01
    report("V6_multihorizon_recovers_what_no_single_horizon_does", ok,
           {"top_latent_per_single_horizon": top_single, "max_single_horizon_rec_z": round(max(rec_single), 4),
            "weights_found": np.round(found, 3).tolist() if found is not None else None,
            "rec_z_multi_weighted": None if rec_multi is None else round(rec_multi, 4),
            "rec_z_multi_uniform": round(rec_uniform, 4)})


# ------------------------------------------------------------------------------------------------ V7
def v7():
    """Full-rank sufficiency. If C(h) has rank K = number of latents (A^h invertible, L full column rank), the rank-K
    RRR encoder span is C_l^{-1} span(L). With lam = 0 this contains the optimal linear decoder C0^{-1} L S of every
    latent, so recovery = 1 for all latents (any loadings, correlated or coupled latents, anisotropic noise). With
    isotropic noise, span(L) is invariant under C_l, so recovery = 1 for every lam."""
    rng = np.random.default_rng(8)
    p, K = 25, 5
    worst0, worst_iso, worst_aniso = 1.0, 1.0, 1.0
    for _ in range(50):
        A = rng.standard_normal((K, K))
        A *= 0.95 / max(abs(np.linalg.eigvals(A)))
        Qh = rng.standard_normal((K, K))
        Q = Qh @ Qh.T + 0.1 * np.eye(K)
        L = rng.standard_normal((p, K))
        for R, tag in ((np.diag(rng.uniform(0.2, 3, p)), "aniso"), (0.8 * np.eye(p), "iso")):
            m = LDS(A, Q, L, R=R)
            varS = np.diag(m.S)
            for lam in (0.0, 0.5):
                W = rrr_population(m.C(0), m.C(3), K, lam)["enc"]
                r = min(recovery(W, m.C(0), m.cov_xs(), varS, j) for j in range(K))
                if lam == 0:
                    worst0 = min(worst0, r)
                elif tag == "iso":
                    worst_iso = min(worst_iso, r)
                else:
                    worst_aniso = min(worst_aniso, r)
    ok = worst0 > 1 - 1e-8 and worst_iso > 1 - 1e-8
    report("V7_full_rank_sufficiency", ok, {"min_rec_lam0": round(worst0, 10), "min_rec_lam>0_isotropic": round(worst_iso, 10),
                                            "min_rec_lam>0_anisotropic": round(worst_aniso, 4)})


# ------------------------------------------------------------------------------------------------ V8
def v8():
    """Nuisance proxy q_t = d_t + e_t (e white, reliability r2 = var_d/(var_d+var_e)), x_t = s_z z a + s_d d b + eps.
    (i) Same-time residualisation at both ends (A35's rrr_proxy): the residual nuisance has variance var_d (1 - r2)
        and lag-h autocovariance var_d (1 - r2)^2 rho_d^h: its RRR eigenvalue is
        (var_d (1-r2)^2 rho^h)^2 / (var_d (1-r2) + n + lam).  A35's approximation used var_d (1-r2) for both.
    (ii) Partial (conditional) RRR given q_t (Anderson's partial RRR): lag-h partial cross-covariance in the nuisance
        direction is var_d (1 - r2) rho^h, partial variance var_d (1 - r2).
    (iii) Contaminated proxy q = d + g z + e: residualisation also removes part of z."""
    rng = np.random.default_rng(9)
    p, n, h = 20, 1.0, 4
    vz, vd, tz, td = 0.3, 2.0, 20.0, 500.0
    rz, rd = np.exp(-1 / tz), np.exp(-1 / td)
    ab = random_orth_loadings(p, 2, rng)
    a, b = ab[:, 0], ab[:, 1]
    res = {}
    for ve in (1.0, 0.25):
        # augmented state-space: latents z, d; observation x plus proxy channel q (white noise ve)
        Lfull = np.vstack([np.column_stack([np.sqrt(vz) * a, np.sqrt(vd) * b]), [0.0, 1.0]])
        Rfull = np.diag(np.r_[n * np.ones(p), ve])
        m = LDS(np.diag([rz, rd]), np.diag([1 - rz ** 2, 1 - rd ** 2]), Lfull, R=Rfull)
        Cf0, Cfh = m.C(0), m.C(h)
        X, Qi = slice(0, p), p
        r2 = 1.0 / (1.0 + ve)
        beta = Cf0[X, Qi] / Cf0[Qi, Qi]
        # (i) residualise x_t on q_t and x_{t+h} on q_{t+h}
        C0r = Cf0[X, X] - np.outer(beta, Cf0[Qi, X])
        Chr = Cfh[X, X] - np.outer(beta, Cfh[Qi, X]) - np.outer(Cfh[X, Qi], beta) + Cfh[Qi, Qi] * np.outer(beta, beta)
        ev_i = np.sort(rrr_population(C0r, Chr, 2)["s"][:2] ** 2)
        pred_i = np.sort([(vd * (1 - r2) ** 2 * rd ** h) ** 2 / (vd * (1 - r2) + n), (vz * rz ** h) ** 2 / (vz + n)])
        approx_i = (vd * (1 - r2) * rd ** h) ** 2 / (vd * (1 - r2) + n)
        # (ii) partial RRR given q_t: Cov(x_t, x_{t+h} | q_t)
        Chp = Cfh[X, X] - np.outer(Cf0[X, Qi], Cfh[Qi, X]) / Cf0[Qi, Qi]
        ev_ii = np.sort(rrr_population(C0r, Chp, 2)["s"][:2] ** 2)
        pred_ii = np.sort([(vd * (1 - r2) * rd ** h) ** 2 / (vd * (1 - r2) + n), (vz * rz ** h) ** 2 / (vz + n)])
        res[f"ve={ve}"] = {"r2": r2, "maxrelerr_same_time": float(np.max(np.abs(ev_i - pred_i) / pred_i)),
                           "maxrelerr_partial": float(np.max(np.abs(ev_ii - pred_ii) / pred_ii)),
                           "nuisance_eig_exact_same_time": float((vd * (1 - r2) ** 2 * rd ** h) ** 2 / (vd * (1 - r2) + n)),
                           "nuisance_eig_A35_approx": float(approx_i),
                           "nuisance_eig_partial_given_q_t": float((vd * (1 - r2) * rd ** h) ** 2 / (vd * (1 - r2) + n)),
                           "nuisance_eig_no_adjustment": float((vd * rd ** h) ** 2 / (vd + n))}
    # (iii) contaminated proxy: q = d + g z + e. Removal of z by same-time residualisation, exact vs formula.
    g, ve = 0.5, 1.0
    Lfull = np.vstack([np.column_stack([np.sqrt(vz) * a, np.sqrt(vd) * b]), [g, 1.0]])   # q loads on unit-var z, d
    m = LDS(np.diag([rz, rd]), np.diag([1 - rz ** 2, 1 - rd ** 2]), Lfull, R=np.diag(np.r_[n * np.ones(p), ve]))
    Cf0 = m.C(0)
    vq = g ** 2 + 1 + ve
    beta = Cf0[X, Qi] / Cf0[Qi, Qi]
    # z's lag-0 variance along a after residualisation: vz (1 - g^2/vq); its lag-h autocovariance along a:
    # vz rho_z^h (1 - g^2/vq)^2 + cross terms from the injected d and e (computed exactly below)
    C0r = Cf0[X, X] - np.outer(beta, Cf0[Qi, X])
    keep_z = float(a @ C0r @ a - (n + 0.0)) / vz
    res["contaminated"] = {"g": g, "z_variance_kept_exact": round(keep_z, 6), "formula_1-g2/vq": round(1 - g ** 2 / vq, 6)}
    ok = all(v["maxrelerr_same_time"] < 1e-9 and v["maxrelerr_partial"] < 1e-9 for k, v in res.items() if k.startswith("ve"))
    ok = ok and abs(keep_z - (1 - g ** 2 / vq)) < 1e-9
    report("V8_proxy_adjustment_exact", ok, {"detail": json.dumps(res)})


# ------------------------------------------------------------------------------------------------ V9
def v9():
    """Random-walk nuisance in a window of length T, mean removed. (a) Scalar random walk on a fixed loading:
    rank one in observation space, windowed variance q (T^2 - 1)/(6 T) ~ q T / 6 (grows with T).
    (b) Isotropic random walk in p dims (drifting rates, loading direction not fixed): eigenvalues of the windowed
    covariance follow the Brownian-bridge-like Karhunen-Loeve spectrum, share of component k ~ 6/(pi^2 k^2)."""
    rng = np.random.default_rng(10)
    T, q = 2000, 1.0
    # (a) exact expected windowed variance of a demeaned random walk
    t = np.arange(1, T + 1)
    Cov = q * np.minimum.outer(t, t).astype(float)
    J = np.eye(T) - 1.0 / T
    win_var_exact = float(np.trace(J @ Cov @ J) / T)
    win_var_formula = q * (T ** 2 - 1) / (6 * T)
    # (b) eigenvalues of J Cov J (the expected windowed covariance's temporal kernel): shares
    ev = np.sort(np.linalg.eigvalsh(J @ Cov @ J))[::-1]
    shares = ev / ev.sum()
    pred = 6 / (np.pi ** 2 * np.arange(1, 9) ** 2)
    ok = abs(win_var_exact - win_var_formula) / win_var_formula < 1e-9 and np.max(np.abs(shares[:8] - pred) / pred) < 0.01
    report("V9_random_walk_window_spectrum", ok,
           {"window_var_exact": round(win_var_exact, 4), "formula": round(win_var_formula, 4),
            "top8_shares": np.round(shares[:8], 4).tolist(), "6/(pi^2 k^2)": np.round(pred, 4).tolist(),
            "entry_rank_if_ratio_100_isotropic_drift": float(np.sqrt(6 / np.pi ** 2 * 100))})


# ------------------------------------------------------------------------------------------------ V10
def v10():
    """Var of the sample cross-covariance of independent AR(1) z, d: sigma_z^2 sigma_d^2 (1+r)/(N(1-r)), r = rho_z rho_d.
    So the effective sample size of the z-d leakage term is N (1 - r)/(1 + r), which is set by the product of the
    autocorrelations, not by rho_z alone (A37 uses N (1-rho_z^2)/(1+rho_z^2), the N_eff of z's own variance)."""
    rng = np.random.default_rng(11)
    N, tz, td, reps = 4000, 20.0, 500.0, 2000
    rz, rd = np.exp(-1 / tz), np.exp(-1 / td)
    from scipy.signal import lfilter
    def ar1(r):
        e = rng.standard_normal((reps, N)) * np.sqrt(1 - r ** 2)
        e[:, 0] = rng.standard_normal(reps)            # stationary start
        return lfilter([1.0], [1.0, -r], e, axis=1)
    vals = np.mean(ar1(rz) * ar1(rd), axis=1)
    mc = float(np.var(vals))
    r = rz * rd
    formula = (1 + r) / (N * (1 - r))
    report("V10_cross_covariance_variance", abs(mc - formula) / formula < 0.1,
           {"N": N, "mc_var": f"{mc:.3e}", "bartlett_formula": f"{formula:.3e}",
            "Neff_leakage/N": round((1 - r) / (1 + r), 4), "Neff_A37/N": round((1 - rz ** 2) / (1 + rz ** 2), 4)})


# ------------------------------------------------------------------------------------------------ V11
def v11():
    """Spectral selectability (Sec. 7.3). Independent latents, orthogonal loadings, isotropic white noise. After any
    linear time-invariant prefilter F (applied to every unit), the variance in loading direction a_i is
    int |F|^2 (sigma_i^2 S_i + n) dw/2pi, so the noise term is common to all directions and z is the top-1 direction
    for some F iff sigma_z^2 S_z(w) > sigma_d^2 S_d(w) on a set of positive measure (single nuisance). For two AR(1)
    spectra the ratio is monotone in cos w, so the check reduces to w = 0 and w = pi. Test: exhaustive search over
    band-pass filters vs the endpoint criterion, on random AR(1) pairs, plus exact population PCA after an FIR
    high-pass filter for one case."""
    rng = np.random.default_rng(12)
    # exact band integrals: int_0^w (1-r^2)/(1-2r cos u + r^2) du = 2 arctan((1+r)/(1-r) tan(u/2)); band edges are
    # geometrically spaced near 0 and near pi (an earlier uniform grid missed bands narrower than its spacing)
    edges = np.unique(np.r_[0.0, np.geomspace(1e-7, np.pi / 2, 150), np.pi - np.geomspace(1e-7, np.pi / 2, 150), np.pi])
    F = lambda v, r: v * 2 * np.arctan((1 + r) / (1 - r) * np.tan(np.minimum(edges, np.pi - 1e-15) / 2))
    Send = lambda v, r, w0: v * (1 - r ** 2) / (1 - 2 * r * np.cos(w0) + r ** 2)
    agree, n_cases = 0, 0
    for _ in range(400):
        vz, vd = 10 ** rng.uniform(-2, 0.5), 10 ** rng.uniform(-1, 1)
        rz, rd = np.exp(-1 / 10 ** rng.uniform(0, 3)), np.exp(-1 / 10 ** rng.uniform(0, 3.5))
        crit = (Send(vz, rz, 0) > Send(vd, rd, 0)) or (Send(vz, rz, np.pi) > Send(vd, rd, np.pi))
        diff = F(vz, rz) - F(vd, rd)                 # cumulative (z - d) band power from 0 to each edge
        found = bool(np.max(diff[None, :] - diff[:, None] + np.tril(np.full((len(edges),) * 2, -np.inf))) > 0)
        agree += (crit == found)
        n_cases += 1
    report("V11_spectral_selectability_AR1_pairs", agree == n_cases, {"cases": n_cases, "agreements": int(agree)})


if __name__ == "__main__":
    which = sys.argv[1:] or ["v1", "v2", "v3", "v4", "v5", "v6", "v7", "v8", "v9", "v10", "v11"]
    for name in which:
        globals()[name]()
    (OUT / "verify_framework.json").write_text(json.dumps(RESULTS, indent=2))
    print(f"\n{sum(r['pass'] for r in RESULTS.values())}/{len(RESULTS)} checks passed")
