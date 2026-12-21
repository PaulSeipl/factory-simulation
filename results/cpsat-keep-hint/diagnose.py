"""Where does level 1 spend its time, and is the complete hint accepted? CP-SAT search log of the completion and of
level 1 (time limit TL instead of the level's share) on captured calls (capture.py).
Usage: python diagnose.py CSV LOGDIR TL CALL.pkl [CALL.pkl ...]
"""
import csv
import pickle
import re
import sys
import time
from pathlib import Path

from simulation.objectives import buffer_first
from simulation.planners import cpsat

out, logdir, tl = Path(sys.argv[1]), Path(sys.argv[2]), float(sys.argv[3])
logdir.mkdir(parents=True, exist_ok=True)
real_complete, real_level = cpsat._complete_hint, cpsat._solve_level


class Done(Exception):
    pass


def logged(solver, lines):
    solver.parameters.log_search_progress = True
    solver.parameters.log_to_stdout = False
    solver.log_callback = lines.append


for path in map(Path, sys.argv[4:]):
    with open(path, "rb") as f:
        ci, snapshot, hint, promises = pickle.load(f)
    row = {"call": path.stem, "ops": ci.n_ops, "free": ci.n_ops - (len(snapshot.frozen) if snapshot else 0)}
    t0 = time.perf_counter()

    def complete(model, completion):
        row["build_s"] = round(time.perf_counter() - t0, 1)
        row["vars"], row["constraints"] = len(model.proto.variables), len(model.proto.constraints)
        row["hinted_vars"] = len(model.proto.solution_hint.vars)
        t = time.perf_counter()
        completion.parameters.max_time_in_seconds = 60
        row["completion"] = real_complete(model, completion)
        row["completion_s"] = round(time.perf_counter() - t, 1)
        row["completion_value"] = completion.objective_value if row["completion"] in ("OPTIMAL", "FEASIBLE") else None
        return row["completion"]

    def level(model, solver, retry_infeasible):
        lines = []
        logged(solver, lines)
        solver.parameters.max_time_in_seconds = tl
        t = time.perf_counter()
        status, _ = real_level(model, solver, retry_infeasible)
        text = "\n".join(lines)
        (logdir / f"{path.stem}.log").write_text(text, encoding="utf-8")
        row["level1"], row["level1_s"] = solver.status_name(status), round(time.perf_counter() - t, 1)
        find = lambda p: (m.group(1) if (m := re.search(p, text)) else "")  # noqa: E731
        row["search_starts_s"] = find(r"Starting search at ([\d.]+)s")
        row["first_solution_s"] = find(r"(?m)^#1\s+([\d.]+)s")
        row["first_solution_by"] = find(r"(?m)^#1\s+[\d.]+s\s+(.*)$").strip()[:90]
        row["hint_lines"] = " | ".join(line.strip() for line in text.splitlines() if "hint" in line.lower())[:400]
        raise Done

    cpsat._complete_hint, cpsat._solve_level = complete, level
    try:
        cpsat.solve(ci, buffer_first(480, promises=promises), tl, 8, 101, hint=hint, snapshot=snapshot,
                    deterministic_time=300.0, call_budget=True)
    except Done:
        pass
    new = not out.exists()
    with open(out, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, row.keys())
        if new:
            w.writeheader()
        w.writerow(row)
    print(row, flush=True)
