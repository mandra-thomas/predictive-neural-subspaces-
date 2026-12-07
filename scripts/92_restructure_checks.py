"""Corrections to the 7 December design-review checks (scripts/91), after the second adversarial review.

All post hoc. Supersedes, for the course report, these quantities from scripts/91:
  * the single conversion factor 1.29 between measured prior-associated variance and planted share (a median pooled
    over all planted shares, depressed by saturation at 5 to 10%; never measured for the cross-validated estimator);
  * the cross-validated estimator's scale (scripts/91 standardised each unit within each half, which reads planted
    signals at about 2.5 times their size); here units are z-scored with whole-session statistics;
  * the "P2 bound", which compared observed and planted P2 computed with different null sets and corrections and was
    driven by the 0.5 s term (the real prior's fast, stimulus-memory part, which plants lack).

Checks
  calib     For each session, each of A41's three plants (same latents, loadings and amplitude rule) is added at
            planted shares 0.2%, 0.5% and 1%; the increase of each estimator over the same plant at share 0, divided
            by the share, is the estimator's response per unit planted share. The session's factor is the median over
            plants and shares. Estimators: in-sample (pns.predsim_ext.vshare_on / p, as A41's V_prior_share) and
            cross-validated (per-unit covariance of whole-session z-scored activity with the within-half standardised
            target, in the first and last parts of the session separated by 60 in-range bins; inner product / p).
            The real prior's value (minus the mean of 100 pseudo-priors) divided by the session's factor is its
            planted-share equivalent. Session-bootstrap interval of the median; sign test.
  bound     Real prior's corrected score in the registered 30 s and 0.5 s subspaces recomputed with A41's 50 null
            draws, decoder and correction (real minus null median), so that it is comparable with A41's planted
            scores; per share, observed minus planted (mean of the three plants) per session, mouse means, one-sided
            Wilcoxon (observed below planted), per plant replicate, and an exact sign-flip test over the 5 stimulus
            sequences (smallest attainable one-sided p = 1/32). Same for P2 (30 s minus 0.5 s).
  ratio     The 50% per-plant detection share of the 30 s subspace (probit on log share, A41 cells) divided by the
            median planted-share equivalent of the prior, bootstrapped jointly over sessions and over sequences.

Output: results/restructure_2026-12-07/summary.json and CSVs. Single-threaded; a few minutes.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import hashlib  # noqa: E402
import importlib.util  # noqa: E402
import itertools  # noqa: E402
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
from pns.config import load_config, load_frozen  # noqa: E402
from pns.decode import r2_cv  # noqa: E402
from pns.lagged import contiguous_folds  # noqa: E402
from pns.pipeline import _trial_targets, window_S  # noqa: E402
from pns.prior import bayes_optimal_prior, pseudo_sides  # noqa: E402
from pns.transform import ZScore, sqrt_counts  # noqa: E402

_spec = importlib.util.spec_from_file_location("a41", ROOT / "scripts" / "69_a41_calibrated.py")
a41 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(a41)

OUT = ROOT / "results" / "restructure_2026-12-07"
CFG = load_config(ROOT / "config.yaml")
EIDS = [s["eid"] for s in load_frozen(CFG)["sessions"]]
SUBJ = {s["eid"]: s["subject"] for s in load_frozen(CFG)["sessions"]}
CAL_SHARES = (0.002, 0.005, 0.01)
GAP = 30   # bins dropped on each side of the midpoint (60 in-range bins between the halves)


def sequences():
    seq = {}
    for e in EIDS:
        z = np.load(ROOT / "data" / "interim" / f"{e}.npz", allow_pickle=True)
        seq[e] = hashlib.sha1(np.asarray(z["side"], np.int8)[:400].tobytes()).hexdigest()[:10]
    return pd.Series(seq, name="seq")


SEQ = sequences()


def boot_median(v, n=20000, seed=20261207):
    rng = np.random.default_rng(seed)
    b = np.array([np.median(rng.choice(v, len(v))) for _ in range(n)])
    return [float(x) for x in np.percentile(b, [2.5, 97.5])]


def signflip_less(x):
    """Exact one-sided sign-flip p for mean(x) < 0."""
    x = np.asarray(x, float)
    obs = x.mean()
    m = np.array([np.mean(x * np.array(s)) for s in itertools.product((1, -1), repeat=len(x))])
    return float(np.mean(m <= obs))


# ------------------------------------------------------------------ estimators
class Estimators:
    def __init__(self, pre):
        self.k, self.ok_t, self.inb = px.bin_trial_index(pre)
        idx = np.where(self.inb)[0]
        h = len(idx) // 2
        self.halves = [idx[:h - GAP], idx[h + GAP:]]

    def _x(self, y, ii):
        x = np.asarray(y, float)[self.ok_t][self.k[ii]]
        return (x - x.mean()) / x.std()

    def _ins(self, S, y):
        """Equals pns.predsim_ext.vshare_on(S, y, pre) / p (checked in check_calib)."""
        Z = np.asarray(S, float)[self.inb]
        Z = (Z - Z.mean(0)) / np.maximum(Z.std(0), 1e-6)
        x = self._x(y, np.where(self.inb)[0])
        r = Z.T @ x / len(x)
        return float(np.sum(r ** 2)) / S.shape[1]

    def cv(self, S, y):
        Zall = np.asarray(S, float)[self.inb]
        mu, sd = Zall.mean(0), np.maximum(Zall.std(0), 1e-6)
        r = []
        for ii in self.halves:
            Z = (np.asarray(S, float)[ii] - mu) / sd
            x = self._x(y, ii)
            r.append(Z.T @ x / len(x))
        return float(r[0] @ r[1]) / S.shape[1]


def check_calib():
    prm = pd.read_csv(ROOT / "results_sim/a41/params.csv").set_index("eid")
    rows = []
    for eid in EIDS:
        pre, _, plants = a41.plant_inputs(eid, CFG)
        S0 = sqrt_counts(pre["counts"])
        valid = np.asarray(pre["valid"], bool)
        tot = float(np.sum(np.var(S0[valid], 0)))
        est = Estimators(pre)
        assert np.isclose(est._ins(S0, pre["prior"]), px.vshare_on(S0, pre["prior"], pre) / S0.shape[1])
        resp = {"ins": [], "cv": []}
        for y, u in plants:
            yb = px.bins_from_trials(pre, y)
            mu = yb[valid].mean()
            base = {"ins": est._ins(S0, y), "cv": est.cv(S0, y)}
            for share in CAL_SHARES:
                a = np.sqrt(share * tot / np.var(yb[valid]))
                S2 = S0 + a * np.outer(yb - mu, u)
                resp["ins"].append((est._ins(S2, y) - base["ins"]) / share)
                resp["cv"].append((est.cv(S2, y) - base["cv"]) / share)
        rng = np.random.default_rng(7)
        yn = bayes_optimal_prior(np.stack([pseudo_sides(len(pre["side"]), rng)[1] for _ in range(100)]))
        cvn = np.array([est.cv(S0, q) for q in yn])
        cv_real = est.cv(S0, pre["prior"]) - float(cvn.mean())
        ins_real = float(prm.loc[eid, "V_prior_share"])            # A41's pre-specified estimate (40 nulls)
        r = {"eid": eid, "subject": SUBJ[eid], "seq": SEQ[eid],
             "k_ins": float(np.median(resp["ins"])), "k_cv": float(np.median(resp["cv"])),
             "k_ins_iqr": [float(x) for x in np.percentile(resp["ins"], [25, 75])],
             "k_cv_iqr": [float(x) for x in np.percentile(resp["cv"], [25, 75])],
             "V_ins": ins_real, "V_cv": cv_real, "cv_null_sd": float(cvn.std()),
             "cv_p": float((1 + np.sum(cvn >= cv_real + cvn.mean())) / (1 + len(cvn)))}
        r["eq_ins"] = r["V_ins"] / r["k_ins"]
        r["eq_cv"] = r["V_cv"] / r["k_cv"]
        r["cv_null_sd_eq"] = r["cv_null_sd"] / r["k_cv"]
        rows.append(r)
        print("calib", eid[:8], {k: round(v, 5) for k, v in r.items() if isinstance(v, float)}, flush=True)
    d = pd.DataFrame(rows)
    d.drop(columns=["k_ins_iqr", "k_cv_iqr"]).to_csv(OUT / "calib_sessions.csv", index=False)
    out = {"median_k_ins": float(d.k_ins.median()), "median_k_cv": float(d.k_cv.median()),
           "range_k_ins": [float(d.k_ins.min()), float(d.k_ins.max())],
           "range_k_cv": [float(d.k_cv.min()), float(d.k_cv.max())]}
    for nm in ("ins", "cv"):
        v = d[f"V_{nm}"].to_numpy()
        e = d[f"eq_{nm}"].to_numpy()
        out[nm] = {"median_V": float(np.median(v)), "boot95_V": boot_median(v),
                   "median_eq": float(np.median(e)), "boot95_eq": boot_median(e),
                   "n_positive": int((v > 0).sum()), "n": len(v),
                   "sign_test_p": float(stats.binomtest(int((v > 0).sum()), len(v), 0.5, "greater").pvalue)}
    out["cv"]["n_session_p_lt_0.05"] = int((d.cv_p < 0.05).sum())
    out["cv"]["median_null_sd_V"] = float(d.cv_null_sd.median())
    out["cv"]["median_null_sd_eq"] = float(d.cv_null_sd_eq.median())
    return out


# ------------------------------------------------------------------ bound
def check_bound():
    rows = []
    ra = CFG["decode"]["ridge_alpha"]
    for eid in EIDS:
        pre, y_null, _ = a41.plant_inputs(eid, CFG)
        fits = dict(np.load(ROOT / f"results/subspaces/{eid}_d5.npz", allow_pickle=True))
        _, tr, _ = _trial_targets(pre, CFG)["prior"]
        folds = contiguous_folds(len(tr), CFG["cv"]["n_folds"])
        Wz = ZScore(fits["z_mu"], fits["z_sd"]).transform(window_S(pre, "pre_stim"))[tr]
        r = {"eid": eid, "subject": SUBJ[eid], "seq": SEQ[eid]}
        for lag, nm in ((60, "30s"), (1, "0.5s")):
            sc = r2_cv(Wz @ fits[f"Vin_full_{lag}"], np.column_stack([pre["prior"][tr], y_null[:, tr].T]), folds, ra)
            r[f"obs_{nm}"] = float(sc[0] - np.median(sc[1:]))
        r["obs_p2"] = r["obs_30s"] - r["obs_0.5s"]
        rows.append(r)
    obs = pd.DataFrame(rows).set_index("eid")
    c = pd.read_csv(ROOT / "results_sim/a41/plant_cells.csv")
    c["p2"] = c.rrr_30s_corrected - c["rrr_0.5s_corrected"]
    cols = {"30s": "rrr_30s_corrected", "0.5s": "rrr_0.5s_corrected", "p2": "p2"}
    out, long = {}, []
    for share, g in c.groupby("share"):
        res = {}
        for nm, col in cols.items():
            pl = g.groupby("eid")[col].mean()
            d = obs[f"obs_{nm}"] - pl
            m = d.groupby(obs.subject).mean()
            s = d.groupby(obs.seq).mean()
            reps = []
            for _, gr in g.groupby("rep"):
                dr = obs[f"obs_{nm}"] - gr.set_index("eid")[col]
                reps.append(float(stats.wilcoxon(dr.groupby(obs.subject).mean(), alternative="less").pvalue))
            res[nm] = {"mouse_median_obs_minus_planted": float(m.median()), "mice_negative": int((m < 0).sum()),
                       "n_mice": int(len(m)), "p_mouse_less": float(stats.wilcoxon(m, alternative="less").pvalue),
                       "p_per_replicate": reps, "sequences_negative": int((s < 0).sum()),
                       "p_sequence_signflip_less": signflip_less(s.to_numpy()),
                       "median_planted": float(pl.median())}
            long += [{"share": share, "measure": nm, "eid": e, "obs": obs.loc[e, f"obs_{nm}"], "planted": pl[e]}
                     for e in pl.index]
        out[str(share)] = res
    pd.DataFrame(long).to_csv(OUT / "bound_sessions.csv", index=False)
    obs.to_csv(OUT / "bound_observed.csv")
    out["observed_mouse_mean"] = {nm: float(obs[f"obs_{nm}"].groupby(obs.subject).mean().median())
                                  for nm in cols}
    return out


# ------------------------------------------------------------------ ratio
def check_ratio(cal):
    import statsmodels.api as sm
    c = pd.read_csv(ROOT / "results_sim/a41/plant_cells.csv")
    c = c[c.share > 0].copy()
    c["ls"] = np.log10(c.share)
    d = pd.read_csv(OUT / "calib_sessions.csv").set_index("eid")

    def ed50(dd):
        X = sm.add_constant(dd.ls.values)
        a, b = sm.GLM(dd.rrr_30s_exceeds.astype(float).values, X,
                      family=sm.families.Binomial(link=sm.families.links.Probit())).fit().params
        return float(10 ** (-a / b))

    e_all = ed50(c)
    out = {"ed50_30s": e_all}
    rng = np.random.default_rng(3)
    eids = np.array(EIDS)
    sq = SEQ.loc[eids]
    for nm in ("ins", "cv"):
        out[f"ratio_{nm}"] = e_all / float(d[f"eq_{nm}"].median())
        for lab, draw in (("session", lambda: rng.choice(eids, len(eids))),
                          ("sequence", lambda: np.concatenate([sq.index[sq == s].values
                                                               for s in rng.choice(sq.unique(), sq.nunique())]))):
            R = []
            for _ in range(400):
                ks = draw()
                med = float(np.median(d.loc[ks, f"eq_{nm}"]))
                R.append(ed50(pd.concat([c[c.eid == k] for k in ks])) / med if med > 0 else np.inf)
            R = np.array(R)
            out[f"ratio_{nm}_{lab}"] = [float(np.quantile(R, q, method="inverted_cdf")) for q in (0.025, 0.5, 0.975)]
            out[f"ratio_{nm}_{lab}_share_unbounded"] = float(np.mean(~np.isfinite(R)))
    return out


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    which = sys.argv[1:] or ["calib", "bound", "ratio"]
    path = OUT / "summary.json"
    res = json.loads(path.read_text()) if path.exists() else {}
    for w in which:
        res[w] = {"calib": check_calib, "bound": check_bound, "ratio": lambda: check_ratio(res["calib"])}[w]()
        path.write_text(json.dumps(res, indent=1, default=float))
        print(w, json.dumps(res[w], indent=1, default=float), flush=True)
