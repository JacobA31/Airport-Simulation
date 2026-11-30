"""Verification and credibility tests (report §7).

Verification: does the code implement the conceptual model?
  1. test_hand_calculated_scenario  deterministic inputs, every output worked out by hand
  2. test_zero_arrivals             extreme condition: nobody arrives
  3. test_very_high_capacity        extreme condition: waits vanish

Credibility: does the model behave the way the real system should?
  4. test_security_matches_mmc      comparison with the M/M/c queueing formula
  5. test_more_security_lanes_help  qualitative behaviour as security capacity rises
  6. test_more_checkin_counters_cut_checkin_waits

Run:  pytest tests/test_verification_and_credibility.py -v
"""

import math
import pathlib
from statistics import mean, stdev

import pytest

from airport_sim.config import load_config
from airport_sim.model import run_replication

ROOT = pathlib.Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config" / "baseline.yaml"
T = 7 * 1440  # horizon in minutes (10 080)


def load(overrides=None):
    """Baseline configuration with dotted-key overrides, e.g. {"operations.security_lanes.coach": 3}."""
    return load_config(str(CONFIG), overrides or {})


def run(cfg, replication=0, variates=None):
    """Run one replication.

    `variates` replaces the random-variate source (the six-method interface, D15).
    This needs run_replication(cfg, replication=0, variates=None) to accept it: if
    it does not yet, add the optional argument in airport_sim/model.py, building
    Variates(cfg["inputs"], RandomStreams(base_seed, replication)) only when
    `variates` is None.
    """
    if variates is None:
        return run_replication(cfg, replication=replication)
    return run_replication(cfg, replication=replication, variates=variates)


# --------------------------------------------------------------------------- #
# 1. Hand-calculable scenario
# --------------------------------------------------------------------------- #

class ScriptedVariates:
    """Fixed inputs so that every output can be computed by hand."""

    def __init__(self, commuter_gaps, prov_lead, checkin, security):
        self._gaps = list(commuter_gaps)       # then math.inf: no further commuters
        self._lead = prov_lead
        self._checkin = checkin
        self._security = security
        self._first_business_call = True

    def commuter_interarrival(self):
        return self._gaps.pop(0) if self._gaps else math.inf

    def provincial_booked(self, cabin):
        # One business passenger on the first provincial flight, nobody else.
        if cabin == "business" and self._first_business_call:
            self._first_business_call = False
            return 1
        return 0

    def provincial_lead_time(self):
        return self._lead

    def bags(self, ptype):
        return 0

    def checkin_time(self, bags):
        return self._checkin

    def security_time(self):
        return self._security


def test_hand_calculated_scenario():
    """
    Setup: one coach check-in counter and one coach security lane (business: 1 and 1).
    Check-in always takes 15 min, security 3 min, no bags.
    Three commuters arrive at t = 10, 20, 30. One business provincial passenger
    (flight departs at 360, lead time 60) arrives at t = 300.

    Commuters (coach counter busy 10-55):
      P1  arrives 10  check-in 10-25 (wait 0)   security 25-28 (wait 0)   gate 28
      P2  arrives 20  check-in 25-40 (wait 5)   security 40-43 (wait 0)   gate 43
      P3  arrives 30  check-in 40-55 (wait 10)  security 55-58 (wait 0)   gate 58
      Commuter flights leave at 30, 90, ...:
        P1 boards at 30 (gate wait 2); P2 and P3 board at 90 (waits 47 and 32).
    Provincial business passenger: check-in 300-315, security 315-318, at the
      gate by 318 <= 360, so catches the flight. No refund.

    Checks:  check-in coach wait = (0 + 5 + 10)/3 = 5      gate wait = (2 + 47 + 32)/3 = 27
             check-in queue area = 5 + 10 = 15 passenger-min (max length 1)
             gate area = 2 + 47 + 32 = 81 passenger-min (max length 2, from t = 58 to 90)
             coach check-in busy = 45 min, coach security busy = 9 min,
             business check-in busy = 15 min, business security busy = 3 min
    Money:   commuter revenue 3 x 200 = 600; provincial revenue 1 x 1000
             operating cost 168 x 1500 + 28 x 12000 = 588 000
             staffing cost 2 counters x 35 x 168 h = 11 760
             profit = 1 600 - 588 000 - 11 760 = -598 160
    """
    cfg = load({"operations.checkin_counters.coach": 1, "operations.security_lanes.coach": 1})
    row = run(cfg, variates=ScriptedVariates([10, 10, 10], prov_lead=60, checkin=15, security=3))
    approx = pytest.approx

    # counts and conservation
    assert row["comm_arrived"] == 3 and row["comm_boarded"] == 3
    assert row["comm_left_behind"] == 0
    assert row["prov_booked"] == 1 and row["prov_caught"] == 1 and row["prov_missed"] == 0
    assert row["prov_pct_missed"] == 0 and row["refund_count"] == 0
    assert row["checkin_completed"] == 4 and row["security_completed"] == 4
    assert row["pax_in_system_end"] == 0
    assert row["n_comm_flights"] == 168 and row["n_prov_flights"] == 28

    # waits and queues
    assert row["checkin_wait_mean_coach"] == approx(5.0)
    assert row["checkin_wait_mean_business"] == approx(0.0)
    assert row["security_wait_mean_coach"] == approx(0.0)
    assert row["security_wait_mean_business"] == approx(0.0)
    assert row["checkin_q_max_coach"] == 1
    assert row["checkin_q_avg_coach"] == approx(15 / T)
    assert row["comm_gate_wait_mean"] == approx(27.0)
    assert row["comm_gate_q_max"] == 2
    assert row["comm_gate_q_avg"] == approx(81 / T)

    # utilization
    assert row["util_checkin_coach"] == approx(45 / T)
    assert row["util_security_coach"] == approx(9 / T)
    assert row["util_checkin_business"] == approx(15 / T)
    assert row["util_security_business"] == approx(3 / T)

    # money
    assert row["revenue_commuter"] == approx(600)
    assert row["revenue_provincial"] == approx(1000)
    assert row["refunds"] == approx(0)
    assert row["revenue_net"] == approx(1600)
    assert row["op_cost"] == approx(588_000)
    assert row["staffing_cost"] == approx(11_760)
    assert row["profit"] == approx(-598_160)
    assert not row["staffing_ok"]          # 11 760 / 1 600 is far above 5%


# --------------------------------------------------------------------------- #
# 2-3. Extreme conditions
# --------------------------------------------------------------------------- #

def test_zero_arrivals():
    """No passengers: nothing is processed, no revenue, but flights still fly and cost money."""
    cfg = load({
        "inputs.commuter_arrival_rate_per_hour": 0,
        "inputs.provincial_demand.occupancy_prob.business": 0.0,
        "inputs.provincial_demand.occupancy_prob.coach": 0.0,
    })
    row = run(cfg)     # must not crash (e.g. 0/0 in prov_pct_missed)

    assert row["comm_arrived"] == 0 and row["prov_booked"] == 0
    assert row["checkin_completed"] == 0 and row["security_completed"] == 0
    assert row["pax_in_system_end"] == 0
    assert row["revenue_gross"] == 0 and row["refunds"] == 0
    assert row["util_checkin_coach"] == 0 and row["util_security_coach"] == 0
    assert row["op_cost"] == 168 * 1500 + 28 * 12000
    assert row["profit"] == pytest.approx(-(row["op_cost"] + row["staffing_cost"]))


HIGH_CAPACITY = {
    "operations.max_checkin_counters": 10_000,
    "operations.checkin_counters.business": 100,
    "operations.checkin_counters.coach": 400,
    "operations.security_lanes.business": 100,
    "operations.security_lanes.coach": 400,
}


def test_very_high_capacity():
    """With far more servers than passengers can ever need, nobody waits or misses a flight."""
    row = run(load(HIGH_CAPACITY))

    for key in ("checkin_wait_mean_business", "checkin_wait_mean_coach",
                "security_wait_mean_business", "security_wait_mean_coach"):
        assert row[key] == pytest.approx(0.0, abs=1e-9), key
    for key in ("checkin_q_max_business", "checkin_q_max_coach",
                "security_q_max_business", "security_q_max_coach"):
        assert row[key] == 0, key
    assert row["prov_pct_missed"] == 0 and row["refund_count"] == 0


# --------------------------------------------------------------------------- #
# 4. Credibility: M/M/c comparison for security
# --------------------------------------------------------------------------- #

def erlang_c_wq(lam, mu, c):
    """Mean waiting time in the queue of an M/M/c system (lam, mu per minute)."""
    a = lam / mu
    rho = a / c
    top = a**c / math.factorial(c) / (1 - rho)
    bottom = sum(a**k / math.factorial(k) for k in range(c)) + top
    return (top / bottom) / (c * mu - lam)


def test_security_matches_mmc():
    """
    Commuters only, 30 per hour, check-in given so many counters that nobody queues
    there. The output of an infinite-server queue with Poisson input is Poisson, so
    security then sees Poisson arrivals at 30/h with Exp(3 min) service and 2 coach
    lanes: an M/M/2 queue with lam = 0.5/min, mu = 1/3 per min, rho = 0.75.
    Theory: mean queue wait Wq = 3.857 min, utilization = 0.75.
    """
    rate = 30
    cfg = load({
        "inputs.commuter_arrival_rate_per_hour": rate,
        "inputs.provincial_demand.occupancy_prob.business": 0.0,
        "inputs.provincial_demand.occupancy_prob.coach": 0.0,
        "operations.max_checkin_counters": 10_000,
        "operations.checkin_counters.coach": 400,
    })
    lam, mu, c = rate / 60, 1 / cfg["inputs"]["security_mean_min"], cfg["operations"]["security_lanes"]["coach"]
    theory_wq = erlang_c_wq(lam, mu, c)
    theory_util = lam / (c * mu)

    rows = [run(cfg, replication=r) for r in range(20)]
    waits = [r["security_wait_mean_coach"] for r in rows]
    utils = [r["util_security_coach"] for r in rows]
    qavg = [r["security_q_avg_coach"] for r in rows]

    se = stdev(waits) / math.sqrt(len(waits))
    # 3 standard errors, with a 3% floor for the small bias from starting empty
    assert abs(mean(waits) - theory_wq) < max(3 * se, 0.03 * theory_wq), (mean(waits), theory_wq, se)
    assert abs(mean(utils) - theory_util) < 0.02, (mean(utils), theory_util)
    # Little's law inside the model: average queue length = arrival rate x mean wait
    assert mean(qavg) == pytest.approx(lam * mean(waits), rel=0.05)


# --------------------------------------------------------------------------- #
# 5-6. Credibility: qualitative behaviour as capacity rises
# --------------------------------------------------------------------------- #

def _mean_over_reps(cfg, keys, reps=5):
    rows = [run(cfg, replication=r) for r in range(reps)]
    return {k: mean(row[k] for row in rows) for k in keys}


def test_more_security_lanes_help():
    """Security is the baseline bottleneck (coach demand is about 60/h against 40/h of
    capacity). Adding coach lanes should cut security waits and missed flights, and
    cannot raise utilization."""
    keys = ("security_wait_mean_coach", "prov_pct_missed", "util_security_coach")
    summary = [_mean_over_reps(load({"operations.security_lanes.coach": lanes}), keys)
               for lanes in (2, 3, 4)]

    waits = [s["security_wait_mean_coach"] for s in summary]
    missed = [s["prov_pct_missed"] for s in summary]
    util = [s["util_security_coach"] for s in summary]

    assert waits[0] > waits[1] > waits[2], waits
    assert missed[0] >= missed[1] >= missed[2], missed
    # an overloaded lane pool is busy nearly all the time, so utilization only needs to not rise
    assert util[0] >= util[1] >= util[2], util


def test_more_checkin_counters_cut_checkin_waits():
    """More coach counters (business stays at 1, so 6 counters at most) should cut check-in
    waits and cannot raise check-in utilization. Missed flights are not checked here:
    while security is the bottleneck, faster check-in does not change them."""
    keys = ("checkin_wait_mean_coach", "util_checkin_coach")
    summary = [_mean_over_reps(load({"operations.checkin_counters.coach": coach}), keys)
               for coach in (3, 4, 5)]

    waits = [s["checkin_wait_mean_coach"] for s in summary]
    util = [s["util_checkin_coach"] for s in summary]

    assert waits[0] > waits[1] > waits[2], waits
    assert util[0] >= util[1] >= util[2], util