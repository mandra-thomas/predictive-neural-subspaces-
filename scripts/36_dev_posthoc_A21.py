"""A21 Stage 4 post hoc additions on the development set (16 MOs sessions; post hoc, descriptive).

1. Registered P2 with the gate-selected metric: the registered 0.5 s and 30 s readout subspaces
   (results/subspaces/{eid}_d5.npz), the registered trial set and the registered pseudo-session draws (script 05's
   seed), scored with D0 (reproduction check: must equal results/decoding and results/null to 1e-9) and with the
   metric selected by the A21 gate. P2 change = [score(30 s) - score(0.5 s)] corrected by the paired null median.
2. Registered P2 at the level of the 5 stimulus sequences (mean of session values within a sequence; exact
   sign-flip test, one-sided for a rise).
Writes results_a21_dev/posthoc.json.
"""
import hashlib
import itertools
import json

import numpy as np
import pandas as pd
from scipy.stats import wilcoxon

from pns.a21 import capture, chunk_folds, coding_directions, r2_family
from pns.config import ROOT, load_config, load_frozen, session_seed
from pns.decode import r2_cv
from pns.lagged import contiguous_folds
from pns.prior import bayes_optimal_prior, pseudo_sides
from pns.runner import interim_path, load_npz, log_run
from pns.timescales import cosine_design, epoch_minutes
from pns.transform import ZScore, sqrt_counts


def seq_id(pre):
    return hashlib.sha1(np.asarray(pre["side"], np.int8)[:400].tobytes()).hexdigest()[:10]


def session(eid, cfg, metric):
    pre = load_npz(interim_path(cfg, eid))
    fits = load_npz(ROOT / "results" / "subspaces" / f"{eid}_d5.npz")
    zs = ZScore(fits["z_mu"], fits["z_sd"])
    W = zs.transform(sqrt_counts(pre["win_pre_stim"]))
    mask = np.asarray(pre["mask"], bool)
    n = len(mask)
    tr = np.arange(n)[mask & ~np.any(np.isnan(pre["win_pre_stim"]), axis=1)]
    rng = np.random.default_rng(session_seed(eid, cfg["seed"], "null"))
    sides_null = np.stack([pseudo_sides(len(pre["side"]), rng)[1] for _ in range(cfg["pseudo_null"]["n_pseudo"])])
    Y = np.column_stack([pre["prior"][tr], bayes_optimal_prior(sides_null)[:, tr].T])
    tmin = np.asarray(pre["stimOn_times"], float)[tr] / 60.0
    _, _, t0, length = epoch_minutes(pre)
    C = cosine_design(tmin, t0, length)
    cf = chunk_folds(len(tr), 20, 5, 3)
    dirs = coding_directions(W[tr], Y, cf, C) if metric == "CAP" else None
    out = {}
    for lag in (1, 60):
        V = fits[f"Vin_full_{lag}"]
        F = W[tr] @ V
        out[("D0", lag)] = r2_cv(F, Y, contiguous_folds(len(tr), cfg["cv"]["n_folds"]), cfg["decode"]["ridge_alpha"])
        if metric in ("D1", "D2"):
            out[(metric, lag)] = r2_family(F, Y, cf, C)[metric]
        elif metric == "CAP":
            out[(metric, lag)] = capture(V, dirs)
    real = pd.read_parquet(ROOT / "results" / "decoding" / f"{eid}_d5.pqt")
    null = pd.read_parquet(ROOT / "results" / "null" / f"{eid}_d5.pqt")
    err = 0.0
    for lag in (1, 60):
        r = real[(real.variable == "prior") & (real.feature_set == f"rrr_{lag}")].score.iloc[0]
        nl = null[(null.variable == "prior") & (null.feature_set == f"rrr_{lag}")].sort_values("pseudo_id").score
        err = max(err, abs(out[("D0", lag)][0] - r), float(np.max(np.abs(out[("D0", lag)][1:] - nl.to_numpy()))))
    res = {"eid": eid, "reproduction_max_abs_err": err, "sequence_id": seq_id(pre)}
    for met in {k[0] for k in out}:
        dd = out[(met, 60)] - out[(met, 1)]
        res[f"p2_{met}"] = float(dd[0] - np.median(dd[1:]))
    return res


def signflip_greater(x):
    x = np.asarray(x)
    means = np.array([np.mean(x * np.array(s)) for s in itertools.product((1, -1), repeat=len(x))])
    return float(np.mean(means >= x.mean()))


def main():
    cfg = load_config()
    gate = json.loads((ROOT / "results_a21_sim" / "gate.json").read_text())
    metric = gate["selected_metric"]
    sess = load_frozen(cfg)["sessions"]
    rows = [session(s["eid"], cfg, metric) | {"subject": s["subject"]} for s in sess]
    df = pd.DataFrame(rows)
    out = {"selected_metric": metric, "max_reproduction_error": float(df.reproduction_max_abs_err.max()),
           "reproduction_ok": bool(df.reproduction_max_abs_err.max() < 1e-9)}
    for met in sorted({c[3:] for c in df.columns if c.startswith("p2_")}):
        m = df.groupby("subject")[f"p2_{met}"].mean()
        out[f"P2_{met}"] = {"mouse_mean": float(m.mean()), "mouse_median": float(m.median()),
                            "n_positive": int((m > 0).sum()), "n_mice": int(len(m)),
                            "p_greater": float(wilcoxon(m.to_numpy(), alternative="greater").pvalue)}
    seq = df.groupby("sequence_id")["p2_D0"].mean()
    out["P2_registered_by_sequence"] = {"n_sequences": int(len(seq)), "values": seq.round(4).tolist(),
                                        "mean": float(seq.mean()), "signflip_p_greater": signflip_greater(seq)}
    out["sessions"] = rows
    (ROOT / "results_a21_dev").mkdir(exist_ok=True)
    (ROOT / "results_a21_dev" / "posthoc.json").write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps({k: v for k, v in out.items() if k != "sessions"}, indent=1))
    log_run(cfg, "36_dev_posthoc_A21", f"A21 dev post hoc: reproduction ok {out['reproduction_ok']}; metric {metric}")


if __name__ == "__main__":
    main()
