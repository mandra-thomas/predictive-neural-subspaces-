"""A38 (METHODS_STUDY.md): multi-horizon predictive learning at matched capacity.

Population exact (pns.predsim, reduced to the loadings' span), plus a finite-sample spot check (N = 20,000, one
trajectory, evaluation seeds 0-9). Nuisance sets: 'three' (tau 20, 200, 2000; variance 2/3 each) and 'two' (tau 3,
1000; variance 1 each). Relevant tau 5, 20, 80, 300; ratio (relevant / total nuisance variance 2) on 25 log points
1e-4..10; k = 1, 2, 4, 8; p = 60; noise 1; lam_frac 1e-3. Loadings orthonormal (primary) or random Gaussian
(secondary, one fixed draw).

Methods (encoder dimension k unless flagged): single RRR h = 1, 4, 16, 64; multi uniform {1, 4, 16, 64}; multi
uniform log {1, 2, ..., 128}; multi inverse predictable variance (w_h = 1 / tr G_h, {1, 4, 16, 64}); separate
rank-k/4 subspaces at 1, 4, 16, 64 concatenated (k = 4, 8); UNMATCHED reference: separate rank-k subspaces at the four
horizons concatenated (4k dimensions). Single RRR at every h in {1, 2, ..., 128} is also computed so that "no single
horizon of the set recovers it" can be checked for the log set.

Also: the supplementary demonstration of the "medium latent wins only under a weighted sum" phenomenon (unequal
nuisance variances; outside the specified grid, see the amendment), and the numerical check that per-horizon target
variance normalisation equals uniform weighting under stationarity.

Usage: python scripts/66_a38_multihorizon.py [--part pop|finite|demo|all] [--pilot] [--n-jobs 4]
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_v] = "1"

import argparse
import itertools
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from pns import predsim as ps  # noqa: E402

OUT = ROOT / "results_sim" / "a38"
NUIS = {"three": ((20.0, 200.0, 2000.0), (2 / 3, 2 / 3, 2 / 3)), "two": ((3.0, 1000.0), (1.0, 1.0))}
TAU_Z = (5.0, 20.0, 80.0, 300.0)
RATIOS = np.logspace(-4, 1, 25)
KS = (1, 2, 4, 8)
P, NOISE, LF = 60, 1.0, 1e-3
H4 = (1, 4, 16, 64)
HLOG = (1, 2, 4, 8, 16, 32, 64, 128)
LOADINGS = ("orth", "random")
SINGLE_H = HLOG
N_FS, SEEDS_FS = 20_000, tuple(range(10))
TOTAL_D = 2.0


def loadings(nuis, design):
    K = 1 + len(NUIS[nuis][0])
    rng = np.random.default_rng([3838, K, design == "orth"])
    if design == "orth":
        return ps.make_loadings(P, K, rng, 0.0, "orthogonal")
    Z = rng.standard_normal((P, K))                     # fully random Gaussian unit loadings
    return Z / np.linalg.norm(Z, axis=0)


def make_model(nuis, design, tau_z, ratio, full=False):
    taus, vars_ = NUIS[nuis]
    m = ps.ar1_model((tau_z,) + taus, (TOTAL_D * ratio,) + vars_, loadings(nuis, design), noise=NOISE,
                     names=("z",) + tuple(f"d{i + 1}" for i in range(len(taus))))
    return m if full else m.reduced()


def methods(k):
    """name -> (function(mom) -> W, matched capacity?)"""
    out = {}
    for h in SINGLE_H:
        out[f"single_h{h}"] = (lambda mom, h=h: ps.enc_rrr(mom, h, k, LF), True)
    out["multi_uniform_4"] = (lambda mom: ps.enc_multi(mom, H4, k, LF, "uniform"), True)
    out["multi_uniform_log"] = (lambda mom: ps.enc_multi(mom, HLOG, k, LF, "uniform"), True)
    out["multi_invvar_4"] = (lambda mom: ps.enc_multi(mom, H4, k, LF, "invvar"), True)
    if k in (4, 8):
        out["separate_k4"] = (lambda mom: ps.enc_separate(mom, H4, [k // 4] * 4, LF), True)
    out["separate_rankk_UNMATCHED"] = (lambda mom: ps.enc_separate(mom, H4, [k] * 4, LF), False)
    return out


def chance_q95(model, kdim, cache):
    key = (id(model), kdim)
    if key not in cache:
        ch = ps.chance_recovery(model, kdim, 200, np.random.default_rng([3838, 3, kdim]))
        cache[key] = np.quantile(ch, 0.95, axis=0)
    return cache[key]


def pop_condition(nuis, design, tau_z):
    """All ratios x k x methods for one (nuisance set, loading design, tau_z)."""
    rows = []
    for ratio, k in itertools.product(RATIOS, KS):
        m = make_model(nuis, design, tau_z, ratio)
        pm = ps.PopMoments(m)
        cache = {}
        for name, (f, matched) in methods(k).items():
            W = f(pm)
            rec = ps.recovery(m, W)
            dim = int(ps.orth_cols(W).shape[1])
            q95 = chance_q95(m, W.shape[1], cache)
            recd = (rec >= 0.5) & (rec > q95)
            row = {"nuis": nuis, "loadings": design, "tau_z": tau_z, "ratio": ratio, "k": k, "method": name,
                   "matched_capacity": matched, "encoder_dim": W.shape[1], "encoder_rank": dim,
                   "trivial_k_ge_K": k >= m.K,
                   "rec_z": rec[0], "recovered_z": bool(recd[0]), "n_latents_recovered": int(recd.sum()),
                   "n_nuis_recovered": int(recd[1:].sum()), "chance_q95_z": q95[0],
                   "pred_h1": ps.pred_perf(m, W, 1), "pred_h16": ps.pred_perf(m, W, 16)}
            for j in range(1, m.K):
                row[f"rec_d{j}"] = rec[j]
            rows.append(row)
    return rows


def boundary_condition(nuis, design, tau_z, k):
    rows = []
    for name, (f, matched) in methods(k).items():
        def g(x):
            m = make_model(nuis, design, tau_z, 10 ** x)
            return ps.recovery(m, f(ps.PopMoments(m)))[0]
        b = ps.boundary_search(g, -6, 4, 41, 1e-4)
        rows.append({"nuis": nuis, "loadings": design, "tau_z": tau_z, "k": k, "method": name,
                     "matched_capacity": matched, "log10_boundary": b["boundary"], "n_cross": b["n_cross"],
                     "crossings": ";".join(f"{c:.4f}" for c in b["crossings"])})
    return rows


def run_pop_chunk(nuis, design, tau_z, pilot=False):
    path = OUT / "chunks" / f"pop_{nuis}_{design}_tau{tau_z:g}{'_pilot' if pilot else ''}.csv"
    bpath = OUT / "chunks" / f"bnd_{nuis}_{design}_tau{tau_z:g}{'_pilot' if pilot else ''}.csv"
    if not path.exists():
        pd.DataFrame(pop_condition(nuis, design, tau_z)).to_csv(path, index=False)
    if not bpath.exists():
        rows = [r for k in KS for r in boundary_condition(nuis, design, tau_z, k)]
        pd.DataFrame(rows).to_csv(bpath, index=False)
    return str(path), str(bpath)


# ---------------------------------------------------------------------------- finite-sample spot check
FS_RATIO_IDX = tuple(range(0, 25, 3))
FS_KS = (1, 2)


def run_fs_task(nuis, tau_z, ri, seed):
    ratio = RATIOS[ri]
    path = OUT / "chunks" / f"fs_{nuis}_tau{tau_z:g}_r{ri}_s{seed}.csv"
    if path.exists():
        return str(path)
    mf = make_model(nuis, "orth", tau_z, ratio, full=True)
    rng = np.random.default_rng([3838, 0, list(NUIS).index(nuis), int(tau_z), ri, seed])
    X, _ = ps.simulate(mf, N_FS, rng)
    mom_single = ps.empirical_moments([X], list(SINGLE_H), "pooled")
    mom4 = ps.empirical_moments([X], list(H4), "pooled", common_inputs=True)
    momlog = ps.empirical_moments([X], list(HLOG), "pooled", common_inputs=True)
    C0, Cxs, vs, ceil = mf.C(0), mf.Cxs(0), mf.var_s, mf.r2_ceiling()
    mr = make_model(nuis, "orth", tau_z, ratio)
    rows = []
    for k in FS_KS:
        cache = {}
        for name, (f, matched) in methods(k).items():
            mom = momlog if name == "multi_uniform_log" else (mom4 if name.startswith("multi") else mom_single)
            npairs = (N_FS - 128 if name == "multi_uniform_log" else
                      (N_FS - 64 if name.startswith("multi") else
                       (N_FS - int(name.split("h")[1]) if name.startswith("single") else N_FS - 64)))
            W = f(mom)
            rec = ps.r2_latents(W, C0, Cxs, vs) / ceil
            q95 = chance_q95(mr, W.shape[1], cache)
            Wopt = mr.basis @ f(ps.PopMoments(mr))
            rows.append({"nuis": nuis, "tau_z": tau_z, "ratio": ratio, "ratio_idx": ri, "seed": seed, "k": k,
                         "method": name, "matched_capacity": matched, "n_pairs_min": npairs,
                         "rec_z": rec[0], "recovered_z": bool(rec[0] >= 0.5 and rec[0] > q95[0]),
                         "opt_rec_z": ps.recovery(mr, ps.orth_cols(mr.basis.T @ Wopt))[0],
                         "dist_to_opt": ps.subspace_distance(W, Wopt)})
    pd.DataFrame(rows).to_csv(path, index=False)
    return str(path)


# ---------------------------------------------------------------------------- supplementary demonstration
def demo_search():
    """Search (rule = exact for orthogonal loadings) for nuisance sets where a medium-tau z ranks first under the
    uniform {1, 4, 16, 64} sum but at none of the single horizons; verify each hit exactly."""
    hits = []
    hs = np.array(H4)
    for tf, vf, ts, vs_, tz in itertools.product((1.0, 2.0, 3.0, 5.0), (1.0, 2.0, 4.0, 8.0, 16.0, 32.0),
                                                (500.0, 1000.0, 2000.0), (0.25, 0.5, 1.0, 2.0, 4.0),
                                                (2.5, 3.0, 3.5, 4.0, 5.0, 7.0, 10.0, 20.0, 40.0, 80.0)):
        if not tf < tz < ts:
            continue
        for vz in np.logspace(-1.5, 1.5, 61):
            v = np.array([vz, vf, vs_])
            taus = np.array([tz, tf, ts])
            lam = LF * (v.sum() + P * NOISE) / P
            E = np.array([ps.rule_eigs("rrr", v, np.exp(-h / taus), NOISE, lam) for h in hs])   # (H, 3)
            single_win = (E[:, 0] > E[:, 1:].max(1)).any()
            S = E.sum(0)
            if not single_win and S[0] > S[1:].max():
                hits.append({"tau_fast": tf, "var_fast": vf, "tau_slow": ts, "var_slow": vs_, "tau_z": tz,
                             "var_z": vz, "sum_margin": float(S[0] / S[1:].max()),
                             "single_margin_best": float((E[:, 0] / E[:, 1:].max(1)).max())})
    df = pd.DataFrame(hits)
    if len(df) == 0:
        return df, {}
    best = df.sort_values("sum_margin", ascending=False).iloc[0].to_dict()
    L = ps.make_loadings(P, 3, np.random.default_rng([3838, 9]), 0.0, "orthogonal")
    m = ps.ar1_model([best["tau_z"], best["tau_fast"], best["tau_slow"]],
                     [best["var_z"], best["var_fast"], best["var_slow"]], L, noise=NOISE).reduced()
    pm = ps.PopMoments(m)
    ver = {"params": best, "n_hits": int(len(df))}
    for h in H4:
        ver[f"rec_single_h{h}"] = ps.recovery(m, ps.enc_rrr(pm, h, 1, LF)).tolist()
    ver["rec_multi_uniform_4"] = ps.recovery(m, ps.enc_multi(pm, H4, 1, LF, "uniform")).tolist()
    ver["rec_multi_invvar_4"] = ps.recovery(m, ps.enc_multi(pm, H4, 1, LF, "invvar")).tolist()
    ver["rec_multi_uniform_log"] = ps.recovery(m, ps.enc_multi(pm, HLOG, 1, LF, "uniform")).tolist()
    ver["rec_single_all_log_h"] = {h: ps.recovery(m, ps.enc_rrr(pm, h, 1, LF))[0] for h in HLOG}
    lam = LF * m.lam_base
    ver["rule_eigs_by_h"] = {h: ps.rule_eigs("rrr", m.var_s, np.exp(-h / np.array([best["tau_z"], best["tau_fast"],
                                                                                    best["tau_slow"]])), NOISE,
                                             lam).tolist() for h in H4}
    ver["exact_phenomenon"] = bool(ver["rec_multi_uniform_4"][0] >= 0.5 and
                                   all(ver[f"rec_single_h{h}"][0] < 0.5 for h in H4))
    return df, ver


def normalisation_check():
    """Per-horizon target-variance normalisation vs uniform: G_norm = sum_h G_h / tr C_out(h). Under stationarity
    C_out(h) = C(0) for every h, so G_norm = G_uniform / tr C(0) exactly."""
    out = {}
    for nuis in NUIS:
        m = make_model(nuis, "random", 20.0, 0.1)
        pm = ps.PopMoments(m)
        M1, _, _ = ps.multi_G_stack(pm, H4, LF, "uniform")
        M2, _, _ = ps.multi_G_stack(pm, H4, LF, np.array([1 / np.trace(pm.cout(h)) for h in H4]))
        G1, G2 = M1 @ M1.T, M2 @ M2.T
        c = np.trace(m.C(0)) if m.p_full is None else m.lam_base * m.p_full
        # in the reduced model tr C_out is the reduced trace; normalisation is still a common constant
        const = np.trace(pm.cout(1))
        out[nuis] = {"max_abs_diff_G_norm_times_trC0_vs_G_uniform": float(np.abs(G2 * const - G1).max()),
                     "max_abs_G_uniform": float(np.abs(G1).max()),
                     "same_encoder_principal_angle_deg": float(np.degrees(np.arccos(np.clip(
                         np.linalg.svd(ps.orth_cols(ps._top(M1, np.eye(m.p), 1)[0]).T @
                                       ps.orth_cols(ps._top(M2, np.eye(m.p), 1)[0]), compute_uv=False).min(), 0, 1)))),
                     "full_trace_C0": float(c)}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", default="all", choices=("pop", "finite", "demo", "all"))
    ap.add_argument("--pilot", action="store_true")
    ap.add_argument("--n-jobs", type=int, default=4)
    args = ap.parse_args()
    (OUT / "chunks").mkdir(parents=True, exist_ok=True)
    from joblib import Parallel, delayed
    t0 = time.time()
    git = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"], capture_output=True,
                         text=True).stdout.strip()
    if args.part in ("pop", "all"):
        jobs = list(itertools.product(NUIS, LOADINGS, TAU_Z))
        if args.pilot:
            jobs = [("two", "orth", 20.0)]
        res = Parallel(n_jobs=args.n_jobs, verbose=5)(delayed(run_pop_chunk)(n, d, t, args.pilot) for n, d, t in jobs)
        sfx = "_pilot" if args.pilot else ""
        pd.concat([pd.read_csv(a) for a, _ in res]).to_csv(OUT / f"population{sfx}.csv.gz", index=False)
        pd.concat([pd.read_csv(b) for _, b in res]).to_csv(OUT / f"boundaries{sfx}.csv", index=False)
        print("pop done", round(time.time() - t0, 1), flush=True)
    if args.part in ("demo", "all"):
        df, ver = demo_search()
        df.to_csv(OUT / "demo_search_hits.csv", index=False)
        norm = normalisation_check()
        (OUT / "demo_and_normalisation.json").write_text(json.dumps({"demo": ver, "normalisation": norm}, indent=1,
                                                                    default=float))
        print("demo", json.dumps(ver, default=float)[:2000], flush=True)
    if args.part in ("finite", "all") and not args.pilot:
        tasks = [(n, t, ri, s) for n in NUIS for t in TAU_Z for ri in FS_RATIO_IDX for s in SEEDS_FS]
        paths = Parallel(n_jobs=args.n_jobs, verbose=5)(delayed(run_fs_task)(*a) for a in tasks)
        pd.concat([pd.read_csv(pth) for pth in paths]).to_csv(OUT / "finite_sample.csv.gz", index=False)
        print("finite done", round(time.time() - t0, 1), flush=True)
    cfg = {"analysis": "A38", "nuisance_sets": NUIS, "tau_z": TAU_Z, "ratios": RATIOS.tolist(), "k": KS, "p": P,
           "noise": NOISE, "lam_frac": LF, "H4": H4, "HLOG": HLOG, "loadings": LOADINGS,
           "invvar_weights": "w_h = 1 / tr G_h over H4",
           "finite_sample": {"N": N_FS, "seeds": SEEDS_FS, "ratio_idx": FS_RATIO_IDX, "k": FS_KS,
                             "loadings": "orth", "pairs": "single: N - h; multi: common inputs N - max(h)"},
           "git": git, "seconds": round(time.time() - t0, 1)}
    (OUT / "config.json").write_text(json.dumps(cfg, indent=1))


if __name__ == "__main__":
    main()
