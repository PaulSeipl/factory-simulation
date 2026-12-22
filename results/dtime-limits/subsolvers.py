"""Which subsolvers CP-SAT runs per worker setting: one level-1 solve of a captured call with the search log, the
lines naming the subsolvers kept. Usage: python subsolvers.py OUT.txt CALL.pkl WORKERS[,il] ..."""
import pickle
import sys

from simulation.objectives import buffer_first
from simulation.planners import cpsat

out, path = sys.argv[1], sys.argv[2]
with open(path, "rb") as f:
    ci, snapshot, hint, promises = pickle.load(f)
objective = buffer_first(480, promises=promises)
real = cpsat._new_solver
with open(out, "w", encoding="utf-8") as log:
    for setting in sys.argv[3:]:
        workers, il = int(setting.split(",")[0]), setting.endswith(",il")
        lines: list[str] = []

        def new_solver(*args, il=il, lines=lines):
            solver = real(*args)
            solver.parameters.log_search_progress, solver.parameters.log_to_stdout = True, False
            solver.parameters.interleave_search = il
            solver.log_callback = lambda text: lines.extend(text.splitlines())
            return solver

        cpsat._new_solver = new_solver
        try:  # a single level, short: only the subsolver lines matter
            cpsat.solve(ci, objective.levels[0], 600.0, workers, 101, snapshot=snapshot, deterministic_time=0.3)
        finally:
            cpsat._new_solver = real
        log.write(f"== workers {workers} interleave {il}\n")
        log.writelines(l + "\n" for l in lines if "subsolver" in l.lower() or l.startswith("Starting search")
                       or "deterministic search" in l.lower() or "interleave" in l.lower())
