"""Post hoc (audit of 3 December): per-unit isolated-spike fraction for A14.

The A14 output column `frac_isolated_spikes` (results/a14/units_*.csv) is one spike-weighted fraction per session,
copied onto every unit row, so its median over rows is not a per-unit median. This script computes, for every kept
unit, the fraction of its spikes that follow the same unit's previous spike by at least 50 ms (the A14 definition,
pns.ampcorr.isolated_mask), from data/interim/a13/{eid}.npz. Writes results/a14/isolated_per_unit.csv (new file; the
A14 outputs are not changed).
"""
import numpy as np
import pandas as pd

from pns.ampcorr import isolated_mask
from pns.config import ROOT, load_config, load_frozen
from pns.runner import log_run

ISO_MIN_ISI = 0.05


def main():
    cfg = load_config()
    rows = []
    for s in load_frozen(cfg)["sessions"]:
        z = np.load(ROOT / "data" / "interim" / "a13" / f"{s['eid']}.npz")
        ut, ui = z["unit_t"], z["unit_idx"]
        iso = isolated_mask(ut, ui, ISO_MIN_ISI)
        n = np.bincount(ui)
        k = np.bincount(ui, weights=iso.astype(float), minlength=len(n))
        for u in np.flatnonzero(n > 0):
            rows.append({"eid": s["eid"], "subject": s["subject"], "unit": int(u), "n_spikes": int(n[u]),
                         "frac_isolated": float(k[u] / n[u])})
    df = pd.DataFrame(rows)
    df.to_csv(ROOT / "results" / "a14" / "isolated_per_unit.csv", index=False)
    by_sess = df.groupby("eid")["frac_isolated"].median()
    msg = (f"per-unit isolated fraction: median over {len(df)} units {df.frac_isolated.median():.3f}; "
           f"median of session medians {by_sess.median():.3f}")
    print(msg)
    log_run(cfg, "37_isolated_per_unit_A14", msg)


if __name__ == "__main__":
    main()
