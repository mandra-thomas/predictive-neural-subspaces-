"""A37 (METHODS_STUDY.md): finite-sample failure versus objective-level failure.

Base model: p = 60, noise 1, one nuisance (tau 500, variance 2), relevant tau 20, orthogonal unit loadings, h = 4,
lam_frac 1e-3, RRR. Cases (ratio = relevant / nuisance variance; k = encoder rank):
  c1 (0.01, k 2), c2 (0.1, k 1), c3r1 (0.05, k 1), c3r2 (0.05, k 2), c4 (0.5 x exact rank-1 boundary, k 1).
Design: N in {250, ..., 200k} total samples split into m in {1, 4, 16, 64} independent trajectories, 20 evaluation
seeds (0-19); one test set (4 x 50,000, independent) per model configuration. Sweeps at m = 1: p (20, 60, 200),
k (1, 2, 4), relevant tau (5, 20, 80), lam_frac (1e-4, 1e-2, 1). k and lam_frac sweeps refit the base data; p and tau
sweeps simulate new models. Centring: pooled (primary) and per-trajectory (secondary, m > 1).

Per fit: population recovery of the learned W (z and d), test-trajectory recovery, in-sample recovery (all
normalised by the population ceiling), distance to the population optimum, n_pairs, N_eff, recovered flag
(population recovery >= 0.5 and above the model's chance 95th percentile).

Usage: python scripts/65_a37_learning.py [--pilot] [--n-jobs 4] [--summarise-only]
Outputs: results_sim/a37/chunks/*.csv, fits.csv, population.csv, summary.csv, logistic.json, config.json, log.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_v] = "1"

import argparse
import zlib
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

OUT = ROOT / "results_sim" / "a37"
P0, NOISE, TAU_D, VAR_D, TAU_Z0, H, LF0 = 60, 1.0, 500.0, 2.0, 20.0, 4, 1e-3
NS = (250, 500, 1000, 2000, 5000, 10_000, 20_000, 50_000, 100_000, 200_000)
MS = (1, 4, 16, 64)
SEEDS = tuple(range(20))
PS_SWEEP = (20, 200)
TAU_SWEEP = (5.0, 80.0)
K_SWEEP = (1, 2, 4)
LF_SWEEP = (1e-4, 1e-2, 1.0)
TEST_TRAJ, TEST_T = 4, 50_000


def loadings(p):
    return ps.make_loadings(p, 2, np.random.default_rng([3737, 7, p]), 0.0, "orthogonal")


def make_model(ratio, p=P0, tau_z=TAU_Z0):
    return ps.ar1_model([tau_z, TAU_D], [VAR_D * ratio, VAR_D], loadings(p), noise=NOISE,
                        names=("z", "d"), roles=("relevant", "nuisance"))


def exact_rank1_boundary(p=P0, tau_z=TAU_Z0):
    def f(x):
        m = make_model(10 ** x, p, tau_z).reduced()
        return ps.recovery(m, ps.enc_rrr(ps.PopMoments(m), H, 1, LF0))[0]
    return ps.boundary_search(f, -6, 4, 41, 1e-5)["boundary"]


BOUNDARY = None


def cases():
    global BOUNDARY
    if BOUNDARY is None:
        BOUNDARY = 10 ** exact_rank1_boundary()
    return {"c1": (0.01, 2), "c2": (0.1, 1), "c3r1": (0.05, 1), "c3r2": (0.05, 2), "c4": (0.5 * BOUNDARY, 1)}


def ratio_cases(ratio):
    return {c: k for c, (r, k) in cases().items() if np.isclose(r, ratio)}


def model_list():
    """(model_id, ratio, p, tau_z, kind)"""
    ratios = sorted({r for r, _ in cases().values()})
    out = []
    for r in ratios:
        out.append((f"base_r{r:.5g}", r, P0, TAU_Z0, "base"))
        for p in PS_SWEEP:
            out.append((f"p{p}_r{r:.5g}", r, p, TAU_Z0, "p"))
        for t in TAU_SWEEP:
            out.append((f"tau{t:g}_r{r:.5g}", r, P0, t, "tau"))
    return out


class PopRef:
    """Population quantities for one model: covariances, ceilings, optima, chance."""

    def __init__(self, model, ks, lfs):
        self.m = model
        self.C0, self.Cxs, self.vs = model.C(0), model.Cxs(0), model.var_s
        self.ceil = model.r2_ceiling()
        mr = model.reduced()
        pr = ps.PopMoments(mr)
        self.Wstar, self.opt_rec, self.chance_q95 = {}, {}, {}
        for k in ks:
            ch = ps.chance_recovery(model, k, 200, np.random.default_rng([3737, 5, model.p, k]))
            self.chance_q95[k] = np.quantile(ch, 0.95, axis=0)
            for lf in lfs:
                Wr = ps.enc_rrr(pr, H, k, lf)
                self.Wstar[(k, lf)] = mr.basis @ Wr
                self.opt_rec[(k, lf)] = ps.recovery(mr, Wr)

    def rec(self, W):
        return ps.r2_latents(W, self.C0, self.Cxs, self.vs) / self.ceil


def test_moments(model, model_id):
    rng = np.random.default_rng([3737, 1, zlib.crc32(model_id.encode())])
    Xs, Ss = [], []
    for _ in range(TEST_TRAJ):
        X, S = ps.simulate(model, TEST_T, rng)
        Xs.append(X)
        Ss.append(S)
    return ps.RawMoments.from_data(Xs, Ss)


def fits_for(kind, ratio, m_traj):
    """(k, lam_frac, centering) fits to run on one dataset."""
    ck = ratio_cases(ratio)
    case_ks = sorted(set(ck.values()))
    out = []
    if kind == "base" and m_traj == 1:
        for k in K_SWEEP:
            out.append((k, LF0, "pooled"))
        for k in case_ks:
            for lf in LF_SWEEP:
                out.append((k, lf, "pooled"))
    elif kind == "base":
        for k in case_ks:
            out += [(k, LF0, "pooled"), (k, LF0, "per_traj")]
    else:
        out = [(k, LF0, "pooled") for k in case_ks]
    return out


def run_task(model_id, ratio, p, tau_z, kind, seed, test_cache_dir, pilot=False):
    path = OUT / "chunks" / f"{model_id}_s{seed}{'_pilot' if pilot else ''}.csv"
    if path.exists():
        return str(path)
    model = make_model(ratio, p, tau_z)
    test = np.load(test_cache_dir / f"{model_id}.npz")
    test = ps.RawMoments(int(test["n"]), test["sx"], test["ss"], test["Sxx"], test["Sxs"], test["Sss"])
    ms = MS if kind == "base" else (1,)
    allfits = {mm: fits_for(kind, ratio, mm) for mm in ms}
    ks = sorted({f[0] for v in allfits.values() for f in v})
    lfs = sorted({f[1] for v in allfits.values() for f in v})
    ref = PopRef(model, ks, lfs)
    rho = np.exp(-1 / tau_z)
    ns = NS if not pilot else (500, 5000, 50_000)
    rows = []
    for N in ns:
        for mm in ms:
            n = N // mm
            if n <= H + 1:
                rows.append({"model_id": model_id, "kind": kind, "ratio": ratio, "p": p, "tau_z": tau_z, "seed": seed,
                             "N": N, "m": mm, "skipped": True})
                continue
            rng = np.random.default_rng([3737, 0, zlib.crc32(model_id.encode()), N, mm, seed])
            sims = [ps.simulate(model, n, rng) for _ in range(mm)]
            Xs, Ss = [s[0] for s in sims], [s[1] for s in sims]
            raw = ps.RawMoments.from_data(Xs, Ss)
            moms = {"pooled": ps.empirical_moments(Xs, [H], "pooled")}
            if any(f[2] == "per_traj" for f in allfits[mm]):
                moms["per_traj"] = ps.empirical_moments(Xs, [H], "per_traj")
            for k, lf, cen in allfits[mm]:
                W = ps.enc_rrr(moms[cen], H, k, lf)
                pop = ref.rec(W)
                te = ps.readout_r2(W, raw, test) / ref.ceil
                ins = ps.readout_r2(W, raw) / ref.ceil
                N_used = mm * n
                rows.append({"model_id": model_id, "kind": kind, "ratio": ratio, "p": p, "tau_z": tau_z,
                             "seed": seed, "N": N, "m": mm, "n_per_traj": n, "N_used": N_used,
                             "n_pairs": moms[cen].n_pairs(H), "N_eff": N_used * (1 - rho ** 2) / (1 + rho ** 2),
                             "k": k, "lam_frac": lf, "centering": cen, "skipped": False,
                             "pop_rec_z": pop[0], "pop_rec_d": pop[1], "test_rec_z": te[0], "test_rec_d": te[1],
                             "insample_rec_z": ins[0], "insample_rec_d": ins[1],
                             "dist_to_opt": ps.subspace_distance(W, ref.Wstar[(k, lf)]),
                             "opt_rec_z": ref.opt_rec[(k, lf)][0], "opt_rec_d": ref.opt_rec[(k, lf)][1],
                             "chance_q95_z": ref.chance_q95[k][0], "chance_q95_d": ref.chance_q95[k][1],
                             "recovered_z": bool(pop[0] >= 0.5 and pop[0] > ref.chance_q95[k][0])})
    df = pd.DataFrame(rows)
    tmp = path.with_suffix(".tmp")
    df.to_csv(tmp, index=False)
    tmp.rename(path)
    return str(path)


def make_test(model_id, ratio, p, tau_z, cache):
    f = cache / f"{model_id}.npz"
    if not f.exists():
        t = test_moments(make_model(ratio, p, tau_z), model_id)
        np.savez(f.with_suffix(".tmp.npz"), n=t.n, sx=t.sx, ss=t.ss, Sxx=t.Sxx, Sxs=t.Sxs, Sss=t.Sss)
        f.with_suffix(".tmp.npz").rename(f)
    return str(f)


# ---------------------------------------------------------------------------- summaries
def logistic_deviance(x, y, l2=1e-6):
    """Two-parameter logistic regression by IRLS (tiny ridge for separable data); returns deviance and coefs."""
    X = np.c_[np.ones_like(x), x]
    b = np.zeros(2)
    for _ in range(100):
        eta = X @ b
        mu = 1 / (1 + np.exp(-eta))
        w = np.clip(mu * (1 - mu), 1e-10, None)
        g = X.T @ (y - mu) - l2 * b
        Hm = X.T @ (X * w[:, None]) + l2 * np.eye(2)
        step = np.linalg.solve(Hm, g)
        b += step
        if np.abs(step).max() < 1e-10:
            break
    mu = np.clip(1 / (1 + np.exp(-(X @ b))), 1e-12, 1 - 1e-12)
    dev = -2 * np.sum(y * np.log(mu) + (1 - y) * np.log(1 - mu))
    return float(dev), b.tolist()


def summarise(fits):
    ok = fits[~fits["skipped"].astype(bool)].copy()
    case_of = {}
    for c, (r, k) in cases().items():
        case_of[(round(r, 8), k)] = c
    ok["case"] = [case_of.get((round(r, 8), int(k)), "") for r, k in zip(ok["ratio"], ok["k"])]
    keys = ["case", "kind", "ratio", "p", "tau_z", "k", "lam_frac", "centering", "m", "N"]
    met = ["pop_rec_z", "pop_rec_d", "test_rec_z", "insample_rec_z", "dist_to_opt"]
    g = ok.groupby(keys, dropna=False)
    summ = g[met].median().add_suffix("_median")
    summ = summ.join(g[met].quantile(0.25).add_suffix("_q25")).join(g[met].quantile(0.75).add_suffix("_q75"))
    summ = summ.join(g[["opt_rec_z", "opt_rec_d", "chance_q95_z", "n_pairs", "N_eff", "N_used"]].first())
    summ["frac_recovered"] = g["recovered_z"].mean()
    summ["n_seeds"] = g.size()
    summ = summ.reset_index()
    # N vs N_eff logistic comparison, pooling the tau sweep (tau 5, 80 from the sweep; tau 20 = base, m = 1)
    out = {}
    for c, (r, k) in cases().items():
        sel = ok[(np.isclose(ok["ratio"], r)) & (ok["k"] == k) & (ok["m"] == 1) & (ok["p"] == P0)
                 & (ok["lam_frac"] == LF0) & (ok["centering"] == "pooled") & (ok["kind"].isin(["base", "tau"]))]
        y = sel["recovered_z"].astype(float).to_numpy()
        dN, bN = logistic_deviance(np.log10(sel["N_used"].to_numpy(float)), y)
        dE, bE = logistic_deviance(np.log10(sel["N_eff"].to_numpy(float)), y)
        rel = (dN - dE) / max(dN, dE) if max(dN, dE) > 0 else 0.0
        verdict = ("neither preferred (within 2%)" if abs(rel) <= 0.02 else
                   ("N_eff explains recovery better" if dE < dN else "N explains recovery better"))
        out[c] = {"n_fits": int(len(sel)), "n_recovered": int(y.sum()), "deviance_logN": dN, "coef_logN": bN,
                  "deviance_logNeff": dE, "coef_logNeff": bE, "rel_diff": rel, "verdict": verdict,
                  "primary": c == "c1",
                  "degenerate": bool(y.sum() in (0, len(y)))}
    return summ, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pilot", action="store_true")
    ap.add_argument("--n-jobs", type=int, default=4)
    ap.add_argument("--summarise-only", action="store_true")
    args = ap.parse_args()
    (OUT / "chunks").mkdir(parents=True, exist_ok=True)
    cache = OUT / "testsets"
    cache.mkdir(exist_ok=True)
    from joblib import Parallel, delayed
    t0 = time.time()
    models = model_list()
    seeds = SEEDS if not args.pilot else (10_000, 10_001)
    if args.pilot:
        models = [mm for mm in models if mm[4] in ("base", "p")][:6]
    if not args.summarise_only:
        Parallel(n_jobs=args.n_jobs, verbose=2)(delayed(make_test)(mid, r, p, t, cache) for mid, r, p, t, _ in models)
        print("test sets", round(time.time() - t0, 1), flush=True)
        tasks = [(mid, r, p, t, kind, s) for (mid, r, p, t, kind) in models for s in seeds]
        tasks.sort(key=lambda a: -(a[2] * (4 if a[4] == "base" else 1)))      # heavy first
        Parallel(n_jobs=args.n_jobs, verbose=5)(delayed(run_task)(*a, cache, args.pilot) for a in tasks)
    suffix = "_pilot" if args.pilot else ""
    files = sorted((OUT / "chunks").glob(f"*_s*{suffix}.csv"))
    files = [f for f in files if f.stem.endswith("_pilot") == args.pilot]
    fits = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
    fits.to_csv(OUT / f"fits{suffix}.csv", index=False)
    summ, logi = summarise(fits)
    summ.to_csv(OUT / f"summary{suffix}.csv", index=False)
    (OUT / f"logistic{suffix}.json").write_text(json.dumps(logi, indent=1))
    pop = []
    for mid, r, p, t, kind in models:
        mdl = make_model(r, p, t)
        ref = PopRef(mdl, K_SWEEP, (LF0,) + LF_SWEEP)
        for (k, lf), rec in ref.opt_rec.items():
            pop.append({"model_id": mid, "ratio": r, "p": p, "tau_z": t, "k": k, "lam_frac": lf, "opt_rec_z": rec[0],
                        "opt_rec_d": rec[1], "chance_q95_z": ref.chance_q95[k][0], "ceiling_r2_z": ref.ceil[0]})
    pd.DataFrame(pop).to_csv(OUT / f"population{suffix}.csv", index=False)
    cfg = {"analysis": "A37", "p": P0, "noise": NOISE, "tau_d": TAU_D, "var_d": VAR_D, "tau_z": TAU_Z0, "h": H,
           "lam_frac": LF0, "loadings": "orthonormal pair, fixed random orientation per p",
           "exact_rank1_boundary_ratio": BOUNDARY, "cases": {c: {"ratio": r, "k": k} for c, (r, k) in cases().items()},
           "N": NS, "m": MS, "seeds": seeds, "sweeps": {"p": PS_SWEEP, "tau_z": TAU_SWEEP, "k": K_SWEEP,
                                                       "lam_frac": LF_SWEEP},
           "test_set": {"n_traj": TEST_TRAJ, "T": TEST_T}, "n_fit_rows": int(len(fits)),
           "skipped_settings": fits.loc[fits["skipped"].astype(bool), ["N", "m"]].drop_duplicates().to_dict("records"),
           "seconds": round(time.time() - t0, 1),
           "git": subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"], capture_output=True,
                                 text=True).stdout.strip()}
    (OUT / f"config{suffix}.json").write_text(json.dumps(cfg, indent=1, default=float))
    print(json.dumps(logi, indent=1))
    print("done", round(time.time() - t0, 1))


if __name__ == "__main__":
    main()
