"""Phantom (forecast) orders in the plan (math/33 §3, variant with phantoms; user 2026-11-18 and 2026-11-26).

A wrapper around any complete-rescheduling planner (CP-SAT, GA): before each call it adds the orders forecast for
the next nesting days as phantoms, then removes them from the plan it returns. The DES and the checker never see a
phantom; the phantom part of the last plan is kept on the planner (`planner.phantoms`) for display. The hint of the
next call is the current plan of the real orders alone (the phantoms are not repaired with it, see the planner).

Each phantom day is nested on its own with the default carriers (its own plates, its own print run). To keep the
model small, a phantom gets only part of its route:
- its s-batch operations are removed and their predecessors linked to their successors (no s-batch slots);
- of the rest, only the operations that start before the window end in the plan of the phantom day alone (rule
  SPT + ECT, empty shop) are kept;
- the removed remainder becomes a lower bound on the time still needed: the phantom's due date moves earlier by it
  (an order's tardiness with the remainder as a time lag, without the lag as a model element).
"""

import re
from collections.abc import Callable, Sequence
from itertools import islice

from simulation.arrival_generator import _nesting_stream, nth_cutoff
from simulation.calendar import day_index, day_start, is_working_day, next_cutoff
from simulation.carrier_generator import generate_carrier_instance, nest
from simulation.control.nesting import Nesting
from simulation.model.compiled import CompiledInstance, compile_instance
from simulation.model.instance import Instance
from simulation.model.schedule import Assignment, Plan
from simulation.planners.dispatching import dispatch_plan, ect, spt
from simulation.sim.snapshot import Snapshot

PREFIX = "F"  # every owner of a phantom (order, carrier, run) starts with it; real owners start with O or P


def is_phantom(owner_id: str) -> bool:
    return owner_id.startswith(PREFIX)


def _contract(ops: list[dict], drop: set[str]) -> list[dict]:
    """The route without the operations in `drop`, each successor linked to the dropped one's predecessors."""
    preds = {op["id"]: tuple(op["predecessors"]) for op in ops}

    def kept(p: str) -> tuple[str, ...]:
        return (p,) if p not in drop else tuple(q for pp in preds[p] for q in kept(pp))

    return [op | {"predecessors": tuple(dict.fromkeys(q for p in op["predecessors"] for q in kept(p)))}
            for op in ops if op["id"] not in drop]


def _working_day_end(cal, t: int, days: int) -> int:
    """Shift start of the `days`-th working day after the day of t (the window end)."""
    d = day_index(cal, t)
    while days:
        d += 1
        days -= is_working_day(cal, d)
    return day_start(cal, d) + cal.shift_start


type PlanTimes = tuple[dict[str, list[tuple[str, int, int]]], dict[str, int]]


def plan_times(ci: CompiledInstance, plan: Sequence[Assignment]) -> PlanTimes:
    """Per order: (route op id, start, end) of every operation serving it, and its completion."""
    ops: dict[str, list[tuple[str, int, int]]] = {k: [] for k in ci.order_ids}
    end = dict.fromkeys(ci.order_ids, 0)
    for a in plan:
        for k in ci.op_orders[ci.op_index[a.order_id, a.op_id]]:
            ops[ci.order_ids[k]].append((a.op_id.split("/")[0], a.start, a.end))
            end[ci.order_ids[k]] = max(end[ci.order_ids[k]], a.end)
    return ops, end


class PhantomDay:
    """The phantoms of one nesting time: order data (full route), carriers and runs, and the plan of the day alone
    (rule SPT + ECT, empty shop), from which truncation and due-date shift are read."""

    def __init__(self, nesting: Nesting, t: int, sizes: Sequence[int]):
        params = nesting.params
        base, cal = params.base, params.base.calendar
        gen = generate_carrier_instance(base.model_copy(update={"n_orders": len(sizes), "sizes": tuple(sizes)}))
        acc = day_start(cal, day_index(cal, t)) + cal.shift_start  # as the scripted days: accepted at shift start
        due = nth_cutoff(cal, acc, params.due_working_days)
        self.t, self.cal, self.orders = t, cal, []
        self._s_batch = set(gen.s_batch_steps)
        for i, o in enumerate(gen.model_dump()["orders"], start=1):
            self.orders.append(o | {"id": f"{PREFIX}{t}_{i}", "accepted": acc, "arrival": t, "release": t,
                                    "due_date": due})
        self.carriers, self.runs = nest([o | {"size": n} for o, n in zip(self.orders, sizes, strict=True)], base,
                                        prefix=f"{PREFIX}{t}")
        alone = Instance.model_validate(gen.model_dump() | {"orders": self.orders, "carriers": self.carriers,
                                                            "runs": self.runs, "name": f"phantoms-{t}"})
        ci = compile_instance(alone)
        self.alone = plan_times(ci, dispatch_plan(ci, spt, ect).assignments)

    def truncated(self, window_end: int, times: "PlanTimes | None" = None) -> list[dict]:
        """The orders with the operations that start before `window_end` in a plan (`times`; default the plan alone,
        an empty shop), without the s-batch operations, and the due date moved earlier by the rest of that plan.
        Every carrier chain must keep its forming operation and one more (V14: a chain runs from form to separate;
        its last kept operation becomes the separating one), else the day is left out (only data preparation would
        remain): an empty list."""
        op_times, order_end = times or self.alone
        out = []
        for o in self.orders:
            starts = {r: s for r, s, _ in op_times[o["id"]]}
            route = _contract(o["operations"], {op["id"] for op in o["operations"] if op["step"] in self._s_batch})
            keep = {op["id"] for op in route if starts[op["id"]] < window_end}
            role = {}
            for chain in _chains(route):
                if chain[0] not in keep:
                    return []
                n = max(2, sum(r in keep for r in chain))
                keep |= set(chain[:n])
                if n < len(chain):
                    role[chain[n - 1]] = "separate"
            done = max(e for r, _, e in op_times[o["id"]] if r in keep)
            ops = [op | ({"role": role[op["id"]]} if op["id"] in role else {}) for op in
                   _contract(route, {op["id"] for op in route} - keep)]
            # the due date of the kept part: the first cutoff at or after due - rest (a due date must be a cutoff,
            # V11); against the rest as a time lag this is lenient by less than a day (the lag shifts every counted
            # cutoff, the rounding only the first). Not before the release (V10): in a loaded shop the rest can exceed
            # due - release (smoke run 2026-11-30, load 95 %); the phantom is then late at its first cutoff
            rest = order_end[o["id"]] - done
            due = next_cutoff(self.cal, max(o["due_date"] - rest, o["release"]))
            out.append(o | {"operations": ops, "due_date": due})
        return out


def _chains(ops: list[dict]) -> list[list[str]]:
    """The carrier chains of a route (op IDs from form to separate), one per carried part type."""
    out = []
    for kind in dict.fromkeys(op["carries"] for op in ops if op["scope"] == "carrier"):
        chain = {op["id"]: op for op in ops if op["scope"] == "carrier" and op["carries"] == kind}
        nxt = {p: j for j, op in chain.items() for p in op["predecessors"] if p in chain}
        ids = [next(j for j, op in chain.items() if op["role"] == "form")]
        while ids[-1] in nxt:
            ids.append(nxt[ids[-1]])
        out.append(ids)
    return out

def _grown(real: Instance, days: Sequence[tuple["PhantomDay", list[dict]]]) -> Instance:
    """The real instance with the given phantom orders of each day (and the carriers and runs holding them)."""
    data, orders, carriers, runs = real.model_dump(), [], [], []
    for day, part in days:
        ids = {o["id"] for o in part}
        orders += part
        carriers += [c for c in day.carriers if c["parts"][0][0] in ids]
        runs += day.runs
    return Instance.model_validate(data | {"orders": [*data["orders"], *orders],
                                           "carriers": [*data["carriers"], *carriers],
                                           "runs": [*data["runs"], *runs]})


def phantom_planner(inner: Callable, nesting: Nesting, forecast: dict[int, Sequence[int]], days: int = 4,
                    window: int = 5, truncation: str = "empty"):
    """planner(ci, snapshot, current) -> Plan of the real orders, planned by `inner` together with the phantoms of
    the next `days` nesting times. `forecast`: weekday of the nesting -> sizes of the orders expected (Fidentis; not
    the real future orders, which the planning tool does not know). `window`: working days from the call to the
    window end of the truncation. `truncation`: the plan the cut is read from: "empty" the plan of each phantom day
    alone; "loaded" (user 2026-11-26, to compare) one rule plan per call of the real orders from the snapshot and
    every phantom day with its full route, so a phantom waits behind the work in progress and the earlier phantoms."""
    if truncation not in ("empty", "loaded"):
        raise ValueError(f"truncation must be 'empty' or 'loaded', got {truncation!r}")
    cache: dict[int, PhantomDay] = {}

    def planner(ci: CompiledInstance, snapshot: Snapshot, current: Sequence[Assignment]) -> Plan:
        cal, t = nesting.params.base.calendar, snapshot.t
        real = nesting.instance()
        if {o.id for o in real.orders} != set(ci.order_ids):
            raise ValueError("phantom_planner: the instance differs from the orders nesting has bound")
        end, upcoming = _working_day_end(cal, t, window), []
        for tn in islice((tn for tn in _nesting_stream(nesting.params) if tn > t), days):
            if sizes := forecast.get(day_index(cal, tn) % 7):
                upcoming.append(cache[tn] if tn in cache else cache.setdefault(tn, PhantomDay(nesting, tn, sizes)))
        times = None
        if truncation == "loaded" and upcoming:
            full = compile_instance(_grown(real, [(day, day.orders) for day in upcoming]))
            times = plan_times(full, dispatch_plan(full, spt, ect, snapshot).assignments)
        parts = [(day, part) for day in upcoming if (part := day.truncated(end, times))]
        if not parts:
            planner.phantoms = []
            plan = inner(ci, snapshot, current)
            planner.last = getattr(inner, "last", None)
            return plan
        grown = _grown(real, parts)
        ci_all = compile_instance(grown)
        # the hint is the current plan of the real orders alone (2026-11-30, protocol 145): the phantoms of the last
        # plan were not repaired with it, so after a disturbance they overlapped the shifted real operations and the
        # hint completion was INFEASIBLE; the completion (CP-SAT) or the encoding (GA) places the phantoms itself
        plan = inner(ci_all, snapshot, current)
        planner.last = getattr(inner, "last", None)
        if (planner.last or {}).get("status") == "FALLBACK":
            # the inner planner gave up and planned by the rule, which treats the phantoms as real orders and lets
            # them push real ones back (2026-11-26): the rule plan of the real orders alone
            planner.phantoms = []
            return dispatch_plan(ci, spt, ect, snapshot)
        planner.phantoms = [a for a in plan.assignments if is_phantom(a.order_id)]
        return Plan([a for a in plan.assignments if not is_phantom(a.order_id)], plan.breaks)

    planner.phantoms = []
    nesting.phantom_planner = planner  # the reserve of the capacity signal (N1) is read from its last phantoms
    return planner



_OWNER = re.compile(rf"{PREFIX}(\d+)(C|B|_)(\d+)$")


def phantom_symmetry(ci: CompiledInstance) -> list[tuple[int, int]]:
    """(a, b) with S_a <= S_b for identical phantoms (math/33 lever 8): of two carriers of one phantom day with the
    same operations, durations and orders' due dates, the first operation of the lower-numbered one starts first;
    likewise for two orders on the same carriers. The phantoms of a day are interchangeable, so every plan has a
    mirror image that meets these constraints (plates swapped with their orders keep the order within each plate)."""
    ops: dict[str, list[int]] = {}
    for o in ci.topo_order:
        if _OWNER.match(owner := ci.op_keys[o][0]):
            ops.setdefault(owner, []).append(o)
    served = {k: frozenset(ci.op_keys[o][0] for o in range(ci.n_ops) if k in ci.op_orders[o]
                           and ci.op_keys[o][0] != ci.order_ids[k]) for k in range(len(ci.order_ids))}

    def signature(owner: str) -> tuple:
        first = ops[owner][0]
        orders = sorted({ci.due_date[k] for o in ops[owner] for k in ci.op_orders[o]}, key=str)
        extra = served[ci.order_ids.index(owner)] if owner in ci.order_ids else ()
        return (tuple((ci.op_keys[o][1], ci.options[o], ci.fixed_duration[o], ci.shares[o], ci.release[o])
                      for o in ops[owner]), tuple(orders), extra, ci.op_keys[first][1])

    groups: dict[tuple[str, str], list[tuple[int, str]]] = {}
    for owner in ops:
        t, kind, j = _OWNER.match(owner).groups()
        groups.setdefault((t, kind), []).append((int(j), owner))
    pairs = []
    for members in groups.values():
        members.sort()
        for (_, a), (_, b) in zip(members, members[1:], strict=False):
            if signature(a) == signature(b):
                pairs.append((ops[a][0], ops[b][0]))
    return pairs
