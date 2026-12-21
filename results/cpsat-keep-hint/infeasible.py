"""Why is the completion INFEASIBLE at an arrival? No repair runs there, so the hint still has the planned end of a
running operation that is late. Check: the same call with the late ends set back to the planned ones.
Usage: python infeasible.py CALL.pkl [CALL.pkl ...]"""
import pickle
import sys
from pathlib import Path

from simulation.objectives import buffer_first
from simulation.planners import cpsat


class Done(Exception):
    pass


real = cpsat._complete_hint


def completion(ci, snapshot, hint, promises):
    r = []

    def complete(model, solver):
        solver.parameters.max_time_in_seconds = 60
        r.append(real(model, solver))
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
    late = [f for f in snapshot.frozen if f.running and f.end > planned.get((f.order_id, f.op_id), f.end)]
    on_time = snapshot.model_copy(update={"frozen": tuple(
        f.model_copy(update={"end": planned[f.order_id, f.op_id]}) if f in late else f for f in snapshot.frozen)})
    print(path.stem, "late:", [(f.order_id, f.op_id, planned[f.order_id, f.op_id], f.end) for f in late],
          "| completion:", completion(ci, snapshot, hint, promises), "| with the planned ends:",
          completion(ci, on_time, hint, promises), flush=True)
