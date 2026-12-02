# 9. Baseline Results

> Numbers come from the baseline experiment: N = 23 independent replications of 7 days, `base_seed` = 4005, baseline configuration (`config/baseline.yaml`, security staff not costed). Source: `results/baseline.csv`, summarized by `airport_sim/analysis.py` (`results/baseline_summary.csv`).

## 9.1 Principal KPIs

Each KPI is one value per replication. The table gives the mean over the 23 replications and the t-based 95% confidence interval (Section 8.3).

| KPI | Mean | 95% CI | Half-width |
|---|---|---|---|
| Mean coach security wait (min) | 1,619.7 | [1,590.6, 1,648.8] | 29.1 |
| % of provincial passengers missing their flight | 83.89 | [83.63, 84.15] | 0.26 |
| Coach security utilization | 0.9973 | [0.9968, 0.9979] | 0.0005 |
| Total profit ($ per week) | 2,764,976 | [2,755,818, 2,774,134] | 9,158 |

The final means agree with the 10-replication pilot (security wait 1,631.6, % missing 83.9, utilization 0.9975, profit $2,764,440), which fall inside these intervals. The half-widths are small relative to the means (1.8% for the security wait, 0.3% for profit), because the baseline is saturated and so varies little between replications.

## 9.2 Other measures

| Measure | Value (mean ± 95% half-width) |
|---|---|
| Coach check-in: mean wait (min) | 53.7 ± 1.3 |
| Coach check-in: utilization | 0.934 ± 0.004 |
| Business security lane: utilization | 0.25 |
| Commuters arriving / boarding within the week | about 6,719 / 4,494 |
| Commuters left behind at least once | 434 ± 35 |
| Commuter gate: mean wait (min); mean / maximum queue | 35.7; 16.0 / 66 |
| Passengers still waiting at security at the end of the week | 3,266 |

| Financial item ($ per week) | Value |
|---|---|
| Commuter revenue | 898,800 |
| Provincial revenue | 2,506,717 |
| Refunds | 29,022 |
| Flight operating cost and check-in staffing cost | 611,520 |
| **Profit** | **2,764,976** |
| Check-in staffing cost / net ticket revenue | 0.70% (limit 5%) |

## 9.3 Bottleneck and service problems

**The coach security lanes are the bottleneck.** Coach passengers (about 40 commuters plus about 20 provincial coach passengers per hour) bring about 1.5 times the work that two lanes can do (capacity 40 per hour), so utilization is 0.997 and the queue grows all week. The mean coach security wait is about 27 hours, and about 3,266 passengers (mean over the 23 replications) are still waiting at the end of the week.

**Coach check-in is busy but keeps up.** Its utilization is 0.93 and the mean wait is 54 minutes. Check-in is not the limiting station at baseline demand, but it has little spare capacity, and the provincial surge before each departure produces long waits there. The business security lane is idle three quarters of the time (utilization 0.25), while coach passengers queue for hours behind it.

**Provincial service is poor.** 83.9% of provincial passengers miss their flight. Coach passengers are about 80% of the provincial passengers (119 of 149 booked per flight), and the coach security wait of 27 hours is far longer than the lead time of about 75 minutes, so nearly all of them miss; this accounts for about 80 of the 84 percentage points. The remainder, about 4 points, is consistent with some business passengers also missing because of the check-in surge.

**Commuters are held back at security.** Only 4,494 of about 6,719 commuters arriving during the week board a flight. The commuter gate is lightly loaded because most commuters are still in the security queue (mean gate wait 36 minutes).

**Financial performance.** Profit is $2.76 million per week. Provincial revenue ($2.51 million) is earned at booking whether or not the passenger flies, so the 84% missing costs the airline only $29,022 in refunds (only passengers who arrived at least 90 minutes early are refunded, D13). Commuter revenue ($898,800) is earned only at boarding, so it is the part of revenue that the security queue suppresses. The check-in staffing constraint is met with a wide margin (0.70% against the 5% limit).

**Interpretation note.** The baseline never reaches a steady state: queues grow throughout the week, so the means depend on the 7-day horizon and the waiting-time means count only passengers whose service started before the end of the week (D17). The confidence intervals describe this fixed horizon.