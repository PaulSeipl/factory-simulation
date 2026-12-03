"""How often does the bug fire? Runs one seed of a configuration and counts the solves, the levels minimized as a
plain int (a level without variables: the case that triggers the bug) and the reads of solver.value past the end of
the solution (the random hint values; 0 on the fixed code).

Usage: python results/hint-bug/probe.py <config name or experiments/*.json> <seed> [policy] [max solves]
(PYTHONPATH on the buggy code to see the reads; the run stops after `max solves` solves if given)."""

import sys
from collections import Counter
from pathlib import Path

from ortools.sat.python import cp_model

sys.path.insert(0, str(Path(__file__).parent))
count = Counter()
value, solve, minimize = cp_model.CpSolver.value, cp_model.CpSolver.solve, cp_model.CpModel.minimize
limit = int(sys.argv[4]) if len(sys.argv) > 4 else None


class Enough(Exception):
    pass


def checked(self, x):
    if isinstance(i := getattr(x, "index", None), int) and i >= len(self.response_proto.solution):
        count["random hint values"] += 1
    return value(self, x)


def counted(self, model, *a, **k):
    if limit is not None and count["solves"] >= limit:
        raise Enough
    count["solves"] += 1
    return solve(self, model, *a, **k)


def minimized(self, expr):
    count["levels minimized"] += 1
    count["constant levels"] += isinstance(expr, int)
    return minimize(self, expr)


cp_model.CpSolver.value, cp_model.CpSolver.solve, cp_model.CpModel.minimize = checked, counted, minimized

from measure import CONFIGS, ROOT  # noqa: E402

from simulation.experiment import ExperimentConfig, run_one  # noqa: E402
from simulation.io.json_loader import read_model  # noqa: E402

name, seed = sys.argv[1], int(sys.argv[2])
config = CONFIGS[name]() if name in CONFIGS else read_model(ROOT / name, ExperimentConfig)
policy = sys.argv[3] if len(sys.argv) > 3 else "cpsat"
# whether a level is a plain int does not depend on how well the levels are solved: a small work limit for speed
config = config.model_copy(update={"deterministic_time": 0.5, "hindsight_deterministic_time": 0.5, "workers": 1})
out = Path(__file__).parent / "runs" / "probe"
out.mkdir(parents=True, exist_ok=True)
try:
    run_one(config, policy, seed, out)
except Enough:
    pass
print(name, seed, policy, dict(count))
