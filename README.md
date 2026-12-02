# Airport-Simulation

Discrete-event simulation of passenger processing at Smiths Falls / Montague
Airport (SYSC 4005, Fall 2026 course project).

> Status: the simulation core, input models (`rng.py`, `variates.py`), replication
> runner, statistical analysis, verification evidence (`docs/verification.md`),
> the final replication count (N = 23, `docs/replication_design.md`), the
> alternative-policy runs (`results/phase4_tables.md`), and the sensitivity runs
> (`docs/sensitivity_analysis.md`) are in place.

## Setup

Requires Python 3.11 or newer.

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

On Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

`requirements.txt` lists `numpy`, `scipy`, `pandas`, `pyyaml`, and `pytest`.
Replace `.venv/bin/python` with `.venv\Scripts\python` in the commands below on
Windows, or activate the environment and use plain `python`.

## Run

```bash
.venv/bin/python scripts/run_once.py                    # one baseline replication, prints all KPIs
.venv/bin/python scripts/run_once.py --rep 3 --set operations.checkin_counters.coach=5
.venv/bin/python scripts/trace.py --start 340 --until 365 --max-lines 50   # event trace around 06:00
.venv/bin/pytest -q                                      # tests: random streams, variates, model, verification
```

## Verification (report §7)

```bash
.venv/bin/pytest -q                                      # every automated check
.venv/bin/python scripts/check_conservation.py results/*.csv   # conservation identities on saved runs

# Event traces with per-passenger timelines (saved in docs/verification/)
.venv/bin/python scripts/trace.py --until 31 --max-lines 60 --pax-table 12 --no-results \
    --set inputs.checkin.other_delay_prob=1.0
.venv/bin/python scripts/trace.py --start 270 --until 412 --max-lines 100 --pax-table 10 \
    --pax-type provincial --no-results \
    --set simulation.horizon_days=1 inputs.provincial_demand.seats.business=2 inputs.provincial_demand.seats.coach=8 \
    inputs.checkin.other_delay_prob=1.0
```

What each check shows is described in `docs/verification.md`.

Replication runner and analysis (run from the project root):

```bash
# N independent replications -> replication-level CSV (+ a record of the config file and overrides used)
.venv/bin/python -m airport_sim.runner --reps 10 --out results/pilot.csv

# means, t-based 95% confidence intervals, half-widths, replications needed
.venv/bin/python -m airport_sim.analysis results/pilot.csv --target-rel 0.05
```

Any configuration value can be overridden on the command line without editing
code, for example `--set operations.checkin_counters.coach=4`. A policy
alternative is stored as a short overlay file that names its base and lists only
what changes, and is run with `--config`:

```yaml
# config/alternatives/<name>.yaml
extends: ../baseline.yaml
operations:
  security_lanes:
    coach: 3
```

Unknown keys in an overlay are rejected, like unknown `--set` keys. The default
replication count is `simulation.replications`; `--reps` overrides it.

From Python (this is what the replication runner calls):

```python
from airport_sim.config import load_config
from airport_sim.model import run_replication

cfg = load_config("config/baseline.yaml", {"operations.security_lanes.coach": 3})
row = run_replication(cfg, replication=0)   # flat dict of KPIs for one replication
```

## Principal KPIs and where they are in the CSV

| KPI | Column |
|---|---|
| Mean security waiting time | `security_wait_mean_coach` |
| % provincial passengers missing their flight | `prov_pct_missed` |
| Security utilization | `util_security_coach` |
| Total profit | `profit` |

`airport_sim/analysis.py` reports these by default. Business-cabin measures and
other columns can be requested with `--kpis`.

## Random numbers and seeding

Every experiment is reproducible from one integer, `simulation.base_seed`
(4005 in `config/baseline.yaml`).

- Each source of randomness has its own stream: commuter arrivals, provincial
  seat occupancy, provincial lead time, bag counts, check-in service, and
  security service (`STREAM_NAMES` in `airport_sim/rng.py`).
- For replication `r` and stream index `i`, the generator is
  `Generator(PCG64(SeedSequence(entropy=base_seed, spawn_key=(r, i))))`.
  NumPy hashes the entropy and spawn key together, so every (replication, stream)
  pair is statistically independent, and replication `r` can be re-run alone.
- Replications use `r = 0, 1, ..., N-1`. The pilot, baseline, alternatives, and
  sensitivity runs all use the same `base_seed`, so replication `r` sees the same
  underlying random numbers in every experiment.
- `base_seed` and `replication` are recorded in every row of the replication-level
  CSV. Add new streams only at the end of `STREAM_NAMES`, since a stream's position
  is part of its seed.

## Reproducing the reported experiments

The final replication count is N = 23 (`simulation.replications`), chosen from
the pilots with the confidence-interval half-width criteria in
`docs/replication_design.md` §8.5. Every experiment uses the same N and base_seed.

```bash
# 1. Pilots (10 replications), used to choose N (docs/replication_design.md §8.4-8.6)
.venv/bin/python -m airport_sim.runner --reps 10 --out results/pilot.csv
.venv/bin/python -m airport_sim.runner --reps 10 --set operations.security_lanes.coach=3 --out results/pilot_alt_a.csv   # A2: 1+3, no sharing
.venv/bin/python -m airport_sim.runner --reps 10 --set operations.security_lanes.coach=4 --out results/pilot_alt_b.csv   # Check: 1+4, no sharing
.venv/bin/python scripts/choose_n.py results/pilot.csv                                      # single-system precision (baseline)
.venv/bin/python scripts/choose_n_paired.py results/pilot.csv results/pilot_alt_a.csv --frac 0.30
.venv/bin/python scripts/choose_n_paired.py results/pilot_alt_a.csv results/pilot_alt_b.csv --frac 0.30
.venv/bin/python scripts/choose_n_paired.py results/pilot.csv results/pilot_alt_b.csv --frac 0.30

# 2. Baseline with N = 23 replications
.venv/bin/python -m airport_sim.runner --reps 23 --out results/baseline.csv

# 3. Each alternative (same N, same base_seed; see DECISIONS.md D26) and the D4
#    robustness runs (other_delay_prob 0.05 and 0.2), then the §10/§12 tables
.venv/bin/python scripts/run_phase4.py --reps 23       # -> results/<alternative>.csv, results/robust_*.csv
.venv/bin/python scripts/compare_alternatives.py       # -> results/phase4_tables.md

# 4. Sensitivity (§11): low / baseline / high commuter arrival rate, for the baseline and
#    the recommended policy A3 (1 business + 3 coach lanes, sharing). Security wage 0 for both.
for rate in 30 40 50; do
  .venv/bin/python -m airport_sim.runner --reps 23 \
      --set inputs.commuter_arrival_rate_per_hour=$rate --out results/sens_baseline_$rate.csv
  .venv/bin/python -m airport_sim.runner --reps 23 \
      --set operations.security_lanes.coach=3 --set operations.security_cross_use=both \
      --set inputs.commuter_arrival_rate_per_hour=$rate --out results/sens_policy_$rate.csv   # A3
done
.venv/bin/python scripts/sensitivity.py --kpis security_wait_mean_coach prov_pct_missed \
    util_security_coach profit comm_left_behind --out results/sensitivity.csv

# 5. Summaries and confidence intervals for the principal KPIs
.venv/bin/python -m airport_sim.analysis results/baseline.csv --out results/baseline_summary.csv
```

Each run writes `<name>.csv` (one row per replication, with the seed record) and
`<name>.config.yaml` (the config file, overrides, and replication count used).

## Layout

| Path | Contents |
|---|---|
| `config/baseline.yaml` | every model parameter (time in minutes, money in CAD) |
| `config/alternatives/` | policy alternatives as overlay files on the baseline (D24, D26) |
| `airport_sim/` | the simulator (see `docs/software_architecture.md`) |
| `airport_sim/rng.py` | independent, reproducible random-number streams per replication |
| `airport_sim/variates.py` | random-variate generators for all stochastic inputs |
| `airport_sim/runner.py` | runs N replications and saves the replication-level CSV |
| `airport_sim/analysis.py` | means, t-based 95% CIs, half-widths, replication-count planning, paired differences |
| `airport_sim/checks.py` | passenger-conservation identities on one replication's output |
| `scripts/` | single-run, event-trace, conservation-check, choice of N (`choose_n.py`, `choose_n_paired.py`), Phase IV run (`run_phase4.py`), comparison tables (`compare_alternatives.py`, `compare.py`) and sensitivity summary (`sensitivity.py`) scripts |
| `tests/` | pytest suite (random streams, variates against theoretical means, model, verification) |
| `results/` | replication-level CSVs, summaries, and the config record for each run |
| `docs/objectives.md`, `docs/scope.md`, `docs/principal_kpis.md`, `docs/assumptions_log.md` | report §1–3: objectives, scope, KPIs, assumptions log |
| `docs/conceptual_model.md` | report §4: conceptual model |
| `docs/input_modelling.md` | report §5: input models and variate generation |
| `docs/des_diagram.md` | event graph and process-flow diagrams |
| `docs/software_architecture.md` | report §6: modules and design |
| `docs/verification.md`, `docs/verification/` | report §7: verification evidence and saved event traces |
| `docs/replication_design.md` | report §8: horizon, replication design, statistical methodology |
| `docs/baseline_results.md` | report §9: baseline results with confidence intervals |
| `docs/alternatives.md` | report §10: alternative-policy experiments and comparison |
| `docs/sensitivity_analysis.md` | report §11: sensitivity to the commuter arrival rate |
| `docs/tradeoffs_recommendation.md` | report §12–13: trade-offs and recommendation |
| `docs/limitations.md` | report §14: limitations and possible extensions |
| `DECISIONS.md` | log of modelling decisions (D1–D27) |