"""Per working day: worker busy share in the regular shift (break excluded), machine busy hours, backlog of real
operations known and not started at the shift start (protocol (262)).

    python results/stability-analysis/daily.py <plans dir> <policy>-<seed>"""
import json, sys, collections
sys.path.insert(0, __file__.rsplit("/", 1)[0].rsplit("\\", 1)[0])
from utilization import shift_minutes, ORIGIN, DAY, S0, S1, BR

def profile(plans, name):
    R = [json.loads(l) for l in open(f"{plans}/{name}-realized.jsonl", encoding="utf-8")]
    first = {}
    for l in open(f"{plans}/{name}.jsonl", encoding="utf-8"):
        d = json.loads(l)
        for a in d["changed"]:
            first.setdefault((a["order_id"], a["op_id"]), d["t"])
    end = max(a["end"] for a in R if a["order_id"].startswith("O"))
    rows = []
    for d in range((ORIGIN + end) // DAY + 1):
        if d % 7 > 4: continue
        a0, a1 = d * DAY - ORIGIN + S0, d * DAY - ORIGIN + S1
        wb = collections.defaultdict(int); mb = collections.defaultdict(int)
        for a in R:
            L = a.get("share_lengths") or []
            for i, (w, n) in enumerate(zip(a["workers"], L)):
                s = a["start"] if (len(L) == 1 or i == 0) else a["end"] - n
                wb[w] += max(0, min(s + n, a1) - max(s, a0))
            if a["machine"]:
                mb[a["machine"]] += max(0, min(a["end"], a0 + DAY - S0 + S0) - max(a["start"], a0 - S0 + S0 - 0))
        bl = sum(1 for a in R if a["order_id"].startswith("O") and first.get((a["order_id"], a["op_id"]), 0) <= a0 < a["start"])
        rows.append((d, {w: v / (S1 - S0 - BR) for w, v in sorted(wb.items())}, {m: v / 60 for m, v in sorted(mb.items())}, bl))
    return rows

if __name__ == "__main__":
    for d, w, m, bl in profile(sys.argv[1], sys.argv[2]):
        print(f"day {d:2d} backlog={bl:4d} " + " ".join(f"{k}:{v:.2f}" for k, v in w.items()) + " | " + " ".join(f"{k}:{v:.1f}h" for k, v in m.items()))
