"""Tolerance on planned overtime in the configuration where the replan cascades occurred (protocol (152)).
One run: uv run python results/repair-overtime-test/full_test.py <policy> <tolerance> [seed, default 2].
Base: experiments/sw-kappa-daily-load85.json unchanged (3 measured + 1 run-out day, 10 s per level, trigger 30 s),
one seed, 6 CP-SAT workers (two runs side by side on 12 cores). Rows and plan logs: results/repair-overtime-test/
full-tol<N>/."""

import json
import sys
from pathlib import Path

import simulation.experiment as ex
from simulation.io.json_loader import read_model

policy, tol = sys.argv[1], int(sys.argv[2])
seed = int(sys.argv[3]) if len(sys.argv) > 3 else 2
base = read_model(Path("experiments/sw-kappa-daily-load85.json"), ex.ExperimentConfig)
c = base.model_copy(update={
    "name": f"full-tol{tol}", "seeds": [seed], "workers": 6,
    "policies": {policy: base.policies[policy].model_copy(update={"overtime_tolerance": tol or None})}})
path = ex.run_task(c, policy, seed, Path("results/repair-overtime-test"))
print(path, json.loads(path.read_text())["reschedulings"])  # noqa: T201
