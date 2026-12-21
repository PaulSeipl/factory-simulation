"""SPT + ECT against EDD + ECT as the fallback plan, per captured call: the levels of (O11) of both plans and of the
hint where it covers every operation (after a disturbance: the repaired plan). Usage: python rules.py CSV CALL.pkl ..."""
import csv
import pickle
import sys
import time
from pathlib import Path

from simulation.check.feasibility import check_schedule
from simulation.objectives import buffer_first
from simulation.planners.dispatching import dispatch_plan, ect, edd, spt

rows = []
for path in map(Path, sys.argv[2:]):
    with open(path, "rb") as f:
        ci, snapshot, hint, promises = pickle.load(f)
    objective = buffer_first(480, promises=promises)
    levels = lambda plan, breaks: tuple(f.evaluate(ci, plan, breaks) for f in objective.levels)  # noqa: B023, E731
    row = {"call": path.stem, "ops": ci.n_ops, "free": ci.n_ops - len(snapshot.frozen)}
    for name, rule in (("spt", spt), ("edd", edd)):
        t = time.perf_counter()
        plan = dispatch_plan(ci, rule, ect, snapshot)
        row[f"{name}_s"] = round(time.perf_counter() - t, 2)
        row[name] = levels(*plan)
        row[f"{name}_violations"] = len(check_schedule(ci, plan.assignments, snapshot, plan.breaks))
    row["hint"] = levels(hint, (*snapshot.breaks, *snapshot.planned_breaks)) if len(hint) == ci.n_ops else ()
    rows.append(row)
with open(sys.argv[1], "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, rows[0].keys())
    w.writeheader()
    w.writerows({k: " ".join(map(str, v)) if isinstance(v, tuple) else v for k, v in r.items()} for r in rows)
for kind in ("trigger", "arrival"):
    for lo, hi in ((0, 800), (800, 9999)):
        rs = [r for r in rows if kind in r["call"] and lo <= r["ops"] < hi]
        if not rs:
            continue
        n = lambda a, b: "/".join(str(sum(f(r[a], r[b]) for r in rs if r[a] and r[b]))  # noqa: B023, E731
                                  for f in (tuple.__lt__, tuple.__eq__, tuple.__gt__))
        mean = lambda k: round(sum(r[k][0] for r in rs if r[k]) / max(1, sum(bool(r[k]) for r in rs)), 1)  # noqa: B023, E731
        print(kind, f"ops {lo}-{hi}", "n", len(rs), "| mean tardy days SPT", mean("spt"), "EDD", mean("edd"), "hint",
              mean("hint"), "| better/equal/worse (O11): EDD to SPT", n("edd", "spt"), "SPT to hint", n("spt", "hint"),
              "EDD to hint", n("edd", "hint"), "| violations", sum(r["spt_violations"] + r["edd_violations"] for r in rs),
              "| max s", max(max(r["spt_s"], r["edd_s"]) for r in rs))
