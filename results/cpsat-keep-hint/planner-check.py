"""The planner as built ("CP-SAT with EDD start") on captured calls: report, checker, wall time; with OLD.py (the
cpsat.py of commit f431b4e) also the old planner's plan. Usage: python planner-check.py CSV BUDGET OLD.py|- CALL.pkl ..."""
import csv
import importlib.util
import pickle
import sys
import time
from pathlib import Path

from simulation.check.feasibility import check_schedule
from simulation.objectives import buffer_first
from simulation.planners import cpsat

out, budget = Path(sys.argv[1]), float(sys.argv[2])
modules = {"new": cpsat}
if sys.argv[3] != "-":
    spec = importlib.util.spec_from_file_location("old_cpsat", sys.argv[3])
    modules["old"] = sys.modules["old_cpsat"] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modules["old"])
for path in map(Path, sys.argv[4:]):
    with open(path, "rb") as f:
        ci, snapshot, hint, promises = pickle.load(f)
    objective = buffer_first(480, promises=promises)
    for name, module in modules.items():
        planner = module.cpsat_planner(budget, 8, 101, objective=objective, deterministic_time=300.0, call_budget=True)
        t = time.perf_counter()
        plan = planner(ci, snapshot, hint)
        seconds = round(time.perf_counter() - t, 1)
        last = planner.last
        plan_levels = [f.evaluate(ci, plan.assignments, plan.breaks) for f in objective.levels]
        row = {"call": path.stem, "ops": ci.n_ops, "free": ci.n_ops - len(snapshot.frozen), "budget": budget,
               "code": name, "status": last["status"], "s": seconds, "plan": plan_levels, "start": last.get("start"),
               "improved": last.get("improved"), "repaired": last.get("repaired_levels"), "edd": last.get("edd_levels"),
               "start_levels": last.get("start_levels"), "level_statuses": last.get("level_statuses"),
               "hint_completion": last["hint_completion"],
               "violations": len(check_schedule(ci, plan.assignments, snapshot, plan.breaks))}
        if name == "new":
            assert last["levels"] == plan_levels <= last["start_levels"], row
        new = not out.exists()
        with open(out, "a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, row.keys())
            if new:
                w.writeheader()
            w.writerow(row)
        print(row, flush=True)
