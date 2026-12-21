"""Planned objective levels before and after the machine-gap fix (protocol (264)), on the calls fix_effect.py lists:
EDD + ECT and two GA chromosomes, buffer_first (O11) with the call's promises; levels (real T, promises, buffer
shortfall, overtime, ...) of old and new.

    uv run python results/stability-analysis/fix_objective.py <old dispatching.py> <call.pkl> ..."""
import importlib.util, pickle, random, sys

from simulation.objectives import buffer_first
from simulation.planners import ga
from simulation.planners.dispatching import ect, edd

spec = importlib.util.spec_from_file_location("dispatching_old", sys.argv[1])
old = importlib.util.module_from_spec(spec); spec.loader.exec_module(old)
new = ga.dispatch_plan
better = worse = same = 0
for path in sys.argv[2:]:
    with open(path, "rb") as f:
        ci, snap, _h, prom = pickle.load(f)
    obj = buffer_first(480, promises=prom)
    lv = lambda p: tuple(l.evaluate(ci, p.assignments, p.breaks) for l in obj.levels)  # noqa: E731
    rng = random.Random(0)
    genes = [[rng.random() for _ in range(5 * ci.n_ops)] for _ in range(2)]
    out = []
    for g in [None, *genes]:
        r = []
        for fn, rule in ((old.dispatch_plan, (old.edd, old.ect)), (new, (edd, ect))):
            ga.dispatch_plan = fn
            r.append(lv(fn(ci, *rule, snap) if g is None else ga.decode(ci, g, 100, snap)))
        ga.dispatch_plan = new
        better += r[1] < r[0]; worse += r[1] > r[0]; same += r[1] == r[0]
        if r[1] != r[0]:
            out.append(f"{r[0][:3]}->{r[1][:3]}")
    if out:
        print(path.rsplit("/", 1)[-1], ci.n_ops, " | ".join(out), flush=True)
print(f"plans: new better {better}, worse {worse}, equal {same} (lexicographic, buffer_first levels)")
