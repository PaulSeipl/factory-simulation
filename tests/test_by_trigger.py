"""Planner choice by the REPLAN triggers (planners/by_trigger.py)."""

from types import SimpleNamespace

import pytest

from simulation.planners.by_trigger import by_trigger


def named(name):
    def planner(_ci, _snapshot, _current):
        planner.last = {"name": name}
        return name

    return planner


@pytest.mark.parametrize(("triggers", "expected"), [
    (frozenset(), "planned"),  # start plan, calls outside the rescheduling loop
    (frozenset({"arrival"}), "planned"),  # nesting and arrivals
    (frozenset({"work_shift"}), "triggered"),
    (frozenset({"night_loss", "objective"}), "triggered"),
    (frozenset({"period"}), "triggered"),
])
def test_triggers_pick_the_planner(triggers, expected):
    planner = by_trigger(named("planned"), named("triggered"))
    assert planner(None, SimpleNamespace(triggers=triggers), []) == expected
    assert planner.last == {"name": expected}
