"""A36 (METHODS_STUDY.md): population phase diagrams of relevant-latent recovery, and the analytic eigenvalue rule
(ridge and noise included) against the exact population solution.

Exact population objectives only (pns.predsim, exact reduction to the loadings' span). For each cell of the
factorial grid and each method (RRR, CCA, PCA): the exact boundary variance ratio (relevant / total nuisance variance
at which normalised recovery of the relevant latent crosses 0.5; search on log10 ratio in [-6, 4], 41-point grid +
bisection to 1e-4), the rule's boundary (same search on the rule's top-k indicator, lambda recomputed per ratio), the
A35 form of the rule (no ridge, unit noise), and diagnostics at the boundary: nuisance recovery just below / above,
chance (200 random subspaces) at the boundary, exact vs rule eigenvalues, and eigenvector purity (largest normalised
recovery of z from a single exact objective direction; at a k = 1 boundary this equals 0.5 by construction, so the
mixing diagnostic is the transition width: the log10-ratio span over which exact recovery rises from 0.1 to 0.9,
zero for unmixed eigenvectors).

Usage: python scripts/64_a36_phase.py [--pilot] [--n-jobs 4]
Outputs: results_sim/a36/chunks/*.csv (restartable), cells.csv, config.json, log.txt.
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

OUT = ROOT / "results_sim" / "a36"
TAU_Z = (2, 5, 20, 80, 320)
HS = (1, 2, 4, 8, 16, 32, 64, 128)
KS = (1, 2, 4)
DESIGNS = {  # name: (n_d, cos01, others)
    "nd1_c0": (1, 0.0, "random"), "nd1_c0.5": (1, 0.5, "random"),
    "nd3_c0": (3, 0.0, "random"), "nd3_c0.5": (3, 0.5, "random"),
    "nd3_orth": (3, 0.0, "orthogonal"),            # added level (amendment 2026-12-06 04:05)
}
NUIS_TAUS = {1: (500,), 3: (50, 300, 2000)}
NOISES = (0.25, 1.0, 4.0)
PS = (20, 100)
LAMS = (0.0, 0.01, 1.0)
METHODS = ("rrr", "cca", "pca")
VAR_D_TOTAL = 2.0
LO, HI, NGRID, TOL = -6.0, 4.0, 41, 1e-4
LOADING_SEED = 0


def loadings(design, p):
    nd, c, others = DESIGNS[design]
    rng = np.random.default_rng([3636, p, nd, int(round(c * 10)), others == "orthogonal", LOADING_SEED])
    return ps.make_loadings(p, 1 + nd, rng, c, others)


class Cell:
    """Reduced exact model for one cell, as a function of log10 ratio."""

    def __init__(self, design, p, tau_z, noise):
        nd = DESIGNS[design][0]
        L = loadings(design, p)
        B, _ = np.linalg.qr(L)
        self.Lr = B.T @ L
        self.gram = L.T @ L
        self.taus = np.array((tau_z,) + NUIS_TAUS[nd], float)
        self.vd = VAR_D_TOTAL / nd
        self.nd, self.p, self.noise = nd, p, noise

    def variances(self, x):
        return np.array([VAR_D_TOTAL * 10 ** x] + [self.vd] * self.nd)

    def model(self, x):
        v = self.variances(x)
        a = np.exp(-1 / self.taus)
        lam_base = (float(np.sum(v * np.diag(self.gram))) + self.p * self.noise) / self.p
        return ps.Model(A=np.diag(a), Q=np.diag(v * (1 - a * a)), L=self.Lr, R=self.noise,
                        lam_base_override=lam_base, p_full=self.p)


def encoder(method, pm, h, k, lf):
    if method == "rrr":
        return ps.enc_rrr(pm, h, k, lf)
    if method == "cca":
        return ps.enc_cca(pm, h, k, lf)
    return ps.enc_pca(pm, k)


def exact_rec(cell, method, h, k, lf, x):
    m = cell.model(x)
    return ps.recovery(m, encoder(method, ps.PopMoments(m), h, k, lf))


def rule_ok(cell, method, h, k, lf, x, a35=False):
    v = cell.variances(x)
    rho = np.exp(-h / cell.taus)
    if a35:
        return ps.rule_rank_ok(method, v, rho, 1.0, 0.0, k)
    lam = lf * cell.model(x).lam_base
    return ps.rule_rank_ok(method, v, rho, cell.noise, lam, k)


def eig_diag(cell, method, h, k, lf, x):
    """Exact objective eigenvalues, rule eigenvalues (both sorted), eigenvector purity for z, exact rank of z's
    direction and the rule's rank of z, at log10 ratio x."""
    m = cell.model(x)
    pm = ps.PopMoments(m)
    if method == "pca":
        w, V = np.linalg.eigh(m.C(0))
        o = np.argsort(w)[::-1]
        ex, dirs = w[o], V[:, o]
    else:
        e, dirs, _ = ps.objective_eigs(pm, h, lf, 0.0 if method == "rrr" else 1.0)
        ex = e if method == "rrr" else np.sqrt(e)
    K = m.K
    recs = np.array([ps.recovery(m, dirs[:, [i]])[0] for i in range(K)])
    lam = lf * m.lam_base
    rule = ps.rule_eigs(method, cell.variances(x), np.exp(-h / cell.taus), cell.noise, lam)
    return {"exact_eigs": ex[:K], "rule_eigs": np.sort(rule)[::-1], "purity_z": float(recs.max()),
            "exact_rank_z": int(np.argmax(recs)) + 1, "rule_rank_z": int(np.sum(rule > rule[0])) + 1,
            "rule_log_margin": float(np.log10(rule[0] / np.sort(rule[1:])[::-1][k - 1])) if k <= cell.nd else np.inf}


def fin(v):
    return v if np.isfinite(v) else np.nan


def run_cell(design, p, tau_z, noise, h, k, lf, method, cell):
    nd = DESIGNS[design][0]
    row = {"design": design, "n_d": nd, "cos01": DESIGNS[design][1], "loadings_others": DESIGNS[design][2],
           "p": p, "tau_z": tau_z, "h": h, "k": k, "noise": noise, "lam_frac": lf, "method": method,
           "trivial_k_ge_K": k >= nd + 1}
    ex = ps.boundary_search(lambda x: exact_rec(cell, method, h, k, lf, x)[0], LO, HI, NGRID, TOL)
    ru = ps.boundary_search(lambda x: float(rule_ok(cell, method, h, k, lf, x)), LO, HI, NGRID, TOL)
    r35 = ps.boundary_search(lambda x: float(rule_ok(cell, method, h, k, lf, x, a35=True)), LO, HI, NGRID, TOL)
    b, br = ex["boundary"], ru["boundary"]
    row.update({"exact_log10_boundary": b, "rule_log10_boundary": br, "rule_a35_log10_boundary": r35["boundary"],
                "exact_n_cross": ex["n_cross"], "exact_crossings": ";".join(f"{c:.4f}" for c in ex["crossings"]),
                "rule_n_cross": ru["n_cross"],
                "exact_rec_max": float(ex["vals"].max()), "exact_rec_min": float(ex["vals"].min())})
    cat = lambda v: "always" if v == -np.inf else ("never" if v == np.inf else "finite")
    row["exact_cat"], row["rule_cat"] = cat(b), cat(br)
    row["diff_exact_minus_rule"] = (b - br) if (np.isfinite(b) and np.isfinite(br)) else np.nan
    row["diff_exact_minus_rule_a35"] = (b - r35["boundary"]) if (np.isfinite(b) and np.isfinite(r35["boundary"])) else np.nan
    # diagnostics at the exact boundary
    if np.isfinite(b):
        lo_r, hi_r = exact_rec(cell, method, h, k, lf, b - 0.01), exact_rec(cell, method, h, k, lf, b + 0.01)
        for j in range(1, nd + 1):
            row[f"nuis{j}_rec_below"] = float(lo_r[j])
            row[f"nuis{j}_rec_above"] = float(hi_r[j])
        m = cell.model(b)
        ch = ps.chance_recovery(m, k, 200, np.random.default_rng([3637, p, k, int(round((b + 10) * 1e4))]))[:, 0]
        row["chance_mean_at_boundary"] = float(ch.mean())
        row["chance_q95_at_boundary"] = float(np.quantile(ch, 0.95))
        d = eig_diag(cell, method, h, k, lf, b)
        row.update({"purity_z_at_exact": d["purity_z"], "exact_rank_z_at_exact": d["exact_rank_z"],
                    "rule_rank_z_at_exact": d["rule_rank_z"], "rule_log10_margin_at_exact": d["rule_log_margin"],
                    "eig_relerr_at_exact": float(np.max(np.abs(d["exact_eigs"] - d["rule_eigs"]) / d["rule_eigs"])),
                    "exact_eigs_at_exact": ";".join(f"{e:.4g}" for e in d["exact_eigs"]),
                    "rule_eigs_at_exact": ";".join(f"{e:.4g}" for e in d["rule_eigs"])})
        # transition width: log10 ratio span over which exact recovery goes from 0.1 to 0.9 (0 for a step,
        # i.e. unmixed eigenvectors; > 0 when the objective's eigenvectors mix z with nuisances)
        b10 = ps.boundary_search(lambda x: exact_rec(cell, method, h, k, lf, x)[0], LO, HI, NGRID, TOL, thr=0.1)
        b90 = ps.boundary_search(lambda x: exact_rec(cell, method, h, k, lf, x)[0], LO, HI, NGRID, TOL, thr=0.9)
        row["transition_width_10_90"] = b90["boundary"] - b10["boundary"]
    if np.isfinite(br):
        row["exact_rec_at_rule_boundary_minus"] = float(exact_rec(cell, method, h, k, lf, br - 0.01)[0])
        row["exact_rec_at_rule_boundary_plus"] = float(exact_rec(cell, method, h, k, lf, br + 0.01)[0])
    return row


def run_chunk(design, p, noise, pilot=False):
    path = OUT / "chunks" / f"{design}_p{p}_n{noise:g}{'_pilot' if pilot else ''}.csv"
    if path.exists():
        return str(path)
    rows = []
    taus = (5, 80) if pilot else TAU_Z
    hs = (1, 16, 128) if pilot else HS
    for tz in taus:
        cell = Cell(design, p, tz, noise)
        for h, k, lf, meth in itertools.product(hs, KS, LAMS, METHODS):
            if meth == "pca" and (h != hs[0]):        # PCA does not depend on h: computed once, copied
                continue
            r = run_cell(design, p, tz, noise, h, k, lf, meth, cell)
            if meth == "pca":
                for hh in hs:
                    rows.append({**r, "h": hh})
            else:
                rows.append(r)
    df = pd.DataFrame(rows)
    tmp = path.with_suffix(".tmp")
    df.to_csv(tmp, index=False)
    tmp.rename(path)
    return str(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pilot", action="store_true")
    ap.add_argument("--n-jobs", type=int, default=4)
    args = ap.parse_args()
    (OUT / "chunks").mkdir(parents=True, exist_ok=True)
    from joblib import Parallel, delayed
    t0 = time.time()
    jobs = list(itertools.product(DESIGNS, PS, NOISES))
    if args.pilot:
        jobs = [("nd1_c0", 20, 1.0), ("nd3_c0.5", 100, 0.25)]
    paths = Parallel(n_jobs=args.n_jobs, verbose=5)(delayed(run_chunk)(d, p, n, args.pilot) for d, p, n in jobs)
    df = pd.concat([pd.read_csv(pp) for pp in paths], ignore_index=True)
    name = "cells_pilot.csv" if args.pilot else "cells.csv"
    df.to_csv(OUT / name, index=False)
    if not args.pilot:
        df.to_csv(OUT / "cells.csv.gz", index=False)          # committed copy (the plain CSV is 9 MB)
    cfg = {"analysis": "A36", "tau_z": TAU_Z, "horizons": HS, "ranks": KS,
           "designs": {k: {"n_d": v[0], "cos01": v[1], "others": v[2], "nuisance_taus": NUIS_TAUS[v[0]]}
                       for k, v in DESIGNS.items()},
           "noise": NOISES, "p": PS, "lam_frac": LAMS, "methods": METHODS, "total_nuisance_variance": VAR_D_TOTAL,
           "search": {"lo": LO, "hi": HI, "n_grid": NGRID, "tol": TOL}, "loading_seed": LOADING_SEED,
           "loading_gram": {f"{d}_p{p}": np.round(loadings(d, p).T @ loadings(d, p), 4).tolist()
                            for d in DESIGNS for p in PS},
           "n_rows": int(len(df)), "seconds": round(time.time() - t0, 1),
           "git": subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"], capture_output=True,
                                 text=True).stdout.strip()}
    (OUT / ("config_pilot.json" if args.pilot else "config.json")).write_text(json.dumps(cfg, indent=1))
    print("rows", len(df), "seconds", round(time.time() - t0, 1))


if __name__ == "__main__":
    main()
