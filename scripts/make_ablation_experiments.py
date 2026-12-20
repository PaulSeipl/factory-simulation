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
the home PC and are compared only with each other."""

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


if __name__ == "__main__":
    c = ablation_config()
    (ROOT / "experiments" / f"{c['name']}.json").write_text(json.dumps(c, indent=2) + "\n", encoding="utf-8")
    print(c["name"])  # noqa: T201
