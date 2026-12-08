"""The MES as a `Factory` of the thesis planning tool and the controller step (task 2.2a), against a fake MES."""

import json
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from fake_mes import FakeMes

from mes_bridge.client import MesClient
from mes_bridge.factory import MesFactory, step
from mes_bridge.instance import epoch_of
from simulation.control.rescheduling import Factory, ReschedulingPolicy
from simulation.planners.dispatching import dispatch_planner, spt

DATA = Path(__file__).parent / "data"
POLICY = ReschedulingPolicy(planner=dispatch_planner(spt))


def _setup(name: str = "problem_printing.json"):
    raw = json.loads((DATA / name).read_text(encoding="utf-8"))
    fake = FakeMes(raw)
    client = MesClient(fake)
    client.login("scheduler", "pw")
    as_of = datetime.fromisoformat(raw["as_of"])
    factory = MesFactory(client, epoch=epoch_of(as_of, ZoneInfo("Europe/Berlin")), clock=lambda: as_of)
    return raw, fake, factory


def _print_key(raw) -> str:
    return next(t["key"] for t in raw["snapshot"]["tasks"] if t["key"].endswith(":AM_PREP"))


def test_the_mes_factory_is_a_factory():
    _, _, factory = _setup()
    assert isinstance(factory, Factory)


def test_the_first_step_plans_completely_and_publishes():
    _, fake, factory = _setup()
    decisions: list[dict] = []
    anchor = step(factory, POLICY, None, decisions)
    assert len(fake.published) == 1 and factory.rejected == []
    assert decisions[-1]["type"] == "REPLAN" and decisions[-1]["triggers"] == ["arrival"]
    key = lambda a: (a.order_id, a.op_id)  # noqa: E731
    assert sorted(anchor.plan, key=key) == sorted(factory.current_plan(), key=key)
    assert anchor.t == factory.snapshot().t


def test_nothing_changed_nothing_is_published():
    _, fake, factory = _setup()
    decisions: list[dict] = []
    anchor = step(factory, POLICY, None, decisions)
    again = step(factory, POLICY, anchor, decisions)
    assert len(fake.published) == 1 and again == anchor


def test_a_print_running_a_day_longer_is_repaired_and_the_shifted_plan_published():
    raw, fake, factory = _setup()
    decisions: list[dict] = []
    anchor = step(factory, POLICY, None, decisions)
    before = {s.key: s for s in fake.published[-1].steps}
    task = next(t for t in raw["snapshot"]["tasks"] if t["key"] == _print_key(raw))
    task["expected_end"] = (datetime.fromisoformat(task["expected_end"]) + timedelta(days=1)).isoformat()
    step(factory, POLICY, anchor, decisions)
    assert len(fake.published) == 2 and decisions[-1]["type"] == "REPAIR"
    after = {s.key: s for s in fake.published[-1].steps}
    key = _print_key(raw)
    assert after[key].end - before[key].end == timedelta(days=1)  # the frozen run ends at the new expectation
    removal = next(k for k in after if k.endswith(":PART_POWDER_REMOVAL"))
    assert after[removal].start >= after[key].end > before[removal].start  # the removal moved with it


def test_a_changed_set_of_operations_is_a_complete_rescheduling():
    raw, fake, factory = _setup()
    decisions: list[dict] = []
    anchor = step(factory, POLICY, None, decisions)
    # one plate's blasting is gone (e.g. a cancelled part): the instance changed
    gone = next(o for o in raw["instance"]["operations"] if o["key"].endswith(":2:SAND_BLASTING"))
    for o in raw["instance"]["operations"]:
        o["predecessors"] = [p for p in o["predecessors"] if p != gone["key"]]
        if o["key"].endswith(":2:MILL_PREP_SECONDARY"):
            o["predecessors"].append(gone["predecessors"][0])
    raw["instance"]["operations"].remove(gone)
    step(factory, POLICY, anchor, decisions)
    assert decisions[-1]["type"] == "REPLAN" and decisions[-1]["triggers"] == ["arrival"]
    assert len(fake.published) == 2 and gone["key"] not in {s.key for s in fake.published[-1].steps}


def test_a_changed_set_of_operations_plans_with_the_arrival_planner_a_repair_does_not():
    """Slice 8: arrivals (any change of the operation set) with `arrival`, every other step with the policy's."""
    raw, fake, factory = _setup()
    calls: list[str] = []
    rule = dispatch_planner(spt)

    def arrival(ci, snapshot, current):
        calls.append("arrival")
        return rule(ci, snapshot, current)

    def solver(ci, snapshot, current):
        calls.append("solver")
        return rule(ci, snapshot, current)

    # every step past the repair is a complete rescheduling (period 1 minute), so the policy's planner is called
    policy = ReschedulingPolicy(planner=solver, period=1)
    anchor = step(factory, policy, None, [], arrival)
    assert calls == ["arrival"]
    task = next(t for t in raw["snapshot"]["tasks"] if t["key"] == _print_key(raw))
    task["expected_end"] = (datetime.fromisoformat(task["expected_end"]) + timedelta(days=1)).isoformat()
    as_of = datetime.fromisoformat(raw["as_of"]) + timedelta(minutes=5)
    raw["as_of"] = as_of.isoformat()
    factory._clock = lambda: as_of
    step(factory, policy, anchor, [], arrival)
    assert calls == ["arrival", "solver"]


def test_a_plan_breaking_the_facts_is_not_published():
    raw, fake, factory = _setup()
    preps = [t for t in raw["snapshot"]["tasks"] if t["key"].endswith(":DATA_PREP_SEC_MILL")]
    preps[1]["started_at"], preps[1]["finished_at"] = preps[0]["started_at"], preps[0]["finished_at"]
    anchor = step(factory, POLICY, None, [])
    assert fake.published == [] and factory.rejected and factory.current_plan() == []
    assert anchor is not None


def test_nothing_arrived_is_nothing_to_plan():
    raw, fake, factory = _setup()
    raw["instance"]["operations"], raw["snapshot"]["tasks"] = [], []
    assert step(factory, POLICY, None, []) is None and fake.published == []


def test_a_longer_print_within_its_slack_moves_nothing_else():
    """A print running longer within its slack before the removal moves nothing else. It is republished once with its
    new end: since main's repair skip (`_unaffected`) the plan as executed keeps planned lengths, as in the DES."""
    raw, fake, factory = _setup()
    anchor = step(factory, POLICY, None, [])
    steps = {s.key: s for s in fake.published[-1].steps}
    key = _print_key(raw)
    removal = next(k for k in steps if k.endswith(":PART_POWDER_REMOVAL"))
    slack = steps[removal].start - steps[key].end
    task = next(t for t in raw["snapshot"]["tasks"] if t["key"] == key)
    task["expected_end"] = (datetime.fromisoformat(task["expected_end"]) + slack).isoformat()
    step(factory, POLICY, anchor, [])
    assert len(fake.published) == 2, slack
    after = {s.key: s for s in fake.published[-1].steps}
    assert [k for k in steps if (after[k].start, after[k].end) != (steps[k].start, steps[k].end)] == [key]


def test_a_step_started_by_another_worker_is_planned_with_that_worker():
    """Found by the end-to-end run (2.4): the proposal is not an order; the plan as executed has the real worker."""
    raw, fake, factory = _setup()
    anchor = step(factory, POLICY, None, [])
    other = next(w["id"] for w in raw["instance"]["workers"])
    print_task = next(t for t in raw["snapshot"]["tasks"] if t["key"] == _print_key(raw))
    print_task["worker_id"] = other
    step(factory, POLICY, anchor, [])
    assert factory.rejected == []
    frozen = {(f.order_id, f.op_id) for f in factory.snapshot().frozen}
    for a in factory.current_plan():
        if (a.order_id, a.op_id) in frozen and a.workers:
            assert other in a.workers


def test_a_run_started_out_of_the_planned_order_keeps_its_machine_in_the_repair():
    """Found end to end (8.5c, captured live): the plan had two other runs on the printer before this one; a worker
    started it first. The run holds the printer until its removal (C9), so the repair must keep its removal right
    behind its started print, not after the other runs (the checker rejected the repaired plan, BOUND did not
    publish)."""
    from simulation.check.feasibility import check_schedule
    from simulation.model.schedule import Assignment, Break
    from simulation.planners.repair import repair_plan

    cap = json.loads((DATA / "repair_run_started_out_of_order.json").read_text(encoding="utf-8"))
    as_of = datetime.fromisoformat(cap["problem"]["as_of"])
    client = MesClient(FakeMes(cap["problem"]))
    client.login("scheduler", "pw")
    factory = MesFactory(
        client, epoch=datetime.fromisoformat(cap["epoch"]), variant=cap["variant"], clock=lambda: as_of
    )
    breaks = [Break(**b) for b in cap["breaks"]]
    factory.restore([Assignment(**a) for a in cap["plan"]], breaks, None)
    factory.refresh()
    ci, snap = factory.ci, factory.snapshot()
    repaired = repair_plan(ci, snap, factory.current_plan(), breaks)
    assert check_schedule(ci, repaired.assignments, snap, repaired.breaks) == []


def test_a_run_started_in_the_planned_order_keeps_its_planned_steps():
    raw, fake, factory = _setup()  # the print is running
    step(factory, POLICY, None, [])
    started = {(f.order_id, f.op_id) for f in factory.snapshot().frozen}
    planned = {(a.order_id, a.op_id): a for a in factory._plan}
    rest = [a for a in factory.current_plan() if (a.order_id, a.op_id) not in started]
    assert any(a.order_id.startswith("R:") for a in rest)  # the running print's removal
    assert all(a == planned[a.order_id, a.op_id] for a in rest)
