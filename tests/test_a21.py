"""Unit tests and synthetic controls for pns.a21 (A21 redesign). Synthetic data only."""
import numpy as np

from pns.a21 import (_slope, block_resid, capture, cca_fit, chunk_folds, coding_directions, fit_objective,
                     hist_mean, r2_family)
from pns.geometry import orth


def _two_latent_session(T=6000, p=30, seed=0, slow_var=0.05, fast_var=1.0, ramp=0.0):
    """Activity = slow AR latent (tau ~ 120 bins, small variance) on loading a + fast AR latent (tau ~ 2 bins,
    large variance) on loading b + an optional large linear ramp on loading c + noise."""
    rng = np.random.default_rng(seed)
    a, b, c = (orth(rng.standard_normal((p, 3))).T)

    def ar(phi, var):
        x = np.zeros(T)
        e = rng.standard_normal(T) * np.sqrt(var * (1 - phi ** 2))
        for t in range(1, T):
            x[t] = phi * x[t - 1] + e[t]
        return x
    slow, fast = ar(np.exp(-1 / 120), slow_var), ar(np.exp(-1 / 2), fast_var)
    Z = np.outer(slow, a) + np.outer(fast, b) + np.outer(ramp * np.linspace(-1, 1, T), c)
    Z += 0.3 * rng.standard_normal((T, p))
    return Z, a, b, c


def test_cca_prefers_persistent_low_variance_direction():
    Z, a, b, c = _two_latent_session(ramp=0.0)
    valid = np.ones(len(Z), bool)
    V_cca, s = fit_objective(Z, valid, 60, "cca", 1, 1e-3)
    assert abs(V_cca[:, 0] @ a) > 0.85           # slow latent wins on persistence despite small variance
    assert s[0] > 0.15


def test_rrr_and_cca_ignore_fast_latent_at_long_lag():
    Z, a, b, c = _two_latent_session()
    valid = np.ones(len(Z), bool)
    V, _ = fit_objective(Z, valid, 60, "rrr", 1, 1e-3)
    assert abs(V[:, 0] @ b) < 0.3


def test_cca_fit_recovers_known_correlation():
    rng = np.random.default_rng(1)
    n, p = 4000, 6
    z = rng.standard_normal(n)
    X = rng.standard_normal((n, p)); Y = rng.standard_normal((n, p))
    X[:, 0] += 2 * z; Y[:, 0] += 2 * z
    A, B, s, xm, ym = cca_fit(X, Y, 1, 1e-6)
    assert abs(s[0] - 0.8) < 0.03                  # corr = 4 / (4 + 1)


def test_block_resid_removes_history_linear_part():
    rng = np.random.default_rng(2)
    n = 600
    side = np.where(rng.random(n) < 0.5, 1.0, -1.0)
    pl = 0.5 + np.r_[np.zeros(6), [0.05 * side[t - 6:t].sum() for t in range(6, n)]]   # linear in sides t-1..t-6
    tr = np.arange(10, n)
    r = block_resid(pl, side, tr)
    assert np.max(np.abs(r)) < 1e-10
    h = hist_mean(side, tr)
    assert np.allclose(h, np.array([side[t - 6:t].mean() for t in tr]))


def test_capture_bounds():
    rng = np.random.default_rng(3)
    p = 40
    V = orth(rng.standard_normal((p, 5)))
    inside = V @ rng.standard_normal(5)
    inside /= np.linalg.norm(inside)
    assert np.isclose(capture(V, [inside[:, None]])[0], 1.0)
    rand = rng.standard_normal((p, 2000))
    rand /= np.linalg.norm(rand, axis=0)
    assert abs(capture(V, [rand]).mean() - 5 / p) < 0.01


def test_r2_family_positive_with_signal_and_null_centred_without():
    rng = np.random.default_rng(4)
    n = 500
    y = np.repeat(rng.standard_normal(25), 20)                              # block-like slow target
    ramp = np.linspace(-1, 1, n)
    F = np.column_stack([y + 0.5 * rng.standard_normal(n), 3 * ramp + 0.3 * rng.standard_normal(n)])
    C = np.column_stack([np.cos(np.pi * k * (ramp + 1) / 2) for k in range(1, 4)])
    folds = chunk_folds(n, 20, 5, 3)
    Ynull = np.column_stack([np.repeat(rng.standard_normal(25), 20) for _ in range(200)])
    out = r2_family(F, np.column_stack([y, Ynull]), folds, C)
    assert out["D1"][0] > 0.5 and out["D2"][0] > 0.7
    assert abs(np.median(out["D1"][1:])) < 0.05 and abs(np.median(out["D2"][1:])) < 0.05


def test_coding_directions_find_the_code():
    rng = np.random.default_rng(5)
    n, p = 600, 30
    w = orth(rng.standard_normal((p, 1)))[:, 0]
    y = np.repeat(rng.standard_normal(30), 20)
    W = np.outer(y, w) + 0.3 * rng.standard_normal((n, p))
    C = np.zeros((n, 0))
    dirs = coding_directions(W, y[:, None], chunk_folds(n, 20, 5, 3), C)
    assert all(abs(dd[:, 0] @ w) > 0.95 for dd in dirs)


def test_slope_is_linear_in_log2_lag():
    lags = np.array([0.5, 1, 2, 4, 8])
    vals = (2.0 * np.log2(lags) + 1)[:, None]
    assert np.isclose(_slope(vals, lags)[0], 2.0)


def test_detrend_fold_does_not_extrapolate_when_trials_end_early():
    """Trials cover only the first 90% of the epoch the cosine basis spans; the held-out final chunk must not get a
    trend far outside the data's scale (the unpenalised fit did, in session 1e45d992)."""
    from pns.a21 import _detrend_fold
    from pns.timescales import cosine_design
    rng = np.random.default_rng(3)
    n = 400
    t = np.sort(rng.uniform(0, 0.9 * 80, n))                 # minutes; epoch is 80 min
    C = cosine_design(t, 0.0, 80.0)
    F = rng.standard_normal((n, 5))
    tr = np.arange(n - 40)
    fitted = F - _detrend_fold(F, C, tr)
    assert np.abs(fitted[n - 40:]).max() < 3.0
    fitted0 = F - _detrend_fold(F, C, tr, ridge=0.0)
    assert np.abs(fitted0[:n - 40]).max() < 3.0               # the old fit is fine inside the training range


def test_fold_scaling_does_not_inflate_a_feature_nearly_constant_in_training():
    """A feature almost constant on the training rows but variable on the test rows: scaling by the training SD
    (the A21 confirmatory run) inflates its held-out values; scaling by the SD over all rows does not."""
    import pns.a21 as A
    rng = np.random.default_rng(0)
    F = rng.standard_normal((200, 3))
    F[:150, 2] = 0.01 * rng.standard_normal(150)
    tr, te = np.arange(150), np.arange(150, 200)
    old = A.FOLD_SCALE
    try:
        A.FOLD_SCALE = "train"
        assert np.abs(A._scale_fold(F, tr, te)[1][:, 2]).max() > 50
        A.FOLD_SCALE = "all"
        assert np.abs(A._scale_fold(F, tr, te)[1][:, 2]).max() < 6
    finally:
        A.FOLD_SCALE = old
