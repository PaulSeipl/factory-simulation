"""The start plan of main2-daily-load95 per seed (60 s for the call, (O11)): without a hint as today, with the
SPT + ECT plan and with the EDD + ECT plan as the hint. Usage: python start.py CSV"""
import csv
import sys
import time
from pathlib import Path

from simulation.arrival_generator import ArrivalParams
from simulation.control.nesting import Nesting
from simulation.experiment import load
from simulation.model.compiled import compile_visible
from simulation.objectives import buffer_first
from simulation.planners.cpsat import solve
from simulation.planners.dispatching import dispatch_plan, ect, edd, spt

config = load(["main2-daily-load95"])[0]
objective = buffer_first(config.buffer, promises={})
rows = []
for seed in config.seeds:  # the instance as in experiment.run_one
    n = config.days.warmup + config.days.measure + config.days.runout
    arrivals = ArrivalParams(**dict(config.arrivals.model_copy(update={"seed": seed})) | {
        "rates": {}, "days": config.days.schedule(seed, config.seeds), "window_days": 7 * (n // 5 + 2)})
    ci = compile_visible(Nesting(arrivals).instance())(0)
    for name, rule in (("none", None), ("spt", spt), ("edd", edd)):
        plan = dispatch_plan(ci, rule, ect) if rule else None
        levels = lambda a, b: " ".join(str(f.evaluate(ci, a, b)) for f in objective.levels)  # noqa: B023, E731
        t = time.perf_counter()
        r = solve(ci, objective, 60, 8, seed, hint=plan.assignments if plan else None, deterministic_time=300.0,
                  call_budget=True)
        rows.append({"seed": seed, "ops": ci.n_ops, "hint": name, "status": r.status, "s": round(
            time.perf_counter() - t, 1), "plan": levels(r.schedule, r.breaks), "rule": levels(*plan) if plan else "",
            "bound": r.bound})
        print(rows[-1], flush=True)
        with open(Path(sys.argv[1]), "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, rows[0].keys())
            w.writeheader()
            w.writerows(rows)
