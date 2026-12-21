"""Checker on dispatcher plans from every captured load-95 call (protocol (264)): per call 3 random GA chromosomes
and EDD + ECT, new code; prints the calls with violations and a total.

    uv run python results/stability-analysis/checker_sweep.py <call.pkl> ..."""
import pickle, random, sys

from simulation.check.feasibility import check_schedule
from simulation.planners.dispatching import dispatch_plan, ect, edd
from simulation.planners.ga import decode

bad = total = 0
for path in sys.argv[1:]:
    with open(path, "rb") as f:
        ci, snap, _h, _p = pickle.load(f)
    rng = random.Random(0)
    plans = [decode(ci, [rng.random() for _ in range(5 * ci.n_ops)], 100, snap) for _ in range(3)]
    plans.append(dispatch_plan(ci, edd, ect, snapshot=snap))
    for p in plans:
        total += 1
        v = check_schedule(ci, p.assignments, snap, p.breaks)
        if v:
            bad += 1
            print(path.rsplit("/", 1)[-1], len(v), str(v[0])[:250], flush=True)
print(f"plans={total} with violations={bad}")
