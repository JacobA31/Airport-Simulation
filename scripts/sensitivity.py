"""Sensitivity of the baseline and the recommended policy to the commuter arrival rate (report §11).

    python scripts/sensitivity.py --out results/sensitivity.csv

Reads results/sens_baseline_<rate>.csv and results/sens_policy_<rate>.csv for each rate
(see docs/sensitivity_analysis.md for the runner commands). For each rate and KPI it reports
the mean and 95% CI half-width under each policy, and the paired difference
(policy minus baseline) with its CI. A difference is significant when its CI excludes zero.
All files must use the same base_seed and replication numbers so the rows pair up.
"""

import argparse
import pathlib
import sys

import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from airport_sim.analysis import confidence_interval, paired_difference_ci  # noqa: E402

KPIS = [
    "security_wait_mean_coach",
    "prov_pct_missed",
    "util_security_coach",
    "profit",
    "checkin_wait_mean_coach",   # secondary: shows whether check-in becomes the constraint
    "util_checkin_coach",
    "comm_left_behind",
]


def load(prefix: str, rate: int) -> pd.DataFrame:
    path = pathlib.Path(f"{prefix}{rate}.csv")
    if not path.exists():
        sys.exit(f"Missing {path}")
    return pd.read_csv(path).sort_values("replication").reset_index(drop=True)


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--rates", nargs="+", type=int, default=[30, 40, 50])
    ap.add_argument("--baseline-prefix", default="results/sens_baseline_")
    ap.add_argument("--policy-prefix", default="results/sens_policy_")
    ap.add_argument("--kpis", nargs="+", default=KPIS)
    ap.add_argument("--level", type=float, default=0.95)
    ap.add_argument("--out", help="save the table to this CSV")
    args = ap.parse_args(argv)

    rows = []
    for rate in args.rates:
        base = load(args.baseline_prefix, rate)
        pol = load(args.policy_prefix, rate)
        same = (len(base) == len(pol)
                and (base["replication"] == pol["replication"]).all()
                and (base["base_seed"] == pol["base_seed"]).all())
        if not same:
            sys.exit(f"Rate {rate}: baseline and policy files do not use the same replications and base_seed")
        for kpi in args.kpis:
            b = confidence_interval(base[kpi], args.level)
            p = confidence_interval(pol[kpi], args.level)
            d = paired_difference_ci(base[kpi], pol[kpi], args.level)
            rows.append({
                "rate_per_h": rate, "kpi": kpi,
                "baseline_mean": b["mean"], "baseline_hw": b["half_width"],
                "policy_mean": p["mean"], "policy_hw": p["half_width"],
                "diff_mean": d["mean"], "diff_low": d["ci_low"], "diff_high": d["ci_high"],
                "significant": bool(d["ci_low"] > 0 or d["ci_high"] < 0),
            })

    table = pd.DataFrame(rows)
    print(table.to_string(index=False, float_format=lambda v: f"{v:,.3f}"))
    if args.out:
        table.to_csv(args.out, index=False)


if __name__ == "__main__":
    main()