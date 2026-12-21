"""Does a call improve on the plan it starts from (repaired plan, or EDD + ECT for the edd variants) if every level
runs on? From compare3.csv. Usage: python summary3.py"""
import csv
from collections import Counter, defaultdict
from pathlib import Path

v = lambda x: tuple(map(int, x.split()))  # noqa: E731
d = defaultdict(list)
for r in csv.DictReader(open(Path(__file__).parent / "compare3.csv", encoding="utf-8")):
    d[r["variant"], int(float(r["budget"]))].append(r)
for k, rs in sorted(d.items()):
    start = lambda r: v(r["edd"] if "edd" in k[0] else r["hint"])  # noqa: B023, E731
    unk = [r for r in rs if r["level_statuses"].startswith("UNK")]
    first = Counter(next((i + 1 for i, (x, y) in enumerate(zip(v(r["plan"]), start(r), strict=True)) if x != y), 0)
                    for r in rs)
    print(*k, "| calls", len(rs), "| better/equal/worse than its start",
          *(sum(f(v(r["plan"]), start(r)) for r in rs) for f in (tuple.__lt__, tuple.__eq__, tuple.__gt__)),
          "| first level that differs (0: none)", dict(sorted(first.items())), "| level 1 without solution", len(unk),
          "of these better", sum(v(r["plan"]) < start(r) for r in unk), "| violations",
          sum(int(r["violations"]) for r in rs), "| max s", max(float(r["total_s"]) for r in rs))
