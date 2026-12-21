"""Machine gaps in front of fixed operations (protocol (262)). The dispatcher (rule planner and the GA's decoder)
frees a machine only after the end of its last frozen operation (`planners/dispatching.py`, setup of the frozen
part: `machine_free[m] = max(machine_free[m], end)`), with no insertion into earlier gaps. Per REPLAN at t and
machine: L = end of the last operation on it that this REPLAN left unchanged and that starts in [t, t + 1 day) (a
proxy for frozen: the history holds repair and rescheduling of one t as one change); idle = minutes of [t, L) with
no operation on it; moved = operations the REPLAN placed or changed on that machine starting at or after L whose
duration fits into the idle minutes (planned after the gap, not in it).

    python results/stability-analysis/machine_gaps.py <plans dir> <policy> <seed> ..."""
import json, sys, statistics as st

def gaps(plans, name, prefix=("mill", "print")):
    plan, out = {}, []
    for l in open(f"{plans}/{name}.jsonl", encoding="utf-8"):
        d = json.loads(l)
        changed = {(a["order_id"], a["op_id"]) for a in d["changed"]}
        for a in d["changed"]:
            plan[a["order_id"], a["op_id"]] = a
        if d["type"] != "REPLAN": continue
        t = d["t"]
        by_m = {}
        for k, a in plan.items():
            if a["machine"] and a["machine"].startswith(prefix) and a["end"] > t:
                by_m.setdefault(a["machine"], []).append((k, a))
        for m, ops in by_m.items():
            fixed = [a["end"] for k, a in ops if k not in changed and t <= a["start"] < t + 1440]
            if not fixed: out.append((0, 0, 0)); continue
            L = max(fixed)
            busy = sorted((max(a["start"], t), min(a["end"], L)) for k, a in ops if a["start"] < L and a["end"] > t)
            idle, cur = 0, t
            for s, e in busy:
                if s > cur: idle += s - cur
                cur = max(cur, e)
            idle += max(0, L - cur)
            moved = sum(1 for k, a in ops if k in changed and a["start"] >= L and a["end"] - a["start"] <= idle)
            out.append((L - t, idle, moved))
    return out

plans, pols, seeds = sys.argv[1], sys.argv[2].split(","), sys.argv[3:]
for p in pols:
    G = [g for s in seeds for g in gaps(plans, f"{p}-{s}")]
    w = [g for g in G if g[0] > 0]
    print(f"{p:16s} machine-replans={len(G)} with fixed op in day1={len(w)/len(G):.2f} | span to last fixed end h={st.mean(g[0] for g in w)/60:.1f}"
          f" idle in front h={st.mean(g[1] for g in w)/60:.1f} | changed ops placed after it that fit the idle: mean={st.mean(g[2] for g in w):.1f}", flush=True)
