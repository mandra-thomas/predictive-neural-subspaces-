"""Figures for the course report (course_report/figures/), built only from saved result files.

No model is refitted and no analysis is rerun: every panel re-plots saved CSV/JSON/parquet outputs, with at most
small summaries (medians, bootstrap intervals over mice or sequences, interpolation) computed here. Run:

    /opt/miniconda3/envs/pns/bin/python course_report/scripts/make_figures.py            # all figures
    /opt/miniconda3/envs/pns/bin/python course_report/scripts/make_figures.py fig2 figS1 # some figures

Each figure is written as a vector PDF plus a 200 dpi PNG preview. Every number the captions need is printed to
stdout and recorded in course_report/figures/MANIFEST.md (written by hand from that output).

Style: 5.5 in full width; 7-7.5 pt text; 9 pt bold panel letters. Fixed colour meaning in every figure:
30 s RRR subspace blue, 0.5 s RRR subspace teal, PCA dark grey, privileged reference (planted direction, full
population, population optimum) orange dashed, individual mice or sessions light grey, nulls and chance black dotted.
The only extra hue (purple) marks CCA or overlapping loadings in the simulation figures. The palette was checked with
the dataviz validator's checks (all pairs, light mode); PCA grey was darkened from #7f7f7f to #5c5c5c because the
lighter grey was indistinguishable from the teal under deuteranopia.
"""
from __future__ import annotations

import glob
import json
import os
import sys
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_v] = "1"

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle  # noqa: E402
from matplotlib.transforms import blended_transform_factory  # noqa: E402

ROOT = Path("/Users/gunnarmisha/Documents/school-ms/fall-2026/predictive-neural-subspaces")
OUT = ROOT / "course_report" / "figures"
OUT.mkdir(parents=True, exist_ok=True)

# ----------------------------------------------------------------------------------------------- style
BLUE, TEAL, PCA_GREY, ORANGE, PURPLE = "#2a6fdb", "#1b9e77", "#5c5c5c", "#e66101", "#7b3294"
INK, INK2, MOUSE, BAND = "#222222", "#555555", "#c8c8c8", "#ececec"
FULL_W, HALF_W = 5.5, 2.7
RNG_SEED = 0

plt.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
    "font.size": 7.5, "axes.titlesize": 7.5, "axes.titleweight": "normal", "axes.labelsize": 7.5,
    "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 7, "legend.frameon": False,
    "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.6, "axes.edgecolor": "#444444",
    "axes.labelcolor": INK, "axes.titlecolor": INK, "xtick.color": "#444444", "ytick.color": "#444444",
    "xtick.major.width": 0.6, "ytick.major.width": 0.6, "xtick.major.size": 2.5, "ytick.major.size": 2.5,
    "lines.linewidth": 1.2, "lines.markersize": 3.5, "pdf.fonttype": 42, "ps.fonttype": 42,
    "axes.titlepad": 3.0, "axes.labelpad": 2.0, "legend.handlelength": 1.6, "legend.borderaxespad": 0.2,
    "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
    "mathtext.default": "regular",
})

LOG: dict[str, list[str]] = {}


def note(fig: str, msg: str) -> None:
    """Record a number shown in a figure (printed; copied into MANIFEST.md)."""
    LOG.setdefault(fig, []).append(msg)
    print(f"  [{fig}] {msg}")


def boot_ci(x, stat=np.mean, n=10000, seed=RNG_SEED):
    """Percentile bootstrap 95% interval of `stat` over the units in x (mice, sequences or sessions)."""
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    rng = np.random.default_rng(seed)
    b = stat(rng.choice(x, size=(n, len(x)), replace=True), axis=1)
    return np.quantile(b, [0.025, 0.975])


def finish(fig, name: str, letters: list[tuple]) -> None:
    """Freeze the layout, add bold panel letters at the top-left of each axes' tight box, save PDF + PNG."""
    fig.canvas.draw()
    fig.set_layout_engine("none")
    r = fig.canvas.get_renderer()
    inv = fig.transFigure.inverted()
    for item in letters:
        ax, letter = item[0], item[1]
        dx = item[2] if len(item) > 2 else 0.0
        bb = ax.get_tightbbox(r).transformed(inv)
        top = max(bb.y1, ax.get_position().y1)
        fig.text(bb.x0 + dx, top, letter, fontsize=9, fontweight="bold", ha="left", va="top", color=INK)
    fig.savefig(OUT / f"{name}.pdf")
    fig.savefig(OUT / f"{name}.png", dpi=200)
    plt.close(fig)
    print(f"wrote {name}.pdf / .png")


def mn(t: str) -> str:
    """Typographic minus signs in figure text."""
    return t.replace("-", "\u2212")


def null_line(ax, y=0.0, zorder=1, **kw):
    ax.axhline(y, color="black", lw=0.8, ls=(0, (1, 1.5)), zorder=zorder, **kw)


# =============================================================================================== FIG 0 (concept)
def fig0():
    """Conceptual summary: three problems between a predictive subspace and a cognitive interpretation. Numbers are
    read from saved results (scripts/91, 92); no fitting."""
    print("fig0_concept")
    rs = json.load(open(ROOT / "results" / "restructure_2026-12-07" / "summary.json"))
    ed = json.load(open(ROOT / "results" / "design_review_2026-12-07" / "summary.json"))["ed50"]
    cv = rs["calib"]["cv"]
    e30, e05, epc = (100 * ed[k]["ed50_share"] for k in ("rrr_30s_exceeds", "rrr_0.5s_exceeds", "pca_exceeds"))
    lo, hi = (100 * x for x in cv["boot95_eq"])
    boxes = [
        ("Representation selection", "Does the population objective keep the variable at rank $d$?",
         "Ranking rule and exact simulations: variance, persistence, reliability and rank decide; overlapping, "
         "correlated or rotating latents move recovery either way.",
         "Illustrated analytically; not established for the recordings."),
        ("Statistical recovery", "Can the subspace and decoder be estimated from finite, noisy data?",
         "Simulations: a latent the population objective keeps can be missed by estimates even at 200,000 samples.",
         "Illustrated in simulation; not established for the recordings."),
        ("Computational identifiability", "Does a prior-like signal imply adaptive inference?",
         "Prior about 90% a linear function of past stimuli; stimulus memory reproduces much of its signature "
         "(simulation, redesigned test's gate, supervised PSID).",
         "Shown for this task and analyses; varying block statistics is one direct test."),
    ]
    fig = plt.figure(figsize=(FULL_W, 2.35))
    gs = fig.add_gridspec(2, 3, height_ratios=[1, 0.27], hspace=0.12, wspace=0.08, left=0.01, right=0.99,
                          top=0.98, bottom=0.12)
    edge = "#555555"
    for k, (title, q, ev, st) in enumerate(boxes):
        ax = fig.add_subplot(gs[0, k])
        ax.axis("off")
        ax.add_patch(plt.Rectangle((0, 0), 1, 1, transform=ax.transAxes, fill=False, ec=edge, lw=1.0))
        ax.text(0.04, 0.95, title, transform=ax.transAxes, fontsize=8, fontweight="bold", color=INK, va="top")
        t1 = ax.text(0.04, 0.80, q, transform=ax.transAxes, fontsize=6.8, style="italic", color=INK, va="top", wrap=True)
        t2 = ax.text(0.04, 0.56, ev, transform=ax.transAxes, fontsize=6.5, color=INK, va="top", wrap=True)
        t3 = ax.text(0.04, 0.20, st, transform=ax.transAxes, fontsize=6.5, color="#444444", style="italic", va="top",
                     wrap=True)
        for t in (t1, t2, t3):
            t._get_wrap_line_width = (lambda a=ax: a.get_window_extent().width * 0.92)
    band = fig.add_subplot(gs[1, 0:2])
    band.axis("off")
    band.add_patch(plt.Rectangle((0, 0), 1, 1, transform=band.transAxes, fill=True, fc="#eeeeee", ec=edge, lw=1.0))
    band.text(0.02, 0.5, f"Injection-recovery measures both together: 50% detection at {e30:.2f}% (30 s), {e05:.2f}% "
                         f"(0.5 s), {epc:.2f}% (PCA); prior about {100 * cv['median_eq']:.2f}% ({lo:.2f}-{hi:.2f}%). "
                         "Where the signal is lost is not separated.",
              transform=band.transAxes, fontsize=6.5, color=INK, va="center", wrap=True)
    band.texts[0]._get_wrap_line_width = (lambda a=band: a.get_window_extent().width * 0.96)
    fig.text(0.5, 0.02, "activity  →  predictive subspace  →  decoded variable  →  computational interpretation",
             ha="center", fontsize=7, color=INK)
    fig.savefig(OUT / "fig0_concept.pdf")
    fig.savefig(OUT / "fig0_concept.png", dpi=200)
    plt.close(fig)
    print("wrote fig0_concept.pdf / .png")


# =============================================================================================== FIG 1
def _schematic(ax):
    ax.set_xlim(-4.0, 100)
    ax.set_ylim(0, 31)
    ax.axis("off")
    W = 23.0
    xs0 = [0.0, 25.4, 50.8, 76.2]
    titles = ["Task", r"MOs activity $x_t$", "Predictive RRR", r"Read-outs of $W^\top x_t$"]
    for x0, title in zip(xs0, titles):
        ax.add_patch(FancyBboxPatch((x0, 0.6), W, 29.8, boxstyle="round,pad=0,rounding_size=1.2",
                                    fc="white", ec="#9a9a9a", lw=0.7))
        ax.text(x0 + 1.2, 29.4, title, fontsize=7.5, fontweight="bold", va="top", ha="left", color=INK)
    for x0 in xs0[:3]:
        ax.add_patch(FancyArrowPatch((x0 + W + 0.1, 17.5), (x0 + 25.3, 17.5), arrowstyle="-|>", mutation_scale=7,
                                     lw=0.9, color=INK))
    ax.text(-4.0, 30.4, "a", fontsize=9, fontweight="bold", va="top", ha="left", color=INK)

    def body(x0, lines):
        ax.text(x0 + 1.2, 11.6, "\n".join(lines), fontsize=7, va="top", ha="left", color=INK, linespacing=1.3)

    # --- task: schematic stimulus sides, block shading and an illustrative prior (not data)
    ia = ax.inset_axes([1.4, 13.0, 20.2, 11.5], transform=ax.transData)
    rng = np.random.default_rng(3)
    blocks = [(0, 22, 1), (22, 52, -1), (52, 70, 1)]
    side = np.zeros(70)
    for a_, b_, s_ in blocks:
        ia.axvspan(a_, b_, color="#ececec" if s_ > 0 else "white", lw=0)
        side[a_:b_] = np.where(rng.random(b_ - a_) < 0.8, s_, -s_)
    k = np.arange(70)
    ia.scatter(k, side * 0.9, s=1.5, color=INK2, lw=0)
    prior = np.zeros(70)
    for i in range(1, 70):
        prior[i] = 0.82 * prior[i - 1] + 0.18 * side[i - 1] * 0.75
    ia.plot(k, prior, color=INK, lw=1.0)
    ia.set_xlim(0, 70)
    ia.set_ylim(-1.15, 1.15)
    ia.axis("off")
    body(0.0, ["80/20 stimulus blocks", "(20–100 trials)", r"$\rightarrow$ Bayes-optimal", r"block prior $\pi_t$"])

    # --- activity: schematic raster (random numbers, not data)
    ib = ax.inset_axes([26.8, 13.0, 20.2, 11.5], transform=ax.transData)
    ib.imshow(np.random.default_rng(1).gamma(1.2, 1.0, (12, 40)), aspect="auto", cmap="Greys", vmin=0, vmax=4,
              interpolation="nearest")
    ib.set_xticks([])
    ib.set_yticks([])
    for s_ in ib.spines.values():
        s_.set_visible(False)
    body(25.4, ["0.5 s bins,", "square-root counts,", "z-scored per unit;", "16 sessions, 13 mice"])

    # --- RRR: bottleneck from x_t to x_{t+Delta}
    cx = 50.8
    for xr in (cx + 2.0, cx + 16.5):
        ax.add_patch(Rectangle((xr, 13.0), 4.5, 9.0, fc="#dddddd", ec="none"))
    ax.add_patch(Rectangle((cx + 9.75, 15.4), 3.5, 4.2, fc="#8a8a8a", ec="none"))
    for y0, y1 in ((13.0, 15.4), (22.0, 19.6)):
        ax.plot([cx + 6.5, cx + 9.75], [y0, y1], color="#9a9a9a", lw=0.6)
        ax.plot([cx + 13.25, cx + 16.5], [y1, y0], color="#9a9a9a", lw=0.6)
    ax.text(cx + 4.25, 22.6, r"$x_t$", fontsize=7, ha="center", va="bottom")
    ax.text(cx + 18.75, 22.6, r"$x_{t+\Delta}$", fontsize=7, ha="center", va="bottom")
    ax.text(cx + 11.5, 20.2, r"$W$", fontsize=7, ha="center", va="bottom", color=INK)
    body(cx, [r"rank-5 encoder $W$", r"predicts $x_{t+\Delta}$ from $x_t$", r"$\Delta$ = 0.5, 2, 8, 30 s"])

    # --- read-outs
    x0 = 76.2
    items = [r"block prior ($R^2$)", "current side (AUC)", r"elapsed time ($R^2$)"]
    for i, a_ in enumerate(items):
        ax.text(x0 + 1.2, 24.6 - 4.2 * i, a_, fontsize=7, va="top", ha="left", color=INK)
    body(x0, ["linear decoders;", "prior and side scores", "vs pseudo-sessions"])


def fig1():
    print("fig1_design")
    a17 = ROOT / "results" / "a17"
    ts = pd.read_csv(a17 / "timescales.csv")
    bl = pd.read_csv(a17 / "blocks.csv")
    ac = pd.read_csv(a17 / "prior_acf.csv")
    tj = json.load(open(a17 / "timescales.json"))

    fig = plt.figure(figsize=(FULL_W, 3.45), layout="constrained")
    gs = fig.add_gridspec(2, 2, height_ratios=[1.3, 1.0], width_ratios=[1.35, 1.0])
    ax_a = fig.add_subplot(gs[0, :])
    _schematic(ax_a)

    # (b) timescales on one log clock
    ax = fig.add_subplot(gs[1, 0])
    rng = np.random.default_rng(0)
    rows = [("stimulus interval", ts.stim_interval_s.to_numpy(), "s"),
            ("prior timescale", ts.tau_pi_s.to_numpy(), "s"),
            ("block duration", bl.minutes.dropna().to_numpy() * 60, "min"),
            ("session", ts.duration_min.to_numpy() * 60, "min")]
    labels = ["stimulus interval", "horizons tested", "prior timescale", "block duration", "session"]
    ypos = {lab: len(labels) - 1 - i for i, lab in enumerate(labels)}
    for name, vals, unit in rows:
        y = ypos[name]
        ax.scatter(vals, y + rng.uniform(-0.16, 0.16, len(vals)), s=3, color=MOUSE, lw=0, zorder=2)
        med = float(np.median(vals))
        ax.plot([med, med], [y - 0.3, y + 0.3], color=INK, lw=1.4, zorder=3)
        txt = f"{med:.1f} s" if unit == "s" else f"{med / 60:.1f} min"
        ax.text(med, y + 0.33, txt, fontsize=7, ha="center", va="bottom", color=INK)
        note("fig1", f"b: {name} median {txt} (n = {len(vals)})")
    y = ypos["horizons tested"]
    hs = [0.5, 2, 8, 30]
    ax.plot([0.5, 30], [y, y], color=INK2, lw=0.8, zorder=2)
    for h, c in zip(hs, [TEAL, INK2, INK2, BLUE]):
        ax.plot(h, y, "o", ms=4, color=c, mec="white", mew=0.4, zorder=3)
    ax.text(42, y, "0.5, 2, 8, 30 s", fontsize=7, ha="left", va="center", color=INK)
    ax.set_xscale("log")
    ax.set_xlim(0.3, 9000)
    ax.set_xticks([1, 10, 60, 600, 3600], ["1 s", "10 s", "1 min", "10 min", "1 h"])
    ax.minorticks_off()
    ax.set_yticks(range(len(labels)), labels[::-1])
    ax.tick_params(axis="y", length=0)
    ax.set_ylim(-0.5, len(labels) - 0.2)
    ax.spines["left"].set_visible(False)
    ax.set_xlabel("time (log scale)")
    ax.set_title("Timescales on one clock", loc="left")
    ax_b = ax
    note("fig1", f"b: prior timescale = integrated autocorrelation time of the Bayes prior, median "
                 f"{tj['tau_pi_s_median']:.1f} s; session median {tj['duration_min_median']:.1f} min; "
                 f"block median {tj['block_min_median']:.2f} min ({tj['n_blocks']} blocks)")

    # (c) predictable share of the prior's variance
    ax = fig.add_subplot(gs[1, 1])
    piv = ac.pivot(index="lag_s", columns="eid", values="rho") ** 2
    lag = piv.index.to_numpy()
    med, q1, q3 = piv.median(1).to_numpy(), piv.quantile(0.25, 1).to_numpy(), piv.quantile(0.75, 1).to_numpy()
    for h, c in zip(hs, [TEAL, MOUSE, MOUSE, BLUE]):
        ax.axvline(h, color=c, lw=0.8, zorder=1)
    ax.fill_between(lag, q1, q3, color=MOUSE, alpha=0.6, lw=0, zorder=2)
    ax.plot(lag, med, color=INK, lw=1.3, zorder=3, label="block prior (median, IQR)")
    ax.axhline(1.0, color=INK, lw=1.0, ls=(0, (4, 2)), zorder=3)
    ax.text(0.6, 1.03, "session-long ramp", fontsize=7, color=INK, va="bottom",
            bbox=dict(fc="white", ec="none", pad=0.5), zorder=5)
    for t, dy in ((30, 6), (60, 6), (120, 6)):
        v = float(np.interp(t, lag, med))
        ax.plot(t, v, "o", color=INK, ms=3, zorder=4)
        ax.annotate(f"{v:.2f}", (t, v), xytext=(3, dy), textcoords="offset points", fontsize=7, color=INK)
        note("fig1", f"c: median over 16 sessions of rho^2 at {t} s = {v:.3f}")
    ax.text(0.6, 0.55, "block prior\n(median, IQR)", fontsize=7, color=INK, va="top",
            bbox=dict(fc="white", ec="none", pad=0.5), zorder=5)
    ax.set_xscale("log")
    ax.set_xlim(0.4, 1300)
    ax.set_ylim(0, 1.15)
    ax.set_xticks([1, 10, 60, 600], ["1 s", "10 s", "1 min", "10 min"])
    ax.minorticks_off()
    ax.set_xlabel(r"horizon $\Delta$ (log scale)")
    ax.set_ylabel(r"predictable share $\rho(\Delta)^2$")
    ax.set_title("How much is predictable $\\Delta$ ahead", loc="left")
    finish(fig, "fig1_design", [(ax_b, "b"), (ax, "c")])


# =============================================================================================== FIG 2
def _mouse_table(ss, var, sets):
    return ss[(ss.variable == var) & ss.feature_set.isin(sets)].groupby(["subject", "feature_set"]).value.mean() \
        .unstack()[sets]


def fig2():
    print("fig2_horizons")
    st = ROOT / "results" / "stats" / "d5"
    ss = pd.read_csv(st / "session_scores.csv")
    mx = pd.read_csv(st / "matrix.csv").set_index(["feature_set", "variable"])
    prim = pd.read_csv(st / "primary.csv")
    gs_ = pd.read_csv(st / "geometry_sessions.csv")
    frozen = json.load(open(ROOT / "data" / "meta" / "frozen.json"))
    subj = {s["eid"]: s["subject"] for s in frozen["sessions"]}
    meta = pd.DataFrame([{"eid": Path(f).name[:36], **json.load(open(f))}
                         for f in glob.glob(str(ROOT / "results" / "subspaces" / "*_d5.json"))])
    meta["subject"] = meta.eid.map(subj)
    chance = meta.groupby("subject").floor_mean_deg_mean.mean().mean()

    fig, axs = plt.subplots(2, 2, figsize=(FULL_W, 3.5), layout="constrained")
    axs = axs.ravel()
    # (a) geometry
    ax = axs[0]
    mm = gs_.groupby("subject")[["same_short", "cross", "same_long"]].mean()
    for _, r in mm.iterrows():
        ax.plot([0, 1, 2], r.values, color=MOUSE, lw=0.6, zorder=1)
    for i, (col, c) in enumerate((("same_short", TEAL), ("cross", INK), ("same_long", BLUE))):
        m = mm[col].mean()
        lo, hi = boot_ci(mm[col])
        ax.errorbar(i, m, yerr=[[m - lo], [hi - m]], fmt="o", color=c, ms=4, lw=1.2, capsize=0, zorder=3)
        note("fig2", f"a: {col} mean over 13 mice {m:.1f} deg [{lo:.1f}, {hi:.1f}] (bootstrap over mice)")
    null_line(ax, chance)
    ax.text(2.7, chance + 0.4, "chance", fontsize=7, ha="right", va="bottom", color=INK)
    p1 = prim[prim.test.str.startswith("P1")].iloc[0]
    ax.text(0.5, 82.5, f"+{p1.mean_diff_short:.1f}°", fontsize=7, ha="center", color=INK)
    ax.text(1.5, 82.5, f"+{p1.mean_diff_long:.1f}°", fontsize=7, ha="center", color=INK)
    ax.annotate("", (0.05, 81.5), (0.95, 81.5), arrowprops=dict(arrowstyle="-", lw=0.6, color=INK))
    ax.annotate("", (1.05, 81.5), (1.95, 81.5), arrowprops=dict(arrowstyle="-", lw=0.6, color=INK))
    note("fig2", f"a: chance (covariance-matched random subspaces) {chance:.1f} deg; P1 cross minus floors "
                 f"+{p1.mean_diff_short:.2f} (0.5 s) and +{p1.mean_diff_long:.2f} (30 s) deg, Holm p {p1.p_holm:.4f}")
    nboth = int(((gs_.groupby('subject')[['diff_short', 'diff_long']].mean()).min(1) > 0).sum())
    note("fig2", f"a: mice with cross above both floors {nboth}/13")
    ax.set_xticks([0, 1, 2], ["0.5 s vs 0.5 s\n(split halves)", "0.5 s vs 30 s", "30 s vs 30 s\n(split halves)"])
    ax.set_xlim(-0.4, 2.75)
    ax.set_ylim(25, 86)
    ax.set_ylabel("mean principal angle (°)")
    ax.set_title(f"Geometry · P1 Holm p = {p1.p_holm:.2g}", loc="left")

    sets = ["rrr_1", "rrr_4", "rrr_16", "rrr_60", "pca", "random"]
    xs = [0, 1, 2, 3, 4.5, 5.5]
    panels = [("prior", "Block prior", r"corrected $R^2$"), ("cur_side", "Current side", "AUC − pseudo median"),
              ("elapsed_time", "Elapsed time", r"$R^2$")]
    for ax, (var, title, ylab) in zip(axs[1:], panels):
        am = _mouse_table(ss, var, sets)
        for _, r in am.iterrows():
            ax.plot(xs[:4], r.values[:4], color=MOUSE, lw=0.6, zorder=1)
            ax.scatter(xs[4:], r.values[4:], color=MOUSE, s=3, zorder=1, lw=0)
        mean = np.array([mx.loc[(s, var), "mean"] for s in sets])
        lo = np.array([mx.loc[(s, var), "ci_lo"] for s in sets])
        hi = np.array([mx.loc[(s, var), "ci_hi"] for s in sets])
        ax.plot(xs[:4], mean[:4], color=INK, lw=1.0, zorder=2)
        styles = [("o", TEAL, TEAL), ("o", INK, INK), ("o", INK, INK), ("o", BLUE, BLUE), ("s", PCA_GREY, PCA_GREY),
                  ("D", INK, "white")]
        for x, m, l, h, (mk, ec, fc) in zip(xs, mean, lo, hi, styles):
            ax.errorbar(x, m, yerr=[[m - l], [h - m]], fmt=mk, color=ec, mfc=fc, mec=ec, ms=3.8 if mk != "D" else 3.3,
                        lw=1.2, capsize=0, zorder=3, mew=0.9)
        for s, m, l, h in zip(sets, mean, lo, hi):
            note("fig2", f"{var}: {s} mean over 13 mice {m:.3f} [{l:.3f}, {h:.3f}]")
        ax.set_xticks(xs, ["0.5", "2", "8", "30", "PCA", "random"])
        ax.set_xlim(-0.5, 6.0)
        ax.set_xlabel(r"RRR horizon $\Delta$ (s)", loc="left")
        ax.set_ylabel(ylab)
        ax.set_title(title, loc="left")
        if var in ("prior", "cur_side"):
            null_line(ax, 0.0)
        if var == "prior":
            a16 = pd.read_csv(ROOT / "results" / "a16" / "sessions_d5.csv")
            a16["subject"] = a16.eid.map(subj)
            full = float(a16.ridge_full_corr.median())
            ax.axhline(full, color=ORANGE, lw=1.0, ls=(0, (4, 2)), zorder=2)
            ax.text(5.95, full + 0.012, "full population (session median)", fontsize=7, color=INK, ha="right",
                    va="bottom")
            p2 = prim[prim.test.str.startswith("P2")].iloc[0]
            ax.set_title(f"Block prior · P2 Holm p = {p2.p_holm:.2f}", loc="left")
            ax.set_ylim(-0.5, 0.3)
            note("fig2", f"b: full population (same decoder, post hoc A19) session median {full:.3f} (drawn); mean "
                         f"over 13 mice {float(a16.groupby('subject').ridge_full_corr.mean().mean()):.3f}")
            note("fig2", f"b: P2 paired-null difference mean {p2['mean']:.3f}, median {p2['median']:.3f} "
                         f"[{p2.ci_lo:.3f}, {p2.ci_hi:.3f}], Holm p {p2.p_holm:.3f}; mice with 30 s > 0.5 s "
                         f"(difference of plotted means) {int(((am.rrr_60 - am.rrr_1) > 0).sum())}/13")
        if var == "cur_side":
            p3 = prim[prim.test.str.startswith("P3")].iloc[0]
            ax.set_title(f"Current side · P3 Holm p = {p3.p_holm:.2g}", loc="left")
            ax.set_ylim(-0.05, 0.45)
            note("fig2", f"c: P3 paired-null difference mean {p3['mean']:.3f} [{p3.ci_lo:.3f}, {p3.ci_hi:.3f}], "
                         f"Holm p {p3.p_holm:.4f}; mice with 0.5 s > 30 s (difference of plotted corrected AUCs) "
                         f"{int(((am.rrr_1 - am.rrr_60) > 0).sum())}/13 (registered paired-null statistic: 10/13)")
        if var == "elapsed_time":
            ax.set_ylim(0, 1.02)
    finish(fig, "fig2_horizons", [(axs[0], "a"), (axs[1], "b"), (axs[2], "c"), (axs[3], "d")])


# =============================================================================================== FIG 3
def _forest_rows():
    a23 = json.load(open(ROOT / "results_a23_pool" / "confirm.json"))["tests"]["J0"]
    a24 = json.load(open(ROOT / "results_a24" / "summary.json"))
    a26 = json.load(open(ROOT / "results_a26" / "summary.json"))["primary"]
    a30 = json.load(open(ROOT / "results_a30" / "nosq" / "summary.json"))["secondary"]  # all 456 pairs
    a31 = json.load(open(ROOT / "results_a31" / "summary.json"))

    def r(lab, d, ref=None, key="sequence_mean", ref_lab=None):
        return {"label": lab, "mean": d[key], "ci": d["sequence_ci"], "npos": d["n_sequences_positive"],
                "nseq": d["n_sequences"], "p": d.get("p_signflip", d.get("p")), "ref": ref, "ref_lab": ref_lab}

    a23d = {"sequence_mean": a23["sequence_mean_rank"], "sequence_ci": a23["sequence_ci"],
            "n_sequences_positive": a23["n_sequences_positive"], "n_sequences": a23["n_sequences"], "p": a23["p"]}
    rank_rows = [
        r("Own latent vs pseudo-sessions", a23d),
        r("+ wheel speed, previous RT", a24["control"]["J0_control"]["rank"]),
        r("+ video movement, pupil, licks (385 pairs)", a26["adj"]["rank_pseudo"],
          ref=a26["unadj"]["rank_pseudo"]["sequence_mean"]),
        r("+ pose, lagged movement (post hoc)", a30["full"]["rank_pseudo"],
          ref=a30["unadj"]["rank_pseudo"]["sequence_mean"]),
        r("Own vs other mice's choices", a24["swap"]["rank"]),
    ]
    cen_rows = [
        r("Many other mice, 20-min detrend", a31["p20"]["c_swap"]),
        r("same, no detrend", a31["p0"]["c_swap"]),
        r("same, + video movement covariates", a31["adj"]["c_swap"]),
    ]
    extra = {"a24_swap_median_donors": a24["swap"]["median_donors"],
             "a31_median_donors": a31["p20"]["donors_per_pair_median"],
             "a31_donor_range": a31["p20"]["donors_per_pair_range"],
             "a30_a26cov": a30["a26"]["rank_pseudo"]}
    return rank_rows, cen_rows, extra


def _forest(ax, rows, xlim, xlabel, sep_before=None, sep_text=None):
    n = len(rows)
    ys = []
    y = 0.0
    for i in range(n):
        if sep_before is not None and i == sep_before:
            y += 0.55
        ys.append(y)
        y += 1.0
    ys = -np.array(ys)
    trans = blended_transform_factory(ax.transAxes, ax.transData)
    for row, yy in zip(rows, ys):
        lo, hi = row["ci"]
        ax.plot([lo, hi], [yy, yy], color=INK, lw=1.2, zorder=3)
        ax.plot(row["mean"], yy, "o", color=INK, ms=4, zorder=4)
        if row["ref"] is not None:
            ax.plot(row["ref"], yy, "o", mfc="white", mec=INK2, ms=3.6, mew=0.8, zorder=4)
        ax.text(0.0, yy + 0.24, row["label"], transform=trans, fontsize=7, va="bottom", ha="left", color=INK,
                zorder=6, bbox=dict(fc="white", ec="none", pad=0.3))
        p = row["p"]
        ptxt = f"p = {p:.2g}" if p >= 0.01 else f"p = {p:.1g}"
        ax.text(1.03, yy, f"{row['npos']}/{row['nseq']}, {ptxt}", transform=trans, fontsize=7,
                va="center", ha="left", color=INK2, clip_on=False)
    if sep_before is not None:
        ysep = (ys[sep_before - 1] + ys[sep_before]) / 2 + 0.12
        ax.axhline(ysep, color="#bbbbbb", lw=0.6, zorder=1)
        if sep_text:
            pass
    ax.axvline(0, color="black", lw=0.8, ls=(0, (1, 1.5)), zorder=1)
    ax.set_xlim(*xlim)
    ax.set_ylim(ys.min() - (1.3 if sep_before is not None else 0.45), ys.max() + 0.85)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.set_xlabel(xlabel)
    return ys


def fig3():
    print("fig3_identifiability")
    fig = plt.figure(figsize=(FULL_W, 2.7), layout="constrained")
    gs = fig.add_gridspec(1, 3, width_ratios=[1.05, 1.0, 1.0])
    # (a) task-only identifiability
    ax_a = fig.add_subplot(gs[0, 0])
    d = pd.read_csv(ROOT / "results_task_kernel" / "identifiability.csv")
    for bname, g in d.groupby("blocks", sort=False):
        if bname.startswith("IBL"):
            continue
        ax_a.plot(g.gamma, 100 * (1 - g.resid_share), color=MOUSE, lw=0.8, zorder=1)
        ax_a.plot(g.gamma, 100 * g.best_corr ** 2, color=MOUSE, lw=0.8, ls=(0, (3, 1.5)), zorder=1)
    g = d[d.blocks.str.startswith("IBL")]
    ax_a.fill_between(g.gamma, 100 * (1 - g.resid_share_q75), 100 * (1 - g.resid_share_q25), color=INK, alpha=0.12,
                      lw=0, zorder=2)
    ax_a.plot(g.gamma, 100 * (1 - g.resid_share), color=INK, lw=1.3, marker="o", ms=3, zorder=3)
    ax_a.plot(g.gamma, 100 * g.best_corr ** 2, color=INK, lw=1.1, ls=(0, (3, 1.5)), marker="o", ms=3, mfc="white",
              zorder=3)
    ax_a.axvline(0.8, color="#999999", lw=0.6, zorder=0)
    ibl = g[np.isclose(g.gamma, 0.8)].iloc[0]
    ax_a.text(0.79, 62, f"IBL:\n{100 * ibl.best_corr ** 2:.0f}% (one)\n"
                           f"{100 * (1 - ibl.resid_share):.0f}% (seven)", fontsize=7, color=INK, va="bottom", ha="right")
    ax_a.legend(handles=[Line2D([], [], color=INK, marker="o", ms=3, label="seven memories (1–64 trials)"),
                         Line2D([], [], color=INK, ls=(0, (3, 1.5)), marker="o", ms=3, mfc="white",
                                label="best single memory"),
                         Line2D([], [], color=MOUSE, label="other block lengths")],
                loc="upper center", bbox_to_anchor=(0.5, -0.22), fontsize=7, handlelength=1.6, labelspacing=0.15,
                borderaxespad=0.0, frameon=False)
    ax_a.set_xlim(0.54, 0.92)
    ax_a.set_ylim(58, 104)
    ax_a.set_yticks([70, 80, 90, 100])
    ax_a.set_xlabel("P(stimulus on the block's side)")
    ax_a.set_ylabel("variance explained (%)")
    ax_a.set_title("Task only", loc="center")
    note("fig3", f"a: IBL task (gamma 0.8, blocks 20-100): best single memory tau = {ibl.best_tau} trials, r = "
                 f"{ibl.best_corr:.3f}, r^2 = {100 * ibl.best_corr ** 2:.1f}%; seven memories explain "
                 f"{100 * (1 - ibl.resid_share):.1f}% (IQR over 200 simulated sessions "
                 f"{100 * (1 - ibl.resid_share_q75):.1f}-{100 * (1 - ibl.resid_share_q25):.1f}%)")
    note("fig3", f"a: residual share across all 15 tasks {100 * d.resid_share.min():.1f}% to "
                 f"{100 * d.resid_share.max():.1f}%; best tau {d.best_tau.min()} to {d.best_tau.max()} trials")


    # (b) redesigned test's simulation gate: rate of a significantly rising "prior" slope (selected decoder D1,
    # CCA after nuisance removal), by simulated condition
    ax_b = fig.add_subplot(gs[0, 1])
    ga = json.load(open(ROOT / "results" / "final_checks_2026-12-07" / "summary.json"))["gate"]
    conds = [("nodrift", "prior, no drift", "#9a9a9a"), ("perunit_x1", "prior + per-unit drift", "#9a9a9a"),
             ("lowrank_x1", "prior + low-rank drift", "#9a9a9a"), ("null", "drift only", "#4d4d4d"),
             ("mem1_strong", "1-trial memory + drift", "#4d4d4d"), ("mem6", "6-trial memory + drift", "#4d4d4d")]
    for k, (cell, lab, c) in enumerate(conds):
        v = float(ga[cell]["alpha_0.05"])
        ax_b.barh(-k, v, color=c, height=0.62, zorder=2)
        ax_b.text(max(v, 0.06) + 0.03, -k, f"{v:.2f}", va="center", fontsize=7, color=INK)
        note("fig3", f"b: {lab}: rejection rate {v:.3f} at alpha 0.05 (CCA-nr, D1; 10,000 resamples, MC SE "
                     f"{ga[cell]['alpha_0.05_mc_se']:.3f}; scripts/94 gate)")
    ax_b.axvline(0.05, color="black", lw=0.7, ls=(0, (1, 1.5)), zorder=3)
    ax_b.set_yticks([-k for k in range(len(conds))], [c[1] for c in conds], fontsize=7)
    ax_b.set_xlim(0, 1.0)
    ax_b.set_xlabel("rate of a rising ``prior'' slope".replace("``", '"').replace("''", '"'))
    ax_b.set_title("Redesigned test, simulated", loc="right")

    # (c) supervised PSID on the recordings: per-mouse null percentile by target
    ax_c = fig.add_subplot(gs[0, 2])
    c = pd.read_csv(ROOT / "results_fu" / "psid2" / "cells.csv.gz")
    c = c[c.method == "sup_all"].copy()
    c["pct"] = 1 - c.p
    tg = [("prior", "block prior"), ("stim4", "4-trial memory"), ("prior_resid", "prior beyond\npast stimuli"),
          ("prev_side", "previous side")]
    rng = np.random.default_rng(3)
    for k, (t, lab) in enumerate(tg):
        m = c[c.target == t].groupby("subject").pct.mean()
        ax_c.scatter(m.values, -k + rng.uniform(-0.15, 0.15, len(m)), s=6, color=MOUSE, zorder=2, lw=0)
        ax_c.plot([m.median()] * 2, [-k - 0.3, -k + 0.3], color=INK, lw=1.6, zorder=3)
        note("fig3", f"c: {t}: median over 13 mice of mean session null percentile {m.median():.3f}")
    ax_c.axvline(0.5, color="black", lw=0.7, ls=(0, (1, 1.5)), zorder=1)
    ax_c.set_yticks([-k for k in range(len(tg))], [t[1] for t in tg], fontsize=7)
    ax_c.set_xlim(0, 1.02)
    ax_c.set_xlabel("null percentile")
    ax_c.set_title("Supervised PSID", loc="right")
    finish(fig, "fig3_identifiability", [(ax_a, "a"), (ax_b, "b"), (ax_c, "c")])


def figS5():
    print("figS5_history")
    fig = plt.figure(figsize=(FULL_W, 2.9), layout="constrained")
    gs = fig.add_gridspec(1, 2, width_ratios=[1.0, 1.42])

    # (b) forest
    rank_rows, cen_rows, extra = _forest_rows()
    sub = gs[0, 1].subgridspec(2, 1, height_ratios=[5.6 + 0.55, 3.0])
    ax_b = fig.add_subplot(sub[0])
    ys = _forest(ax_b, rank_rows, (-0.2, 0.2), "rank score, mean over 12 sequences",
                 sep_before=4)
    ax_b.set_title("History association and mouse specificity", loc="left")

    ax_b2 = fig.add_subplot(sub[1])
    _forest(ax_b2, cen_rows, (-0.12, 0.12), "centred swap score, mean over 12 sequences")
    for row in rank_rows + cen_rows:
        note("figS5", f"b: {row['label']}: {row['mean']:+.3f} [{row['ci'][0]:+.3f}, {row['ci'][1]:+.3f}], "
                     f"{row['npos']}/{row['nseq']} sequences positive, one-sided sign-flip p {row['p']:.4f}"
             + (f"; same-sample unadjusted {row['ref']:+.3f}" if row["ref"] is not None else ""))
    note("figS5", f"b: A24 swap median donors {extra['a24_swap_median_donors']}; A31 median donors "
                 f"{extra['a31_median_donors']} (range {extra['a31_donor_range']}); A30 all pairs with A26 "
                 f"covariates {extra['a30_a26cov']['sequence_mean']:+.3f} p {extra['a30_a26cov']['p_signflip']:.3f}")

    # (c) raw held-out gain
    ax_c = fig.add_subplot(gs[0, 0])
    fs = sorted(glob.glob(str(ROOT / "results_a23_pool" / "sessions" / "*_stats.parquet")))
    j = pd.concat([pd.read_parquet(f) for f in fs])
    j = j[j.stat == "J0"]
    lim = 0.4
    bins = np.linspace(-lim, lim, 33)
    real = j.real.clip(-lim + 1e-9, lim - 1e-9)
    nullm = j.null_median.clip(-lim + 1e-9, lim - 1e-9)
    ax_c.hist(real, bins=bins, color=INK, alpha=0.55, lw=0, label="choice-selected latent", zorder=2)
    ax_c.hist(nullm, bins=bins, histtype="step", color="black", lw=0.9, ls=(0, (1, 1.2)),
              label="pseudo-session latents (median)", zorder=3)
    ax_c.axvline(0, color=INK2, lw=0.7, zorder=1, ymax=0.72)
    med = float(j.real.median())
    ax_c.axvline(med, color=INK, lw=1.1, ls=(0, (3, 1.5)), zorder=4, ymax=0.72)
    frac = float((j.real > 0).mean())
    ax_c.text(0.98, 0.62, mn(f"{100 * frac:.0f}% of pairs > 0\nmedian {med:+.3f}\n(dashed line)"), transform=ax_c.transAxes,
              fontsize=7, ha="right", va="top", color=INK)
    ax_c.legend(loc="upper left", fontsize=7, handlelength=1.2, bbox_to_anchor=(0.0, 1.0), frameon=True,
                facecolor="white", edgecolor="none", framealpha=1.0)
    ax_c.set_xlim(-lim, lim)
    ax_c.set_ylim(0, ax_c.get_ylim()[1] * 1.45)
    ax_c.set_xlabel("held-out gain over no latent (nats/trial)")
    ax_c.set_ylabel("session–region pairs")
    ax_c.set_title("Raw predictive improvement", loc="left")
    n_out = int(((j.real.abs() > lim) | (j.null_median.abs() > lim)).sum())
    note("figS5", f"a: n = {len(j)} pairs (74 mice); real gain > 0 in {100 * frac:.1f}%; median {med:+.4f} nats/trial; "
                 f"pseudo-session median gain: median over pairs {j.null_median.median():+.4f}; real above its "
                 f"pseudo median in {100 * (j.real > j.null_median).mean():.1f}% of pairs; {n_out} pairs with a "
                 f"value beyond +-{lim} are drawn in the edge bins")
    finish(fig, "figS5_history", [(ax_c, "a"), (ax_b, "b")])


# =============================================================================================== FIG 4
def _a41_band(s):
    """Planted-share equivalent of the recorded prior's 0.19-0.21% (budget-V units), log-log interpolation of the
    median budget-V share of the plants against their planted share."""
    g = s[s.share > 0]
    xv, yv = np.log(g.share.to_numpy()), np.log(np.clip(g.median_V_planted_share.to_numpy(), 1e-9, None))
    return [float(np.exp(np.interp(np.log(v), yv, xv))) for v in (0.0019, 0.0021)]


def _entry_panel(ax, entries, title):
    """One row per session: observed entry rank and the two predicted entry ranks; 'none' = never up to rank 20."""
    NONE = 24.0
    pos = lambda v: NONE if v >= 21 else v  # noqa: E731
    e = pd.DataFrame(entries)
    e["obs"] = e.d_obs.map(pos)
    e["reg"] = e.d_star_registered.map(pos)
    e["cor"] = e.d_star.map(pos)
    e = e.assign(reg_x=np.where(e.reg == NONE, NONE - 0.9, e.reg), cor_x=np.where(e.cor == NONE, NONE + 0.9, e.cor))
    e = e.sort_values(["obs", "reg", "cor"], ascending=[False, False, False]).reset_index(drop=True)
    ax.axvspan(22.4, 25.6, color=BAND, lw=0, zorder=0)
    for i, r in e.iterrows():
        ax.plot([min(r.obs, r.reg, r.cor), max(r.obs, r.reg, r.cor)], [i, i], color=MOUSE, lw=0.6, zorder=1)
        ax.plot(r.obs, i, "D", color=INK, ms=3.2, zorder=4)
        ax.plot(r.reg_x, i + 0.22, "o", color=BLUE, ms=3.4, mec="white", mew=0.3, zorder=3)
        ax.plot(r.cor_x, i - 0.22, "^", mfc="white", mec=BLUE, ms=3.6, mew=0.8, zorder=3)
    ax.set_xlim(0, 26)
    ax.set_ylim(-0.8, len(e) - 0.2)
    ax.set_xticks([1, 5, 10, 15, 20, NONE], ["1", "5", "10", "15", "20", "none"])
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.set_xlabel("entry rank")
    ax.set_title(title, loc="left", x=0.07)
    return e


def fig4():
    print("fig4_sensitivity")
    s = pd.read_csv(ROOT / "results_sim" / "a41" / "plant_summary.csv")
    rs = json.load(open(ROOT / "results" / "restructure_2026-12-07" / "summary.json"))
    ed = json.load(open(ROOT / "results" / "design_review_2026-12-07" / "summary.json"))["ed50"]
    fig = plt.figure(figsize=(FULL_W, 2.6), layout="constrained")
    gs = fig.add_gridspec(2, 2, width_ratios=[1, 1.15], height_ratios=[1, 0.2])
    ax = fig.add_subplot(gs[0, 0])
    leg_a = fig.add_subplot(gs[1, 0])
    leg_a.axis("off")
    X0 = 0.025  # position (in %) at which share 0 is drawn, left of an axis break
    series = [("rrr_30s", "30 s RRR", BLUE, "-", "o"), ("rrr_0.5s", "0.5 s RRR", TEAL, "-", "^"),
              ("pca", "PCA", PCA_GREY, "-", "s"), ("oracle_dir", "planted direction", ORANGE, (0, (4, 2)), "D")]
    pos = s[s.share > 0]
    zero = s[s.share == 0].iloc[0]
    cv = rs["calib"]["cv"]
    lo, hi = cv["boot95_eq"]
    ax.axvspan(100 * lo, 100 * hi, color="#bdbdbd", alpha=0.6, lw=0, zorder=0)
    ax.axvline(100 * cv["median_eq"], color="#777777", lw=0.8, zorder=0)
    ax.text(100 * hi * 1.08, 0.97, "prior\n(estimate)", fontsize=7, color=INK, ha="left", va="top")
    note("fig4", f"a: grey band = cross-validated prior-associated variance, planted-share equivalent (per-session "
                 f"calibration), median {100 * cv['median_eq']:.3f}% [{100 * lo:.3f}, {100 * hi:.3f}] "
                 f"(scripts/92 calib)")
    for key, lab, c, ls, mk in series:
        y = pos[f"{key}_share_units_majority"].to_numpy()
        ax.plot(100 * pos.share, y, ls=ls, color=c, marker=mk, ms=3.3, lw=1.2, label=lab, zorder=3,
                mec="white" if mk != "D" else c, mew=0.4)
        ax.plot(X0, zero[f"{key}_share_units_majority"], marker=mk, color=c, ms=3.3, ls="none", zorder=3,
                mec="white", mew=0.4)
        for sh, v, va in zip(pos.share, y, pos[f"{key}_share_all"]):
            note("fig4", f"a: {lab} share {100 * sh:g}%: sessions detecting (>=2 of 3 plants) {v:.4f} "
                         f"({round(16 * v)}/16); fraction of all plants above null {va:.3f}")
        note("fig4", f"a: {lab} share 0: sessions {zero[f'{key}_share_units_majority']:.3f}; plants above null "
                     f"{zero[f'{key}_share_all']:.4f}")
    ax.set_xscale("log")
    ax.set_xlim(0.018, 14)
    ax.set_xticks([X0, 0.05, 0.1, 0.2, 0.5, 1, 2, 5, 10], ["0", ".05", "0.1", "0.2", "0.5", "1", "2", "5", "10"])
    ax.minorticks_off()
    ax.tick_params(axis="x", labelsize=7)
    for xb in (0.033, 0.036):
        ax.plot([xb, xb + 0.002], [-0.04, 0.0], transform=blended_transform_factory(ax.transData, ax.transAxes),
                color="#444444", lw=0.6, clip_on=False)
    ax.set_ylim(-0.03, 1.05)
    ax.set_xlabel("planted share of activity variance (%)")
    ax.set_ylabel("fraction of sessions detecting")
    ax.set_title("Injected prior-like signal", loc="left")
    h, l_ = ax.get_legend_handles_labels()
    leg_a.legend(h, l_, loc="upper left", fontsize=7, handlelength=1.8, ncol=2, labelspacing=0.2, columnspacing=0.8,
                 handletextpad=0.4, borderaxespad=0.0).set_in_layout(False)
    ax_a = ax

    # (b) summary on one planted-share axis
    axb = fig.add_subplot(gs[:, 1])
    XMIN = 0.006
    rows = [("prior, cross-validated", cv["median_eq"], cv["boot95_eq"], INK, "o"),
            ("prior, in-sample", rs["calib"]["ins"]["median_eq"], rs["calib"]["ins"]["boot95_eq"], "#888888", "o"),
            ("50%: planted direction", ed["oracle_dir_exceeds"]["ed50_share"], ed["oracle_dir_exceeds"]["boot95"],
             ORANGE, "D"),
            ("50%: 30 s RRR", ed["rrr_30s_exceeds"]["ed50_share"], ed["rrr_30s_exceeds"]["boot95"], BLUE, "o"),
            ("50%: 0.5 s RRR", ed["rrr_0.5s_exceeds"]["ed50_share"], ed["rrr_0.5s_exceeds"]["boot95"], TEAL, "^"),
            ("50%: PCA", ed["pca_exceeds"]["ed50_share"], ed["pca_exceeds"]["boot95"], PCA_GREY, "s")]
    labels = []
    for k, (lab, m, (l, u), c, mk) in enumerate(rows):
        yk = -k
        lpos = max(100 * l, XMIN)
        axb.plot([lpos, 100 * u], [yk, yk], color=c, lw=1.4, solid_capstyle="butt", zorder=2)
        if l <= 0:
            axb.annotate("", (XMIN, yk), (XMIN * 1.6, yk), arrowprops=dict(arrowstyle="->", lw=0.8, color=c))
        axb.plot(100 * m, yk, mk, color=c, ms=4, mec="white", mew=0.4, zorder=3)
        labels.append((yk, lab))
        note("fig4", f"b: {lab}: {100 * m:.3f}% [{100 * l:.3f}, {100 * u:.3f}]")
    yb = -len(rows) - 0.4
    bnd = rs["bound"]
    for sh in (0.0005, 0.001, 0.002, 0.005, 0.01, 0.02, 0.05, 0.1):
        r = bnd[str(sh)]["30s"]
        sig = r["p_mouse_less"] < 0.05
        axb.plot(100 * sh, yb, "o", ms=4.2, mfc=BLUE if sig else "white", mec=BLUE, mew=0.9, zorder=3)
        note("fig4", f"b: real 30 s score vs plants at {100 * sh:g}%: mouse median diff "
                     f"{r['mouse_median_obs_minus_planted']:.3f}, {r['mice_negative']}/13 below, p {r['p_mouse_less']:.4f}, "
                     f"sequences below {r['sequences_negative']}/5, sign-flip p {r['p_sequence_signflip_less']:.3f}")
    labels.append((yb, "real 30 s score below plants"))
    axb.set_xscale("log")
    axb.set_xlim(XMIN, 14)
    axb.set_xticks([0.01, 0.1, 1, 10], ["0.01", "0.1", "1", "10"])
    axb.set_yticks([y for y, _ in labels], [t for _, t in labels], fontsize=7)
    axb.set_ylim(yb - 0.7, 0.7)
    axb.spines["left"].set_visible(False)
    axb.tick_params(axis="y", length=0)
    axb.set_xlabel("planted share or prior equivalent (%)")
    axb.set_title("Prior signal against detection limits", loc="left")
    finish(fig, "fig4_sensitivity", [(ax_a, "a"), (axb, "b")])


def figS4():
    print("figS4_ranksweep")
    st = json.load(open(ROOT / "results" / "a29" / "stage2_corrected.json"))
    reg = json.load(open(ROOT / "results" / "a29" / "stage2.json"))
    fig = plt.figure(figsize=(FULL_W * 0.75, 2.3), layout="constrained")
    gs = fig.add_gridspec(2, 2, height_ratios=[1, 0.2])
    leg_b = fig.add_subplot(gs[1, :])
    leg_b.axis("off")
    axes_b = []
    for k, (tgt, title) in enumerate((("prior", "Block prior"), ("stim4", "Stimulus memory (4 trials)"))):
        axb = fig.add_subplot(gs[0, k])
        _entry_panel(axb, st[tgt]["entry_ranks"], title)
        if k == 0:
            axb.set_ylabel("16 sessions")
        e = pd.DataFrame(st[tgt]["entry_ranks"])
        nobs = int((e.d_obs < 21).sum())
        note("figS4", f"{tgt}: observed entries {nobs}/16 at ranks {sorted(e.d_obs[e.d_obs < 21].tolist())}; "
                      f"registered predicts entry in {int((e.d_star_registered < 21).sum())}/16, corrected in "
                      f"{int((e.d_star < 21).sum())}/16; Spearman registered {reg[tgt]['spearman']:.2f} "
                      f"{[round(v, 2) for v in reg[tgt]['spearman_ci']]}, corrected {st[tgt]['spearman']:.2f} "
                      f"{[round(v, 2) for v in st[tgt]['spearman_ci']]}")
        axes_b.append(axb)
    leg_b.legend(handles=[Line2D([], [], marker="D", color=INK, ls="none", ms=3.6, label="observed"),
                        Line2D([], [], marker="o", color=BLUE, ls="none", ms=3.6, label="predicted, pre-specified margin"),
                        Line2D([], [], marker="^", mfc="white", mec=BLUE, mew=0.8, ls="none", ms=3.8,
                               label="predicted, corrected margin (post hoc)")],
               loc="upper left", ncol=2, fontsize=7, handletextpad=0.3, labelspacing=0.2,
               borderaxespad=0.0).set_in_layout(False)
    finish(fig, "figS4_ranksweep", [(axes_b[0], "a"), (axes_b[1], "b")])


# =============================================================================================== FIG 5
def fig5():
    print("fig5_simulation")
    fig, axs = plt.subplots(1, 3, figsize=(FULL_W, 2.2), layout="constrained", gridspec_kw={"width_ratios": [1, 1.1, 1]})
    # (a) A36 rule vs exact, RRR
    d = pd.read_csv(ROOT / "results_sim" / "a36" / "cells.csv")
    nt = d[(~d.trivial_k_ge_K) & np.isfinite(d.exact_log10_boundary) & np.isfinite(d.rule_log10_boundary)
           & (d.method == "rrr")]
    orth = nt.design.isin(["nd1_c0", "nd3_orth"])
    ax = axs[0]
    o, n_ = nt[orth], nt[~orth]
    ax.axhline(0, color="#bbbbbb", lw=0.7, zorder=1)
    ax.scatter(n_.rule_log10_boundary, n_.diff_exact_minus_rule, s=2.5, color=PURPLE, alpha=0.35, lw=0, zorder=2,
               label=f"overlapping (n = {len(n_)})", rasterized=True)
    ax.scatter(o.rule_log10_boundary, o.diff_exact_minus_rule, s=2.5, color=INK, lw=0, zorder=3,
               label=f"orthogonal (n = {len(o)})", rasterized=True)
    ax.set_xlim(-0.7, 4.1)
    ax.set_ylim(-1.25, 0.5)
    ax.set_xlabel("rule boundary (log$_{10}$ variance ratio)")
    ax.set_ylabel("exact minus rule (log$_{10}$ units)")
    ax.set_title("Rule vs exact optimum", loc="left")
    ax.legend(loc="upper right", fontsize=7, markerscale=2.5, handletextpad=0.2, borderaxespad=0.1, ncol=1,
              labelspacing=0.15)
    dif = n_.diff_exact_minus_rule
    note("fig5", f"a: RRR non-trivial cells with finite boundaries: orthogonal {len(o)} (max |exact - rule| "
                 f"{o.diff_exact_minus_rule.abs().max():.2g}), overlapping {len(n_)}: exact below rule in "
                 f"{100 * (dif < 0).mean():.1f}% (below among |diff| > 0.01: "
                 f"{100 * (dif[dif.abs() > 0.01] < 0).mean():.1f}%), median diff {dif.median():+.3f}, "
                 f"min {dif.min():+.2f}, max {dif.max():+.2f} log10 units")
    for m in ("cca", "pca"):
        x = d[(~d.trivial_k_ge_K) & np.isfinite(d.exact_log10_boundary) & np.isfinite(d.rule_log10_boundary)
              & (d.method == m) & ~d.design.isin(["nd1_c0", "nd3_orth"])].diff_exact_minus_rule
        note("fig5", f"a (not plotted): {m.upper()} overlapping cells {len(x)}, exact below rule {100 * (x < 0).mean():.1f}%, "
                     f"max |diff| {x.abs().max():.2f}")
    s36 = json.load(open(ROOT / "results_sim" / "a36" / "summary.json"))
    note("fig5", f"a: A36 summary rrr_nonorth max_absdiff {s36['rrr_nonorth']['max_absdiff']:.3f}, cca_nonorth "
                 f"{s36['cca_nonorth']['max_absdiff']:.3f}; orth category agreement rrr "
                 f"{s36['rrr_orth']['category_agreement']}, cca {s36['cca_orth']['category_agreement']}")

    # (b) A37 learning curves
    ax = axs[1]
    s = pd.read_csv(ROOT / "results_sim" / "a37" / "summary.csv")
    base = (s.kind == "base") & (s.centering == "pooled") & (s.m == 1) & (s.lam_frac == 0.001) & (s.p == 60) \
        & (s.tau_z == 20)
    cases = [("c1", "case 1 (0.01, rank 2)", BLUE, "-", "o"),
             ("c3r2", "case 3 (0.05, rank 2)", BLUE, (0, (3, 1.5)), "s"),
             ("c2", "case 2 (0.1, rank 1)", PCA_GREY, (0, (1, 1)), "^")]
    ax.axhline(1.0, color=ORANGE, lw=1.0, ls=(0, (4, 2)), zorder=1)
    ax.text(250, 1.015, "population optimum, cases 1 and 3", fontsize=7, color=INK, va="bottom")
    ch = s[base & (s.case == "c1")].chance_q95_z.iloc[0]
    null_line(ax, ch)
    ax.text(2.0e5, ch + 0.015, "chance", fontsize=7, color=INK, ha="right", va="bottom")
    for c, lab, col, ls, mk in cases:
        g = s[base & (s.case == c)].sort_values("N")
        assert g.N.is_unique, c
        ax.fill_between(g.N, g.pop_rec_z_q25, g.pop_rec_z_q75, color=col, alpha=0.15, lw=0, zorder=2)
        ax.plot(g.N, g.pop_rec_z_median, ls=ls, color=col, marker=mk, ms=3, lw=1.2, label=lab, zorder=3,
                mfc=col if c == "c1" else "white", mec=col, mew=0.8)
        g2 = g.set_index("N")
        note("fig5", f"b: {c} ({lab}) median recovery: N=1000 {g2.loc[1000, 'pop_rec_z_median']:.3f}, N=20000 "
                     f"{g2.loc[20000, 'pop_rec_z_median']:.3f}, N=200000 {g2.loc[200000, 'pop_rec_z_median']:.3f} "
                     f"(IQR {g2.loc[200000, 'pop_rec_z_q25']:.3f}-{g2.loc[200000, 'pop_rec_z_q75']:.3f}); fraction "
                     f"recovered at 200000 {g2.loc[200000, 'frac_recovered']:.2f}; population optimum recovery "
                     f"{g.opt_rec_z.iloc[0]:.3g}; seeds {int(g.n_seeds.iloc[0])}")
    note("fig5", f"b: chance (95th percentile, rank 2) {ch:.3f}")
    ax.set_xscale("log")
    ax.set_ylim(-0.02, 1.12)
    ax.set_xlabel("samples N (one trajectory)")
    ax.set_ylabel("latent recovery")
    ax.set_title("Finite samples", loc="left")
    ax.legend(loc="upper center", fontsize=7, bbox_to_anchor=(0.5, -0.28), handlelength=1.6, labelspacing=0.2, frameon=False)

    # (c) A38 multi-horizon vs best single horizon at matched rank
    ax = axs[2]
    b = pd.read_csv(ROOT / "results_sim" / "a38" / "boundaries.csv")
    pop = pd.read_csv(ROOT / "results_sim" / "a38" / "population.csv")
    triv = pop.groupby(["nuis", "loadings", "tau_z", "k"]).trivial_k_ge_K.first()
    multis = [("multi_uniform_4", "uniform, 4 horizons", "o"), ("multi_uniform_log", "uniform, log-spaced", "s"),
              ("multi_invvar_4", "inverse-variance, 4", "^")]
    TOP = 2.9
    rows = []
    for key, g in b.groupby(["nuis", "loadings", "tau_z", "k"]):
        if triv.get(key, False):
            continue
        single = g[g.method.str.startswith("single_")].log10_boundary
        best = single.min()
        for m, _, _ in multis:
            v = g[g.method == m].log10_boundary
            if len(v):
                rows.append({"key": key, "method": m, "best": best, "multi": float(v.iloc[0])})
    r = pd.DataFrame(rows)
    rng = np.random.default_rng(5)
    ax.axhline(0, color="#bbbbbb", lw=0.7, zorder=1)
    for i, (m, lab, mk) in enumerate(multis):
        q = r[(r.method == m) & np.isfinite(r.best) & np.isfinite(r.multi)]
        ax.scatter(i + rng.uniform(-0.18, 0.18, len(q)), q.multi - q.best, s=9, marker=mk,
                   facecolor=BLUE if mk == "o" else "white", edgecolor=BLUE, lw=0.7, zorder=3)
    ax.set_xticks([0, 1, 2], ["uniform\n(4 h)", "uniform\n(log h)", "inverse\nvariance"])
    ax.set_xlim(-0.5, 2.5)
    ax.set_ylim(-0.1, 1.6)
    ax.set_xlabel("weighting of horizons")
    ax.set_ylabel("excess over best single horizon\n(log$_{10}$ variance ratio)")
    ax.set_title("Multi-horizon objectives", loc="left")
    fin = r[np.isfinite(r.best) & np.isfinite(r.multi)]
    note("fig5", f"c: {r.key.nunique()} non-trivial conditions x 3 multi-horizon objectives = {len(r)} points; finite "
                 f"pairs {len(fin)}: multi - best single min {(fin.multi - fin.best).min():+.3f}, median "
                 f"{(fin.multi - fin.best).median():+.3f}; multi never recovers while single does: "
                 f"{int((np.isinf(r.multi) & np.isfinite(r.best)).sum())}; single never recovers: "
                 f"{int(np.isinf(r.best).sum())}; multi below best single by > 0.01: "
                 f"{int(((fin.multi - fin.best) < -0.01).sum())}")
    finish(fig, "fig5_simulation", [(axs[0], "a"), (axs[1], "b"), (axs[2], "c")])


# =============================================================================================== FIG S1
def figS1():
    print("figS1_session_mode")
    w = pd.read_csv(ROOT / "results" / "a44" / "windows.csv")
    s44 = pd.read_csv(ROOT / "results" / "a44" / "sessions.csv")
    j44 = json.load(open(ROOT / "results" / "a44" / "summary.json"))
    s33 = pd.read_csv(ROOT / "results" / "a33" / "sessions.csv")
    j33 = json.load(open(ROOT / "results" / "a33" / "summary.json"))
    s32 = pd.read_csv(ROOT / "results" / "a32" / "sessions.csv")
    j32 = json.load(open(ROOT / "results" / "a32" / "summary.json"))

    fig = plt.figure(figsize=(FULL_W, 3.7), layout="constrained")
    gs = fig.add_gridspec(2, 3, width_ratios=[1.5, 1, 1], height_ratios=[1, 1])
    # (a) slow mode around the task end
    ax = fig.add_subplot(gs[0, :2])
    w = w[w.t_min_from_task_end >= -30].copy()
    ref = w[(w.phase == "task") & (w.t_min_from_task_end > -2)].groupby("eid").mode_sd.mean()
    w["y"] = w.mode_sd - w.eid.map(ref)
    ax.axvspan(0, 23.5, color=BAND, lw=0, zorder=0)
    for eid, g in w.groupby("eid"):
        for ph in ("task", "spont"):
            gg = g[g.phase == ph].sort_values("t_min_from_task_end")
            ax.plot(gg.t_min_from_task_end, gg.y, color=MOUSE, lw=0.5, zorder=1)
    w["tb"] = np.round(w.t_min_from_task_end)
    grp = w[w.phase.isin(["task", "spont"])].groupby(["phase", "tb"])
    med = grp.y.median().reset_index()
    med["n"] = grp.eid.nunique().values
    med = med[med.n >= 5]
    for ph, ls, lab in (("task", "-", "median, task"), ("spont", (0, (3, 1.5)), "median, after task")):
        m = med[med.phase == ph]
        ax.plot(m.tb, m.y, color=BLUE, lw=1.5, ls=ls, zorder=3, label=lab)
    ax.plot([], [], color=MOUSE, lw=0.8, label="sessions")
    bp = float(np.median(s44.breakpoint_min))
    ax.axvline(0, color=INK, lw=0.8, zorder=2)
    ax.axvline(bp, color=INK, lw=0.8, ls=(0, (3, 1.5)), zorder=2)
    ax.text(bp + 0.4, 1.35, mn(f"median\nbreakpoint\n{bp:.2f} min"), fontsize=7, ha="left", va="top", color=INK)
    ax.text(0.5, 1.35, "task end", fontsize=7, ha="left", va="top", color=INK)
    ax.text(11.5, -2.9, "spontaneous activity\n(after a gap)", fontsize=7, ha="center", va="bottom", color=INK)
    ax.legend(loc="upper left", fontsize=7, handlelength=2.2, labelspacing=0.2, borderaxespad=0.1)
    ax.set_xlim(-30, 23.5)
    ax.set_ylim(-3.0, 1.5)
    ax.set_xlabel("time from task end (min)")
    ax.set_ylabel("slow mode (task SD)")
    ax.set_title("Session-time mode around the end of the task", loc="left")
    ax_a = ax
    note("figS1", f"a: {w.eid.nunique()} sessions; per-session lines (light grey) offset so the last 2 min of task = 0; "
                  f"blue = median over sessions per 1-min bin")
    # (b) breakpoints
    ax = fig.add_subplot(gs[0, 2])
    bps = np.sort(s44.breakpoint_min.to_numpy())
    vals, counts = np.unique(bps, return_counts=True)
    for v, c in zip(vals, counts):
        ax.plot(np.full(c, v), np.arange(1, c + 1), "o", color=BLUE, ms=4, mec="white", mew=0.4)
    ax.axvspan(-2, 2, color=BAND, lw=0, zorder=0)
    ax.axvline(bp, color=INK, lw=0.8, ls=(0, (3, 1.5)))
    ax.axvline(-10, color="black", lw=0.8, ls=(0, (1, 1.5)))
    ax.text(-10.7, 4.6, "search\nlimit", fontsize=7, ha="right", va="top", color=INK)
    ax.text(bp + 0.3, 4.6, "median", fontsize=7, ha="left", va="top", color=INK)
    ax.text(0, 3.6, "±2 min", fontsize=7, ha="center", va="top", color=INK)
    ax.set_xlim(-15, 6)
    ax.set_ylim(0.3, 4.8)
    ax.set_yticks([1, 2, 3, 4])
    ax.set_xlabel("breakpoint (min)")
    ax.set_ylabel("sessions")
    ax.set_title("Hinge breakpoints", loc="left")
    ax_b = ax
    note("figS1", f"b: breakpoints {bps.tolist()}; median {bp:.2f} min (summary {j44['1_breakpoint']['median_breakpoint_min']}); "
                  f"within +-2 min of task end: {int((np.abs(bps) <= 2).sum())}/14 (abrupt sessions "
                  f"{j44['1_breakpoint']['abrupt_sessions']}); at search limit -10: {int((bps <= -10).sum())}; slope before "
                  f"{j44['1_breakpoint']['median_slope_before']:.4f}, after {j44['1_breakpoint']['median_slope_after']:.5f} SD/min; "
                  f"time term positive {j44['2_per_trial']['intercept_positive']}/14 (p {j44['2_per_trial']['p_intercept']:.1e}), "
                  f"trial term positive {j44['2_per_trial']['trial_coef_positive']}/14 (p {j44['2_per_trial']['p_trial']:.2f}); "
                  f"pseudo-boundaries: real below in {j44['4_pseudo_boundaries']['below_half']}/14, p "
                  f"{j44['4_pseudo_boundaries']['sign_test_p']:.4f}")
    # (c) A33 correlation between sortings
    ax = fig.add_subplot(gs[1, 0])
    c = s33.slow_mode_corr.dropna().sort_values().to_numpy()
    rng = np.random.default_rng(2)
    ax.scatter(c, rng.uniform(-0.15, 0.15, len(c)), s=12, color=BLUE, lw=0.4, edgecolor="white", zorder=3)
    mc = float(np.median(c))
    ax.plot([mc, mc], [-0.32, 0.32], color=INK, lw=1.4, zorder=4)
    ax.text(mc, 0.36, f"median {mc:.3f}", fontsize=7, ha="center", va="bottom", color=INK)
    ax.set_xlim(0.8, 1.0)
    ax.set_ylim(-0.5, 0.75)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.set_xlabel("correlation of slow-mode time courses")
    ax.set_title("Original vs 2024 sorting", loc="left")
    ax_c = ax
    note("figS1", f"c: {len(c)} sessions (1 without usable original-sorting units); median {mc:.4f} "
                  f"(summary {j33['median_slow_mode_corr']:.4f}); >= 0.9 in {int((c >= 0.9).sum())}/{len(c)}; min {c.min():.3f}")
    # (d) A32 slopes at rest vs whole-task slope
    ax = fig.add_subplot(gs[1, 1:])
    s32 = s32.sort_values("task_slope_whole").reset_index(drop=True)
    x = np.arange(len(s32))
    for i, r_ in s32.iterrows():
        ax.plot([i, i], [r_.task_slope_whole, r_.slope], color=MOUSE, lw=0.8, zorder=1)
    ax.plot(x, s32.task_slope_whole, "o", color=BLUE, ms=4, mec="white", mew=0.4, zorder=3, label="whole task")
    ax.plot(x, s32.slope, "o", mfc="white", mec=BLUE, ms=4, mew=0.9, zorder=3, label="spontaneous, after task")
    null_line(ax, 0.0)
    labs = list(s32.subject)
    dup = {m for m in labs if labs.count(m) > 1}
    seen = {}
    for i, m in enumerate(labs):
        if m in dup:
            seen[m] = seen.get(m, 0) + 1
            labs[i] = f"{m} ({seen[m]})"
    ax.set_xticks(x, labs, rotation=60, ha="right", fontsize=7)
    ax.set_xlim(-0.6, len(s32) - 0.4)
    ax.set_ylabel("slope (task SD/min)")
    ax.set_title("Slope during the task and at rest", loc="left")
    ax.legend(loc="lower left", fontsize=7, handletextpad=0.2, borderaxespad=0.1)
    ax_d = ax
    note("figS1", f"d: {len(s32)} sessions, {s32.subject.nunique()} mice; spontaneous slope positive in "
                  f"{int((s32.slope > 0).sum())}/{len(s32)} (summary {j32['positive']['slope']}), median "
                  f"{s32.slope.median():+.4f} (summary {j32['median']['slope']:+.4f}) vs whole-task median "
                  f"{s32.task_slope_whole.median():+.4f}; sign-test p {j32['sign_test_p']['slope']:.3f}")
    finish(fig, "figS1_session_mode", [(ax_a, "a"), (ax_b, "b"), (ax_c, "c"), (ax_d, "d")])


# =============================================================================================== FIG S2 (A21)
def _a21_corrected(sl: pd.DataFrame) -> pd.DataFrame:
    """Same computation as corrected_slopes() in scripts/35_confirm_A21.py: real slope minus the median of the
    pseudo-session slopes, per pair, target, metric and objective."""
    rows = []
    for key, g in sl.groupby(["key", "target", "metric"]):
        piv = g.pivot_table(index="pseudo_id", columns="objective", values="slope")
        out = {"key": key[0], "target": key[1], "metric": key[2]}
        for obj in piv.columns:
            v = piv[obj].to_numpy()
            out[obj] = v[0] - np.median(v[1:])
        rows.append(out)
    return pd.DataFrame(rows)


def figS2():
    print("figS2_a21_confirmatory")
    base = ROOT / "results_a21_pool"   # the CONFIRMATORY run (not results_a21_pool_fixed, the post hoc rerun)
    conf = json.load(open(base / "confirm.json"))
    sl = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(base / "sessions" / "*_slopes.parquet")))])
    info = sl.groupby("key")[["subject", "sequence_id"]].first()
    cs = _a21_corrected(sl).join(info, on="key")
    metric = conf["selected_metric"]
    spec = [("H1", "prior", metric, +1, "block prior", r"$R^2$ slope per horizon doubling"),
            ("H2", "side", "GAIN", -1, "current side", "AUC-gain slope per horizon doubling")]
    fig, axs = plt.subplots(1, 2, figsize=(FULL_W, 2.1), layout="constrained")
    for ax, (h, tgt, met, sign, title, ylab) in zip(axs, spec):
        dd = cs[(cs.target == tgt) & (cs.metric == met)].dropna(subset=["cca_nr"])
        mouse = dd.groupby("subject").cca_nr.mean().sort_values()
        ok = np.isclose(mouse.median(), conf[h]["mouse_median"], rtol=1e-6, atol=1e-12)
        note("figS2", f"{h}: recomputed mouse median {mouse.median():+.6f} vs confirm.json {conf[h]['mouse_median']:+.6f} "
                      f"-> {'reproduced' if ok else 'MISMATCH'}; n mice {len(mouse)}; predicted sign "
                      f"{int((sign * mouse > 0).sum())}/{len(mouse)} (json {conf[h]['n_predicted_sign']}); Holm p "
                      f"{conf[h]['p_holm']:.4f}; reading: {conf[h]['reading']}")
        if not ok:
            raise SystemExit(f"figS2: {h} does not reproduce confirm.json; not drawing")
        x = np.arange(len(mouse))
        m = float(mouse.median())
        lo, hi = boot_ci(mouse.values, stat=np.median)
        q = np.quantile(mouse.values, [0.04, 0.96])
        pad = 0.25 * (q[1] - q[0])
        ylo, yhi = q[0] - pad, q[1] + pad
        v = mouse.values
        inside = (v >= ylo) & (v <= yhi)
        ax.plot(x[inside], v[inside], "o", color="#9a9a9a", ms=2.6, mec="none", zorder=2)
        ax.plot(x[v > yhi], np.full((v > yhi).sum(), yhi), "^", color="#9a9a9a", ms=3.2, mec="none", zorder=2,
                clip_on=False)
        ax.plot(x[v < ylo], np.full((v < ylo).sum(), ylo), "v", color="#9a9a9a", ms=3.2, mec="none", zorder=2,
                clip_on=False)
        ax.axhspan(lo, hi, color=PURPLE, alpha=0.18, lw=0, zorder=1)
        ax.axhline(m, color=PURPLE, lw=1.3, zorder=3)
        null_line(ax, 0.0, zorder=4)
        ax.set_ylim(ylo, yhi)
        n_clip = int((~inside).sum())
        ax.text(0.03, 0.97, mn(f"median {m:+.4f} [{lo:+.4f}, {hi:+.4f}]\n{int((sign * mouse > 0).sum())}/74 mice in "
                            f"predicted direction\nHolm p = {conf[h]['p_holm']:.3f}"), transform=ax.transAxes,
                fontsize=7, va="top", ha="left", color=INK)
        ax.set_xticks([])
        ax.set_xlabel("mice (sorted)")
        ax.set_ylabel(ylab)
        ax.set_title(f"{h}: {title}, predicted {'rise' if sign > 0 else 'fall'}", loc="left")
        note("figS2", f"{h}: median over 74 mice {m:+.5f}, bootstrap 95% CI of the median [{lo:+.5f}, {hi:+.5f}]; "
                      f"{n_clip} mice outside the plotted range")
    note("figS2", f"gate: selected metric {metric}; worst-case false-positive rates {conf['gate']['max_fpr_cca_by_metric']}; "
                  f"readings capped inconclusive: {conf['gate']['readings_capped_inconclusive']}")
    finish(fig, "figS2_a21_confirmatory", [(axs[0], "a"), (axs[1], "b", -0.025)])


# =============================================================================================== FIG S3 (A39)
A39_ROWS = [("a_cos", "overlapping loadings (cos 0.3–0.9)"), ("b_innov_corr", "correlated innovations"),
            ("c_z_drives_d", "relevant latent drives nuisance"), ("c_d_drives_z", "nuisance drives relevant latent"),
            ("d_z_drives_w", "relevant latent drives an observable"), ("g_rotating_loading", "rotating nuisance loading"),
            ("e_intermittent", "intermittent relevance"), ("f_switching_tau", "switching time constant"),
            ("h_random_walk", "random-walk nuisance")]


def figS3():
    print("figS3_rule_errors")
    b = pd.read_csv(ROOT / "results_sim" / "a39" / "boundaries.csv")
    b = b[~((b.case == "a_cos") & (b.level == 0.0))]
    fig, ax = plt.subplots(figsize=(FULL_W, 3.3), layout="constrained")
    LIM = 4.6
    cols = {"rrr": (BLUE, "o", "RRR"), "cca": (PURPLE, "s", "CCA"), "pca": (PCA_GREY, "^", "PCA")}
    for i, (case, lab) in enumerate(A39_ROWS):
        y = len(A39_ROWS) - 1 - i
        g = b[b.case == case]
        ex, ru = g.exact_boundary.to_numpy(), g.rule_boundary.to_numpy()
        with np.errstate(invalid="ignore"):
            diff = np.where(np.isfinite(ex) & np.isfinite(ru), ex - ru,
                            np.where(ex == ru, 0.0, np.where(ex < ru, -np.inf, np.inf)))
        for j, (meth, (c, mk, _)) in enumerate(cols.items()):
            sel = g.method.to_numpy() == meth
            dv = diff[sel]
            yy = y - (j - 1) * 0.3
            fin = np.isfinite(dv)
            ax.scatter(dv[fin], np.full(fin.sum(), yy), s=9, marker=mk, color=c, lw=0, alpha=0.8, zorder=3)
            for sgn in (-1, 1):
                k = int((dv == sgn * np.inf).sum())
                if k:
                    ax.scatter([sgn * LIM], [yy], s=12, marker="<" if sgn < 0 else ">", color=c, zorder=3)
                    ax.text(sgn * (LIM - 0.2), yy, f"{k}", fontsize=7, va="center",
                            ha="right" if sgn > 0 else "left", color=INK)
        fd = diff[np.isfinite(diff)]
        note("figS3", f"{case}: cells {len(g)}; finite diffs min {fd.min():+.2f} max {fd.max():+.2f}; "
                      f"-inf (exact recovers at every ratio or rule never) {int((diff == -np.inf).sum())}; "
                      f"+inf {int((diff == np.inf).sum())}")
    null_line_v = ax.axvline(0, color="black", lw=0.8, ls=(0, (1, 1.5)), zorder=1)  # noqa: F841
    ax.set_yticks(range(len(A39_ROWS)), [lab for _, lab in A39_ROWS][::-1])
    ax.tick_params(axis="y", length=0)
    ax.set_xlim(-LIM - 0.3, LIM + 0.3)
    ax.set_xticks([-LIM, -4, -2, 0, 2, 4, LIM], ["", "−4", "−2", "0", "2", "4", ""])
    top = len(A39_ROWS) - 1 + 0.55
    ax.text(-0.15, top + 0.15, "\u2190 rule pessimistic (latent recovered earlier)", fontsize=7, ha="right",
            va="bottom", color=INK)
    ax.text(0.15, top + 0.15, "rule optimistic (recovered later) \u2192", fontsize=7, ha="left", va="bottom",
            color=INK)
    ax.set_ylim(-0.6, top + 0.75)
    ax.set_xlabel("exact minus rule boundary (log$_{10}$ variance ratio); arrows: infinite, n cells")
    ax.set_title("Where the ranking rule fails (population optimum)", loc="left")
    ax.legend(handles=[Line2D([], [], marker=mk, color=c, ls="none", ms=4, label=l) for c, mk, l in cols.values()],
              loc="lower right", fontsize=7, ncol=3, handletextpad=0.1, columnspacing=0.8)
    finish(fig, "figS3_rule_errors", [(ax, "")])


ALL = ["fig0", "fig1", "fig2", "fig3", "fig4", "fig5", "figS1", "figS2", "figS3", "figS4", "figS5"]

if __name__ == "__main__":
    for name in (sys.argv[1:] or ALL):
        globals()[name]()
