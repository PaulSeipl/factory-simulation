"""Do free operations go in front of fixed ones on a machine (protocol (262))? Per REPLAN at t and mill/print: L as
in machine_gaps.py (end of the last operation left unchanged that starts in [t, t + 1 day)); counted are the
operations the REPLAN placed or changed on that machine with t <= start: before L (in front of or between the
unchanged ones) or at or after L. Under the dispatcher's rule none can start before the last frozen end; the proxy
also counts operations left unchanged by chance, so no-stability gives the comparison.

    python results/stability-analysis/interleave.py <plans dir> <policy> <seed> ..."""
import json, sys

def count(plans, name):
    plan, before, after = {}, 0, 0
    for l in open(f"{plans}/{name}.jsonl", encoding="utf-8"):
        d = json.loads(l)
        changed = {(a["order_id"], a["op_id"]) for a in d["changed"]}
        for a in d["changed"]:
            plan[a["order_id"], a["op_id"]] = a
        if d["type"] != "REPLAN": continue
        t, by_m = d["t"], {}
        for k, a in plan.items():
            if a["machine"] and a["machine"].startswith(("mill", "print")) and a["start"] >= t:
                by_m.setdefault(a["machine"], []).append((k, a))
        for ops in by_m.values():
            fixed = [a["end"] for k, a in ops if k not in changed and a["start"] < t + 1440]
            if not fixed: continue
            L = max(fixed)
            for k, a in ops:
                if k in changed:
                    before += a["start"] < L; after += a["start"] >= L
    return before, after

plans, pols, seeds = sys.argv[1], sys.argv[2].split(","), sys.argv[3:]
for p in pols:
    b = sum(count(plans, f"{p}-{s}")[0] for s in seeds); a = sum(count(plans, f"{p}-{s}")[1] for s in seeds)
    print(f"{p:16s} changed machine ops in front of the last unchanged end: {b} of {a+b} ({b/(a+b):.2f})", flush=True)
