"""Capture realistic planner calls (instance, snapshot, hint, promises) from a rolling main2-daily-load95 run.

Policy `cpsat`, but every call is planned by the rule (SPT + ECT, or EDD + ECT with argument 4 "edd"): that is the regime of the fallbacks on the cluster
(the hint is then the repaired rule plan), and it takes minutes instead of hours. The calls are pickled into a
temporary folder (argument 2), only the measured rows stay in this folder. Not reproducible: the start plan is
CP-SAT with 8 threads (protocol (229)), so a new capture gives other calls than the rows here.
Usage: python capture.py SEED TMPDIR LAST_DAY [edd]
"""
import pickle
import sys
import time
from pathlib import Path

from simulation import experiment
from simulation.planners.dispatching import dispatch_plan, ect, edd, spt

seed, tmp, last_day = int(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3])
tmp.mkdir(parents=True, exist_ok=True)
config = experiment.load(["main2-daily-load95"])[0]
promises: dict[str, int] = {}
rule = edd if sys.argv[4:] == ["edd"] else spt
n = 0
t0 = time.perf_counter()


def capturing(real=experiment.stable_planner):
    def make(inner, p):
        global promises
        promises = p
        return real(inner, p)
    return make


def rule_planner(*_, **__):
    def planner(ci, snapshot, current):
        global n
        if snapshot.t // 1440 > last_day:
            raise SystemExit(f"day {last_day} done, {n} calls")
        n += 1
        free = ci.n_ops - len(snapshot.frozen)
        kind = "arrival" if "arrival" in snapshot.triggers else "trigger"
        with open(tmp / f"{seed}-{snapshot.t:06d}-{kind}.pkl", "wb") as f:
            pickle.dump((ci, snapshot, list(current), dict(promises)), f)
        print(seed, snapshot.t, snapshot.t // 1440, kind, "ops", ci.n_ops, "free", free, round(time.perf_counter() - t0),
              flush=True)
        return dispatch_plan(ci, rule, ect, snapshot)
    return planner


experiment.stable_planner = capturing()
experiment.cpsat_planner = rule_planner
experiment.run_one(config.model_copy(update={"call_time_limit": 30.0}), "cpsat", seed, tmp / "out")
