"""A40 (METHODS_STUDY.md): nuisance-aware and alternative objectives, exact population (plus a finite-sample
check of the label-supervised objective).

Model: relevant z (time constant 20, variance ratio x 2), one nuisance d (time constant 500, variance 2), orthogonal
unit loadings (one fixed random orientation), p = 60, white noise 1, h = 4, k = 1, lambda_frac = 1e-3. Proxy
q = alpha d + beta z + e with Var(q) = 1, corr(q, d) = quality, corr(q, z) = contamination (cells with
quality^2 + contamination^2 >= 1 are infeasible and skipped).

Methods (each returns weights on the augmented observation [x; q]; x-only methods have a zero q weight):
  unsupervised  rrr, cca, pw0.5 (partial whitening beta = 0.5), pca_rrr (m = 10), innov (input x_t - B x_{t-1},
                B the population one-step regression; target x_{t+h}), diff (first differences at both ends);
                encoders learned on transformed inputs are evaluated as directions applied to x_t;
  proxy         resid (x residualised on q at the same time, at both ends; evaluated on residualised x_t),
                cond (input and target residualised on q_t: partial cross-covariance given the proxy at the input
                time; evaluated on residualised x_t);
  labels        mt_g{0.01,0.1,1} (G_h / tr G_h + gamma g g^T / ||g||^2, g = C_l^{-1/2} Cov(x, z));
  oracle        direct regression of z on x.
Normalised recovery uses the x-only ceiling (proxy methods may exceed 1). Chance: 200 random x-only subspaces per
ratio (model-specific).

Outputs (results_sim/a40/): at_ratios.csv (estimand: recovery at ratios 0.01, 0.1, 1), grid.csv (25-point ratio grid, every method / proxy cell: recovery of z and d,
predictive performance at h, chance), boundaries.csv (boundary log10 ratio per method and proxy cell),
finite_mt.csv (finite-sample multi-task with labels on 1% / 10% of time points, N = 20,000, seeds 0-19),
config.json, log.txt.  Usage: python scripts/68_a40_nuisance.py [--pilot] [--n-jobs 3]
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
from pns import predsim_ext as px  # noqa: E402

OUT = ROOT / "results_sim" / "a40"
P, NOISE, H, K, LAM = 60, 1.0, 4, 1, 1e-3
TAU_Z, TAU_D, VAR_D = 20.0, 500.0, 2.0
RATIOS = np.logspace(-4, 1, 25)
QUAL = (0.0, 0.3, 0.5, 0.7, 0.9, 0.99)
CONT = (0.0, 0.2, 0.5)
GAMMAS = (0.01, 0.1, 1.0)
AT_RATIOS = (0.01, 0.1, 1.0)
UNSUP = ("rrr", "cca", "pw0.5", "pca_rrr", "innov", "diff")
PROXY = ("resid", "cond")
LABEL = tuple(f"mt_g{g}" for g in GAMMAS)
LO, HI, NGRID, TOL = -4.0, 1.0, 26, 1e-3
EVAL_SEEDS = range(20)
FS_N, FS_RATIOS, FS_FRACS = 20_000, (0.01, 0.1, 1.0), (0.01, 0.1)
LOG = []


def log(msg):
    line = f"{time.strftime('%H:%M:%S')} {msg}"
    print(line, flush=True)
    LOG.append(line)


def loadings():
    return ps.make_loadings(P, 2, np.random.default_rng([4040, P]), 0.0, "orthogonal")


L_FULL = loadings()


def model_full(ratio):
    return ps.ar1_model([TAU_Z, TAU_D], [ratio * VAR_D, VAR_D], L_FULL, noise=NOISE, names=("z", "d"),
                        roles=("relevant", "nuisance"))


def proxy_params(ratio, qual, cont):
    vz = ratio * VAR_D
    alpha, beta = qual / np.sqrt(VAR_D), cont / np.sqrt(vz)
    rv = 1.0 - qual ** 2 - cont ** 2
    return np.array([[beta, alpha]]), rv


def x_moments(mr):
    """MomentSet-style helpers on the reduced x model."""
    return ps.PopMoments(mr)


def enc_unsup(method, mr):
    pm = ps.PopMoments(mr)
    r = mr.p
    if method == "rrr":
        return ps.enc_rrr(pm, H, K, LAM)
    if method == "cca":
        return ps.enc_cca(pm, H, K, LAM)
    if method == "pw0.5":
        return ps.enc_pw(pm, H, K, 0.5, LAM)
    if method == "pca_rrr":
        return ps.enc_pca_rrr(pm, H, K, 10, LAM)
    C0, C1 = mr.C(0), mr.C(1)
    if method == "innov":
        B = C1.T @ np.linalg.inv(C0)
        Cin = C0 - B @ C1 - C1.T @ B.T + B @ C0 @ B.T
        ms = px.MomentSet(Cin, {H: mr.C(H) - B @ mr.C(H + 1)}, cout=C0, p_full=mr.p_full, pad_var=NOISE)
        return ps.enc_rrr(ms, H, K, LAM)
    if method == "diff":
        Cin = 2 * C0 - C1 - C1.T
        cr = 2 * mr.C(H) - mr.C(H + 1) - mr.C(H - 1)
        ms = px.MomentSet(Cin, {H: cr}, p_full=mr.p_full, pad_var=2 * NOISE)
        return ps.enc_rrr(ms, H, K, LAM)
    raise ValueError(method)


def enc_label(gamma, mr):
    C0 = mr.C(0)
    lam = LAM * mr.lam_base
    Ri = ps.psd_power(C0 + lam * np.eye(mr.p), -0.5)
    M = Ri @ mr.C(H)
    G = M @ M.T
    g = Ri @ mr.Cxs(0)[:, 0]
    Gt = G / np.trace(G) + gamma * np.outer(g, g) / (g @ g)
    w, V = np.linalg.eigh(ps.sym(Gt))
    return Ri @ V[:, np.argsort(w)[::-1][:K]]


def enc_proxy(method, ma):
    """ma: reduced model with the proxy as an extra channel. Returns augmented weights (r + 1) x K."""
    r = ma.p
    Ca = {h: ma.C(h, aug=True) for h in (0, H)}
    Vq = Ca[0][r, r]
    b = Ca[0][:r, r] / Vq                                       # x on q_t
    Cin = Ca[0][:r, :r] - Vq * np.outer(b, b)
    CH = Ca[H]
    if method == "resid":
        cross = CH[:r, :r] - np.outer(b, CH[r, :r]) - np.outer(CH[:r, r], b) + CH[r, r] * np.outer(b, b)
    elif method == "cond":
        bh = CH[r, :r] / Vq                                     # x_{t+h} on q_t
        cross = CH[:r, :r] - Vq * np.outer(b, bh)
    else:
        raise ValueError(method)
    ms = px.MomentSet(Cin, {H: cross}, p_full=ma.p_full, pad_var=NOISE)
    W = ps.enc_rrr(ms, H, K, LAM)
    return np.vstack([W, -b[None, :] @ W])


def evaluate(Waug, ma, ceil):
    C0a, Cxsa = ma.C(0, aug=True), ma.Cxs(0, aug=True)
    return ps.r2_latents(Waug, C0a, Cxsa, ma.var_s) / ceil


def pad_q(W):
    return np.vstack([W, np.zeros((1, W.shape[1]))])


def rec_all(ratio, qual, cont):
    """Recovery of (z, d) for every method at one ratio and proxy cell (x-only methods ignore the proxy)."""
    mr = model_full(ratio).reduced()
    ceil = mr.r2_ceiling()
    Le, rv = proxy_params(ratio, qual, cont)
    ma = mr.with_extra(Le, rv)
    out = {}
    for m in UNSUP:
        W = enc_unsup(m, mr)
        out[m] = (evaluate(pad_q(W), ma, ceil), ps.pred_perf(mr, W, H))
    for g, m in zip(GAMMAS, LABEL):
        W = enc_label(g, mr)
        out[m] = (evaluate(pad_q(W), ma, ceil), ps.pred_perf(mr, W, H))
    for m in PROXY:
        out[m] = (evaluate(enc_proxy(m, ma), ma, ceil), np.nan)
    Wo = np.linalg.solve(mr.C(0), mr.Cxs(0)[:, [0]])
    out["oracle"] = (evaluate(pad_q(Wo), ma, ceil), ps.pred_perf(mr, Wo, H))
    return out


def feasible(q, c):
    return q ** 2 + c ** 2 < 1


def proxy_cells():
    return [(q, c) for q in QUAL for c in CONT if feasible(q, c)]


def grid_rows(cell, ratios=None):
    q, c = cell
    rows = []
    for ratio in (RATIOS if ratios is None else ratios):
        mr = model_full(ratio).reduced()
        ch = ps.chance_recovery(mr, K, 200, np.random.default_rng([4041, int(round(np.log10(ratio) * 1000)) + 10_000]))
        res = rec_all(ratio, q, c)
        ceil_z = float(mr.r2_ceiling()[0])
        for m, (rec, pp) in res.items():
            if m not in PROXY and (q, c) != (0.0, 0.0):
                continue                                         # x-only methods: stored once (proxy cell 0, 0)
            rows.append({"quality": q, "contamination": c, "ratio": ratio, "method": m,
                         "family": fam(m), "rec_z": rec[0], "rec_d": rec[1], "pred_perf_h": pp,
                         "ceil_z": ceil_z, "r2_z_raw": rec[0] * ceil_z,
                         "chance_z_mean": ch[:, 0].mean(), "chance_z_p95": np.quantile(ch[:, 0], 0.95),
                         "chance_d_p95": np.quantile(ch[:, 1], 0.95)})
    return rows


def fam(m):
    if m in UNSUP:
        return "unsupervised"
    if m in PROXY:
        return "proxy (nuisance measurement)"
    if m in LABEL:
        return "labels (privileged)"
    return "oracle"


def boundary_rows(cell):
    q, c = cell
    rows = []
    methods = list(PROXY) + ([*UNSUP, *LABEL] if (q, c) == (0.0, 0.0) else [])
    for m in methods:
        f = lambda x, m=m: rec_all(10 ** x, q, c)[m][0][0]
        b = ps.boundary_search(f, LO, HI, NGRID, TOL)
        bnd = b["boundary"]
        row = {"quality": q, "contamination": c, "method": m, "family": fam(m), "boundary_log10": bnd,
               "n_cross": b["n_cross"], "crossings": json.dumps([round(x, 4) for x in b["crossings"]])}
        if np.isfinite(bnd):
            mr = model_full(10 ** bnd).reduced()
            ch = ps.chance_recovery(mr, K, 200, np.random.default_rng(4042))
            row["chance_p95_at_boundary"] = float(np.quantile(ch[:, 0], 0.95))
            row["rec_d_just_above"] = float(rec_all(10 ** (bnd + 0.01), q, c)[m][0][1])
        rows.append(row)
    return rows


# ---------------------------------------------------------------- finite-sample multi-task
def finite_rows(seed):
    rows = []
    for ratio in FS_RATIOS:
        m = model_full(ratio)
        rng = np.random.default_rng([seed, int(round(np.log10(ratio) * 100)) + 400])
        X, S = ps.simulate(m, FS_N, rng)
        mom = ps.empirical_moments([X], [H])
        lam = LAM * mom.lam_base_h(H)
        Ri = ps.psd_power(mom.cin(H) + lam * np.eye(P), -0.5)
        M = Ri @ mom.cross(H)
        G = M @ M.T
        Wr = ps.enc_rrr(mom, H, K, LAM)
        rows.append({"seed": seed, "ratio": ratio, "method": "rrr", "label_frac": np.nan, "gamma": np.nan,
                     "rec_z": ps.recovery(m, Wr)[0], "rec_d": ps.recovery(m, Wr)[1]})
        # unsupervised spot check (added; finite-sample cost of innovations and differences)
        X0, X1 = X[:-1], X[1:]
        X0c, X1c = X0 - X0.mean(0), X1 - X1.mean(0)
        B = np.linalg.solve(X0c.T @ X0c, X0c.T @ X1c).T              # x_t ~ B x_{t-1}
        Xi = X1 - X0 @ B.T                                           # innovations at times 1..N-1
        inp, tgt = Xi[:-H], X[1 + H:]
        Cin = np.cov(inp.T, bias=True)
        Cx = (inp - inp.mean(0)).T @ (tgt - tgt.mean(0)) / len(inp)
        msi = px.MomentSet(Cin, {H: Cx}, p_full=P)
        msi.lam_base = float(np.trace(Cin)) / P
        Wi = ps.enc_rrr(msi, H, K, LAM)
        D = np.diff(X, axis=0)
        Wd = ps.enc_rrr(ps.empirical_moments([D], [H]), H, K, LAM)
        for nm, W in (("innov", Wi), ("diff", Wd)):
            rec = ps.recovery(m, W)
            rows.append({"seed": seed, "ratio": ratio, "method": nm, "label_frac": np.nan, "gamma": np.nan,
                         "rec_z": rec[0], "rec_d": rec[1]})
        for frac in FS_FRACS:
            lab = np.sort(rng.choice(FS_N, int(round(frac * FS_N)), replace=False))
            Xl, zl = X[lab], S[lab, 0]
            cxz = (Xl - Xl.mean(0)).T @ (zl - zl.mean()) / len(lab)
            g = Ri @ cxz
            for gamma in GAMMAS:
                Gt = G / np.trace(G) + gamma * np.outer(g, g) / (g @ g)
                w, V = np.linalg.eigh(ps.sym(Gt))
                W = Ri @ V[:, np.argsort(w)[::-1][:K]]
                rec = ps.recovery(m, W)
                rows.append({"seed": seed, "ratio": ratio, "method": f"mt_g{gamma}", "label_frac": frac,
                             "gamma": gamma, "rec_z": rec[0], "rec_d": rec[1]})
            Cl = (Xl - Xl.mean(0)).T @ (Xl - Xl.mean(0)) / len(lab)
            Wo = np.linalg.solve(Cl + LAM * np.trace(Cl) / P * np.eye(P), cxz)[:, None]
            rec = ps.recovery(m, Wo)
            rows.append({"seed": seed, "ratio": ratio, "method": "oracle_labelled_ridge", "label_frac": frac,
                         "gamma": np.nan, "rec_z": rec[0], "rec_d": rec[1]})
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pilot", action="store_true")
    ap.add_argument("--n-jobs", type=int, default=3)
    args = ap.parse_args()
    from joblib import Parallel, delayed
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    cells = proxy_cells()
    skipped = [(q, c) for q in QUAL for c in CONT if not feasible(q, c)]
    if args.pilot:
        cells = [(0.0, 0.0), (0.9, 0.0), (0.7, 0.5)]
    log(f"A40 start; {len(cells)} feasible proxy cells; infeasible skipped: {skipped}")
    # sanity: population oracle recovery = 1, chance, rule eigenvalues of RRR in this orthogonal model
    mr = model_full(0.1).reduced()
    ev = ps.objective_eigs(ps.PopMoments(mr), H, LAM)[0]
    rule = ps.rule_eigs("rrr", mr.var_s, np.exp(-H / np.array([TAU_Z, TAU_D])), NOISE, LAM * mr.lam_base)
    log(f"check ratio 0.1: exact eigs {np.round(ev, 6)} rule {np.round(np.sort(rule)[::-1], 6)}")
    grid = Parallel(n_jobs=args.n_jobs)(delayed(grid_rows)(c) for c in cells)
    grid = pd.DataFrame([r for g in grid for r in g])
    atr = Parallel(n_jobs=args.n_jobs)(delayed(grid_rows)(c, AT_RATIOS) for c in cells)
    pd.DataFrame([r for g in atr for r in g]).to_csv(OUT / f"at_ratios{'_pilot' if args.pilot else ''}.csv", index=False)
    bnds = Parallel(n_jobs=args.n_jobs)(delayed(boundary_rows)(c) for c in cells)
    bnds = pd.DataFrame([r for g in bnds for r in g])
    suffix = "_pilot" if args.pilot else ""
    grid.to_csv(OUT / f"grid{suffix}.csv", index=False)
    bnds.to_csv(OUT / f"boundaries{suffix}.csv", index=False)
    log(f"population done ({time.time() - t0:.0f} s): {len(grid)} grid rows, {len(bnds)} boundaries")
    seeds = [10_000, 10_001] if args.pilot else list(EVAL_SEEDS)
    fs = Parallel(n_jobs=args.n_jobs)(delayed(finite_rows)(s) for s in seeds)
    fs = pd.DataFrame([r for g in fs for r in g])
    fs.to_csv(OUT / f"finite_mt{suffix}.csv", index=False)
    log(f"finite-sample multi-task done ({time.time() - t0:.0f} s): {len(fs)} rows")
    cfg = {"p": P, "noise": NOISE, "h": H, "k": K, "lambda_frac": LAM, "tau_z": TAU_Z, "tau_d": TAU_D,
           "var_d": VAR_D, "ratios": RATIOS.tolist(), "quality": QUAL, "contamination": CONT,
           "infeasible_skipped": skipped, "gammas": GAMMAS, "boundary_search": [LO, HI, NGRID, TOL],
           "loadings": "orthogonal, one fixed random orientation (rng [4040, p])",
           "finite": {"N": FS_N, "ratios": FS_RATIOS, "label_fracs": FS_FRACS, "seeds": seeds},
           "git": subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip(),
           "pilot": args.pilot}
    (OUT / f"config{suffix}.json").write_text(json.dumps(cfg, indent=1, default=float))
    with open(OUT / f"log{suffix}.txt", "a") as f:
        f.write("\n".join(LOG) + "\n")


if __name__ == "__main__":
    main()
