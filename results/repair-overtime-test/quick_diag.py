"""What does the repair move between a complete rescheduling and one that follows within 5 minutes?
For each such pair: the op with the largest working-minute start shift (that is what fires work_shift), whether its
planned start lay outside the shift, and how far it moved. Usage: uv run python quick_diag.py <dir with plans/>"""

import json
import statistics as st
import sys
from collections import Counter
from pathlib import Path

from simulation.arrival_generator import ArrivalParams
from simulation.calendar import working_minutes
from simulation.control.nesting import Nesting
from simulation.experiment import ExperimentConfig
from simulation.io.json_loader import read_model
from simulation.model.compiled import compile_instance

cfg = read_model(Path("experiments/sw-kappa-daily-load85.json"), ExperimentConfig)
d = cfg.days
arr = ArrivalParams(**dict(cfg.arrivals.model_copy(update={"seed": 1})) | {
    "rates": {}, "days": d.schedule(1, cfg.seeds), "window_days": 7 * ((d.warmup + d.measure + d.runout) // 5 + 2)})
cal = compile_instance(Nesting(arr).instance()).calendar  # the calendar does not depend on the seed


def in_shift(t):
    return working_minutes(cal, t, t + 1) == 1


for f in sorted((Path(sys.argv[1]) / "plans").glob("*.jsonl")):
    if f.stem.endswith("realized"):
        continue
    recs = [json.loads(line) for line in f.open()]
    plan, anchor, anchor_t = {}, None, None
    worst = []  # (old start in shift?, working shift, wall shift, step) of the largest mover per quick pair
    moved_steps = Counter()
    for r in recs:
        if r["type"] == "REPLAN" and anchor is not None and r["t"] - anchor_t <= 5:
            moves = [(working_minutes(cal, min(a["start"], b["start"]), max(a["start"], b["start"])),
                      b["start"] - a["start"], in_shift(a["start"]), k[1])
                     for k, a in anchor.items() if (b := plan.get(k)) and a["start"] >= anchor_t
                     and b["start"] != a["start"]]
            if moves:
                w = max(moves)
                worst.append(w)
                moved_steps.update(m[3] for m in moves if m[0] > 120)
        for a in r["changed"]:
            plan[a["order_id"], a["op_id"]] = a
        if r["type"] in ("REPLAN", "START"):
            anchor, anchor_t = dict(plan), r["t"]
    if not worst:
        continue
    print(f"{f.stem:18s} quick pairs {len(worst):3d}  largest mover: median work shift {st.median(w[0] for w in worst):4.0f}"
          f"  median wall shift {st.median(w[1] for w in worst):6.0f}"
          f"  planned start outside shift {sum(not w[2] for w in worst)}/{len(worst)}"
          f"  later {sum(w[1] > 0 for w in worst)}/{len(worst)}")
    print(f"{'':18s} steps moved > 120 working min: {dict(moved_steps.most_common(6))}")
