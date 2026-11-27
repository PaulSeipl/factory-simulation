"""Quick comparison of the stored full runs (the notebook shows the same)."""
import csv, json, sys
from collections import Counter
from pathlib import Path
R = Path(__file__).parent
for D in sorted(p for p in R.iterdir() if p.is_dir() and (p / "summary.json").exists() and "-m20-" in p.name):
    s = json.loads((D / "summary.json").read_text("utf-8"))
    me = [o for o in csv.DictReader(open(D / "orders.csv", encoding="utf-8")) if o["measured"] == "1"]
    mg = sorted(int(o["margin"]) for o in me)
    c = [json.loads(l) for l in open(D / "calls.jsonl", encoding="utf-8")]
    a = json.loads((D / "schedule.json").read_text("utf-8"))["assignments"]
    day = night = 0; lo, hi = 7 * 1440 - 480, 28 * 1440 - 480
    for x in a:
        if (x["machine"] or "").startswith("mill"):
            for t in range(max(x["start"], lo), min(x["end"], hi)):
                mod, wd = (t + 480) % 1440, ((t + 480) // 1440) % 7
                day += wd < 5 and 480 <= mod < 1050; night += not (wd < 5 and 480 <= mod < 1050)
    wip = [w for t, w in s["mill_wip"]]
    print(f"{D.name:28} tardy {sum(int(o['days_late'])>0 for o in me):2}/{len(me)} cutoffs {sum(int(o['days_late']) for o in me):3} "
          f"OT {s['metrics']['overtime']:4} margin p10 {mg[len(mg)//10]:5} med {mg[len(mg)//2]:5}  WIP d8 {wip[7]:4} max {max(wip):4} "
          f"mill/day shift {day/15:4.0f} out {night/15:4.0f}  fallback {sum(x['status']=='FALLBACK' for x in c)}  run {s['seconds']}s")
