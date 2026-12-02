"""Does repair_overtime=True stop the replan cascades? One run: uv run python rot_test.py <policy> <on|off>.
Base: experiments/sw-kappa-daily-load85.json shortened (2 measured days, seed 2, shorter CP-SAT limits).
Row and plan logs go to results/repair-overtime-test/rot-<on|off>/ (durable)."""

import functools
import json
import sys
from pathlib import Path

import simulation.experiment as ex
from simulation.io.json_loader import read_model

policy, arm = sys.argv[1], sys.argv[2]  # arm: off, on (repair_overtime) or tol<N> (overtime_tolerance N)
if arm == "on":  # the only difference between the arms
    ex.ReschedulingPolicy = functools.partial(ex.ReschedulingPolicy, repair_overtime=True)

base = read_model(Path("experiments/sw-kappa-daily-load85.json"), ex.ExperimentConfig)
pols = {"cpsat": base.policies["cpsat"],
        "cpsat-k5-0-1": base.policies["cpsat-k5-0-1"].model_copy(update={"time_limit": 4 * 3.0 / 3})}
if arm.startswith("tol"):
    pols = {k: p.model_copy(update={"overtime_tolerance": int(arm[3:])}) for k, p in pols.items()}
c = base.model_copy(update={"name": f"rot-{arm}", "seeds": [2], "time_limit": 3.0, "trigger_time_limit": 6.0,
                            "workers": 3, "days": base.days.model_copy(update={"measure": 2, "runout": 1}),
                            "policies": pols})
out = Path("results/repair-overtime-test")
path = ex.run_task(c, policy, 2, out)
print(path, json.loads(path.read_text())["reschedulings"])  # noqa: T201
