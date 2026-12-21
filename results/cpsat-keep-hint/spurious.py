"""Is an INFEASIBLE completion of a hint that the checker accepts wrong? The completion of the EDD + ECT plan as the
hint, per solver setting. Usage: python spurious.py CALL.pkl ..."""
import pickle
import sys
from pathlib import Path

from simulation.check.feasibility import check_schedule
from simulation.objectives import buffer_first
from simulation.planners import cpsat
from simulation.planners.dispatching import dispatch_plan, ect, edd


class Done(Exception):
    pass


real = cpsat._complete_hint
for path in map(Path, sys.argv[1:]):
    with open(path, "rb") as f:
        ci, snapshot, _, promises = pickle.load(f)
    plan = dispatch_plan(ci, edd, ect, snapshot)
    print(path.stem, "violations of the hint", len(check_schedule(ci, plan.assignments, snapshot, plan.breaks)))
    for setting in ({}, {"cp_model_probing_level": 0}, {"cp_model_probing_level": 0, "random_seed": 102},
                    {"cp_model_probing_level": 0, "num_workers": 1}, {"cp_model_presolve": False}):
        def complete(model, solver, setting=setting):
            for k, v in setting.items():
                setattr(solver.parameters, k, v)
            solver.parameters.max_time_in_seconds = 60
            print("  ", setting or "default", real(model, solver), round(solver.wall_time, 1), "s", flush=True)
            raise Done
        cpsat._complete_hint = complete
        try:
            cpsat.solve(ci, buffer_first(480, promises=promises), 60, 8, 101, hint=plan.assignments, snapshot=snapshot)
        except Done:
            pass
