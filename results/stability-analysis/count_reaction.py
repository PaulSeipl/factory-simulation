"""Count 3 of protocol (265): reaction delay. The plan state after every event of the history (START, REPAIR,
REPLAN); per real order with a due date, its planned completion C_k (latest end of the operations serving it) and
whether it is tardy (days_late(due, C_k) > 0). An episode starts when the plan first shows the order tardy and ends
when a later plan shows it on time again ("recovered", by the event type that did it) or when the order finishes
late in the realized schedule ("finished late"). Durations in hours.

    uv run python results/stability-analysis/count_reaction.py <plans dir> <policy> <seed> ..."""
import collections
import statistics as st
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from load_run import load

from simulation.calendar import days_late


def episodes(plans, name):
    _, ci, hist, R = load("ablation-daily-load95", plans, name)
    cal = ci.calendar
    ops_of = collections.defaultdict(list)
    for o in range(ci.n_ops):
        for k in ci.op_orders[o]:
            ops_of[k].append(ci.op_keys[o])
    due = {k: ci.due_date[k] for k in range(len(ci.order_ids)) if ci.due_date[k] is not None}
    real_end = collections.defaultdict(int)
    by_key = {(a["order_id"], a["op_id"]): a for a in R}
    for k in due:
        real_end[k] = max(by_key[x]["end"] for x in ops_of[k])
    plan, since, out = {}, {}, []
    order_of_op = collections.defaultdict(list)
    for o in range(ci.n_ops):
        for k in ci.op_orders[o]:
            order_of_op[ci.op_keys[o]].append(k)
    for h in hist:
        touched = set()
        for a in h["changed"]:
            key = (a["order_id"], a["op_id"])
            plan[key] = a["end"]
            touched.update(order_of_op.get(key, ()))
        for k in touched:
            if k not in due or any(x not in plan for x in ops_of[k]):
                continue
            tardy = days_late(cal, due[k], max(plan[x] for x in ops_of[k])) > 0
            if tardy and k not in since and h["t"] < real_end[k]:
                since[k] = h["t"]
            elif not tardy and k in since:
                out.append(("recovered " + h["type"], (h["t"] - since.pop(k)) / 60))
    for k, t0 in since.items():
        out.append(("finished late" if days_late(cal, due[k], real_end[k]) > 0 else "finished on time",
                    (real_end[k] - t0) / 60))
    return out


if __name__ == "__main__":
    plans, pols, seeds = sys.argv[1], sys.argv[2].split(","), sys.argv[3:]
    for p in pols:
        E = [e for s in seeds for e in episodes(plans, f"{p}-{s}")]
        by = collections.defaultdict(list)
        for kind, d in E:
            by[kind].append(d)
        print(f"{p}: episodes={len(E)}", flush=True)
        for kind, v in sorted(by.items()):
            v.sort()
            print(f"   {kind:22s} n={len(v):4d} median h={st.median(v):6.1f} p75={v[int(.75 * (len(v) - 1))]:6.1f}"
                  f" mean={st.mean(v):6.1f}", flush=True)
