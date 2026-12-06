"""A25 (exploratory; AMENDMENTS.md A25): matched-unit-count control for the strict stable-unit subset.

  --stage run      per qualifying original MOs session: the stable subset, all units, and N_DRAWS random subsets of the
                   same size from all units, rate-stable units, and not-both-stable units. Writes
                   results/a25/{eid}.csv (one row per subset); finished sessions are skipped.
  --stage extra    A25 addendum: amplitude-stable-only and rate-stable-only subsets, and random subsets of the strict
                   size from amplitude-stable units -> results/a25/extra_{eid}.csv
  --stage analyse  per session and overall comparison -> results/a25/summary.json, prints it.
"""
import argparse
import json

import numpy as np
import pandas as pd

from pns.a25 import draws, elapsed_scores, subset
from pns.config import ROOT, load_config, load_frozen, session_seed
from pns.runner import load_npz, log_run

OUT = ROOT / "results" / "a25"
N_DRAWS = 40
POOLS = ("all", "rate_stable", "unstable")


def units(eid):
    u = pd.read_csv(ROOT / "results" / "a13" / f"units_{eid}.csv")
    both = (u.rate_stable & u.amp_stable).to_numpy()
    return both, u.rate_stable.to_numpy()


def session_jobs(cfg):
    out = []
    for s in load_frozen(cfg)["sessions"]:
        both, _ = units(s["eid"])
        if both.sum() >= cfg["inclusion"]["min_units"]:
            out.append((s["eid"], s["subject"]))
    return out


def one(eid, subject, kind, idx, draw, cfg):
    pre = load_npz(ROOT / "data" / "interim" / f"{eid}.npz")
    rng = np.random.default_rng(session_seed(eid, cfg["seed"], f"a25_{kind}_{draw}"))
    sc = elapsed_scores(subset(pre, idx), cfg, rng)
    return {"eid": eid, "subject": subject, "kind": kind, "draw": draw, "n_units": int(len(idx)), **sc}


def stage_run(cfg, n_jobs):
    OUT.mkdir(parents=True, exist_ok=True)
    from joblib import Parallel, delayed
    for eid, subject in session_jobs(cfg):
        f = OUT / f"{eid}.csv"
        if f.exists():
            continue
        both, rate = units(eid)
        n, p = int(both.sum()), len(both)
        rng = np.random.default_rng(session_seed(eid, cfg["seed"], "a25_draws"))
        pools = {"all": np.arange(p), "rate_stable": np.flatnonzero(rate), "unstable": np.flatnonzero(~both)}
        tasks = [("stable", np.flatnonzero(both), 0), ("full", np.arange(p), 0)]
        for k in POOLS:
            tasks += [(k, idx, i) for i, idx in enumerate(draws(pools[k], n, N_DRAWS, rng))]
        rows = Parallel(n_jobs=n_jobs)(delayed(one)(eid, subject, k, idx, i, cfg) for k, idx, i in tasks)
        pd.DataFrame(rows).to_csv(f, index=False)
        print(eid, len(rows), "subsets", flush=True)
    log_run(cfg, "50_stability_A25 run", f"{len(session_jobs(cfg))} sessions")


def stage_extra(cfg, n_jobs):
    """A25 addendum (AMENDMENTS.md, specifications of 5 December): amplitude-stable-only and rate-stable-only subsets,
    and N_DRAWS random subsets of the strict subset's size drawn from amplitude-stable units only."""
    from joblib import Parallel, delayed
    for eid, subject in session_jobs(cfg):
        f = OUT / f"extra_{eid}.csv"
        if f.exists():
            continue
        u = pd.read_csv(ROOT / "results" / "a13" / f"units_{eid}.csv")
        both = (u.rate_stable & u.amp_stable).to_numpy()
        amp, rate = u.amp_stable.to_numpy(), u.rate_stable.to_numpy()
        n = int(both.sum())
        rng = np.random.default_rng(session_seed(eid, cfg["seed"], "a25_extra_draws"))
        tasks = [("amp_only_all", np.flatnonzero(amp), 0), ("rate_only_all", np.flatnonzero(rate), 0)]
        tasks += [("amp_stable", idx, i) for i, idx in enumerate(draws(np.flatnonzero(amp), n, N_DRAWS, rng))]
        rows = Parallel(n_jobs=n_jobs)(delayed(one)(eid, subject, k, idx, i, cfg) for k, idx, i in tasks)
        pd.DataFrame(rows).assign(amp_pool_size=int(amp.sum()), strict_size=n).to_csv(f, index=False)
        print(eid, len(rows), "extra subsets", flush=True)
    log_run(cfg, "50_stability_A25 extra", f"{len(session_jobs(cfg))} sessions")


def stage_analyse(cfg):
    df = pd.concat([pd.read_csv(f) for f in sorted(OUT.glob("*.csv")) if not f.name.startswith("extra_")],
                   ignore_index=True)
    out = {"n_sessions": int(df.eid.nunique()), "n_draws": N_DRAWS, "sessions": {}, "overall": {}}
    for col in ("rrr_60", "pca"):
        gaps, below5 = {}, 0
        for eid, d in df.groupby("eid"):
            st = float(d[d.kind == "stable"][col].iloc[0])
            row = out["sessions"].setdefault(eid, {"subject": d.subject.iloc[0], "n_stable": int(d[d.kind == "stable"].n_units.iloc[0]),
                                                   "n_units": int(d[d.kind == "full"].n_units.iloc[0])})
            r = {"stable": st, "full": float(d[d.kind == "full"][col].iloc[0])}
            for k in POOLS:
                x = d[d.kind == k][col]
                if len(x):
                    r[f"{k}_median"] = float(x.median())
                    r[f"{k}_q05"], r[f"{k}_q95"] = float(x.quantile(0.05)), float(x.quantile(0.95))
                    r[f"stable_percentile_in_{k}"] = float((x < st).mean())
            row[col] = r
            gaps[eid] = st - r["all_median"]
            below5 += int(r["stable_percentile_in_all"] < 0.05)
        g = np.array(list(gaps.values()))
        out["overall"][col] = {"stable_minus_matched_random_median_by_session": gaps, "median_gap": float(np.median(g)),
                               "sessions_stable_below_random_median": int((g < 0).sum()),
                               "sessions_stable_below_5th_percentile": below5,
                               "sign_test_p_one_sided": float(0.5 ** len(g) * sum(
                                   __import__("math").comb(len(g), k) for k in range(int((g < 0).sum()), len(g) + 1)))}
    ex = sorted(OUT.glob("extra_*.csv"))
    if ex:
        out["addendum"] = {}
        for fe in ex:
            e = pd.read_csv(fe)
            eid = e.eid.iloc[0]
            base = df[df.eid == eid]
            r = {"amp_pool_size": int(e.amp_pool_size.iloc[0]), "strict_size": int(e.strict_size.iloc[0]),
                 "amp_draws_are_random": bool(e.amp_pool_size.iloc[0] > e.strict_size.iloc[0])}
            for col in ("rrr_60", "pca"):
                st = float(base[base.kind == "stable"][col].iloc[0])
                x = e[e.kind == "amp_stable"][col]
                allx = base[base.kind == "all"][col]
                r[col] = {"stable": st, "full": float(base[base.kind == "full"][col].iloc[0]),
                          "amp_only_all": float(e[e.kind == "amp_only_all"][col].iloc[0]),
                          "rate_only_all": float(e[e.kind == "rate_only_all"][col].iloc[0]),
                          "amp_stable_draws_median": float(x.median()), "amp_stable_draws_q05": float(x.quantile(0.05)),
                          "amp_stable_draws_q95": float(x.quantile(0.95)),
                          "amp_draws_median_percentile_in_all_draws": float((allx < x.median()).mean())}
            r["n_units_amp_only"] = int(e[e.kind == "amp_only_all"].n_units.iloc[0])
            r["n_units_rate_only"] = int(e[e.kind == "rate_only_all"].n_units.iloc[0])
            out["addendum"][eid] = r
    (OUT / "summary.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    log_run(cfg, "50_stability_A25 analyse", json.dumps({c: out["overall"][c]["median_gap"] for c in ("rrr_60", "pca")}))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--stage", required=True, choices=["run", "extra", "analyse"])
    ap.add_argument("--n-jobs", type=int, default=6)
    args = ap.parse_args()
    cfg = load_config()
    {"run": lambda: stage_run(cfg, args.n_jobs), "extra": lambda: stage_extra(cfg, args.n_jobs),
     "analyse": lambda: stage_analyse(cfg)}[args.stage]()


if __name__ == "__main__":
    main()
