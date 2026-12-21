"""How often does the machine-gap fix change a plan (protocol (264))? Per captured load-95 call: EDD + ECT and two
random GA chromosomes, old and new dispatcher; operations whose start differs, and how many start earlier.

    uv run python results/stability-analysis/fix_effect.py <old dispatching.py> <call.pkl> ..."""
import importlib.util, pickle, random, sys

from simulation.planners import ga

spec = importlib.util.spec_from_file_location("dispatching_old", sys.argv[1])
old = importlib.util.module_from_spec(spec); spec.loader.exec_module(old)
new = ga.dispatch_plan
changed_calls = 0
for path in sys.argv[2:]:
    with open(path, "rb") as f:
        ci, snap, _h, _p = pickle.load(f)
    rng = random.Random(0)
    genes = [[rng.random() for _ in range(5 * ci.n_ops)] for _ in range(2)]
    row = []
    for g in [None, *genes]:
        plans = []
        for fn in (old.dispatch_plan, new):
            ga.dispatch_plan = fn
            plans.append(fn(ci, old.edd if fn is old.dispatch_plan else ga.SEQUENCING_RULES["edd"], None, snap)
                         if g is None else ga.decode(ci, g, 100, snap))
        a, b = ({(x.order_id, x.op_id): x.start for x in p.assignments} for p in plans)
        row.append((sum(b[k] != a.get(k) for k in b), sum(b[k] < a.get(k, b[k]) for k in b)))
    ga.dispatch_plan = new
    if any(r[0] for r in row):
        changed_calls += 1
        print(path.rsplit("/", 1)[-1], ci.n_ops, row, flush=True)
print(f"calls={len(sys.argv) - 2} with a changed plan={changed_calls}")
