"""Choose the final number of replications N from a pilot run (spec §6.2).

For each principal KPI, find the smallest n whose 95% CI half-width, estimated from
the pilot standard deviation, meets the precision target below. N is the largest of
these. Use the same N for the baseline and every alternative.

    python scripts/choose_n.py results/pilot.csv
"""

import argparse
import pathlib
import sys

import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from airport_sim.analysis import confidence_interval, replications_needed  # noqa: E402

# Precision target per KPI (adjust if you change the KPIs):
#   ("rel", f)  half-width <= f x |mean|
#   ("abs", h)  half-width <= h, in the KPI's own units
TARGETS = {
    "security_wait_mean_coach": ("rel", 0.02),
    "prov_pct_missed": ("abs", 0.5),
    "util_security_coach": ("abs", 0.005),
    "profit": ("rel", 0.01),
}


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("csv", help="replication-level CSV from the pilot (at least 10 replications)")
    ap.add_argument("--level", type=float, default=0.95)
    args = ap.parse_args(argv)

    df = pd.read_csv(args.csv)
    rows = []
    for kpi, (kind, value) in TARGETS.items():
        ci = confidence_interval(df[kpi], args.level)
        target = value * abs(ci["mean"]) if kind == "rel" else value
        try:
            kwargs = {"rel_half_width": value} if kind == "rel" else {"half_width": value}
            n_needed = replications_needed(df[kpi], level=args.level, **kwargs)
        except RuntimeError:
            n_needed = None   # target unreachable (e.g. relative target on a mean near 0)
        rows.append({"kpi": kpi, "pilot_n": ci["n"], "mean": ci["mean"], "std": ci["std"],
                     "half_width_now": ci["half_width"], "target_half_width": target,
                     "n_needed": n_needed})

    table = pd.DataFrame(rows).set_index("kpi")
    print(table.to_string(float_format=lambda v: f"{v:,.4f}"))

    needed = [r["n_needed"] for r in rows if r["n_needed"] is not None]
    if needed:
        print(f"\nLargest requirement: {max(needed)} replications.")
        print("Round up a little (the pilot standard deviation is only an estimate), put the "
              "result in simulation.replications, and check the final half-widths meet the targets.")
    if any(r["n_needed"] is None for r in rows):
        print("A KPI shows n_needed = None: switch it to an absolute target in TARGETS.")


if __name__ == "__main__":
    main()