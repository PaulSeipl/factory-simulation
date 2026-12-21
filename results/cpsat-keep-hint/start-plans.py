"""Which start plan the planner takes, per captured call, without solving: source and level 1 of both candidates.
Usage: python start-plans.py CALL.pkl ..."""
import pickle
import sys
import time
from collections import Counter
from pathlib import Path

from simulation.objectives import buffer_first
from simulation.planners.dispatching import dispatch_plan, ect, edd, repaired_plan

count, slowest = Counter(), 0.0
for path in map(Path, sys.argv[1:]):
    with open(path, "rb") as f:
        ci, snapshot, hint, promises = pickle.load(f)
    levels = [f.evaluate for f in buffer_first(480, promises=promises).levels]
    t = time.perf_counter()
    plans = dispatch_plan(ci, edd, ect, snapshot), repaired_plan(ci, snapshot, hint)
    e, r = ([f(ci, *p) for f in levels] if p else None for p in plans)
    slowest = max(slowest, time.perf_counter() - t)
    kind = "arrival" if "arrival" in path.stem else "trigger"
    count[path.parent.name, kind, "small" if ci.n_ops < 800 else "large",
          "edd (current plan infeasible)" if r is None else "edd" if e < r else "repaired"] += 1
for k, n in sorted(count.items()):
    print(*k, n)
print("slowest", round(slowest, 2), "s")
