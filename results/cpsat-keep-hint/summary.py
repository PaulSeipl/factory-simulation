"""Counts per variant and budget from compare.csv. Usage: python summary.py"""
import csv
import statistics as st
from collections import defaultdict
from pathlib import Path

rows = defaultdict(list)
for r in csv.DictReader(open(Path(__file__).parent / "compare.csv", encoding="utf-8")):
    rows["arrival" if "arrival" in r["call"] else "trigger", r["variant"], int(float(r["budget"]))].append(r)
v = lambda s: tuple(map(int, s.split()))  # noqa: E731
for k, rs in sorted(rows.items()):
    plans = [r for r in rs if r["plan"]]
    print(*k, "| calls", len(rs), "| old FALLBACK", sum(r["old_status"] == "FALLBACK" for r in rs), "| KEPT",
          sum(r["status"] == "KEPT" for r in rs), "| solved by a level", sum(int(r["levels_solved"]) > 0 for r in rs),
          "| no plan", len(rs) - len(plans), "| fewer tardy days than the hint",
          sum(v(r["plan"])[0] < v(r["hint"])[0] for r in plans if r["hint"]), "| tardy days less/equal/more than rule",
          *(sum(f(v(r["plan"])[0], v(r["rule"])[0]) for r in plans) for f in (int.__lt__, int.__eq__, int.__gt__)),
          "| violations", sum(int(r["violations"] or 0) for r in rs), "| median s",
          st.median(float(r["total_s"]) for r in rs))
