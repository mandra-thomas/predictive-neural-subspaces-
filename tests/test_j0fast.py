import numpy as np

from pns import a23, j0fast
from pns.a22 import exp_memory


def test_reverse_latent_is_memory_of_future_trials():
    rng = np.random.default_rng(0)
    n = 300
    side = rng.choice([-1.0, 1.0], n)
    choice = np.where(rng.random(n) < 0.8, side, -side)
    tr = np.arange(30, n - 5)
    cand = a23.candidate_table()
    k = int(np.flatnonzero((cand.family == "choice") & (cand.tau_a == 4))[0])
    sel = np.full(5, k)
    Zr, cm = j0fast.selected_latents(side, choice, np.zeros((1, n)), tr, sel, reverse=True)
    fut = exp_memory(choice[::-1], 4)[::-1][tr]               # memory of trials t+1, t+2, ...
    fut = (fut - fut.mean()) / fut.std()
    assert np.allclose(Zr[0, :, cm[0]], fut, atol=1e-5)
    Zf, cmf = j0fast.selected_latents(side, choice, np.zeros((1, n)), tr, sel)
    ref = a23.latents(side[None], choice[None], np.zeros((1, len(tr))), tr, cand)[0, :, k]
    assert np.allclose(Zf[0, :, cmf[0]], ref)


def test_rank():
    assert j0fast.rank(1.0, np.zeros(9)) == 0.5 - 0.1
    assert j0fast.rank(-1.0, np.zeros(9)) == -0.5
