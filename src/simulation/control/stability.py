"""Plan stability in the rolling plan (math/05 §6, user 2026-11-28): the same rule for every planner.

Two parts, both outside the planner, so CP-SAT, the GA and the rules see the same rule:

- **Frozen horizon:** every operation of the current plan that has not started and starts before the same time of
  day `days` working days later keeps its machine, times and workers (`sim.snapshot.with_frozen_horizon`).
  Operations of p-batch steps (the oven) stay free, so further carriers may join a run, and so does what follows a
  free operation (`frozen_keys`: the dispatcher, and with it the GA, plans forward and cannot keep a fixed successor);
  an s-batch is fixed only with all its members, and gets none, since a further member would lengthen it.
- **Promises:** the first plan that holds an order promises it the shipping cutoff it ends before,
  d^pr_k = next_cutoff(C_k); later plans keep that promise fixed. Missing it is a level of the objective
  (`objectives.promise_tardiness`) below the real tardiness; ending earlier costs nothing.
"""

from collections.abc import Callable, Sequence

from simulation.calendar import day_index, day_start, is_working_day, minute_of_day, next_cutoff
from simulation.model.compiled import CompiledInstance
from simulation.model.schedule import Assignment, Plan
from simulation.sim.snapshot import Snapshot, with_frozen_horizon


def same_time_working_days_later(cal, t: int, days: int) -> int:
    """The same minute of the day as t on the `days`-th working day after the day of t."""
    d = day_index(cal, t)
    while days:
        d += 1
        days -= is_working_day(cal, d)
    return day_start(cal, d) + minute_of_day(cal, t)


def order_ends(ci: CompiledInstance, plan: Sequence[Assignment]) -> dict[str, int]:
    """C_k: the end of the last operation serving order k (carrier and run operations included)."""
    ends: dict[str, int] = {}
    for a in plan:
        for k in ci.op_orders[ci.op_index[a.order_id, a.op_id]]:
            ends[ci.order_ids[k]] = max(ends.get(ci.order_ids[k], 0), a.end)
    return ends


def frozen_keys(ci: CompiledInstance, snapshot: Snapshot, current: Sequence[Assignment], until: int) -> set:
    """The operations the horizon fixes: not started, planned to start before `until`, not of a p-batch step, every
    predecessor started or fixed as well (a forward planner, the dispatcher and so the GA, cannot keep a fixed
    successor of an operation it still plans), and an s-batch only with all its members."""
    started = {(f.order_id, f.op_id) for f in snapshot.frozen}
    by_key = {(a.order_id, a.op_id): a for a in current}
    members: dict[str, set] = {}
    for k, a in by_key.items():
        if a.batch is not None:
            members.setdefault(a.batch, set()).add(k)
    blocked: set = set()
    while True:
        keep: set = set()
        for o in ci.topo_order:
            k = ci.op_keys[o]
            a = by_key.get(k)
            if (k in started or k in blocked or a is None or a.start >= until or ci.batch_capacity[o] > 1
                    or not all(ci.op_keys[q] in started or ci.op_keys[q] in keep for q in ci.predecessors[o])):
                continue
            keep.add(k)
        partial = {k for k in keep if (b := by_key[k].batch) is not None and not members[b] <= keep | started}
        if not partial:
            return keep
        blocked |= partial  # and, at the next pass, what follows them


def stable_planner(inner: Callable, promises: dict[str, int], days: int = 1):
    """planner(ci, snapshot, current) -> plan with the frozen horizon of `days` working days (0: none) around
    `inner`, which plans with an objective over `promises` (`promise_tardiness`); afterwards every order of the
    plan without a promise gets one. `planner.frozen` counts the operations the horizon fixed in the last call,
    `planner.broken` the orders of the plan ending after their promised cutoff."""

    def planner(ci: CompiledInstance, snapshot: Snapshot, current: Sequence[Assignment]) -> Plan:
        cal = ci.calendar
        if days:
            until = same_time_working_days_later(cal, snapshot.t, days)
            keep = frozen_keys(ci, snapshot, current, until)
            free = frozenset((a.order_id, a.op_id) for a in current) - keep
            frozen = with_frozen_horizon(snapshot, current, until, free)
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
