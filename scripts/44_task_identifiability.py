"""How far does the ideal block prior differ from a linear memory of past stimuli, and how does that depend on the
task? (post hoc, task-only: uses no neural or behavioural data; AMENDMENTS.md note 15.)

For block-structured tasks generated like the IBL task (first 90 trials unbiased, then alternating blocks whose
lengths are exponential with scale `bl_tau`, truncated to [bl_min, bl_max]; the stimulus is on the block's favoured
side with probability `gamma`), the ideal observer's prior is computed by the same forward filter as
`pns.prior.bayes_optimal_prior` (generalised to any gamma and block-length law), and then compared with exponential
memories of the past sides (`pns.a22.memory_basis`, time constants 1 to 64 trials):

  best_corr      largest correlation of the prior with one memory, over time constants 1 to 64 (fine grid)
  best_tau       the time constant that attains it
  resid_share    share of the prior's variance left after regressing it on all seven memories (A22's K1 target)
  resid_sd_rel   SD of that residual relative to the SD of the prior

Medians over 200 simulated sessions of 600 trials per task. The IBL task is gamma 0.8 with block lengths 20 to 100
(scale 60). Writes results_task_kernel/identifiability.{json,csv} and report/figures/rfig_task_kernel.{pdf,png}.
"""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from pns.a22 import TAUS, exp_memory, memory_basis
from pns.config import ROOT

OUT = ROOT / "results_task_kernel"
N_SESS, N_TRIALS, FIRST = 200, 600, 90
GAMMAS = (0.55, 0.6, 0.7, 0.8, 0.9)
BLOCKS = {"short (10-50, scale 30)": (10, 30, 50), "IBL (20-100, scale 60)": (20, 60, 100),
          "long (40-200, scale 120)": (40, 120, 200)}
FINE_TAUS = np.unique(np.round(np.geomspace(1, 64, 40), 2))


def transition(lb, tau, ub):
    """Same construction as pns.prior._transition, for any block-length law (counter up to ub)."""
    n_bl = ub
    n = np.arange(1, n_bl + 1)
    ref = np.exp(-n / tau) * ((n >= lb) & (n <= ub))
    tail = np.cumsum(ref[::-1])[::-1]
    hazard = np.maximum.accumulate(ref / (tail + 1e-15))
    L = np.zeros((n_bl, n_bl))
    L[:, 0] = hazard
    L[np.arange(n_bl - 1), np.arange(1, n_bl)] = 1.0 - hazard[:-1]
    b = np.zeros((n_bl, 3, 3))
    b[1:, [0, 1, 2], [0, 1, 2]] = 1.0
    b[0, 0, 2] = b[0, 2, 0] = 1.0
    b[0, 1, 0] = b[0, 1, 2] = 0.5
    T = (L[:, :, None, None] * b[None]).transpose(0, 2, 1, 3).reshape(n_bl * 3, n_bl * 3)
    return T + 1e-15, n_bl


def ideal_prior(side, gamma, lb, tau, ub):
    """P(next side is left | past sides); side (m, n) of +1 left / -1 right. Same filter as pns.prior."""
    T, n_bl = transition(lb, tau, ub)
    m, n = side.shape
    lk = np.stack([gamma * (side == -1) + (1 - gamma) * (side == 1), np.full_like(side, 0.5),
                   gamma * (side == 1) + (1 - gamma) * (side == -1)], axis=-1)
    alpha = np.zeros((m, n_bl * 3))
    alpha[:, 1] = 1.0
    pred = np.zeros((m, n, 3))
    h = None
    for t in range(n):
        if t > 0:
            alpha = h @ T
        pred[:, t] = alpha.reshape(m, n_bl, 3).sum(1)
        h = alpha * np.tile(lk[:, t], n_bl)
        h /= h.sum(1, keepdims=True)
    return 1.0 - (pred[..., 0] * gamma + pred[..., 1] * 0.5 + pred[..., 2] * (1 - gamma))


def sessions(rng, gamma, lb, tau, ub):
    """Block probabilities and sides for N_SESS sessions (generator as pns.prior.pseudo_p_left)."""
    P = np.empty((N_SESS, N_TRIALS))
    for s in range(N_SESS):
        blocks = []
        while len(blocks) < N_TRIALS:
            x = rng.exponential(tau)
            while x <= lb or x >= ub:
                x = rng.exponential(tau)
            p = (gamma if rng.integers(2) else 1 - gamma) if not blocks else (gamma if blocks[-1] < 0.5 else 1 - gamma)
            blocks += [p] * int(x)
        P[s] = np.array([0.5] * FIRST + blocks)[:N_TRIALS]
    side = np.where(rng.random(P.shape) < P, 1.0, -1.0)
    return P, side


def measures(prior, side):
    an = slice(FIRST, None)                       # biased part only, as in the analyses
    fine = np.stack([exp_memory(side, t) for t in FINE_TAUS], -1)[:, an]
    pr = prior[:, an]
    X = memory_basis(side)[:, an]
    rows = []
    for s in range(pr.shape[0]):
        c = [np.corrcoef(pr[s], fine[s, :, j])[0, 1] for j in range(len(FINE_TAUS))]
        j = int(np.nanargmax(c))
        H = np.column_stack([np.ones(pr.shape[1]), X[s]])
        r = pr[s] - H @ np.linalg.lstsq(H, pr[s], rcond=None)[0]
        rows.append({"best_corr": c[j], "best_tau": float(FINE_TAUS[j]), "resid_share": r.var() / pr[s].var(),
                     "resid_sd_rel": r.std() / pr[s].std()})
    return pd.DataFrame(rows)


def main():
    OUT.mkdir(exist_ok=True)
    rng = np.random.default_rng(4415)
    res, example = [], None
    for bname, (lb, tau, ub) in BLOCKS.items():
        for g in GAMMAS:
            P, side = sessions(rng, g, lb, tau, ub)
            prior = ideal_prior(side, g, lb, tau, ub)
            d = measures(prior, side)
            res.append({"blocks": bname, "gamma": g, **{k: float(d[k].median()) for k in d},
                        "resid_share_q25": float(d.resid_share.quantile(0.25)),
                        "resid_share_q75": float(d.resid_share.quantile(0.75))})
            print(res[-1])
            if g == 0.8 and bname.startswith("IBL"):
                example = (P[0], side[0], prior[0])
    df = pd.DataFrame(res)
    df.to_csv(OUT / "identifiability.csv", index=False)
    (OUT / "identifiability.json").write_text(json.dumps({"n_sessions": N_SESS, "n_trials": N_TRIALS,
                                                          "memory_taus": list(TAUS), "rows": res}, indent=1))

    # figure
    plt.rcParams.update({"font.size": 8, "axes.titlesize": 8.5, "axes.spines.top": False, "axes.spines.right": False})
    fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.4), constrained_layout=True,
                             gridspec_kw={"width_ratios": [1.5, 1, 1]})
    ax = axes[0]
    P, side, prior = example
    t = np.arange(FIRST, FIRST + 260)
    m4 = exp_memory(side[None], 4)[0]
    z = lambda x: (x[t] - x[FIRST:].mean()) / x[FIRST:].std()
    ax.fill_between(t, -3, 3, where=P[t] > 0.5, color="0.93", lw=0, step="mid")
    ax.plot(t, z(prior), color="#257de0", lw=1.8, label="ideal block prior")
    ax.plot(t, z(m4), color="#f47230", lw=1.2, label="memory of past sides (4 trials)")
    ax.set_ylim(-2.6, 2.6)
    ax.set_xlabel("trial (grey: left-favoured block)")
    ax.set_ylabel("z-scored")
    ax.set_title(f"a  IBL task, one session (r = {np.corrcoef(prior[FIRST:], m4[FIRST:])[0, 1]:.2f})", loc="left")
    ax.legend(frameon=True, framealpha=0.9, edgecolor="none", fontsize=6, loc="lower left", ncol=2)
    ax = axes[1]
    cols = {"short": "#f47230", "IBL": "#257de0", "long": "#8a63d2"}
    for bname, d in df.groupby("blocks", sort=False):
        c = cols[bname.split()[0]]
        ax.fill_between(d.gamma, d.resid_share_q25, d.resid_share_q75, color=c, alpha=0.15, lw=0)
        ax.plot(d.gamma, d.resid_share, color=c, lw=1.8, marker="o", ms=3, label=f"blocks {bname.split()[0]} ({bname.split('(')[1].split(',')[0]})")
    ax.axvline(0.8, color="0.6", lw=0.8, ls=":")
    ax.set_ylim(0, 0.14)
    ax.set_xlabel("P(favoured side)")
    ax.set_ylabel("share of prior variance")
    ax.set_title("b  Beyond all memories", loc="left")
    ax.legend(frameon=False, fontsize=5.5, loc="lower right")
    ax.grid(axis="y", color="0.92", lw=0.6)
    ax = axes[2]
    for bname, d in df.groupby("blocks", sort=False):
        ax.plot(d.gamma, d.best_tau, color=cols[bname.split()[0]], lw=1.8, marker="o", ms=3,
                label=f"blocks {bname.split()[0]} ({bname.split('(')[1].split(',')[0]})")
    ax.axvline(0.8, color="0.6", lw=0.8, ls=":")
    ax.set_yscale("log", base=2)
    ax.set_yticks([1, 2, 4, 8, 16], ["1", "2", "4", "8", "16"])
    ax.set_xlabel("P(favoured side)")
    ax.set_ylabel("trials")
    ax.set_title("c  Best single memory", loc="left")
    ax.grid(axis="y", color="0.92", lw=0.6)
    out = ROOT / "report" / "figures" / "rfig_task_kernel.pdf"
    fig.savefig(out)
    fig.savefig(out.with_suffix(".png"), dpi=150)
    print(out)


if __name__ == "__main__":
    main()
