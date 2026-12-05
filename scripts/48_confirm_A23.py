"""A23 confirmatory analysis (AMENDMENTS.md A23): J0 to J2 on the pool with readings capped by the gate
(results_a23_gate/gate.json), power at the pool's own signal size, and the descriptive summaries D1 to D5. Refuses to
run unless the gate exists and every included pair has been analysed.

Writes results_a23_pool/confirm.json, profiles.csv, pairs.csv and report/figures/rfig_a23.{pdf,png}.
"""
import argparse
import importlib.util
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import spearmanr, wilcoxon

from pns.a23 import GATE_AMPS, TAU_FINE
from pns.config import ROOT, load_config
from pns.runner import log_run


def _mod(name, file):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


C35 = _mod("c35", "35_confirm_A21.py")
R34 = _mod("r34", "34_run_A21.py")
G41 = _mod("g41", "41_gate_A22.py")
G46 = _mod("g46", "46_gate_A23.py")
OUT = ROOT / "results_a23_pool"
GATE = ROOT / "results_a23_gate"


def load():
    base = OUT / "sessions"
    read = lambda kind: pd.concat([pd.read_parquet(f) for f in sorted(base.glob(f"*_{kind}.parquet"))],
                                  ignore_index=True)
    meta = pd.DataFrame([json.loads(f.read_text()) for f in sorted(base.glob("*_meta.json"))])
    return read("stats"), read("profile"), meta


def reading_one_sided(p_holm, e):
    if p_holm < 0.05:
        return "supported" if e["eligible"] else "inconclusive (positive, but the test failed its false-positive gate)"
    return "not supported" if e["powered"] else "inconclusive (not detected; the test is underpowered)"


def reading_j1(p_holm, direction, e):
    if p_holm < 0.05:
        side, what = ("pos", "block belief (Bayesian latent better)") if direction > 0 else \
                     ("neg", "linear memory (linear latent better)")
        return f"supported: {what}" if e[side]["eligible"] else \
            f"inconclusive ({what} detected, but that reading failed its false-positive gate)"
    if e["pos"]["powered"] and e["neg"]["powered"]:
        return "not supported (no difference; powered in both directions)"
    return "inconclusive (no difference detected; underpowered)"


def power_at(curve: dict, amp: float) -> float:
    a = np.array(sorted(float(k) for k in curve))
    v = np.array([curve[f"{x:g}"] for x in a])
    return float(np.interp(amp, a, v))


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    cfg = load_config()
    gate_f = GATE / "gate.json"
    if not gate_f.exists():
        raise SystemExit("gate.json missing: run 46_gate_A23.py first")
    n_jobs = len(R34.jobs_for("pool", cfg))
    n_done = len(list((OUT / "sessions").glob("*_meta.json")))
    if n_done != n_jobs:
        raise SystemExit(f"{n_done} of {n_jobs} pairs analysed; refusing to run")
    gate = json.loads(gate_f.read_text())
    el = gate["eligibility"]
    st, prof, meta = load()
    rng = np.random.default_rng(4823)

    # ------------------------------------------------------------------ confirmatory tests
    rank = st.pivot_table(index=["key", "subject", "sequence_id"], columns="stat", values="rank").reset_index()
    real = st.pivot_table(index=["key", "subject", "sequence_id"], columns="stat", values="real").reset_index()
    corr = st.pivot_table(index=["key", "subject", "sequence_id"], columns="stat", values="corrected").reset_index()
    res = {}
    for name, t in G46.TESTS.items():
        mm = rank.groupby(["subject", "sequence_id"])[name].mean().reset_index()
        seq = mm.groupby("sequence_id")[name].mean()
        mouse = rank.groupby("subject")[name].mean()
        alt = "two-sided" if t["sign"] == 0 else "greater"
        res[name] = {"n_sequences": int(len(seq)), "sequence_mean_rank": float(seq.mean()),
                     "n_sequences_positive": int((seq > 0).sum()), "sequence_ci": C35.boot_ci(seq.to_numpy(), rng),
                     "p": G41.signflip_p(seq.to_numpy(), t["sign"]),
                     "sequence_means": {k: float(v) for k, v in seq.items()},
                     "mouse_mean_rank": float(mouse.mean()), "n_mice_positive": int((mouse > 0).sum()),
                     "n_mice": int(len(mouse)),
                     "mouse_wilcoxon_p": float(wilcoxon(mouse.to_numpy(), alternative=alt).pvalue),
                     "real_nats_mouse_median": float(real.groupby("subject")[name].mean().median()),
                     "corrected_nats_mouse_median": float(corr.groupby("subject")[name].mean().median())}
    adj = C35.holm({k: v["p"] for k, v in res.items()})
    for k in res:
        res[k]["p_holm"] = adj[k]
        res[k]["gate"] = el[k]
        res[k]["reading"] = (reading_j1(adj[k], np.sign(res[k]["sequence_mean_rank"]), el[k]) if k == "J1"
                             else reading_one_sided(adj[k], el[k]["pos"]))

    # ------------------------------------------------------------------ power at the pool's own signal size
    med = pd.read_csv(GATE / "medians.csv")
    pool_j0 = float(corr.groupby("subject")["J0"].mean().median())
    bl = med[med.condition == "behlat"].sort_values("amp")
    planted = bl["corrected_J0"].to_numpy()
    amps = bl["amp"].to_numpy()
    order = np.argsort(planted)
    a_star = float(np.interp(pool_j0, planted[order], amps[order]))
    clamp = "below the smallest planted amplitude" if pool_j0 < planted.min() else \
        ("above the largest planted amplitude" if pool_j0 > planted.max() else "inside the planted range")
    matched = {"pool_J0_corrected_mouse_median": pool_j0,
               "planted_J0_corrected_by_amp": {f"{a:g}": float(v) for a, v in zip(amps, planted)},
               "matched_amp": a_star, "where": clamp,
               "power_at_matched": {f"{k}_{s}": power_at(e["power"], a_star) for k, ee in el.items()
                                    for s, e in ee.items()}}

    # ------------------------------------------------------------------ descriptive
    # D1 activity profiles over candidates (median over mice of the mouse-mean corrected gain)
    pm = prof.groupby(["subject", "family", "tau_s", "tau_a", "kappa", "hazard", "gamma"], dropna=False)[
        ["neural_corrected", "neural_real", "choice_real"]].mean().reset_index()
    pr = pm.groupby(["family", "tau_s", "tau_a", "kappa", "hazard", "gamma"], dropna=False).agg(
        neural_median=("neural_corrected", "median"), neural_mean=("neural_corrected", "mean"),
        n_pos=("neural_corrected", lambda x: int((x > 0).sum())), choice_median=("choice_real", "median"),
        n_mice=("neural_corrected", "size")).reset_index()
    pr.to_csv(OUT / "profiles.csv", index=False)
    fam_best = {}
    for fam in ("stim", "choice", "mix", "bayes", "ideal"):
        d = pr[pr.family == fam]
        if len(d):
            r = d.loc[d.neural_median.idxmax()]
            fam_best[fam] = {"neural_median": float(r.neural_median), "n_pos": int(r.n_pos),
                             **{c: (None if pd.isna(r[c]) else float(r[c]))
                                for c in ("tau_s", "tau_a", "kappa", "hazard", "gamma")}}
    # D2 which latent each pair's activity / choices pick
    nb = pd.json_normalize(meta["neural_best"]).add_prefix("nb_")
    cb = pd.json_normalize(meta["choice_best"]).add_prefix("cb_")
    pairs = pd.concat([meta[["key", "subject", "sequence_id", "region", "eid", "n_trials", "p",
                             "neural_best_gain", "choice_best_gain"]], nb, cb], axis=1)
    pairs.to_csv(OUT / "pairs.csv", index=False)
    d2 = {"neural_best_family": pairs.nb_family.value_counts().to_dict(),
          "neural_best_family_gain_pos": pairs[pairs.neural_best_gain > 0].nb_family.value_counts().to_dict(),
          "choice_best_family_sessions": pairs.drop_duplicates("eid").cb_family.value_counts().to_dict()}
    # D3 choices: Bayesian against linear (held-out), per session
    b1 = real.merge(meta[["key", "eid"]], on="key").drop_duplicates("eid")["B1"]
    d3 = {"n_sessions": int(len(b1)), "median_B1": float(b1.median()), "share_linear_better": float((b1 < 0).mean()),
          "choice_family_best_median_gain": {f: float(pr[pr.family == f].choice_median.max())
                                             for f in ("stim", "choice", "mix", "bayes", "ideal")}}
    # D4 neural against behavioural choice-memory time constant, per mouse
    ch = pm[pm.family == "choice"]
    nt = ch.loc[ch.groupby("subject").neural_corrected.idxmax()].set_index("subject").tau_a
    bt = ch.loc[ch.groupby("subject").choice_real.idxmax()].set_index("subject").tau_a
    j = pd.concat([np.log2(nt).rename("n"), np.log2(bt).rename("b")], axis=1).dropna()
    rho = spearmanr(j.n, j.b)
    d4 = {"n_mice": int(len(j)), "spearman": float(rho.statistic), "p": float(rho.pvalue),
          "median_neural_tau": float(2 ** j.n.median()), "median_choice_tau": float(2 ** j.b.median())}
    # D5 joint (choices + activity), Bayesian against linear
    d5 = {"JB1_mouse_median_real": float(real.groupby("subject")["JB1"].mean().median()),
          "JB1_mouse_mean_rank": float(rank.groupby("subject")["JB1"].mean().mean()),
          "size_mouse_median_corrected": float(corr.groupby("subject")["size"].mean().median()),
          "size_mouse_mean_rank": float(rank.groupby("subject")["size"].mean().mean())}

    out = {"n_pairs": int(meta.key.nunique()), "n_mice": int(meta.subject.nunique()), "tests": res,
           "matched_amplitude": matched, "D1_family_best": fam_best, "D2_selected": d2, "D3_choices": d3,
           "D4_timescale": d4, "D5": d5}
    (OUT / "confirm.json").write_text(json.dumps(out, indent=1, default=float))
    figure(gate, res, pr, a_star)
    brief = {k: {"seq_mean_rank": round(v["sequence_mean_rank"], 4), "n_seq_pos": f"{v['n_sequences_positive']}/12",
                 "p": v["p"], "p_holm": v["p_holm"], "reading": v["reading"]} for k, v in res.items()}
    print(json.dumps({"tests": brief, "matched": matched, "D3": d3, "D4": d4, "D5": d5}, indent=1, default=float))
    log_run(cfg, "48_confirm_A23 pool", json.dumps({k: v["reading"] for k, v in res.items()}))


def figure(gate, res, pr, a_star):
    plt.rcParams.update({"font.size": 8, "axes.titlesize": 8.5, "axes.spines.top": False, "axes.spines.right": False})
    fig, axes = plt.subplots(1, 3, figsize=(7.6, 2.7), constrained_layout=True)
    ax = axes[0]
    amps = np.array(GATE_AMPS)
    curves = [("J0", "pos", "choice latent in activity (J0)", "#257de0", "-"),
              ("J1", "pos", "Bayesian > linear (J1+)", "#8a63d2", "-"),
              ("J1", "neg", "linear > Bayesian (J1-)", "#8a63d2", "--"),
              ("J2", "pos", "activity latent ≠ choice latent (J2)", "#f47230", "-")]
    for k, s, lab, c, ls in curves:
        e = gate["eligibility"][k][s]
        ax.plot(amps, [e["power"][f"{a:g}"] for a in amps], color=c, ls=ls, lw=1.6, marker="o", ms=3, label=lab)
    ax.axhline(0.8, color="0.6", lw=0.8, ls=":")
    ax.vlines(a_star, -0.02, 1.02, color="0.5", lw=1.0, ls="--")
    ax.text(a_star + 0.002, 0.55, "pool's J0 size", fontsize=6, color="0.4")
    ax.set_xlabel("planted amplitude")
    ax.set_ylabel("power (gate)")
    ax.set_ylim(-0.02, 1.5)
    ax.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax.set_title("a  Gate: power", loc="left")
    ax.legend(frameon=False, fontsize=5.5, loc="upper left", ncol=1)
    ax = axes[1]
    names = ["J0", "J1", "J2"]
    for i, k in enumerate(names):
        v = np.array(list(res[k]["sequence_means"].values()))
        ax.scatter(np.full(len(v), i) + np.linspace(-0.15, 0.15, len(v)), v, s=8, color="0.6", zorder=2)
        lo, hi = res[k]["sequence_ci"]
        ax.errorbar(i, res[k]["sequence_mean_rank"], yerr=[[res[k]["sequence_mean_rank"] - lo],
                                                           [hi - res[k]["sequence_mean_rank"]]],
                    fmt="o", color="#257de0", ms=5, lw=1.6, capsize=0, zorder=3)
    ax.axhline(0, color="0.3", lw=0.8)
    ax.set_xticks(range(3), ["J0\nchoice\nlatent", "J1\nBayes −\nlinear", "J2\nactivity −\nchoice"])
    ax.set_ylabel("rank score (sequence means)")
    ax.set_title("b  Pool: 12 stimulus sequences", loc="left")
    ax = axes[2]
    for fam, c in (("stim", "#257de0"), ("choice", "#f47230")):
        d = pr[pr.family == fam].sort_values("tau_s" if fam == "stim" else "tau_a")
        ax.plot(TAU_FINE, d.neural_median * 1000, color=c, lw=1.6, marker="o", ms=3, label=f"{fam} memory")
    bay = pr[pr.family == "bayes"].neural_median.max() * 1000
    ide = pr[pr.family == "ideal"].neural_median.iloc[0] * 1000
    ax.axhline(bay, color="#8a63d2", lw=1.2, ls="--", label="best Bayesian (h, γ)")
    ax.axhline(ide, color="#8a63d2", lw=1.2, ls=":", label="ideal prior")
    ax.axhline(0, color="0.3", lw=0.8)
    ax.set_xscale("log", base=2)
    ax.set_xticks([1, 2, 4, 8, 16, 32, 64], ["1", "2", "4", "8", "16", "32", "64"])
    ax.set_xlabel("memory time constant (trials)")
    ax.set_ylabel("held-out gain (mnats / trial)")
    ax.set_title("c  Pool: activity, by latent", loc="left")
    ax.legend(frameon=False, fontsize=5.5)
    out = ROOT / "report" / "figures" / "rfig_a23.pdf"
    fig.savefig(out)
    fig.savefig(out.with_suffix(".png"), dpi=150)


if __name__ == "__main__":
    main()
