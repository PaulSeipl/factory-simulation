"""Plan stability in the rolling plan: frozen horizon and promised shipping cutoffs (math/05 §6, user 2026-11-28)."""

import pytest
from test_phantoms import BASE, FORECAST, nesting

from simulation.calendar import next_cutoff
from simulation.check.feasibility import check_schedule
from simulation.control.phantoms import is_phantom, phantom_planner
from simulation.control.rescheduling import ReschedulingPolicy, execute
from simulation.control.stability import (
    frozen_keys,
    half_shift_end,
    order_ends,
    same_time_working_days_later,
    stable_planner,
)
from simulation.model.compiled import compile_instance
from simulation.objectives import phantom_objective, promise_tardiness
from simulation.planners.cpsat import cpsat_planner
from simulation.planners.dispatching import dispatch_plan, dispatch_planner, ect, mwkr, spt
from simulation.sim.scenario import sample_scenario
from simulation.sim.snapshot import Snapshot, with_frozen_horizon

CAL = BASE.calendar  # t = 0 is Monday 08:00, Saturday and Sunday off


def test_same_time_working_days_later_by_hand():
    assert same_time_working_days_later(CAL, 240, 1) == 1440 + 240  # Monday 12:00 -> Tuesday 12:00
    assert same_time_working_days_later(CAL, 4 * 1440 + 240, 1) == 7 * 1440 + 240  # Friday -> Monday 12:00
    assert same_time_working_days_later(CAL, 240, 0) == 240


def setup():
    ci = compile_instance(nesting().instance())
    return ci, dispatch_plan(ci, spt, ect).assignments


def test_promise_tardiness_counts_cutoffs_after_the_promise_by_hand():
    ci, plan = setup()
    ends = order_ends(ci, plan)
    promises = {k: next_cutoff(CAL, e) for k, e in ends.items()}
    objective = promise_tardiness(promises)
    assert objective.evaluate(ci, plan) == 0  # the plan keeps its own promises
    first = ci.order_ids[0]
    promises[first] -= 1440  # one cutoff earlier: the plan misses it by one
    assert objective.evaluate(ci, plan) == 1
    promises.clear()  # read at every evaluation: no promise, no tardiness
    assert objective.evaluate(ci, plan) == 0 and objective.spread(ci) > 0


def test_the_horizon_keeps_what_starts_before_it_except_the_p_batches():
    ci, plan = setup()
    snap = Snapshot(instance=ci.name, t=0, frozen=())
    oven = frozenset(ci.op_keys[o] for o in range(ci.n_ops) if ci.batch_capacity[o] > 1)
    until = same_time_working_days_later(CAL, 0, 1)
    out = with_frozen_horizon(snap, plan, until, oven)
    kept = {(f.order_id, f.op_id) for f in out.frozen}
    assert kept == {(a.order_id, a.op_id) for a in plan if a.start < until} - oven
    assert oven and not kept & oven and any(a.start < until for a in plan if (a.order_id, a.op_id) in oven)
    assert with_frozen_horizon(snap, plan, 0) is snap  # nothing starts before t = 0: unchanged
    breaks = dispatch_plan(ci, spt, ect).breaks
    planned = snap.model_copy(update={"planned_breaks": breaks})
    assert with_frozen_horizon(planned, plan, until, oven).breaks == tuple(b for b in breaks if b.start < until)


def test_stable_planner_keeps_the_horizon_and_promises_every_order():
    ci = compile_instance(nesting().instance())
    current = dispatch_plan(ci, spt, ect)
    plan = current.assignments
    promises: dict[str, int] = {}
    planner = stable_planner(dispatch_planner(mwkr, ect), promises)  # another rule would move everything
    snap = Snapshot(instance=ci.name, t=0, frozen=(), planned_breaks=current.breaks)
    new = planner(ci, snap, plan)
    until = same_time_working_days_later(CAL, 0, 1)
    before = {(a.order_id, a.op_id): (a.machine, a.start, a.workers) for a in plan}
    after = {(a.order_id, a.op_id): (a.machine, a.start, a.workers) for a in new.assignments}
    frozen = frozen_keys(ci, snap, plan, until)
    # machine, start and workers kept (user 2026-11-28: the workers too), and the breaks before the horizon's end
    assert planner.frozen == len(frozen) > 0 and all(after[k] == before[k] for k in frozen)
    assert any(w for k in frozen for w in before[k][2])
    kept = [b for b in current.breaks if b.start < until]
    assert kept and set(kept) <= set(new.breaks)
    for k in frozen:  # closed under predecessors, no p-batch operation
        o = ci.op_index[k]
        assert ci.batch_capacity[o] == 1 and all(ci.op_keys[q] in frozen for q in ci.predecessors[o])
    assert any(ci.batch_capacity[ci.op_index[k]] > 1 and s < until for k, (_, s, _) in before.items())
    assert check_schedule(ci, new.assignments, snap, new.breaks) == []
    assert set(promises) == set(ci.order_ids) and planner.broken == 0
    assert all(next_cutoff(CAL, e) == promises[k] for k, e in order_ends(ci, new.assignments).items())


def test_a_later_plan_keeps_the_first_promise():
    ci, plan = setup()
    promises: dict[str, int] = {}
    snap = Snapshot(instance=ci.name, t=0, frozen=())
    stable_planner(dispatch_planner(spt, ect), promises, days=0)(ci, snap, plan)
    first = dict(promises)
    promises[ci.order_ids[0]] -= 1440  # as if the first plan had promised a day earlier
    planner = stable_planner(dispatch_planner(spt, ect), promises, days=0)
    planner(ci, snap, plan)
    assert planner.broken == 1 and promises[ci.order_ids[0]] == first[ci.order_ids[0]] - 1440  # not overwritten


def test_cpsat_with_promises_keeps_them_when_the_hint_does():
    """With the horizon's workers and breaks fixed as well (C7^h)."""
    ci = compile_instance(nesting().instance())
    current = dispatch_plan(ci, spt, ect)
    plan = current.assignments
    promises = {k: next_cutoff(CAL, e) for k, e in order_ends(ci, plan).items()}
    inner = cpsat_planner(objective=phantom_objective(60, is_phantom, promises), workers=1, deterministic_time=2.0,
                          time_limit=60)
    planner = stable_planner(inner, promises)
    snap = Snapshot(instance=ci.name, t=0, frozen=(), planned_breaks=current.breaks)
    new = planner(ci, snap, plan)
    assert inner.last["status"] in ("OPTIMAL", "FEASIBLE") and planner.broken == 0
    assert check_schedule(ci, new.assignments, snap, new.breaks) == []
    until = same_time_working_days_later(CAL, 0, 1)
    assert {b for b in current.breaks if b.start < until} <= set(new.breaks)
    kept = {(a.order_id, a.op_id): a.workers for a in plan}
    assert all(kept[a.order_id, a.op_id] == a.workers for a in new.assignments
               if (a.order_id, a.op_id) in frozen_keys(ci, snap, plan, until))


@pytest.mark.parametrize("half_shift", [False, True])
def test_zero_disturbance_with_the_stability_rule_and_phantoms(half_shift):
    """No disturbance: the factory follows the last plan; the horizon and promises change nothing about that."""
    n = nesting(3)
    promises: dict[str, int] = {}
    planner = stable_planner(phantom_planner(dispatch_planner(spt, ect), n, FORECAST), promises, half_shift=half_shift)
    plans = []

    def logged(ci, s, cur):
        plans.append((s.t, p := planner(ci, s, cur)))
        return p

    first = n.instance()
    ci0 = compile_instance(first)
    start = dispatch_plan(ci0, spt, ect)
    zero = lambda inst: sample_scenario(inst, sigma=0.0, seed=0)  # noqa: E731
    res = execute(ci0, start.assignments, zero(first), ReschedulingPolicy(planner=logged), start.breaks,
                  nesting=n, scenario_for=zero)
    ci = compile_instance(n.instance())
    assert len(plans) >= 2 and check_schedule(ci, res.schedule, breaks=res.breaks) == []
    history = [(0, {(a.order_id, a.op_id): a.start for a in start.assignments})] + [
        (t, {(a.order_id, a.op_id): a.start for a in p.assignments}) for t, p in plans]
    for a in res.schedule:
        last = [p for t, p in history if t <= a.start and (a.order_id, a.op_id) in p][-1]
        assert last[a.order_id, a.op_id] == a.start
    assert set(promises) <= set(ci.order_ids) and promises


@pytest.mark.parametrize("planner", ["rule", "cpsat"])
@pytest.mark.parametrize("late", [105, 125])
def test_a_pending_removal_keeps_its_forced_time_under_the_horizon(planner, late):
    """Job 249420 (main2-daily-load95 cpsat-ga-104): the horizon timed a pending oven removal against the current
    plan's operations and breaks, moved it past the checker's forced end (C7) and kept a successor before it (C3).
    Here: rule plan, snapshot 10 minutes before the end of the oven run P1C1 [370, 421), whose expected end is `late`
    minutes later (as after a disturbance); at an arrival the current plan is not repaired."""
    from simulation.sim.des import Simulation

    ci = compile_instance(nesting().instance())
    current = dispatch_plan(ci, spt, ect)
    oven = next(a for a in current.assignments if (a.order_id, a.op_id) == ("P1C1", "oven"))
    assert (oven.start, oven.end) == (370, 421)
    sim = Simulation(ci, current.assignments, breaks=current.breaks)
    sim.run(until=oven.end - 10)
    snap = sim.snapshot()
    frozen = tuple(f.model_copy(update={"end": f.end + late}) if (f.machine, f.start) == (oven.machine, oven.start)
                   else f for f in snap.frozen)
    pending = tuple(b for b in current.breaks if b not in snap.breaks)
    snap = snap.model_copy(update={"frozen": frozen, "planned_breaks": pending})
    inner = dispatch_planner(spt, ect) if planner == "rule" else cpsat_planner(workers=1, deterministic_time=1.0,
                                                                              time_limit=60)
    new = stable_planner(inner, {})(ci, snap, current.assignments)
    assert check_schedule(ci, new.assignments, snap, new.breaks) == []


def test_what_no_longer_fits_the_snapshot_stays_free():
    # at an arrival the plan is not repaired: under disturbances an operation may be planned before t. With t = 1 and
    # nothing started, every operation planned at 0 no longer fits and stays free (math/05 C7^h)
    ci, plan = setup()
    early = {(a.order_id, a.op_id) for a in plan if a.start < 1}
    snap = Snapshot(instance=ci.name, t=1, frozen=())
    keep = frozen_keys(ci, snap, plan, same_time_working_days_later(CAL, 1, 1))
    assert early and keep and not early & keep


def test_after_a_free_operation_its_machine_stays_free():
    # per machine only a prefix of its sequence is fixed (a run blocks its machine up to its removal, C9). toy-carriers'
    # hand plan: print runs R1 [4,10) and R2 [10,16) on P, R2 independent of R1. All of it fits a horizon to 100; with
    # R1's setup free, R1 stays free by precedence and R2 by the prefix rule (without it R2 would be fixed after a free
    # run on its printer)
    from test_carriers import CI, PLAN

    snap = Snapshot(instance=CI.name, t=0, frozen=())
    runs = {(r, op) for r in ("R1", "R2") for op in ("setup", "print", "removal")}
    assert runs <= frozen_keys(CI, snap, PLAN, 100)
    assert not runs & frozen_keys(CI, snap, PLAN, 100, frozenset({("R1", "setup")}))


def test_an_s_batch_is_fixed_only_with_all_its_members():
    ci, plan = setup()
    snap = Snapshot(instance=ci.name, t=0, frozen=())
    until = same_time_working_days_later(CAL, 0, 1)
    keep = frozen_keys(ci, snap, plan, until)
    batch = next(a.batch for a in plan if a.batch is not None and (a.order_id, a.op_id) in keep)
    members = [a for a in plan if a.batch == batch]
    assert len(members) >= 2
    late = members[-1]  # as if one member were planned after the horizon: the others stay free too
    moved = [a.model_copy(update={"start": until}) if a is late else a for a in plan]
    assert not {(a.order_id, a.op_id) for a in members} & frozen_keys(ci, snap, moved, until)


def test_half_shift_end_by_hand():
    # user 2026-12-21: half a shift (570 / 2 = 285 minutes) within the current shift [08:00, 17:30); none outside it
    assert half_shift_end(CAL, 0) == 285  # Monday 08:00 -> 12:45
    assert half_shift_end(CAL, 400) == 570  # Monday 14:40 -> the shift end 17:30, not 19:25
    assert half_shift_end(CAL, 1440 + 100) == 1440 + 385  # Tuesday 09:40 -> 14:25
    assert half_shift_end(CAL, 550) == 580  # Monday 17:10 -> 17:40: at least 30 minutes, past the shift end
    assert half_shift_end(CAL, 569) == 599  # Monday 17:29 -> 17:59
    assert half_shift_end(CAL, 545) == 575  # 17:05: the shift end 17:30 would leave 25 minutes
    assert half_shift_end(CAL, 535) == 570  # 16:55: 35 minutes to the shift end, no minimum needed
    for t in (570, 600, 1380, 5 * 1440 + 100):  # shift end, overtime 18:00, Tuesday 07:00, Saturday 09:40
        assert half_shift_end(CAL, t) == t


def test_half_shift_fixes_a_full_p_batch_run_whole_and_leaves_one_below_capacity_open():
    # rule plan: oven runs [370, 421) with P1C1 and P1C2 (capacity 2, full) and [421, 472) with one carrier
    ci, plan = setup()
    snap = Snapshot(instance=ci.name, t=0, frozen=())
    oven = {(a.order_id, a.op_id): a.start for a in plan if ci.batch_capacity[ci.op_index[a.order_id, a.op_id]] > 1}
    full = {k for k, s in oven.items() if s == 370}
    below = {k for k, s in oven.items() if s == 421}
    assert len(full) == 2 and len(below) == 1
    assert not set(oven) & frozen_keys(ci, snap, plan, 422)  # the one-day rule: every p-batch open
    keep = frozen_keys(ci, snap, plan, 422, full_batches=True)
    assert full <= keep and not below & keep
    # a full run only with all its carriers: one carrier's predecessor free, the whole run stays free
    pred = ci.op_keys[ci.predecessors[ci.op_index[sorted(full)[1]]][0]]
    assert not full & frozen_keys(ci, snap, plan, 422, frozenset({pred}), full_batches=True)


@pytest.mark.parametrize("planner_kind", ["rule", "cpsat"])
@pytest.mark.parametrize("until_t", [100, 600])
def test_stable_planner_with_the_half_shift_horizon(until_t, planner_kind):
    """At Monday 09:40 the horizon ends 14:25: what starts before it keeps its plan, also when it ends later, the
    full oven run [14:10, 15:01) included; at 18:00 (overtime) there is none."""
    from simulation.sim.des import Simulation

    ci = compile_instance(nesting().instance())
    current = dispatch_plan(ci, spt, ect)
    sim = Simulation(ci, current.assignments, breaks=current.breaks)
    sim.run(until=until_t)
    snap = sim.snapshot()
    snap = snap.model_copy(update={"planned_breaks": tuple(b for b in current.breaks if b not in snap.breaks)})
    # a full oven run fixed before it starts: new for the planners (before, frozen runs came from started ones)
    inner = (dispatch_planner(mwkr, ect) if planner_kind == "rule"
             else cpsat_planner(workers=1, deterministic_time=1.0, time_limit=60))
    planner = stable_planner(inner, {}, half_shift=True)
    new = planner(ci, snap, current.assignments)
    assert check_schedule(ci, new.assignments, snap, new.breaks) == []
    until = half_shift_end(CAL, snap.t)
    if until_t == 600:
        assert until == snap.t and planner.frozen == 0
        return
    assert until == 385
    keep = frozen_keys(ci, snap, current.assignments, until, full_batches=True)
    before = {(a.order_id, a.op_id): (a.machine, a.start, a.workers) for a in current.assignments}
    after = {(a.order_id, a.op_id): (a.machine, a.start, a.workers) for a in new.assignments}
    assert planner.frozen == len(keep) and all(after[k] == before[k] for k in keep)
    assert all(before[k][1] < until for k in keep)
    assert {("P1C1", "oven"), ("P1C2", "oven")} <= keep  # full run, starts in the horizon, ends after it
    assert any(a.end > until for a in current.assignments if (a.order_id, a.op_id) in keep)
