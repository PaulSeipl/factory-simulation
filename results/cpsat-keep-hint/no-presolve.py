"""INFEASIBLE completions of the real hint: the same completion without presolve, with the snapshot as it is and with
the late ends set back to the planned ones (infeasible.py). Usage: python no-presolve.py CALL.pkl ..."""
import pickle
import sys
from pathlib import Path

from simulation.check.feasibility import check_schedule
from simulation.objectives import buffer_first
from simulation.planners import cpsat


class Done(Exception):
    pass


real = cpsat._complete_hint


def completion(ci, snapshot, hint, promises, presolve):
    r = []

    def complete(model, solver):
        solver.parameters.max_time_in_seconds = 60
        solver.parameters.cp_model_presolve = presolve
        r.append(f"{real(model, solver)} {solver.wall_time:.1f} s")
        raise Done
    cpsat._complete_hint = complete
    try:
        cpsat.solve(ci, buffer_first(480, promises=promises), 60, 8, 101, hint=hint, snapshot=snapshot)
    except Done:
        return r[0]


for path in map(Path, sys.argv[1:]):
    with open(path, "rb") as f:
        ci, snapshot, hint, promises = pickle.load(f)
    planned = {(a.order_id, a.op_id): a.end for a in hint}
    on_time = snapshot.model_copy(update={"frozen": tuple(
        f.model_copy(update={"end": planned.get((f.order_id, f.op_id), f.end)}) if f.running else f
        for f in snapshot.frozen)})
    for name, snap in (("as it is", snapshot), ("planned ends", on_time)):
        print(path.stem, name, "| presolve", completion(ci, snap, hint, promises, True), "| without",
              completion(ci, snap, hint, promises, False), flush=True)
    frozen = {(f.order_id, f.op_id) for f in on_time.frozen}
    for v in check_schedule(ci, hint, on_time, (*snapshot.breaks, *snapshot.planned_breaks)):
        if v.constraint not in ("C1", "C14"):
            print("   ", v.constraint, v.message[:230])
    for f in on_time.frozen:
        if f.running:
            print("    running", f.order_id, f.op_id, f.machine, f.start, f.end, f.workers)
    for a in sorted(hint, key=lambda a: a.start):
        if (a.order_id, a.op_id) not in frozen and a.start < snapshot.t + 45:
            print("    next", a.order_id, a.op_id, a.machine, a.start, a.end, a.workers)
