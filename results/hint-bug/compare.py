"""Compare the runs of results/hint-bug/<config>.csv per seed across variants (fixed, buggy-a, buggy-b).

Usage: python results/hint-bug/compare.py <config>
"""

import csv
import sys
from collections import defaultdict
from pathlib import Path

KEYS = ["start_status", "start_levels", "reschedulings", "makespan", "total_tardiness", "tardy_orders", "tardy_days",
        "overtime", "mean_start_deviation", "machine_changes", "swaps", "wall_limited_reschedulings"]
SUMS = ["total_tardiness", "tardy_orders", "tardy_days", "overtime", "makespan", "mean_start_deviation",
        "machine_changes"]

rows = list(csv.DictReader((Path(__file__).parent / f"{sys.argv[1]}.csv").open(encoding="utf-8")))
by: dict[str, dict[int, dict]] = defaultdict(dict)
for r in rows:
    by[r["variant"]][int(r["seed"])] = r
print("runs:", {v: len(s) for v, s in by.items()})


def differing(a: str, b: str) -> list[int]:
    return [s for s in by[a] if s in by[b] and any(by[a][s][k] != by[b][s][k] for k in KEYS)]


for a, b in [("fixed", "buggy-a"), ("fixed", "buggy-b"), ("buggy-a", "buggy-b")]:
    print(f"{a} vs {b}: seeds differing {differing(a, b)}")
for s in sorted(set(differing("fixed", "buggy-a")) | set(differing("fixed", "buggy-b"))):
    for v in ("fixed", "buggy-a", "buggy-b"):
        print(s, v, {k: by[v][s][k] for k in KEYS})
for v in by:
    print("sum", v, {k: round(sum(float(by[v][s][k]) for s in by[v]), 1) for k in SUMS})
