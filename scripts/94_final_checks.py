"""Final consistency checks for the course report (post hoc, 7 December). No new experiment: every check reads saved
results and recomputes a summary that the report quotes, so that each quoted number has a saved source.

Checks
  pool      Confirmatory-pool sessions on the 5 registered stimulus sequences, counted over the 161 analysed sessions
            (sessions with outputs in results_a21_pool/sessions), with the same hash of the first 400 sides as
            scripts/93 check_pool_overlap (which counted the 162 sessions listed before exclusions).
  gate      A21 simulation gate, H1 test, selected decoder D1, CCA after nuisance removal: rejection rate for every
            simulated condition at alpha 0.05/3 (the gate's power level) and at 0.05 (its false-positive level), with
            10,000 resamples of 74 pseudo-mice per cell (scripts/33 rejection_rate; one seed per cell), and the binomial
            Monte Carlo standard error. The saved gate run (results_a21_sim/gate_rates.csv, 1,000 resamples from one
            shared stream) reports prior conditions only at 0.05/3 and no-prior conditions only at 0.05; it is the run
            the gate's pre-set rules were applied to and is reported alongside.
  psid      Supervised PSID (sup_all) on the registered recordings: mouse-median null percentiles (one minus the
            per-session null p, averaged within mouse) by target, and paired two-sided Wilcoxon tests over mice of
            prior minus each other target on that scale, with the numbers of mice higher, lower and tied.
  floor     Detection curve with a false-positive floor (post hoc robustness check). The A41 per-plant detection
            indicator is modelled as P(share) = g + (1 - g) * Phi(a + b log10 share), with g fixed at the detection
            rule's null rate under exchangeability (results/audit_2026-12-07/summary.json, about 0.066), fitted by
            maximum likelihood on shares > 0, for 30 s RRR, 0.5 s RRR and PCA. Reports the share at which P = 0.5, the
            fitted P at the prior's planted-share equivalents (scripts/92), and session-bootstrap intervals. The
            unfloored probit (scripts/92, 93) is refitted for comparison.
  nullexc   Zero-share (nothing injected) per-plant exceedance counts by method, exact binomial tests against the rule's
            null rate, and Fisher's exact test between the 30 s subspace and PCA. Exchangeability: at share 0 each
            plant is the block prior of a fresh pseudo-session (scripts/69 plant_inputs) scored by the same decoder
            against 50 pseudo-priors from the same generator, so plant and null draws are exchangeable for every
            method and the expected exceedance rate is the same for all methods.
  mouse     Registered prior scores (results/stats/d5/session_scores.csv): one-sided Wilcoxon over mouse means of the
            corrected prior R^2 for each representation, and the exact sign-flip test over the 5 sequence means; the
            mouse-level test used for PSID and the conditional exclusion, applied here for comparison with the
            registered Fisher-combined secondary test.
  a31       A31 swap null restricted to the 8 stimulus sequences with at least 10 pairs (post hoc), with and without the
            20 min detrend: mean of sequence means, sequences positive, exact one-sided sign-flip p.
  fu        Follow-up values quoted in Supplement I, copied from their saved summaries: FU-A smallest one-sided p for the
            real prior over encoders at each rank; FU-B2 paired per-session comparison (30 s minus PCA plants detected)
            on full sessions (raw and z-scored shares) and half-sessions.

Output: results/final_checks_2026-12-07/summary.json
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import hashlib  # noqa: E402
import importlib.util as iu  # noqa: E402
import itertools  # noqa: E402
import json  # noqa: E402
import sys  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import optimize, stats  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
os.chdir(ROOT)
from pns.config import load_config, load_frozen  # noqa: E402

OUT = ROOT / "results" / "final_checks_2026-12-07"
CFG = load_config(ROOT / "config.yaml")
FZ = load_frozen(CFG)["sessions"]
EIDS = [s["eid"] for s in FZ]
SUBJ = {s["eid"]: s["subject"] for s in FZ}


def _hash(path):
    z = np.load(path, allow_pickle=True)
    if "side" not in z.files:
        return None
    return hashlib.sha1(np.asarray(z["side"], np.int8)[:400].tobytes()).hexdigest()[:10]


SEQ = pd.Series({e: _hash(ROOT / "data" / "interim" / f"{e}.npz") for e in EIDS})


def signflip(x, alternative="greater"):
    x = np.asarray(x, float)
    obs = x.mean()
    s = np.array([np.mean(x * np.array(sg)) for sg in itertools.product((1, -1), repeat=len(x))])
    return float(np.mean(s >= obs - 1e-12) if alternative == "greater" else np.mean(s <= obs + 1e-12))


def check_pool():
    reg = set(SEQ.values)
    analysed = sorted({f.name.split("__")[0] for f in (ROOT / "results_a21_pool" / "sessions").iterdir()})
    seqs = {}
    for e in analysed:
        for f in sorted((ROOT / "data_pool" / "interim").glob(f"{e}__*.npz")):
            h = _hash(f)
            if h is not None:
                seqs[e] = h
                break
    ps = pd.Series(seqs).dropna()
    shared = ps[ps.isin(reg)]
    return {"analysed_sessions": len(analysed), "analysed_sessions_with_sides": int(len(ps)),
            "registered_sequences_in_pool": int(len(reg & set(ps.values))),
            "analysed_sessions_on_registered_sequences": int(len(shared)),
            "per_registered_sequence": {k: int(v) for k, v in shared.value_counts().items()}}


def check_gate(n_resample=10_000):
    sp = iu.spec_from_file_location("g33", ROOT / "scripts" / "33_sim_gate_A21.py")
    g = iu.module_from_spec(sp)
    sp.loader.exec_module(g)
    g.N_RESAMPLE = n_resample
    cs = g.corrected_slopes(pd.read_parquet(ROOT / "results_a21_sim" / "sim_slopes.parquet"))
    cs = cs.copy()
    cs["cell"] = cs["cell"].fillna("null")
    saved = pd.read_csv(ROOT / "results_a21_sim" / "gate_rates.csv")
    saved["cell"] = saved["cell"].fillna("null")
    out = {"n_resample": n_resample, "n_pseudo_mice": 74, "decoder": "D1", "objective": "cca_nr"}
    for i, cell in enumerate(("nodrift", "perunit_x1", "lowrank_x1", "null", "mem1_strong", "mem6")):
        x = cs[(cs.cell == cell) & (cs.target == "prior") & (cs.metric == "D1")]["cca_nr"].to_numpy()
        r = {"n_sessions": int(np.isfinite(x).sum())}
        for lab, a in (("alpha_0.0167", 0.05 / 3), ("alpha_0.05", 0.05)):
            rate = float(g.rejection_rate(x, 74, a, np.random.default_rng(9400 + i)))
            r[lab] = rate
            r[lab + "_mc_se"] = float(np.sqrt(max(rate * (1 - rate), 1e-12) / n_resample))
        s = saved[(saved.cell == cell) & (saved.target == "prior") & (saved.metric == "D1")]
        r["saved_run"] = {"alpha": float(s.alpha.iloc[0]), "rate": float(s.rate_cca_nr.iloc[0])} if len(s) else None
        out[cell] = r
    return out


def check_psid():
    c = pd.read_csv(ROOT / "results_fu" / "psid2" / "cells.csv.gz")
    c = c[c.method == "sup_all"].copy()
    c["pct"] = 1 - c.p
    m = c.groupby(["subject", "target"]).pct.mean().unstack()
    out = {"mouse_median_percentile": {t: float(m[t].median()) for t in m.columns}, "n_mice": int(len(m))}
    for t in m.columns:
        if t == "prior":
            continue
        d = (m["prior"] - m[t]).dropna()
        out[f"prior_minus_{t}"] = {"median": float(d.median()), "n_higher": int((d > 0).sum()),
                                   "n_lower": int((d < 0).sum()), "n_tied": int((d == 0).sum()),
                                   "wilcoxon_p_two_sided": float(stats.wilcoxon(d[d != 0]).pvalue)}
    return out


def _floor_fit(y, x, g):
    def nll(t):
        p = g + (1 - g) * stats.norm.cdf(t[0] + t[1] * x)
        p = np.clip(p, 1e-9, 1 - 1e-9)
        return -np.sum(y * np.log(p) + (1 - y) * np.log(1 - p))

    r = optimize.minimize(nll, x0=np.array([1.0, 2.0]), method="Nelder-Mead",
                          options={"xatol": 1e-8, "fatol": 1e-10, "maxiter": 20000})
    return r.x


def _plain_fit(y, x):
    import statsmodels.api as sm
    return sm.GLM(y, sm.add_constant(x), family=sm.families.Binomial(link=sm.families.links.Probit())).fit().params


def check_floor(B=300):
    g = float(json.loads((ROOT / "results/audit_2026-12-07/summary.json").read_text())["fpr"]["rate_50_nulls"])
    cv = json.loads((ROOT / "results/restructure_2026-12-07/summary.json").read_text())["calib"]
    pts = {"cv_median": cv["cv"]["median_eq"], "cv_upper": cv["cv"]["boot95_eq"][1],
           "ins_median": cv["ins"]["median_eq"]}
    c = pd.read_csv(ROOT / "results_sim/a41/plant_cells.csv")
    c = c[c.share > 0].copy()
    c["ls"] = np.log10(c.share)
    out = {"floor": g, "points_planted_share": pts}
    # P = 0.5 => Phi(a + b x) = (0.5 - g) / (1 - g)
    z50 = stats.norm.ppf((0.5 - g) / (1 - g))
    rng = np.random.default_rng(94)
    eids = np.array(EIDS)
    for m in ("rrr_30s", "rrr_0.5s", "pca"):
        y = c[f"{m}_exceeds"].astype(float).to_numpy()
        a, b = _floor_fit(y, c.ls.to_numpy(), g)
        a0, b0 = _plain_fit(y, c.ls.to_numpy())
        r = {"floored_ed50": float(10 ** ((z50 - a) / b)), "plain_ed50": float(10 ** (-a0 / b0))}
        for k, v in pts.items():
            r[f"floored_p_at_{k}"] = float(g + (1 - g) * stats.norm.cdf(a + b * np.log10(v)))
            r[f"plain_p_at_{k}"] = float(stats.norm.cdf(a0 + b0 * np.log10(v)))
        E = []
        for _ in range(B):
            d = pd.concat([c[c.eid == k] for k in rng.choice(eids, len(eids))])
            aa, bb = _floor_fit(d[f"{m}_exceeds"].astype(float).to_numpy(), d.ls.to_numpy(), g)
            E.append(10 ** ((z50 - aa) / bb))
        r["floored_ed50_session_boot95"] = [float(x) for x in np.percentile(E, [2.5, 97.5])]
        out[m] = r
    return out


def _rule_null_rate():
    # P(a draw exceeds the 95th percentile of 50 exchangeable draws), numpy default percentile, by simulation
    rng = np.random.default_rng(1)
    z = rng.standard_normal((200_000, 51))
    return float(np.mean(z[:, 0] > np.percentile(z[:, 1:], 95, axis=1)))


def check_nullexc():
    g = float(json.loads((ROOT / "results/audit_2026-12-07/summary.json").read_text())["fpr"]["rate_50_nulls"])
    c = pd.read_csv(ROOT / "results_sim/a41/plant_cells.csv")
    z = c[c.share == 0]
    out = {"rule_null_rate": g, "n_plants": int(len(z))}
    for k in ("rrr_30s", "rrr_0.5s", "pca", "oracle_dir"):
        n = int(z[f"{k}_exceeds"].sum())
        out[k] = {"exceed": n, "rate": n / len(z),
                  "binom_p_two_sided_vs_rule": float(stats.binomtest(n, len(z), g).pvalue)}
    a = int(z["rrr_30s_exceeds"].sum())
    b = int(z["pca_exceeds"].sum())
    out["fisher_30s_vs_pca_p"] = float(stats.fisher_exact([[a, len(z) - a], [b, len(z) - b]]).pvalue)
    return out


def check_mouse():
    ss = pd.read_csv(ROOT / "results/stats/d5/session_scores.csv")
    out = {}
    for fs in ("rrr_1", "rrr_60", "pca", "random"):
        g = ss[(ss.feature_set == fs) & (ss.variable == "prior")].copy()
        g["subject"] = g.eid.map(SUBJ)
        g["seq"] = g.eid.map(SEQ)
        m = g.groupby("subject").corrected.mean()
        q = g.groupby("seq").corrected.mean()
        out[fs] = {"mouse_median": float(m.median()), "mice_positive": int((m > 0).sum()), "n_mice": int(len(m)),
                   "wilcoxon_p_greater": float(stats.wilcoxon(m, alternative="greater").pvalue),
                   "sequences_positive": int((q > 0).sum()), "signflip_p_greater": signflip(q.values)}
    return out


def check_a31():
    a = json.loads((ROOT / "results_a31/summary.json").read_text())
    out = {}
    for k, lab in (("p20", "detrend_20min"), ("p0", "no_detrend")):
        ps = a[k]["per_sequence"]
        v = np.array([s["mean"] for s in ps.values() if s["size"] >= 10])
        out[lab] = {"n_sequences": int(len(v)), "mean": float(v.mean()), "positive": int((v > 0).sum()),
                    "signflip_p_greater": signflip(v)}
    return out


def check_fu():
    h = json.loads((ROOT / "results_fu/history/summary.json").read_text())["real_group"]
    pr = {k: v["wilcoxon_p_greater"] for k, v in h.items() if k.startswith("prior::")}
    out = {"fu_a_min_p_prior": {}}
    for d in ("d2", "d5", "d10"):
        sub = {k: v for k, v in pr.items() if k.endswith("|" + d)}
        k = min(sub, key=sub.get)
        out["fu_a_min_p_prior"][d] = {"encoder": k, "p": float(sub[k])}
    b = json.loads((ROOT / "results_fu/b2/summary.json").read_text())
    out["fu_b2"] = {k: {kk: b[k][kk] for kk in ("standard", "matched")} for k in ("full_raw", "full_z", "half_z")}
    for k in out["fu_b2"]:
        for kk in out["fu_b2"][k]:
            out["fu_b2"][k][kk] = {x: out["fu_b2"][k][kk][x] for x in
                                   ("n_pos", "n_neg", "wilcoxon_p_greater", "steps_30s_lower",
                                    "horizon_specific_advantage")}
    return out


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    which = sys.argv[1:] or ["pool", "gate", "psid", "floor", "nullexc", "mouse", "a31", "fu"]
    path = OUT / "summary.json"
    res = json.loads(path.read_text()) if path.exists() else {}
    for w in which:
        res[w] = {"pool": check_pool, "gate": check_gate, "psid": check_psid, "floor": check_floor,
                  "nullexc": check_nullexc, "mouse": check_mouse, "a31": check_a31, "fu": check_fu}[w]()
        path.write_text(json.dumps(res, indent=1, default=float))
        print(w, json.dumps(res[w], indent=1, default=float), flush=True)
