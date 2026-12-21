"""main2 plan histories: tardy days of the plan before a triggered fallback against the rule plan that replaced it,
split by who made the last complete plan. `before` is the plan before the repair of the same time point, so it leaves
out what the disturbance cost and flatters the old plan. Usage: python history.py RESULTS_DIR"""
import json
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

for config in ("main2-daily-load95", "main2-peak-load95"):
    d = defaultdict(list)
    for seed in range(101, 106):
        before = last = None
        for line in open(Path(sys.argv[1]) / config / "plans" / f"cpsat-{seed}.jsonl", encoding="utf-8"):
            r = json.loads(line)
            if r["type"] == "REPLAN":
                status = r["planner"]["status"]
                if "arrival" not in r["triggers"]:
                    d[status, "after " + ("rule plan" if last == "FALLBACK" else "CP-SAT plan")].append(
                        r["metrics"]["tardy_days"] - before["tardy_days"])
                last = status
            before = r["metrics"]
    for k, v in sorted(d.items()):
        print(config, *k, "n", len(v), "change of tardy days: mean", round(st.mean(v), 2), "median", st.median(v),
              "better", sum(x < 0 for x in v), "equal", v.count(0), "worse", sum(x > 0 for x in v))
