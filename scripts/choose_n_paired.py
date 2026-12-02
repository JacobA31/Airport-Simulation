"""Replications needed to resolve the difference between two policies (paired).

    python scripts/choose_n_paired.py results/pilot_alt_a.csv results/pilot_alt_b.csv --frac 0.25

Both CSVs must come from the same base_seed and replication numbers, so the rows pair up.
For each KPI the difference (second minus first) is one observation per replication. The
script reports the smallest n for which the 95% CI half-width of the mean difference is at
most `frac` x |mean difference|, using the pilot's standard deviation of the differences.
Use it for the comparisons you intend to report; where the pilot difference is close to
zero the answer is meaningless (None), since no difference would be claimed.
"""

import argparse
import pathlib
import sys

import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from airport_sim.analysis import confidence_interval, replications_needed  # noqa: E402

KPIS = ["security_wait_mean_coach", "prov_pct_missed", "util_security_coach", "profit"]


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("first", help="pilot CSV of the first policy")
    ap.add_argument("second", help="pilot CSV of the second policy")
    ap.add_argument("--frac", type=float, default=0.25,
                    help="target half-width as a fraction of the mean difference (default 0.25)")
    ap.add_argument("--kpis", nargs="+", default=KPIS)
    args = ap.parse_args(argv)

    a = pd.read_csv(args.first).sort_values("replication").reset_index(drop=True)
    b = pd.read_csv(args.second).sort_values("replication").reset_index(drop=True)
    if len(a) != len(b) or not (a["replication"] == b["replication"]).all() \
            or not (a["base_seed"] == b["base_seed"]).all():
        sys.exit("The two CSVs must have the same base_seed and replication numbers.")

    rows = []
    for kpi in args.kpis:
        d = (b[kpi] - a[kpi]).to_numpy()
        ci = confidence_interval(d)
        try:
            n_needed = replications_needed(d, rel_half_width=args.frac)
        except RuntimeError:
            n_needed = None
        rows.append({"kpi": kpi, "mean_diff": ci["mean"], "std_diff": ci["std"],
                     "half_width_now": ci["half_width"], "n_needed": n_needed})

    print(pd.DataFrame(rows).set_index("kpi").to_string(float_format=lambda v: f"{v:,.4f}"))


if __name__ == "__main__":
    main()