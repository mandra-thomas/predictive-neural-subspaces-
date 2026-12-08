"""Checks for the last pre-submission review (7 December 2026).

  pool    The analysed confirmatory pool (results_a23_pool/pairs.csv, the 456 included pairs): number of
          pairs, sessions, mice and regions, and whether any pair is in MOs.
  fpr     Per-plant false-positive rate of the detection rule "real > np.quantile(50 nulls, 0.95)" under
          exchangeability. np.quantile interpolates linearly between the 47th and 48th of the 50 sorted
          null draws (weight 0.55 on the 48th), so the real score exceeds the threshold if it ranks in the
          top 3 of 51 (probability 3/51) or lies between the 47th and 48th draws and above the interpolated
          point. For uniform scores the second event has probability 0.45/51, giving 3.45/51 exactly; for
          other score distributions it depends slightly on the shape, so normal scores are checked by Monte
          Carlo. The earlier value (results/audit_2026-12-07, 200,000 normal rows) was 0.06612.

Run: nice -n 10 /opt/miniconda3/envs/pns/bin/python scripts/95_review_checks.py
Output: results/review_checks_2026-12-07/summary.json
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "review_checks_2026-12-07"
OUT.mkdir(parents=True, exist_ok=True)


def check_pool():
    d = pd.read_csv(ROOT / "results_a23_pool" / "pairs.csv")
    return {"n_pairs": int(len(d)), "n_sessions": int(d.eid.nunique()), "n_mice": int(d.subject.nunique()),
            "n_regions": int(d.region.nunique()), "n_pairs_MOs": int((d.region == "MOs").sum()),
            "regions_starting_MO": sorted(r for r in d.region.unique() if str(r).startswith("MO"))}


def mc_rate(draw, n_rows, chunk, rng):
    hits = 0
    for start in range(0, n_rows, chunk):
        x = draw(rng, (min(chunk, n_rows - start), 51))
        hits += int(np.sum(x[:, 0] > np.quantile(x[:, 1:], 0.95, axis=1)))
    r = hits / n_rows
    return {"rate": r, "n_rows": n_rows, "mc_se": float(np.sqrt(r * (1 - r) / n_rows))}


def check_fpr():
    rng = np.random.default_rng(9500)
    n = 2_000_000
    return {"uniform_exact": 3.45 / 51,
            "uniform_mc": mc_rate(lambda g, s: g.random(s), n, 200_000, rng),
            "normal_mc": mc_rate(lambda g, s: g.standard_normal(s), n, 200_000, rng),
            "exponential_mc": mc_rate(lambda g, s: g.exponential(1.0, s), n, 200_000, rng),
            "earlier_audit_value": 0.06612}


if __name__ == "__main__":
    out = {"pool": check_pool(), "fpr": check_fpr()}
    (OUT / "summary.json").write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=2))
