"""The dispatcher places new operations around the frozen horizon (math/05 §6 C7^h, math/11 §3; protocol (264)): a
machine with fixed operations not yet started takes a new operation in a gap in front of or between them if the
operation's machine time fits there whole (a run from setup to removal, C9), and its shares find workers there."""

from test_carrier_runs import CI as RUNS

from simulation.check.feasibility import check_schedule
from simulation.model.compiled import compile_instance
from simulation.model.instance import Instance
from simulation.planners.dispatching import dispatch_plan, edd, ect
from simulation.sim.snapshot import FrozenOperation, Snapshot


def one_machine(p: int, workers: bool = False):
    """A fixed at [300, 400) on M1, B free with p minutes, both ready at 0; with workers: one worker W does all of
    B (whole) and A's setup (prefix 10), dental calendar (t = 0 Monday 08:00, break window from 12:00 = t 240)."""
    w = {"worker": {"whole": True}} if workers else {}
    data = {"schema_version": "0.8", "name": "gap", "machines": ["M1"], "orders": [
        {"id": "A", "due_date": 1680, "operations": [{"id": "1", "step": "s", "options": {"M1": 100},
                                                      **({"worker": {"prefix": 10}} if workers else {})}]},
        {"id": "B", "due_date": 1680, "operations": [{"id": "1", "step": "s", "options": {"M1": p}, **w}]}]}
    if workers:
        data |= {"workers": ["W"], "calendar": {}}
    ci = compile_instance(Instance.model_validate(data))
    fixed = FrozenOperation(order_id="A", op_id="1", machine="M1", start=300, end=400, running=True,
                            workers=("W",) if workers else ())
    return ci, Snapshot(instance="gap", t=0, frozen=(fixed,))


def placed(plan, order: str) -> tuple[int, int]:
    a = next(a for a in plan.assignments if a.order_id == order)
    return a.start, a.end


def test_a_free_operation_goes_into_the_gap_in_front_of_a_fixed_one():
    ci, snap = one_machine(60)
    plan = dispatch_plan(ci, edd, ect, snapshot=snap)
    assert placed(plan, "B") == (0, 60) and placed(plan, "A") == (300, 400)  # before: B at [400, 460)
    assert check_schedule(ci, plan.assignments, snap, plan.breaks) == []


def test_one_that_does_not_fit_the_gap_goes_after_the_fixed_one():
    ci, snap = one_machine(301)
    plan = dispatch_plan(ci, edd, ect, snapshot=snap)
    assert placed(plan, "B") == (400, 701)
    assert check_schedule(ci, plan.assignments, snap, plan.breaks) == []


def test_the_gap_counts_only_without_the_break_of_its_worker():
    # B (60, whole, W) fits [0, 300) of the machine, but W's break lies at [240, 300) (12:00, earliest start)
    ci, snap = one_machine(60, workers=True)
    snap = snap.model_copy(update={"t": 200, "frozen": snap.frozen})
    plan = dispatch_plan(ci, edd, ect, snapshot=snap)
    assert placed(plan, "B") == (400, 460)  # [200, 260) meets the break, [300, 360) the fixed operation
    assert check_schedule(ci, plan.assignments, snap, plan.breaks) == []
    snap = snap.model_copy(update={"t": 100})
    plan = dispatch_plan(ci, edd, ect, snapshot=snap)
    assert placed(plan, "B") == (100, 160)
    assert check_schedule(ci, plan.assignments, snap, plan.breaks) == []


def run_snapshot(fixed_start: int) -> Snapshot:
    """Designs and prints done at t = 5 (D: A [0, 1), B [1, 2); P: L1 [1, 3), L2 [3, 5)); L1's mill run (setup 1,
    main 2, removal 1) fixed at [fixed_start, fixed_start + 4) on M; L2's run (1 + 3 + 1 = 5) still to plan."""
    done = [FrozenOperation(order_id=k, op_id=j, machine=m, start=s, end=e, running=False)
            for k, j, m, s, e in (("A", "design", "D", 0, 1), ("B", "design", "D", 1, 2), ("L1", "print", "P", 1, 3),
                                  ("L2", "print", "P", 3, 5))]
    s = fixed_start
    run = [FrozenOperation(order_id="L1", op_id=j, machine="M", start=a, end=b, running=True)
           for j, a, b in (("mill/setup", s, s + 1), ("mill", s + 1, s + 3), ("mill/removal", s + 3, s + 4))]
    return Snapshot(instance=RUNS.name, t=5, frozen=(*done, *run))


def test_a_run_goes_into_the_gap_only_whole():
    for fixed_start, l2 in ((10, (5, 10)), (9, (13, 18))):  # gap [5, 10) holds L2's 5 minutes, [5, 9) does not
        snap = run_snapshot(fixed_start)
        plan = dispatch_plan(RUNS, edd, ect, snapshot=snap)
        got = {a.op_id: (a.start, a.end) for a in plan.assignments if a.order_id == "L2" and a.machine == "M"}
        assert (got["mill/setup"][0], got["mill/removal"][1]) == l2
        assert check_schedule(RUNS, plan.assignments, snap, plan.breaks) == []


def test_through_the_horizon_as_the_stability_rule_builds_it():
    """with_frozen_horizon fixes A from the current plan (marked running, starting after t): B still goes in front."""
    from simulation.model.schedule import Assignment
    from simulation.sim.snapshot import with_frozen_horizon
    ci, _ = one_machine(60)
    current = [Assignment(order_id="A", op_id="1", machine="M1", start=300, end=400),
               Assignment(order_id="B", op_id="1", machine="M1", start=400, end=460)]
    snap = with_frozen_horizon(Snapshot(instance="gap", t=0, frozen=()), current, 350, frozenset({("B", "1")}))
    plan = dispatch_plan(ci, edd, ect, snapshot=snap)
    assert placed(plan, "B") == (0, 60) and placed(plan, "A") == (300, 400)
    assert check_schedule(ci, plan.assignments, snap, plan.breaks) == []


def test_the_free_rest_of_a_fixed_run_follows_its_fixed_parts():
    # L1's setup and main fixed at [10, 13), its removal free: it follows at once (C9), not at t = 5
    snap = run_snapshot(10)
    snap = snap.model_copy(update={"frozen": tuple(f for f in snap.frozen if f.op_id != "mill/removal")})
    plan = dispatch_plan(RUNS, edd, ect, snapshot=snap)
    got = {(a.order_id, a.op_id): (a.start, a.end) for a in plan.assignments}
    assert got["L1", "mill/removal"] == (13, 14)
    assert check_schedule(RUNS, plan.assignments, snap, plan.breaks) == []


def test_the_gap_inside_a_fixed_run_stays_closed():
    # L1's run fixed with its removal later than its main ends ([6, 9), removal [20, 21)): the machine stays
    # blocked from setup to removal (C9), so L2's run (5) fits neither [5, 6) nor [9, 20) and goes after 21
    snap = run_snapshot(6)
    snap = snap.model_copy(update={"frozen": tuple(
        f.model_copy(update={"start": 20, "end": 21}) if f.op_id == "mill/removal" else f for f in snap.frozen)})
    plan = dispatch_plan(RUNS, edd, ect, snapshot=snap)
    got = {a.op_id: (a.start, a.end) for a in plan.assignments if a.order_id == "L2" and a.machine == "M"}
    assert got["mill/setup"][0] >= 21
    assert check_schedule(RUNS, plan.assignments, snap, plan.breaks) == []


def test_a_started_run_blocks_its_machine_up_to_its_fixed_removal():
    # L1's setup [4, 5) and main [5, 7) started by t = 5, its removal fixed at [20, 21): nothing in [7, 20) (C9)
    snap = run_snapshot(10)
    times = {"mill/setup": (4, 5), "mill": (5, 7), "mill/removal": (20, 21)}
    snap = snap.model_copy(update={"frozen": tuple(
        f.model_copy(update=dict(zip(("start", "end"), times[f.op_id]))) if f.order_id == "L1" and f.op_id in times
        else f for f in snap.frozen)})
    plan = dispatch_plan(RUNS, edd, ect, snapshot=snap)
    got = {a.op_id: (a.start, a.end) for a in plan.assignments if a.order_id == "L2" and a.machine == "M"}
    assert got["mill/setup"][0] >= 21
    assert check_schedule(RUNS, plan.assignments, snap, plan.breaks) == []
