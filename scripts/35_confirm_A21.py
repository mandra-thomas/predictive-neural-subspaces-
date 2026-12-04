"""A21 Stage 6 (post hoc relative to the registered study; prospectively documented): confirmatory analysis.

Run once, only when every pair of data_pool/meta/pool.json has a status file and every included pair has finished
(A21 rule 5); otherwise it refuses. Also runs on the development set with --set dev (descriptive only; the readings
there are not confirmatory).

Primary (Holm over three; mouse-level one-sided Wilcoxon of per-mouse mean corrected horizon slopes, 0.5 to 60 s):
  H1 prior content slope under O-CCA-nr > 0 (metric selected by the Stage 3 gate)
  H2 side (AUC gained over choice) slope under O-CCA-nr < 0
  H3 prior content slope, O-CCA-nr minus O-RRR, > 0 (paired pseudo-session correction)
Required robustness: sequence level (mean over pairs within each stimulus sequence; exact sign-flip test and
bootstrap 95% interval over sequences) and a mixed model (intercept; mouse groups; sequence variance component).
Readings: "supported" if Holm p < 0.05 and the sequence interval excludes 0 in the predicted direction;
otherwise "not supported, informative" if the gate's power for that test was >= 0.8, else "inconclusive".
Capped at "inconclusive" if the gate found no eligible metric; H1 and H3 "stopped" if G0 failed.
Secondary (uncorrected): S1 inverted U, S2 block_resid and hist6 slopes, S3 per-region slopes (>= 10 mice),
S4 budget-slope rank correlations.
"""
import argparse
import os
import hashlib
import itertools
import json

import numpy as np
import pandas as pd
from scipy.stats import spearmanr, wilcoxon

from pns.config import ROOT, load_config
from pns.runner import log_run

# Output-folder suffix for the post hoc fixed rerun (PNS_A21_SUFFIX=_fixed); empty for the committed A21 run.
SUF = os.environ.get("PNS_A21_SUFFIX", "")


def corrected_slopes(sl: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for key, g in sl.groupby(["key", "target", "metric"]):
        piv = g.pivot_table(index="pseudo_id", columns="objective", values="slope")
        out = {"key": key[0], "target": key[1], "metric": key[2]}
        for obj in piv.columns:
            v = piv[obj].to_numpy()
            out[obj] = v[0] - np.median(v[1:])
        if {"cca_nr", "rrr"} <= set(piv.columns):
            dd = (piv["cca_nr"] - piv["rrr"]).to_numpy()
            out["h3"] = dd[0] - np.median(dd[1:])
        rows.append(out)
    return pd.DataFrame(rows)


def holm(p: dict) -> dict:
    keys = sorted([k for k in p if np.isfinite(p[k])], key=p.get)
    adj, run = {}, 0.0
    for r, k in enumerate(keys):
        run = max(run, min(1.0, (len(keys) - r) * p[k]))
        adj[k] = run
    return {k: adj.get(k, np.nan) for k in p}


def signflip(x: np.ndarray, sign: int) -> float:
    x = sign * np.asarray(x)
    obs = x.mean()
    n = len(x)
    if n <= 16:
        means = np.array([np.mean(x * np.array(s)) for s in itertools.product((1, -1), repeat=n)])
    else:
        rng = np.random.default_rng(0)
        means = (x * rng.choice((1, -1), (20000, n))).mean(1)
    return float(np.mean(means >= obs))


def boot_ci(x: np.ndarray, rng, n=10000) -> list:
    b = rng.choice(x, (n, len(x)), replace=True).mean(1)
    return [float(np.quantile(b, 0.025)), float(np.quantile(b, 0.975))]


def mixed(df: pd.DataFrame, col: str) -> dict:
    try:
        import statsmodels.formula.api as smf
        d = df[["subject", "sequence_id", col]].dropna().rename(columns={col: "y"})
        m = smf.mixedlm("y ~ 1", d, groups=d["subject"], vc_formula={"seq": "0 + C(sequence_id)"}).fit(reml=True)
        return {"estimate": float(m.params["Intercept"]), "se": float(m.bse["Intercept"]),
                "p_two_sided": float(m.pvalues["Intercept"])}
    except Exception as e:  # noqa: BLE001
        return {"error": f"{type(e).__name__}: {e}"}


def test(df: pd.DataFrame, col: str, sign: int, rng) -> dict:
    d = df.dropna(subset=[col])
    mouse = d.groupby("subject")[col].mean()
    p = float(wilcoxon(mouse.to_numpy(), alternative="greater" if sign > 0 else "less").pvalue)
    seq = d.groupby("sequence_id")[col].mean()
    return {"n_pairs": int(len(d)), "n_mice": int(len(mouse)), "mouse_mean": float(mouse.mean()),
            "mouse_median": float(mouse.median()), "mouse_ci": boot_ci(mouse.to_numpy(), rng),
            "n_predicted_sign": int((sign * mouse > 0).sum()), "p": p,
            "n_sequences": int(len(seq)), "sequence_mean": float(seq.mean()),
            "sequence_ci": boot_ci(seq.to_numpy(), rng), "sequence_p": signflip(seq.to_numpy(), sign),
            "mixed": mixed(d, col)}


def load(which: str):
    base = ROOT / f"results_a21_{which}{SUF}" / "sessions"
    sl = pd.concat([pd.read_parquet(f) for f in sorted(base.glob("*_slopes.parquet"))])
    sc = pd.concat([pd.read_parquet(f) for f in sorted(base.glob("*_scores.parquet"))])
    sp = pd.concat([pd.read_parquet(f) for f in sorted(base.glob("*_spectra.parquet"))])
    meta = pd.DataFrame([json.loads(f.read_text()) for f in sorted(base.glob("*_meta.json"))])
    if "sequence_id" not in meta:
        seq = {}
        for f in sorted((ROOT / "data" / "interim").glob("*.npz")):
            if "_" in f.stem:
                continue
            z = np.load(f)
            seq[f.stem] = hashlib.sha1(np.asarray(z["side"], np.int8)[:400].tobytes()).hexdigest()[:10]
        meta["sequence_id"] = meta["key"].map(seq)
    return sl, sc, sp, meta


def completeness():
    pool = json.loads((ROOT / "data_pool" / "meta" / "pool.json").read_text())
    missing, failed, included, done = [], [], 0, 0
    for p in pool["pairs"]:
        key = f"{p['eid']}__{p['region']}"
        st = ROOT / "data_pool" / "interim" / f"{key}.status.json"
        if not st.exists():
            missing.append(key)
            continue
        s = json.loads(st.read_text())
        if not s.get("included"):
            failed.append({"key": key, "reason": s.get("reason", "")})
            continue
        included += 1
        done += (ROOT / f"results_a21_pool{SUF}" / "sessions" / f"{key}_meta.json").exists()
    return {"n_pairs": len(pool["pairs"]), "missing_status": missing, "failed_or_excluded": failed,
            "included": included, "analysed": done}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--set", default="pool", choices=["pool", "dev"])
    args = ap.parse_args()
    cfg = load_config()
    if args.set == "pool":
        comp = completeness()
        if comp["missing_status"] or comp["analysed"] < comp["included"]:
            raise SystemExit(f"pool incomplete: {len(comp['missing_status'])} pairs without status, "
                             f"{comp['included'] - comp['analysed']} included pairs not analysed. Not computing.")
    gate = json.loads((ROOT / f"results_a21_sim{SUF}" / "gate.json").read_text())
    rates = pd.read_csv(ROOT / f"results_a21_sim{SUF}" / "gate_rates.csv")
    metric = gate["selected_metric"]
    sl, sc, sp, meta = load(args.set)
    info = meta.set_index("key")[["subject", "sequence_id", "region"]]
    cs = corrected_slopes(sl).join(info, on="key")
    rng = np.random.default_rng(2121)

    h1d = cs[(cs.target == "prior") & (cs.metric == metric)]
    h2d = cs[(cs.target == "side") & (cs.metric == "GAIN")]
    res = {"set": args.set, "selected_metric": metric, "gate": gate,
           "H1": test(h1d, "cca_nr", +1, rng), "H2": test(h2d, "cca_nr", -1, rng), "H3": test(h1d, "h3", +1, rng),
           "context": {obj: test(h1d, obj, +1, rng) for obj in ("rrr", "rrr_nr")}}
    adj = holm({h: res[h]["p"] for h in ("H1", "H2", "H3")})

    def power(target, met, col):
        r = rates[(rates.cell == "lowrank_x1") & (rates.target == target) & (rates.metric == met)]
        return float(r[col].iloc[0]) if len(r) else np.nan
    pw = {"H1": power("prior", metric, "rate_cca_nr"), "H2": power("side", "GAIN", "rate_cca_nr"),
          "H3": power("prior", metric, "rate_h3")}
    for h, sign in (("H1", 1), ("H2", -1), ("H3", 1)):
        r = res[h]
        r["p_holm"], r["gate_power"] = adj[h], pw[h]
        lo, hi = r["sequence_ci"]
        seq_ok = lo > 0 if sign > 0 else hi < 0
        if h in ("H1", "H3") and gate["H1_H3_stopped"]:
            reading = "stopped (gate G0 failed)"
        elif r["p_holm"] < 0.05 and seq_ok and not (h in ("H1", "H3") and gate["readings_capped_inconclusive"]):
            reading = "supported"
        elif h in ("H1", "H3") and gate["readings_capped_inconclusive"]:
            reading = "inconclusive (no metric passed the false-positive gate)"
        elif pw[h] >= 0.8:
            reading = "not supported, informative"
        else:
            reading = "inconclusive"
        r["reading"] = reading if args.set == "pool" else f"(development set, descriptive) {reading}"

    # ---- secondary
    sec = {}
    s = sc[(sc.objective == "cca_nr") & (sc.target == "prior") & (sc.metric == metric)]
    piv = s.pivot_table(index="key", columns="lag", values="corrected")
    if 480 in piv and all(l in piv for l in (16, 30, 60, 120)):
        u = (piv[480] - piv[[16, 30, 60, 120]].max(1)).rename("u").to_frame().join(info)
        m = u.groupby("subject")["u"].mean()
        sec["S1_inverted_u"] = {"mouse_mean": float(m.mean()), "n_mice": int(len(m)),
                                "p_less": float(wilcoxon(m.to_numpy(), alternative="less").pvalue)}
        # post hoc (4 December): the maximum of four noisy values exceeds a fifth by construction; the mean does not
        u2 = (piv[480] - piv[[16, 30, 60, 120]].mean(1)).rename("u").to_frame().join(info)
        m2 = u2.groupby("subject")["u"].mean()
        sec["S1_mean_post_hoc"] = {"mouse_mean": float(m2.mean()), "mouse_median": float(m2.median()),
                                   "n_mice": int(len(m2)),
                                   "p_less": float(wilcoxon(m2.to_numpy(), alternative="less").pvalue)}
    for tgt in ("block_resid", "hist6"):
        d = cs[(cs.target == tgt) & (cs.metric == metric)]
        sec[f"S2_{tgt}"] = test(d, "cca_nr", +1, rng)
    reg = []
    for region, d in h1d.groupby("region"):
        mm = d.groupby("subject")["cca_nr"].mean()
        if len(mm) >= 10:
            reg.append({"region": region, "n_mice": int(len(mm)), "mouse_mean": float(mm.mean()),
                        "ci": boot_ci(mm.to_numpy(), rng)})
    sec["S3_regions"] = reg
    spec5 = sp[(sp.k == 5) & (sp.lag == 60)].pivot_table(index="key", columns="objective", values="value")
    bud = meta.set_index("key")[["prior_share_raw", "prior_share_nr"]].join(spec5)
    hh = h1d.set_index("key")
    for obj, share, spec in (("rrr", "prior_share_raw", "rrr"), ("cca_nr", "prior_share_nr", "rrr_nr")):
        b = (bud[share] / bud[spec]).rename("budget").to_frame().join(hh[obj]).dropna()
        rho = spearmanr(b["budget"], b[obj])
        sec[f"S4_budget_vs_slope_{obj}"] = {"rho": float(rho.statistic), "p": float(rho.pvalue), "n": int(len(b))}
    res["secondary"] = sec
    if args.set == "pool":
        res["completeness"] = completeness()
    out = ROOT / f"results_a21_{args.set}{SUF}" / "confirm.json"
    out.write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps({h: {k: res[h][k] for k in ("mouse_mean", "p", "p_holm", "reading", "sequence_ci")}
                      for h in ("H1", "H2", "H3")}, indent=1))
    log_run(cfg, f"35_confirm_A21 {args.set}", "A21 " + "; ".join(f"{h}: {res[h]['reading']}"
                                                                    for h in ("H1", "H2", "H3")))


if __name__ == "__main__":
    main()
