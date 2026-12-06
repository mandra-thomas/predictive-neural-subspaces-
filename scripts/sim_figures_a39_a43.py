"""Figures and summary tables for A39 to A43 of the methods study (METHODS_STUDY.md), from the saved CSVs only.

Usage: python scripts/sim_figures_a39_a43.py [a39 a40 a41 a42 a43]
Writes results_sim/<analysis>/fig_*.png / .pdf and summary_*.csv.
"""
import json
import sys
from pathlib import Path

import matplotlib
import matplotlib.ticker

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "results_sim"
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
TXT, TXT2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.size": 8, "axes.edgecolor": TXT2, "axes.labelcolor": TXT, "xtick.color": TXT2,
                     "ytick.color": TXT2, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
                     "axes.spines.top": False, "axes.spines.right": False, "lines.linewidth": 2,
                     "legend.frameon": False})


def save(fig, path):
    fig.savefig(path.with_suffix(".png"), dpi=160, bbox_inches="tight")
    fig.savefig(path.with_suffix(".pdf"), bbox_inches="tight")
    plt.close(fig)


# ============================================================================ A39
def a39():
    d = R / "a39"
    b = pd.read_csv(d / "boundaries.csv")
    g = pd.read_csv(d / "grid.csv")
    g["exact_rec"] = g.rec_z >= 0.5
    g["exact_recovered"] = g.exact_rec & (g.rec_z > g.chance_z_p95)
    g["disagree"] = g.exact_rec != g.rule_recovered
    g["low_ceiling"] = g.ceilr2_z < 0.05
    rows = []
    for (c, lv), gg in g.groupby(["case", "level"]):
        bb = b[(b.case == c) & (b.level == lv)]
        fin = np.isfinite(bb.exact_boundary) & np.isfinite(bb.rule_boundary)
        dd = (bb.exact_boundary - bb.rule_boundary)
        mism = (bb.exact_boundary != bb.rule_boundary) & ~(fin & (dd.abs() <= 0.1))
        rows.append({"case": c, "level": lv, "n_cells": len(bb),
                     "cells_boundary_differs_gt0.1": int(mism.sum()),
                     "median_diff_finite": float(dd[fin].median()) if fin.any() else np.nan,
                     "max_absdiff_finite": float(dd[fin].abs().max()) if fin.any() else np.nan,
                     "cells_nonmonotone": int((bb.exact_n_cross > 1).sum()),
                     "grid_points": len(gg), "grid_disagree": int(gg.disagree.sum()),
                     "disagree_exact_yes_rule_no": int((gg.exact_rec & ~gg.rule_recovered).sum()),
                     "disagree_exact_no_rule_yes": int((~gg.exact_rec & gg.rule_recovered).sum()),
                     "disagree_low_ceiling": int((gg.disagree & gg.low_ceiling).sum()),
                     "recovered_but_ceiling_below_0.05": int((gg.exact_rec & gg.low_ceiling).sum()),
                     "exact_rec_not_above_chance": int((gg.exact_rec & ~gg.exact_recovered).sum())})
    s = pd.DataFrame(rows)
    s.to_csv(d / "summary_cases.csv", index=False)
    print(s.to_string())
    # figure 1: exact vs rule boundary
    fig, ax = plt.subplots(figsize=(5.2, 4.6))
    cases = list(dict.fromkeys(b.case))
    clip = lambda x: np.clip(np.where(np.isinf(x), np.sign(x) * 1.6, x), -4.4, 1.6)
    for i, c in enumerate(cases):
        bb = b[b.case == c]
        ax.scatter(clip(bb.rule_boundary), clip(bb.exact_boundary), s=14, color=SERIES[i % 8],
                   label=c, edgecolor="white", linewidth=0.5, marker="osD^v<>p*"[i % 9])
    ax.plot([-4.4, 1.6], [-4.4, 1.6], color=TXT2, lw=0.8, ls="--")
    ax.set_xlabel("rule boundary, log10 variance ratio (±inf drawn at the edges)")
    ax.set_ylabel("exact population boundary, log10 variance ratio")
    ax.set_title("A39: exact boundary against the independent-orthogonal rule", color=TXT, fontsize=9)
    ax.legend(fontsize=6.5, loc="upper left", ncol=1)
    save(fig, d / "fig_a39_exact_vs_rule")
    # figure 2: recovery curves, RRR k = 1 h = 4 and k = 2 h = 16
    sel = [("rrr", 4, 1), ("rrr", 16, 2), ("pca", 1, 1)]
    order = [("a_cos", 0.0), ("a_cos", 0.6), ("a_cos", 0.9), ("b_innov_corr", 0.6), ("c_z_drives_d", 0.1),
             ("c_d_drives_z", 0.02), ("c_d_drives_z", 0.1), ("d_z_drives_w", 0.5), ("d_z_drives_w", 0.9),
             ("e_intermittent", 0.3), ("f_switching_tau", 5000), ("g_rotating_loading", 90),
             ("h_random_walk", 2.0)]
    fig, axes = plt.subplots(len(order), len(sel), figsize=(8, 1.25 * len(order)), sharex=True, sharey=True)
    for i, (c, lv) in enumerate(order):
        for j, (m, h, k) in enumerate(sel):
            ax = axes[i, j]
            gg = g[(g.case == c) & (g.level == lv) & (g.method == m) & (g.h == h) & (g.k == k)].sort_values("ratio")
            x = np.log10(gg.ratio)
            ax.plot(x, gg.rec_z, color=SERIES[0], label="exact recovery of z")
            ax.step(x, gg.rule_recovered.astype(float), where="mid", color=SERIES[1], lw=1.2, ls="--",
                    label="rule: recovered")
            ax.plot(x, gg.ceilr2_z, color=SERIES[2], lw=1, label="R² of z from all x (ceiling)")
            ax.plot(x, gg.chance_z_p95, color=TXT2, lw=0.8, ls=":", label="chance 95th pct")
            ax.set_ylim(-0.05, 1.1)
            if i == 0:
                ax.set_title(f"{m.upper()} h={h} k={k}", fontsize=8, color=TXT)
            if j == 0:
                ax.set_ylabel(f"{c}\n{lv}", fontsize=6.5)
    axes[-1, 1].set_xlabel("log10 variance ratio Var(z) / (Var(d) + Var(f))")
    axes[0, 0].legend(fontsize=6, loc="center left")
    fig.suptitle("A39: exact normalised recovery of z vs the rule", fontsize=9, color=TXT, y=0.995)
    fig.subplots_adjust(top=0.97)
    save(fig, d / "fig_a39_curves")


# ============================================================================ A40
def a40():
    d = R / "a40"
    b = pd.read_csv(d / "boundaries.csv")
    at = pd.read_csv(d / "at_ratios.csv")
    fs = pd.read_csv(d / "finite_mt.csv")
    base = b[(b.quality == 0) & (b.contamination == 0)].set_index("method").boundary_log10
    fig, axes = plt.subplots(1, 2, figsize=(8, 3.2), sharey=True)
    for ax, m in zip(axes, ("resid", "cond")):
        for i, c in enumerate((0.0, 0.2, 0.5)):
            bb = b[(b.method == m) & (b.contamination == c)].sort_values("quality")
            y = np.where(np.isinf(bb.boundary_log10), np.sign(bb.boundary_log10) * 4.2, bb.boundary_log10)
            ax.plot(bb.quality, y, marker="o", color=SERIES[i], label=f"contamination corr(q, z) = {c}")
        for j, (um, ls) in enumerate((("rrr", "-"), ("innov", "--"), ("diff", ":"))):
            ax.axhline(base[um], color=TXT2, lw=0.9, ls=ls)
            ax.text(0.0, base[um] + 0.08, f"unsupervised {um}", fontsize=6, color=TXT2)
        ax.set_title({"resid": "residualised RRR (x on q at both ends)",
                      "cond": "conditional RRR (partial given q_t)"}[m], fontsize=8.5, color=TXT)
        ax.set_xlabel("proxy quality corr(q, d)")
    axes[0].set_ylabel("boundary log10 ratio (lower = recovers weaker z)\n(-4.2: recovered at every ratio)")
    axes[0].legend(fontsize=6.5, loc="lower left")
    save(fig, d / "fig_a40_proxy_boundaries")
    piv = at[at.method.isin(["rrr", "cca", "pw0.5", "pca_rrr", "innov", "diff", "mt_g0.01", "mt_g0.1", "mt_g1.0",
                             "oracle"])].pivot_table(index="method", columns="ratio", values="rec_z")
    piv.to_csv(d / "summary_unsup_label_at_ratios.csv")
    pp = at[at.method.isin(["resid", "cond"])].pivot_table(index=["method", "quality", "contamination"],
                                                           columns="ratio", values=["rec_z", "r2_z_raw", "rec_d"])
    pp.to_csv(d / "summary_proxy_at_ratios.csv")
    fsum = fs.groupby(["ratio", "method", "label_frac"], dropna=False).agg(
        rec_z_median=("rec_z", "median"), rec_z_q10=("rec_z", lambda x: x.quantile(0.1)),
        rec_z_q90=("rec_z", lambda x: x.quantile(0.9)), share_ge_0p5=("rec_z", lambda x: (x >= 0.5).mean()),
        n=("rec_z", "size")).reset_index()
    fsum.to_csv(d / "summary_finite.csv", index=False)
    fig, axes = plt.subplots(1, 3, figsize=(9, 3), sharey=True)
    for ax, r in zip(axes, sorted(fs.ratio.unique())):
        ff = fsum[fsum.ratio == r]
        labels, vals, lo, hi = [], [], [], []
        for _, row in ff.iterrows():
            lab = row.method if np.isnan(row.label_frac) else f"{row.method}\n{row.label_frac:.0%} labels"
            labels.append(lab)
            vals.append(row.rec_z_median)
            lo.append(row.rec_z_median - row.rec_z_q10)
            hi.append(row.rec_z_q90 - row.rec_z_median)
        y = np.arange(len(labels))
        ax.barh(y, vals, xerr=[lo, hi], color=SERIES[0], height=0.6, error_kw={"lw": 0.8, "ecolor": TXT2})
        ax.set_yticks(y, labels, fontsize=5.5)
        ax.axvline(0.5, color=TXT2, ls="--", lw=0.8)
        ax.set_title(f"ratio {r}", fontsize=8.5, color=TXT)
        ax.set_xlabel("normalised recovery of z (median, 10-90%)")
    fig.suptitle("A40 finite sample (N = 20,000, 20 seeds): unsupervised and label-supervised", fontsize=9)
    save(fig, d / "fig_a40_finite")
    print(base.to_string())


# ============================================================================ A41
def a41():
    d = R / "a41"
    s = pd.read_csv(d / "plant_summary.csv")
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.1))
    feats = [("rrr_30s", "30 s subspace"), ("rrr_0.5s", "0.5 s subspace"), ("pca", "PCA"),
             ("oracle_dir", "planted direction (privileged)")]
    x = np.log10(s.share.replace(0, 2e-4) * 100)
    for i, (f, lab) in enumerate(feats):
        axes[0].plot(x, s[f"{f}_share_units_majority"], marker="o", color=SERIES[i], label=lab)
        axes[1].plot(x, s[f"{f}_median_corrected"], marker="o", color=SERIES[i], label=lab)
        if f"{f}_median_angle" in s and f != "oracle_dir":
            axes[2].plot(x, s[f"{f}_median_angle"], marker="o", color=SERIES[i], label=lab)
    axes[0].axhline(0.5, color=TXT2, ls="--", lw=0.8)
    axes[0].set_ylabel("share of 16 sessions above the null 95th pct\n(majority of 3 plants)")
    axes[1].set_ylabel("median corrected R² (real - null median)")
    axes[2].set_ylabel("median angle planted loading vs subspace (deg)")
    summ = json.loads((d / "summary.json").read_text())
    for ax in axes:
        ax.set_xlabel("planted share, log10 % (leftmost = 0)")
        for v, ls in ((summ["real_prior_V_share_spec"], ":"),):
            ax.axvline(np.log10(v * 100), color=SERIES[7], ls=ls, lw=1)
    axes[0].text(np.log10(0.21) + 0.03, 0.9, "real prior V 0.21%", fontsize=6, color=TXT2)
    axes[0].legend(fontsize=6, loc="center left")
    fig.suptitle("A41 part 2: a pseudo-prior planted in real activity (registered pipeline, d = 5)", fontsize=9)
    save(fig, d / "fig_a41_plant")
    for mix in ("ar1", "mix"):
        f = d / f"synth_summary_{mix}.csv"
        if f.exists():
            ss = pd.read_csv(f)
            fig, ax = plt.subplots(figsize=(4.5, 3))
            xx = np.log10(ss.share.replace(0, 2e-4) * 100)
            ax.plot(xx, ss.rrr_30s_share_units_majority, marker="o", color=SERIES[0], label="30 s RRR, decoded > null")
            ax.plot(xx, ss.pca_share_units_majority, marker="o", color=SERIES[1], label="PCA, decoded > null")
            if "rrr_30s_median_poprec" in ss:
                ax.plot(xx, ss.rrr_30s_median_poprec, marker="s", color=SERIES[2], label="30 s RRR, median recovery")
            ax.axhline(0.5, color=TXT2, ls="--", lw=0.8)
            ax.set_xlabel("planted share, log10 % (leftmost: 0)")
            ax.legend(fontsize=6)
            ax.set_title(f"A41 part 3 synthetic ({mix})", fontsize=9)
            save(fig, d / f"fig_a41_synth_{mix}")


# ============================================================================ A43
def a43():
    d = R / "a43"
    g = pd.read_csv(d / "grid.csv")
    b = pd.read_csv(d / "boundaries.csv")
    fin = lambda x: np.where(np.isinf(x), np.sign(x) * 1.3, x)
    summ = b.groupby(["E", "rot", "drift", "method"]).agg(
        train_median=("boundary_train", "median"), heldout_median=("boundary_heldout", "median"),
        train_q25=("boundary_train", lambda x: x.quantile(0.25)),
        train_q75=("boundary_train", lambda x: x.quantile(0.75)), n=("seed", "size")).reset_index()
    summ.to_csv(d / "summary_boundaries.csv", index=False)
    print(summ.to_string())
    meths = ["within", "pooled", "pooled_norm", "pooled_data", "common"]
    fig, axes = plt.subplots(2, 3, figsize=(10, 5.4), sharey=True)
    for i, dr in enumerate((False, True)):
        for j, rot in enumerate((0, 30, 60)):
            ax = axes[i, j]
            for mi, m in enumerate(meths):
                ss = summ[(summ.drift == dr) & (summ.rot == rot) & (summ.method == m)].sort_values("E")
                ax.plot(ss.E + (mi - 2) * 0.08, fin(ss.train_median), marker="o", color=SERIES[mi], label=m)
                ax.plot(ss.E + (mi - 2) * 0.08, fin(ss.heldout_median), marker="x", color=SERIES[mi], lw=1, ls="--")
            ax.set_xscale("log")
            ax.set_xticks([2, 5, 10], ["2", "5", "10"])
            ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
            ax.set_title(f"rotation {rot} deg, {'with' if dr else 'no'} drift", fontsize=8.5)
            if j == 0:
                ax.set_ylabel("median boundary log10 ratio\n(solid: training envs; dashed: held out)")
            if i == 1:
                ax.set_xlabel("number of environments E")
    axes[0, 0].legend(fontsize=6.5)
    fig.suptitle("A43: cross-environment predictive learning (lower = weaker z recovered; ±1.3 = ±inf)", fontsize=9)
    save(fig, d / "fig_a43_boundaries")


# ============================================================================ A42
def a42():
    d = R / "a42"
    df = pd.read_csv(d / "runs.csv")
    summ = df.groupby(["data", "k", "model"]).agg(
        rec_lin_z=("rec_lin_z", "median"), rec_mlp_z=("rec_mlp_z", "median"), rec_lin_d=("rec_lin_d", "median"),
        test_pred_r2=("test_pred_r2", "median"), n_recovered=("recovered_z", "sum"),
        n_opt_failure=("opt_failure", "sum"), chance_p95_z=("chance_p95_z", "first"), n=("model", "size")).reset_index()
    summ.to_csv(d / "summary.csv", index=False)
    print(summ.to_string())
    models = ["rrr", "lin_mlp", "mlp_lin", "mlp_mlp", "hist_rrr", "hist_mlp"]
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.2), sharey=True)
    for ax, kind in zip(axes, ("linear", "poisson")):
        for ki, k in enumerate((1, 2)):
            for mi, m in enumerate(models):
                gg = df[(df.data == kind) & (df.k == k) & (df.model == m)]
                xx = mi + (ki - 0.5) * 0.3
                ax.scatter(np.full(len(gg), xx), gg.rec_lin_z, color=SERIES[ki], s=16,
                           label=f"k = {k}" if mi == 0 else None, edgecolor="white", linewidth=0.5)
            ax.axhline(df[(df.data == kind) & (df.k == k)].chance_p95_z.iloc[0], color=SERIES[ki], ls=":", lw=0.8)
        ax.axhline(0.5, color=TXT2, ls="--", lw=0.8)
        ax.set_xticks(range(len(models)), models, rotation=30, fontsize=7)
        ax.set_title(f"{kind} observations", fontsize=8.5)
    axes[0].set_ylabel("normalised linear-probe recovery of z (test)")
    axes[0].legend(fontsize=6.5)
    fig.suptitle("A42 pilot: nonlinear predictive models (dotted: chance 95th pct per k)", fontsize=9)
    save(fig, d / "fig_a42_recovery")


if __name__ == "__main__":
    for a in (sys.argv[1:] or ["a39", "a40", "a41", "a42", "a43"]):
        globals()[a]()
