"""Post hoc checks from the 7 December design review (reports/design_review_2026-12-07.md).

The reviewers computed these in scratch scripts; this file reproduces the ones the course report cites, from saved
outputs and the frozen preprocessed sessions. Nothing registered is refitted. All are post hoc. Single-threaded; the
A29 check refits 30 s RRR at ranks 1 to 20 with A29's stored penalties (a few minutes per session).

Checks
  cvV       Cross-validated prior-associated variance: per-unit correlations with the prior computed in two halves of
            the session (30-bin gap), their inner product divided by the number of units, minus the mean of 100
            pseudo-session priors. Unbiased under the null (in-sample summed squared correlations are not); in the
            same budget units as A41's V_prior_share. Session-bootstrap 95% interval of the median.
  ed50      Probit dose-response of A41 per-plant detection (exceeds the 95th null percentile) on log planted share:
            the 50% point per method with a session-bootstrap interval; the ratio of the 30 s 50% point to the
            median prior-associated variance (converted to planted-share units by the median measured V per planted
            share), bootstrapped over sessions and over independent block sequences.
  p2inv     Observed registered P2 (pseudo-corrected prior score at 30 s minus 0.5 s, d = 5) against planted P2 in A41
            (rrr_30s_corrected minus rrr_0.5s_corrected), per session, mouse means, one-sided Wilcoxon (observed
            below planted), at each planted share; also per plant replicate.
  a29null   Null entry rate of A29 stage 2's criterion (first of three consecutive ranks 1 to 20 at which the 30 s
            subspace's prior score exceeds the 95th null percentile): each of 100 pseudo-priors is treated as real
            against the other 99.
  fullpop   A41's plants (same targets, loadings, amplitudes, 50 nulls) decoded from the whole population: ridge on
            all units' pre-stimulus windows, z-scored once with the planted session's bin statistics, centred (not
            rescaled) within folds. NOT INTERPRETABLE, kept as a record: with nothing planted the null scores are
            strongly negative (51 features, slow targets, contiguous folds), and planted targets score far below
            their nulls. A plant adds a continuous copy of the target to units that rarely fire, so any decoder that
            standardises units within folds (the scratch version, and the registered Lasso gate decoder, checked by
            hand on one session: -3.1 at 0.2% against a null median of 0.008) turns their rare held-out spikes into
            extreme values. No full-population planting curve is cited.
  derived   A29: probability of at least A29's saved number of real entries (results/a29/stage2.json) at the null
            entry rate. Prior-associated variance estimates converted to planted-share units with the median
            measured V per planted share (ed50).

Output: results/design_review_2026-12-07/summary.json and per-check CSVs.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import glob  # noqa: E402
import hashlib  # noqa: E402
import importlib.util  # noqa: E402
import json  # noqa: E402
import sys  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import stats  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
os.chdir(ROOT)
from pns import predsim_ext as px  # noqa: E402
from pns.analysis import paired_null_diff  # noqa: E402
from pns.config import load_config, load_frozen  # noqa: E402
from pns.decode import r2_cv  # noqa: E402
from pns.lagged import contiguous_folds  # noqa: E402
from pns.pipeline import _trial_targets, session_S, window_S  # noqa: E402
from pns.prior import bayes_optimal_prior, pseudo_sides  # noqa: E402
from pns.rrr import fit_rrr  # noqa: E402
from pns.runner import load_npz  # noqa: E402
from pns.transform import ZScore, sqrt_counts  # noqa: E402

_spec = importlib.util.spec_from_file_location("a41", ROOT / "scripts" / "69_a41_calibrated.py")
a41 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(a41)

OUT = ROOT / "results" / "design_review_2026-12-07"
CFG = load_config(ROOT / "config.yaml")
EIDS = [s["eid"] for s in load_frozen(CFG)["sessions"]]
SUBJ = {s["eid"]: s["subject"] for s in load_frozen(CFG)["sessions"]}


def sequences():
    """Block-sequence identity: sessions whose first 400 stimulus sides are identical share a sequence."""
    seq = {}
    for e in EIDS:
        z = np.load(ROOT / "data" / "interim" / f"{e}.npz", allow_pickle=True)
        seq[e] = hashlib.sha1(np.asarray(z["side"], np.int8)[:400].tobytes()).hexdigest()[:10]
    return pd.Series(seq, name="seq")


def boot_median(v, n=20000, seed=20261207):
    rng = np.random.default_rng(seed)
    b = np.array([np.median(rng.choice(v, len(v))) for _ in range(n)])
    return [float(x) for x in np.percentile(b, [2.5, 97.5])]


# ------------------------------------------------------------------ cvV
def check_cvv():
    rows = []
    for eid in EIDS:
        pre = a41.load_pre(eid)
        S = sqrt_counts(pre["counts"])
        k, ok_t, inb = px.bin_trial_index(pre)
        idx = np.where(inb)[0]
        h = len(idx) // 2
        halves = [idx[:h - 30], idx[h + 30:]]
        rng = np.random.default_rng(7)
        yn = bayes_optimal_prior(np.stack([pseudo_sides(len(pre["side"]), rng)[1] for _ in range(100)]))

        def rvec(y, ii):
            Z = S[ii]
            Z = (Z - Z.mean(0)) / np.maximum(Z.std(0), 1e-6)
            x = np.asarray(y, float)[ok_t][k[ii]]
            x = (x - x.mean()) / x.std()
            return Z.T @ x / len(x)

        p = S.shape[1]
        vr = float(rvec(pre["prior"], halves[0]) @ rvec(pre["prior"], halves[1]) / p)
        vn = np.array([rvec(y, halves[0]) @ rvec(y, halves[1]) / p for y in yn])
        rows.append({"eid": eid, "subject": SUBJ[eid], "cvV_real": vr, "null_mean": float(vn.mean()),
                     "null_sd": float(vn.std()), "p_session": float(np.mean(vn >= vr)), "cvV": vr - float(vn.mean())})
        print("cvV", eid[:8], round(rows[-1]["cvV"], 5), flush=True)
    d = pd.DataFrame(rows)
    d.to_csv(OUT / "cvV_sessions.csv", index=False)
    v = d.cvV.to_numpy()
    return {"median": float(np.median(v)), "mean": float(v.mean()), "boot95_median": boot_median(v),
            "n_positive": int((v > 0).sum()), "n_session_p_lt_0.05": int((d.p_session < 0.05).sum()), "n": len(v),
            "median_null_sd": float(d.null_sd.median())}


# ------------------------------------------------------------------ ed50
def check_ed50(seq):
    import statsmodels.api as sm
    c = pd.read_csv(ROOT / "results_sim/a41/plant_cells.csv")
    c = c[c.share > 0].copy()
    c["ls"] = np.log10(c.share)
    vp = pd.read_csv(ROOT / "results_sim/a41/params.csv").set_index("eid").V_prior_share
    eids = c.eid.unique()
    rng = np.random.default_rng(2)

    def ed50(d, col):
        X = sm.add_constant(d.ls.values)
        try:
            a, b = sm.GLM(d[col].astype(float).values, X,
                          family=sm.families.Binomial(link=sm.families.links.Probit())).fit().params
            return float(10 ** (-a / b))
        except Exception:
            return np.nan

    out = {}
    for col in ("rrr_30s_exceeds", "rrr_0.5s_exceeds", "pca_exceeds", "oracle_dir_exceeds"):
        bs = [ed50(pd.concat([c[c.eid == k] for k in rng.choice(eids, len(eids))]), col) for _ in range(400)]
        out[col] = {"ed50_share": ed50(c, col), "boot95": [float(np.nanquantile(bs, q)) for q in (0.025, 0.975)]}
    ratio_vs = float((c.V_planted_share / c.share).median())
    out["median_V_per_planted_share"] = ratio_vs
    out["prior_V_median_in_share_units"] = float(vp.median() / ratio_vs)

    def ratio(ks):
        d = pd.concat([c[c.eid == k] for k in ks])
        rr = (d.V_planted_share / d.share).median()
        return ed50(d, "rrr_30s_exceeds") / (vp.loc[ks].median() / rr)

    out["ratio_ed50_30s_to_prior"] = ratio(eids)
    sq = seq.loc[eids]
    for lab, draw in (("session", lambda: rng.choice(eids, len(eids))),
                      ("sequence", lambda: np.concatenate([sq.index[sq == s].values
                                                           for s in rng.choice(sq.unique(), sq.nunique())]))):
        R = np.array([ratio(draw()) for _ in range(400)])
        R = np.where(R > 0, R, np.inf)          # a non-positive median prior V makes the ratio unbounded
        out[f"ratio_boot_{lab}"] = [float(np.quantile(R, q, method="inverted_cdf")) for q in (0.025, 0.5, 0.975)]
        out[f"ratio_boot_{lab}_share_unbounded"] = float(np.mean(~np.isfinite(R)))
    out["n_sequences"] = int(sq.nunique())
    return out


# ------------------------------------------------------------------ p2inv
def check_p2inv():
    real = pd.concat([pd.read_parquet(f) for f in glob.glob(str(ROOT / "results/decoding/*_d5.pqt"))])
    null = pd.concat([pd.read_parquet(f) for f in glob.glob(str(ROOT / "results/null/*_d5.pqt"))])
    obs = paired_null_diff(real, null, "prior", "rrr_60", "rrr_1").set_index("eid").corrected
    c = pd.read_csv(ROOT / "results_sim/a41/plant_cells.csv")
    c["p2_planted"] = c.rrr_30s_corrected - c["rrr_0.5s_corrected"]
    out, rows = {}, []
    for share, g in c.groupby("share"):
        pl = g.groupby("eid").p2_planted.mean()
        d = (obs - pl).dropna()
        m = d.groupby(d.index.map(SUBJ)).mean()
        reps = []
        for r, gr in g.groupby("rep"):
            dr = (obs - gr.set_index("eid").p2_planted).dropna()
            mr = dr.groupby(dr.index.map(SUBJ)).mean()
            reps.append(float(stats.wilcoxon(mr, alternative="less").pvalue))
        out[str(share)] = {"mouse_median_obs_minus_planted": float(m.median()), "mice_negative": int((m < 0).sum()),
                           "n_mice": int(len(m)), "p_less": float(stats.wilcoxon(m, alternative="less").pvalue),
                           "p_less_per_replicate": reps, "median_planted_p2": float(pl.median())}
        rows += [{"share": share, "eid": e, "obs": obs[e], "planted": pl[e]} for e in pl.index]
    pd.DataFrame(rows).to_csv(OUT / "p2inv_sessions.csv", index=False)
    out["observed_mouse_median"] = float(obs.groupby(obs.index.map(SUBJ)).mean().median())
    return out


# ------------------------------------------------------------------ a29null
def check_a29null():
    rows = []
    for eid in EIDS:
        pre = load_npz(ROOT / "data" / "interim" / f"{eid}.npz")
        S = session_S(pre)
        valid = np.asarray(pre["valid"], bool)
        p = S.shape[1]
        _, tr, _ = _trial_targets(pre, CFG)["prior"]
        folds = contiguous_folds(len(tr), 5)
        rng = np.random.default_rng(12345)
        yn = bayes_optimal_prior(np.stack([pseudo_sides(len(pre["side"]), rng)[1] for _ in range(100)]))
        Y = np.column_stack([pre["prior"][tr], yn[:, tr].T])
        W = window_S(pre, "pre_stim")
        ds = [d for d in range(1, 21) if d < p]
        sc = []
        for d in ds:
            js = json.loads((ROOT / "results" / "a29" / "stage2" / f"{eid}_d{d}.json").read_text())
            f, zs = fit_rrr(S, 60, d, js["alpha"], valid)
            sc.append(r2_cv(zs.transform(W)[tr] @ f.Vin, Y, folds, 1.0))
        sc = np.array(sc)

        def entry(col, others):
            above = sc[:, col] > np.quantile(sc[:, others], 0.95, axis=1)
            for j in range(len(ds) - 2):
                if above[j:j + 3].all():
                    return ds[j]
            return 0

        real = entry(0, list(range(1, 101)))
        nulls = [entry(c, [k for k in range(1, 101) if k != c]) for c in range(1, 101)]
        rows.append({"eid": eid, "real_entry_rank": real, "null_entry_rate": float(np.mean(np.array(nulls) > 0))})
        print("a29null", rows[-1], flush=True)
    d = pd.DataFrame(rows)
    d.to_csv(OUT / "a29null_sessions.csv", index=False)
    rate = float(d.null_entry_rate.mean())
    n_real = int((d.real_entry_rank > 0).sum())
    return {"mean_null_entry_rate": rate, "real_entries": n_real, "n": len(d),
            "binom_p_ge_real": float(stats.binom.sf(n_real - 1, len(d), rate))}


# ------------------------------------------------------------------ fullpop
FP_SHARES = (0.0, 0.0005, 0.001, 0.002, 0.005, 0.01)


def ridge_centred(F, Y, folds, alpha):
    sse = np.zeros(Y.shape[1])
    sst = np.zeros(Y.shape[1])
    for a, b in folds:
        m, ym = F[a].mean(0), Y[a].mean(0)
        Xa, Xb = F[a] - m, F[b] - m
        B = np.linalg.solve(Xa.T @ Xa + alpha * np.eye(Xa.shape[1]), Xa.T @ (Y[a] - ym))
        sse += np.sum((Y[b] - (Xb @ B + ym)) ** 2, 0)
        sst += np.sum((Y[b] - ym) ** 2, 0)
    return 1 - sse / sst


def check_fullpop():
    rows = []
    ra = CFG["decode"]["ridge_alpha"]
    for eid in EIDS:
        pre, y_null, plants = a41.plant_inputs(eid, CFG)
        S0, W0 = sqrt_counts(pre["counts"]), sqrt_counts(pre["win_pre_stim"])
        valid = np.asarray(pre["valid"], bool)
        tot = float(np.sum(np.var(S0[valid], 0)))
        _, tr, _ = _trial_targets(pre, CFG)["prior"]
        folds = contiguous_folds(len(tr), CFG["cv"]["n_folds"])
        zs = ZScore.fit(S0[valid])
        sc = ridge_centred(zs.transform(W0)[tr], np.column_stack([pre["prior"][tr], y_null[:, tr].T]), folds, ra)
        rows.append({"eid": eid, "target": "real_prior", "share": np.nan, "rep": -1,
                     "corrected": float(sc[0] - np.median(sc[1:])),
                     "exceeds": bool(sc[0] > np.quantile(sc[1:], 0.95))})
        for share in FP_SHARES:
            for r, (y, u) in enumerate(plants):
                yb = px.bins_from_trials(pre, y)
                mu = yb[valid].mean()
                a = np.sqrt(share * tot / np.var(yb[valid])) if share > 0 else 0.0
                S2, W2 = S0 + a * np.outer(yb - mu, u), W0 + a * np.outer(y - mu, u)   # A41's plant, unchanged
                z2 = ZScore.fit(S2[valid])
                s = ridge_centred(z2.transform(W2)[tr], np.column_stack([y[tr], y_null[:, tr].T]), folds, ra)
                rows.append({"eid": eid, "target": "plant", "share": share, "rep": r,
                             "corrected": float(s[0] - np.median(s[1:])),
                             "exceeds": bool(s[0] > np.quantile(s[1:], 0.95))})
        print("fullpop", eid[:8], round(rows[-len(FP_SHARES) * 3 - 1]["corrected"], 4), flush=True)
    d = pd.DataFrame(rows)
    d.to_csv(OUT / "fullpop_cells.csv", index=False)
    pl = d[d.target == "plant"]
    maj = pl.groupby(["share", "eid"]).exceeds.sum().ge(2).groupby("share").sum()
    med = pl.groupby(["share", "eid"]).corrected.mean().groupby("share").median()
    rp = d[d.target == "real_prior"]
    c = pd.read_csv(ROOT / "results_sim/a41/plant_cells.csv")
    sub = c.groupby(["share", "eid"]).rrr_30s_exceeds.sum().ge(2).groupby("share").sum()
    orc = c.groupby(["share", "eid"]).oracle_dir_exceeds.sum().ge(2).groupby("share").sum()
    return {"majority_sessions_fullpop": {str(k): int(v) for k, v in maj.items()},
            "majority_sessions_rrr30s_a41": {str(k): int(v) for k, v in sub.items()},
            "majority_sessions_oracle_a41": {str(k): int(v) for k, v in orc.items()},
            "median_corrected_fullpop": {str(k): float(v) for k, v in med.items()},
            "real_prior_median_corrected": float(rp.corrected.median()),
            "real_prior_sessions_exceeding": int(rp.exceeds.sum()), "n": int(len(rp))}


def derived(res):
    a29 = json.loads((ROOT / "results/a29/stage2.json").read_text())["prior"]["entry_ranks"]
    n_obs = int(sum(r["d_obs"] < 21 for r in a29))
    rate = res["a29null"]["mean_null_entry_rate"]
    k = res["ed50"]["median_V_per_planted_share"]
    pv = json.loads((ROOT / "results/audit_2026-12-07/summary.json").read_text())["priorV"]
    cv = res["cvV"]
    conv = lambda x: float(x / k)  # noqa: E731
    return {"a29_saved_real_entries": n_obs, "a29_n": len(a29),
            "a29_binom_p_ge_saved": float(stats.binom.sf(n_obs - 1, len(a29), rate)),
            "V_per_planted_share": k,
            "insample_median_share_units": conv(pv["median"]),
            "insample_boot95_share_units": [conv(x) for x in pv["boot95_median"]],
            "cv_median_share_units": conv(cv["median"]),
            "cv_boot95_share_units": [conv(x) for x in cv["boot95_median"]],
            "ed50_30s_over_cv_median": float(res["ed50"]["rrr_30s_exceeds"]["ed50_share"] / conv(cv["median"])),
            "ed50_30s_over_cv_upper": float(res["ed50"]["rrr_30s_exceeds"]["ed50_share"]
                                            / conv(cv["boot95_median"][1])),
            "p2_bound_share_over_cv_upper": float(0.005 / conv(cv["boot95_median"][1]))}


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    which = sys.argv[1:] or ["cvV", "ed50", "p2inv", "fullpop", "a29null", "derived"]
    path = OUT / "summary.json"
    res = json.loads(path.read_text()) if path.exists() else {}
    seq = sequences()
    for w in which:
        res[w] = {"cvV": check_cvv, "ed50": lambda: check_ed50(seq), "p2inv": check_p2inv,
                  "a29null": check_a29null, "fullpop": check_fullpop, "derived": lambda: derived(res)}[w]()
        path.write_text(json.dumps(res, indent=1, default=float))
        print(w, json.dumps(res[w], indent=1, default=float), flush=True)
