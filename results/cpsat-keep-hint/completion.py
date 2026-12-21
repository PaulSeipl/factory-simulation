"""The hint completion alone, per captured call: status and time, and with variants when it is INFEASIBLE: without the
hinted overtime and breaks, and with the hinted start, end, machine and workers only. Also the checker on the hint.
Usage: python completion.py CSV LIMIT CALL.pkl [CALL.pkl ...]
"""
import csv
import pickle
import sys
import time
from collections import Counter
from pathlib import Path

from simulation.check.feasibility import check_schedule
from simulation.objectives import buffer_first
from simulation.planners import cpsat

out, limit = Path(sys.argv[1]), float(sys.argv[2])
real = cpsat._complete_hint
hinted_time, slots = cpsat._hinted_worker_time, cpsat._hint_s_batch_slots


class Done(Exception):
    pass


def run(ci, snapshot, hint, promises):
    r = {}

    def complete(model, completion):
        completion.parameters.max_time_in_seconds = limit
        t = time.perf_counter()
        r["status"] = real(model, completion)
        r["s"] = round(time.perf_counter() - t, 1)
        r["value"] = completion.objective_value if r["status"] in ("OPTIMAL", "FEASIBLE") else ""
        raise Done

    cpsat._complete_hint = complete
    try:
        cpsat.solve(ci, buffer_first(480, promises=promises), limit, 8, 101, hint=hint, snapshot=snapshot,
                    deterministic_time=300.0)
    except Done:
        pass
    return r


for path in map(Path, sys.argv[3:]):
    with open(path, "rb") as f:
        ci, snapshot, hint, promises = pickle.load(f)
    row = {"call": path.stem, "ops": ci.n_ops, "free": ci.n_ops - len(snapshot.frozen), "hinted": len(hint)}
    row |= run(ci, snapshot, hint, promises)
    row |= {"no_calendar_hint": "", "no_slot_hint": "", "neither": "", "checker": ""}
    if row["status"] not in ("OPTIMAL", "FEASIBLE"):
        for key, no_time, no_slots in (("no_calendar_hint", 1, 0), ("no_slot_hint", 0, 1), ("neither", 1, 1)):
            if no_time:
                cpsat._hinted_worker_time = lambda *_: {}
            if no_slots:
                cpsat._hint_s_batch_slots = lambda *_: None
            row[key] = run(ci, snapshot, hint, promises).get("status")
            cpsat._hinted_worker_time, cpsat._hint_s_batch_slots = hinted_time, slots
        row["checker"] = dict(Counter(v.constraint for v in check_schedule(
            ci, hint, snapshot, (*snapshot.breaks, *snapshot.planned_breaks))))
    new = not out.exists()
    with open(out, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, row.keys())
        if new:
            w.writeheader()
        w.writerow(row)
    print(row, flush=True)
