"""Planned use right after each complete rescheduling (protocol (262)): in the plan a REPLAN at t returns, the busy
share of the workers (operations without machine only; history assignments carry no share lengths) and of the mills
in the shift minutes of [t, t + 1 day) and [t + 1 day, t + 2 days), and the number of real operations planned to
start at or after t + 2 days (the queue the plan leaves). Compares the arms on the same windows.

    python results/stability-analysis/planned_idle.py <plans dir> <policy> <seed> ..."""
import json, sys, statistics as st
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from utilization import shift_minutes

def windows(plans, name):
    plan, out = {}, []
    for l in open(f"{plans}/{name}.jsonl", encoding="utf-8"):
        d = json.loads(l)
        for a in d["changed"]:
            plan[a["order_id"], a["op_id"]] = a
        if d["type"] != "REPLAN" or (ARRIVALS and "arrival" not in d["triggers"]): continue
        t = d["t"]
        row = []
        for lo, hi in ((t, t + 1440), (t + 1440, t + 2880)):
            cap = shift_minutes(lo, hi)
            if cap < 300: break
            w = sum(shift_minutes(max(a["start"], lo), min(a["end"], hi)) for a in plan.values()
                    if a["machine"] is None and a["start"] < hi and a["end"] > lo) / (3 * cap)
            m = sum(max(0, min(a["end"], hi) - max(a["start"], lo)) for a in plan.values()
                    if (a["machine"] or "").startswith("mill")) / (2 * (hi - lo))
            row += [w, m]
        if len(row) == 4:
            q = sum(1 for k, a in plan.items() if k[0].startswith("O") and a["start"] >= t + 2880)
            out.append(row + [q, t])
    return out

ARRIVALS = "--arrivals" in sys.argv  # only the REPLANs at arrivals, matched on (seed, t) over the arms
args = [a for a in sys.argv[1:] if a != "--arrivals"]
plans, pols, seeds = args[0], args[1].split(","), args[2:]
if ARRIVALS:
    W = {p: {(s, r[5]): r for s in seeds for r in windows(plans, f"{p}-{s}")} for p in pols}
    common = set.intersection(*(set(w) for w in W.values()))
    for p in pols:
        m = [st.mean(c) for c in zip(*(W[p][k][:5] for k in common))]
        print(f"{p:16s} arrival replans (same seed, t)={len(common)} worker day1={m[0]:.2f} day2={m[2]:.2f} | mills day1={m[1]:.2f} day2={m[3]:.2f} | ops after 2 days={m[4]:.0f}", flush=True)
    sys.exit()
for p in pols:
    R = [r for s in seeds for r in windows(plans, f"{p}-{s}") if r[4] >= 50]  # replans with a queue
    m = [st.mean(c) for c in zip(*R)]
    print(f"{p:16s} replans(queue>=50)={len(R)} worker day1={m[0]:.2f} day2={m[2]:.2f} | mills day1={m[1]:.2f} day2={m[3]:.2f} | ops after 2 days={m[4]:.0f}", flush=True)
