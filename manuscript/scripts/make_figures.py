"""Figures for the provisional manuscript (manuscript/figures/mfig_*.pdf).

Light computation only: analytic curves from the closed-form eigenvalues of Section 2, and re-plotting of existing
result files in the main repository (no model fitting). Run:

    /opt/miniconda3/envs/pns/bin/python manuscript/scripts/make_figures.py

PNS_REPO points to the repository holding the result folders (default: the main checkout).
Figures whose result files do not exist yet are skipped with a message (the manuscript then shows a placeholder).
"""
import json
import os
from pathlib import Path

for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[v] = "1"
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

REPO = Path(os.environ.get("PNS_REPO", "/Users/gunnarmisha/Documents/school-ms/fall-2026/predictive-neural-subspaces"))
OUT = Path(__file__).resolve().parents[1] / "figures"
OUT.mkdir(exist_ok=True)

BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
GREY, DARK = "#8c8c8c", "#191919"
plt.rcParams.update({
    "font.size": 8, "axes.titlesize": 8.5, "axes.labelsize": 8, "legend.fontsize": 7, "xtick.labelsize": 7,
    "ytick.labelsize": 7, "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.6,
    "lines.linewidth": 1.6, "pdf.fonttype": 42, "axes.edgecolor": "#444444", "axes.labelcolor": DARK,
    "xtick.color": "#444444", "ytick.color": "#444444", "legend.frameon": False,
})


def panel(ax, letter):
    t = ax.get_title()
    ax.set_title("")
    ax.set_title(f"$\\bf{{{letter}}}$  " + t, loc="left")


# ------------------------------------------------------------------ closed forms (Section 2)
def mu_rrr(v, tau, h, s):
    return (v * np.exp(-h / tau)) ** 2 / (v + s)


def mu_cca(v, tau, h, s):
    return v * np.exp(-h / tau) / (v + s)


def boundary_rrr(v_n, tau_r, tau_n, h, s):
    """Relevant variance at which the two RRR eigenvalues tie (orthogonal loadings, rank 1)."""
    m = mu_rrr(v_n, tau_n, h, s)
    a = np.exp(-2 * h / tau_r)
    return (m + np.sqrt(m ** 2 + 4 * a * m * s)) / (2 * a)


def boundary_cca(v_n, tau_r, tau_n, h, s):
    m = mu_cca(v_n, tau_n, h, s)
    a = np.exp(-h / tau_r)
    with np.errstate(divide="ignore", invalid="ignore"):
        v = m * s / (a - m)
    return np.where(a > m, v, np.inf)


def fig_theory():
    s = 1.0          # isotropic noise variance plus ridge (lambda) in units of the noise
    v_n, tau_n = 2.0, 500.0
    fig, axs = plt.subplots(1, 3, figsize=(7.0, 2.25), constrained_layout=True)
    # (a) eigenvalues against horizon, hypothetical parameters
    h = np.logspace(0, np.log10(300), 200)
    ax = axs[0]
    ax.plot(h, mu_rrr(v_n, tau_n, h, s), color=GREY, label="nuisance: var 2, $\\tau$ 500")
    for v_r, ls in ((1.0, "-"), (0.2, "--")):
        ax.plot(h, mu_rrr(v_r, 20, h, s), color=BLUE, ls=ls, label=f"relevant: var {v_r}, $\\tau$ 20")
    ax.plot(h, mu_rrr(4.0, 20, h, s), color=ORANGE, label="relevant: var 4, $\\tau$ 20")
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_ylim(1e-6, 5)
    ax.set_xlabel("horizon $h$ (steps)"); ax.set_ylabel("RRR eigenvalue $\\mu_i(h)$")
    ax.set_title("Eigenvalues by horizon")
    ax.legend(loc="lower left", handlelength=1.6)
    panel(ax, "a")
    # (b) boundary variance ratio against horizon for three relevant timescales
    ax = axs[1]
    h = np.logspace(0, np.log10(128), 200)
    for tau_r, col in ((5, AQUA), (20, BLUE), (80, ORANGE)):
        ax.plot(h, boundary_rrr(v_n, tau_r, tau_n, h, s) / v_n, color=col, label=f"RRR, $\\tau_r$ {tau_r}")
        ax.plot(h, boundary_cca(v_n, tau_r, tau_n, h, s) / v_n, color=col, ls=":", label=f"CCA, $\\tau_r$ {tau_r}")
    ax.axhline(1.0, color=GREY, lw=1, ls="--")
    ax.text(1.1, 1.15, "PCA boundary", color=GREY, fontsize=6.5)
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_ylim(0.05, 200)
    ax.set_xlabel("horizon $h$ (steps)"); ax.set_ylabel("variance ratio needed\n(relevant / nuisance)")
    ax.set_title("Rank-1 recovery boundary")
    ax.legend(ncol=2, loc="upper left", fontsize=6, handlelength=1.4, columnspacing=0.8)
    panel(ax, "b")
    # (c) dependence on the variance of a weak latent: quadratic (RRR) vs linear (CCA)
    ax = axs[2]
    v = np.logspace(-4, 1, 200)
    ax.plot(v, mu_rrr(v, 20, 4, s) / mu_rrr(1.0, 20, 4, s), color=BLUE, label="RRR $\\propto \\sigma^4$ when weak")
    ax.plot(v, mu_cca(v, 20, 4, s) / mu_cca(1.0, 20, 4, s), color=BLUE, ls=":", label="CCA $\\propto \\sigma^2$ when weak")
    ax.plot(v, (v * np.exp(-8 / 20)) / (1.0 * np.exp(-8 / 20)), color=GREY, ls="--", label="budget heuristic $\\rho^2 V$")
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_ylim(1e-8, 50)
    ax.set_xlabel("latent variance $\\sigma_i^2$ (noise = 1)"); ax.set_ylabel("eigenvalue relative to $\\sigma_i^2=1$")
    ax.set_title("Dependence on latent variance")
    ax.legend(loc="lower right")
    panel(ax, "c")
    fig.savefig(OUT / "mfig_theory.pdf"); plt.close(fig)
    print("wrote mfig_theory.pdf")


# ------------------------------------------------------------------ A29 stage 1
def fig_budget():
    f = REPO / "results" / "a29" / "stage1.csv"
    if not f.exists():
        print("skip budget: no", f); return
    d = pd.read_csv(f)
    fig, axs = plt.subplots(1, 2, figsize=(6.2, 2.3), constrained_layout=True)
    ax = axs[0]
    floored = d.V <= 0
    lagname = {1: "0.5 s", 4: "2 s", 16: "8 s", 60: "30 s"}
    cols = {1: AQUA, 4: BLUE, 16: ORANGE, 60: DARK}
    for L, g in d[~floored].groupby("lag"):
        ax.scatter(g.margin, g.observed, s=10, color=cols[L], label=lagname[L], alpha=0.8, lw=0)
    ax.scatter(d[floored].margin, d[floored].observed, s=10, facecolor="none", edgecolor=GREY, lw=0.6,
               label="$V\\leq 0$ (floored)")
    ax.axvline(0, color=GREY, lw=0.8, ls="--"); ax.axhline(0, color=GREY, lw=0.6)
    ax.set_xlabel("budget margin $\\log(\\rho^2 V/\\lambda_d)$"); ax.set_ylabel("corrected prior $R^2$ of subspace")
    ax.set_title("A29 stage 1: 176 cells, 16 sessions")
    ax.legend(loc="upper left", ncol=2, fontsize=6)
    panel(ax, "a")
    ax = axs[1]
    v = d.groupby("eid").V.first().sort_values()
    ax.bar(np.arange(len(v)), v.values, color=[GREY if x <= 0 else BLUE for x in v.values], width=0.7)
    ax.axhline(0, color=DARK, lw=0.6)
    ax.set_xlabel("session (sorted)"); ax.set_ylabel("pseudo-corrected $V$ (summed z-variance)")
    ax.set_title(f"Prior variance $V$: {int((v <= 0).sum())} of {len(v)} sessions $\\leq 0$")
    panel(ax, "b")
    fig.savefig(OUT / "mfig_budget.pdf"); plt.close(fig)
    print("wrote mfig_budget.pdf")


# ------------------------------------------------------------------ behavioural-history association across controls
def _rk(block):
    r = block["rank"] if "rank" in block else block
    return r["sequence_mean"], r.get("sequence_ci"), r["n_sequences_positive"], r["p_signflip"]


def fig_history():
    fa, fb, fc = (REPO / "results_a24" / "summary.json", REPO / "results_a26" / "summary.json",
                  REPO / "results_a28" / "summary.json")
    if not (fa.exists() and fb.exists() and fc.exists()):
        print("skip history: missing summaries"); return
    a24, a26, a28 = (json.load(open(f)) for f in (fa, fb, fc))
    rows = [
        ("A23 J0 vs pseudo-sessions (all 456 pairs)", a24["control"]["J0_a23"]["rank"], BLUE),
        ("A24 + wheel speed and previous RT", a24["control"]["J0_control"]["rank"], BLUE),
        ("A26 primary sample, unadjusted (385 pairs)", a26["primary"]["unadj"]["rank_pseudo"], BLUE),
        ("A26 + video motion, pupil, licks, wheel", a26["primary"]["adj"]["rank_pseudo"], BLUE),
        ("A24 swap null, pre-specified rank", a24["swap"]["rank"], ORANGE),
    ]
    det = [("none", "0"), ("20", "20"), ("10", "10"), ("5", "5"), ("2.5", "2.5")]
    fig, axs = plt.subplots(1, 3, figsize=(7.2, 2.5), constrained_layout=True, gridspec_kw={"width_ratios": [1.45, 1, 1]})
    ax = axs[0]
    for i, (lab, r, col) in enumerate(rows):
        m, ci, npos, p = _rk(r)
        y = len(rows) - 1 - i
        if ci:
            ax.plot(ci, [y, y], color=col, lw=1.4)
        ax.plot(m, y, "o", color=col, ms=5)
        ax.text(0.205, y, f"{npos}/12\np={p:.2g}", va="center", fontsize=5.8, color=DARK)
    ax.axvline(0, color=GREY, lw=0.8)
    ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[0] for r in rows][::-1], fontsize=6.5)
    ax.set_xlim(-0.2, 0.2)
    ax.set_xlabel("mean rank score, 12 sequences (95% CI)")
    ax.set_title("J0 under controls")
    panel(ax, "a")
    x = np.arange(len(det))
    pers = a28["periods"]
    ranks = [pers[k]["rank_pseudo"]["sequence_mean"] for _, k in det]
    cis = [pers[k]["rank_pseudo"].get("sequence_ci") for _, k in det]
    ps = [pers[k]["rank_pseudo"]["p_signflip"] for _, k in det]
    ax = axs[1]
    for xi, r_, ci, p_ in zip(x, ranks, cis, ps):
        if ci:
            ax.plot([xi, xi], ci, color=BLUE, lw=1.2)
        ax.plot(xi, r_, "o", color=BLUE, ms=4.5)
        ax.text(xi + 0.12, r_ + 0.01, f"{p_:.2g}", fontsize=5.5, va="bottom")
    ax.axhline(0, color=GREY, lw=0.6)
    ax.set_xticks(x); ax.set_xticklabels([d_[0] for d_ in det])
    ax.set_ylabel("J0 rank vs pseudo-sessions")
    ax.set_xlabel("drift removed: shortest period (min)")
    ax.set_title("A28: drift-removal sweep")
    panel(ax, "b")
    # power of planted history controls at each period (A27 gate rates stored in results_a28/summary.json, "controls")
    ax = axs[2]
    ctl = a28["controls"]
    power_sel = [ctl[k]["H_sel|taunan|b0|a0.05"]["rej_pseudo"] for _, k in det]
    power_short = [ctl[k]["H_short|taunan|b0|a0.05"]["rej_pseudo"] for _, k in det]
    print("  A28 control power (selected, 2-trial):", power_sel, power_short)
    ax.plot(x, power_sel, "s-", color=ORANGE, ms=3.5, label="planted selected latent")
    ax.plot(x, power_short, "^-", color=AQUA, ms=3.5, label="planted 2-trial memory")
    ax.set_ylim(0, 1); ax.axhline(0.8, color=GREY, lw=0.6, ls="--")
    ax.set_xticks(x); ax.set_xticklabels([d_[0] for d_ in det])
    ax.set_ylabel("detection rate (a = 0.05)")
    ax.set_xlabel("drift removed: shortest period (min)")
    ax.set_title("Same sweep: power of controls")
    ax.legend(loc="upper right", fontsize=5.8)
    panel(ax, "c")
    
    fig.savefig(OUT / "mfig_history_controls.pdf"); plt.close(fig)
    print("wrote mfig_history_controls.pdf")


# ------------------------------------------------------------------ A32 spontaneous activity
def fig_spont():
    fs, fw = REPO / "results" / "a32" / "sessions.csv", REPO / "results" / "a32" / "task_windows.csv"
    if not (fs.exists() and fw.exists()):
        print("skip spont"); return
    s = pd.read_csv(fs)
    w = pd.read_csv(fw)
    s = s.sort_values("task_slope_whole").reset_index(drop=True)
    fig, axs = plt.subplots(1, 2, figsize=(6.6, 2.4), constrained_layout=True)
    for ax, col, lab, letter in ((axs[0], "slope", "slow-mode slope (task SD per min)", "a"),
                                 (axs[1], "unit_cons", "unit consistency (Spearman)", "b")):
        for i, row in s.iterrows():
            tw = w[w.eid == row.eid][col].dropna()
            if len(tw):
                q = np.quantile(tw, [0.05, 0.25, 0.5, 0.75, 0.95])
                ax.plot([i, i], [q[0], q[4]], color=GREY, lw=0.8)
                ax.plot([i, i], [q[1], q[3]], color=GREY, lw=3, alpha=0.6, solid_capstyle="butt")
            ax.plot(i, row[col], "o", color=ORANGE, ms=4.5, zorder=3)
        ax.axhline(0, color=DARK, lw=0.6)
        ax.set_xticks(range(len(s))); ax.set_xticklabels(s.subject, rotation=70, fontsize=5.5)
        ax.set_ylabel(lab)
        panel(ax, letter)
    axs[0].set_title("Spontaneous period (orange) vs task stretches (grey)")
    axs[1].set_title("Do the same units keep drifting at rest?")
    fig.savefig(OUT / "mfig_spont.pdf"); plt.close(fig)
    print("wrote mfig_spont.pdf")


# ------------------------------------------------------------------ A35 pilot
def fig_a35():
    f = REPO / "results" / "a35" / "cells.csv"
    if not f.exists():
        print("skip a35"); return
    d = pd.read_csv(f)
    cell = d.groupby(["ratio", "tau_z", "h", "c", "T"]).mean(numeric_only=True).reset_index()
    sub = cell[(cell.c == 0) & (cell["T"] == 20000)]
    fig, axs = plt.subplots(1, 3, figsize=(7.0, 2.3), constrained_layout=True, sharey=True)
    ratios = np.sort(sub.ratio.unique())
    hs = np.sort(sub.h.unique())
    for ax, m, title, letter in ((axs[0], "rrr", "RRR", "a"), (axs[1], "cca", "CCA (whitened)", "b"),
                                 (axs[2], "rrr_proxy", "RRR after noisy nuisance proxy", "c")):
        for j, tz in enumerate((5, 20, 80)):
            g = sub[sub.tau_z == tz]
            for hi, h in enumerate(hs):
                gg = g[g.h == h].sort_values("ratio")
                y = j * (len(hs) + 1) + hi
                rec = gg[f"rec_{m}"].values
                pred = gg[f"pred_{m}"].values.astype(bool)
                xs = np.log10(gg.ratio.values)
                ax.scatter(xs, np.full_like(xs, y), c=np.clip(rec, 0, 1), cmap="Blues", vmin=0, vmax=1, s=22,
                           marker="s", edgecolor="none")
                if pred.any():
                    ax.plot(xs[pred].min() - 0.25, y, marker="|", color=ORANGE, ms=7, mew=1.5)
        ax.set_title(title)
        ax.set_xlabel("log10 variance ratio")
        panel(ax, letter)
    yt = [j * (len(hs) + 1) + hi for j in range(3) for hi in range(len(hs))]
    axs[0].set_yticks(yt)
    axs[0].set_yticklabels([f"$\\tau_z$={tz}, h={h}" for tz in (5, 20, 80) for h in hs], fontsize=5.5)
    fig.savefig(OUT / "mfig_a35.pdf"); plt.close(fig)
    print("wrote mfig_a35.pdf")


def fig_a44():
    fw, fs = REPO / "results" / "a44" / "windows.csv", REPO / "results" / "a44" / "sessions.csv"
    if not (fw.exists() and fs.exists()):
        print("skip a44"); return
    w = pd.read_csv(fw)
    s = pd.read_csv(fs)
    fig, axs = plt.subplots(1, 2, figsize=(6.6, 2.4), constrained_layout=True, gridspec_kw={"width_ratios": [1.6, 1]})
    ax = axs[0]
    w = w[w.t_min_from_task_end >= -30]
    for eid, g in w.groupby("eid"):
        g = g.sort_values("t_min_from_task_end")
        y = g.mode_sd - g[(g.phase == "task") & (g.t_min_from_task_end > -2)].mode_sd.mean()
        ax.plot(g.t_min_from_task_end, y, color=GREY, lw=0.5, alpha=0.6)
    w = w.copy()
    w["tb"] = np.round(w.t_min_from_task_end)
    w["y"] = w.mode_sd - w.groupby("eid").apply(
        lambda g: g[(g.phase == "task") & (g.t_min_from_task_end > -2)].mode_sd.mean()).reindex(w.eid).values
    med = w.groupby(["phase", "tb"]).y.median().reset_index()
    for ph, col in (("task", BLUE), ("spont", ORANGE)):
        m = med[med.phase == ph]
        if len(m):
            ax.plot(m.tb, m.y, color=col, lw=2, label="task" if ph == "task" else "spontaneous (after gap)")
    ax.axvline(0, color=DARK, lw=0.6, ls="--")
    ax.set_xlim(-30, 15); ax.set_ylim(-2.5, 1.5)
    ax.set_xlabel("time from task end (min)"); ax.set_ylabel("slow mode (task SD), end of task = 0")
    ax.set_title("Slow mode around the end of the task")
    ax.legend(loc="lower right")
    panel(ax, "a")
    ax = axs[1]
    bp = s.breakpoint_min.values
    ax.hist(bp, bins=np.arange(-10.5, 11, 1), color=BLUE, edgecolor="white")
    ax.axvspan(-2, 2, color=GREY, alpha=0.2, lw=0)
    ax.axvline(np.median(bp), color=ORANGE, lw=1.5)
    ax.set_xlabel("fitted breakpoint (min from task end)"); ax.set_ylabel("sessions")
    ax.set_title(f"Breakpoints (median {np.median(bp):.2f} min)")
    panel(ax, "b")
    fig.savefig(OUT / "mfig_a44.pdf"); plt.close(fig)
    print("wrote mfig_a44.pdf")


def fig_a40():
    fb, ff = REPO / "results_sim" / "a40" / "boundaries.csv", REPO / "results_sim" / "a40" / "summary_finite.csv"
    if not (fb.exists() and ff.exists()):
        print("skip a40"); return
    b = pd.read_csv(fb)
    f = pd.read_csv(ff)
    fig, axs = plt.subplots(1, 2, figsize=(6.8, 2.5), constrained_layout=True)
    ax = axs[0]
    floor = -4.3
    for meth, ls, lab in (("resid", "-", "residualised on proxy"), ("cond", "--", "conditional (input only)")):
        for cont, col in ((0.0, BLUE), (0.2, AQUA), (0.5, ORANGE)):
            g = b[(b.method == meth) & (b.contamination == cont)].sort_values("quality")
            if not len(g):
                continue
            y = g.boundary_log10.replace(-np.inf, floor).clip(lower=floor)
            ax.plot(g.quality, y, ls=ls, color=col, marker="o", ms=3,
                    label=f"{lab}, contamination {cont}" if meth == "resid" or cont == 0.0 else None)
    v = b[(b.method == "rrr")].boundary_log10.iloc[0]
    ax.axhline(v, color=GREY, lw=0.7, ls=":")
    ax.text(0.62, v + 0.12, "unadjusted RRR", fontsize=6, color=GREY)
    ax.axhline(floor, color=DARK, lw=0.5)
    ax.text(0.45, floor + 0.12, "recovered at every ratio (grid floor)", fontsize=5.5, color=DARK)
    ax.set_xlabel("proxy quality: corr(proxy, nuisance)")
    ax.set_ylabel("boundary, log10 variance ratio")
    ax.set_title("Population boundary with a nuisance proxy")
    ax.legend(fontsize=5.3, loc="lower left", bbox_to_anchor=(0.0, 0.08))
    panel(ax, "a")
    ax = axs[1]
    series = [("rrr", None, "RRR", GREY), ("innov", None, "innovations", AQUA), ("diff", None, "differences", ORANGE),
              ("mt_g1.0", 0.1, "RRR + labels (10%)", BLUE), ("oracle_labelled_ridge", 0.1, "labels only (10%)", DARK)]
    ratios = [0.01, 0.1, 1.0]
    for j, (m, lf, lab, col) in enumerate(series):
        g = f[(f.method == m)]
        if lf is not None:
            g = g[np.isclose(g.label_frac.astype(float), lf)]
        g = g.set_index("ratio").reindex(ratios)
        x = np.arange(3) + (j - 2) * 0.13
        ax.errorbar(x, g.rec_z_median, yerr=[g.rec_z_median - g.rec_z_q10, g.rec_z_q90 - g.rec_z_median],
                    fmt="o", color=col, ms=3.5, lw=1, capsize=0, label=lab)
    ax.set_xticks(range(3)); ax.set_xticklabels([str(r) for r in ratios])
    ax.set_xlabel("variance ratio (relevant / nuisance)")
    ax.set_ylabel("normalised recovery (median, 10-90%)")
    ax.set_ylim(-0.03, 1.05)
    ax.set_title("Finite samples, N = 20,000, 20 seeds")
    ax.legend(fontsize=5.5, loc="upper left")
    panel(ax, "b")
    fig.savefig(OUT / "mfig_a40.pdf"); plt.close(fig)
    print("wrote mfig_a40.pdf")


def fig_a36():
    f = REPO / "results_sim" / "a36" / "cells.csv.gz"
    if not f.exists():
        print("skip a36"); return
    d = pd.read_csv(f)
    fig, axs = plt.subplots(1, 2, figsize=(6.8, 2.5), constrained_layout=True)
    ax = axs[0]
    ref = d[(d.design == "nd1_c0") & (d.k == 1) & (d.p == 20) & (d.noise == 1) & (d.lam_frac == 0.01)]
    top = 4.6
    for tz, col in ((5, AQUA), (20, BLUE), (320, ORANGE)):
        for meth, ls in (("rrr", "-"), ("cca", ":")):
            g = ref[(ref.method == meth) & (ref.tau_z == tz)].sort_values("h")
            y = g.exact_log10_boundary.replace(np.inf, top).clip(upper=top)
            ax.plot(g.h, y, ls=ls, color=col, marker="o", ms=2.5,
                    label=f"{meth.upper()}, $\\tau_z$ {tz}")
    ax.axhline(top, color=DARK, lw=0.5)
    ax.text(1.05, top - 0.35, "never recovered", fontsize=6)
    ax.axhline(0, color=GREY, lw=0.6, ls="--")
    ax.set_xscale("log", base=2)
    ax.set_xlabel("horizon $h$ (steps)"); ax.set_ylabel("exact boundary, log10 variance ratio")
    ax.set_title("Population phase boundary (exact)")
    ax.legend(ncol=2, fontsize=5.5, loc="center left")
    panel(ax, "a")
    ax = axs[1]
    nt = d[(~d.trivial_k_ge_K) & np.isfinite(d.exact_log10_boundary) & np.isfinite(d.rule_log10_boundary)
           & (d.method == "rrr")]
    orth = nt.design.isin(["nd1_c0", "nd3_orth"])
    bins = np.linspace(-1.2, 0.6, 37)
    ax.hist(nt[~orth].diff_exact_minus_rule.clip(-1.2, 0.6), bins=bins, color=BLUE, alpha=0.8,
            label=f"non-orthogonal loadings (n={int((~orth).sum())})")
    ax.hist(nt[orth].diff_exact_minus_rule.clip(-1.2, 0.6), bins=bins, color=ORANGE, alpha=0.8,
            label=f"orthogonal (n={int(orth.sum())}; all 0)")
    ax.set_yscale("log")
    ax.set_xlabel("exact minus rule boundary (log10 units)"); ax.set_ylabel("cells (RRR)")
    ax.set_title("Rule vs exact solution")
    ax.legend(fontsize=6, loc="upper left")
    panel(ax, "b")
    fig.savefig(OUT / "mfig_a36.pdf"); plt.close(fig)
    print("wrote mfig_a36.pdf")


def fig_a37():
    f = REPO / "results_sim" / "a37" / "summary.csv"
    if not f.exists():
        print("skip a37"); return
    s = pd.read_csv(f)
    base = (s.lam_frac == 0.001) & (s.p == 60) & (s.tau_z == 20)   # the base configuration only (not the sweeps)
    b = s[(s.kind == "base") & (s.centering == "pooled") & (s.m == 1) & base]
    fig, axs = plt.subplots(1, 2, figsize=(6.8, 2.5), constrained_layout=True)
    ax = axs[0]
    cases = [("c1", "ratio 0.01, rank 2 (optimum recovers)", BLUE, "-"),
             ("c3r2", "ratio 0.05, rank 2 (optimum recovers)", AQUA, "-"),
             ("c3r1", "ratio 0.05, rank 1 (optimum ignores)", AQUA, ":"),
             ("c4", "ratio 0.67, rank 1 (just below boundary)", ORANGE, "-"),
             ("c2", "ratio 0.1, rank 1 (optimum ignores)", GREY, ":")]
    for c, lab, col, ls in cases:
        g = b[b.case == c].sort_values("N")
        ax.plot(g.N, g.pop_rec_z_median, ls=ls, color=col, marker="o", ms=2.5, label=lab)
        ax.fill_between(g.N, g.pop_rec_z_q25, g.pop_rec_z_q75, color=col, alpha=0.15, lw=0)
    ax.set_xscale("log"); ax.set_ylim(-0.02, 1.02)
    ax.set_xlabel("samples $N$ (one trajectory)"); ax.set_ylabel("recovery of learned encoder")
    ax.set_title("Learning curves (A37)")
    ax.legend(fontsize=5.3, loc="upper left")
    panel(ax, "a")
    ax = axs[1]
    c4 = s[(s.case == "c4") & (s.kind == "base") & base]
    for (cen, m), col, ls in (((("pooled", 1)), DARK, "-"), (("pooled", 64), GREY, "-"),
                              (("per_traj", 4), BLUE, "--"), (("per_traj", 64), ORANGE, "--")):
        g = c4[(c4.centering == cen) & (c4.m == m)].sort_values("N")
        if len(g):
            ax.plot(g.N, g.pop_rec_z_median, ls=ls, color=col, marker="o", ms=2.5,
                    label=f"{m} trajector{'y' if m == 1 else 'ies'}, {'joint' if cen == 'pooled' else 'per-trajectory'} centring")
    ax.set_xscale("log"); ax.set_ylim(-0.02, 1.02)
    ax.set_xlabel("total samples $N$"); ax.set_ylabel("recovery of learned encoder")
    ax.set_title("Just below the boundary: centring")
    ax.legend(fontsize=5.3, loc="center right", bbox_to_anchor=(1.0, 0.45))
    panel(ax, "b")
    fig.savefig(OUT / "mfig_a37.pdf"); plt.close(fig)
    print("wrote mfig_a37.pdf")


def fig_a41():
    f = REPO / "results_sim" / "a41" / "plant_summary.csv"
    if not f.exists():
        print("skip a41"); return
    s = pd.read_csv(f)
    s = s[s.share > 0]
    x = s.share * 100
    fig, axs = plt.subplots(1, 2, figsize=(6.8, 2.4), constrained_layout=True)
    series = [("rrr_30s", "30 s RRR subspace", BLUE, "-"), ("rrr_0.5s", "0.5 s RRR subspace", AQUA, "-"),
              ("pca", "PCA", GREY, "-"), ("oracle_dir", "planted direction (privileged)", ORANGE, "--")]
    for ax, col_suffix, ylab, title, letter in (
            (axs[0], "share_units_majority", "fraction of 16 sessions detected", "Detection of a planted prior", "a"),
            (axs[1], "median_angle", "median angle to planted loading (deg)", "Angle between loading and subspace", "b")):
        for key, lab, col, ls in series:
            if key == "oracle_dir" and col_suffix == "median_angle":
                continue
            ax.plot(x, s[f"{key}_{col_suffix}"], ls=ls, color=col, marker="o", ms=3, label=lab)
        # recorded prior: 0.19% in budget-V units, about 1.5 x planted share, so about 0.13% on the planted-share axis
        ax.axvspan(0.12, 0.14, color=DARK, alpha=0.25, lw=0)
        ax.set_xscale("log")
        ax.set_xlabel("planted share of variance (%)"); ax.set_ylabel(ylab)
        ax.set_title(title)
        panel(ax, letter)
    axs[0].text(0.15, 0.45, "recorded prior\n(planted-share\nequivalent)", fontsize=5.5)
    axs[0].legend(fontsize=5.8, loc="center right")
    fig.savefig(OUT / "mfig_a41.pdf"); plt.close(fig)
    print("wrote mfig_a41.pdf")


ALL = ["theory", "budget", "history", "spont", "a35", "a36", "a37", "a40", "a41", "a44"]

if __name__ == "__main__":
    import sys
    for name in (sys.argv[1:] or ALL):
        globals()["fig_" + name]()
