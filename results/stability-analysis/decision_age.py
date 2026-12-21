"""Per realized real operation: wait = start minus the time it was first in a plan; and how long before its start
the last complete rescheduling (REPLAN) changed it (protocol (262)). Under the one-day horizon an operation within a
day of its start is fixed, so its last REPLAN change lies about a day or more before its start.

    python results/stability-analysis/decision_age.py <plans dir> <policy> <seed> ..."""
import json, sys, statistics as st

def ages(plans, name):
    R = {(a["order_id"], a["op_id"]): a for a in map(json.loads, open(f"{plans}/{name}-realized.jsonl", encoding="utf-8"))}
    last, first = {}, {}
    for l in open(f"{plans}/{name}.jsonl", encoding="utf-8"):
        d = json.loads(l)
        for a in d["changed"]:
            k = (a["order_id"], a["op_id"])
            first.setdefault(k, d["t"])
            if d["type"] == "REPLAN" and k in R and d["t"] <= R[k]["start"]:
                last[k] = d["t"]
    out = []
    for k, a in R.items():
        if k[0].startswith("O") and k in last:
            out.append((a["start"] - last[k], a["start"] - first[k]))
    return out

plans, pols, seeds = sys.argv[1], sys.argv[2].split(","), sys.argv[3:]
for p in pols:
    A = [x for s in seeds for x in ages(plans, f"{p}-{s}")]
    age = sorted(a for a, _ in A)
    q = lambda v, f: v[int(f * (len(v) - 1))]
    print(f"{p:20s} n={len(A)} last-REPLAN-before-start min: median={q(age,.5)} p75={q(age,.75)} p90={q(age,.9)}"
          f" share>=1d={sum(a >= 1440 for a in age)/len(age):.2f} share<60={sum(a < 60 for a in age)/len(age):.2f}", flush=True)
