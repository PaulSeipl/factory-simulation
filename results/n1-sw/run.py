"""Capacity signal (math/33 (N1)) in the schöne Welt (user 2026-12-01; copy of results/norm-sw/run.py).

    uv run python results/n1-sw/run.py <policy> n1 [<measure> <runout> [<seed>]]

Policy `rule-phantoms` (smoke test only): the rule inside the phantom planner, truncation "loaded".

Defaults: 5 measured + 2 run-out days, seed 3, `experiments/sw-daily-load95.json`. Writes, with the tag
"<arm>-<policy>-<seed>": the replans and the nesting decisions as they happen (JSONL), then the realized schedule, the
instance as nesting bound it, the promises, the decisions and the row with the metrics measured by acceptance day.
Copied from results/norm-sw/run.py, from results/smoke-141/run.py (patches `execute`, `_reschedule`, `stable_planner`, `Nesting.bind`); changes
no source file.
"""
import collections
import re
import json
import sys
from pathlib import Path

import simulation.control.rescheduling as rs
import simulation.experiment as ex
from simulation.arrival_generator import ReleaseNorm
from simulation.calendar import day_index, day_start, days_late, next_cutoff
from simulation.control.phantoms import _working_day_end
from simulation.control.nesting import Nesting, average_daily_capacity, default_order_load
from simulation.control.stability import order_ends
from simulation.io.json_loader import read_model
from simulation.model.compiled import compile_instance
from simulation.model.schedule import Schedule

OUT = Path(__file__).parent
policy, arm = sys.argv[1], sys.argv[2]
measure, runout = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (5, 2)
seed = int(sys.argv[5]) if len(sys.argv) > 5 else 3
assert arm == "n1", arm
tag = f"{arm}-{policy}-{seed}"
MILLS = ("mill1", "mill2")
NIGHT_RUN = (160 + 200) // 2  # typical overnight run (118): mean of the longest rework and blank-milling run of a day
WINDOW = 5  # n^win: the due window and the phantom horizon (user 2026-12-01)
DEFAULT = 5  # telescopes of a default order in the schöne Welt

cfg = read_model(Path("experiments/sw-daily-load95.json"), ex.ExperimentConfig)
days = cfg.days.model_copy(update={"measure": measure, "runout": runout})
cfg = cfg.model_copy(update={"days": days, "name": f"{cfg.name}-{arm}"})  # own plan folder per arm
if policy == "rule-phantoms":
    rule = cfg.policies["rule"]
    cfg = cfg.model_copy(update={"policies": cfg.policies | {policy: rule.model_copy(update={"phantoms": "loaded"})}})
base = cfg.arrivals.base
load = default_order_load(base, MILLS, DEFAULT)[0]
norm = ReleaseNorm(source="plan", machines=MILLS,
                   capacity_per_day=average_daily_capacity(base.calendar, NIGHT_RUN, machines=2, overtime=False),
                   window_days=WINDOW, default_load=load,
                   forecast=dict.fromkeys(cfg.arrivals.nesting_days, float(days.orders)),
                   printers=("print1",), print_run=default_order_load(base, ("print1",), DEFAULT)[0])
# quota_size is the telescopes per default order in the budget (Nesting.budget), so it must match default_load
cfg = cfg.model_copy(update={"arrivals": cfg.arrivals.model_copy(update={"norm": norm, "quota_size": DEFAULT})})
print(json.dumps({"norm": norm.model_dump()}))

captured = {}
_execute = ex.execute


def recording(*a, **k):  # the realized plan and the instance as nesting bound it, which run_one does not store
    r = _execute(*a, **k)
    captured["d"] = r.decisions
    captured["schedule"] = r.schedule
    (OUT / f"{tag}-schedule.json").write_text(Schedule(assignments=tuple(r.schedule), breaks=r.breaks)
                                              .model_dump_json())
    captured["inst"] = k["nesting"].instance()
    (OUT / f"{tag}-instance.json").write_text(captured["inst"].model_dump_json())
    return r


ex.execute = recording
_stable = ex.stable_planner


def keeping_promises(inner, promises, *a, **k):  # the promises dict run_one keeps to itself
    captured["promises"] = promises
    return _stable(inner, promises, *a, **k)


ex.stable_planner = keeping_promises
log = (OUT / f"{tag}-replans.jsonl").open("w", encoding="utf-8")  # one line per complete rescheduling, as it runs
_reschedule = rs._reschedule


def streaming(ci, snap, repaired, repaired_breaks, policy, decisions, triggers):
    plan = _reschedule(ci, snap, repaired, repaired_breaks, policy, decisions, triggers)
    log.write(json.dumps(decisions[-1], default=str) + "\n")
    log.flush()
    return plan


rs._reschedule = streaming
nest_log = (OUT / f"{tag}-nesting.jsonl").open("w", encoding="utf-8")  # one line per nesting time, as it runs
_bind, _budget = Nesting.bind, Nesting.budget
_phantom_planner = ex.phantom_planner


def recording_calls(inner, nesting, *a, **k):  # the time of the last phantom-planner call, for the nesting log
    planner = _phantom_planner(inner, nesting, *a, **k)

    def wrapped(ci, snap, current):
        nesting._last_call = snap.t
        return planner(ci, snap, current)

    wrapped.__dict__ = planner.__dict__  # .phantoms and .last stay visible
    return wrapped


ex.phantom_planner = recording_calls


def budget(self, t, after, plan, snap):
    self._last_budget = _budget(self, t, after, plan, snap)
    cal = self.params.base.calendar
    lo, hi = day_start(cal, day_index(cal, t)) + cal.shift_start, _working_day_end(cal, t, WINDOW)
    mill = collections.defaultdict(lambda: [0, 0])  # phantom nesting time -> mill minutes [inside, outside] the window
    for a in getattr(self.phantom_planner, "phantoms", None) or []:
        if a.machine in MILLS:
            inside = max(0, min(a.end, hi) - max(a.start, lo))
            mill[int(re.match(r"F(\d+)", a.order_id)[1])][0] += inside
            mill[int(re.match(r"F(\d+)", a.order_id)[1])][1] += a.end - a.start - inside
    self._last_phantoms = {"window": [lo, hi], "last_call": getattr(self, "_last_call", None),
                           "per_nesting_time": dict(sorted(mill.items()))}
    return self._last_budget


def bind(self, t, plan, snap):
    pool = [o.id for o in self.waiting if o.accepted <= t]
    self._last_budget = self._last_phantoms = None
    before = set(self.arrival)
    grown = _bind(self, t, plan, snap)
    bound = sorted(set(self.arrival) - before)
    nest_log.write(json.dumps({"t": t, "pool": len(pool), "bound": len(bound),
                               "held": len(pool) - len(bound), "budget": self._last_budget,
                               "bound_telescopes": sum(self.size[o] for o in bound),
                               "phantoms": self._last_phantoms}) + "\n")
    nest_log.flush()
    return grown


Nesting.budget, Nesting.bind = budget, bind


def by_acceptance(inst, schedule, promises, warmup, measure) -> dict:
    """Metrics over the orders ACCEPTED on the measured days (user 2026-11-30); experiment.measured selects by
    release, which a norm shifts. Lead time and pool time from acceptance, in minutes."""
    ci = compile_instance(inst)
    cal, ends = ci.calendar, order_ends(ci, schedule)
    accept_days = sorted({o.accepted for o in inst.orders})
    window = set(accept_days[warmup:warmup + measure])
    orders = [o for o in inst.orders if o.accepted in window]
    late = [days_late(cal, o.due_date, ends[o.id]) for o in orders]
    n = max(1, len(orders))
    return {"acc_orders": len(orders), "acc_tardy": sum(x > 0 for x in late), "acc_tardy_days": sum(late),
            "acc_lead_time": round(sum(ends[o.id] - o.accepted for o in orders) / n, 1),
            "acc_broken_promises": sum(next_cutoff(cal, ends[o.id]) > promises[o.id] for o in orders
                                       if o.id in promises),
            "acc_mean_pool_time": round(sum(o.arrival - o.accepted for o in orders) / n, 1),
            "acc_max_pool_time": max((o.arrival - o.accepted for o in orders), default=0),
            "acc_held_orders": sum(o.arrival > o.accepted for o in orders)}


row = ex.run_one(cfg, policy, seed, OUT)
dec = captured["d"]
replans = [d for d in dec if d["type"] == "REPLAN"]
row |= {"arm": arm, "replans": len(replans),
        "triggers": dict(collections.Counter(t for d in replans for t in d["triggers"]))}
row |= by_acceptance(captured["inst"], captured["schedule"], captured.get("promises", {}), days.warmup, days.measure)
(OUT / f"{tag}-promises.json").write_text(json.dumps(captured.get("promises", {})))
(OUT / f"{tag}-decisions.jsonl").write_text("\n".join(json.dumps(d, default=str) for d in dec) + "\n")
(OUT / f"{tag}-row.json").write_text(json.dumps(row, default=str, indent=1))
print(json.dumps({k: row[k] for k in row if k.startswith(("acc_", "measured_", "mean_pool", "max_pool"))
                  or k in ("wall_time", "replans", "overtime", "commit")}))
