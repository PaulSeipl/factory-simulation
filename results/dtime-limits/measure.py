"""Wall clock against deterministic time (dtime) in the planner "CP-SAT with EDD start" on captured calls.

Every solver the planner makes logs to a callback; per solve the log gives the wall time and dtime of presolve (sum of
the per-step columns "Ns Nd" up to the "Presolved" line, Probe separately) and of the whole solve (response summary
"walltime" / "deterministic_time"); search = whole - presolve. Probing is off in the level solves, as on branch
claude/cpsat-keep-hint-9f0fe8 (uncommitted there 2026-12-21: `solver.parameters.cp_model_probing_level = 0` before
`_solve_levels`); the hint completions keep it.

Modes
  wall:T            today's limits: call budget of T s wall over the levels (call_budget=True), dtime 300 per level
  dtime:D           a call budget of D dtime: level i gets (D - dtime spent) / (n - i), the hint completions D / n;
                    wall net 600 s per solve (KEEP_TIME stays 60 s). A prototype in this script only (not in src/)
options (after the mode, comma separated): w=<workers>, il (interleave_search), probe (probing on in the levels)

One row per solve (solves.csv) and one per call (calls.csv), appended as soon as a call is done.
Usage: python measure.py OUTDIR MODE[;MODE...] REPEATS CALL.pkl [CALL.pkl ...]
  e.g. "wall:30,w=8;dtime:20,w=1;dtime:20,w=8,il"
"""
import csv
import hashlib
import inspect
import pickle
import sys
import textwrap
import time
from pathlib import Path

import psutil

from simulation.check.feasibility import check_schedule
from simulation.objectives import buffer_first
from simulation.planners import cpsat

out, modes, repeats = Path(sys.argv[1]), sys.argv[2].split(";"), int(sys.argv[3])
out.mkdir(parents=True, exist_ok=True)

# --- dtime call budget: _solve_levels with the wall budget replaced by a dtime budget (source edit, checked) ---------
src = textwrap.dedent(inspect.getsource(cpsat._solve_levels))
edits = [
    ("        if budget is not None:\n            solver.parameters.max_time_in_seconds = max(0.0, budget - spent) / (len(levels) - i)",
     "        if DBUDGET[0] is not None:\n            solver.parameters.max_deterministic_time = max(0.0, DBUDGET[0] - spent) / (len(levels) - i)"),
    ("        run.wall += wall\n        spent += wall",
     "        run.wall += wall\n        spent += solver.response_proto.deterministic_time + RETRY_D[0]"),
    ("            run.wall += solver.wall_time\n            spent += solver.wall_time",
     "            run.wall += solver.wall_time\n            spent += solver.response_proto.deterministic_time"),
]
for old, new in edits:
    assert src.count(old) == 1, old
    src = src.replace(old, new)
# compiled in the module's own namespace, so that it calls the wrapped _solve_level, _complete_hint, ... below
DBUDGET, RETRY_D = [None], [0.0]
cpsat.DBUDGET, cpsat.RETRY_D = DBUDGET, RETRY_D
real_levels = cpsat._solve_levels
exec(compile(src, "dtime_solve_levels", "exec"), vars(cpsat))
dtime_solve_levels, cpsat._solve_levels = cpsat._solve_levels, real_levels

real = {name: getattr(cpsat, name) for name in ("_new_solver", "_solve_level", "_solve_levels", "_complete_hint",
                                                  "_keep_previous_level")}
solves: list[dict] = []
label = ["P"]  # P: completion of a partial current plan, C: hint completion, L: a level, K: keep a level


def on_log(text: str) -> None:  # a callback can carry several lines (the response summary comes as one block)
    for line in text.splitlines():
        on_line(line)


def on_line(line: str) -> None:
    s = solves[-1] if solves else None
    if line.startswith("Starting CP-SAT"):
        solves.append({"label": label[0], "pre_s": 0.0, "pre_d": 0.0, "probe_s": 0.0, "probe_d": 0.0,
                       "presolved": False, "first_s": None, "t0": time.perf_counter()})
    elif s is None:
        return
    elif line.startswith("Presolved "):
        s["presolved"] = True
        s["pre_wall_marker"] = time.perf_counter() - s["t0"]
    elif not s["presolved"] and "s  " in line and "d  [" in line:  # "  2.21e+00s  6.40e-02d  [...::Probe] ..."
        parts = line.split()
        try:
            wall, dt = float(parts[0][:-1]), float(parts[1][:-1])
        except ValueError:
            return
        s["pre_s"] += wall
        s["pre_d"] += dt
        if "::Probe]" in line:
            s["probe_s"] += wall
            s["probe_d"] += dt
    elif line.startswith("#1 ") and s["first_s"] is None:
        s["first_s"] = time.perf_counter() - s["t0"]
    elif line.startswith("walltime:"):
        s["wall"] = float(line.split()[1])
    elif line.startswith("deterministic_time:"):
        s["dtime"] = float(line.split()[1])


def cpu_times() -> dict[int, float]:
    """User + system CPU seconds per process other than this one."""
    me, times = psutil.Process().pid, {}
    for p in psutil.process_iter():
        try:
            if p.pid != me:
                c = p.cpu_times()
                times[p.pid] = c.user + c.system
        except psutil.Error:
            pass
    return times


def parse(mode: str) -> dict:
    kind, *opts = mode.split(",")
    name, value = kind.split(":")
    o = {"kind": name, "value": float(value), "workers": 8, "il": False, "probe": False}
    for x in opts:
        if x.startswith("w="):
            o["workers"] = int(x[2:])
        elif x in ("il", "probe"):
            o[x] = True
        else:
            raise ValueError(x)
    return o


def run(path: Path, mode: str, rep: int) -> tuple[dict, list[dict]]:
    o = parse(mode)

    def new_solver(*args):
        solver = real["_new_solver"](*args)
        solver.parameters.log_search_progress = True
        solver.parameters.log_to_stdout = False
        solver.parameters.interleave_search = o["il"]
        solver.log_callback = on_log
        return solver

    def level(model, solver, retry_infeasible):
        label[0] = "L"
        RETRY_D[0] = 0.0
        status = solver.solve(model)
        wall = solver.wall_time
        if status == 3 and retry_infeasible:  # INFEASIBLE: as cpsat._solve_level, counting the first solve's dtime
            RETRY_D[0] = solver.response_proto.deterministic_time
            solver.parameters.cp_model_presolve = False
            status = solver.solve(model)
            wall += solver.wall_time
            solver.parameters.cp_model_presolve = True
        return status, wall

    def levels(model, solver, *args, **kwargs):
        if not o["probe"]:
            solver.parameters.cp_model_probing_level = 0
        return (dtime_solve_levels if o["kind"] == "dtime" else real["_solve_levels"])(model, solver, *args, **kwargs)

    def complete(model, completion):
        label[0] = "C"
        return real["_complete_hint"](model, completion)

    def keep(model, solver):
        label[0] = "K"
        return real["_keep_previous_level"](model, solver)

    with open(path, "rb") as f:
        ci, snapshot, hint, promises = pickle.load(f)
    objective = buffer_first(480, promises=promises)
    n = len(objective.levels)
    if o["kind"] == "wall":
        planner = cpsat.cpsat_planner(o["value"], o["workers"], 101, objective=objective, deterministic_time=300.0,
                                      call_budget=True)
        DBUDGET[0] = None
    else:  # wall net 600 s per solve; the completions get D / n dtime; the levels the budget D
        planner = cpsat.cpsat_planner(600.0, o["workers"], 101, objective=objective,
                                      deterministic_time=o["value"] / n, call_budget=False)
        DBUDGET[0] = o["value"]
    solves.clear()
    label[0] = "P"
    cpsat._new_solver, cpsat._solve_level, cpsat._solve_levels = new_solver, level, levels
    cpsat._complete_hint, cpsat._keep_previous_level = complete, keep
    psutil.cpu_percent(None)
    others0 = cpu_times()
    own0 = sum(psutil.Process().cpu_times()[:2])
    try:
        t = time.perf_counter()
        plan = planner(ci, snapshot, hint)
        seconds = time.perf_counter() - t
    finally:
        for k, v in real.items():
            setattr(cpsat, k, v)
    cpu = psutil.cpu_percent(None)
    own = sum(psutil.Process().cpu_times()[:2]) - own0  # CPU seconds of this process (all its threads)
    others1 = cpu_times()  # CPU seconds of other processes during the call (those alive at both ends)
    busy = sum(others1[pid] - c for pid, c in others0.items() if pid in others1)
    last = planner.last
    digest = hashlib.sha1(repr(sorted((a.order_id, a.op_id, a.machine, a.start, a.end, a.workers, a.batch)
                                      for a in plan.assignments)).encode()).hexdigest()[:12]
    lv = [s for s in solves if s["label"] == "L"]
    row = {"call": path.stem, "ops": ci.n_ops, "free": ci.n_ops - len(snapshot.frozen), "mode": mode, "rep": rep,
           "status": last["status"], "improved": last["improved"], "start": last["start"],
           "start_levels": last["start_levels"], "levels": last["levels"],
           "level_statuses": " ".join(last["level_statuses"]), "plan": digest, "s": round(seconds, 1),
           "dtime": round(sum(s.get("dtime", 0.0) for s in solves), 3),
           "level_dtime": " ".join(f"{s.get('dtime', 0):.2f}" for s in lv),
           "level_s": " ".join(f"{s.get('wall', 0):.1f}" for s in lv),
           "cpu_pct": cpu, "others_cpu_s": round(busy, 1), "own_cpu_s": round(own, 1),
           "violations": len(check_schedule(ci, plan.assignments, snapshot, plan.breaks))}
    rows = [{"call": path.stem, "ops": ci.n_ops, "mode": mode, "rep": rep, "k": k, "label": s["label"],
             "wall": s.get("wall"), "dtime": s.get("dtime"), "pre_s": round(s["pre_s"], 3),
             "pre_d": round(s["pre_d"], 4), "probe_s": round(s["probe_s"], 3), "probe_d": round(s["probe_d"], 4),
             "pre_marker_s": round(s.get("pre_wall_marker", 0.0), 3),
             "first_s": None if s["first_s"] is None else round(s["first_s"], 2)} for k, s in enumerate(solves)]
    return row, rows


def append(file: Path, rows: list[dict]) -> None:
    new = not file.exists()
    with open(file, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, rows[0].keys())
        if new:
            w.writeheader()
        w.writerows(rows)


for path in map(Path, sys.argv[4:]):
    for mode in modes:
        for rep in range(repeats):
            row, rows = run(path, mode, rep)
            append(out / "calls.csv", [row])
            append(out / "solves.csv", rows)
            print(row, flush=True)
