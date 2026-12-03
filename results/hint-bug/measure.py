"""Effect of the random hint between lexicographic levels (protocol (154), fix af74219) on small configurations.

Usage (from the project root): python results/hint-bug/measure.py <variant> <config> [seed ...]
The variant names the code under test; which code is imported decides PYTHONPATH (the fixed code: the project's
`src`; the buggy code: a `git archive 5298a3a src` put in front). One CSV row per run is appended to
results/hint-bug/<config>.csv as soon as the run ends, so an abort keeps what was computed. Every run uses one
CP-SAT thread and the deterministic limit of the configuration: without the bug, a run is a function of its seed.
"""

import csv
import sys
import time
from pathlib import Path

import simulation.planners.cpsat as cpsat
from simulation.carrier_generator import CarrierGeneratorParams
from simulation.experiment import ExperimentConfig, run_one
from simulation.io.json_loader import read_model

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
BASE = read_model(ROOT / "data" / "generator" / "dental-carriers-workers.json",
                  CarrierGeneratorParams).model_dump(mode="json")

CONFIGS = {
    # the configuration of tests/test_experiment.py, CP-SAT policy only
    "tiny": lambda: ExperimentConfig.model_validate({
        "name": "tiny", "seeds": [1], "workers": 1, "policies": {"cpsat": {"planner": "cpsat"}},
        "arrivals": {"seed": 0, "base": BASE | {"release_range": [0, 0], "due_date_tightness": []},
                     "rates": {"0": 3.0, "1": 3.0}, "window_days": 2, "backlog": 1}}),
    # experiments/arrivals-rate4.json with one thread (it used 8, which is not reproducible), CP-SAT policy only
    "rate4": lambda: ExperimentConfig.model_validate(
        read_model(ROOT / "experiments" / "arrivals-rate4.json", ExperimentConfig).model_dump(mode="json")
        | {"workers": 1, "policies": {"cpsat": {"planner": "cpsat"}}}),
    # experiments/sw-oneday-undisturbed.json (schöne Welt: the bug fires there, results/hint-bug/probe.py), its
    # cpsat-phantoms policy as "cpsat", one thread, work limit 5 instead of 300 per call (the same for every variant)
    "sw-oneday": lambda: _sw("sw-oneday-undisturbed", "cpsat-phantoms"),
}


def _sw(name: str, policy: str) -> ExperimentConfig:
    c = read_model(ROOT / "experiments" / f"{name}.json", ExperimentConfig).model_dump(mode="json")
    return ExperimentConfig.model_validate(c | {"workers": 1, "deterministic_time": 5.0,
                                                "hindsight_deterministic_time": 5.0,
                                                "policies": {"cpsat": c["policies"][policy]}})
KEYS = ["start_status", "start_levels", "start_bound", "reschedulings", "planned_makespan", "makespan",
        "total_tardiness", "tardy_orders", "max_lateness", "tardy_days", "overtime", "mean_start_deviation",
        "machine_changes", "swaps", "wall_limited_reschedulings"]


def main(variant: str, name: str, seeds: list[int]) -> None:
    config = CONFIGS[name]()
    out = HERE / "runs" / f"{name}-{variant}"
    out.mkdir(parents=True, exist_ok=True)
    path = HERE / f"{name}.csv"
    new = not path.exists()
    for seed in seeds:
        t0 = time.perf_counter()
        row = run_one(config, "cpsat", seed, out)
        with path.open("a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            if new:
                w.writerow(["variant", "cpsat_file", "seed", "seconds", *KEYS])
                new = False
            w.writerow([variant, Path(cpsat.__file__).parts[-5], seed, round(time.perf_counter() - t0, 1),
                        *(row.get(k) for k in KEYS)])
        print(variant, name, seed, "done", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], [int(s) for s in sys.argv[3:]] or list(range(1, 11)))
