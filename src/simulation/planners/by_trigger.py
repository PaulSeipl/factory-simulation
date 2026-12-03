"""One planner for nesting and arrivals, another for reschedulings after a disturbance (math/12, math/14).

The REPLAN record's triggers reach the planner as `Snapshot.triggers` (math/05 section 3). An arrival takes its own
path and comes as {"arrival"} alone; the start plan and calls outside the rescheduling loop carry no triggers.
"""

from collections.abc import Callable, Sequence

from simulation.model.compiled import CompiledInstance
from simulation.model.schedule import Assignment, Plan
from simulation.sim.snapshot import Snapshot

type Planner = Callable[[CompiledInstance, Snapshot, Sequence[Assignment]], Plan]


def disturbed(snapshot: Snapshot) -> bool:
    """A rescheduling after a disturbance: triggers, none of them an arrival (`period` counts as disturbed)."""
    return bool(snapshot.triggers) and "arrival" not in snapshot.triggers


def by_trigger(planned: Planner, triggered: Planner) -> Planner:
    """`triggered` after a disturbance, `planned` otherwise; `last` is the info of the planner that ran."""

    def planner(ci: CompiledInstance, snapshot: Snapshot, current: Sequence[Assignment]) -> Plan:
        chosen = triggered if disturbed(snapshot) else planned
        plan = chosen(ci, snapshot, current)
        planner.last = getattr(chosen, "last", None)
        return plan

    return planner
