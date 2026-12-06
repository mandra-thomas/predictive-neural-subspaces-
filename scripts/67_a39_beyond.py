"""A39 (METHODS_STUDY.md): beyond independent orthogonal latents. Rule failures (exact population solution
disagrees with the eigenvalue rule computed as if the latents were independent and orthogonal) versus objective
failures (the exact population solution does not recover the relevant latent).

Base model (all cases): p = 60, white noise 1, lambda_frac = 1e-3; relevant z (time constant 20), nuisance d (time
constant 500, variance 2), and a fast nuisance f (time constant 3, variance 1, loading orthogonal to all others; it
makes k = 2 non-trivial). Variance ratio = Var(z) / (Var(d) + Var(f)) = Var(z) / 3, 25-point grid 1e-4 to 10.
Loadings orthonormal (one fixed random orientation) unless the case changes them.
Methods RRR, CCA, PCA; h = 1, 4, 16; k = 1, 2.

Stationary cases (exact population, Model.reduced):
  a  loading cosine between z and d: 0, 0.3, 0.6, 0.9
  b  correlation between the z and d innovations: 0, 0.3, 0.6 (latents rescaled to the stated variances)
  c  coupling (unit-variance parametrisation, then rescaled): z drives d, or d drives z, 0.02, 0.05, 0.1
  d  z drives a high-variance observed latent w (time constant 50, variance 3): w_{t+1} = a_w w_t + kappa z_t +
     eta_w, with z's share of Var(w) 0.5 or 0.9 (d and f as in the base)
Nonstationary cases (expected windowed covariance, window T = 20,000, 200 Monte Carlo windows, seed 0; the expected
white-noise contribution sigma^2 I at lag 0 is added exactly; covariances between independent processes are set to
their exact value 0):
  e  intermittent relevance: z's loading on in random blocks (two-state Markov switching, on fraction 0.3, mean
     on-block 500 steps)
  f  piecewise-stationary nuisance: d's time constant alternates 50 / 2000 in blocks of 5,000 (Var 2 in both;
     random phase per window)
  g  rotating nuisance loading: d's loading rotates by 90 degrees (into an orthogonal direction) over the window
  h  random-walk nuisance: d replaced by a random walk whose expected window variance is 2
Rule inputs: each latent's marginal (windowed) variance and lag-h autocorrelation; for e the relevant latent's
contribution (on/off times z), for g the nuisance process d.

Outputs (results_sim/a39/): grid.csv (every case, level, method, h, k, ratio: exact recovery of every latent, rule
indicator, chance), boundaries.csv (exact and rule boundary log10 ratio per cell, number of crossings, chance at the
boundary), windowed/*.npz (Monte Carlo moments), config.json, log.txt.
Usage: python scripts/67_a39_beyond.py [--pilot] [--n-jobs 3]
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
from scipy.signal import lfilter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from pns import predsim as ps  # noqa: E402
from pns import predsim_ext as px  # noqa: E402

OUT = ROOT / "results_sim" / "a39"
P, NOISE, LAM = 60, 1.0, 1e-3
TAU_Z, TAU_D, VAR_D, TAU_F, VAR_F = 20.0, 500.0, 2.0, 3.0, 1.0
VAR_NUIS = VAR_D + VAR_F
HS, KS, METHODS = (1, 4, 16), (1, 2), ("rrr", "cca", "pca")
LAGS = (0, 1, 4, 16)
RATIOS = np.logspace(-4, 1, 25)
LO, HI, NGRID, TOL = -4.0, 1.0, 26, 1e-3
T_WIN, N_WIN = 20_000, 200
VAR_W = 3.0       # case d: w's variance (3, not 2: equal to Var(d) would tie PCA; found in the pilot)
CASES = {
    "a_cos": [0.0, 0.3, 0.6, 0.9],
    "b_innov_corr": [0.0, 0.3, 0.6],
    "c_z_drives_d": [0.02, 0.05, 0.1],
    "c_d_drives_z": [0.02, 0.05, 0.1],
    "d_z_drives_w": [0.5, 0.9],
    "e_intermittent": [0.3],
    "f_switching_tau": [5000],
    "g_rotating_loading": [90],
    "h_random_walk": [2.0],
}
NONSTAT = ("e_intermittent", "f_switching_tau", "g_rotating_loading", "h_random_walk")
LOG = []


def log(msg):
    line = f"{time.strftime('%H:%M:%S')} {msg}"
    print(line, flush=True)
    LOG.append(line)


def basis(n):
    return ps.make_loadings(P, n, np.random.default_rng([3939, P, n]), 0.0, "orthogonal")


# ---------------------------------------------------------------- stationary cases
def stationary_model(case, level, ratio):
    vz = ratio * VAR_NUIS
    if case == "d_z_drives_w":
        L = basis(4)
        a = np.exp(-1.0 / np.array([TAU_Z, 50.0, TAU_D, TAU_F]))
        phi = level
        kappa = np.sqrt(phi * (1 - a[1] ** 2) * (1 - a[1] * a[0]) / (1 + a[1] * a[0]))
        A = np.diag(a)
        A[1, 0] = kappa
        Q = np.diag([1 - a[0] ** 2, (1 - phi) * (1 - a[1] ** 2), 1 - a[2] ** 2, 1 - a[3] ** 2])
        m = ps.Model(A=A, Q=Q, L=L, R=NOISE, names=("z", "w", "d", "f"),
                     roles=("relevant", "z-driven", "nuisance", "nuisance"))
        return m.rescaled([vz, VAR_W, VAR_D, VAR_F])
    taus, var = [TAU_Z, TAU_D, TAU_F], [vz, VAR_D, VAR_F]
    names, roles = ("z", "d", "f"), ("relevant", "nuisance", "nuisance")
    if case == "a_cos":
        L = ps.make_loadings(P, 3, np.random.default_rng([3939, P, 3]), level, "orthogonal")
        return ps.ar1_model(taus, var, L, NOISE, names, roles)
    L = basis(3)
    if case == "b_innov_corr":
        C = np.eye(3)
        C[0, 1] = C[1, 0] = level
        return ps.ar1_model(taus, var, L, NOISE, names, roles, innov_corr=C)
    if case in ("c_z_drives_d", "c_d_drives_z"):
        cpl = np.zeros((3, 3))
        if case == "c_z_drives_d":
            cpl[1, 0] = level
        else:
            cpl[0, 1] = level
        return ps.coupled_model(taus, var, L, cpl, NOISE, names, roles)
    raise ValueError(case)


def stationary_moments(case, level, ratio):
    m = stationary_model(case, level, ratio)
    mr = m.reduced()
    C = {h: mr.C(h) for h in LAGS}
    var = m.var_s
    rho = {h: np.diag(m.Ss(h)) / var for h in HS}
    return dict(C=C, Cxs=mr.Cxs(0), var_s=var, lam_base=m.lam_base, rule_var=var, rule_rho=rho,
                names=m.names)


# ---------------------------------------------------------------- nonstationary cases (Monte Carlo windows)
def ar1(T, tau, var, rng):
    a = np.exp(-1.0 / tau)
    e = rng.standard_normal(T) * np.sqrt(var * (1 - a ** 2))
    e[0] = rng.standard_normal() * np.sqrt(var)
    return lfilter([1.0], [1.0, -a], e)


def sim_window(case, rng):
    """Returns U (T x r_u) signal components with fixed loadings, S (T x 3) latents (z, d, f), R (T x 3) rule
    processes, group labels of U columns. z has unit variance here (scaled later)."""
    T = T_WIN
    z = ar1(T, TAU_Z, 1.0, rng)
    f = ar1(T, TAU_F, VAR_F, rng)
    if case == "e_intermittent":
        p_on, mean_on = 0.3, 500.0
        mean_off = mean_on * (1 - p_on) / p_on
        st = np.empty(T, bool)
        st[0] = rng.random() < p_on
        u = rng.random(T)
        for t in range(1, T):
            st[t] = (u[t] >= 1 / mean_on) if st[t - 1] else (u[t] < 1 / mean_off)
        d = ar1(T, TAU_D, VAR_D, rng)
        zc = z * st
        return np.c_[zc, d, f], np.c_[z, d, f], np.c_[zc, d, f], (0, 1, 2)
    if case == "f_switching_tau":
        blk = 5000
        phase = rng.integers(0, 2 * blk)
        first = rng.integers(2)
        reg = (((np.arange(T) + phase) // blk) + first) % 2
        tau = np.where(reg == 0, 50.0, 2000.0)
        a = np.exp(-1.0 / tau)
        e = rng.standard_normal(T) * np.sqrt(VAR_D * (1 - a ** 2))
        d = np.empty(T)
        d[0] = rng.standard_normal() * np.sqrt(VAR_D)
        for t in range(1, T):
            d[t] = a[t] * d[t - 1] + e[t]
        return np.c_[z, d, f], np.c_[z, d, f], np.c_[z, d, f], (0, 1, 2)
    if case == "g_rotating_loading":
        d = ar1(T, TAU_D, VAR_D, rng)
        th = np.linspace(0, np.pi / 2, T)
        return np.c_[z, d * np.cos(th), d * np.sin(th), f], np.c_[z, d, f], np.c_[z, d, f], (0, 1, 1, 2)
    if case == "h_random_walk":
        sv = px.rw_step_for_window_var(VAR_D, T)
        d = np.cumsum(rng.standard_normal(T) * np.sqrt(sv))
        return np.c_[z, d, f], np.c_[z, d, f], np.c_[z, d, f], (0, 1, 2)
    raise ValueError(case)


def windowed_stats(case, seed=0, n_win=N_WIN):
    f = OUT / "windowed" / f"{case}_seed{seed}_n{n_win}.npz"
    if f.exists():
        z = np.load(f)
        return {k: z[k] for k in z.files}
    rng = np.random.default_rng([3939, seed, sum(map(ord, case))])
    acc = None
    for _ in range(n_win):
        U, S, R, grp = sim_window(case, rng)
        cu, cus, css = px.window_lagcov(U, LAGS, S)
        cr = px.window_lagcov(R, HS + (0,))
        cur = dict(**{f"Cuu{h}": cu[h] for h in LAGS}, Cus=cus, Css=css, **{f"Crr{h}": cr[h] for h in HS + (0,)})
        acc = cur if acc is None else {k: acc[k] + cur[k] for k in acc}
    out = {k: v / n_win for k, v in acc.items()}
    out["grp"] = np.array(grp)
    f.parent.mkdir(parents=True, exist_ok=True)
    np.savez(f, **out)
    return out


def nonstat_moments(case, ws, ratio):
    vz = ratio * VAR_NUIS
    gu = ws["grp"]
    gs = np.array([0, 1, 2])
    su = np.where(gu == 0, np.sqrt(vz), 1.0)
    ss = np.where(gs == 0, np.sqrt(vz), 1.0)
    same_uu = gu[:, None] == gu[None, :]
    same_us = gu[:, None] == gs[None, :]
    same_ss = gs[:, None] == gs[None, :]
    Lu = basis(len(gu))
    C = {}
    for h in LAGS:
        Cu = ws[f"Cuu{h}"] * same_uu * np.outer(su, su)
        C[h] = Lu.T @ Lu @ Cu @ Lu.T @ Lu                    # reduced coordinates: B = Lu (orthonormal)
        if h == 0:
            C[h] = ps.sym(C[h]) + NOISE * np.eye(len(gu))
    Cus = ws["Cus"] * same_us * np.outer(su, ss)
    Css = ws["Css"] * same_ss * np.outer(ss, ss)
    var_s = np.diag(Css).copy()
    Cxs = Lu.T @ Lu @ Cus
    sr = ss                                                   # rule processes share the latents' groups
    rule_var = np.diag(ws["Crr0"]) * sr ** 2
    rule_rho = {h: np.diag(ws[f"Crr{h}"]) / np.diag(ws["Crr0"]) for h in HS}
    lam_base = (np.trace(C[0]) + (P - len(gu)) * NOISE) / P
    return dict(C=C, Cxs=Cxs, var_s=var_s, lam_base=lam_base, rule_var=rule_var, rule_rho=rule_rho,
                names=("z", "d", "f"))


# ---------------------------------------------------------------- evaluation
class Cell:
    def __init__(self, case, level, ws=None):
        self.case, self.level, self.ws = case, level, ws
        self._cache = {}

    def mom(self, ratio):
        key = round(float(np.log10(ratio)), 10)
        if key not in self._cache:
            if self.case in NONSTAT:
                self._cache[key] = nonstat_moments(self.case, self.ws, ratio)
            else:
                self._cache[key] = stationary_moments(self.case, self.level, ratio)
            if len(self._cache) > 400:
                self._cache.pop(next(iter(self._cache)))
        return self._cache[key]

    def encoder(self, d, method, h, k):
        r = d["C"][0].shape[0]
        ms = px.MomentSet(d["C"][0], {hh: d["C"][hh] for hh in LAGS if hh}, p_full=P, pad_var=NOISE)
        ms.lam_base = d["lam_base"]
        if method == "rrr":
            return ps.enc_rrr(ms, h, k, LAM)
        if method == "cca":
            return ps.enc_cca(ms, h, k, LAM)
        if method == "pca":
            return ps.enc_pca(ms, k)
        raise ValueError(method)

    def recovery(self, ratio, method, h, k):
        d = self.mom(ratio)
        W = self.encoder(d, method, h, k)
        return px.recovery_from(d["C"][0], d["Cxs"], d["var_s"], W)

    def rule(self, ratio, method, h, k):
        d = self.mom(ratio)
        rho = d["rule_rho"][h] if method != "pca" else np.ones_like(d["rule_var"])
        return px.rule_ok(method, d["rule_var"], rho, NOISE, LAM * d["lam_base"], k, 0)

    def chance(self, ratio, k, n=200):
        d = self.mom(ratio)
        rng = np.random.default_rng([3940, k, int(round(np.log10(ratio) * 1000)) + 10_000])
        return px.chance_from(d["C"][0], d["Cxs"], d["var_s"], P, NOISE, k, n, rng)


def run_task(case, level, pilot=False):
    tag = f"{case}_{level}"
    fo = OUT / "chunks" / f"{tag}{'_pilot' if pilot else ''}.csv"
    fb = OUT / "chunks" / f"bnd_{tag}{'_pilot' if pilot else ''}.csv"
    if fo.exists() and fb.exists():
        return tag
    ws = windowed_stats(case, 0, 20 if pilot else N_WIN) if case in NONSTAT else None
    cell = Cell(case, level, ws)
    ratios = RATIOS[::4] if pilot else RATIOS
    rows, brows = [], []
    ch = {(r, k): cell.chance(r, k) for r in ratios for k in KS}
    for method in METHODS:
        for h in (HS if method != "pca" else (HS[0],)):
            for k in KS:
                for r in ratios:
                    rec = cell.recovery(r, method, h, k)
                    d = cell.mom(r)
                    c = ch[(r, k)]
                    row = {"case": case, "level": level, "method": method, "h": h, "k": k, "ratio": r,
                           "rule_recovered": bool(cell.rule(r, method, h, k)),
                           "chance_z_mean": c[:, 0].mean(), "chance_z_p95": np.quantile(c[:, 0], 0.95)}
                    ceil = px.ceiling_from(d["C"][0], d["Cxs"], d["var_s"])
                    for j, nm in enumerate(d["names"]):
                        row[f"rec_{nm}"] = rec[j]
                        row[f"ceilr2_{nm}"] = ceil[j]
                    row["rule_eig_z"] = float(ps.rule_eigs(method, d["rule_var"], d["rule_rho"][h] if method != "pca" else 1.0,
                                                          NOISE, LAM * d["lam_base"])[0])
                    rows.append(row)
                ex = ps.boundary_search(lambda x: cell.recovery(10 ** x, method, h, k)[0], LO, HI, NGRID, TOL)
                ru = ps.boundary_search(lambda x: float(cell.rule(10 ** x, method, h, k)), LO, HI, NGRID, TOL)
                b = ex["boundary"]
                br = {"case": case, "level": level, "method": method, "h": h, "k": k,
                      "exact_boundary": b, "exact_n_cross": ex["n_cross"],
                      "exact_crossings": json.dumps([round(x, 4) for x in ex["crossings"]]),
                      "rule_boundary": ru["boundary"], "rule_n_cross": ru["n_cross"],
                      "rule_crossings": json.dumps([round(x, 4) for x in ru["crossings"]])}
                if np.isfinite(b):
                    c = cell.chance(10 ** b, k)
                    br["chance_p95_at_boundary"] = float(np.quantile(c[:, 0], 0.95))
                    up = cell.recovery(10 ** min(b + 0.05, HI), method, h, k)
                    dn = cell.recovery(10 ** max(b - 0.05, LO), method, h, k)
                    for j, nm in enumerate(cell.mom(10 ** b)["names"]):
                        br[f"rec_{nm}_above"] = up[j]
                        br[f"rec_{nm}_below"] = dn[j]
                brows.append(br)
    fo.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(fo, index=False)
    pd.DataFrame(brows).to_csv(fb, index=False)
    return tag


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pilot", action="store_true")
    ap.add_argument("--n-jobs", type=int, default=3)
    args = ap.parse_args()
    from joblib import Parallel, delayed
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    tasks = [(c, lv) for c, lvs in CASES.items() for lv in lvs]
    if args.pilot:
        tasks = [("a_cos", 0.0), ("a_cos", 0.9), ("d_z_drives_w", 0.9), ("e_intermittent", 0.3),
                 ("h_random_walk", 2.0)]
    # checks: base case (a, cos 0) exact = rule eigenvalues; RW window variance; d-case variance share
    m = stationary_model("a_cos", 0.0, 0.01)
    ev = np.sort(ps.objective_eigs(ps.PopMoments(m.reduced()), 4, LAM)[0])[::-1]
    rl = np.sort(ps.rule_eigs("rrr", m.var_s, np.exp(-4 / np.array([TAU_Z, TAU_D, TAU_F])), NOISE,
                              LAM * m.lam_base))[::-1]
    log(f"check base exact eigs {ev} rule {rl}")
    md = stationary_model("d_z_drives_w", 0.9, 0.01)
    log(f"check case d: variances {md.var_s}, A[w,z] = {md.A[1, 0]:.4g}")
    log(f"{len(tasks)} tasks; pilot={args.pilot}")
    for c in NONSTAT:                                   # Monte Carlo moments first (shared by all methods)
        if any(t[0] == c for t in tasks):
            windowed_stats(c, 0, 20 if args.pilot else N_WIN)
            log(f"windowed moments {c} done ({time.time() - t0:.0f} s)")
    Parallel(n_jobs=args.n_jobs, verbose=5)(delayed(run_task)(c, lv, args.pilot) for c, lv in tasks)
    sfx = "_pilot" if args.pilot else ""
    grid = pd.concat([pd.read_csv(OUT / "chunks" / f"{c}_{lv}{sfx}.csv") for c, lv in tasks])
    bnd = pd.concat([pd.read_csv(OUT / "chunks" / f"bnd_{c}_{lv}{sfx}.csv") for c, lv in tasks])
    bnd["diff_exact_minus_rule"] = bnd.exact_boundary - bnd.rule_boundary
    grid.to_csv(OUT / f"grid{sfx}.csv", index=False)
    bnd.to_csv(OUT / f"boundaries{sfx}.csv", index=False)
    log(f"done ({time.time() - t0:.0f} s): {len(grid)} grid rows, {len(bnd)} boundary cells")
    cfg = {"p": P, "noise": NOISE, "lambda_frac": LAM, "tau_z": TAU_Z, "tau_d": TAU_D, "var_d": VAR_D,
           "tau_f": TAU_F, "var_f": VAR_F, "ratio_definition": "Var(z) / (Var(d) + Var(f))",
           "ratios": RATIOS.tolist(), "hs": HS, "ks": KS, "methods": METHODS, "cases": CASES,
           "window": {"T": T_WIN, "n_windows": 20 if args.pilot else N_WIN, "seed": 0},
           "boundary_search": [LO, HI, NGRID, TOL], "case_d_w": {"tau": 50, "var": VAR_W},
           "git": subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip(),
           "pilot": args.pilot}
    (OUT / f"config{sfx}.json").write_text(json.dumps(cfg, indent=1, default=float))
    with open(OUT / f"log{sfx}.txt", "a") as f:
        f.write("\n".join(LOG) + "\n")


if __name__ == "__main__":
    main()
