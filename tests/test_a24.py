import numpy as np

from pns import a23, a24


def test_covariates_shape_and_scaling():
    n = 50
    edges = np.arange(0, 200.5, 0.5)
    pre = {"edges": edges, "wheel_speed": np.abs(np.sin(edges[:-1])), "stimOn_times": np.linspace(5, 190, n),
           "firstMovement_times": np.linspace(5, 190, n) + 0.3}
    X = a24.covariates(pre)
    assert X.shape == (n, 3) and np.all(np.isfinite(X))
    assert np.allclose(X[:, :2].mean(0), 0) and np.allclose(X[:, :2].std(0), 1)


def test_j0_matches_a23_summarise():
    rng = np.random.default_rng(0)
    cand = a23.candidate_table()
    F, m, K = 5, 4, len(cand)
    ch_tr, ch_te, nr_tr, nr_te = (rng.standard_normal((F, m, K)) for _ in range(4))
    nr_te0 = rng.standard_normal(F)
    ref = a23.summarise(ch_tr, ch_te, nr_tr, nr_te, nr_te0, 100, cand)
    assert np.allclose(a24.j0_from(ch_tr[:, 0], nr_te, nr_te0, 100), ref["J0"])
    assert np.allclose(a24.raw_gain_best(nr_tr, nr_te, nr_te0, 100), ref["size"])
