"""A22 figure (reads results only; computes no new statistic).

report/figures/rfig_a22_kernel.{pdf,png}, for --set pool (default) or dev:
  a  timescale profile: corrected R^2 of exponential memories of past stimulus sides and past choices against the
     time constant (median over mice of each mouse's mean over its pairs; band = interquartile range over mice), with
     the ideal and behaviour priors as reference lines
  b  residual targets K1 to K4: each mouse's mean corrected R^2 (dots), median (bar)
  c  block-switch-aligned trajectories: held-out prior-decoder output against the ideal prior and stimulus and choice
     memories (each z-scored, signed towards the new block, averaged over switches and pairs, then rescaled so that
     0 is the mean over the 10 trials before the switch and 1 the mean over trials 20 to 30 after it: the speed of
     the update, not its size, which is far smaller for the neural readout)
"""
import argparse
import glob

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from pns.a22 import TAUS
from pns.config import ROOT

COL = {"stim": "#257de0", "act": "#f47230", "neural": "#1d1d1d", "prior": "#257de0", "act_4": "#f47230",
       "stim_16": "#8a63d2", "beh_prior": "#2a9d8f"}
RES = [("bayes_resid", "K1"), ("act_resid", "K2"), ("stim_resid", "K3"), ("long_resid", "K4")]
# K1 Bayesian part of the ideal prior beyond all memories; K2 choice memory beyond stimulus memory; K3 stimulus memory
# beyond choice memory; K4 memory over more than ~8 trials beyond the short memories


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--set", default="pool", choices=["dev", "pool"])
    args = ap.parse_args()
    base = ROOT / f"results_a22_{args.set}" / "sessions"
    sc = pd.concat([pd.read_parquet(f) for f in glob.glob(str(base / "*_scores.parquet"))])
    sw = pd.concat([pd.read_parquet(f) for f in glob.glob(str(base / "*_switch.parquet"))])
    mouse = sc.groupby(["subject", "target"]).corrected.mean().unstack("target")

    plt.rcParams.update({"font.size": 8, "axes.titlesize": 8.5, "axes.spines.top": False, "axes.spines.right": False})
    fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.5), constrained_layout=True,
                             gridspec_kw={"width_ratios": [1.15, 1, 1.15]})
    ax = axes[0]
    for kind, lab in (("stim", "past stimulus sides"), ("act", "past choices")):
        m = mouse[[f"{kind}_{t}" for t in TAUS]]
        ax.fill_between(TAUS, m.quantile(0.25), m.quantile(0.75), color=COL[kind], alpha=0.15, lw=0)
        ax.plot(TAUS, m.median(), color=COL[kind], lw=2, marker="o", ms=3, label=f"memory of {lab}")
    for k, ls, lab in (("prior", "--", "ideal prior"), ("beh_prior", ":", "behaviour prior")):
        ax.axhline(mouse[k].median(), color="0.35", lw=1, ls=ls, label=lab)
    ax.axhline(0, color="0.6", lw=0.8)
    ax.set_xscale("log", base=2)
    ax.set_xticks(TAUS, [str(t) for t in TAUS])
    ax.set_xlabel("memory time constant (trials)")
    ax.set_ylabel("corrected $R^2$ (median over mice)")
    ax.set_title("a  Which history timescale?", loc="left")
    ax.legend(frameon=False, fontsize=6.5, loc="upper right")
    ax.grid(axis="y", color="0.92", lw=0.6)

    ax = axes[1]
    rng = np.random.default_rng(0)
    for i, (k, lab) in enumerate(RES):
        v = mouse[k].dropna().to_numpy()
        ax.scatter(i + rng.uniform(-0.18, 0.18, len(v)), v, s=6, color="0.55", lw=0)
        ax.plot([i - 0.28, i + 0.28], [np.median(v)] * 2, color="#1d1d1d", lw=2)
    ax.axhline(0, color="0.6", lw=0.8)
    ax.set_xticks(range(len(RES)), [r[1] for r in RES])
    lo, hi = np.nanquantile(mouse[[r[0] for r in RES]].to_numpy(), [0.02, 0.98])
    ax.set_ylim(lo - 0.002, hi + 0.002)
    ax.set_ylabel("corrected $R^2$ (per mouse)")
    ax.set_title("b  Residual targets", loc="left")
    ax.grid(axis="y", color="0.92", lw=0.6)

    ax = axes[2]
    avg = sw.groupby(["series", "offset"]).value.mean().unstack("series")
    avg = (avg - avg.loc[-10:-1].mean()) / (avg.loc[20:30].mean() - avg.loc[-10:-1].mean())
    for k, lab in (("prior", "ideal prior"), ("act_4", "choice memory (4)"), ("stim_16", "stimulus memory (16)"), ("beh_prior", "behaviour prior"),
                   ("neural", "decoded from activity")):
        ax.plot(avg.index, avg[k], color=COL[k], lw=2.2 if k == "neural" else 1.4, label=lab)
    ax.axvline(0, color="0.6", lw=0.8)
    ax.axhline(0, color="0.6", lw=0.8)
    ax.set_xlabel("trials from block switch")
    ax.axhline(1, color="0.8", lw=0.8)
    ax.set_ylabel("fraction of the switch completed")
    ax.set_title("c  Update after block switches", loc="left")
    ax.legend(frameon=True, framealpha=0.95, edgecolor="none", fontsize=6, loc="lower right")
    ax.grid(axis="y", color="0.92", lw=0.6)

    out = ROOT / "report" / "figures" / ("rfig_a22_kernel.pdf" if args.set == "pool" else "rfig_a22_kernel_dev.pdf")
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out)
    fig.savefig(out.with_suffix(".png"), dpi=150)
    print(out)


if __name__ == "__main__":
    main()
