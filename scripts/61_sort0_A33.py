"""A33 (exploratory; AMENDMENTS.md, "Follow-ups A30 to A35"): the session-time mode in the original (pre-2024)
pykilosort output of the 16 original MOs sessions.

Per session: sort-0 good units (label 1 in that sorting's metrics; MOs (Beryl) by channel; at least the registered
minimum rate over the task epoch), pooled over the session's probes, binned on the registered edges and validity mask;
the registered fit_session at d = 5 for sort 0 and for the registered (2024-05-06) data, same seed salt. Measures:
elapsed-time R^2 (30 s subspace, PCA) in both; correlation of the two slow-mode time courses (30 s windows);
amplitude trends (A13 rule) in sort 0; in informative sessions (>= 20 amplitude-stable units and >= 5 not), the
amplitude-stable subset against 40 random subsets of its size from all sort-0 units.
Writes results/a33/sessions.csv, draws.csv, summary.json.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "4")  # avoid BLAS oversubscription under joblib (no effect on results)

import importlib.util
import json

import numpy as np
import pandas as pd
from scipy.stats import binomtest

from pns.a25 import draws, subset
from pns.binning import bin_spikes
from pns.config import ROOT, load_config, load_frozen, session_seed
from pns.decode import r2_cv
from pns.lagged import chunk_folds
from pns.pipeline import fit_session, session_S
from pns.runner import load_npz, log_run
from pns.slowmode import slow_mode, window_edges
from pns.transform import ZScore

OUT = ROOT / "results" / "a33"
LAG = 60
N_DRAWS = 40


def _mod(name, file):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


B13 = _mod("b13", "13_build_A13.py")


def fit_scores(pre, cfg, rng):
    fits, *_ = fit_session(pre, cfg, 5, rng)
    Z = ZScore(fits["z_mu"], fits["z_sd"]).transform(session_S(pre))
    e = pre["edges"]
    y = 0.5 * (e[:-1] + e[1:]) - e[0]
    ok = np.flatnonzero(np.asarray(pre["valid"], bool))
    folds = chunk_folds(len(ok), cfg["cv"]["n_chunks_continuous"], cfg["cv"]["n_folds"], cfg["cv"]["embargo_bins"])
    sc = {name: float(r2_cv(Z[ok] @ V, y[ok], folds, cfg["decode"]["ridge_alpha"]))
          for name, V in ((f"rrr_{LAG}", fits[f"Vin_full_{LAG}"]), ("pca", fits["V_pca"]))}
    return fits, sc


def sort0_units(rows, region, pre, cfg):
    from iblatlas.regions import BrainRegions
    br = BrainRegions()
    T, I, A, off = [], [], [], 0
    for _, r in rows.iterrows():
        met = pd.read_parquet(r["clusters.metrics.pqt"])
        ch = np.load(r["clusters.channels.npy"])
        acr = br.id2acronym(np.load(r["channels.brainLocationIds_ccf_2017.npy"])[ch], mapping="Beryl")
        good = np.flatnonzero((met.label.to_numpy() == 1) & (acr == region))
        t, c, a = (np.load(r[f]) for f in ("spikes.times.npy", "spikes.clusters.npy", "spikes.amps.npy"))
        keep = np.isin(c, good)
        remap = -np.ones(len(ch), np.int64)
        remap[good] = off + np.arange(len(good))
        T.append(t[keep]), I.append(remap[c[keep]]), A.append(a[keep])
        off += len(good)
    t, idx, amp = np.concatenate(T), np.concatenate(I), np.concatenate(A)
    o = np.argsort(t, kind="stable")
    t, idx, amp = t[o], idx[o], amp[o]
    e = pre["edges"]
    counts = bin_spikes(t, idx, off, e)
    keep = counts.sum(0) / (e[-1] - e[0]) >= cfg["binning"]["min_rate_hz"]
    new = -np.ones(off, np.int64)
    new[np.flatnonzero(keep)] = np.arange(keep.sum())
    m = keep[idx]
    q = {k: v for k, v in pre.items() if not k.startswith("win_") and k not in ("S_resid", "unit_keep")}
    q["counts"] = counts[:, keep]
    return q, t[m], new[idx[m]], amp[m]


def main():
    cfg = load_config()
    OUT.mkdir(parents=True, exist_ok=True)
    fz = load_frozen(cfg)
    inv = pd.read_csv(ROOT / "data" / "meta" / "sort0_inventory.csv")
    rows, drows = [], []
    for s in fz["sessions"]:
        e = s["eid"]
        r = inv[(inv.eid == e)]
        if len(r) == 0 or not r.ok.all():
            rows.append({"eid": e, "subject": s["subject"], "available": False})
            continue
        pre = load_npz(ROOT / "data" / "interim" / f"{e}.npz")
        q, ut, ui, ua = sort0_units(r, fz["region"], pre, cfg)
        p0 = q["counts"].shape[1]
        rec = {"eid": e, "subject": s["subject"], "available": True, "p_registered": int(pre["counts"].shape[1]),
               "p_sort0": int(p0)}
        if p0 <= 5:
            rows.append({**rec, "too_few_units": True})
            continue
        fr, scr = fit_scores(pre, cfg, np.random.default_rng(session_seed(e, cfg["seed"], "a33")))
        f0, sc0 = fit_scores(q, cfg, np.random.default_rng(session_seed(e, cfg["seed"], "a33")))
        swr, _, _ = slow_mode(pre, fr, session_S(pre), LAG)
        sw0, _, _ = slow_mode(q, f0, session_S(q), LAG)
        ok = np.isfinite(swr) & np.isfinite(sw0)
        ew = window_edges(q)
        at, _ = B13.amp_trends(ut, ui, ua, p0, ew)
        amp_ok = np.isfinite(at) & (np.abs(at) < B13.AMP_TREND_MAX)
        rec.update({f"registered_{k}": v for k, v in scr.items()})
        rec.update({f"sort0_{k}": v for k, v in sc0.items()})
        rec.update({"slow_mode_corr": float(np.corrcoef(swr[ok], sw0[ok])[0, 1]),
                    "n_amp_stable": int(amp_ok.sum()), "frac_amp_unstable": float(1 - amp_ok.mean())})
        rec["informative"] = bool(amp_ok.sum() >= 20 and (~amp_ok).sum() >= 5)
        if rec["informative"]:
            idx = np.flatnonzero(amp_ok)
            rng = np.random.default_rng(session_seed(e, cfg["seed"], "a33_draws"))
            _, sub = fit_scores(subset(q, idx), cfg, np.random.default_rng(session_seed(e, cfg["seed"], "a33_sub")))
            rec["amp_stable_rrr"] = sub[f"rrr_{LAG}"]
            vals = []
            for k, dr in enumerate(draws(np.arange(p0), len(idx), N_DRAWS, rng)):
                _, sd = fit_scores(subset(q, dr), cfg, np.random.default_rng(session_seed(e, cfg["seed"], f"a33_d{k}")))
                vals.append(sd[f"rrr_{LAG}"])
                drows.append({"eid": e, "draw": k, "rrr": sd[f"rrr_{LAG}"]})
            vals = np.array(vals)
            rec.update({"draws_median": float(np.median(vals)), "draws_p05": float(np.quantile(vals, 0.05)),
                        "below_median": bool(sub[f"rrr_{LAG}"] < np.median(vals)),
                        "below_p05": bool(sub[f"rrr_{LAG}"] < np.quantile(vals, 0.05))})
        rows.append(rec)
        print(rec, flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "sessions.csv", index=False)
    pd.DataFrame(drows).to_csv(OUT / "draws.csv", index=False)
    a = df[df.available.fillna(False) & df.get("slow_mode_corr", pd.Series(np.nan, index=df.index)).notna()]
    inf = a[a.informative.fillna(False).astype(bool)] if "informative" in a else a.iloc[:0]
    med_corr = float(a.slow_mode_corr.median())
    out = {"n_sessions_available": int(len(a)), "median_slow_mode_corr": med_corr,
           "mode_reproduces": bool(med_corr >= 0.8),
           "median_elapsed": {c: float(a[c].median()) for c in a if c.startswith(("registered_", "sort0_"))},
           "median_frac_amp_unstable": float(a.frac_amp_unstable.median()), "n_informative": int(len(inf))}
    if len(inf) >= 4:
        k = int(inf.below_median.sum())
        p = float(binomtest(k, len(inf), 0.5, alternative="greater").pvalue)
        need = 4 if len(inf) <= 5 else int(np.ceil(0.8 * len(inf)))
        out.update({"below_median": k, "below_p05": int(inf.below_p05.sum()), "sign_test_p": p,
                    "amp_finding": "reproduces" if (k >= need and p < 0.05) else "does not reproduce"})
    else:
        out["amp_finding"] = "uninformative"
    (OUT / "summary.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    log_run(cfg, "61_sort0_A33", json.dumps({k: out[k] for k in ("mode_reproduces", "amp_finding")}))


if __name__ == "__main__":
    main()
