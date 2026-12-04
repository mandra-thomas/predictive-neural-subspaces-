"""A21 post hoc (4 December 2026, after the confirmatory run): size of the D1 in-fold detrend bug, and S1 as it
should have been specified.

The confirmatory run's in-fold detrend (used by D1, D2, the side AUC gain and, on training rows only, CAP) was an
unpenalised fit on cosines spanning the whole recording epoch; where decoded trials stop minutes before the epoch
ends, the fit extrapolates on the held-out final chunk. `pns.a21.DETREND_RIDGE` (1.0) fixes it. This script does not
replace any committed result. Stages:

  screen   task data only, no outcome: for every development and pool pair, the largest trend the unpenalised fit
           puts on held-out trials when the features are pure noise (unit variance), for the prior trial set and
           the side trial set. Pairs above SCREEN_CUT are "susceptible". Writes results_a21_fix/screen.csv.
  rerun    the full session analysis with the fix on every pair above --cut (default: every susceptible pair) plus
           N_CONTROL unaffected pool pairs
           drawn with a fixed seed (to show the fix leaves normal pairs alone). Same seeds as the confirmatory run.
           Writes results_a21_fix/{dev,pool}/sessions/.
  summary  committed against fixed values for the rerun pairs; H1 to H3 on the pool and development set with the
           rerun pairs' values replaced, and with the susceptible pairs dropped; S1 recomputed with the mean over
           8 to 60 s in place of the maximum (the maximum of four noisy values exceeds a fifth by construction).
           Writes results_a21_fix/summary.json.
"""
import argparse
import importlib.util
import json

import numpy as np
import pandas as pd
from scipy.stats import wilcoxon

import pns.a21 as A
from pns.config import ROOT, load_config, session_seed
from pns.runner import load_npz, log_run, write_json
from pns.timescales import cosine_design, epoch_minutes

OUT = ROOT / "results_a21_fix"
SCREEN_CUT = 3.0          # pure-noise features have unit variance; a held-out trend above 3 SD is extrapolation
N_CONTROL = 5


def _mod(name, file):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


R34 = _mod("r34", "34_run_A21.py")
C35 = _mod("c35", "35_confirm_A21.py")


def susceptibility(pre: dict) -> dict:
    """Largest |fitted trend| on held-out trials of the unpenalised in-fold detrend, pure-noise features."""
    n = len(pre["side"])
    idx = np.arange(n)
    mask = np.asarray(pre["mask"], bool)
    contrast = np.nan_to_num(np.asarray(pre["contrast"], float))
    choice = np.asarray(pre["choice"], float)
    sets = {"prior": idx[mask & (idx >= A.HIST_K)],
            "side": idx[mask & (contrast > 0) & np.isin(choice, (-1, 1))]}
    tmin = A._trial_minutes(pre)
    _, _, t0, length = epoch_minutes(pre)
    out = {}
    rng = np.random.default_rng(0)
    for name, tr_all in sets.items():
        C = cosine_design(tmin[tr_all], t0, length)
        F = rng.standard_normal((len(tr_all), 5))
        mx = 0.0
        for tr, te in A.chunk_folds(len(tr_all), A.N_CHUNKS, A.N_FOLDS, A.EMBARGO_TRIALS):
            fit = F - A._detrend_fold(F, C, tr, ridge=0.0)
            mx = max(mx, float(np.abs(fit[te]).max()))
        out[f"extrap_{name}"] = mx
    out["last_trial_gap_min"] = float(t0 + length - tmin[sets["prior"]].max())
    return out


def stage_screen(cfg):
    rows = []
    for which in ("dev", "pool"):
        for key, path, info in R34.jobs_for(which, cfg):
            rows.append({"set": which, "key": key, "subject": info["subject"], **susceptibility(load_npz(path))})
    df = pd.DataFrame(rows)
    df["susceptible"] = (df[["extrap_prior", "extrap_side"]].max(1) > SCREEN_CUT)
    OUT.mkdir(exist_ok=True)
    df.to_csv(OUT / "screen.csv", index=False)
    msg = (f"A21 fix screen: susceptible pairs dev {int(df[df.set == 'dev'].susceptible.sum())}/"
           f"{int((df.set == 'dev').sum())}, pool {int(df[df.set == 'pool'].susceptible.sum())}/"
           f"{int((df.set == 'pool').sum())}")
    print(msg)
    log_run(cfg, "39_fix_check_A21 screen", msg)


def _work(which, key, path, info, cfg):
    out_dir = OUT / which / "sessions"
    if (out_dir / f"{key}_meta.json").exists():
        return "skipped"
    A.DETREND_RIDGE = 1.0
    pre = load_npz(path)
    res = A.analyse_session(pre, cfg, np.random.default_rng(session_seed(key, cfg["seed"], "a21")))
    for name in ("scores", "slopes", "spectra"):
        res[name].assign(key=key, **info).to_parquet(out_dir / f"{key}_{name}.parquet")
    write_json(out_dir / f"{key}_meta.json", {"key": key, **info, **res["meta"], "fixed": True})
    return "done"


def stage_rerun(cfg, n_jobs, cut):
    scr = pd.read_csv(OUT / "screen.csv")
    pick = set(scr[scr[["extrap_prior", "extrap_side"]].max(1) > cut].key)
    ok = scr[(scr.set == "pool") & ~scr.susceptible].key.to_numpy()
    pick |= set(np.random.default_rng(39).choice(ok, N_CONTROL, replace=False))
    jobs = []
    for which in ("dev", "pool"):
        (OUT / which / "sessions").mkdir(parents=True, exist_ok=True)
        jobs += [(which, k, p, i) for k, p, i in R34.jobs_for(which, cfg) if k in pick]
    from joblib import Parallel, delayed
    res = Parallel(n_jobs=n_jobs, backend="loky", verbose=5)(delayed(_work)(w, k, p, i, cfg) for w, k, p, i in jobs)
    msg = f"A21 fix rerun: {len(jobs)} pairs ({res.count('done')} done)"
    print(msg)
    log_run(cfg, "39_fix_check_A21 rerun", msg)


def _replace(which):
    """Committed per-pair slopes with the rerun pairs' values swapped in."""
    sl, sc, _, meta = C35.load(which)
    fdir = OUT / which / "sessions"
    fkeys = [f.name[: -len("_meta.json")] for f in fdir.glob("*_meta.json")]
    if fkeys:
        fsl = pd.concat([pd.read_parquet(fdir / f"{k}_slopes.parquet") for k in fkeys])
        fsc = pd.concat([pd.read_parquet(fdir / f"{k}_scores.parquet") for k in fkeys])
        sl = pd.concat([sl[~sl.key.isin(fkeys)], fsl[sl.columns]])
        sc = pd.concat([sc[~sc.key.isin(fkeys)], fsc[sc.columns]])
    return sl, sc, meta, fkeys


def _tests(sl, meta, metric, drop=()):
    info = meta.set_index("key")[["subject", "sequence_id", "region"]]
    cs = C35.corrected_slopes(sl[~sl.key.isin(drop)]).join(info, on="key")
    rng = np.random.default_rng(2121)
    h1d = cs[(cs.target == "prior") & (cs.metric == metric)]
    h2d = cs[(cs.target == "side") & (cs.metric == "GAIN")]
    res = {"H1": C35.test(h1d, "cca_nr", +1, rng), "H2": C35.test(h2d, "cca_nr", -1, rng),
           "H3": C35.test(h1d, "h3", +1, rng)}
    adj = C35.holm({h: res[h]["p"] for h in res})
    for h in res:
        res[h]["p_holm"] = adj[h]
    return res, cs


def _s1(sc, meta, metric):
    s = sc[(sc.objective == "cca_nr") & (sc.target == "prior") & (sc.metric == metric)]
    piv = s.pivot_table(index="key", columns="lag", values="corrected")
    mid = piv[[16, 30, 60, 120]]
    subj = meta.set_index("key")["subject"]
    out = {}
    for name, ref in (("max_as_registered", mid.max(1)), ("mean_fixed", mid.mean(1))):
        m = (piv[480] - ref).groupby(subj).mean()
        out[name] = {"mouse_mean": float(m.mean()), "mouse_median": float(m.median()), "n_mice": int(len(m)),
                     "n_below_zero": int((m < 0).sum()), "p_less": float(wilcoxon(m.to_numpy(), alternative="less").pvalue)}
    return out


def _brief(r):
    return {h: {k: r[h][k] for k in ("mouse_median", "n_predicted_sign", "n_mice", "p", "p_holm", "sequence_ci",
                                      "mouse_mean")} | {"mixed_estimate": r[h]["mixed"].get("estimate"),
                                                        "mixed_p": r[h]["mixed"].get("p_two_sided")} for h in r}


def stage_summary(cfg):
    metric = json.loads((ROOT / "results_a21_sim" / "gate.json").read_text())["selected_metric"]
    scr = pd.read_csv(OUT / "screen.csv")
    out = {"metric": metric, "screen_cut": SCREEN_CUT,
           "n_susceptible": scr.groupby("set").susceptible.sum().astype(int).to_dict(),
           "susceptible_pairs": scr[scr.susceptible][["set", "key", "subject", "extrap_prior", "extrap_side",
                                                      "last_trial_gap_min"]].round(2).to_dict("records")}
    for which in ("pool", "dev"):
        sl0, sc0, _, meta = C35.load(which)
        sl1, sc1, _, fkeys = _replace(which)
        r0, cs0 = _tests(sl0, meta, metric)
        r1, cs1 = _tests(sl1, meta, metric)
        sus = list(scr[(scr.set == which) & scr.susceptible].key)
        rd, _ = _tests(sl0, meta, metric, drop=sus)
        comp = []
        for k in fkeys:
            row = {"key": k, "susceptible": k in sus}
            for lab, tgt, met, col in (("H1", "prior", metric, "cca_nr"), ("H2", "side", "GAIN", "cca_nr"),
                                       ("H3", "prior", metric, "h3")):
                a = cs0[(cs0.key == k) & (cs0.target == tgt) & (cs0.metric == met)][col]
                b = cs1[(cs1.key == k) & (cs1.target == tgt) & (cs1.metric == met)][col]
                row[f"{lab}_committed"], row[f"{lab}_fixed"] = float(a.iloc[0]), float(b.iloc[0])
            comp.append(row)
        out[which] = {"committed": _brief(r0), "fixed_pairs_replaced": _brief(r1),
                      "susceptible_dropped": _brief(rd), "rerun_pairs": comp,
                      "S1": {"committed": _s1(sc0, meta, metric), "fixed_pairs_replaced": _s1(sc1, meta, metric)}}
    (OUT / "summary.json").write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps({w: {k: out[w][k] for k in ("committed", "fixed_pairs_replaced", "susceptible_dropped", "S1")}
                      for w in ("pool",)}, indent=1, default=float))
    log_run(cfg, "39_fix_check_A21 summary", "A21 fix check summary written")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--stage", required=True, choices=["screen", "rerun", "summary"])
    ap.add_argument("--n-jobs", type=int, default=3)
    ap.add_argument("--cut", type=float, default=SCREEN_CUT,
                    help="rerun pairs whose screen value exceeds this (default: every susceptible pair)")
    args = ap.parse_args()
    cfg = load_config()
    {"screen": lambda: stage_screen(cfg), "rerun": lambda: stage_rerun(cfg, args.n_jobs, args.cut),
     "summary": lambda: stage_summary(cfg)}[args.stage]()


if __name__ == "__main__":
    main()
