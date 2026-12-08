"""Anchor followed by a quick replan (<= 5 min) vs not: does the anchor plan overtime for the same evening?
Overtime tonight: a not-started op with workers whose end lies after shift_end on the anchor's day.
Usage: uv run python tonight_diag.py <dir with plans/>"""
import json, sys
from pathlib import Path
from simulation.calendar import day_index, day_start
exec(open(Path(__file__).with_name("quick_diag.py")).read().split("def in_shift")[0])  # reuse cfg and cal

for f in sorted((Path(sys.argv[1]) / "plans").glob("*.jsonl")):
    if f.stem.endswith("realized"):
        continue
    plan, anchors = {}, []
    for line in f.open():
        r = json.loads(line)
        for a in r["changed"]:
            plan[a["order_id"], a["op_id"]] = a
        if r["type"] in ("REPLAN", "START"):
            anchors.append((r["t"], r["type"], dict(plan)))
    res = {True: [0, 0], False: [0, 0]}  # quick? -> [anchors with overtime tonight, anchors]
    for (t, _, p), (t2, typ2, _) in zip(anchors, anchors[1:]):
        if typ2 != "REPLAN":
            continue
        end = day_start(cal, day_index(cal, t)) + cal.shift_end
        ot = any(a["workers"] and a["start"] >= t and a["end"] > end and a["start"] < end + cal.max_overtime
                 for a in p.values()) and t < end + cal.max_overtime
        q = t2 - t <= 5
        res[q][0] += ot
        res[q][1] += 1
    print(f"{f.stem:18s} overtime tonight: before a quick replan {res[True][0]}/{res[True][1]}"
          f"   before a later one {res[False][0]}/{res[False][1]}")
