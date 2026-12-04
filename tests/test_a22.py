import numpy as np

import pns.a22 as K
from pns.lagged import chunk_folds
from pns.prior import bayes_optimal_prior, pseudo_sides


def test_exp_memory_matches_loop_and_excludes_current_trial():
    rng = np.random.default_rng(0)
    x = rng.choice([-1.0, 1.0], 200)
    for tau in (1, 4, 32):
        a = np.exp(-1 / tau)
        m, ref = 0.0, np.zeros(200)
        for t in range(200):
            ref[t] = m
            m = a * m + (1 - a) * x[t]
        assert np.allclose(K.exp_memory(x, tau), ref)
    y = x.copy()
    y[100] = -y[100]
    assert np.allclose(K.exp_memory(x, 4)[:101], K.exp_memory(y, 4)[:101])


def test_resid_is_orthogonal_to_regressors():
    rng = np.random.default_rng(1)
    X = rng.standard_normal((3, 300, 4))
    y = rng.standard_normal((3, 300)) + X[..., 0]
    r = K._resid(y, X)
    for b in range(3):
        assert abs(r[b].mean()) < 1e-10
        assert np.abs(X[b].T @ r[b]).max() < 1e-8


def test_ridge_cv_null_near_zero_and_recovers_planted_signal():
    rng = np.random.default_rng(2)
    n, p = 500, 60
    F = rng.standard_normal((n, p))
    y = np.cumsum(rng.standard_normal(n)) * 0.1
    y = (y - y.mean()) / y.std()
    C = np.cos(np.pi * np.outer(np.linspace(0, 1, n), np.arange(1, 4)))
    folds = chunk_folds(n, 20, 5, 3)
    _, r2 = K.ridge_cv(F, y[:, None], folds, C)
    assert -0.06 < r2[0] < 0.03
    u = rng.standard_normal(p)
    z = rng.standard_normal(n)                       # fast signal (the slow one is partly removed by the detrend)
    _, r2 = K.ridge_cv(F + 0.3 * z[:, None] * u[None], z[:, None], folds, C)
    assert r2[0] > 0.5


def test_behaviour_fit_recovers_a_choice_kernel():
    rng = np.random.default_rng(3)
    n = 2000
    _, side = pseudo_sides(n, rng)
    contrast = rng.choice([0, 0.0625, 0.125, 0.25, 1.0], n)
    beh = {"levels": np.array([-1, -0.25, -0.125, -0.0625, 0.0625, 0.125, 0.25, 1.0]),
           "w_psych": np.array([-4, -2, -1, -0.5, 0.5, 1, 2, 4.0]), "bias": 0.0,
           "tau_s": 4, "w_s": 0.0, "tau_a": 4, "w_a": 2.0}
    choice = K.simulate_choices(beh, side, contrast, rng)[0]
    pre = {"side": side, "choice": choice, "contrast": contrast, "prior": bayes_optimal_prior(side)}
    fit = K.fit_behaviour(pre)
    assert fit["ll_act"] > fit["ll_stim"]
    assert fit["ll_both"] > fit["ll_ideal"]
    assert fit["tau_a"] in (2, 4, 8)
    assert fit["w_a"] > 1.0


def test_features_are_clipped():
    rng = np.random.default_rng(4)
    w = rng.poisson(2, (300, 10)).astype(float)
    w[5, 3] = 400
    F = K.features({"win_pre_stim": w}, np.arange(300))
    assert np.abs(F).max() <= K.CLIP_Z + 1e-12
