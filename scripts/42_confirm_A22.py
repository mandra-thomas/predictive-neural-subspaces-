"""A22 confirmatory analysis (AMENDMENTS.md A22 and its gate note): K1 to K5 on the pool in two versions, each with
readings capped by its own gate (registered: corrected R^2, mouse-level Wilcoxon; revised: rank score, exact
sign-flip over the 12 stimulus sequences), and the secondary summaries S1 to S5. Refuses to run on the pool unless results_a22_gate/gate.json exists and every
included pair has been analysed. --set dev summarises the development set the same way (exploratory).

Writes results_a22_{set}/confirm.json and, for the figures, profiles.csv, switch.csv and behaviour.csv.
"""
import argparse
import importlib.util
import json

import numpy as np
import pandas as pd
from scipy.stats import spearmanr, wilcoxon

from pns.a22 import TAUS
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


def load(which):
    base = ROOT / f"results_a22_{which}" / "sessions"
    read = lambda kind: pd.concat([pd.read_parquet(f) for f in sorted(base.glob(f"*_{kind}.parquet"))],
                                  ignore_index=True)
    meta = pd.DataFrame([json.loads(f.read_text()) for f in sorted(base.glob("*_meta.json"))])
    if "sequence_id" not in meta:
        seq = C35.load("dev")[3].set_index("key")["sequence_id"]
        meta["sequence_id"] = meta["key"].map(seq)
    return read("scores"), read("switch"), read("behaviour"), meta


def reading(p_holm, eligible, powered):
    if p_holm < 0.05:
        return "supported" if eligible else "inconclusive (positive, but the test failed its false-positive gate)"
    return "not supported" if powered else "inconclusive (not detected; the test is underpowered)"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--set", required=True, choices=["dev", "pool"])
    args = ap.parse_args()
    cfg = load_config()
    out_dir = ROOT / f"results_a22_{args.set}"
    gate_f = ROOT / "results_a22_gate" / "gate.json"
    if args.set == "pool":
        if not gate_f.exists():
            raise SystemExit("gate.json missing: run 41_gate_A22.py first")
        n_jobs = len(R34.jobs_for("pool", cfg))
        n_done = len(list((out_dir / "sessions").glob("*_meta.json")))
        if n_done != n_jobs:
            raise SystemExit(f"{n_done} of {n_jobs} pairs analysed; refusing to run")

    sc, sw, beh, meta = load(args.set)
    info = meta.set_index("key")[["subject", "sequence_id", "region"]]
    wide = sc.pivot_table(index="key", columns="target", values="corrected")
    wide["beh_minus_prior"] = wide["beh_prior"] - wide["prior"]
    df = wide.join(info).reset_index()
    rng = np.random.default_rng(2222)

    # rank score per pair (0.5 - pseudo p), for the revised sequence-level tests
    sc = sc.assign(rank=0.5 - sc["p"])
    wr = sc.pivot_table(index="key", columns="target", values="rank")
    wr["beh_minus_prior"] = wr["beh_prior"] - wr["prior"]
    dfr = wr.join(info).reset_index()
    gate_all = json.loads(gate_f.read_text()) if gate_f.exists() else {}

    res = {"registered": {}, "revised": {}}
    for name, t in G41.TESTS.items():
        r = C35.test(df, t["target"], t["sign"] if t["sign"] != 0 else +1, rng)
        if t["sign"] == 0:                       # two-sided
            mouse = df.groupby("subject")[t["target"]].mean()
            r["p"] = float(wilcoxon(mouse.to_numpy()).pvalue)
        res["registered"][name] = r
        mm = dfr.groupby(["subject", "sequence_id"])[t["target"]].mean().reset_index()
        seq = mm.groupby("sequence_id")[t["target"]].mean()
        res["revised"][name] = {"n_sequences": int(len(seq)), "sequence_mean": float(seq.mean()),
                                "n_sequences_predicted_sign": int(((seq > 0) if t["sign"] >= 0 else (seq < 0)).sum()),
                                "sequence_ci": C35.boot_ci(seq.to_numpy(), rng),
                                "p": G41.signflip_p(seq.to_numpy(), t["sign"]),
                                "mouse_mean_rank": float(dfr.groupby("subject")[t["target"]].mean().mean()),
                                "sequence_means": {k: float(v) for k, v in seq.items()}}
    for variant in ("registered", "revised"):
        adj = C35.holm({k: v["p"] for k, v in res[variant].items()})
        for k in res[variant]:
            g = gate_all.get(variant, {}).get("eligibility", {}).get(k, {})
            res[variant][k]["p_holm"] = adj[k]
            res[variant][k]["gate"] = g
            res[variant][k]["reading"] = reading(adj[k], g.get("eligible", False), g.get("powered", False))

    # S1 timescale profiles
    prof = []
    for kind in ("stim", "act"):
        for tau in TAUS:
            m = df.groupby("subject")[f"{kind}_{tau}"].mean()
            prof.append({"kind": kind, "tau": tau, "mouse_median": float(m.median()), "mouse_mean": float(m.mean()),
                         "n_positive": int((m > 0).sum()), "n_mice": int(len(m)),
                         "p_greater": float(wilcoxon(m.to_numpy(), alternative="greater").pvalue)})
    prof = pd.DataFrame(prof)
    prof.to_csv(out_dir / "profiles.csv", index=False)

    # S2 behaviour
    mb = meta.drop_duplicates("eid" if "eid" in meta else "key")
    d_ll = mb.beh_ll_both - mb.beh_ll_ideal
    mouse_dll = (meta.assign(d=meta.beh_ll_both - meta.beh_ll_ideal).drop_duplicates("eid" if "eid" in meta else "key")
                 .groupby("subject").d.mean())
    s2 = {"n_sessions": int(len(mb)), "share_both_beats_ideal": float((d_ll > 0).mean()),
          "median_dll_both_minus_ideal": float(d_ll.median()),
          "share_act_beats_stim": float((mb.beh_ll_act > mb.beh_ll_stim).mean()),
          "mouse_p_both_gt_ideal": float(wilcoxon(mouse_dll.to_numpy(), alternative="greater").pvalue),
          "best_family_counts": mb.beh_best_family.value_counts().to_dict(),
          "tau_a_counts": mb.beh_tau_a.value_counts().sort_index().to_dict(),
          "tau_s_counts": mb.beh_tau_s.value_counts().sort_index().to_dict(),
          "tau_act_only_counts": mb.beh_tau_act_only.value_counts().sort_index().to_dict(),
          "tau_stim_only_counts": mb.beh_tau_stim_only.value_counts().sort_index().to_dict()}
    mb.to_csv(out_dir / "behaviour.csv", index=False)

    # S3 neural against behavioural timescale
    act_cols = [f"act_{t}" for t in TAUS]
    pos = df.groupby("subject")[act_cols].mean().clip(lower=0)
    cen = (pos * np.log2(TAUS)).sum(1) / pos.sum(1).replace(0, np.nan)
    btau = meta.groupby("subject").beh_tau_a.median()
    j = pd.concat([cen.rename("neural_log2_tau"), np.log2(btau).rename("beh_log2_tau")], axis=1).dropna()
    rho = spearmanr(j.neural_log2_tau, j.beh_log2_tau)
    s3 = {"n_mice": int(len(j)), "spearman": float(rho.statistic), "p": float(rho.pvalue),
          "median_neural_tau": float(2 ** j.neural_log2_tau.median()),
          "median_behaviour_tau_a": float(2 ** j.beh_log2_tau.median())}

    # S4 switch-aligned trajectories
    swm = sw.groupby(["series", "offset"]).value.mean().unstack("series")
    swm.to_csv(out_dir / "switch.csv")
    post = swm.loc[0:30]
    s4 = {"corr_with_neural": {k: float(np.corrcoef(post["neural"], post[k])[0, 1])
                               for k in post if k != "neural"},
          "n_pairs": int(sw.key.nunique()), "median_switches_per_pair": float(sw.groupby("key").n_switches.first().median())}
    # per-pair: which candidate correlates best, so the group statement has a spread
    best = []
    for k, g in sw[(sw.offset >= 0)].groupby("key"):
        w = g.pivot(index="offset", columns="series", values="value").dropna()
        if len(w) > 5 and w["neural"].std() > 0:
            c = {s: np.corrcoef(w["neural"], w[s])[0, 1] for s in w if s != "neural"}
            best.append(max(c, key=c.get))
    s4["per_pair_best_counts"] = pd.Series(best).value_counts().to_dict()

    # S5 prior and behaviour prior, and by region
    s5 = {}
    for col in ("prior", "beh_prior", "act_2", "stim_2"):
        m = df.groupby("subject")[col].mean()
        s5[col] = {"mouse_median": float(m.median()), "mouse_mean": float(m.mean()), "n_positive": int((m > 0).sum()),
                   "n_mice": int(len(m)), "p_greater": float(wilcoxon(m.to_numpy(), alternative="greater").pvalue)}
    reg = df.groupby("region")[["prior", "beh_prior", "act_2", "stim_2"]].median()
    reg["n_pairs"] = df.groupby("region").size()
    reg.sort_values("n_pairs", ascending=False).to_csv(out_dir / "regions.csv")

    out = {"set": args.set, "n_pairs": int(len(df)), "n_mice": int(df.subject.nunique()),
           "tests": res, "S1_profiles": prof.to_dict("records"), "S2_behaviour": s2, "S3_timescale": s3,
           "S4_switch": s4, "S5": s5}
    (out_dir / "confirm.json").write_text(json.dumps(out, indent=1, default=float))
    brief = {"registered": {k: {"mouse_median": v["mouse_median"], "n_pred": f"{v['n_predicted_sign']}/{v['n_mice']}",
                                "p": v["p"], "p_holm": v["p_holm"], "reading": v["reading"]}
                            for k, v in res["registered"].items()},
             "revised": {k: {"sequence_mean_rank": v["sequence_mean"], "n_seq_pred": f"{v['n_sequences_predicted_sign']}/{v['n_sequences']}",
                             "p": v["p"], "p_holm": v["p_holm"], "reading": v["reading"]}
                         for k, v in res["revised"].items()}}
    print(json.dumps(brief, indent=1, default=float))
    log_run(cfg, f"42_confirm_A22 {args.set}",
            json.dumps({v: {k: x["reading"] for k, x in res[v].items()} for v in res}))


if __name__ == "__main__":
    main()
