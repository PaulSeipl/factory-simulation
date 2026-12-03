"""Decision runs of the release norm (math/33 (N5), protocol (151)): norm 3 d + reserve against bind all, 5 seeds.

    uv run python results/norm-crit/run.py <policy> <norm3|none> [<measure> <runout> [<seed>]]

Copy of results/norm-sw/run.py (user 2026-12-01: its own folder for the Slurm runs, see slurm.sh); arms limited to the
two of the criterion, the code otherwise the same.

Defaults: 5 measured + 2 run-out days, seed 3, `experiments/sw-daily-load95.json`. Writes, with the tag
"<arm>-<policy>-<seed>": the replans and the nesting decisions as they happen (JSONL), then the realized schedule, the
instance as nesting bound it, the promises, the decisions and the row with the metrics measured by acceptance day.
Copied from results/smoke-141/run.py (patches `execute`, `_reschedule`, `stable_planner`, `Nesting.bind`); changes
no source file.
"""
import collections
import json
import os
import sys
from pathlib import Path

import simulation.control.rescheduling as rs
import simulation.experiment as ex
from simulation.arrival_generator import ReleaseNorm
from simulation.calendar import days_late, next_cutoff
from simulation.control.nesting import Nesting, average_daily_capacity, default_order_load
from simulation.control.stability import order_ends
from simulation.io.json_loader import read_model
from simulation.model.compiled import compile_instance
from simulation.model.schedule import Schedule

OUT = Path(__file__).parent
policy, arm = sys.argv[1], sys.argv[2]
measure, runout = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (5, 2)
seed = int(sys.argv[5]) if len(sys.argv) > 5 else 3
assert arm in ("norm3", "none"), arm  # the two arms of the criterion (protocol (151))
SUFFIX = os.environ.get("RUN_SUFFIX", "")  # "-solo": the same run alone on a node (slurm.sh), own files
tag = f"{arm}-{policy}-{seed}{SUFFIX}"
MILLS = ("mill1", "mill2")
NIGHT_RUN = (160 + 200) // 2  # typical overnight run (118): mean of the longest rework and blank-milling run of a day
WINDOW = 3 if arm == "norm3" else 2  # n^win: 2 (user 2026-11-30), 3 added after the smoke test (user 2026-12-01)
DEFAULT = 5  # telescopes of a default order in the schöne Welt

cfg = read_model(Path("experiments/sw-daily-load95.json"), ex.ExperimentConfig)
days = cfg.days.model_copy(update={"measure": measure, "runout": runout})
cfg = cfg.model_copy(update={"days": days, "name": f"{cfg.name}-{arm}{SUFFIX}"})  # own plan folder per arm
if arm.startswith("norm"):
    base = cfg.arrivals.base
    load = default_order_load(base, MILLS, DEFAULT)[0]
    norm = ReleaseNorm(machines=MILLS, capacity_per_day=average_daily_capacity(base.calendar, NIGHT_RUN, machines=2,
                                                                               overtime=False),
                       window_days=WINDOW, default_load=load,
                       forecast=dict.fromkeys(cfg.arrivals.nesting_days, float(days.orders)))
    # quota_size is the telescopes per default order in the budget (Nesting.budget), so it must match default_load
    cfg = cfg.model_copy(update={"arrivals": cfg.arrivals.model_copy(update={"norm": norm, "quota_size": DEFAULT})})
    print(json.dumps({"norm": norm.model_dump()}))

if arm == "flow":  # bind all; every CP-SAT call lex(sum C_k, overtime), triggered calls too (user 2026-12-01)
    import simulation.objectives as ob
    FLOW = ob.lexicographic(ob.TOTAL_COMPLETION, ob.OVERTIME)
    # run_one builds the phantom objective, the plain objective and the short objective of triggered calls from these
    ex.phantom_objective = lambda *a, **k: FLOW
    ex.lexicographic = lambda *a, **k: FLOW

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


def budget(self, t, after, plan, snap):
    self._last_budget = _budget(self, t, after, plan, snap)
    return self._last_budget


def bind(self, t, plan, snap):
    pool = [o.id for o in self.waiting if o.accepted <= t]
    self._last_budget = None
    before = set(self.arrival)
    grown = _bind(self, t, plan, snap)
    bound = sorted(set(self.arrival) - before)
    nest_log.write(json.dumps({"t": t, "pool": len(pool), "bound": len(bound),
                               "held": len(pool) - len(bound), "budget": self._last_budget,
                               "bound_telescopes": sum(self.size[o] for o in bound)}) + "\n")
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
(tmp := OUT / f"{tag}-row.json.tmp").write_text(json.dumps(row, default=str, indent=1))
tmp.replace(OUT / f"{tag}-row.json")  # atomic: slurm.sh skips a run by its row file, a cut-off write must not count
print(json.dumps({k: row[k] for k in row if k.startswith(("acc_", "measured_", "mean_pool", "max_pool"))
                  or k in ("wall_time", "replans", "overtime", "commit")}))
