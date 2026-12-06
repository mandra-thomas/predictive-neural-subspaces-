import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_v] = "1"

import numpy as np

from pns import predsim as ps
from pns import predsim_ext as px


def _model(p=12, seed=10_100):
    rng = np.random.default_rng(seed)
    L = ps.make_loadings(p, 3, rng, 0.4, "random")
    return ps.ar1_model([20, 500, 3], [0.3, 2.0, 1.0], L, noise=1.0)


def test_momentset_matches_popmoments():
    m = _model()
    mr = m.reduced()
    pm = ps.PopMoments(mr)
    ms = px.MomentSet(mr.C(0), {4: mr.C(4)}, Cxs=mr.Cxs(0), var_s=mr.var_s, p_full=m.p, pad_var=1.0)
    assert np.isclose(ms.lam_base, pm.lam_base)
    for f in (lambda mo: ps.enc_rrr(mo, 4, 2, 0.01), lambda mo: ps.enc_cca(mo, 4, 2, 0.01),
              lambda mo: ps.enc_pca_rrr(mo, 4, 1, 10, 0.01)):
        W1, W2 = f(pm), f(ms)
        assert ps.subspace_distance(W1, W2) < 1e-10
    W = ps.enc_rrr(pm, 4, 1, 0.01)
    assert np.allclose(px.recovery_from(mr.C(0), mr.Cxs(0), mr.var_s, W), ps.recovery(mr, W))
    W3 = px.enc_cca_ext(ms, 4, 2, 0.01)
    assert ps.subspace_distance(W3, ps.enc_cca(pm, 4, 2, 0.01)) < 1e-10


def test_chance_from_matches_predsim_in_distribution():
    m = _model().reduced()
    a = ps.chance_recovery(m, 2, 2000, np.random.default_rng(10_101))
    b = px.chance_from(m.C(0), m.Cxs(0), m.var_s, m.p_full, 1.0, 2, 2000, np.random.default_rng(10_102))
    assert np.allclose(a.mean(0), b.mean(0), atol=0.02)


def test_window_autocov_formulas_against_monte_carlo():
    rng = np.random.default_rng(10_103)
    T, n = 400, 4000
    for h in (0, 3):
        rw, ar = [], []
        for _ in range(n):
            r = np.cumsum(rng.standard_normal(T))
            a = np.zeros(T)
            e = rng.standard_normal(T) * np.sqrt(1 - np.exp(-2 / 50))
            a[0] = rng.standard_normal()
            for t in range(1, T):
                a[t] = np.exp(-1 / 50) * a[t - 1] + e[t]
            rw.append(px.window_lagcov(r[:, None], [h])[h][0, 0])
            ar.append(px.window_lagcov(a[:, None], [h])[h][0, 0])
        se_rw = np.std(rw) / np.sqrt(n)
        se_ar = np.std(ar) / np.sqrt(n)
        assert abs(np.mean(rw) - px.rw_window_autocov(1.0, T, h)) < 4 * se_rw
        assert abs(np.mean(ar) - px.ar1_window_autocov(1.0, 50, T, h)) < 4 * se_ar
    assert np.isclose(px.rw_window_autocov(px.rw_step_for_window_var(2.0, 1000), 1000, 0), 2.0)


def test_innovation_and_difference_moments():
    """Population formulas used in A40 against a long simulation."""
    m = _model(p=6)
    rng = np.random.default_rng(10_104)
    X = np.vstack([ps.simulate(m, 100_000, rng)[0] for _ in range(4)])
    H = 4
    C0, C1 = m.C(0), m.C(1)
    B = C1.T @ np.linalg.inv(C0)
    Xi = X[1:] - X[:-1] @ B.T
    inp, tgt = Xi[:-H], X[1 + H:]
    emp = inp.T @ tgt / len(inp)
    pop = m.C(H) - B @ m.C(H + 1)
    assert np.linalg.norm(emp - pop) / np.linalg.norm(pop) < 0.1
    D = np.diff(X, axis=0)
    emp = D[:-H].T @ D[H:] / (len(D) - H)
    pop = 2 * m.C(H) - m.C(H + 1) - m.C(H - 1)
    assert np.linalg.norm(emp - pop) < 0.05          # Monte Carlo SD of the norm ~0.02 (entries ~0.003 each)
    emp0 = np.cov(D.T, bias=True)
    pop0 = 2 * C0 - C1 - C1.T
    assert np.linalg.norm(emp0 - pop0) / np.linalg.norm(pop0) < 0.01


def test_encdec_gradients_numerically():
    rng = np.random.default_rng(10_105)
    X, Y = rng.standard_normal((20, 5)), rng.standard_normal((20, 4))
    for eh, hh in ((0, 0), (0, 6), (6, 0), (6, 6)):
        net = px.EncDec(5, 4, 2, eh, hh, rng)
        _, g = net.loss_grad(X, Y)
        for P, G in zip(net.params, g):
            it = np.nditer(P, flags=["multi_index"])
            for _ in range(min(P.size, 8)):
                i = it.multi_index
                old = P[i]
                P[i] = old + 1e-6
                lp = net.loss(X, Y)
                P[i] = old - 1e-6
                lm = net.loss(X, Y)
                P[i] = old
                assert abs((lp - lm) / 2e-6 - G[i]) < 1e-6 * max(1, abs(G[i])) + 1e-8
                it.iternext()


def test_linear_net_reaches_rrr_loss():
    """A linear encoder + linear head trained by Adam approaches the closed-form RRR training loss."""
    m = _model(p=8)
    X, _ = ps.simulate(m, 6000, np.random.default_rng(10_106))
    Xi, Yo = X[:-4], X[4:]
    Xi, Yo = Xi - Xi.mean(0), Yo - Yo.mean(0)
    net = px.EncDec(8, 8, 1, 0, 0, np.random.default_rng(10_107))
    hist = px.train(net, Xi, Yo, epochs=60, batch=256, lr=3e-3, rng=np.random.default_rng(10_108))
    mom = ps.empirical_moments([X], [4])
    W = ps.enc_rrr(mom, 4, 1, 0.0)
    F = Xi @ W
    B = np.linalg.lstsq(F, Yo, rcond=None)[0]
    rrr_loss = np.mean((Yo - F @ B) ** 2)
    assert hist[-1] < rrr_loss * 1.01


def test_common_direction_single_env_is_top_eigvec():
    rng = np.random.default_rng(10_109)
    A = rng.standard_normal((6, 6))
    G = A @ A.T
    u, _, _ = px.common_direction([G], n_starts=5, rng=rng)
    w, V = np.linalg.eigh(G)
    assert abs(abs(u @ V[:, -1]) - 1) < 1e-6
