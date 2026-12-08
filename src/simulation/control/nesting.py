"""Nesting during the run (math/33_order-release-interface.md, step B3).

The orders of an experiment are known with acceptance and due date from the start (the generator), but an order
joins the factory only when nesting binds it: at each nesting time the pool (accepted, not yet bound) is released by
the rule of `release.release`. With a norm (N5) the budget is the norm minus the minutes the bound orders still need
on the gated machines minus the reserve for the orders forecast for the next nesting; without one every accepted
order is bound (the reference that must equal the static arrivals). The planning tool never sees the pool.
"""

import re
from collections.abc import Sequence
from itertools import dropwhile, takewhile

from simulation.arrival_generator import ArrivalParams, _nesting_stream, arrival_orders, assemble
from simulation.calendar import day_index, day_start, is_working_day, shift_window
from simulation.carrier_generator import CarrierGeneratorParams, generate_carrier_instance
from simulation.model.compiled import compile_instance
from simulation.model.instance import Calendar, Instance
from simulation.model.schedule import Assignment
from simulation.release import PoolOrder, release
from simulation.sim.snapshot import Snapshot


class Nesting:
    """The release process of one run: which orders are bound so far, and the next nesting time."""

    def __init__(self, params: ArrivalParams):
        self.params = params
        self.data, self.size = arrival_orders(params.model_copy(update={"quota": None}))
        orders = self.data["orders"]
        self.arrival = {o["id"]: 0 for o in orders[:params.backlog]}  # bound orders -> arrival
        self.waiting = [PoolOrder(o["id"], o["accepted"], o["due_date"], i) for i, o in enumerate(orders)
                        if i >= params.backlog]
        self._times = _nesting_stream(params)
        self.next = next(self._times)  # the next nesting time
        # the phantom planner of the run (N6), set by `phantom_planner`: its last phantoms hold the reserve of the
        # capacity signal (N1); None: no phantoms, the forecast is the reserve
        self.phantom_planner = None

    @property
    def done(self) -> bool:
        return not self.waiting

    def instance(self) -> Instance:
        """The orders bound so far, each package nested on its own (math/07, V21)."""
        orders = [o | {"arrival": self.arrival[o["id"]], "release": self.arrival[o["id"]]}
                  for o in self.data["orders"] if o["id"] in self.arrival]
        return assemble(self.params, self.data | {"orders": orders}, self.size)

    def budget(self, t: int, after: int, plan: Sequence[Assignment], snap: Snapshot) -> tuple[float, float] | None:
        """(budget, capacity) in telescopes at nesting time t: the norm (N5) or the capacity signal (N1); None without
        a norm (bind all)."""
        if (norm := self.params.norm) is None:
            return None
        if norm.source == "plan":
            return self._signal(t, after, plan, snap)
        frozen = {(f.order_id, f.op_id): f for f in snap.frozen}
        wip = 0
        for a in plan:  # minutes still to process on the gated machines: planned, or the rest of a running one
            if a.machine in norm.machines:
                f = frozen.get((a.order_id, a.op_id))
                wip += (a.end - a.start) if f is None else max(0, f.end - t) if f.running else 0
        reserve = norm.forecast.get(day_index(self.params.base.calendar, after) % 7, 0.0) * norm.default_load
        capacity = norm.window_days * norm.capacity_per_day - reserve
        per_telescope = norm.default_load / self.params.quota_size
        return (capacity - wip) / per_telescope, capacity / per_telescope

    def _signal(self, t: int, after: int, plan: Sequence[Assignment], snap: Snapshot) -> tuple[float, float]:
        """(N1), user 2026-12-01: the free minutes on the gated machines in the window from today's shift start to the
        shift start `window_days` working days later, read from the current plan (frozen operations at their realized
        or expected times, clipped to the window), minus the reserve: the phantoms of the nesting days after t (today's
        are replaced by the orders bound now), or, if the last plan has none, the forecast of every nesting day after
        t in the window times the default load. Budget at most 0 (only the timing rule binds) if no print run fits in
        a free gap of a printer that starts within a shift before the next nesting `after`."""
        from simulation.control.phantoms import PREFIX, _working_day_end  # here: phantoms imports this module

        norm, cal = self.params.norm, self.params.base.calendar
        lo, hi = day_start(cal, day_index(cal, t)) + cal.shift_start, _working_day_end(cal, t, norm.window_days)
        frozen = {(f.order_id, f.op_id): f for f in snap.frozen}
        real = [(a.machine, f.start, f.end) if (f := frozen.get((a.order_id, a.op_id))) else (a.machine, a.start, a.end)
                for a in plan]
        phantoms = getattr(self.phantom_planner, "phantoms", None) or []
        later = [(a.machine, a.start, a.end) for a in phantoms if int(re.match(rf"{PREFIX}(\d+)", a.order_id)[1]) > t]

        def minutes(ops):
            return sum(max(0, min(e, hi) - max(s, lo)) for m, s, e in ops if m in norm.machines)

        if phantoms:
            reserve = minutes(later)
        else:  # no phantom planner, or its last plan has no phantoms (e.g. the fallback of the inner planner)
            days = takewhile(lambda g: g < hi, dropwhile(lambda g: g <= t, _nesting_stream(self.params)))
            reserve = sum(norm.forecast.get(day_index(cal, g) % 7, 0.0) for g in days) * norm.default_load

        def in_shift(x):  # earliest start >= x within a working day's shift (a worker sets the print up, user 2026-12-01)
            # shortcut: the setup counts as one minute at shift end, no overtime; take the real setup if prints are tight
            return shift_window(cal, x, 1, cal.shift_end)

        def gap(printer):  # a free interval of print_run minutes on the printer that starts in a shift before `after`
            free = t
            for s, e in sorted((s, e) for m, s, e in real + later if m == printer and e > t):
                if (c := in_shift(free)) + norm.print_run <= s:
                    return c < after
                free = max(free, e)
            return in_shift(free) < after

        capacity = norm.window_days * norm.capacity_per_day - reserve
        free = capacity - minutes(real)
        if not any(gap(p) for p in norm.printers):
            free = min(free, 0)
        per_telescope = norm.default_load / self.params.quota_size
        return free / per_telescope, capacity / per_telescope

    def bind(self, t: int, plan: Sequence[Assignment], snap: Snapshot) -> Instance | None:
        """Nesting at t (must be `self.next`): bind orders of the pool; the grown instance, or None if none."""
        if t != self.next:
            raise ValueError(f"nesting at {t}, but the next nesting time is {self.next}")
        after = self.next = next(self._times)
        if not (pool := [o for o in self.waiting if o.accepted <= t]):
            return None
        limits = self.budget(t, after, plan, snap)
        budget, capacity = limits if limits is not None else (None, None)
        bound = set(release(pool, budget, lambda o: self.size[o.id], after, capacity))
        if not bound:
            return None
        self.arrival |= dict.fromkeys(bound, t)
        self.waiting = [o for o in self.waiting if o.id not in bound]
        return self.instance()


def average_daily_capacity(cal: Calendar, longest: int, machines: int = 1, weeks: int = 4,
                           overtime: bool = True) -> float:
    """Capacity of a working day on the gated machines, averaged over `weeks` (user 2026-11-18): a worker starts the
    machine from shift start until the last start at shift end + max overtime (`overtime` False: at shift end, user
    2026-11-26), and the last job may then run for `longest` (the longest operation, or a typical overnight run),
    but not past the next working day's shift start."""
    total, days = 0, 0
    for d in range(weeks * 7):
        if not is_working_day(cal, d):
            continue
        nxt = next(e for e in range(d + 1, d + 8) if is_working_day(cal, e))
        open_end = day_start(cal, d) + cal.shift_end + (cal.max_overtime if overtime else 0)
        total += min(open_end + longest, day_start(cal, nxt) + cal.shift_start) - (day_start(cal, d) + cal.shift_start)
        days += 1
    return machines * total / days


def default_order_load(base: CarrierGeneratorParams, machines: Sequence[str], size: int = 4) -> tuple[int, int]:
    """(minutes on the gated machines, longest operation there) of one order of `size` counted parts nested alone
    (math/33: the load of a default order, with its own carriers and setups)."""
    ci = compile_instance(generate_carrier_instance(base.model_copy(update={
        "n_orders": 1, "count_range": (size, size), "count_lognormal": None, "release_range": (0, 0),
        "due_date_tightness": ()})))
    gated = {ci.machine_index[m] for m in machines}
    times = [min(p for m, p in opts if m in gated) for opts in ci.options if any(m in gated for m, _ in opts)]
    return sum(times), max(times, default=0)

