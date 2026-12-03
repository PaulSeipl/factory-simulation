"""Smoke run of protocol (141): the new triggers on sw-daily-load95, seed 3. Writes the row and every decision.

    uv run python results/smoke-141/run.py <policy> [<measure> <runout> [<prefix>]]

With measure and runout (days) the episode is shortened and the files get the prefix "<prefix>-" (default
"short"); the plan files go to <prefix>/.
"""
import collections
import json
import sys
from pathlib import Path

import simulation.control.rescheduling as rs
import simulation.experiment as ex
from simulation.io.json_loader import read_model
from simulation.model.schedule import Schedule

OUT = Path(__file__).parent
policy = sys.argv[1]
short = len(sys.argv) > 2
prefix = sys.argv[4] if len(sys.argv) > 4 else "short"
tag = f"{prefix}-{policy}" if short else policy
captured = {}
_execute = ex.execute


def recording(*a, **k):  # keep the decisions, the realized plan and the instance, which run_one does not store
    r = _execute(*a, **k)
    captured["d"] = r.decisions
    plan = Schedule(assignments=tuple(r.schedule), breaks=r.breaks)
    (OUT / f"{tag}-schedule.json").write_text(plan.model_dump_json())
    if (nesting := k.get("nesting")) is not None:
        (OUT / f"{tag}-instance.json").write_text(nesting.instance().model_dump_json())
    return r


ex.execute = recording
wrappers = []
_phantom_planner = ex.phantom_planner


def keeping(*a, **k):  # the phantom wrapper, kept to read the phantom part of every plan
    wrappers.append(_phantom_planner(*a, **k))
    return wrappers[-1]


ex.phantom_planner = keeping
ph_log = (OUT / f"{tag}-phantoms.jsonl").open("w", encoding="utf-8") if policy.endswith("phantoms") else None
log = (OUT / f"{tag}-replans.jsonl").open("w", encoding="utf-8")  # one line per complete rescheduling, as it runs
_reschedule = rs._reschedule


def streaming(ci, snap, repaired, repaired_breaks, policy, decisions, triggers):
    plan = _reschedule(ci, snap, repaired, repaired_breaks, policy, decisions, triggers)
    log.write(json.dumps(decisions[-1], default=str) + "\n")
    log.flush()
    if ph_log and wrappers:
        ph_log.write(json.dumps({"t": snap.t, "ops": [[a.order_id, a.op_id, a.machine, a.start, a.end,
                                                        list(a.workers)]
                                                       for a in wrappers[-1].phantoms]}) + "\n")
        ph_log.flush()
    return plan


rs._reschedule = streaming
cfg = read_model(Path("experiments/sw-daily-load95.json"), ex.ExperimentConfig)
if short:
    days = cfg.days.model_copy(update={"measure": int(sys.argv[2]), "runout": int(sys.argv[3])})
    cfg = cfg.model_copy(update={"days": days})
row = ex.run_one(cfg, policy, 3, OUT / prefix if short else OUT)  # own plan files, the full run keeps its own
dec = captured["d"]
replans = [d for d in dec if d["type"] == "REPLAN"]
row["replans"] = len(replans)
row["triggers"] = dict(collections.Counter(t for d in replans for t in d["triggers"]))
(OUT / f"{tag}-decisions.jsonl").write_text("\n".join(json.dumps(d, default=str) for d in dec) + "\n")
(OUT / f"{tag}-row.json").write_text(json.dumps(row, default=str, indent=1))
print(json.dumps({k: row[k] for k in ("wall_time", "replans", "triggers", "measured_tardy", "measured_orders",
                                      "measured_tardy_days", "measured_broken_promises", "overtime") if k in row}))
