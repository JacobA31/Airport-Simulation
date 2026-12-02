# 11. Focused Sensitivity Analysis

## 11.1 Design

**Input varied:** the commuter arrival rate, at three levels: 30 (low), 40 (baseline), and 50 (high) passengers per hour. Demand is the input the handout recommends, and it is uncertain in practice. It drives the load at every station: commuters make up about two thirds of the coach passengers at check-in and security, and they also fill the commuter flights.

**Policies compared at each level:** the baseline (1 business + 2 coach security lanes, no sharing) and the recommended policy A3 (1 business + 3 coach lanes, with lane sharing: `operations.security_lanes.coach=3`, `operations.security_cross_use=both`).

**Experimental conditions.** Each of the six experiments uses N = 23 replications, the same `base_seed` (4005), and the same 7-day horizon as the main experiments. Security staff are not costed (D25), as in §10 and §12; extra-lane cost is handled by break-even wage (D27). Only `inputs.commuter_arrival_rate_per_hour` changes between levels. The 40-per-hour results reproduce Table 10.1 (A3: coach security wait 2.8 min, 41.0% missed, utilization 0.83, profit $3,211,684), which confirms the sensitivity runs use the same configuration as the main comparison.

**Question:** does the recommended policy remain reasonable when demand changes?

## 11.2 Expected loads (rough steady-state estimates)

Coach passengers arrive at the commuter rate plus about 19.8 per hour on average (provincial coach: about 119 per flight, 28 flights per week). Business passengers add about 5 per hour. Each security lane screens at most 20 passengers per hour (3 min each). The three coach check-in counters have 180 server-minutes per hour against a mean workload of 2.65 min per commuter and 3.2 min per provincial coach passenger. The table gives load ÷ capacity; values above 1 mean the queue grows without bound. These averages hide the provincial surge before each departure, so real waits will be worse than the loads suggest.

| Commuter rate (/h) | Coach arrivals (/h) | Security, baseline (2 coach lanes) | Security, A3 (4 shared lanes) | Check-in, 3 coach counters | Commuter seats (40/h) |
|---|---|---|---|---|---|
| 30 | 49.8 | 1.25 | 0.69 | 0.79 | 0.75 |
| 40 | 59.8 | 1.50 | 0.81 | 0.94 | 1.00 |
| 50 | 69.8 | 1.75 | 0.93 | 1.09 | 1.25 |

The simulated utilizations agree where check-in is not saturated: coach check-in 0.79 and 0.93 at 30 and 40 per hour, and security under A3 0.72 and 0.83. At 50 per hour check-in is saturated (utilization 0.99), so it limits the flow reaching security, and security under A3 is busy 0.88 of the time instead of the 0.93 estimated.

## 11.3 Results

Mean ± 95% CI half-width over 23 replications (`results/sensitivity.csv`). Differences are A3 minus baseline, paired by replication.

| KPI | Rate (/h) | Baseline | A3 | Difference [95% CI] |
|---|---|---|---|---|
| Mean coach security wait (min) | 30 | 997.0 ± 34.2 | 2.25 ± 0.10 | −994.8 [−1,029.0, −960.6] |
| | 40 | 1,619.7 ± 29.1 | 2.78 ± 0.17 | −1,616.9 [−1,645.9, −1,587.9] |
| | 50 | 1,836.2 ± 32.0 | 4.99 ± 0.32 | −1,831.2 [−1,863.0, −1,799.3] |
| % provincial passengers missing | 30 | 83.18 ± 0.21 | 37.34 ± 0.50 | −45.84 [−46.29, −45.39] |
| | 40 | 83.89 ± 0.26 | 40.99 ± 0.62 | −42.90 [−43.53, −42.27] |
| | 50 | 84.25 ± 0.22 | 82.04 ± 0.33 | **−2.20** [−2.60, −1.81] |
| Coach security utilization | 30 | 0.992 ± 0.001 | 0.718 ± 0.003 | −0.274 [−0.278, −0.271] |
| | 40 | 0.997 ± 0.001 | 0.828 ± 0.003 | −0.169 [−0.172, −0.167] |
| | 50 | 0.999 ± 0.000 | 0.877 ± 0.004 | −0.122 [−0.126, −0.119] |
| Total profit ($/week) | 30 | 2,670,797 ± 9,099 | 2,897,641 ± 10,128 | +226,843 [220,327, 233,360] |
| | 40 | 2,764,976 ± 9,158 | 3,211,684 ± 9,641 | +446,709 [442,979, 450,438] |
| | 50 | 2,823,732 ± 8,216 | 3,201,837 ± 9,134 | +378,104 [374,546, 381,663] |

Secondary measures:

| Measure | Rate (/h) | Baseline | A3 |
|---|---|---|---|
| Coach check-in wait (min), same under every security policy | 30 / 40 / 50 | 41.9 / 53.7 / **454.9** | 41.9 / 53.7 / **454.9** |
| Coach check-in utilization | 30 / 40 / 50 | 0.788 / 0.934 / 0.993 | 0.788 / 0.934 / 0.993 |
| Commuters left behind at least once | 30 / 40 / 50 | 291 / 434 / 530 | 1,683 / 5,751 / 7,430 |
| Break-even security wage per extra lane ($/h) = profit gain ÷ 168 | 30 / 40 / 50 | | 1,350 / 2,659 / 2,251 |

## 11.4 Interpretation

1. **A3 beats the baseline at every demand level.** Every difference in the table is significant (its interval excludes zero), for the security wait, utilization, and profit, and for % missing at 30 and 40 per hour.
2. **Security stays out of saturation.** Under A3, coach security utilization is 0.72, 0.83, and 0.88 and the mean wait is 2.3, 2.8, and 5.0 min across the three levels. The wait roughly doubles between 40 and 50 per hour as utilization approaches 0.9, so there is little room beyond 50 per hour.
3. **The profit gain is large at every level and pays for any realistic wage.** A3 adds $227,000, $447,000, and $378,000 per week at 30, 40, and 50 per hour. Dividing by the 168 staffed hours of the one extra lane gives a break-even wage of $1,350, $2,659, and $2,251 per hour, far above the $35 per hour check-in wage.
4. **The limiting station changes: it is check-in.** Coach check-in is identical under every security policy (the station is upstream of security). Its mean wait grows from 42 min at 30 per hour to 54 min at 40 per hour and then to 455 min (7.6 hours) at 50 per hour, at utilization 0.99. Check-in saturates at about 44 commuters per hour (where 2.65 min × rate + 63 min of provincial work per hour equals the 180 server-minutes the three counters supply, a mean-load estimate).
5. **At high demand the security policy no longer helps provincial passengers.** At 50 per hour the share missing their flight falls only from 84.2% to 82.0%, because passengers are held at check-in. Even at 30 per hour, 37% still miss under A3, consistent with check-in waits of about 42 min against a lead time of about 75 min.
6. **The commuter gate is overloaded under every security policy.** Commuters left behind at least once rise with demand and with security capacity (7,430 under A3 at 50 per hour), because more commuters reach a gate whose 40 seats per hour match or fall short of the arrival rate. At 30 per hour the count is still large (1,683 under A3), probably because commuters leave a check-in queue that fills during each provincial surge in clusters; confirm against `comm_gate_q_max` before stating it as the cause. A3's profit is flat between 40 and 50 per hour for the same reason: the saturated check-in limits how many commuters reach the gate.
7. **Not tested:** whether a cheaper policy would be enough at low demand. At 30 per hour the coach demand (about 50 per hour) is below the 60 per hour capacity of three coach lanes, so A2 (three coach lanes, no sharing) might suffice there; the other alternatives were not run in the sensitivity analysis.

**Conclusion.** The recommendation of A3 remains reasonable across 30 to 50 commuters per hour: it keeps security unsaturated and its mean wait under 5 minutes at every level, and its profit gain is large. It should be revisited if commuter demand rises above about 40 to 45 per hour, because coach check-in then becomes the binding constraint and more check-in capacity is needed before any further security capacity can improve missed flights.

## 11.5 Reproduction

```
foreach ($rate in 30, 40, 50) {
  python -m airport_sim.runner --set inputs.commuter_arrival_rate_per_hour=$rate --out "results/sens_baseline_${rate}.csv"
  python -m airport_sim.runner --set operations.security_lanes.coach=3 --set operations.security_cross_use=both --set inputs.commuter_arrival_rate_per_hour=$rate --out "results/sens_policy_${rate}.csv"
}
python scripts/sensitivity.py --kpis security_wait_mean_coach prov_pct_missed util_security_coach profit comm_left_behind --out results/sensitivity.csv
```