"""Wall clock per GA generation on captured calls (the GA as in experiment.py: buffer_first, patience 20, seed 101),
with a generation limit and no time limit, so that the run is decided by generations and patience alone. Twice per
setting: the same plan both times means the GA is reproducible at that setting.
One row per run (ga.csv), appended as soon as it is done.
Usage: python ga.py OUTDIR GENERATIONS WORKERS[,WORKERS] REPEATS CALL.pkl [CALL.pkl ...]
"""
import csv
import hashlib
import pickle
import sys
import time
from pathlib import Path

from simulation.check.feasibility import check_schedule
from simulation.objectives import buffer_first
from simulation.planners.ga import GaParams, ga_planner

out, generations = Path(sys.argv[1]), int(sys.argv[2])
workers, repeats = [int(w) for w in sys.argv[3].split(",")], int(sys.argv[4])
out.mkdir(parents=True, exist_ok=True)
for path in map(Path, sys.argv[5:]):
    with open(path, "rb") as f:
        ci, snapshot, hint, promises = pickle.load(f)
    objective = buffer_first(480, promises=promises)
    for w in workers:
        for rep in range(repeats):
            planner = ga_planner(objective, GaParams(generations=generations, time_limit=None, seed=101, patience=20,
                                                     workers=w))
            t = time.perf_counter()
            plan = planner(ci, snapshot, hint)
            seconds = time.perf_counter() - t
            last = planner.last
            digest = hashlib.sha1(repr(sorted((a.order_id, a.op_id, a.machine, a.start, a.end, a.workers, a.batch)
                                              for a in plan.assignments)).encode()).hexdigest()[:12]
            levels = [f.evaluate(ci, plan.assignments, plan.breaks) for f in objective.levels]
            row = {"call": path.stem, "ops": ci.n_ops, "free": ci.n_ops - len(snapshot.frozen), "workers": w,
                   "rep": rep, "generation_limit": generations, "generations": last["generations"],
                   "evaluations": last["evaluations"], "s": round(seconds, 1),
                   "s_per_generation": round(seconds / max(1, last["generations"]), 2), "levels": levels,
                   "plan": digest, "violations": len(check_schedule(ci, plan.assignments, snapshot, plan.breaks))}
            new = not (out / "ga.csv").exists()
            with open(out / "ga.csv", "a", newline="", encoding="utf-8") as f:
                wr = csv.DictWriter(f, row.keys())
                if new:
                    wr.writeheader()
                wr.writerow(row)
            print(row, flush=True)
