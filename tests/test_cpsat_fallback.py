"""CP-SAT without a solution in time returns the rule plan on every instance (math/12 section 6, R1)."""

from pathlib import Path

from simulation.check.feasibility import check_schedule
from simulation.io.json_loader import read_model
from simulation.model.compiled import compile_instance
from simulation.model.instance import Instance
from simulation.planners.cpsat import cpsat_planner
from simulation.sim.snapshot import Snapshot


def test_without_solution_a_calendar_free_instance_gets_the_rule_plan():
    """No calendar, no workers, empty current plan (all orders arrived since): not the current plan, a full plan."""
    ci = compile_instance(read_model(Path(__file__).parents[1] / "data/instances/toy-3x3.json", Instance))
    assert ci.calendar is None
    planner = cpsat_planner(workers=1, deterministic_time=1e-6, time_limit=60)
    plan = planner(ci, Snapshot(instance=ci.name, t=0, frozen=()), [])
    assert planner.last["status"] == "KEPT"  # since 2026-12-20 the EDD start plan (math/12 §7d)
    assert len(plan.assignments) == ci.n_ops
    assert check_schedule(ci, plan.assignments, breaks=plan.breaks) == []
