"""Temporal leakage audit of the registered penalty-selection cross-validation (course report, Supplement C).

For every registered session, horizon (lags_bins) and fold of pns.lagged.purged_folds as called by
pns.rrr.cv_lagged (n_folds, embargo_bins from config.yaml), records whether any bin is used both by a training pair
(input or target) and by a validation pair, the minimum distance from a training bin to the validation block, and
whether any training pair straddles the validation block. Index bookkeeping only; no fitting.
Writes results/leakage_audit/summary.json and per_fold.csv.
"""
import json
import os

os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np
import pandas as pd

from pns.config import ROOT, load_config, load_frozen
from pns.lagged import lagged_pairs, purged_folds
from pns.runner import load_npz


def main():
    cfg = load_config()
    nf, emb = cfg["cv"]["n_folds"], cfg["cv"]["embargo_bins"]
    rows = []
    for s in load_frozen(cfg)["sessions"]:
        pre = load_npz(ROOT / "data" / "interim" / f"{s['eid']}.npz")
        valid = np.asarray(pre["valid"], bool)
        for lag in cfg["lags_bins"]:
            i, j = lagged_pairs(len(valid), lag, valid)
            for k, (tr, te) in enumerate(purged_folds(i, j, nf, emb)):
                if len(te) == 0:
                    continue
                btr = np.unique(np.r_[i[tr], j[tr]])
                bte = np.unique(np.r_[i[te], j[te]])
                lo, hi = bte.min(), bte.max()
                dist = np.where(btr < lo, lo - btr, np.where(btr > hi, btr - hi, 0))
                rows.append({"eid": s["eid"], "lag": int(lag), "fold": k, "n_train_pairs": int(len(tr)),
                             "n_test_pairs": int(len(te)), "shared_bins": int(np.intersect1d(btr, bte).size),
                             "min_train_to_block_bins": int(dist.min()),
                             "straddling_train_pairs": int(np.sum((i[tr] < lo) & (j[tr] > hi)))})
    df = pd.DataFrame(rows)
    out = ROOT / "results" / "leakage_audit"
    out.mkdir(parents=True, exist_ok=True)
    df.to_csv(out / "per_fold.csv", index=False)
    summ = {"n_sessions": int(df.eid.nunique()), "lags_bins": sorted(df.lag.unique().tolist()), "n_folds_checked": int(len(df)),
            "n_folds": nf, "embargo_bins": emb, "max_shared_bins": int(df.shared_bins.max()),
            "min_train_to_block_bins": int(df.min_train_to_block_bins.min()),
            "max_straddling_train_pairs": int(df.straddling_train_pairs.max())}
    (out / "summary.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
