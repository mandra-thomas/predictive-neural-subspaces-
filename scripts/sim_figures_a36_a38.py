"""Figures and summary tables for A36, A37 and A38 (METHODS_STUDY.md). Reads results_sim/<analysis>/*.csv and writes
fig_*.png and table_*.csv next to them.

Usage: python scripts/sim_figures_a36_a38.py a36|a37|a38
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_v] = "1"

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "results_sim"
S1, S2, S3, S4 = "#257de0", "#f47230", "#00b894", "#f2a600"
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
SEQ = LinearSegmentedColormap.from_list("seqblue", ["#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"])
DIV = LinearSegmentedColormap.from_list("div", ["#1757ac", "#84b9f3", "#efefef", "#f39a9a", "#c42f30"])
plt.rcParams.update({"font.size": 8.5, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "legend.frameon": False,
                     "savefig.dpi": 160, "savefig.bbox": "tight"})
MNAME = {"rrr": "RRR", "cca": "CCA", "pca": "PCA"}


def _heat(ax, piv, title, vmin=-3, vmax=4):
    arr = piv.to_numpy(float)
    show = np.where(np.isfinite(arr), arr, np.nan)
    ax.imshow(show, cmap=SEQ, vmin=vmin, vmax=vmax, aspect="auto", origin="lower")
    for i in range(arr.shape[0]):
        for j in range(arr.shape[1]):
            v = arr[i, j]
            txt = "never" if v == np.inf else ("always" if v == -np.inf else f"{v:.2f}")
            col = INK if (not np.isfinite(v) or v < (vmin + vmax) / 2) else "white"
            if not np.isfinite(v):
                ax.add_patch(plt.Rectangle((j - .5, i - .5), 1, 1, color="#efefef"))
            ax.text(j, i, txt, ha="center", va="center", fontsize=6.5, color=col)
    ax.set_xticks(range(arr.shape[1]), piv.columns)
    ax.set_yticks(range(arr.shape[0]), piv.index)
    ax.set_xlabel("horizon h (steps)")
    ax.set_ylabel("relevant time constant")
    ax.set_title(title, fontsize=8.5)
    ax.grid(False)


# ============================================================================ A36
def a36():
    out = R / "a36"
    d = pd.read_csv(out / "cells.csv.gz")
    for c in ("exact_log10_boundary", "rule_log10_boundary", "rule_a35_log10_boundary"):
        d[c] = d[c].astype(float)
    # ---- phase diagrams: reference slice
    for design, tag in (("nd1_c0", "one nuisance (tau 500), orthogonal loadings"),
                        ("nd3_c0.5", "three nuisances (tau 50, 300, 2000), cosine 0.5 + random")):
        fig, axes = plt.subplots(2, 3, figsize=(12, 6.4))
        for r, (kk, lab) in enumerate(((1, "exact"), (1, "rule"))):
            for c, meth in enumerate(("rrr", "cca", "pca")):
                s = d[(d.design == design) & (d.p == 20) & (d.noise == 1.0) & (d.lam_frac == 0.01) & (d.k == 1)
                      & (d.method == meth)]
                col = "exact_log10_boundary" if lab == "exact" else "rule_log10_boundary"
                piv = s.pivot_table(index="tau_z", columns="h", values=col, aggfunc="first")
                _heat(axes[r, c], piv, f"{MNAME[meth]}: {lab} log10 boundary ratio")
        fig.suptitle(f"A36 phase diagram, {tag}; k = 1, p = 20, noise 1, lambda_frac 0.01.\n"
                     "Cell = log10 of the relevant/nuisance variance ratio above which the relevant latent is "
                     "recovered (normalised recovery >= 0.5)", fontsize=9)
        fig.tight_layout()
        fig.savefig(out / f"fig_a36_phase_{design}.png")
        plt.close(fig)
    # ---- k panels for RRR, one nuisance vs three orthogonal
    fig, axes = plt.subplots(2, 3, figsize=(12, 6.4))
    for r, design in enumerate(("nd3_orth", "nd3_c0.5")):
        for c, k in enumerate((1, 2, 4)):
            s = d[(d.design == design) & (d.p == 20) & (d.noise == 1.0) & (d.lam_frac == 0.01) & (d.k == k)
                  & (d.method == "rrr")]
            _heat(axes[r, c], s.pivot_table(index="tau_z", columns="h", values="exact_log10_boundary",
                                            aggfunc="first"), f"RRR exact, {design}, k = {k}")
    fig.suptitle("A36: exact RRR boundary by rank, three nuisances; p = 20, noise 1, lambda_frac 0.01", fontsize=9)
    fig.tight_layout()
    fig.savefig(out / "fig_a36_phase_rank_rrr.png")
    plt.close(fig)
    # ---- rule vs exact scatter
    fin = d[np.isfinite(d.exact_log10_boundary) & np.isfinite(d.rule_log10_boundary)].copy()
    grp = {"nd1_c0": "orthogonal", "nd3_orth": "orthogonal", "nd3_c0": "cosine 0 + random others",
           "nd1_c0.5": "cosine 0.5 (+ random others)", "nd3_c0.5": "cosine 0.5 (+ random others)"}
    fin["group"] = fin.design.map(grp)
    fig, axes = plt.subplots(1, 3, figsize=(12, 4))
    for ax, meth in zip(axes, ("rrr", "cca", "pca")):
        s = fin[fin.method == meth].drop_duplicates(subset=[c for c in fin.columns if c != "h"] if meth == "pca" else None)
        for g, col in zip(("orthogonal", "cosine 0 + random others", "cosine 0.5 (+ random others)"), (S1, S2, S3)):
            q = s[s.group == g]
            ax.scatter(q.rule_log10_boundary, q.exact_log10_boundary, s=9, color=col, alpha=0.6, lw=0,
                       label=f"{g} (n = {len(q)})")
        lim = [-6.2, 4.2]
        ax.plot(lim, lim, color=INK2, lw=1)
        ax.set_xlim(lim)
        ax.set_ylim(lim)
        ax.set_xlabel("rule log10 boundary (ridge and noise included)")
        ax.set_ylabel("exact log10 boundary")
        ax.set_title(MNAME[meth])
        ax.legend(fontsize=7, loc="upper left")
    fig.suptitle("A36: analytic rule against the exact population boundary (cells where both are finite)", fontsize=9)
    fig.tight_layout()
    fig.savefig(out / "fig_a36_rule_vs_exact.png")
    plt.close(fig)
    # ---- noise and ridge tracking
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.8))
    for ax, lf in zip(axes, (0.0, 0.01, 1.0)):
        for nz, col in zip((0.25, 1.0, 4.0), (S1, S2, S3)):
            s = d[(d.design == "nd1_c0") & (d.p == 20) & (d.noise == nz) & (d.lam_frac == lf) & (d.k == 1)
                  & (d.method == "rrr") & (d.tau_z == 20)].sort_values("h")
            ax.plot(s.h, s.exact_log10_boundary.replace(np.inf, np.nan), color=col, lw=2, label=f"exact, noise {nz:g}")
            ax.plot(s.h, s.rule_log10_boundary.replace(np.inf, np.nan), "o", color=col, ms=5, mfc="none")
            ax.plot(s.h, s.rule_a35_log10_boundary.replace(np.inf, np.nan), "x", color=col, ms=5)
        ax.set_xscale("log", base=2)
        ax.set_xlabel("horizon h")
        ax.set_ylabel("log10 boundary ratio")
        ax.set_title(f"RRR, tau_z 20, one nuisance, lambda_frac {lf:g}")
        if lf == 0.0:
            ax.legend(fontsize=7, title="line: exact; o: rule; x: A35 rule", title_fontsize=7)
    fig.tight_layout()
    fig.savefig(out / "fig_a36_noise_ridge.png")
    plt.close(fig)
    # ---- diff distribution by factor (non-orthogonal designs)
    non = fin[fin.group != "orthogonal"]
    factors = ["design", "tau_z", "h", "k", "noise", "p", "lam_frac"]
    fig, axes = plt.subplots(3, len(factors), figsize=(16, 7.5), sharey="row")
    for r, meth in enumerate(("rrr", "cca", "pca")):
        s = non[non.method == meth]
        for c, f in enumerate(factors):
            levels = sorted(s[f].unique(), key=lambda v: (str(type(v)), v))
            data = [s.loc[s[f] == lv, "diff_exact_minus_rule"].dropna().to_numpy() for lv in levels]
            ax = axes[r, c]
            ax.boxplot([x if len(x) else [np.nan] for x in data], widths=0.6, showfliers=True,
                       flierprops={"ms": 2, "mec": INK2}, medianprops={"color": S2, "lw": 1.5})
            ax.set_xticks(range(1, len(levels) + 1), [str(v) for v in levels], rotation=45, fontsize=6.5)
            ax.axhline(0, color=INK2, lw=0.8)
            if c == 0:
                ax.set_ylabel(f"{MNAME[meth]}: exact - rule (log10)")
            if r == 0:
                ax.set_title(f)
    fig.suptitle("A36: exact minus rule boundary, non-orthogonal loading designs (both finite)", fontsize=9)
    fig.tight_layout()
    fig.savefig(out / "fig_a36_diff_by_factor.png")
    plt.close(fig)


def a36_tables():
    """Summary tables for the A36 result note."""
    out = R / "a36"
    d = pd.read_csv(out / "cells.csv.gz")
    pca_first = d[(d.method != "pca") | (d.h == 1)]           # PCA rows are h-independent copies: count once
    orth = pca_first.design.isin(["nd1_c0", "nd3_orth"])
    pca_first = pca_first.assign(orthogonal=orth)
    both = np.isfinite(pca_first.exact_log10_boundary) & np.isfinite(pca_first.rule_log10_boundary)
    pca_first = pca_first.assign(both_finite=both, cat_agree=pca_first.exact_cat == pca_first.rule_cat,
                                 absdiff=(pca_first.exact_log10_boundary - pca_first.rule_log10_boundary).abs()
                                 .where(both))
    pca_first["discrepant"] = (~pca_first.cat_agree) | (pca_first.absdiff > 0.1)
    res = {}
    for (meth, o), g in pca_first.groupby(["method", "orthogonal"]):
        res[f"{meth}_{'orth' if o else 'nonorth'}"] = {
            "n_cells": int(len(g)), "n_trivial_k_ge_K": int(g.trivial_k_ge_K.sum()),
            "categories_exact": g.exact_cat.value_counts().to_dict(),
            "category_agreement": float(g.cat_agree.mean()), "n_category_mismatch": int((~g.cat_agree).sum()),
            "n_both_finite": int(g.both_finite.sum()),
            "max_absdiff": float(g.absdiff.max()) if g.both_finite.any() else None,
            "median_absdiff": float(g.absdiff.median()) if g.both_finite.any() else None,
            "q95_absdiff": float(g.absdiff.quantile(0.95)) if g.both_finite.any() else None,
            "n_absdiff_gt_0.1": int((g.absdiff > 0.1).sum()), "n_discrepant": int(g.discrepant.sum()),
            "n_nonmonotone_exact": int((g.exact_n_cross > 1).sum()),
            "a35_rule_n_absdiff_gt_0.1": int(((g.exact_log10_boundary - g.rule_a35_log10_boundary).abs() > 0.1).sum()),
            "a35_rule_category_agreement": float(((g.exact_cat) == np.where(
                g.rule_a35_log10_boundary == np.inf, "never", np.where(g.rule_a35_log10_boundary == -np.inf, "always",
                                                                       "finite"))).mean()),
            "n_boundary_chance_q95_ge_0.5": int((g.chance_q95_at_boundary >= 0.5).sum()),
            "median_transition_width": float(g.transition_width_10_90.median()) if g.both_finite.any() else None}
    # discrepancy classes
    disc = pca_first[pca_first.discrepant].copy()
    def cls(r):
        if r.orthogonal:
            return "orthogonal: unexplained (rule error?)"
        if r.exact_cat != r.rule_cat:
            return "non-orthogonal: category mismatch"
        return "non-orthogonal: shifted boundary"
    disc["class"] = disc.apply(cls, axis=1) if len(disc) else []
    disc.to_csv(out / "table_a36_discrepant_cells.csv.gz", index=False)
    res["discrepancy_classes"] = {f"{a} | {b}": int(v) for (a, b), v in disc.groupby(["class", "method"]).size().items()} if len(disc) else {}
    res["discrepant_mechanism_stats"] = {}
    if len(disc):
        for meth, g in disc.groupby("method"):
            res["discrepant_mechanism_stats"][meth] = {
                "median_transition_width": float(g.transition_width_10_90.median()),
                "frac_transition_width_gt_0.05": float((g.transition_width_10_90 > 0.05).mean()),
                "median_eig_relerr_at_exact": float(g.eig_relerr_at_exact.median()),
                "by_design": {str(a): int(b) for a, b in g.design.value_counts().items()}, "by_k": {str(a): int(b) for a, b in g.k.value_counts().items()}}
    # per-factor distribution of the difference (both finite)
    rows = []
    for meth in ("rrr", "cca", "pca"):
        for f in ("design", "tau_z", "h", "k", "noise", "p", "lam_frac"):
            for lv, g in pca_first[(pca_first.method == meth) & pca_first.both_finite].groupby(f):
                x = g.exact_log10_boundary - g.rule_log10_boundary
                rows.append({"method": meth, "factor": f, "level": lv, "n": len(x), "median": x.median(),
                             "q05": x.quantile(0.05), "q95": x.quantile(0.95), "max_abs": x.abs().max(),
                             "frac_abs_gt_0.1": (x.abs() > 0.1).mean()})
    pd.DataFrame(rows).to_csv(out / "table_a36_diff_by_factor.csv", index=False)
    # nuisance recovery at the boundary
    nr = []
    for meth, g in pca_first[np.isfinite(pca_first.exact_log10_boundary)].groupby("method"):
        for j in (1, 2, 3):
            if f"nuis{j}_rec_below" in g:
                a, b = g[f"nuis{j}_rec_below"].dropna(), g[f"nuis{j}_rec_above"].dropna()
                nr.append({"method": meth, "nuisance": j, "n": len(a), "median_below": a.median(),
                           "median_above": b.median(), "frac_lost_on_crossing": float(((a >= 0.5) & (b < 0.5)).mean())})
    pd.DataFrame(nr).to_csv(out / "table_a36_nuisance_at_boundary.csv", index=False)
    (out / "summary.json").write_text(json.dumps(res, indent=1, default=str))
    print(json.dumps(res, indent=1, default=str))


# ============================================================================ A37
def a37():
    out = R / "a37"
    s = pd.read_csv(out / "summary.csv")
    cases = json.loads((out / "config.json").read_text())["cases"]
    base = s[(s.kind == "base") & (s.lam_frac == 1e-3) & (s.centering == "pooled")]
    # ---- learning curves: population recovery of learned W, distance to optimum, test vs in-sample
    fig, axes = plt.subplots(3, 5, figsize=(17, 9), sharex=True)
    for c, (case, spec) in enumerate(cases.items()):
        q = base[(np.isclose(base.ratio, spec["ratio"])) & (base.k == spec["k"])]
        for mm, col in zip((1, 4, 16, 64), (S1, S2, S3, S4)):
            g = q[q.m == mm].sort_values("N")
            ax = axes[0, c]
            ax.plot(g.N, g.pop_rec_z_median, "-o", color=col, ms=3, lw=1.6, label=f"m = {mm}")
            ax.fill_between(g.N, g.pop_rec_z_q25, g.pop_rec_z_q75, color=col, alpha=0.15, lw=0)
            axes[1, c].plot(g.N, g.dist_to_opt_median, "-o", color=col, ms=3, lw=1.6)
            axes[1, c].fill_between(g.N, g.dist_to_opt_q25, g.dist_to_opt_q75, color=col, alpha=0.15, lw=0)
        g1 = q[q.m == 1].sort_values("N")
        axes[0, c].axhline(g1.opt_rec_z.iloc[0], color=INK, lw=1, ls="--", label="population optimum")
        axes[0, c].axhline(g1.chance_q95_z.iloc[0], color=INK2, lw=1, ls=":", label="chance 95th pct")
        axes[0, c].set_title(f"{case}: ratio {spec['ratio']:.3g}, k = {spec['k']}")
        axes[2, c].plot(g1.N, g1.pop_rec_z_median, "-o", color=S1, ms=3, label="population metric of learned W")
        axes[2, c].plot(g1.N, g1.test_rec_z_median, "-s", color=S2, ms=3, label="test-trajectory readout")
        axes[2, c].plot(g1.N, g1.insample_rec_z_median, "-^", color=S3, ms=3, label="in-sample readout")
        for r in range(3):
            axes[r, c].set_xscale("log")
        axes[2, c].set_xlabel("total samples N")
    axes[0, 0].set_ylabel("recovery of z (population, median, IQR)")
    axes[1, 0].set_ylabel("distance to population optimum")
    axes[2, 0].set_ylabel("recovery of z, m = 1 (median)")
    axes[0, 0].legend(fontsize=7)
    axes[2, 0].legend(fontsize=7)
    fig.suptitle("A37 learning curves (20 seeds; RRR h = 4, p = 60, pooled centring). Row 2 separates convergence "
                 "to the population optimum from recovery of the relevant latent (row 1)", fontsize=9)
    fig.tight_layout()
    fig.savefig(out / "fig_a37_learning_curves.png")
    plt.close(fig)
    # ---- sweeps (m = 1)
    sweeps = {"p": ("p", (20, 60, 200)), "tau": ("tau_z", (5.0, 20.0, 80.0)), "k": ("k", (1, 2, 4)),
              "lam": ("lam_frac", (1e-4, 1e-3, 1e-2, 1.0))}
    fig, axes = plt.subplots(4, 5, figsize=(17, 11), sharex=True)
    m1 = s[(s.m == 1) & (s.centering == "pooled")]
    for c, (case, spec) in enumerate(cases.items()):
        r0, k0 = spec["ratio"], spec["k"]
        for r, (sw, (col_, levels)) in enumerate(sweeps.items()):
            ax = axes[r, c]
            for lv, colr in zip(levels, (S1, S2, S3, S4)):
                q = m1[np.isclose(m1.ratio, r0)]
                cond = {"p": 60, "tau_z": 20.0, "k": k0, "lam_frac": 1e-3}
                cond[col_] = lv
                for kk, vv in cond.items():
                    q = q[np.isclose(q[kk], vv)]
                q = q.sort_values("N")
                if len(q) == 0:
                    continue
                ax.plot(q.N, q.pop_rec_z_median, "-o", color=colr, ms=3, label=f"{col_} = {lv:g}")
                ax.axhline(q.opt_rec_z.iloc[0], color=colr, ls="--", lw=0.8)
            ax.set_xscale("log")
            if c == 0:
                ax.set_ylabel(f"sweep {col_}: recovery of z")
            if r == 0:
                ax.set_title(f"{case}: ratio {r0:.3g}, k = {k0}")
            ax.legend(fontsize=6.5)
    for ax in axes[-1]:
        ax.set_xlabel("N (m = 1)")
    fig.suptitle("A37 one-at-a-time sweeps (median over 20 seeds; dashed = population optimum of that setting)",
                 fontsize=9)
    fig.tight_layout()
    fig.savefig(out / "fig_a37_sweeps.png")
    plt.close(fig)
    # ---- centring comparison
    fig, axes = plt.subplots(1, 5, figsize=(17, 3.6), sharey=True)
    bb = s[(s.kind == "base") & (s.lam_frac == 1e-3)]
    for c, (case, spec) in enumerate(cases.items()):
        q = bb[(np.isclose(bb.ratio, spec["ratio"])) & (bb.k == spec["k"])]
        for mm, col in zip((4, 16, 64), (S2, S3, S4)):
            for cen, ls in (("pooled", "-"), ("per_traj", "--")):
                g = q[(q.m == mm) & (q.centering == cen)].sort_values("N")
                axes[c].plot(g.N, g.pop_rec_z_median, ls, color=col, lw=1.5, label=f"m {mm}, {cen}")
        axes[c].set_xscale("log")
        axes[c].set_title(f"{case}")
        axes[c].set_xlabel("N")
    axes[0].set_ylabel("recovery of z (median)")
    axes[0].legend(fontsize=6.5)
    fig.suptitle("A37: pooled (solid) vs per-trajectory (dashed) centring", fontsize=9)
    fig.tight_layout()
    fig.savefig(out / "fig_a37_centring.png")
    plt.close(fig)


# ============================================================================ A38
def a38():
    out = R / "a38"
    pop = pd.read_csv(out / "population.csv.gz")
    bnd = pd.read_csv(out / "boundaries.csv")
    show = ["single_h1", "single_h4", "single_h16", "single_h64", "multi_uniform_4", "multi_uniform_log",
            "multi_invvar_4"]
    for design in ("orth", "random"):
        labelled = set()
        fig, axes = plt.subplots(2, 4, figsize=(15, 6.5), sharey=True)
        for r, nuis in enumerate(("three", "two")):
            for c, k in enumerate((1, 2, 4, 8)):
                b = bnd[(bnd.nuis == nuis) & (bnd.loadings == design) & (bnd.k == k)]
                ax = axes[r, c]
                for i, meth in enumerate(show + ["separate_k4", "separate_rankk_UNMATCHED"]):
                    q = b[b.method == meth].sort_values("tau_z")
                    if len(q) == 0:
                        continue
                    y = q.log10_boundary.replace([np.inf, -np.inf], [4.5, -6.5])
                    single = meth.startswith("single")
                    col = INK2 if single else {"multi_uniform_4": S1, "multi_uniform_log": S2,
                                               "multi_invvar_4": S3, "separate_k4": S4,
                                               "separate_rankk_UNMATCHED": "#ee7fac"}[meth]
                    ax.plot(np.arange(len(q)) + (i - 4) * 0.04, y, "-" if not single else ":", marker="o", ms=3,
                            color=col, lw=1.2 if single else 1.8, label=meth if meth not in labelled else None)
                    labelled.add(meth)
                ax.set_xticks(range(4), [f"{t:g}" for t in sorted(b.tau_z.unique())])
                ax.set_xlabel("relevant time constant")
                ax.set_title(f"{nuis} nuisances, k = {k}")
                ax.axhline(4.5, color=GRID)
        axes[0, 0].set_ylabel("log10 boundary (4.5 = never, -6.5 = always)")
        axes[1, 0].set_ylabel("log10 boundary")
        fig.legend(loc="lower center", ncol=5, fontsize=7)
        fig.suptitle(f"A38: boundary variance ratio by method ({design} loadings). Grey dotted: single horizons; "
                     "pink: UNMATCHED 4k-dimensional reference", fontsize=9)
        fig.tight_layout(rect=(0, 0.08, 1, 1))
        fig.savefig(out / f"fig_a38_boundaries_{design}.png")
        plt.close(fig)
    # predictive cost: pred h1 / h16 of multi vs single at k = 1
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8))
    q = pop[(pop.loadings == "orth") & (pop.k == 1) & (pop.tau_z == 20.0) & (pop.nuis == "three")]
    for ax, col in zip(axes, ("pred_h1", "pred_h16")):
        for meth, c in zip(("single_h1", "single_h16", "multi_uniform_4", "multi_invvar_4"), (S1, S2, S3, S4)):
            g = q[q.method == meth].sort_values("ratio")
            ax.plot(g.ratio, g[col], "-", color=c, lw=1.8, label=meth)
        ax.set_xscale("log")
        ax.set_xlabel("variance ratio")
        ax.set_ylabel(f"share of predictable variance ({col[5:]})")
    axes[0].legend(fontsize=7)
    fig.suptitle("A38: predictive performance, three nuisances, relevant tau 20, k = 1, orthogonal", fontsize=9)
    fig.tight_layout()
    fig.savefig(out / "fig_a38_predictive.png")
    plt.close(fig)


if __name__ == "__main__":
    if sys.argv[1] == "a36":
        a36_tables()
    {"a36": a36, "a37": a37, "a38": a38}[sys.argv[1]]()
