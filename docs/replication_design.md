# 8. Simulation Horizon, Replication Design, and Statistical Methodology

## 8.1 Horizon

Each replication simulates 7 days (10,080 min) of airport operations, starting empty at Monday 00:00 with no warm-up period (spec §6.1). The same horizon is used for the baseline and for every alternative and sensitivity experiment. The provincial flight departing at t = T is included and the one at t = 0 is excluded (D12).

## 8.2 Independent replications and seeding

An experiment consists of N independent replications, numbered r = 0, 1, ..., N−1. Every random source has its own stream. The generator for replication r and stream i is

`Generator(PCG64(SeedSequence(entropy=base_seed, spawn_key=(r, i))))`

with `base_seed = 4005` (`simulation.base_seed`). NumPy hashes the entropy and spawn key together, so every (replication, stream) pair is statistically independent, and replication r can be re-run on its own. All experiments use the same `base_seed`, so replication r sees the same underlying random numbers under every policy. This pairs the replications across policies, and it is used in the comparisons (8.7). `base_seed` and r are recorded in every row of the replication-level CSV.

## 8.3 Output analysis

Each replication gives one observation of each principal KPI. For n replications with sample mean x̄ and sample standard deviation s, the 95% confidence interval is

x̄ ± t(0.975, n−1) · s / √n

and the half-width is the second term. The replications are independent, so the replication-level values are independent and identically distributed, and the interval is a standard t-interval. The statistics are computed by `airport_sim/analysis.py`.

## 8.4 Pilot study

A pilot of 10 replications of the baseline (`results/pilot.csv`) gave:

| KPI | Mean | Std. dev. | 95% CI half-width |
|---|---|---|---|
| Mean coach security wait (min) | 1,631.63 | 75.36 | 53.91 |
| % provincial passengers missing their flight | 83.89 | 0.636 | 0.455 |
| Coach security utilization | 0.9975 | 0.0013 | 0.0009 |
| Total profit ($) | 2,764,440 | 16,464.66 | 11,778.11 |

The baseline is saturated at the coach security lanes (utilization about 1.0), and its queues grow throughout the horizon, so replication-to-replication variation is small.

Pilots of 10 replications were also run for the two alternatives (same `base_seed`, security wage 0):

| KPI | Alt. A (3 coach lanes): mean / std / half-width | Alt. B (4 coach lanes): mean / std / half-width |
|---|---|---|
| Mean coach security wait (min) | 66.18 / 27.27 / 19.51 | 1.71 / 0.21 / 0.15 |
| % provincial passengers missing | 68.16 / 9.59 / 6.86 | 39.84 / 1.54 / 1.10 |
| Coach security utilization | 0.9801 / 0.0085 / 0.0061 | 0.7389 / 0.0063 / 0.0045 |
| Total profit ($) | 3,195,430 / 19,256 / 13,775 | 3,211,890 / 20,390 / 14,586 |

## 8.5 Precision criterion and choice of N

**Stage 1: precision of a single system (baseline).** For each principal KPI, the smallest n such that the 95% CI half-width, estimated with the pilot standard deviation, is at most a target h:

t(0.975, n−1) · s / √n ≤ h

The handout sets no targets, so the team chose them for the baseline:

| KPI | Target half-width h | n required |
|---|---|---|
| Mean coach security wait | 2% of the mean (32.6 min) | **23** |
| % provincial passengers missing | 0.5 percentage points | 10 (pilot already meets it) |
| Coach security utilization | 0.005 | 10 (pilot already meets it) |
| Total profit | 1% of the mean ($27,644) | 10 (pilot already meets it) |

For the security wait, with s = 75.36 min, n = 22 gives a half-width of 33.4 min and n = 23 gives 32.6 min.

**Stage 2: the alternatives.** The same relative targets do not suit the alternatives, because a percentage of the mean shrinks with the mean. For Alternative B, whose mean security wait is 1.7 min, 2% is about 2 seconds and would require 149 replications; for the near-saturated Alternative A, the same target would require 1,634. The conclusions of the study rest on differences between policies, which are far larger than the half-widths already at 10 replications (mean coach security wait of 1,632, 66, and 1.7 min for the baseline, A, and B). The criterion for the final N is therefore the precision of the paired differences. For each comparison that is reported, the 95% CI half-width of the mean difference between the two policies, paired by replication number, must be at most 25% of the pilot mean difference, so that the interval excludes zero with margin. A KPI whose pilot difference is close to zero is reported as showing no significant difference and does not determine N.

**Choice.** The final N is the largest requirement across Stage 1 and the comparisons in 8.6. The same N is used for the baseline, both alternatives, and the sensitivity experiments (spec §6.2). The achieved half-widths in the final results are checked against the criteria above; if any is missed, N is increased and all experiments are rerun.

**N = 23** if every comparison in 8.6 needs 23 or fewer replications; otherwise N is the largest value in 8.6.

## 8.6 Replications required by the comparisons (to complete)

Run `python scripts/choose_n_paired.py <first pilot CSV> <second pilot CSV> --frac 0.25` for each comparison and record the n needed for each KPI.

| Comparison | Security wait | % missing | Security utilization | Profit |
|---|---|---|---|---|
| Baseline vs A | *(fill in)* | *(fill in)* | *(fill in)* | *(fill in)* |
| A vs B | *(fill in)* | *(fill in)* | *(fill in)* | *(fill in)* |
| Largest n | | | | **N = *(fill in)*** |

## 8.7 Comparing alternatives

Because replication r uses the same random numbers in every experiment (8.2), alternatives are compared with paired differences: for each KPI, the difference in the replication-r values is one observation, and a t-interval is computed on the N differences (`paired_difference_ci`). An alternative is reported as different from the baseline only when this interval excludes zero.

## 8.8 Limitation

The baseline does not reach a steady state: queues grow throughout the week, so mean waits and queue lengths depend on the 7-day horizon. Waiting-time means also include only passengers whose service started before the end of the horizon (D17), and so understate the waits of those still queued. The confidence intervals remain valid for the fixed horizon, since the replications are independent, but they describe this 7-day window rather than a long-run average.

## 8.9 Reproduction

```
python -m airport_sim.runner --reps 10 --out results/pilot.csv
python scripts/choose_n.py results/pilot.csv
python -m airport_sim.runner --out results/baseline.csv        # uses simulation.replications = 23
python -m airport_sim.analysis results/baseline.csv --out results/baseline_summary.csv
```