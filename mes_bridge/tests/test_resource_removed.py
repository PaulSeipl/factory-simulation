"""A worker or machine the plan uses leaves the problem (retired, switched off in the MES): the next step plans
without it instead of failing on the old plan (found on the dev stack 2026-12-09: KeyError in repair_plan)."""

import pytest
from test_variants import M2, W2, _assign, _factories, _key, _raw

from mes_bridge.factory import step
from simulation.control.rescheduling import ReschedulingPolicy
from simulation.planners.dispatching import dispatch_planner, spt


def _drop_worker(raw: dict) -> None:
    inst = raw["instance"]
    inst["workers"] = [w for w in inst["workers"] if w["id"] != W2]
    inst["assignments"].clear()


def _drop_machine(raw: dict) -> None:
    inst = raw["instance"]
    inst["machines"] = [m for m in inst["machines"] if m["id"] != M2]
    for o in inst["operations"]:
        o["machine_options"] = [m for m in o["machine_options"] if m != M2]
    inst["assignments"].clear()


@pytest.mark.parametrize(
    "task_type, worker, machine, drop",
    [("POLISH", W2, None, _drop_worker), ("AM_PREP", None, M2, _drop_machine)],
    ids=["worker pinned", "machine pinned"],
)
def test_a_resource_the_plan_uses_leaves_and_the_next_step_plans_without_it(task_type, worker, machine, drop):
    raw = _raw()
    _assign(raw, _key(raw, task_type), worker=worker, machine=machine)
    fake, bound, _ = _factories(raw)
    policy = ReschedulingPolicy(planner=dispatch_planner(spt))
    anchor = step(bound, policy, None, [])
    used = {w for a in bound.current_plan() for w in a.workers} | {a.machine for a in bound.current_plan()}
    assert (worker or machine) in used
    drop(raw)
    step(bound, policy, anchor, [])
    used = {w for a in bound.current_plan() for w in a.workers} | {a.machine for a in bound.current_plan()}
    assert (worker or machine) not in used
    assert len(fake.published) == 2


def test_a_worker_the_scheduler_chose_leaves_and_the_next_step_plans_without_them():
    raw = _raw()  # no assignment: nothing in the problem changes but the worker list
    _, bound, _ = _factories(raw)
    policy = ReschedulingPolicy(planner=dispatch_planner(spt))
    anchor = step(bound, policy, None, [])
    assert W2 in {w for a in bound.current_plan() for w in a.workers}
    _drop_worker(raw)
    step(bound, policy, anchor, [])
    assert W2 not in {w for a in bound.current_plan() for w in a.workers}


def test_the_deployed_planners_plan_without_a_worker_who_left(caplog):
    """GA for the first step, CP-SAT for the step after the change (the arrival profile), as scheduler.json. CP-SAT
    itself plans: the old plan it gets as a hint named the worker, and it fell back to a rule (dev stack 2026-12-09)."""
    from mes_bridge.config import SchedulerConfig

    config = SchedulerConfig.model_validate(
        {
            "solver": {"kind": "ga", "objective": "worker", "time_limit": 2},
            "arrival": {"kind": "cpsat", "objective": "worker", "time_limit": 5},
        }
    )
    raw = _raw()
    _, bound, _ = _factories(raw)
    policy, arrival = config.rescheduling_policy(), config.arrival_planner()
    anchor = step(bound, policy, None, [])
    assert W2 in {w for a in bound.current_plan() for w in a.workers}
    _drop_worker(raw)
    step(bound, policy, anchor, [], arrival)
    assert W2 not in {w for a in bound.current_plan() for w in a.workers}
    assert bound.rejected == []
    # CP-SAT finds this recording INFEASIBLE even from scratch and falls back to a rule; what matters is that it no
    # longer fails on the hint's worker lookup (`tuple.index(x): x not in tuple`)
    assert "not in tuple" not in caplog.text
