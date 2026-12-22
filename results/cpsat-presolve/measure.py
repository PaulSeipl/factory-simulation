"""Does CP-SAT presolve pay off in our planner calls? The planner as built ("CP-SAT with EDD start", the uncommitted
cpsat.py of this worktree) on captured calls, per presolve setting. The setting goes into every solver the planner
makes (hint completion, levels, keeping a level), by wrapping cpsat._new_solver; _solve_level is wrapped too, because
its INFEASIBLE retry switches presolve back on. The CP-SAT log (log_search_progress, to a callback, not stdout) gives
per solve the wall time until presolve ended ("Presolved ..." line) and until the first solution ("#1" line).

One row per (call, variant), appended as soon as it is done.
Usage: python measure.py CSV VARIANT[,VARIANT] BUDGET CALL.pkl [CALL.pkl ...]
"""
import csv
import pickle
import sys
import time
from pathlib import Path

from simulation.check.feasibility import check_schedule
from simulation.objectives import buffer_first
from simulation.planners import cpsat

VARIANTS = {
    "base": {},
    "off": {"cp_model_presolve": False},
    # Probe runs once per presolve iteration; 2.2 s wall at 0.06 dtime on 1651 operations (logs-base-101-031755.log),
    # so the default dtime limits (1.0, 30) never bind: "limited" needs a dtime limit below 0.06
    "iter1": {"max_presolve_iterations": 1},
    "limited": {"max_presolve_iterations": 1, "probing_deterministic_time_limit": 0.01,
                "presolve_probing_deterministic_time_limit": 0.01},
    "noprobe": {"cp_model_probing_level": 0},
    # which of the two dtime limits caps CpModelPresolver::Probe (three presolve iterations as by default)
    "pdt": {"probing_deterministic_time_limit": 0.01},
    "ppdt": {"presolve_probing_deterministic_time_limit": 0.01},
    "base2": {},
    "noprobe2": {"cp_model_probing_level": 0},  # second runs, for the noise of a found solution
    "off2": {"cp_model_presolve": False},
    # noprobe only in the level solves; the hint completion (the one observed false INFEASIBLE, spurious.py) and the
    # completion of a partial current plan keep the default presolve
    "noprobe-levels": {"cp_model_probing_level": 0},  # a second run of base: 8 threads are not deterministic, so this shows the run-to-run noise
}

out, variants, budget = Path(sys.argv[1]), sys.argv[2].split(","), float(sys.argv[3])
real_new, real_level = cpsat._new_solver, cpsat._solve_level
real_complete, real_keep = cpsat._complete_hint, cpsat._keep_previous_level
solves: list[dict] = []  # one entry per solver.solve of the current call
label = ["P"]  # P: completion of a partial current plan (complete_only), C: hint completion, L: a level, K: keep


def on_log(line: str) -> None:
    now = time.perf_counter()
    if line.startswith("Starting CP-SAT"):
        solves.append({"label": label[0], "t0": now})
    elif solves and line.startswith("Presolved ") and "pre" not in solves[-1]:
        solves[-1]["pre"] = now - solves[-1]["t0"]
    elif solves and line.startswith("#1 ") and "first" not in solves[-1]:
        solves[-1]["first"] = now - solves[-1]["t0"]
    elif solves and "CpModelPresolver::Probe]" in line:  # "  2.21e+00s  6.40e-02d  [...::Probe] ..."
        wall, dtime = line.split()[:2]
        solves[-1]["probe"] = solves[-1].get("probe", 0.0) + float(wall[:-1])
        solves[-1]["probe_d"] = solves[-1].get("probe_d", 0.0) + float(dtime[:-1])
    elif solves and line.startswith("CpSolverResponse summary"):
        solves[-1]["end"] = now - solves[-1]["t0"]


def run(path: Path, variant: str) -> dict:
    setting = VARIANTS[variant]
    levels_only = variant.endswith("-levels")

    def apply(solver):
        for k, v in setting.items():
            setattr(solver.parameters, k, v)
        return solver

    def new_solver(*args):
        solver = real_new(*args) if levels_only else apply(real_new(*args))
        solver.parameters.log_search_progress = True
        solver.parameters.log_to_stdout = False
        solver.log_callback = on_log
        return solver

    def level(model, solver, retry_infeasible):
        label[0] = "L"
        apply(solver)
        result = real_level(model, solver, retry_infeasible)
        apply(solver)  # the retry resets cp_model_presolve to True
        return result

    def complete(model, completion):
        label[0] = "C"
        return real_complete(model, completion)

    def keep(model, solver):
        label[0] = "K"
        return real_keep(model, solver)

    with open(path, "rb") as f:
        ci, snapshot, hint, promises = pickle.load(f)
    objective = buffer_first(480, promises=promises)
    solves.clear()
    label[0] = "P"
    cpsat._new_solver, cpsat._solve_level = new_solver, level
    cpsat._complete_hint, cpsat._keep_previous_level = complete, keep
    try:
        planner = cpsat.cpsat_planner(budget, 8, 101, objective=objective, deterministic_time=300.0, call_budget=True)
        t = time.perf_counter()
        plan = planner(ci, snapshot, hint)
        seconds = round(time.perf_counter() - t, 1)
    finally:
        cpsat._new_solver, cpsat._solve_level = real_new, real_level
        cpsat._complete_hint, cpsat._keep_previous_level = real_complete, real_keep
    last = planner.last
    fmt = lambda x: "-" if x is None else f"{x:.1f}"  # noqa: E731
    levels = [s for s in solves if s["label"] == "L"]
    return {"call": path.stem, "ops": ci.n_ops, "free": ci.n_ops - len(snapshot.frozen), "budget": budget,
            "variant": variant, "status": last["status"], "improved": last["improved"], "start": last["start"],
            "start_levels": last["start_levels"], "levels": last["levels"],
            "level_statuses": " ".join(last["level_statuses"]),
            "alarm": last["status"] == "FALLBACK" or last["hint_completion"] not in ("OPTIMAL", "FEASIBLE", None)
                     or "INFEASIBLE" in last["level_statuses"] or "MODEL_INVALID" in last["level_statuses"], "hint_completion": last["hint_completion"],
            "s": seconds,
            "presolve_s_levels": " ".join(fmt(s.get("pre")) for s in levels),
            "probe_s_levels": " ".join(fmt(s.get("probe")) for s in levels),
            "probe_dtime_levels": " ".join(f"{s.get('probe_d', 0):.3f}" for s in levels),
            "first_s_levels": " ".join(fmt(s.get("first")) for s in levels),
            "wall_s_levels": " ".join(fmt(s.get("end")) for s in levels),
            "solves": " ".join(f"{s['label']}:{fmt(s.get('pre'))}/{fmt(s.get('first'))}/{fmt(s.get('end'))}"
                               for s in solves),
            "violations": len(check_schedule(ci, plan.assignments, snapshot, plan.breaks))}


for path in map(Path, sys.argv[4:]):
    for variant in variants:
        row = run(path, variant)
        new = not out.exists()
        with open(out, "a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, row.keys())
            if new:
                w.writeheader()
            w.writerow(row)
        print(row, flush=True)
