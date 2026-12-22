"""Writes experiments/ablation-daily-load95.json: the ablation of the rescheduling policy (user 2026-12-20).

    uv run python scripts/make_ablation_experiments.py

Base: main2-daily-load95. What do (a) the triggers between arrivals and (b) the frozen horizon with the promises
contribute? Arms, all with the GA (after the CP-SAT findings of protocol (235)):
- full: every trigger of the main experiments and the tardiness trigger, stable;
- no-triggers: complete rescheduling at arrivals only, shift repair in between;
- no-stability: as full without the frozen horizon, the promises and their objective level (`stable` switches them
  together);
- full-repeat: full again, for the noise between two runs of one setting (two seeds, scripts/run_ablation.py).

Same start plan in every arm (EDD + ECT, no solver). 45 s per call after a disturbance, 90 s at an arrival (the 30 to 60
of the main experiments times 1.5, for the slower home PC). 7 measured and 7 run-out days (user). The rows come from
the home PC and are compared only with each other.

ablation2-daily-load95 (user 2026-12-21): the same arms on the code with the dispatcher fix (protocol (263)), every arm
with the half-shift frozen horizon of main3, and `SEEDS2`; the rows of ablation-daily-load95 (80a3ed3) are not used.

ablation3-peak-load95 (user 2026-12-22): only full and no-stability (and full-repeat), on the peak days of
main3-peak-load95 with its 10 measured days, since in ablation2 both arms were close to 0 tardy days, so a cost of the
stability rule could stay hidden. The rows come from the pool nodes (scripts/slurm-ablation3.sh)."""

import json

from make_main_experiments import ROOT, main_config

TRIGGERS = ("max_work_shift", "max_night_loss", "max_buffer_loss", "max_tardiness_increase", "early_finish",
            "triggered")


def ablation_config() -> dict:
    c = main_config("daily", "load95")
    full = c["policies"]["ga"] | {"triggered": "ga", "max_tardiness_increase": 0, "start": "rule", "rule": "edd"}
    return {k: v for k, v in c.items() if k not in ("call_time_limit", "call_budget")} | {  # those are CP-SAT's
        "name": "ablation-daily-load95", "seeds": [101, 102, 103, 104, 105, 106],
        "days": c["days"] | {"measure": 7, "runout": 7}, "time_limit": 90.0, "trigger_time_limit": 45.0,
        "policies": {"full": full, "no-triggers": {k: v for k, v in full.items() if k not in TRIGGERS},
                     "no-stability": full | {"stable": False}, "full-repeat": full}}


SEEDS2 = [101, 102, 103, 104, 105, 106]


def ablation2_config() -> dict:
    """30 s / 60 s per call as main3 and 5 measured days (user 2026-12-21); 7 run-out days, since with 5 up to 17 of 23
    measured orders of `no-triggers` finished after the last arrival in the 80a3ed3 runs, with 7 up to 11."""
    c = ablation_config()
    return c | {"name": "ablation2-daily-load95", "seeds": SEEDS2, "time_limit": 60.0, "trigger_time_limit": 30.0,
                "days": c["days"] | {"measure": 5, "runout": 7},
                "policies": {k: p | {"frozen_horizon": "half_shift"} for k, p in c["policies"].items()}}


def ablation3_config() -> dict:
    """full against no-stability of ablation2 at the peak load, 10 measured and 7 run-out days."""
    c = ablation2_config()
    return c | {"name": "ablation3-peak-load95", "days": main_config("peak", "load95")["days"] | {"runout": 7},
                "policies": {k: c["policies"][k] for k in ("full", "no-stability", "full-repeat")}}


if __name__ == "__main__":
    for c in (ablation_config(), ablation2_config(), ablation3_config()):
        (ROOT / "experiments" / f"{c['name']}.json").write_text(json.dumps(c, indent=2) + "\n", encoding="utf-8")
        print(c["name"])  # noqa: T201
