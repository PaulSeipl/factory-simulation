"""Old against new on captured calls, and alternatives for the rest of the budget.

The new code differs from the old one only when level 1 ends without a solution, so one run gives both outcomes: the
old code returned the SPT + ECT plan exactly where the new one reports KEPT (or where both fail). Per run: the result,
the levels of the returned plan, of the hint (if it covers every operation) and of the rule plan, and the wall time.
Variants: new (the code as it is); continue (after a failed level 1 the lower levels go on from the completed hint);
level1 (level 1 may use the whole budget); noprobe (CP-SAT parameter cp_model_probing_level = 0); iter1
(max_presolve_iterations = 1); noprobe-level1 (both); goon (a lower level
without solution keeps the previous one and the levels below it still run); edd, edd-noprobe (the EDD + ECT plan from
the snapshot is the hint); all (every level without solution keeps the hint or the previous level, the next ones
run), all-edd, all-edd-half (also level 1 gets half the budget).
Usage: python compare.py CSV VARIANT[,VARIANT] BUDGET[,BUDGET] CALL.pkl [CALL.pkl ...]
"""
import csv
import pickle
import sys
import time
from pathlib import Path

from ortools.sat.python import cp_model

from simulation.check.feasibility import check_schedule
from simulation.objectives import buffer_first
from simulation.planners import cpsat
from simulation.planners.dispatching import dispatch_plan, ect, edd, spt

out, variants, budgets = Path(sys.argv[1]), sys.argv[2].split(","), [float(b) for b in sys.argv[3].split(",")]
real_complete, real_level, real_new = cpsat._complete_hint, cpsat._solve_level, cpsat._new_solver
real_keep = cpsat._keep_previous_level


def one(path: Path, variant: str, budget: float) -> dict:
    with open(path, "rb") as f:
        ci, snapshot, hint, promises = pickle.load(f)
    row = {"call": path.stem, "ops": ci.n_ops, "free": ci.n_ops - len(snapshot.frozen), "budget": budget,
           "variant": variant}
    level1, statuses = {}, []
    edd_plan = dispatch_plan(ci, edd, ect, snapshot)
    given = edd_plan.assignments if "edd" in variant else hint

    def complete(model, completion):
        t = time.perf_counter()
        status = real_complete(model, completion)
        level1["completion_s"] = round(time.perf_counter() - t, 1)
        return status

    def level(model, solver, retry_infeasible):
        first = not retry_infeasible
        if first and "level1" in variant:
            solver.parameters.max_time_in_seconds = budget
        if first and "half" in variant:
            solver.parameters.max_time_in_seconds = budget / 2
        status, wall = real_level(model, solver, retry_infeasible)
        if first:
            level1["level1"], level1["level1_s"] = solver.status_name(status), round(wall, 1)
        statuses.append(solver.status_name(status))
        if status == cp_model.UNKNOWN and (
                "all" in variant or (variant == "continue" if first else variant == "goon")):
            # the hint (the completed one, or the previous level's solution) as the level's solution
            fixed = cpsat._fixed_to_hint(model)
            solver.parameters.max_time_in_seconds = 60
            if solver.solve(fixed) in (cp_model.OPTIMAL, cp_model.FEASIBLE):
                status = cp_model.FEASIBLE
        return status, wall

    def keep(model, solver, failed):  # level1 leaves the next level no time, so keeping level 1 needs its own
        if "level1" in variant:
            solver.parameters.max_time_in_seconds = 60
        return real_keep(model, solver, failed)

    def new_solver(*args):
        solver = real_new(*args)
        if "noprobe" in variant:
            solver.parameters.cp_model_probing_level = 0
        if variant == "iter1":
            solver.parameters.max_presolve_iterations = 1
        return solver

    cpsat._complete_hint, cpsat._solve_level, cpsat._new_solver = complete, level, new_solver
    cpsat._keep_previous_level = keep
    objective = buffer_first(480, promises=promises)
    t = time.perf_counter()
    r = cpsat.solve(ci, objective, budget, 8, 101, hint=given, snapshot=snapshot, deterministic_time=300.0,
                    call_budget=True)
    total = time.perf_counter() - t
    cpsat._complete_hint, cpsat._solve_level, cpsat._new_solver = real_complete, real_level, real_new
    cpsat._keep_previous_level = real_keep
    levels = lambda plan, breaks: " ".join(str(f.evaluate(ci, plan, breaks)) for f in objective.levels)  # noqa: E731
    rule = dispatch_plan(ci, spt, ect, snapshot)
    return row | {"hint_completion": r.hint_completion, "completion_s": level1.get("completion_s"),
                  "level1": level1.get("level1"), "level1_s": level1.get("level1_s"), "status": r.status,
                  "old_status": "FALLBACK" if r.status not in ("OPTIMAL", "FEASIBLE") else r.status,
                  "levels_solved": len(r.levels), "total_s": round(total, 1),
                  "violations": len(check_schedule(ci, r.schedule, snapshot, r.breaks)) if r.schedule else "",
                  "plan": levels(r.schedule, r.breaks) if r.schedule else "", "rule": levels(*rule), "edd": levels(*edd_plan), "level_statuses": " ".join(statuses),
                  "hint": levels(hint, (*snapshot.breaks, *snapshot.planned_breaks)) if len(hint) == ci.n_ops else ""}


for path in map(Path, sys.argv[4:]):
    for budget in budgets:
        for variant in variants:
            row = one(path, variant, budget)
            new = not out.exists()
            with open(out, "a", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, row.keys())
                if new:
                    w.writeheader()
                w.writerow(row)
            print(row, flush=True)
