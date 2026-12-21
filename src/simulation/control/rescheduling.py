"""The planning tool during execution (math/05_rescheduling-frozen-part.md).

At every time point of the DES, after its events and before anything starts, and again after the starts of that
time point (every start is an event):
1. read the snapshot (what the factory knows now, no scenario data),
2. repair the current plan (left/right shift),
3. if the repaired plan deviates substantially from the anchor (the plan of the last complete
   rescheduling, at first the start plan) in makespan, start times or the planner's objective, or if the
   last complete rescheduling is `period` minutes ago (safety net), ask a planner for a complete
   rescheduling and take its plan (stability is the planner's: `control.stability`, math/05 §3),
4. send the resulting plan to the factory.
An order arrival (the visible instance grew, math/07_order-arrivals.md) skips 2 and 3: repair cannot place a new
order, so a complete rescheduling runs at once.
The DES itself never decides anything; it only executes the plan it receives.
"""

import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from operator import attrgetter
from typing import NamedTuple, Protocol, runtime_checkable

from simulation.calendar import days_late, next_cutoff, working_minutes
from simulation.check.feasibility import check_schedule
from simulation.control.nesting import Nesting
from simulation.control.stability import same_time_working_days_later
from simulation.metrics import near_term_changes, plan_metrics
from simulation.model.compiled import CompiledInstance, compile_instance, compile_visible
from simulation.model.instance import Instance
from simulation.model.schedule import Assignment, Break, Plan
from simulation.objectives import TOTAL_TARDINESS, Objective, _order_ends, overtime
from simulation.planners.repair import repair_plan
from simulation.sim.des import PlanNotExecutable, Simulation
from simulation.sim.scenario import Scenario
from simulation.sim.snapshot import Snapshot

# planner(ci, snapshot, current_plan) -> new complete plan with its breaks (frozen operations and started breaks as
# in the snapshot)
type Planner = Callable[[CompiledInstance, Snapshot, Sequence[Assignment]], Plan]


@runtime_checkable
class Factory(Protocol):
    """What the planning tool reads from and sends to the factory (math/05, section 5): the snapshot, the plan and
    breaks it currently executes, and a new plan with its breaks. The DES (`Simulation`) is one; any other factory
    behind this interface (e.g. a real shop floor read through its MES) can be planned by `adapt_plan` the same way.
    The planning tool never sees more than the snapshot (no scenario data)."""

    def snapshot(self) -> Snapshot: ...

    def current_plan(self) -> Sequence[Assignment]: ...

    def current_breaks(self) -> Sequence[Break]: ...

    def update_plan(self, plan: Sequence[Assignment], breaks: Sequence[Break] | None = None) -> None: ...


@dataclass(frozen=True, slots=True)
class ReschedulingPolicy:
    """Repair at every time point; complete rescheduling when a threshold is exceeded or the period has passed
    (math/05, section 3)."""

    planner: Planner | None = None  # complete rescheduling; None: repair only
    max_makespan_change: int | None = None  # trigger if the projected makespan deviates from the anchor by more
    max_shift: int | None = None  # trigger if a start deviates from the anchor by more
    max_mean_shift: float | None = None  # trigger if the mean start deviation from the anchor is larger
    # with a calendar: trigger if a start deviates from the anchor by more working minutes (shift time of working
    # days, so a move over the night counts only the shift minutes it loses; user 2026-11-29)
    max_work_shift: int | None = None
    # with a calendar: trigger if an operation with an unattended part loses more minutes outside the shift than in
    # the anchor (a run that no longer runs over the night loses that machine time for good; user 2026-11-29)
    max_night_loss: int | None = None
    # with a calendar and `buffer`: trigger if an order still on time in the repaired plan has lost more of its
    # buffer before the shipping cutoff than in the anchor (one-sided, per order; user 2026-11-29)
    max_buffer_loss: int | None = None
    buffer: int | None = None  # B of the cutoff buffer (math/04 (O7)), required with max_buffer_loss
    # with a calendar: trigger if an order misses more shipping cutoffs in the repaired plan than in the anchor by more
    # than this (one-sided, per order; 0: every further missed cutoff; user 2026-12-20)
    max_tardiness_increase: int | None = None
    objective: Objective | None = None  # with max_objective_change: trigger on this objective (e.g. the planner's)
    max_objective_change: int | None = None  # trigger if objective(repaired) deviates from objective(anchor) by more
    period: int | None = None  # safety net: complete rescheduling at the latest this many minutes after the last one
    repair_overtime: bool = False  # the repair may move shares into overtime up to the window (math/05, section 3)
    # minutes by which the repair may extend a worker's planned overtime of a day (never overtime on a day without
    # planned overtime), within the window (math/05, section 3; user 2026-12-01)
    overtime_tolerance: int = 0
    # trigger if an operation finishes at least this many minutes before its end in the current plan while the
    # repaired plan still has tardiness or overtime (math/05, section 3; user 2026-11-11)
    early_finish: int | None = None

    def __post_init__(self):
        if (self.objective is None) != (self.max_objective_change is None):
            raise ValueError("objective and max_objective_change must be given together")
        if self.period is not None and self.period <= 0:
            raise ValueError(f"period must be positive, got {self.period}")
        if self.early_finish is not None and self.early_finish <= 0:
            raise ValueError(f"early_finish must be positive, got {self.early_finish}")
        if (self.max_buffer_loss is None) != (self.buffer is None):
            raise ValueError("max_buffer_loss and buffer must be given together")
        if self.buffer is not None and not 0 < self.buffer < 1440:
            raise ValueError(f"buffer must lie in (0, 1440), got {self.buffer}")
        if self.max_tardiness_increase is not None and self.max_tardiness_increase < 0:
            raise ValueError(f"max_tardiness_increase must be non-negative, got {self.max_tardiness_increase}")
        if self.overtime_tolerance < 0:
            raise ValueError(f"overtime_tolerance must be non-negative, got {self.overtime_tolerance}")


class Anchor(NamedTuple):
    plan: Sequence[Assignment]  # plan of the last complete rescheduling (accepted or rejected); at first the start plan
    t: int  # time of that rescheduling; 0 for the start plan
    breaks: Sequence[Break] = ()  # the breaks of that plan (for objectives with a break term)


@dataclass(frozen=True, slots=True)
class ExecutionResult:
    schedule: list[Assignment]  # realized schedule
    log: list[dict]  # factory: START and COMPLETE per operation
    decisions: list[dict] = field(default_factory=list)  # planning tool: REPAIR and REPLAN records
    breaks: tuple[Break, ...] = ()  # realized breaks of the workers (math/04_workers.md)
    # with keep_history: the start plan, then per plan update its time, cause and the changed assignments and breaks
    history: list[dict] = field(default_factory=list)


def execute(
    ci: CompiledInstance, plan: Sequence[Assignment], scenario: Scenario | None = None,
    policy: ReschedulingPolicy | None = None, breaks: Sequence[Break] = (),
    visible: Callable[[int], CompiledInstance] | None = None, keep_history: bool = False,
    nesting: Nesting | None = None, scenario_for: Callable[[Instance], Scenario] | None = None,
) -> ExecutionResult:
    """Run the factory on the plan and its breaks; with a policy the planning tool adapts the plan during the run.

    `visible`: t -> the instance the planning tool knows at t (`compile_visible`, math/07_order-arrivals.md); the
    tool plans over it and reschedules completely when it grows. None: every order is known from the start.
    `keep_history`: record every plan the factory receives as a change set (e.g. to animate the plan over time).
    `nesting`: release during the run (math/33 step B3): `ci` is the instance of the orders bound at 0; at every
    nesting time the orders nesting binds join the factory (`Simulation.grow`), with their disturbances from
    `scenario_for(instance)` (keyed streams, math/22); the run goes on until the pool is empty and all work is done."""
    if nesting is not None and (policy is None or policy.planner is None):
        raise ValueError("release during the run needs a planner: repair cannot place a new order (math/33)")
    if visible is not None and any(t > 0 for t in ci.arrival) and (policy is None or policy.planner is None):
        raise ValueError("arrivals need a planner: repair cannot place a new order (math/07_order-arrivals.md)")
    at = visible or (lambda _t: ci)
    sim = Simulation(ci, plan, scenario, breaks, visible)
    if nesting is not None and not nesting.done:
        sim.wake_at(nesting.next)
    decisions: list[dict] = []
    anchor, wake, known = Anchor(sim.current_plan(), 0, sim.current_breaks()), None, at(0)
    history, sent = [], {}
    if keep_history:
        _record(ci, history, sent, sim, decisions)
    while not sim.done:
        sim.process_events()
        if nesting is not None and sim.state.t == nesting.next:
            if (grown := nesting.bind(sim.state.t, sim.current_plan(), sim.snapshot())) is not None:
                ci, at = compile_instance(grown), compile_visible(grown)
                sim.grow(ci, scenario_for(grown) if scenario_for else None, at)
            if not nesting.done:
                sim.wake_at(nesting.next)
        while True:  # every start is an event too: the tool sees it at once (math/13 section 3, user 2026-11-11)
            if policy is not None:
                ci_t = at(sim.state.t)
                anchor = adapt_plan(ci_t, sim, policy, decisions, anchor, arrived=ci_t is not known)
                known = ci_t
                if keep_history:
                    _record(ci, history, sent, sim, decisions)
                # the safety net needs a time point even if the factory has no event then
                if policy.period is not None and sim.has_unstarted and wake != anchor.t + policy.period:
                    wake = anchor.t + policy.period
                    sim.wake_at(wake)
            # a new plan may release more operations at this time point; each operation starts once, so this ends
            if not sim.start_operations() or policy is None:
                break
    sim.check_completed()
    if nesting is not None and not nesting.done:
        raise RuntimeError(f"run ended with {len(nesting.waiting)} orders still waiting for nesting")
    return ExecutionResult(sim.realized(), sim.log, decisions, sim.realized_breaks(), history)


def _record(ci: CompiledInstance, history: list[dict], sent: dict, sim: Simulation, decisions: list[dict]) -> None:
    """Append the assignments and breaks that changed since the last recorded plan (all of them the first time);
    nothing if the plan is unchanged. The cause is the last decision at this time point (REPAIR or REPLAN)."""
    plan = {(a.order_id, a.op_id): a.model_dump(include={"machine", "start", "end", "workers"})
            for a in sim.current_plan()}
    breaks = sorted((b.worker, b.start) for b in sim.current_breaks())
    changed = {k: v for k, v in plan.items() if sent.get(k) != v}
    if not changed and history and breaks == sent.get("breaks"):
        return
    cause = next((d for d in reversed(decisions) if d["t"] == sim.state.t), None)
    history.append({"t": sim.state.t, "type": cause["type"] if cause else "START",
                    "triggers": cause.get("triggers", []) if cause else [],
                    "changed": [{"order_id": k[0], "op_id": k[1], **v} for k, v in changed.items()],
                    "breaks": breaks, "metrics": plan_metrics(ci, sim.current_plan())}
                   | {k: cause[k] for k in ("planner", "near_term") if cause and k in cause})
    sent.update(changed)
    sent["breaks"] = breaks


def adapt_plan(
    ci: CompiledInstance, sim: Factory, policy: ReschedulingPolicy, decisions: list[dict], anchor: Anchor,
    arrived: bool = False,
) -> Anchor:
    """One step of the planning tool; returns the anchor for the next step. `arrived`: the instance changed since the
    last step (an order arrival in the DES; outside it any change of the set of operations, e.g. a cancelled order),
    so the current plan no longer covers `ci`: a complete rescheduling runs at once."""
    snap, current, current_breaks = sim.snapshot(), sim.current_plan(), sim.current_breaks()
    if arrived:  # repair cannot place a new order: complete rescheduling, never rejected (math/07, step 3)
        new_plan, new_breaks = _reschedule(ci, snap, current, current_breaks, policy, decisions, ["arrival"])
        sim.update_plan(new_plan, new_breaks)
        return Anchor(new_plan, snap.t, new_breaks)
    # with workers and a calendar the repair also moves overdue breaks and adds owed ones; otherwise it keeps them
    if _unaffected(ci, snap, current, current_breaks):  # the factory ran as planned: the repair would keep the plan
        repaired, repaired_breaks = current, current_breaks
    else:
        repaired, repaired_breaks = repair_plan(ci, snap, current, current_breaks, overtime=policy.repair_overtime,
                                                tolerance=policy.overtime_tolerance)
    if ci.calendar is None or not ci.worker_ids:
        repaired_breaks = current_breaks
    periodic = (policy.period is not None and len(snap.frozen) < ci.n_ops  # something left to plan
                and snap.t >= anchor.t + policy.period)
    changed = not _same(repaired, current) or not _same_breaks(repaired_breaks, current_breaks)
    # an early finish the repair may not use (an operation with a gap keeps its start): a chance to gain
    early_finish = (policy.early_finish is not None and len(snap.frozen) < ci.n_ops and anchor.t < snap.t
                    and _earliness(snap, current) >= policy.early_finish and _room_to_gain(ci, repaired))
    if not changed and not periodic and not early_finish:
        return anchor
    triggers = []
    if changed:
        makespan_change, max_shift, mean_shift = _change(current, repaired, snap)
        # measured against the anchor, so that many small repairs add up instead of each staying below the threshold
        makespan_deviation, shift_deviation, mean_shift_deviation = _change(anchor.plan, repaired, snap)
        record = {"t": snap.t, "type": "REPAIR", "makespan_change": makespan_change, "max_shift": max_shift,
                  "mean_shift": mean_shift, "makespan_deviation": makespan_deviation,
                  "shift_deviation": shift_deviation, "mean_shift_deviation": mean_shift_deviation}
        if policy.max_work_shift is not None or policy.max_night_loss is not None:
            record["work_shift_deviation"], record["night_loss"] = _working_change(ci, anchor.plan, repaired, snap)
        if policy.max_buffer_loss is not None:
            record["buffer_loss"] = _buffer_loss(ci, anchor.plan, repaired, policy.buffer)
        if policy.max_tardiness_increase is not None:
            record["tardiness_increase"] = _tardiness_increase(ci, anchor.plan, repaired)
        if policy.objective is not None:
            record["objective_deviation"] = (policy.objective.evaluate(ci, repaired, repaired_breaks)
                                             - policy.objective.evaluate(ci, anchor.plan, anchor.breaks))
        decisions.append(record)
        triggers = _triggers(policy, record)
    if periodic:
        triggers.append("period")
    if early_finish:
        triggers.append("early_finish")
    new_plan, new_breaks = repaired, repaired_breaks
    if policy.planner is not None and triggers:
        # the plan of the complete rescheduling: the new anchor
        new_plan, new_breaks = _reschedule(ci, snap, repaired, repaired_breaks, policy, decisions, triggers)
        anchor = Anchor(new_plan, snap.t, new_breaks)
    if not _same(new_plan, current) or not _same_breaks(new_breaks, current_breaks):
        sim.update_plan(new_plan, new_breaks)
    return anchor


def _unaffected(ci: CompiledInstance, snap: Snapshot, current: Sequence[Assignment], breaks: Sequence[Break]) -> bool:
    """The factory has run exactly as planned up to snap.t, so the shift repair returns the plan unchanged (checked
    against the repair in tests/test_repair_skip.py): every started operation has its planned times, share lengths
    and workers (a running one's expected end included), nothing that has not started was planned before t, and every
    break planned before t was taken at its planned start (math/05 section 5)."""
    t, plan = snap.t, {(a.order_id, a.op_id): a for a in current}
    frozen = {(f.order_id, f.op_id) for f in snap.frozen}
    for f in snap.frozen:
        a = plan[f.order_id, f.op_id]
        if (f.start, f.end, f.machine) != (a.start, a.end, a.machine):
            return False
        o = ci.op_index[f.order_id, f.op_id]
        planned = [a.end - a.start if sh.kind == "whole" else sh.length for sh in ci.shares[o]]
        if f.share_lengths and list(f.share_lengths) != planned:
            return False
        if any(w is not None and w != v for w, v in zip(f.workers, a.workers, strict=False)):
            return False
    if any(a.start < t for k, a in plan.items() if k not in frozen):
        return False
    taken = {(b.worker, b.start) for b in snap.breaks}
    return all(b.start >= t or (b.worker, b.start) in taken for b in breaks)


def _earliness(snap: Snapshot, current: Sequence[Assignment]) -> int:
    """Delta E: largest end in the current plan minus realized end over the operations that completed at snap.t."""
    planned = {(a.order_id, a.op_id): a.end for a in current}
    return max((planned[f.order_id, f.op_id] - f.end for f in snap.frozen if not f.running and f.end == snap.t),
               default=0)


def _room_to_gain(ci: CompiledInstance, plan: Sequence[Assignment]) -> bool:
    """The plan has tardiness (orders with a due date) or overtime, which a complete rescheduling might lower."""
    return ((any(d is not None for d in ci.due_date) and TOTAL_TARDINESS.evaluate(ci, plan) > 0)
            or overtime(ci, plan) > 0)


def _same(a: Sequence[Assignment], b: Sequence[Assignment]) -> bool:
    """Equal plans up to share lengths: a repaired plan carries the snapshot's lengths of started shares for the
    checker, the plan in the factory does not (math/05_rescheduling-frozen-part.md section 5)."""
    return len(a) == len(b) and all(_compared(x) == _compared(y) for x, y in zip(a, b, strict=True))


# every field but share_lengths, read from the model so that a new field is compared too
_compared = attrgetter(*(f for f in Assignment.model_fields if f != "share_lengths"))


def _same_breaks(a: Sequence[Break], b: Sequence[Break]) -> bool:
    """Equal breaks in any order (the DES lists the taken ones first)."""
    return sorted((x.worker, x.start) for x in a) == sorted((x.worker, x.start) for x in b)


def _change(before: Sequence[Assignment], after: Sequence[Assignment], snap: Snapshot) -> tuple[int, int, float]:
    """Change of the projected makespan, largest and mean start shift of the operations not started."""
    frozen = {(f.order_id, f.op_id) for f in snap.frozen}
    start_before = {(a.order_id, a.op_id): a.start for a in before}
    shifts = [abs(a.start - start_before[a.order_id, a.op_id]) for a in after if (a.order_id, a.op_id) not in frozen]
    return (max((a.end for a in after), default=0) - max((a.end for a in before), default=0), max(shifts, default=0),
            sum(shifts) / len(shifts) if shifts else 0.0)


def _off_shift(ci: CompiledInstance, a: Assignment) -> int:
    """Minutes of an operation outside the shift, if it has an unattended part (no share spans it whole); else 0."""
    o = ci.op_index[a.order_id, a.op_id]
    if any(sh.kind == "whole" for sh in ci.shares[o]):
        return 0
    return a.end - a.start - working_minutes(ci.calendar, a.start, a.end)


def _working_change(ci: CompiledInstance, before: Sequence[Assignment], after: Sequence[Assignment], snap: Snapshot
                    ) -> tuple[int, int]:
    """Largest start shift in working minutes and largest loss of off-shift minutes over the operations not
    started (math/05 section 3)."""
    if ci.calendar is None:
        raise ValueError("max_work_shift and max_night_loss need a calendar")
    frozen = {(f.order_id, f.op_id) for f in snap.frozen}
    old = {(a.order_id, a.op_id): a for a in before}
    shift = loss = 0
    for a in after:
        if (k := (a.order_id, a.op_id)) in frozen or k not in old:
            continue
        b = old[k]
        shift = max(shift, working_minutes(ci.calendar, min(a.start, b.start), max(a.start, b.start)))
        loss = max(loss, _off_shift(ci, b) - _off_shift(ci, a))
    return shift, loss


def _buffer_loss(ci: CompiledInstance, before: Sequence[Assignment], after: Sequence[Assignment], buffer: int) -> int:
    """Largest growth of the buffer shortfall sh_k = max(0, B - (d^ship_k - C_k)) (math/04 (O7)) from the anchor to
    the repaired plan over the orders on time in the repaired plan (C_k <= d_k); a late order is left to the other
    triggers, its shortfall would drop at the cutoff it misses (math/05 section 3)."""
    if (cal := ci.calendar) is None:
        raise ValueError("max_buffer_loss needs a calendar")
    old, new = _order_ends(ci, before), _order_ends(ci, after)

    def shortfall(d: int, c: int) -> int:
        return max(0, buffer - (max(d, next_cutoff(cal, c)) - c))

    return max((shortfall(d, new[k]) - shortfall(d, old[k]) for k, d in enumerate(ci.due_date)
                if d is not None and new[k] <= d), default=0)


def _tardiness_increase(ci: CompiledInstance, before: Sequence[Assignment], after: Sequence[Assignment]) -> int:
    """Largest growth of an order's missed shipping cutoffs from the anchor to the repaired plan, at least 0 (math/05
    section 3); it covers the orders that become or are late, which `_buffer_loss` leaves out."""
    if (cal := ci.calendar) is None:
        raise ValueError("max_tardiness_increase needs a calendar")
    old, new = _order_ends(ci, before), _order_ends(ci, after)
    return max([0, *(days_late(cal, d, new[k]) - days_late(cal, d, old[k]) for k, d in enumerate(ci.due_date)
                     if d is not None and new[k] > d)])


def _triggers(policy: ReschedulingPolicy, record: dict) -> list[str]:
    """Names of the thresholds the repair exceeded."""
    return [name for name, limit, value in (
        ("makespan", policy.max_makespan_change, abs(record["makespan_deviation"])),
        ("shift", policy.max_shift, record["shift_deviation"]),
        ("mean_shift", policy.max_mean_shift, record["mean_shift_deviation"]),
        ("work_shift", policy.max_work_shift, record.get("work_shift_deviation", 0)),
        ("night_loss", policy.max_night_loss, record.get("night_loss", 0)),
        ("buffer_loss", policy.max_buffer_loss, record.get("buffer_loss", 0)),
        ("tardiness", policy.max_tardiness_increase, record.get("tardiness_increase", 0)),
        ("objective", policy.max_objective_change, abs(record.get("objective_deviation", 0))),
    ) if limit is not None and value > limit]


def _reschedule(
    ci: CompiledInstance, snap: Snapshot, repaired: Sequence[Assignment], repaired_breaks: Sequence[Break],
    policy: ReschedulingPolicy, decisions: list[dict], triggers: list[str],
) -> Plan:
    """Complete rescheduling: the planner's new plan with its breaks, checked against the snapshot. The planner sees
    the breaks of the repaired plan not started yet as `snapshot.planned_breaks` and the triggers as
    `snapshot.triggers`."""
    t0 = time.perf_counter()
    pending = tuple(b for b in repaired_breaks if b not in snap.breaks)
    seen = snap.model_copy(update={"planned_breaks": pending, "triggers": frozenset(triggers)})
    proposed, breaks = policy.planner(ci, seen, repaired)
    info = getattr(policy.planner, "last", None)  # e.g. CP-SAT: status, levels, bound, wall_limited
    planner_time = time.perf_counter() - t0  # wall clock seconds; varies between runs
    if violations := check_schedule(ci, proposed, snap, breaks):
        raise PlanNotExecutable("planner returned an infeasible plan:\n"
                                + "\n".join(f"[{v.constraint}] {v.message}" for v in violations))
    frozen = {(f.order_id, f.op_id) for f in snap.frozen}
    machine_before = {(a.order_id, a.op_id): a.machine for a in repaired}
    free = [a for a in proposed if (a.order_id, a.op_id) not in frozen]
    # operations planned before that run on another machine; arrived ones are inserted, not changed (math/07)
    changed = sum(a.machine != machine_before[a.order_id, a.op_id] for a in free
                  if (a.order_id, a.op_id) in machine_before)
    decisions.append({"t": snap.t, "type": "REPLAN", "triggers": triggers, "changed_assignments": changed,
                      "inserted": sum((a.order_id, a.op_id) not in machine_before for a in free),
                      "makespan_before": max((a.end for a in repaired), default=0),
                      "makespan_after": max((a.end for a in proposed), default=0),
                      "planner_time": planner_time} | ({"planner": info} if info else {})
                     | ({"near_term": near_term_changes(repaired, proposed, frozen, same_time_working_days_later(
                         ci.calendar, snap.t, 1))} if ci.calendar else {}))  # (M11), math/23
    return Plan(proposed, breaks)
