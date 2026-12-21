"""GA decoder before and after the machine-gap fix (protocol (264)): decode time per chromosome, checker violations,
and how many free operations start before the end of the last frozen operation on their machine, on calls captured
from rolling main2-daily-load95 runs (pickles of the session "Deterministic instead of wall-clock limits": ci, the
snapshot the inner planner sees, i.e. with the frozen horizon, hint, promises; read only, from its scratchpad).

    uv run python results/stability-analysis/decoder_speed.py <old dispatching.py> <call.pkl> ..."""
import importlib.util, pickle, random, sys, time, statistics as st

from simulation.check.feasibility import check_schedule
from simulation.planners import ga

spec = importlib.util.spec_from_file_location("dispatching_old", sys.argv[1])
old = importlib.util.module_from_spec(spec); spec.loader.exec_module(old)
new_dispatch = ga.dispatch_plan
N = 20
for path in sys.argv[2:]:
    with open(path, "rb") as f:
        ci, snap, _hint, _promises = pickle.load(f)
    rng = random.Random(0)
    chromos = [[rng.random() for _ in range(5 * ci.n_ops)] for _ in range(N)]
    later = [f for f in snap.frozen if f.machine is not None and f.start > snap.t]
    res = {}
    for name, fn in (("old", old.dispatch_plan), ("new", new_dispatch), ("old2", old.dispatch_plan), ("new2", new_dispatch)):
        ga.dispatch_plan = fn
        times, plans = [], []
        for g in chromos:
            t = time.perf_counter(); plans.append(ga.decode(ci, g, 100, snap)); times.append(time.perf_counter() - t)
        res[name] = (times, plans)
    ga.dispatch_plan = new_dispatch
    viol = sum(len(check_schedule(ci, p.assignments, snap, p.breaks)) for p in res["new"][1][:5])
    frozen = {(f.order_id, f.op_id) for f in snap.frozen}
    last = {}
    for f in later:
        last[f.machine] = max(last.get(f.machine, 0), f.end)
    def front(p):
        return sum(1 for a in p.assignments if (a.order_id, a.op_id) not in frozen and a.machine in last and a.start < last[a.machine])
    starts = lambda p: {(a.order_id, a.op_id): a.start for a in p.assignments}  # noqa: E731
    diff = [sum(1 for k, v in starts(b).items() if v != starts(a).get(k)) for a, b in zip(res["old"][1], res["new"][1])]
    earlier = [sum(1 for k, v in starts(b).items() if v < starts(a).get(k, v)) for a, b in zip(res["old"][1], res["new"][1])]
    mo = st.mean(res["old"][0] + res["old2"][0]); mn = st.mean(res["new"][0] + res["new2"][0])
    print(f"{path.rsplit('/',1)[-1]:26s} ops={ci.n_ops} frozen_after_t_on_machines={len(later)} decode ms old={1000*mo:.0f} new={1000*mn:.0f}"
          f" ({mn/mo:.2f}x) | ops starting otherwise: {st.mean(diff):.0f}, earlier: {st.mean(earlier):.0f} | free ops in front of last frozen end: old={st.mean(map(front, res['old'][1])):.1f}"
          f" new={st.mean(map(front, res['new'][1])):.1f} | checker violations new (5 plans)={viol}", flush=True)
