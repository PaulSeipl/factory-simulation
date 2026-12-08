"""Slack of the plans right after each complete rescheduling, per run of the kappa sweep (load 85).
Usage: uv run python slack_diag.py <dir with plans/>"""

import json
import statistics as st
import sys
from pathlib import Path

from simulation.arrival_generator import ArrivalParams
from simulation.control.nesting import Nesting
from simulation.calendar import working_minutes
from simulation.control.rescheduling import _off_shift
from simulation.experiment import ExperimentConfig
from simulation.model.compiled import compile_instance
from simulation.model.schedule import Assignment

ROOT = Path(__file__).resolve()
from simulation.io.json_loader import read_model
cfg = read_model(Path("experiments/sw-kappa-daily-load85.json"), ExperimentConfig)
plans = Path(sys.argv[1]) / "plans"
cis = {}


def ci_for(seed):
    if seed not in cis:
        days = cfg.days
        n = days.warmup + days.measure + days.runout
        arr = cfg.arrivals.model_copy(update={"seed": seed})
        arr = ArrivalParams(**dict(arr) | {"rates": {}, "days": days.schedule(seed, cfg.seeds),
                                           "window_days": 7 * (n // 5 + 2)})
        cis[seed] = compile_instance(Nesting(arr).instance())
    return cis[seed]


for f in sorted(plans.glob("*.jsonl")):
    if f.stem.endswith("realized"):
        continue
    policy, seed = f.stem.rsplit("-", 1)
    cal = ci_for(int(seed)).calendar
    plan, replans = {}, []
    for line in f.open():
        r = json.loads(line)
        for a in r["changed"]:
            plan[a["order_id"], a["op_id"]] = Assignment.model_validate(a)
        if r["type"] == "REPLAN":
            replans.append((r["t"], dict(plan)))
    slacks, nights, earls = [], [], []
    for t, p in replans:
        open_ = [a for a in p.values() if a.start >= t]
        by_order = {}
        for a in p.values():
            by_order.setdefault(a.order_id, []).append(a)
        s = []
        for a in open_:
            # shortcut: predecessor = latest op of the same order ending by a.start (the nested instance is not rebuilt)
            ends = [b.end for b in by_order[a.order_id] if b is not a and b.end <= a.start]
            if ends:
                s.append(working_minutes(cal, max(ends), a.start))
        slacks.append(s)
        # shortcut: off-shift minutes of machine ops (true unattended shares need the nested instance)
        nights.append(sum(a.end - a.start - working_minutes(cal, a.start, a.end) for a in open_ if a.machine))
        ends_o = {}
        for a in open_:
            ends_o[a.order_id] = max(ends_o.get(a.order_id, 0), a.end)
        earls.append(list(ends_o.values()))
    allslack = [x for s in slacks for x in s]
    gaps = [b - a for (a, _), (b, _) in zip(replans, replans[1:], strict=False)]
    print(f"{f.stem:18s} replans {len(replans):3d}  ops {len(allslack):6d}  "
          f"zero-slack {sum(x == 0 for x in allslack) / len(allslack):.0%}  "
          f"slack<=30 {sum(x <= 30 for x in allslack) / len(allslack):.0%}  "
          f"median slack {st.median(allslack):5.0f}  "
          f"off-shift/plan {st.mean(nights):6.0f}  "
          f"median gap to next replan {st.median(gaps) if gaps else 0:5.0f}")
