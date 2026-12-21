"""The arrival calls of main2-daily-undisturbed, policy `cpsat`, planned by the planner as built; the calls are pickled
for planner-check.py (old against new). Usage: python capture-undisturbed.py SEED TMPDIR"""
import pickle
import sys
from pathlib import Path

from simulation import experiment

seed, tmp = int(sys.argv[1]), Path(sys.argv[2])
tmp.mkdir(parents=True, exist_ok=True)
config = experiment.load(["main2-daily-undisturbed"])[0]
promises = {}
real_stable, real_planner = experiment.stable_planner, experiment.cpsat_planner


def stable(inner, p):
    global promises
    promises = p
    return real_stable(inner, p)


def capturing(*args, **kwargs):
    inner = real_planner(*args, **kwargs)

    def planner(ci, snapshot, current):
        with open(tmp / f"{seed}-{snapshot.t:06d}-arrival.pkl", "wb") as f:
            pickle.dump((ci, snapshot, list(current), dict(promises)), f)
        plan = inner(ci, snapshot, current)
        planner.last = inner.last
        print(seed, snapshot.t, ci.n_ops, inner.last, flush=True)
        return plan
    return planner


experiment.stable_planner, experiment.cpsat_planner = stable, capturing
print(experiment.run_one(config, "cpsat", seed, tmp / "out"))
