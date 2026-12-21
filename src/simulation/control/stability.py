"""Plan stability in the rolling plan (math/05 §6, user 2026-11-28): the same rule for every planner.

Two parts, both outside the planner, so CP-SAT, the GA and the rules see the same rule:

- **Frozen horizon:** every operation of the current plan that has not started and starts before the same time of
  day `days` working days later keeps its machine, times and workers (`sim.snapshot.with_frozen_horizon`); with
  `half_shift` (user 2026-12-21) it ends half a shift after t, at the latest at the shift end, and there is none
  outside the regular shift (`half_shift_end`). Operations of p-batch steps (the oven) stay free, so further carriers
  may join a run (with `half_shift` only runs below capacity: a full run is fixed whole), and so does what follows a
  free operation (`frozen_keys`: the dispatcher, and with it the GA, plans forward and cannot keep a fixed successor);
  an s-batch is fixed only with all its members, and gets none, since a further member would lengthen it.
- **Promises:** the first complete rescheduling whose plan holds an order promises it the shipping cutoff it ends
  before, d^pr_k = next_cutoff(C_k); the start plan gives no promise; later plans keep that promise fixed. Missing it is a level of the objective
  (`objectives.promise_tardiness`) below the real tardiness; ending earlier costs nothing.
"""

from collections.abc import Callable, Sequence

from simulation.calendar import day_index, day_start, is_working_day, minute_of_day, next_cutoff
from simulation.check.feasibility import _frozen_worker_time
from simulation.model.compiled import CompiledInstance, batch_key, share_interval
from simulation.model.schedule import Assignment, Plan
from simulation.planners.repair import forced_removals
from simulation.sim.snapshot import Snapshot, with_frozen_horizon


def same_time_working_days_later(cal, t: int, days: int) -> int:
    """The same minute of the day as t on the `days`-th working day after the day of t."""
    d = day_index(cal, t)
    while days:
        d += 1
        days -= is_working_day(cal, d)
    return day_start(cal, d) + minute_of_day(cal, t)


MIN_HORIZON = 30  # minutes, the shortest half-shift horizon inside the regular shift (user 2026-12-21)


def half_shift_end(cal, t: int) -> int:
    """t^fr of the half-shift horizon (user 2026-12-21): half a shift after t, but not past the shift end of t's
    working day, and at least `MIN_HORIZON` minutes (so late in the shift it reaches into the overtime); t itself (no
    horizon) when t is not in a working day's regular shift (overtime, night, weekend)."""
    d, m = day_index(cal, t), minute_of_day(cal, t)
    if not is_working_day(cal, d) or not cal.shift_start <= m < cal.shift_end:
        return t
    return max(t + MIN_HORIZON, min(t + (cal.shift_end - cal.shift_start) // 2, day_start(cal, d) + cal.shift_end))


def order_ends(ci: CompiledInstance, plan: Sequence[Assignment]) -> dict[str, int]:
    """C_k: the end of the last operation serving order k (carrier and run operations included)."""
    ends: dict[str, int] = {}
    for a in plan:
        for k in ci.op_orders[ci.op_index[a.order_id, a.op_id]]:
            ends[ci.order_ids[k]] = max(ends.get(ci.order_ids[k], 0), a.end)
    return ends


def frozen_keys(ci: CompiledInstance, snapshot: Snapshot, current: Sequence[Assignment], until: int,
                blocked: frozenset = frozenset(), full_batches: bool = False) -> set:
    """The operations the horizon fixes: not started, planned to start before `until`, not of a p-batch step (with
    `full_batches`: not of a p-batch run below its capacity; a full run is fixed only with all its carriers), every
    predecessor started or fixed as well (a forward planner, the dispatcher and so the GA, cannot keep a fixed
    successor of an operation it still plans), and an s-batch only with all its members. And only what still fits
    the snapshot: at an arrival the current plan is not repaired, so under disturbances an operation may start before
    t, before the expected end of a started predecessor or inside a started operation's time on its machine, of its
    workers or in a taken break; those stay free (`_fits`). Per machine only the start of its sequence is fixed: an
    operation after a free one on its machine stays free (a run blocks its machine up to its removal, C9)."""
    started = {(f.order_id, f.op_id) for f in snapshot.frozen}
    fits = _fits(ci, snapshot)
    by_key = {(a.order_id, a.op_id): a for a in current}
    members: dict = {}  # batch -> its operations: an s-batch by its id, a p-batch run by its key (C10)

    def batch_of(o: int, a: Assignment):
        return batch_key(ci, o, a) if ci.batch_capacity[o] > 1 else a.batch

    for k, a in by_key.items():
        if (b := batch_of(ci.op_index[k], a)) is not None:
            members.setdefault(b, set()).add(k)

    def open_p_batch(o: int, a: Assignment) -> bool:  # further carriers may join it
        return ci.batch_capacity[o] > 1 and not (full_batches and len(members[batch_of(o, a)]) >= ci.batch_capacity[o])

    on_machine: dict[str, list] = {}
    for k, a in sorted(by_key.items(), key=lambda x: (x[1].start, x[0])):
        if a.machine is not None and k not in started:
            on_machine.setdefault(a.machine, []).append(k)
    blocked = set(blocked)  # free from the start (and what follows them)
    while True:
        keep: set = set()
        for o in ci.topo_order:
            k = ci.op_keys[o]
            a = by_key.get(k)
            if (k in started or k in blocked or a is None or a.start >= until or open_p_batch(o, a)
                    or not all(ci.op_keys[q] in started or ci.op_keys[q] in keep for q in ci.predecessors[o])
                    or not fits(o, a)):
                continue
            keep.add(k)
        partial = {k for k in keep if (b := batch_of(ci.op_index[k], by_key[k])) is not None
                   and not members[b] <= keep | started}
        for ops in on_machine.values():  # per machine only a prefix of its sequence (a run blocks it, C9)
            first_free = next((i for i, k in enumerate(ops) if k not in keep), len(ops))
            partial |= set(ops[first_free:]) & keep
        if not partial:
            return keep
        blocked |= partial  # and, at the next pass, what follows them


def _fits(ci: CompiledInstance, snapshot: Snapshot) -> Callable[[int, Assignment], bool]:
    """Does an assignment of the current plan still fit the started part of the snapshot?"""
    started = {ci.op_index[f.order_id, f.op_id]: f for f in snapshot.frozen}
    machine_busy: dict[str, list[tuple[int, int]]] = {}
    for f in snapshot.frozen:
        if f.machine is not None:
            machine_busy.setdefault(f.machine, []).append((f.start, f.end))
    worker_busy = _frozen_worker_time(ci, snapshot, with_breaks=True)

    def overlaps(intervals, a: int, b: int) -> bool:
        return any(s < b and a < e for s, e in intervals)

    def fits(o: int, a: Assignment) -> bool:
        if a.start < snapshot.t or any(a.start < started[q].end for q in ci.predecessors[o] if q in started):
            return False
        if a.machine is not None and overlaps(machine_busy.get(a.machine, ()), a.start, a.end):
            return False
        return not any(overlaps(worker_busy.get(w, ()), *share_interval(sh, a.start, a.end))
                       for sh, w in zip(ci.shares[o], a.workers, strict=False))

    return fits


def _overlaps_window(cal, day: int, a: int, b: int) -> bool:
    """Does [a, b) meet the break window of the day starting at `day` (earliest start to latest end)?"""
    return a < day + cal.break_latest + cal.break_length and day + cal.break_earliest < b


def with_removals(ci: CompiledInstance, snapshot: Snapshot, current: Sequence[Assignment]) -> Snapshot:
    """The snapshot with every pending removal of a running operation fixed at its forced time (C7^o, computed on this
    snapshot as the checker does) with a worker: the current plan's if free then, else the first free one. The frozen
    horizon adds busy time (the current plan's operations and planned breaks as if taken); a removal left pending
    would be timed against that and could move past what the checker requires, and a successor fixed from the
    current plan would then start before it (math/05 §6)."""
    planned = {ci.op_index[a.order_id, a.op_id]: a for a in current}

    def choose(o: int, free: list[int]) -> int:
        i = next(i for i, sh in enumerate(ci.shares[o]) if sh.kind == "suffix")
        a = planned.get(o)
        w = a.workers[i] if a is not None and i < len(a.workers) else None
        return ci.worker_ids.index(w) if w in ci.worker_ids and ci.worker_ids.index(w) in free else free[0]

    removals = forced_removals(ci, snapshot, choose)
    if not removals:
        return snapshot
    frozen = []
    for f in snapshot.frozen:
        if (r := removals.get(ci.op_index[f.order_id, f.op_id])) is not None:
            i, s, _, z = r
            workers = list(f.workers)
            workers[i] = ci.worker_ids[z]
            n = ci.shares[ci.op_index[f.order_id, f.op_id]][i].length
            f = f.model_copy(update={"workers": tuple(workers), "end": s + n})
        frozen.append(f)
    return snapshot.model_copy(update={"frozen": tuple(frozen)})


def stable_planner(inner: Callable, promises: dict[str, int], days: int = 1, half_shift: bool = False):
    """planner(ci, snapshot, current) -> plan with the frozen horizon of `days` working days (0: none), or with
    `half_shift` of half a shift within the current one and full p-batch runs fixed (user 2026-12-21), around
    `inner`, which plans with an objective over `promises` (`promise_tardiness`); afterwards every order of the
    plan without a promise gets one. `planner.frozen` counts the operations the horizon fixed in the last call,
    `planner.broken` the orders of the plan ending after their promised cutoff."""

    def planner(ci: CompiledInstance, snapshot: Snapshot, current: Sequence[Assignment]) -> Plan:
        cal = ci.calendar
        until = half_shift_end(cal, snapshot.t) if half_shift else same_time_working_days_later(cal, snapshot.t, days)
        if until > snapshot.t:
            snapshot = with_removals(ci, snapshot, current)  # before the horizon, which must not move them
            # a planned break only if it still fits the started part (it may clash with an overrunning share); for
            # one that does not, the worker's shares in that day's break window stay free, so a break fits there
            busy, n = _frozen_worker_time(ci, snapshot), cal.break_length
            fitting, unfit = [], []
            for b in snapshot.planned_breaks:
                clash = any(s < b.start + n and b.start < e for s, e in busy.get(b.worker, ()))
                (fitting if b.start >= snapshot.t and not clash else unfit).append(b)
            windows = {(b.worker, day_start(cal, day_index(cal, b.start))) for b in unfit if b.start < until}
            near = frozenset((a.order_id, a.op_id) for a in current for sh, w in zip(
                ci.shares[ci.op_index[a.order_id, a.op_id]], a.workers, strict=False)
                for z, ds in windows if w == z and _overlaps_window(cal, ds, *share_interval(sh, a.start, a.end)))
            fitting = tuple(fitting)
            keep = frozen_keys(ci, snapshot, current, until, near, full_batches=half_shift)
            free = frozenset((a.order_id, a.op_id) for a in current) - keep
            frozen = with_frozen_horizon(snapshot.model_copy(update={"planned_breaks": fitting}), current, until,
                                         free)
        else:
            frozen = snapshot
        plan = inner(ci, frozen, current)
        planner.last = getattr(inner, "last", None)
        planner.phantoms = getattr(inner, "phantoms", [])
        planner.frozen = len(frozen.frozen) - len(snapshot.frozen)
        ends = order_ends(ci, plan.assignments)
        planner.broken = sum(next_cutoff(cal, e) > promises[k] for k, e in ends.items() if k in promises)
        for k, e in ends.items():
            promises.setdefault(k, next_cutoff(cal, e))
        return plan

    return planner
