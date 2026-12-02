"""Paired comparison of alternatives against a baseline (report §8.7, §10).

    python scripts/compare.py results/baseline_w35.csv results/alt_a.csv results/alt_b.csv

The first CSV is the reference; each later CSV is compared with it. Every file must
use the same base_seed and replication numbers, so that row r of each file is the same
replication and the differences are paired. For each KPI the table shows the mean
difference (alternative minus baseline) with its 95% confidence interval; the
difference is marked significant when the interval excludes zero.
"""

import argparse
import pathlib
import sys

import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from airport_sim.analysis import paired_difference_ci  # noqa: E402

KPIS = [
    "security_wait_mean_coach",
    "prov_pct_missed",
    "util_security_coach",
    "profit",
    "comm_boarded",
    "comm_left_behind",
    "staffing_cost",
]


def load(path: str) -> pd.DataFrame:
    return pd.read_csv(path).sort_values("replication").reset_index(drop=True)


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("baseline", help="reference replication-level CSV")
    ap.add_argument("alternatives", nargs="+", help="replication-level CSVs to compare")
    ap.add_argument("--kpis", nargs="+", default=KPIS)
    ap.add_argument("--level", type=float, default=0.95)
    ap.add_argument("--out", help="save the comparison table to this CSV")
    args = ap.parse_args(argv)

    base = load(args.baseline)
    rows = []
    for path in args.alternatives:
        alt = load(path)
        same = (len(alt) == len(base)
                and (alt["replication"] == base["replication"]).all()
                and (alt["base_seed"] == base["base_seed"]).all())
        if not same:
            sys.exit(f"{path}: replications or base_seed do not match {args.baseline}")
        for kpi in args.kpis:
            d = paired_difference_ci(base[kpi], alt[kpi], args.level)   # mean of (alt - baseline)
            rows.append({
                "alternative": pathlib.Path(path).stem,
                "kpi": kpi,
                "baseline_mean": base[kpi].mean(),
                "alt_mean": alt[kpi].mean(),
                "diff_mean": d["mean"],
                "ci_low": d["ci_low"],
                "ci_high": d["ci_high"],
                "significant": bool(d["ci_low"] > 0 or d["ci_high"] < 0),
            })

    table = pd.DataFrame(rows)
    print(table.to_string(index=False, float_format=lambda v: f"{v:,.3f}"))
    if args.out:
        table.to_csv(args.out, index=False)


if __name__ == "__main__":
    main()