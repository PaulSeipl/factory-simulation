"""Do phantoms in the EDD + ECT plan push the real orders back? A rolling main2-daily-load95 run, policy
`cpsat-phantoms`, every call planned by EDD: tardy days and (O11) levels of the real orders in the EDD plan with the
phantoms against the EDD plan of the real orders alone. Usage: python phantom-edd.py SEED LAST_DAY CSV TMPDIR"""
import csv
import sys

from simulation import experiment
from simulation.control.phantoms import is_phantom
from simulation.model.schedule import Plan
from simulation.objectives import buffer_first
from simulation.planners.dispatching import dispatch_plan, dispatch_planner, ect, edd

seed, last_day, rows = int(sys.argv[1]), int(sys.argv[2]), []
real_phantom = experiment.phantom_planner


def comparing(inner, nesting, *args, **kwargs):
    planner = real_phantom(inner, nesting, *args, **kwargs)

    def compare(ci, snapshot, current):
        if snapshot.t // 1440 > last_day:
            raise SystemExit(f"day {last_day} done")
        with_phantoms = planner(ci, snapshot, current)
        alone = dispatch_plan(ci, edd, ect, snapshot)
        levels = [f.evaluate for f in buffer_first(480, is_phantom, {}).levels]
        a, b = ([f(ci, *p) for f in levels] for p in (with_phantoms, alone))
        rows.append({"t": snapshot.t, "ops": ci.n_ops, "phantom_ops": len(planner.phantoms),
                     "kind": "arrival" if "arrival" in snapshot.triggers else "trigger",
                     "tardy_with": a[0], "tardy_alone": b[0], "better": (a > b) - (a < b)})
        with open(sys.argv[3], "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, rows[0].keys())
            w.writeheader()
            w.writerows(rows)
        compare.phantoms = planner.phantoms
        return Plan(*with_phantoms)
    compare.phantoms = []
    return compare


experiment.phantom_planner = comparing
experiment.cpsat_planner = lambda *_, **__: dispatch_planner(edd, ect)
config = experiment.load(["main2-daily-load95"])[0]
experiment.run_one(config.model_copy(update={"call_time_limit": 30.0}), "cpsat-phantoms", seed, experiment.Path(
    sys.argv[4]))
