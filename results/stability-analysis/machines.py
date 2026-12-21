"""Machine use in the realized schedules (protocol (262)): busy share over [0, last real end) and per day.

    python results/stability-analysis/machines.py <plans dir> <policy>-<seed> ..."""
import json, sys, collections

def run(plans, name):
    R = [json.loads(l) for l in open(f"{plans}/{name}-realized.jsonl", encoding="utf-8")]
    end = max(a["end"] for a in R if a["order_id"].startswith("O"))
    busy = collections.defaultdict(int)
    for a in R:
        if a["machine"]: busy[a["machine"]] += min(a["end"], end) - min(a["start"], end)
    return end, {m: b / end for m, b in sorted(busy.items())}

if __name__ == "__main__":
    for name in sys.argv[2:]:
        end, u = run(sys.argv[1], name)
        print(f"{name:24s} end={end/1440:5.1f}d " + " ".join(f"{m}:{v:.2f}" for m, v in u.items()), flush=True)
