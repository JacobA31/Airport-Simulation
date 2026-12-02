# 14. Limitations and Possible Extensions

## 14.1 Limitations

**Inputs and validation**
- **No real data.** All parameters come from the project handout, and no operational data were provided, so the model is not validated against a real airport. Credibility rests on verification tests, comparison with an M/M/c formula, and qualitative behavior (Section 7).
- **Provincial arrival times.** The lead time is a truncated normal (mean 75 min, standard deviation about 7 min), which is symmetric and thin-tailed. Real arrivals are usually right-skewed, with a minority of very early passengers, and this matters for refunds, which depend on arriving at least 90 minutes early. A gamma distribution with the same mean and variance, or an empirical distribution, would be the natural alternative (Section 5.6).
- **"Other delays" at check-in.** The handout gives no probability for this component. The baseline uses 0.1 (D4). The results are sensitive to it: at 0.2 coach check-in saturates and the recommended policy cuts missed flights by only 3.9 points instead of 43 (Table 12.2).
- **Demand assumptions.** Commuter arrivals are a stationary Poisson process 24 hours a day, demand is identical across the four daily provincial flights, and every booked passenger shows up. The sensitivity analysis varies only the commuter arrival rate (30 to 50 per hour). Provincial occupancy, lead times, and time-of-day patterns were not varied.

**Model simplifications**
- **Operations.** Servers never fail, take no breaks, and are available all week. Queues are FIFO and unlimited, passengers do not balk or renege (apart from a non-baseline option), and walking times are zero. Commuters never abandon, and missed provincial passengers leave the airport with no rebooking.
- **Financial model.** Provincial tickets are paid at booking, so a missed flight costs only a refund, and only for passengers who arrived at least 90 minutes early. There is no cost for lost goodwill, rebooking, or compensation, so profit understates the value of reducing missed flights. The handout gives no security wage, so extra lanes are costed through a break-even wage (D27) and not through an assumed wage. Baggage handling and other costs are not modeled.
- **Commuter gate.** "Left behind" counts distinct commuters left behind at least once. The count stays large even at 30 commuters per hour (below the 40 seats per hour). We suspect that commuters reach the gate in bursts after each provincial surge at check-in, but this was not confirmed.

**Experimental design**
- **Fixed 7-day horizon.** The baseline and the near-saturated alternatives do not reach a steady state: queues grow all week, so mean waits and queue lengths depend on the horizon. Waiting-time means include only passengers whose service started before the end (D17), so they understate the waits of passengers still queued. The confidence intervals are valid for this fixed horizon but do not describe a long-run average.
- **Choice of N.** N = 23 was chosen from pilots of the baseline and of two alternatives (A2, Check) with a team-chosen precision threshold of 30% of the pilot difference. The sharing configurations (A1, A3) were not piloted, and their precision was checked afterwards on the final results (Section 8.6).
- **One decision area.** Only the number and allocation of security lanes were varied, in a small set of discrete configurations. No cost model was used to search over lane numbers, and the remaining missed flights (about 40% under the recommended policy) and the commuter gate congestion lie outside the decision area studied.
- **Sensitivity analysis.** It covers one input at three levels for the baseline and the recommended policy only. It did not test whether a cheaper alternative would be enough at low demand.

## 14.2 Possible extensions

1. **Check-in capacity at provincial peaks.** Open more coach counters (up to the six-counter limit) for the 90 minutes before each provincial departure. The results show that coach check-in is the next constraint, and it limits missed flights at every demand level.
2. **Commuter capacity.** A larger aircraft or extra commuter departures at peak times, since the gate runs at full load (40 seats per hour for 40 arrivals per hour).
3. **A different arrival-time model.** Replace the truncated normal with a gamma or empirical distribution, and repeat the comparison to see how the refund and missed-flight results change.
4. **Longer horizons and steady-state analysis** for the configurations that do not saturate, with a warm-up period and time-varying demand.
5. **A cost-based optimization** of security lanes and check-in counters once staffing costs and a cost for missed flights are available.
6. **Richer passenger behavior:** no-shows, rebooking of missed passengers, and balking at long queues.