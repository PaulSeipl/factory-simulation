"""Rolling CP-SAT or GA on the schöne Welt with and without phantom orders (math/33 (N6)), for notebook 10.

One episode: 4 orders of 5 telescopes every working day, bind all, no disturbances; a measurement window of
`measure` nesting days and a run-out of `runout` more with arrivals going on; metrics only for the orders nested in
the window. Results go to notebooks/results/10/<name>/ as they are computed (CLAUDE.md: never lose computation time):
calls.jsonl one line per planner call (appended at once), phantoms.jsonl the phantom part of every plan, and at the
end history.jsonl (the plan the factory got at every call, as change sets), orders.csv, schedule.json
and summary.json. An episode whose summary.json exists is not run again; a directory with another configuration
or without a summary (aborted) is never overwritten (move it away first). Run from the project root, e.g.

    uv run python notebooks/phantom_runs.py phantom 5 3 5 60

Modes: plain, phantom, phantom-loaded (CP-SAT, `sec` seconds per level, all threads); plain-ga, phantom-ga,
phantom-loaded-ga (the BRKGA of math/14 with the same objective, one core, LEVELS * `sec` seconds per call: the
bound of CP-SAT without its hint completion; user 2026-11-27). Suffix -stable (any mode): the stability rule of
math/05 §6 (user 2026-11-28): a frozen horizon of one working day (p-batches open) and promised shipping cutoffs as
an objective level below the real tardiness (`control.stability`); the GA then gets one level more of time.
"""

import csv
import json
import os
import sys
import time
from pathlib import Path

from simulation.arrival_generator import ArrivalParams, nesting_times
from simulation.calendar import days_late, next_cutoff
from simulation.carrier_generator import CarrierGeneratorParams
from simulation.check.feasibility import check_schedule
from simulation.control.nesting import Nesting
from simulation.control.phantoms import is_phantom, phantom_planner, phantom_symmetry
from simulation.control.stability import stable_planner
from simulation.control.rescheduling import ReschedulingPolicy, execute
from simulation.io.json_loader import read_model
from simulation.metrics import plan_metrics
from simulation.model.compiled import compile_instance
from simulation.model.schedule import Schedule
from simulation.objectives import (OVERTIME, TOTAL_TARDINESS, cutoff_slack, lexicographic, phantom_objective,
                                   promise_tardiness)
from simulation.planners.cpsat import cpsat_planner
from simulation.planners.dispatching import dispatch_plan, ect, spt
from simulation.planners.ga import GaParams, ga_planner
from simulation.sim.scenario import sample_scenario

ROOT = Path(__file__).parents[1]
RESULTS = ROOT / "notebooks/results/10"
BASE = ROOT / "data/generator/fidentis-schoene-welt.json"
FORECAST = dict.fromkeys(range(5), (5, 5, 5, 5))  # exact in the schöne Welt: perfect foresight
MODES = tuple(m + s for m in ("plain", "phantom", "phantom-loaded", "plain-ga", "phantom-ga", "phantom-loaded-ga")
              for s in ("", "-stable"))
LEVELS = 4  # levels of the phantom objective (5 with promises); the GA gets as many times `sec` per call


def config(mode: str, measure: int, runout: int, sec: float, buffer: int) -> dict:
    return {"mode": mode, "measure": measure, "runout": runout, "sec": sec, "buffer": buffer, "seed": 1,
            "phantom_days": 4, "window": 5, "workers": os.cpu_count()}


def name(cfg: dict) -> str:
    return f"{cfg['mode']}-m{cfg['measure']}-r{cfg['runout']}-s{cfg['sec']:g}-b{cfg['buffer']}"


def final_instance(cfg: dict):
    """The instance of all orders of an episode, rebuilt from its seed: nesting binds every accepted order here
    (no budget), so the plans do not matter for which orders are bound when."""
    days = cfg["measure"] + cfg["runout"]
    nesting = Nesting(ArrivalParams(seed=cfg["seed"], base=read_model(BASE, CarrierGeneratorParams), rates={},
                                    window_days=7 * (days // 5 + 2), due_working_days=5, backlog=4,
                                    days=((5,) * 4,) * days))
    while not nesting.done:
        nesting.bind(nesting.next, [], None)
    return nesting.instance()


def episode(cfg: dict) -> Path:
    """Runs the episode unless stored; returns its directory."""
    out = RESULTS / name(cfg)
    if cfg["mode"] not in MODES:
        raise ValueError(f"mode must be one of {MODES}")
    if (out / "summary.json").exists() and json.loads((out / "summary.json").read_text("utf-8"))["config"] == cfg:
        return out
    if out.exists() and any(out.iterdir()):  # never lose computation time (CLAUDE.md)
        raise FileExistsError(f"{out} holds another or an aborted run: move it away first")
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    base = read_model(BASE, CarrierGeneratorParams)
    days = cfg["measure"] + cfg["runout"]
    p = ArrivalParams(seed=cfg["seed"], base=base, rates={}, window_days=7 * (days // 5 + 2), due_working_days=5,
                      backlog=4, days=((5,) * 4,) * days)
    nesting = Nesting(p)
    stable = cfg["mode"].endswith("-stable")
    mode = cfg["mode"].removesuffix("-stable")
    mode, ga = mode.removesuffix("-ga"), mode.endswith("-ga")
    promises: dict[str, int] = {}
    promise = (promise_tardiness(promises),) if stable else ()
    objective = (phantom_objective(cfg["buffer"], is_phantom, promises if stable else None) if mode != "plain"
                 else lexicographic(TOTAL_TARDINESS, *promise, OVERTIME, cutoff_slack(cfg["buffer"])))
    if ga:
        planner = ga_planner(objective, GaParams(time_limit=(LEVELS + stable) * cfg["sec"], seed=cfg["seed"]))
    else:
        planner = cpsat_planner(time_limit=cfg["sec"], workers=cfg["workers"], objective=objective,
                                symmetry=phantom_symmetry if mode != "plain" else None)
    if mode != "plain":  # phantom-loaded: truncation from the loaded rule plan
        planner = phantom_planner(planner, nesting, FORECAST, days=cfg["phantom_days"], window=cfg["window"],
                                  truncation="loaded" if mode == "phantom-loaded" else "empty")
    if stable:  # outermost: promises from the plan with the phantoms, the horizon on the real plan
        planner = stable_planner(planner, promises)

    def logged(ci, snap, cur):
        t = time.time()
        plan = planner(ci, snap, cur)
        last = getattr(planner, "last", None) or {}
        phantoms = getattr(planner, "phantoms", [])
        row = {"t": snap.t, "seconds": round(time.time() - t, 1), "status": last.get("status"),
               "levels": last.get("levels"), "hint": last.get("hint_completion"), "orders": len(ci.order_ids),
               "phantom_ops": len(phantoms), "generations": last.get("generations"), "value": last.get("value"),
               "frozen": getattr(planner, "frozen", None), "broken": getattr(planner, "broken", None)}
        with open(out / "calls.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")
        with open(out / "phantoms.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps({"t": snap.t, "ops": [[a.order_id, a.op_id, a.machine, a.start, a.end]
                                                      for a in phantoms]}) + "\n")
        print("call", row, flush=True)  # noqa: T201
        return plan

    first = nesting.instance()
    ci0 = compile_instance(first)
    start = dispatch_plan(ci0, spt, ect)
    zero = lambda inst: sample_scenario(inst, sigma=0.0, seed=0)  # noqa: E731
    res = execute(ci0, start.assignments, zero(first), ReschedulingPolicy(planner=logged), start.breaks,
                  nesting=nesting, scenario_for=zero, keep_history=True)
    with open(out / "history.jsonl", "w", encoding="utf-8") as f:  # the plan at every call (viz.assignments_at)
        f.writelines(json.dumps(r) + "\n" for r in res.history)
    final = nesting.instance()
    ci, cal = compile_instance(final), base.calendar
    violations = check_schedule(ci, res.schedule, breaks=res.breaks)
    (out / "schedule.json").write_text(Schedule(assignments=tuple(res.schedule), breaks=res.breaks)
                                       .model_dump_json() + "\n", encoding="utf-8")
    last_measured = nesting_times(p, 10**7)[cfg["measure"] - 1]
    done: dict[str, int] = {}
    for a in res.schedule:
        for k in ci.op_orders[ci.op_index[a.order_id, a.op_id]]:
            done[ci.order_ids[k]] = max(done.get(ci.order_ids[k], 0), a.end)
    with open(out / "orders.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["order", "nested", "due", "end", "measured", "days_late", "margin", "promise"])
        for o in final.orders:
            end = done[o.id]
            w.writerow([o.id, o.arrival, o.due_date, end, int(o.arrival <= last_measured),
                        days_late(cal, o.due_date, end), max(o.due_date, next_cutoff(cal, end)) - end,
                        promises.get(o.id, "")])
    mills = {i for i, m in enumerate(ci.machine_ids) if m.startswith("mill")}
    nested = {o.id: o.arrival for o in final.orders}
    for c in final.carriers:
        nested[c.id] = nested[c.parts[0][0]]
    for r in final.runs:
        nested[r.id] = nested[r.carriers[0]]
    wip = [(t, sum(a.end - max(a.start, t) for a in res.schedule if ci.machine_index.get(a.machine) in mills
                   and a.end > t and nested[a.order_id] < t)) for t in nesting_times(p, max(done.values()))]
    summary = {"config": cfg, "seconds": round(time.time() - t0), "violations": len(violations),
               "metrics": plan_metrics(ci, res.schedule), "mill_wip": wip}
    (out / "summary.json").write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")
    return out


if __name__ == "__main__":
    mode, measure, runout, sec, buffer = sys.argv[1:6]
    print(episode(config(  # noqa: T201
        mode, int(measure), int(runout), float(sec), int(buffer))))
