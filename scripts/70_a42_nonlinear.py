"""A42 (METHODS_STUDY.md, pilot): nonlinear predictive representation learning. Does a more expressive predictive
model recover the weak relevant latent, or only predict the nuisance better?

Data (seed 0 for every trajectory set; training T = 20,000, two independent test trajectories of 20,000):
  (i)  linear-Gaussian A37 base model at variance ratio 0.05: z (time constant 20, variance 0.1), d (time constant
       500, variance 2), orthonormal loadings, p = 30, white noise 1;
  (ii) nonlinear observations of the same latents: counts ~ Poisson(softplus(L s + 1)) per 0.1 s bin (the softplus
       is the expected count per bin), observations sqrt(counts).
Inputs and targets are z-scored with the training means and SDs (all models see the same standardised data).
h = 4; bottleneck k = 1 or 2.
Models: rrr (closed form, lambda_frac 1e-3), lin_mlp (linear encoder, 64-tanh MLP head), mlp_lin (64-tanh MLP
encoder, linear head), mlp_mlp, hist_mlp (MLP encoder over x_{t-4..t}, MLP head) and its matched-history linear
control hist_rrr (RRR on the stacked 5-lag input). Training: Adam, MSE on x_{t+h}, 150 epochs, batch 256, learning
rate 1e-3, initialisation seeds 0, 1, 2; no hyperparameter search.
Metrics: test predictive R^2; z and d decodability from the bottleneck on the test trajectories with a linear probe
and a small MLP probe (32 tanh units), both fitted on the training trajectory; normalised by the test R^2 of a linear
readout of the latent from all of x_t (fitted on training); chance = 95th percentile over 200 random linear
k-dimensional projections of x_t (linear probe); optimisation check: training MSE of each network against the RRR
training MSE at the same k (history networks against hist_rrr); a network worse than its RRR is flagged.
Outputs (results_sim/a42/): runs.csv, chance.csv, curves/*.npy (training loss per epoch), config.json, log.txt.
Usage: python scripts/70_a42_nonlinear.py [--pilot] [--n-jobs 3]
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

OUT = ROOT / "results_sim" / "a42"
P, H, T, NTEST, LAM = 30, 4, 20_000, 2, 1e-3
TAU_Z, TAU_D, VAR_D, RATIO = 20.0, 500.0, 2.0, 0.05
KS, INIT_SEEDS = (1, 2), (0, 1, 2)
EPOCHS, BATCH, LR, HIDDEN, NLAG = 150, 256, 1e-3, 64, 5
NETS = {"lin_mlp": (0, HIDDEN), "mlp_lin": (HIDDEN, 0), "mlp_mlp": (HIDDEN, HIDDEN), "hist_mlp": (HIDDEN, HIDDEN)}


def model():
    L = ps.make_loadings(P, 2, np.random.default_rng([4242, P]), 0.0, "orthogonal")
    return ps.ar1_model([TAU_Z, TAU_D], [RATIO * VAR_D, VAR_D], L, noise=1.0, names=("z", "d"))


def softplus(x):
    return np.logaddexp(0, x)


def make_data(kind, seed=0):
    m = model()
    rng = np.random.default_rng([4243, seed, kind == "poisson"])
    sets = []
    for _ in range(1 + NTEST):
        S = ps.simulate_latents(m, T, rng)
        if kind == "linear":
            X = S @ m.L.T + rng.standard_normal((T, P))
        else:
            X = np.sqrt(rng.poisson(softplus(S @ m.L.T + 1.0)).astype(float))
        sets.append((X, S))
    return sets


def pairs(X, hist):
    """(input, target) for horizon H; with hist, the input stacks x_{t-4..t}."""
    if not hist:
        return X[:-H], X[H:]
    n = len(X)
    idx = np.arange(NLAG - 1, n - H)
    inp = np.hstack([X[idx - j] for j in range(NLAG)])
    return inp, X[idx + H]


def lin_r2(Ftr, ytr, Fte, yte):
    A = np.c_[np.ones(len(Ftr)), Ftr]
    b = np.linalg.lstsq(A, ytr, rcond=None)[0]
    pred = np.c_[np.ones(len(Fte)), Fte] @ b
    return 1 - np.sum((yte - pred) ** 2, 0) / np.sum((yte - ytr.mean(0)) ** 2, 0)


def latents_at(S, hist):
    """Latent values aligned with the inputs of pairs(): s_t for the (last) input time t."""
    return S[NLAG - 1:len(S) - H] if hist else S[:-H]


def run_cell(kind, k, pilot=False, part="all"):
    """part: 'all', 'base' (ceilings, chance, RRR and hist_rrr rows) or one network name (its 3 seeds)."""
    f = OUT / "cells" / f"{kind}_k{k}_{part}{'_pilot' if pilot else ''}.json"
    if f.exists():
        return json.loads(f.read_text())
    sets = make_data(kind)
    Xtr_raw, Str = sets[0]
    mu, sd = Xtr_raw.mean(0), Xtr_raw.std(0)
    Z = [((X - mu) / sd, S) for X, S in sets]
    epochs = 15 if pilot else EPOCHS
    rows, chance = [], []
    # ceilings: linear readout of each latent from all of x_t (and from the 5-lag history)
    ceil = {}
    for hist in (False, True):
        itr, _ = pairs(Z[0][0], hist)
        te = [pairs(Xt, hist)[0] for Xt, _ in Z[1:]]
        ste = np.vstack([latents_at(St, hist) for _, St in Z[1:]])
        ceil[hist] = lin_r2(itr, latents_at(Str, hist), np.vstack(te), ste)
    # chance: random k-dimensional linear projections of x_t, linear probe (normalised by the x_t ceiling)
    itr, _ = pairs(Z[0][0], False)
    ite = np.vstack([pairs(Xt, False)[0] for Xt, _ in Z[1:]])
    s_tr, s_te = latents_at(Str, False), np.vstack([latents_at(St, False) for _, St in Z[1:]])
    rng_c = np.random.default_rng([4244, k, kind == "poisson"])
    for _ in range(200):
        R = rng_c.standard_normal((P, k))
        chance.append(lin_r2(itr @ R, s_tr, ite @ R, s_te) / ceil[False])
    chance = np.array(chance)
    # closed-form RRR (and matched-history RRR)
    rrr_loss = {}
    for hist, name in ((False, "rrr"), (True, "hist_rrr")):
        itr, otr = pairs(Z[0][0], hist)
        Cin = np.cov(itr.T, bias=True)
        Cx = (itr - itr.mean(0)).T @ (otr - otr.mean(0)) / len(itr)
        ms = px.MomentSet(Cin, {H: Cx})
        W = ps.enc_rrr(ms, H, k, LAM)
        Ftr = itr @ W
        A = np.c_[np.ones(len(Ftr)), Ftr]
        B = np.linalg.lstsq(A, otr, rcond=None)[0]
        rrr_loss[hist] = float(np.mean((otr - A @ B) ** 2))
        te = [pairs(Xt, hist) for Xt, _ in Z[1:]]
        ite, ote = np.vstack([a for a, _ in te]), np.vstack([b for _, b in te])
        Fte = ite @ W
        pred = np.c_[np.ones(len(Fte)), Fte] @ B
        test_r2 = float(1 - np.sum((ote - pred) ** 2) / np.sum((ote - otr.mean(0)) ** 2))
        if part in ("all", "base"):
            rows.append(evaluate(name, kind, k, None, Ftr, Fte, Str, [S for _, S in Z[1:]], hist, ceil,
                                 rrr_loss[hist], rrr_loss[hist], test_r2, np.nan))
    for name, (eh, hh) in NETS.items():
        if part not in ("all", name):
            continue
        hist = name.startswith("hist")
        itr, otr = pairs(Z[0][0], hist)
        te = [pairs(Xt, hist) for Xt, _ in Z[1:]]
        ite, ote = np.vstack([a for a, _ in te]), np.vstack([b for _, b in te])
        for seed in INIT_SEEDS:
            net = px.EncDec(itr.shape[1], P, k, eh, hh, np.random.default_rng([4245, seed, k]))
            t0 = time.time()
            hist_loss = px.train(net, itr, otr, epochs, BATCH, LR, np.random.default_rng([4246, seed, k]))
            (OUT / "curves").mkdir(parents=True, exist_ok=True)
            np.save(OUT / "curves" / f"{kind}_k{k}_{name}_s{seed}{'_pilot' if pilot else ''}.npy", hist_loss)
            test_r2 = float(1 - np.sum((ote - net.predict(ite)) ** 2) / np.sum((ote - otr.mean(0)) ** 2))
            rows.append(evaluate(name, kind, k, seed, net.encode(itr), net.encode(ite), Str,
                                 [S for _, S in Z[1:]], hist, ceil, float(hist_loss[-1]), rrr_loss[hist], test_r2,
                                 time.time() - t0))
    out = {"rows": rows, "chance_p95": np.quantile(chance, 0.95, axis=0).tolist(),
           "chance_mean": chance.mean(0).tolist(), "ceil_x": ceil[False].tolist(), "ceil_hist": ceil[True].tolist()}
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(out, default=float))
    return out


def evaluate(name, kind, k, seed, Ftr, Fte, Str, Ste_list, hist, ceil, train_loss, rrr_loss, test_r2, secs):
    s_tr = latents_at(Str, hist)
    s_te = np.vstack([latents_at(S, hist) for S in Ste_list])
    lin = lin_r2(Ftr, s_tr, Fte, s_te)
    mlp = []
    for j in range(2):
        pr = px.MLPProbe(Ftr.shape[1], np.random.default_rng([4247, j, k, 0 if seed is None else seed])).fit(Ftr, s_tr[:, j])
        pred = pr.predict(Fte)
        mlp.append(1 - np.sum((s_te[:, j] - pred) ** 2) / np.sum((s_te[:, j] - s_tr[:, j].mean()) ** 2))
    return {"data": kind, "k": k, "model": name, "init_seed": seed, "history": hist,
            "train_mse": train_loss, "rrr_train_mse_same_k": rrr_loss,
            "opt_failure": bool(train_loss > rrr_loss * 1.001) if seed is not None else False,
            "test_pred_r2": test_r2, "lin_r2_z": float(lin[0]), "lin_r2_d": float(lin[1]),
            "mlp_r2_z": float(mlp[0]), "mlp_r2_d": float(mlp[1]),
            "rec_lin_z": float(lin[0] / ceil[False][0]), "rec_lin_d": float(lin[1] / ceil[False][1]),
            "rec_mlp_z": float(mlp[0] / ceil[False][0]), "rec_mlp_d": float(mlp[1] / ceil[False][1]),
            "train_seconds": secs}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pilot", action="store_true")
    ap.add_argument("--n-jobs", type=int, default=3)
    args = ap.parse_args()
    from joblib import Parallel, delayed
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    cells = [(kind, k) for kind in ("linear", "poisson") for k in KS]
    parts = ["base"] + list(NETS)            # one task per (cell, part) so that the workers stay busy
    tasks = [(kind, k, pt) for pt in reversed(parts) for kind, k in cells]
    res = Parallel(n_jobs=args.n_jobs)(delayed(run_cell)(kind, k, args.pilot, pt) for kind, k, pt in tasks)
    rows = []
    for (kind, k, pt), r in zip(tasks, res):
        for row in r["rows"]:
            row.update({"chance_p95_z": r["chance_p95"][0], "chance_p95_d": r["chance_p95"][1],
                        "ceil_x_z": r["ceil_x"][0], "ceil_x_d": r["ceil_x"][1], "ceil_hist_z": r["ceil_hist"][0]})
            row["recovered_z"] = bool(row["rec_lin_z"] >= 0.5 and row["rec_lin_z"] > row["chance_p95_z"])
            rows.append(row)
    sfx = "_pilot" if args.pilot else ""
    df = pd.DataFrame(rows)
    df.to_csv(OUT / f"runs{sfx}.csv", index=False)
    # pre-specified reading
    reading = "expressivity does not help recovery"
    hits = []
    for (kind, k), g in df.groupby(["data", "k"]):
        rrr_rec = bool(g[g.model == "rrr"].recovered_z.iloc[0])
        for name in NETS:
            n_ok = int(g[(g.model == name) & ~g.opt_failure].recovered_z.sum())
            if not rrr_rec and n_ok >= 2:
                hits.append(f"{kind} k={k} {name} ({n_ok} of 3 seeds)")
    if hits:
        reading = "expressivity helps recovery: " + "; ".join(hits)
    # secondary (added after the pilot, before the full run): the history network against its matched-history
    # linear control rather than against single-time RRR, so that history is not credited to expressivity
    hist_hits = []
    for (kind, k), g in df.groupby(["data", "k"]):
        ctrl = bool(g[g.model == "hist_rrr"].recovered_z.iloc[0])
        n_ok = int(g[(g.model == "hist_mlp") & ~g.opt_failure].recovered_z.sum())
        if not ctrl and n_ok >= 2:
            hist_hits.append(f"{kind} k={k} hist_mlp ({n_ok} of 3) vs hist_rrr")
    reading += " | matched-history reading: " + ("; ".join(hist_hits) if hist_hits else "no history network beats hist_rrr")
    msg = f"{time.strftime('%H:%M:%S')} A42 done ({time.time() - t0:.0f} s): {reading}"
    print(msg)
    with open(OUT / f"log{sfx}.txt", "a") as fh:
        fh.write(msg + "\n")
    cfg = {"p": P, "h": H, "T": T, "n_test": NTEST, "lambda_frac": LAM, "tau_z": TAU_Z, "tau_d": TAU_D,
           "var_d": VAR_D, "ratio": RATIO, "ks": KS, "init_seeds": INIT_SEEDS, "epochs": 15 if args.pilot else EPOCHS,
           "batch": BATCH, "lr": LR, "hidden": HIDDEN, "n_lag": NLAG, "reading": reading,
           "poisson": "counts ~ Poisson(softplus(L s + 1)) per bin; x = sqrt(counts)",
           "git": subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip()}
    (OUT / f"config{sfx}.json").write_text(json.dumps(cfg, indent=1, default=float))


if __name__ == "__main__":
    main()
