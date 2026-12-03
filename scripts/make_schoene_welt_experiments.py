"""Writes the schöne-Welt experiment configurations experiments/sw-<scenario>-<disturbance>.json (user 2026-11-28).

    uv run python scripts/make_schoene_welt_experiments.py

Scenarios (`ExperimentConfig.days`, math/07 §3b): constant (every day the mean), one_day (one measured day a
variant, the i-th of 20 for the i-th seed), daily (every measured day a variant), peak (one week at 5 instead of 4
orders a day). Disturbances: none, or a target utilization of 85 % / 95 % through the mean duration factor
(math/22 §3). Policies: CP-SAT and the GA, each plain and with phantoms from the loaded shop, and the rule SPT + ECT,
all with the stability rule (math/05 §3); under disturbance the triggers `TRIGGERS` (math/05 §3), and CP-SAT plans the
reschedulings they trigger either itself or hands them to the GA, both within `TRIGGER_TIME_LIMIT` (user 2026-11-30).
Rerun this script after changing it; it overwrites the files."""

import json
from pathlib import Path

from simulation.carrier_generator import CarrierGeneratorParams
from simulation.io.json_loader import read_model

ROOT = Path(__file__).parents[1]
BASE = read_model(ROOT / "data/generator/fidentis-schoene-welt.json", CarrierGeneratorParams).model_dump(mode="json")
BASE["route"] = "../data/routes/fidentis-schoene-welt.json"  # relative to experiments/, as the other configurations

SCENARIOS = {"constant": range(1, 6), "one_day": range(1, 21), "daily": range(1, 21), "peak": range(1, 6)}
DISTURBANCES = {  # name -> scenario fields; offsets and sigma as the earlier experiments
    "undisturbed": {"sigma": 0.0, "q": 1.0},
    "load85": {"sigma": 0.2, "q": 0.5, "load_target": 0.85},
    "load95": {"sigma": 0.2, "q": 0.5, "load_target": 0.95},
}
# under disturbance (math/05 §3, user 2026-11-29): start shift in working minutes, a run that loses its night, an early
# finish while tardiness or overtime remains, an on-time order losing cutoff buffer; thresholds are first guesses
TRIGGERS = {"max_work_shift": 120, "max_night_loss": 60, "early_finish": 30, "max_buffer_loss": 60}
# the GA stops at its time limit or after 20 generations without a better plan (user 2026-11-30: no generation limit,
# so that it uses the same wall clock as CP-SAT; 20 is a first guess)
GA = {"planner": "ga", "patience": 20}
# seconds per triggered rescheduling, CP-SAT and GA alike (user 2026-11-30: 60, else 30; 30 because under 95 % load
# every triggered call uses its whole budget, protocol 143)
TRIGGER_TIME_LIMIT = 30.0
# fewer seeds under disturbance, where each run takes hours (user 2026-11-30); the first ones, so they match undisturbed
DISTURBED_SEEDS = {"one_day": range(1, 11), "daily": range(1, 11)}


def config(scenario: str, disturbance: str) -> dict:
    d = dict(DISTURBANCES[disturbance])
    disturbed = d["sigma"] > 0
    trigger = TRIGGERS if disturbed else {}
    policies = {"rule": {"planner": "rule"}, "cpsat": {"planner": "cpsat"},
                "cpsat-phantoms": {"planner": "cpsat", "phantoms": "loaded"},
                "ga": dict(GA), "ga-phantoms": GA | {"phantoms": "loaded"}}
    if disturbed:  # the triggered reschedulings: CP-SAT itself (short objective) or the GA, same budget
        for name in ("cpsat", "cpsat-phantoms"):
            policies[f"{name}-ga"] = policies[name] | {"triggered": "ga", "patience": GA["patience"]}
            policies[name] |= {"triggered": "cpsat"}
    return {
        "name": f"sw-{scenario.replace('_', '')}-{disturbance}",
        "arrivals": {"seed": 0, "base": BASE, "rates": {}, "window_days": 7, "backlog": 4, "due_working_days": 5},
        "days": {"kind": scenario},
        "seeds": list(DISTURBED_SEEDS.get(scenario, SCENARIOS[scenario]) if disturbed else SCENARIOS[scenario]),
        **d,
        "buffer": 480,  # protocol (127): the larger buffer removed most tardiness
        "time_limit": 30.0,  # per CP-SAT level (wall clock) and per GA call
        "deterministic_time": 300.0,  # high: the wall clock decides (several threads are not reproducible anyway)
        "workers": 8,
        **({"trigger_time_limit": TRIGGER_TIME_LIMIT} if disturbed else {}),
        "policies": {k: p | trigger | {"stable": True} for k, p in policies.items()},
    }


if __name__ == "__main__":
    for scenario in SCENARIOS:
        for disturbance in DISTURBANCES:
            c = config(scenario, disturbance)
            (ROOT / "experiments" / f"{c['name']}.json").write_text(json.dumps(c, indent=2) + "\n", encoding="utf-8")
            print(c["name"])  # noqa: T201
