import numpy as np

from pns import a23
from pns.prior import bayes_optimal_prior, pseudo_sides


def _seq(n=600, m=1, seed=0):
    rng = np.random.default_rng(seed)
    out = [pseudo_sides(n, rng) for _ in range(m)]
    return np.vstack([o[0] for o in out]), np.vstack([o[1] for o in out])


def test_bayes_belief_direction_and_ideal_match():
    pl, side = _seq(800)
    B = a23.bayes_belief(side, [0.0125], [0.8])[0, 0]
    assert B[0] == 0.0
    run = np.ones((1, 30))
    assert a23.bayes_belief(run, [0.05], [0.8])[0, 0, -1] > 0.8          # many left sides -> left block (max 1 - 2h)
    ideal = bayes_optimal_prior(side[0])
    assert np.corrcoef(B[90:], ideal[90:])[0, 1] > 0.9


def test_candidate_table():
    c = a23.candidate_table()
    assert c.family.iloc[0] == "none" and c.family.iloc[-1] == "ideal"
    assert set(c.cls) == {"none", "linear", "bayes"}
    assert (c.family == "bayes").sum() == len(a23.HAZARDS) * len(a23.GAMMAS)


def _latents(n=700, m=3, seed=1):
    pl, side = _seq(n, m, seed)
    rng = np.random.default_rng(seed + 10)
    choice = np.where(rng.random(side.shape) < 0.85, side, -side)
    tr = np.arange(30, n)
    prior = bayes_optimal_prior(side)[:, tr]
    cand = a23.candidate_table()
    return a23.latents(side, choice, prior, tr, cand), cand, side, tr


def test_choice_part_recovers_planted_latent():
    Z, cand, side, tr = _latents()
    k = int(np.flatnonzero((cand.family == "choice") & (cand.tau_a == 4))[0])
    rng = np.random.default_rng(3)
    n = len(tr)
    contrast = rng.choice([0.0, 0.0625, 0.125, 0.25, 1.0], n)
    signed = side[:, tr] * contrast
    levels = a23._psych_levels(signed[0])
    P = a23._psych_design(signed, levels)
    eta = 3.0 * signed + 1.5 * Z[..., k]
    y = (rng.random(eta.shape) < 1 / (1 + np.exp(-eta))).astype(float)
    full = np.arange(n)
    trl, _ = a23.choice_ll(Z[:1], y[:1], P[:1], [(full, full[:0])])
    best = cand.iloc[int(trl[0, 0].argmax())]
    assert best.family in ("choice", "mix") and best.tau_a in (3, 4, 6)


def test_neural_part_recovers_latent_and_null_costs_little():
    Z, cand, side, tr = _latents()
    k = int(np.flatnonzero((cand.family == "stim") & (cand.tau_s == 8))[0])
    rng = np.random.default_rng(4)
    n, p = len(tr), 40
    a, b = np.arange(0, n - 140), np.arange(n - 140, n)
    Zd = Z[0].astype(float) - Z[0][a].mean(0)
    X0 = rng.standard_normal((n, p))
    X = X0 + 0.3 * Z[0][:, [k]] * rng.standard_normal(p)[None]
    tr_ll, te_ll, tr0, te0 = a23.neural_ll(X - X[a].mean(0), Zd, a, b)
    assert int(tr_ll.argmax()) in np.flatnonzero(cand.family.isin(["stim", "mix"]))
    assert te_ll[k] > te0 + 1.0
    tr_ll, te_ll, tr0, te0 = a23.neural_ll(X0 - X0[a].mean(0), Zd, a, b)
    assert np.median(te_ll - te0) > -0.5                       # shrinkage: most null candidates cost ~nothing
    assert np.isclose(te_ll[0], te0)                           # candidate "none" is the no-latent model


def test_summarise_and_tables():
    rng = np.random.default_rng(5)
    cand = a23.candidate_table()
    K, m, F = len(cand), 6, 5
    ch_tr, ch_te = rng.standard_normal((F, m, K)), rng.standard_normal((F, m, K))
    nr_tr, nr_te = rng.standard_normal((F, m, K)), rng.standard_normal((F, m, K))
    st = a23.summarise(ch_tr, ch_te, nr_tr, nr_te, np.zeros(F), 100, cand)
    assert set(st) == set(a23.STATS) and all(v.shape == (m,) for v in st.values())
    tab = a23.stat_table(st)
    assert ((tab["rank"] >= -0.5) & (tab["rank"] <= 0.5)).all()
    prof = a23.profile_table(ch_te, nr_te, np.zeros(F), 100, cand)
    assert len(prof) == K and prof.choice_real.iloc[0] == 0.0
