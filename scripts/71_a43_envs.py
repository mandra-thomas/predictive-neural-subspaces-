"""A43 (METHODS_STUDY.md): cross-environment predictive learning, exact population.

E = 2, 5 or 10 environments share the relevant latent z (time constant 20; Var(z) = ratio x 2.5, the mean nuisance
variance; 25-point ratio grid 1e-4 to 10). Each environment has its own nuisance: a random unit loading (Gaussian,
not orthogonalised), time constant log-uniform on [100, 3000], variance uniform on [1, 4]; optionally ("drift") a
second, environment-specific random-walk drift (random loading, expected window variance 2, window T = 20,000; in the
drift variant every latent's moments are the exact expected mean-removed window moments). p = 60, white noise 1,
h = 4, k = 1, lambda_frac = 1e-3. Relevant loading: identical across environments (rotation 0), or rotated in each
environment by 30 or 60 degrees towards an environment-specific random orthogonal direction.
Environment draws: evaluation seeds 0-9 (one draw of all environments per seed; 10, not 20, for compute).

Methods (k = 1; all pooled methods use the pooled input covariance mean_e C_e(0) for whitening):
  within      RRR fitted in each environment separately (recovery in its own environment)
  pooled      sum_e M_e M_e^T, M_e = C_l^{-1/2} C_e(h) (one shared encoder, environment-specific linear heads)
  pooled_norm sum_e M_e M_e^T / tr(M_e M_e^T)
  pooled_data RRR on the concatenated data (shared head: mean_e C_e(h)); secondary
  common      argmax_u sum_e log(u^T M_e M_e^T u / u^T u), projected gradient ascent from 20 random starts
Evaluation: mean normalised recovery of z over the training environments (encoder fitted on all E), and over
held-out environments (leave one out: fitted on the other E - 1, evaluated on the left-out one, over the first 5 environments when E = 10; for "within", the
encoders of the other environments applied to the left-out one, averaged). The boundary is the log10 ratio at which
the mean recovery crosses 0.5, by log-linear interpolation on the 25-point grid (resolution 0.21 log10 units; the
largest crossing is reported, +inf if never, -inf if always).
Outputs (results_sim/a43/): chunks/*.csv, grid.csv, boundaries.csv, config.json, log.txt.
Usage: python scripts/71_a43_envs.py [--pilot] [--n-jobs 3]
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_v] = "1"

import argparse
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
from pns import predsim_ext as px  # noqa: E402

OUT = ROOT / "results_sim" / "a43"
P, NOISE, H, K, LAM = 60, 1.0, 4, 1, 1e-3
TAU_Z, VAR_REF = 20.0, 2.5
RATIOS = np.logspace(-4, 1, 25)
ES, ROTS, DRIFTS = (2, 5, 10), (0, 30, 60), (False, True)
T_WIN, RW_VAR = 20_000, 2.0
SEEDS = range(10)          # 10 draws (compute; amendment)
MAX_HELDOUT = 5           # E = 10: leave-one-out over the first 5 environments only (compute; amendment)
METHODS = ("within", "pooled", "pooled_norm", "pooled_data", "common")


def draw_envs(E, rot, drift, seed):
    rng = np.random.default_rng([4343, seed, E, rot, int(drift)])
    lz = rng.standard_normal(P)
    lz /= np.linalg.norm(lz)
    envs = []
    for _ in range(E):
        o = rng.standard_normal(P)
        o -= (o @ lz) * lz
        o /= np.linalg.norm(o)
        th = np.radians(rot)
        lze = np.cos(th) * lz + np.sin(th) * o
        ld = rng.standard_normal(P)
        ld /= np.linalg.norm(ld)
        tau = float(np.exp(rng.uniform(np.log(100), np.log(3000))))
        var = float(rng.uniform(1, 4))
        lr = rng.standard_normal(P)
        lr /= np.linalg.norm(lr)
        envs.append({"lz": lze, "ld": ld, "tau": tau, "var": var, "lr": lr})
    return envs


def autocov(kind, var, tau, h, drift):
    """Latent autocovariance at lag h: stationary AR(1) (no drift variant) or exact expected window value."""
    if kind == "rw":
        return px.rw_window_autocov(px.rw_step_for_window_var(var, T_WIN), T_WIN, h)
    if drift:
        return px.ar1_window_autocov(var, tau, T_WIN, h)
    return var * np.exp(-h / tau)


class Envs:
    def __init__(self, envs, drift):
        self.envs, self.drift = envs, drift
        cols = [envs[0]["lz"]] + [e["lz"] for e in envs] + [e["ld"] for e in envs] + \
               ([e["lr"] for e in envs] if drift else [])
        self.B = ps.orth_cols(np.column_stack(cols))
        self.r = self.B.shape[1]
        # unit-z-variance parts; z part scales with Var(z)
        self.parts = []
        for e in envs:
            lz, ld = self.B.T @ e["lz"], self.B.T @ e["ld"]
            Cn, Cz = {}, {}
            for h in (0, H):
                Cn[h] = autocov("ar", e["var"], e["tau"], h, self.drift) * np.outer(ld, ld)
                if self.drift:
                    lr = self.B.T @ e["lr"]
                    Cn[h] = Cn[h] + autocov("rw", RW_VAR, None, h, True) * np.outer(lr, lr)
                Cz[h] = autocov("ar", 1.0, TAU_Z, h, self.drift) * np.outer(lz, lz)
            self.parts.append((Cn, Cz, lz))

    def moments(self, ratio):
        vz = ratio * VAR_REF
        out = []
        for Cn, Cz, lz in self.parts:
            C0 = Cn[0] + vz * Cz[0] + NOISE * np.eye(self.r)
            Ch = Cn[H] + vz * Cz[H]
            vzz = vz * autocov("ar", 1.0, TAU_Z, 0, self.drift)
            out.append({"C0": C0, "Ch": Ch, "cxz": lz * vzz, "vz": vzz})
        return out


def lam_of(C0, r):
    return LAM * (np.trace(C0) + (P - r) * NOISE) / P


def recov(W, m):
    c = px.recovery_from(m["C0"], m["cxz"][:, None], np.array([m["vz"]]), W)
    return float(c[0])


def fit(method, ms, r, rng):
    if method == "within":
        raise ValueError
    C0 = np.mean([m["C0"] for m in ms], 0)
    Ri = ps.psd_power(C0 + lam_of(C0, r) * np.eye(r), -0.5)
    Ms = [Ri @ m["Ch"] for m in ms]
    if method == "pooled_data":
        M = Ri @ np.mean([m["Ch"] for m in ms], 0)
        U = np.linalg.svd(M)[0]
        return Ri @ U[:, :K]
    Gs = [M @ M.T for M in Ms]
    if method == "pooled":
        G = sum(Gs)
    elif method == "pooled_norm":
        G = sum(g / np.trace(g) for g in Gs)
    elif method == "common":
        u, _, _ = px.common_direction(Gs, n_starts=20, rng=rng, iters=2000, tol=1e-10)
        return Ri @ u[:, None]
    else:
        raise ValueError(method)
    w, V = np.linalg.eigh(ps.sym(G))
    return Ri @ V[:, np.argsort(w)[::-1][:K]]


def within_enc(m, r):
    Ri = ps.psd_power(m["C0"] + lam_of(m["C0"], r) * np.eye(r), -0.5)
    U = np.linalg.svd(Ri @ m["Ch"])[0]
    return Ri @ U[:, :K]


def run_config(E, rot, drift, seed, pilot=False):
    f = OUT / "chunks" / f"E{E}_rot{rot}_drift{int(drift)}_seed{seed}{'_pilot' if pilot else ''}.csv"
    if f.exists():
        return
    env = Envs(draw_envs(E, rot, drift, seed), drift)
    rng = np.random.default_rng([4344, seed, E, rot, int(drift)])
    rows = []
    for ratio in (RATIOS[::4] if pilot else RATIOS):
        ms = env.moments(ratio)
        r = env.r
        Ww = [within_enc(m, r) for m in ms]
        res = {"within": ([recov(Ww[e], ms[e]) for e in range(E)],
                          [np.mean([recov(Ww[j], ms[e]) for j in range(E) if j != e]) for e in range(min(E, MAX_HELDOUT))])}
        for meth in METHODS[1:]:
            W = fit(meth, ms, r, rng)
            tr = [recov(W, m) for m in ms]
            ho = []
            for e in range(min(E, MAX_HELDOUT)):
                We = fit(meth, [ms[j] for j in range(E) if j != e], r, rng)
                ho.append(recov(We, ms[e]))
            res[meth] = (tr, ho)
        for meth, (tr, ho) in res.items():
            rows.append({"E": E, "rot": rot, "drift": drift, "seed": seed, "ratio": ratio, "method": meth,
                         "rec_train_mean": float(np.mean(tr)), "rec_train_min": float(np.min(tr)),
                         "share_train_recovered": float(np.mean(np.array(tr) >= 0.5)),
                         "rec_heldout_mean": float(np.mean(ho)),
                         "share_heldout_recovered": float(np.mean(np.array(ho) >= 0.5))})
    f.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(f, index=False)


def crossing(x, y, thr=0.5):
    ok = y >= thr
    if ok.all():
        return -np.inf
    if not ok[-1]:
        return np.inf
    i = np.nonzero(~ok)[0].max()
    return float(x[i] + (thr - y[i]) * (x[i + 1] - x[i]) / (y[i + 1] - y[i]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pilot", action="store_true")
    ap.add_argument("--n-jobs", type=int, default=3)
    args = ap.parse_args()
    from joblib import Parallel, delayed
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    seeds = [10_000] if args.pilot else list(SEEDS)
    cfgs = [(E, rot, dr, s) for s in seeds for E in ES for rot in ROTS for dr in DRIFTS]
    Parallel(n_jobs=args.n_jobs, verbose=5)(delayed(run_config)(*c, args.pilot) for c in cfgs)
    sfx = "_pilot" if args.pilot else ""
    grid = pd.concat([pd.read_csv(OUT / "chunks" / f"E{E}_rot{rot}_drift{int(dr)}_seed{s}{sfx}.csv")
                      for E, rot, dr, s in cfgs])
    grid.to_csv(OUT / f"grid{sfx}.csv", index=False)
    rows = []
    for key, g in grid.groupby(["E", "rot", "drift", "seed", "method"]):
        g = g.sort_values("ratio")
        x = np.log10(g.ratio.to_numpy())
        rows.append(dict(zip(["E", "rot", "drift", "seed", "method"], key),
                         boundary_train=crossing(x, g.rec_train_mean.to_numpy()),
                         boundary_heldout=crossing(x, g.rec_heldout_mean.to_numpy())))
    pd.DataFrame(rows).to_csv(OUT / f"boundaries{sfx}.csv", index=False)
    msg = f"{time.strftime('%H:%M:%S')} A43 done ({time.time() - t0:.0f} s): {len(cfgs)} configurations"
    print(msg)
    with open(OUT / f"log{sfx}.txt", "a") as fh:
        fh.write(msg + "\n")
    cfg = {"p": P, "noise": NOISE, "h": H, "k": K, "lambda_frac": LAM, "tau_z": TAU_Z,
           "ratio_definition": "Var(z) / 2.5 (mean of the nuisance variance distribution U(1, 4))",
           "ratios": RATIOS.tolist(), "E": ES, "rotations_deg": ROTS, "drift": DRIFTS, "rw_window_var": RW_VAR,
           "window_T": T_WIN, "seeds": seeds, "nuisance_tau": "log-uniform [100, 3000]",
           "nuisance_var": "uniform [1, 4]", "common_starts": 20,
           "git": subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip()}
    (OUT / f"config{sfx}.json").write_text(json.dumps(cfg, indent=1, default=float))


if __name__ == "__main__":
    main()
