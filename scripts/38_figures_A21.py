"""A21 figure for the report appendix (reads committed results only; computes no new statistic).

report/figures/rfig_a21_profiles.pdf: confirmatory pool, decoder D1, the pseudo-corrected score of each target against
the prediction horizon, for O-CCA-nr and the registered O-RRR. Line = median over the 74 mice of each mouse's mean over
its pairs; band = interquartile range over mice (O-CCA-nr only, to keep the panels readable).
--suffix _fixed reads the rerun with both decoder fixes (AMENDMENTS.md notes 13 and 14), results_a21_pool_fixed/; the
report uses that one.
"""
import argparse
import glob

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from pns.config import ROOT

COL = {"cca_nr": "#257de0", "rrr": "#f47230"}          # categorical slots 1 and 2 (validated default pair)
NAME = {"cca_nr": "O-CCA-nr (persistence)", "rrr": "O-RRR (registered)"}
PANELS = [("prior", "D1", "a  Prior", "corrected $R^2$ (D1)"),
          ("hist6", "D1", "b  Mean of last 6 sides", ""),
          ("block_resid", "D1", "c  Block beyond 6 sides", ""),
          ("side", "GAIN", "d  Current side", "corrected AUC gain")]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--suffix", default="", help="'' (committed confirmatory run) or _fixed (rerun with both fixes)")
    args = ap.parse_args()
    src = ROOT / f"results_a21_pool{args.suffix}" / "sessions"
    p = pd.concat([pd.read_parquet(f) for f in glob.glob(str(src / "*_scores.parquet"))])
    plt.rcParams.update({"font.size": 8, "axes.titlesize": 8.5, "axes.spines.top": False, "axes.spines.right": False})
    fig, axes = plt.subplots(1, 4, figsize=(7.2, 2.3), constrained_layout=True)
    for ax, (tgt, met, title, ylab) in zip(axes, PANELS):
        for obj in ("rrr", "cca_nr"):
            s = p[(p.target == tgt) & (p.objective == obj) & (p.metric == met)]
            m = s.groupby(["subject", "lag"]).corrected.mean().unstack("lag")
            h = m.columns.to_numpy() * 0.5
            med = m.median().to_numpy()
            if obj == "cca_nr":
                ax.fill_between(h, m.quantile(0.25).to_numpy(), m.quantile(0.75).to_numpy(), color=COL[obj],
                                alpha=0.15, lw=0)
            ax.plot(h, med, color=COL[obj], lw=2, marker="o", ms=3, label=NAME[obj])
        ax.axhline(0, color="0.6", lw=0.8)
        ax.set_xscale("log", base=2)
        ax.set_xticks([0.5, 4, 30, 240], ["0.5", "4", "30", "240"])
        ax.set_xlabel("horizon (s)")
        ax.set_title(title, loc="left")
        ax.set_ylabel(ylab)
        ax.grid(axis="y", color="0.92", lw=0.6)
    axes[0].legend(frameon=False, fontsize=7, loc="upper left")
    out = ROOT / "report" / "figures" / "rfig_a21_profiles.pdf"
    fig.savefig(out)
    fig.savefig(out.with_suffix(".png"), dpi=150)
    print(out)


if __name__ == "__main__":
    main()
