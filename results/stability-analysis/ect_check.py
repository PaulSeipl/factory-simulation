"""EDD + ECT old vs new on the calls fix_effect.py lists (protocol (264)): buffer_first levels (real T, promise T,
buffer shortfall) and, on mills, how many operations the new plan puts on a machine with a fixed window ahead.

    uv run python results/stability-analysis/ect_check.py <old dispatching.py> <call.pkl> ..."""
import importlib.util, pickle, sys

from simulation.objectives import buffer_first
from simulation.planners.dispatching import dispatch_plan, ect, edd

spec = importlib.util.spec_from_file_location("dispatching_old", sys.argv[1])
old = importlib.util.module_from_spec(spec); spec.loader.exec_module(old)
b = w = e = 0
for path in sys.argv[2:]:
    with open(path, "rb") as f:
        ci, snap, _h, prom = pickle.load(f)
    obj = buffer_first(480, promises=prom)
    lv = lambda p: tuple(l.evaluate(ci, p.assignments, p.breaks) for l in obj.levels)[:3]  # noqa: E731
    po, pn = old.dispatch_plan(ci, old.edd, old.ect, snap), dispatch_plan(ci, edd, ect, snapshot=snap)
    a, c = lv(po), lv(pn)
    b += c < a; w += c > a; e += c == a
    print(f"{path.rsplit('/', 1)[-1]:26s} {a} -> {c}", flush=True)
print(f"EDD+ECT: new better {b}, worse {w}, equal {e}")
