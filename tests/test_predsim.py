import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_v] = "1"

import numpy as np

from pns import predsim as ps
from pns.geometry import principal_angles
from pns.rrr import RidgePath


def _model(p=20, cos01=0.0, others="orthogonal", noise=1.0, seed=10_000):
    rng = np.random.default_rng(seed)
    L = ps.make_loadings(p, 3, rng, cos01, others)
    return ps.ar1_model([20, 500, 5], [0.2, 2.0, 1.0], L, noise=noise)


def test_lyapunov_and_lagged_covariance():
    m = _model()
    S = m.Sigma_s
    assert np.allclose(S, m.A @ S @ m.A.T + m.Q)
    assert np.allclose(m.var_s, [0.2, 2.0, 1.0])
    for h in (1, 3):
        assert np.allclose(m.C(-h), m.C(h).T)
        assert np.allclose(m.Ss(h), S @ np.linalg.matrix_power(m.A, h).T)


def test_rescaled_and_coupled_variances():
    rng = np.random.default_rng(10_001)
    L = ps.make_loadings(10, 2, rng)
    m = ps.coupled_model([20, 100], [0.5, 2.0], L, [[0, 0.01], [0.005, 0]])
    assert np.allclose(m.var_s, [0.5, 2.0])
    m2 = ps.ar1_model([5, 50], [1.0, 3.0], L, innov_corr=[[1, 0.5], [0.5, 1]])
    assert np.allclose(m2.var_s, [1.0, 3.0])


def test_reduced_equals_full():
    m = _model(cos01=0.5, others="random")
    mr = m.reduced()
    pf, pr = ps.PopMoments(m), ps.PopMoments(mr)
    for h, beta in ((1, 0.0), (8, 1.0), (4, 0.5)):
        ef = ps.objective_eigs(pf, h, 0.01, beta)[0][:3]
        er = ps.objective_eigs(pr, h, 0.01, beta)[0][:3]
        assert np.allclose(ef, er, rtol=1e-9)
        Wf, Wr = ps.enc_pw(pf, h, 1, beta, 0.01), ps.enc_pw(pr, h, 1, beta, 0.01)
        assert np.allclose(ps.recovery(m, Wf), ps.recovery(mr, Wr), atol=1e-9)
        assert np.isclose(ps.pred_perf(m, Wf, h), ps.pred_perf(mr, Wr, h))
    assert np.allclose(ps.recovery(m, ps.enc_pca_rrr(pf, 4, 1, 10, 0.01)),
                       ps.recovery(mr, ps.enc_pca_rrr(pr, 4, 1, 10, 0.01)), atol=1e-8)
    assert np.allclose(ps.chance_recovery(m, 2, 50), ps.chance_recovery(mr, 2, 50))


def test_chance_gram_form_matches_full_form():
    m = _model(p=15)
    mfull = ps.Model(A=m.A, Q=m.Q, L=m.L, R=np.ones(m.p))        # diagonal noise forces the explicit branch
    a = ps.chance_recovery(m, 2, 3000, np.random.default_rng(10_002)).mean(0)
    b = ps.chance_recovery(mfull, 2, 3000, np.random.default_rng(10_003)).mean(0)
    assert np.allclose(a, b, atol=0.015)


def test_rule_matches_objective_eigenvalues_orthogonal():
    m = _model(noise=0.7)
    pm = ps.PopMoments(m)
    taus = np.array([20, 500, 5])
    for h in (1, 4, 32):
        for lf in (0.0, 1.0):
            lam = lf * m.lam_base
            rho = np.exp(-h / taus)
            e = ps.objective_eigs(pm, h, lf, 0.0)[0][:3]
            assert np.allclose(e, np.sort(ps.rule_eigs("rrr", m.var_s, rho, 0.7, lam))[::-1], rtol=1e-8)
            c = np.sqrt(ps.objective_eigs(pm, h, lf, 1.0)[0][:3])
            assert np.allclose(c, np.sort(ps.rule_eigs("cca", m.var_s, rho, 0.7, lam))[::-1], rtol=1e-8)
    w = np.sort(np.linalg.eigvalsh(m.C(0)))[::-1][:3]
    assert np.allclose(w, np.sort(ps.rule_eigs("pca", m.var_s, 1, 0.7))[::-1])


def test_rrr_span_equals_ridgepath():
    m = _model()
    X, _ = ps.simulate(m, 4000, np.random.default_rng(10_004))
    h, alpha = 4, 0.05
    path = RidgePath(X[:-h], X[h:])
    fit = path.rrr(path.lam(alpha), 2)
    W = ps.enc_rrr(ps.empirical_moments([X], [h]), h, 2, alpha)
    assert np.degrees(principal_angles(fit.Vin, W)).max() < 1e-4      # arccos resolution ~1e-6 deg


def test_empirical_moments_direct():
    rng = np.random.default_rng(10_005)
    Xs = [rng.standard_normal((50, 4)) + rng.standard_normal(4) for _ in range(3)]
    mom = ps.empirical_moments(Xs, [2, 5], center="pooled", common_inputs=True)
    X0 = np.vstack([X[:45] for X in Xs])
    X1 = np.vstack([X[2:47] for X in Xs])
    assert np.allclose(mom.cross(2), (X0 - X0.mean(0)).T @ (X1 - X1.mean(0)) / len(X0))
    assert np.allclose(mom.cin(2), np.cov(X0.T, bias=True))
    assert np.allclose(mom.cout(2), np.cov(X1.T, bias=True))
    mt = ps.empirical_moments(Xs, [3], center="per_traj")
    num = sum((X[:-3] - X[:-3].mean(0)).T @ (X[3:] - X[3:].mean(0)) for X in Xs)
    assert np.allclose(mt.cross(3), num / (3 * 47))
    assert mom.n_pairs(5) == 3 * 45


def test_readout_r2_in_and_out_of_sample():
    rng = np.random.default_rng(10_006)
    X = rng.standard_normal((500, 5))
    S = X[:, :2] @ np.array([[1.0, 0], [0.5, 1]]) + rng.standard_normal((500, 2))
    W = rng.standard_normal((5, 3))
    tr = ps.RawMoments.from_data([X], [S])
    r2 = ps.readout_r2(W, tr)
    F = np.c_[np.ones(500), X @ W]
    for j in range(2):
        res = S[:, j] - F @ np.linalg.lstsq(F, S[:, j], rcond=None)[0]
        assert np.isclose(r2[j], 1 - res @ res / np.sum((S[:, j] - S[:, j].mean()) ** 2))
    Xt = rng.standard_normal((300, 5))
    St = Xt[:, :2] @ np.array([[1.0, 0], [0.5, 1]]) + rng.standard_normal((300, 2))
    te = ps.readout_r2(W, tr, ps.RawMoments.from_data([Xt], [St]))
    beta = np.linalg.lstsq(F, S, rcond=None)[0]
    pred = np.c_[np.ones(300), Xt @ W] @ beta
    ref = S.mean(0)
    assert np.allclose(te, 1 - ((St - pred) ** 2).sum(0) / ((St - ref) ** 2).sum(0))


def test_simulation_stationary_paths():
    rng = np.random.default_rng(10_007)
    L = ps.make_loadings(5, 2, rng)
    for m in (ps.ar1_model([5, 10], [1.0, 2.0], L),
              ps.coupled_model([5, 10], [1.0, 2.0], L, [[0, 0.3], [-0.3, 0]])):     # complex eigenvalues
        S = np.vstack([ps.simulate_latents(m, 4000, rng) for _ in range(10)])
        assert np.allclose(np.cov(S.T), m.Sigma_s, rtol=0.1, atol=0.05)
        assert np.allclose(S[:-1].T @ S[1:] / (len(S) - 1), m.Ss(1), rtol=0.15, atol=0.06)
    A = np.array([[0.9, 1.0], [0.0, 0.9]])                                         # defective: loop path
    md = ps.Model(A=A, Q=np.eye(2) * 0.1, L=L)
    S = ps.simulate_latents(md, 40_000, rng)
    assert np.allclose(np.cov(S.T), md.Sigma_s, rtol=0.2)


def test_boundary_search():
    f = lambda x: float(x > 0.3)
    r = ps.boundary_search(f)
    assert abs(r["boundary"] - 0.3) < 1e-3 and r["n_cross"] == 1
    assert ps.boundary_search(lambda x: 1.0)["boundary"] == -np.inf
    assert ps.boundary_search(lambda x: 0.0)["boundary"] == np.inf
    r2 = ps.boundary_search(lambda x: float(-1 < x < 1 or x > 2))
    assert abs(r2["boundary"] - 2) < 1e-3 and r2["n_cross"] == 3


def test_subspace_distance_and_multihorizon_normalisation():
    m = _model()
    pm = ps.PopMoments(m)
    W = ps.enc_rrr(pm, 4, 2, 0.01)
    assert abs(ps.subspace_distance(W, W)) < 1e-12
    # per-horizon target-variance normalisation (divide horizon h by tr C_out(h)) is a constant rescaling
    hs = [1, 4, 16]
    M1, _, _ = ps.multi_G_stack(pm, hs, 0.01, "uniform")
    M2, _, _ = ps.multi_G_stack(pm, hs, 0.01, np.array([1 / np.trace(pm.cout(h)) for h in hs]))
    G1, G2 = M1 @ M1.T, M2 @ M2.T
    assert np.allclose(G2 * np.trace(m.C(0)), G1)
