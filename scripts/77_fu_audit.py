"""FU-C (FOLLOWUPS_2026-12-06.md): mathematical audit of why the scalar per-latent eigenvalue rule fails in coupled
or non-orthogonal models, and an analytic multi-horizon positive control.

--part attrib   Population, exact (pns.predsim, models reduced to the loadings' span). Three families of two-latent
                models (relevant z, nuisance d; tau_d 500, var_d 2; p 20 or 100; noise 0.25, 1, 4; lambda_frac 0 or
                0.01; tau_z 5, 20, 80; horizon 1, 8, 64; rank 1):
                  overlap      loadings with cosine c in {0.25, 0.5, 0.75}, independent latents
                  correlated   orthogonal loadings, innovation correlation r in {0.3, 0.6, 0.9}
                  both         cosine 0.5 and innovation correlation 0.6
                For each model and method (RRR, CCA), on the log10 variance-ratio grid [-4, 2] (61 points, bisection
                1e-4): the exact boundary (normalised recovery >= 0.5), the rule's boundary, the boundary of the
                orthogonalised-loading twin and of the decorrelated twin (same marginal variances and time constants),
                the absolute-R^2 boundary (R^2 of z from the encoder >= 0.1), and at every grid point the exact
                normalised recovery, the absolute R^2, the ceiling R^2, the information I = -0.5 log(1 - R^2), and the
                normalised recovery of the nuisance-only encoder W = l_d (what z recovery the nuisance direction alone
                carries). Every grid point where the rule and the exact optimum disagree is classified (spec rules).
--part finite   For the models where the exact optimum recovers z at a ratio where the rule says it does not, at the
                midpoint (log10) between the exact and rule boundaries: learned RRR encoders at N = 2,000, 8,000 and
                32,000 (10 seeds each), population recovery of the learned encoder; the spiked-model reference 2p/l_z
                with l_z the z-dominated eigenvalue of the exact whitened objective.
--part multi    Analytic multi-horizon positive control (two constructions), exact verification and finite samples.
--part analyse  Classification counts and tables.
Usage: python scripts/77_fu_audit.py --part {attrib,finite,multi,analyse} [--n-jobs 4]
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

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from pns import predsim as ps  # noqa: E402

OUT = ROOT / "results_fu" / "audit"
LO, HI, NGRID, TOL = -4.0, 2.0, 61, 1e-4
TAU_D, VAR_D = 500.0, 2.0
PS_, NOISES, LAMS, TAUZ, HS = (20, 100), (0.25, 1.0, 4.0), (0.0, 0.01), (5, 20, 80), (1, 8, 64)
FAMILIES = {"overlap": [(c, 0.0) for c in (0.25, 0.5, 0.75)],
            "correlated": [(0.0, r) for r in (0.3, 0.6, 0.9)],
            "both": [(0.5, 0.6)]}
ABS_THR = 0.1
NS_FIN, SEEDS_FIN = (2000, 8000, 32000), range(10)


def loadings(p, cos):
    rng = np.random.default_rng([7707, p, int(round(cos * 100))])
    return ps.make_loadings(p, 2, rng, cos, "random")


def build(p, noise, tau_z, cos, rcorr, x, orth=False, decor=False):
    """Two-latent model at log10 ratio x (var_z = 10^x var_d)."""
    L = loadings(p, 0.0 if orth else cos)
    var = [10.0 ** x * VAR_D, VAR_D]
    ic = None if (decor or rcorr == 0) else np.array([[1.0, rcorr], [rcorr, 1.0]])
    return ps.ar1_model([tau_z, TAU_D], var, L, noise=noise, names=("z", "d"), innov_corr=ic)


def enc(method, m, h, lf):
    pm = ps.PopMoments(m)
    return ps.enc_rrr(pm, h, 1, lf) if method == "rrr" else ps.enc_cca(pm, h, 1, lf)


def quantities(method, p, noise, tau_z, cos, rcorr, h, lf, x, orth=False, decor=False):
    full = build(p, noise, tau_z, cos, rcorr, x, orth, decor)
    m = full.reduced()
    W = enc(method, m, h, lf)
    C0, Cxs = m.C(0), m.Cxs(0)
    r2 = ps.r2_latents(W, C0, Cxs, m.var_s)
    ceil = m.r2_ceiling()
    Wd = m.L[:, [1]]                                    # nuisance-only encoder (its loading, reduced coords)
    r2d = ps.r2_latents(Wd, C0, Cxs, m.var_s)
    return {"rec": float(r2[0] / ceil[0]), "r2_abs": float(r2[0]), "ceil": float(ceil[0]),
            "info": float(-0.5 * np.log(max(1 - r2[0], 1e-300))), "rec_nuis_enc": float(r2d[0] / ceil[0]),
            "rec_d": float(r2[1] / ceil[1])}


def rule_ok(method, p, noise, tau_z, h, lf, x):
    """The scalar rule: ridge lambda = lf * tr C(0) / p, per-latent eigenvalues from variance and rho^h only."""
    v = np.array([10.0 ** x * VAR_D, VAR_D])
    rho = np.exp(-h / np.array([tau_z, TAU_D]))
    lam = lf * (np.sum(v) + p * noise) / p
    return 1.0 if ps.rule_rank_ok(method, v, rho, noise, lam, 1, 0) else 0.0


def bnd(f, thr=0.5):
    b = ps.boundary_search(f, LO, HI, NGRID, TOL, thr)
    return b["boundary"], b["n_cross"], b["grid"], b["vals"]


def classify(q, rule, thr=0.5):
    """One grid point. Returns a label (spec FU-C, classification rules)."""
    ex = q["rec"] >= thr
    if bool(rule) == ex:
        return "agree"
    if ex and q["r2_abs"] < 0.05:
        return "metric_artefact"                          # rule says no; 'recovered' only in normalised terms
    if ex and q["rec_nuis_enc"] >= thr:
        return "inherited_via_nuisance"                   # the nuisance direction alone already carries it
    if ex:
        return "heuristic_pessimistic"                    # genuine eigenvector mixing toward z; rule too pessimistic
    if q["ceil"] < 0.05:
        return "heuristic_optimistic_absent"              # rule says yes, z barely linearly present at all
    return "heuristic_optimistic"                         # rule says yes, the population objective does not


def run_model(args):
    fam, cos, rcorr, p, noise, lf, tau_z, h, method = args
    f = OUT / "attrib" / f"{fam}_c{cos}_r{rcorr}_p{p}_n{noise}_l{lf}_t{tau_z}_h{h}_{method}.json"
    if f.exists():
        return
    rec = {"family": fam, "cos": cos, "rcorr": rcorr, "p": p, "noise": noise, "lam_frac": lf, "tau_z": tau_z, "h": h,
           "method": method}
    q = lambda x, **kw: quantities(method, p, noise, tau_z, cos, rcorr, h, lf, x, **kw)  # noqa: E731
    rec["b_exact"], rec["ncross_exact"], grid, _ = bnd(lambda x: q(x)["rec"])
    rec["b_rule"], _, _, _ = bnd(lambda x: rule_ok(method, p, noise, tau_z, h, lf, x))
    rec["b_orth_twin"], _, _, _ = bnd(lambda x: q(x, orth=True)["rec"])
    rec["b_decor_twin"], _, _, _ = bnd(lambda x: q(x, decor=True)["rec"])
    rec["b_abs"], _, _, _ = bnd(lambda x: q(x)["r2_abs"], ABS_THR)
    pts = []
    for x in grid:
        qq = q(x)
        rl = rule_ok(method, p, noise, tau_z, h, lf, x)
        pts.append({"x": float(x), "rule": rl, **qq, "label": classify(qq, rl)})
    rec["points"] = pts
    f.write_text(json.dumps(rec, default=float))


def part_attrib(n_jobs):
    from joblib import Parallel, delayed
    (OUT / "attrib").mkdir(parents=True, exist_ok=True)
    tasks = [(fam, c, r, p, n, lf, tz, h, m) for fam, lv in FAMILIES.items() for c, r in lv for p in PS_
             for n in NOISES for lf in LAMS for tz in TAUZ for h in HS for m in ("rrr", "cca")]
    Parallel(n_jobs=n_jobs, verbose=2)(delayed(run_model)(t) for t in tasks)


# ---------------------------------------------------------------- finite samples
def part_finite(n_jobs):
    import pandas as pd
    from joblib import Parallel, delayed
    rows = [json.loads(f.read_text()) for f in (OUT / "attrib").glob("*_rrr.json")]
    cand = [r for r in rows if np.isfinite(r["b_exact"]) and np.isfinite(r["b_rule"]) and
            r["b_exact"] < r["b_rule"] - 0.2 and r["ncross_exact"] == 1 and r["lam_frac"] == 0.01 and r["noise"] == 1.0]
    rng = np.random.default_rng(7708)
    cand = sorted(cand, key=lambda r: (r["family"], r["p"], r["tau_z"], r["h"], r["cos"], r["rcorr"]))
    if len(cand) > 12:
        cand = [cand[i] for i in sorted(rng.choice(len(cand), 12, replace=False))]
    (OUT / "finite").mkdir(parents=True, exist_ok=True)
    tasks = [(c, N, s) for c in cand for N in NS_FIN for s in SEEDS_FIN]
    res = Parallel(n_jobs=n_jobs, verbose=2)(delayed(finite_one)(c, N, s) for c, N, s in tasks)
    pd.DataFrame(res).to_csv(OUT / "finite" / "finite.csv", index=False)


def finite_one(c, N, seed):
    x = 0.5 * (c["b_exact"] + c["b_rule"])
    m = build(c["p"], c["noise"], c["tau_z"], c["cos"], c["rcorr"], x)
    rng = np.random.default_rng([7709, seed, N, c["p"], c["tau_z"], c["h"], int(c["cos"] * 100), int(c["rcorr"] * 100)])
    X, _ = ps.simulate(m, N, rng)
    mom = ps.empirical_moments([X], [c["h"]])
    W = ps.enc_rrr(mom, c["h"], 1, c["lam_frac"])
    rec_learn = float(ps.recovery(m, W)[0])
    pm = ps.PopMoments(m)
    ev, _, _ = ps.objective_eigs(pm, c["h"], c["lam_frac"])
    Wpop = ps.enc_rrr(pm, c["h"], 1, c["lam_frac"])
    return {"family": c["family"], "cos": c["cos"], "rcorr": c["rcorr"], "p": c["p"], "tau_z": c["tau_z"], "h": c["h"],
            "x": x, "N": N, "seed": seed, "rec_learned": rec_learn, "rec_pop": float(ps.recovery(m, Wpop)[0]),
            "lambda1": float(ev[0]), "lambda2": float(ev[1]), "spiked_2p_over_lambda2": float(2 * c["p"] / ev[1]),
            "spiked_2p_over_lambda1": float(2 * c["p"] / ev[0])}


# ---------------------------------------------------------------- multi-horizon positive control
def construct(targets, h1, h2, noise=1.0):
    """targets: {name: (a, b)} desired per-latent RRR eigenvalues at h1 and h2 (orthonormal loadings, lambda 0):
    e(h) = c rho^(2h), c = v^2 / (v + noise). Returns taus and variances."""
    out = {}
    for nm, (a, b) in targets.items():
        rho = (b / a) ** (1.0 / (2 * (h2 - h1)))
        c = a / rho ** (2 * h1)
        v = 0.5 * (c + np.sqrt(c * c + 4 * c * noise))
        out[nm] = {"tau": float(-1.0 / np.log(rho)), "var": float(v), "rho": float(rho), "c": float(c)}
    return out


CONSTRUCTIONS = {
    "narrow": {"z": (0.95, 0.30), "n1": (1.0, 0.01), "n2": (0.60, 0.59)},
    "wide": {"z": (0.95, 0.45), "n1": (1.0, 0.001), "n2": (0.50, 0.49)},
}
H1, H2, P_MH = 1, 16, 20


def part_multi(n_jobs):
    from joblib import Parallel, delayed
    (OUT / "multi").mkdir(parents=True, exist_ok=True)
    res = {}
    for nm, tg in CONSTRUCTIONS.items():
        par = construct(tg, H1, H2)
        L = ps.make_loadings(P_MH, 3, np.random.default_rng(7710), 0.0, "orthogonal")
        m = ps.ar1_model([par[k]["tau"] for k in ("z", "n1", "n2")], [par[k]["var"] for k in ("z", "n1", "n2")], L,
                         noise=1.0, names=("z", "n1", "n2"))
        pm = ps.PopMoments(m)
        r = {"params": par}
        rule = {k: [ps.rule_eigs("rrr", [par[k]["var"]], [par[k]["rho"] ** h], 1.0)[0] for h in (H1, H2)] for k in par}
        r["rule_eigs_h1_h2"] = rule
        r["exact_eigs_h1"] = ps.objective_eigs(pm, H1)[0][:3].tolist()
        r["exact_eigs_h2"] = ps.objective_eigs(pm, H2)[0][:3].tolist()
        r["rec_single_h1"] = ps.recovery(m, ps.enc_rrr(pm, H1, 1)).tolist()
        r["rec_single_h2"] = ps.recovery(m, ps.enc_rrr(pm, H2, 1)).tolist()
        r["rec_multi"] = ps.recovery(m, ps.enc_multi(pm, (H1, H2), 1, 0.0, "uniform")).tolist()
        Mst, _, _ = ps.multi_G_stack(pm, (H1, H2), 0.0, "uniform")
        r["exact_eigs_multi"] = (np.linalg.svd(Mst, compute_uv=False)[:3] ** 2).tolist()
        r["verified"] = bool(r["rec_single_h1"][0] < 0.5 and r["rec_single_h2"][0] < 0.5 and r["rec_multi"][0] >= 0.5)
        sums = {k: sum(v) for k, v in rule.items()}
        r["multi_margin"] = float(sums["z"] / max(sums["n1"], sums["n2"]) - 1)
        r["single_margins"] = {"h1": float(max(rule["n1"][0], rule["n2"][0]) / rule["z"][0] - 1),
                               "h2": float(max(rule["n1"][1], rule["n2"][1]) / rule["z"][1] - 1)}
        fin = Parallel(n_jobs=n_jobs)(delayed(multi_finite)(m, N, s) for N in (10_000, 100_000, 1_000_000)
                                      for s in range(5))
        r["finite"] = fin
        res[nm] = r
    (OUT / "multi" / "multi.json").write_text(json.dumps(res, indent=1, default=float))


def multi_finite(m, N, seed):
    X, _ = ps.simulate(m, N, np.random.default_rng([7711, N, seed]))
    mom = ps.empirical_moments([X], [H1, H2], common_inputs=True)
    out = {"N": N, "seed": seed}
    out["rec_multi"] = float(ps.recovery(m, ps.enc_multi(mom, (H1, H2), 1, 0.0, "uniform"))[0])
    for h in (H1, H2):
        out[f"rec_single_h{h}"] = float(ps.recovery(m, ps.enc_rrr(mom, h, 1, 0.0))[0])
    return out


# ---------------------------------------------------------------- analysis
def part_analyse():
    import pandas as pd
    rows, pts = [], []
    for f in (OUT / "attrib").glob("*.json"):
        r = json.loads(f.read_text())
        P = r.pop("points")
        rows.append(r)
        for q in P:
            pts.append({**{k: r[k] for k in ("family", "cos", "rcorr", "p", "noise", "lam_frac", "tau_z", "h",
                                             "method")}, **q})
    df = pd.DataFrame(rows)
    pt = pd.DataFrame(pts)
    for c in ("b_exact", "b_rule", "b_orth_twin", "b_decor_twin", "b_abs"):
        df[c] = df[c].replace([np.inf, -np.inf], np.nan)
    df["diff_exact_rule"] = df.b_exact - df.b_rule
    # attribution: which twin restores agreement with the rule (|twin - rule| < 0.05 while |exact - rule| >= 0.1)
    df["orth_twin_restores"] = (abs(df.b_orth_twin - df.b_rule) < 0.05) & (abs(df.diff_exact_rule) >= 0.1)
    df["decor_twin_restores"] = (abs(df.b_decor_twin - df.b_rule) < 0.05) & (abs(df.diff_exact_rule) >= 0.1)
    df.to_csv(OUT / "attrib_models.csv", index=False)
    lab = pt.groupby(["family", "method", "label"]).size().unstack(fill_value=0)
    lab.to_csv(OUT / "attrib_labels.csv")
    summ = df.groupby(["family", "method"]).agg(
        n=("b_exact", "size"), n_disagree=("diff_exact_rule", lambda s: int((abs(s) >= 0.1).sum())),
        median_diff=("diff_exact_rule", "median"), min_diff=("diff_exact_rule", "min"),
        max_diff=("diff_exact_rule", "max"), n_nonmonotone=("ncross_exact", lambda s: int((s > 1).sum())),
        n_orth_restores=("orth_twin_restores", "sum"), n_decor_restores=("decor_twin_restores", "sum"),
        median_abs_minus_exact=("b_abs", lambda s: float(np.nanmedian(s - df.loc[s.index, "b_exact"])))).reset_index()
    summ.to_csv(OUT / "attrib_summary.csv", index=False)
    out = {"attrib_summary": summ.to_dict(orient="records"), "labels": lab.reset_index().to_dict(orient="records")}
    ff = OUT / "finite" / "finite.csv"
    if ff.exists():
        fin = pd.read_csv(ff)
        g = fin.groupby(["family", "cos", "rcorr", "p", "tau_z", "h", "N"]).agg(
            median_rec=("rec_learned", "median"), rec_pop=("rec_pop", "first"),
            n_recovered=("rec_learned", lambda s: int((s >= 0.5).sum())),
            spiked=("spiked_2p_over_lambda1", "first")).reset_index()
        g.to_csv(OUT / "finite" / "finite_summary.csv", index=False)
        at8k = g[g.N == 8000]
        out["finite_at_8000"] = {"n_models": int(len(at8k)), "n_median_recovered": int((at8k.median_rec >= 0.5).sum())}
    fm = OUT / "multi" / "multi.json"
    if fm.exists():
        mj = json.loads(fm.read_text())
        out["multi"] = {k: {kk: v[kk] for kk in ("verified", "multi_margin", "single_margins", "rec_single_h1",
                                                  "rec_single_h2", "rec_multi")} for k, v in mj.items()}
    (OUT / "summary.json").write_text(json.dumps(out, indent=1, default=float))
    print(summ.to_string())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", required=True, choices=["attrib", "finite", "multi", "analyse"])
    ap.add_argument("--n-jobs", type=int, default=4)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    git = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip()
    (OUT / f"config_{a.part}.json").write_text(json.dumps({"git": git, "started": time.strftime("%Y-%m-%d %H:%M:%S")}))
    if a.part == "attrib":
        part_attrib(a.n_jobs)
    elif a.part == "finite":
        part_finite(a.n_jobs)
    elif a.part == "multi":
        part_multi(a.n_jobs)
    else:
        part_analyse()


if __name__ == "__main__":
    main()
