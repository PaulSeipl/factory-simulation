"""Phantom orders (slice 8, task 8.3): capacity held for the orders expected to arrive on the next working day.

The MES's `GET /planning/forecast` gives the mean arrivals per ISO weekday, the median lead time and a template
order of the default size (as the problem export shows a new order: per-order keys, no plate, no blank). The bridge
adds round(mean of the next working day's weekday) clones of the template to the problem, before the assumed plates
(`assumed.assume_plates`), so each phantom gets its own placeholder plate and, as every order before its
DATA_PREP_PRIMARY, its own blank (`instance._blanks`).

- The next working day: the first day after today (factory time zone, the problem's `as_of`) on which a worker works.
- Ids `uuid5(day, index)`: the same phantoms on every refresh of a day, so they change the set of operations once a
  day (a complete rescheduling, slice 8.1), not on every step.
- Released at that day's start (`day_start`), due `lead_days` calendar days later (None: no due date).

Not the thesis phantom variant (math/33 §3): phantoms are plain orders here, `src/simulation` does not know them.
They are published under `forecast:<id>:<task>` (`forecast_keys`, task 8.4): the MES has no such order and shows
the steps as a forecast in the planning Gantt.
"""

import math
from datetime import date, datetime, timedelta
from uuid import NAMESPACE_URL, UUID, uuid5
from zoneinfo import ZoneInfo

from mes_bridge.api import ForecastOut, ProblemOrderOut, ProblemOut, ScheduleStepIn

_NS = uuid5(NAMESPACE_URL, "mes-bridge/phantom")


def phantom_id(day: date, index: int) -> UUID:
    return uuid5(_NS, f"{day.isoformat()}:{index}")


def next_working_day(problem: ProblemOut) -> date | None:
    """The first day after the problem's today on which any worker works; None without workdays."""
    tz = ZoneInfo(problem.instance.calendar.time_zone)
    workdays = {d for w in problem.instance.workers for d in w.workdays}
    today = problem.as_of.astimezone(tz).date()
    return next((today + timedelta(k) for k in range(1, 8) if (today + timedelta(k)).isoweekday() in workdays), None)


def add_phantoms(problem: ProblemOut, forecast: ForecastOut) -> ProblemOut:
    """The problem with the next working day's phantom orders (unchanged without a template or arrivals)."""
    template, day = forecast.template, next_working_day(problem)
    if template is None or day is None:
        return problem
    count = math.floor(forecast.arrivals_per_weekday[day.isoweekday() - 1] + 0.5)  # half up: 0.5 is one order
    if not count:
        return problem
    inst = problem.instance
    release = datetime.combine(day, inst.calendar.day_start, ZoneInfo(inst.calendar.time_zone))
    due = day + timedelta(days=forecast.lead_days) if forecast.lead_days is not None else None
    old = str(template.order_id)
    orders, parts, operations = list(inst.orders), list(inst.parts), list(inst.operations)
    for i in range(count):
        oid = phantom_id(day, i)
        new = str(oid)
        orders.append(ProblemOrderOut(id=oid, short_id=f"F{day:%m%d}-{i + 1}", due_date=due, arrival=release))
        parts += [p.model_copy(update={"id": uuid5(oid, str(p.id)), "order_id": oid}) for p in template.parts]
        operations += [
            o.model_copy(
                update={
                    "key": o.key.replace(old, new),
                    "order_ids": [oid],
                    "predecessors": [d.replace(old, new) for d in o.predecessors],
                }
            )
            for o in template.operations
        ]
    return problem.model_copy(
        update={"instance": inst.model_copy(update={"orders": orders, "parts": parts, "operations": operations})}
    )


def phantom_ids(problem: ProblemOut, mes: ProblemOut) -> set[UUID]:
    """The orders `add_phantoms` added to the MES's problem `mes`."""
    return {o.id for o in problem.instance.orders} - {o.id for o in mes.instance.orders}


def forecast_keys(steps: list[ScheduleStepIn], phantoms: set[UUID]) -> list[ScheduleStepIn]:
    """The phantoms' steps under `forecast:<id>:<task>` instead of their order key (every phantom step is an order
    key once published: a phantom's assumed plate and print are its own, `assumed.publish_keys`)."""
    out = []
    for s in steps:
        kind, _, rest = s.key.partition(":")
        if kind == "order" and UUID(rest.partition(":")[0]) in phantoms:
            s = s.model_copy(update={"key": f"forecast:{rest}"})
        out.append(s)
    return out
