"""Triggers in working time (math/05_rescheduling-frozen-part.md section 3, user 2026-11-29): the start shift in
working minutes and the lost off-shift minutes of an unattended run.

toy-workers: t = 0 is Monday 08:00, shift 08:00-17:30 (t = 0 .. 570), Tuesday 08:00 is t = 1440. k1/print has only
a prefix share (its main part runs unattended), k1/pack a whole share.
"""

import json
from pathlib import Path
from types import SimpleNamespace

import pytest
from pydantic import ValidationError
from test_rescheduling import TOY as NO_CALENDAR

from simulation.calendar import working_minutes
from simulation.control.rescheduling import (
    Anchor,
    ReschedulingPolicy,
    _buffer_loss,
    _tardiness_increase,
    _working_change,
    adapt_plan,
    execute,
)
from simulation.experiment import PolicyConfig
from simulation.model.compiled import compile_instance
from simulation.model.instance import Instance
from simulation.model.schedule import Assignment
from simulation.planners.dispatching import dispatch_plan, dispatch_planner, spt
from simulation.sim.scenario import sample_scenario

DATA = json.loads((Path(__file__).parents[1] / "data" / "instances" / "toy-workers.json").read_text())
TOY = compile_instance(Instance.model_validate(DATA))


def at(op, start, end):
    return Assignment(order_id="k1", op_id=op, machine="P" if op == "print" else None, start=start, end=end,
                      workers=("A",))


def test_working_minutes_by_hand():
    cal = TOY.calendar
    assert working_minutes(cal, 480, 1500) == 90 + 60  # Monday 16:00-17:30 and Tuesday 08:00-09:00
    assert working_minutes(cal, 540, 600) == 30  # 17:00-18:00: half of it after the shift
    assert working_minutes(cal, 570, 1440) == 0  # the night
    assert working_minutes(cal, 100, 100) == 0


def test_move_over_the_night_counts_working_minutes_and_the_lost_night():
    snap = SimpleNamespace(frozen=())  # only the frozen part is read
    # print 17:00-18:00 (30 min unattended after the shift) moves to Tuesday 08:00-09:00: 30 shift minutes, 30 lost
    assert _working_change(TOY, [at("print", 540, 600)], [at("print", 1440, 1500)], snap) == (30, 30)
    # the same move of an operation without an unattended part (whole share): no lost night
    assert _working_change(TOY, [at("pack", 540, 600)], [at("pack", 1440, 1500)], snap) == (30, 0)
    # gaining night time is no loss
    assert _working_change(TOY, [at("print", 1440, 1500)], [at("print", 540, 600)], snap) == (30, 0)


def test_working_triggers_need_a_calendar():
    plan = [at("print", 0, 60)]
    with pytest.raises(ValueError, match="need a calendar"):
        _working_change(NO_CALENDAR, plan, plan, SimpleNamespace(frozen=()))


def test_work_shift_trigger_fires_under_disturbances():
    start = dispatch_plan(TOY, spt)
    sc = sample_scenario(Instance.model_validate(DATA), sigma=0.6, seed=1, q=1.0)
    result = execute(TOY, start.assignments, sc, ReschedulingPolicy(dispatch_planner(spt), max_work_shift=0),
                     start.breaks)
    assert any("work_shift" in d["triggers"] for d in result.decisions if d["type"] == "REPLAN")


@pytest.mark.parametrize("field", ["max_work_shift", "max_night_loss", "max_buffer_loss",
                                   "max_tardiness_increase"])
def test_negative_thresholds_rejected(field):
    with pytest.raises(ValidationError):
        PolicyConfig(planner="rule", **{field: -1})


def test_early_finish_must_be_positive():
    with pytest.raises(ValidationError):
        PolicyConfig(planner="rule", early_finish=0)


def test_planner_sees_the_triggers_in_the_snapshot():
    start, seen = dispatch_plan(TOY, spt), []
    inner = dispatch_planner(spt)

    def spy(ci, snap, current):
        seen.append(snap.triggers)
        return inner(ci, snap, current)

    sc = sample_scenario(Instance.model_validate(DATA), sigma=0.6, seed=1, q=1.0)
    execute(TOY, start.assignments, sc, ReschedulingPolicy(spy, max_work_shift=0), start.breaks)
    assert seen and all("work_shift" in t for t in seen)


def pack(order, end):
    return Assignment(order_id=order, op_id="pack", machine=None, start=end - 20, end=end, workers=("B",))


def test_buffer_loss_by_hand():
    # both orders due at the cutoff Monday 12:00 (t = 240), buffer B = 120: k1 ending at 150 lacks 30 of its
    # buffer, at 200 it lacks 80: a loss of 50; k2 keeps its end (no loss)
    anchor = [pack("k1", 150), pack("k2", 110)]
    assert _buffer_loss(TOY, anchor, [pack("k1", 200), pack("k2", 110)], 120) == 50
    # one-sided: a gain is no loss
    assert _buffer_loss(TOY, anchor, [pack("k1", 100), pack("k2", 110)], 120) == 0
    # k1 late (ends after its due date): left to the other triggers, although its shortfall would drop
    assert _buffer_loss(TOY, anchor, [pack("k1", 300), pack("k2", 110)], 120) == 0


def test_buffer_loss_needs_its_buffer():
    with pytest.raises(ValueError, match="together"):
        ReschedulingPolicy(max_buffer_loss=60)
    with pytest.raises(ValueError, match="together"):
        ReschedulingPolicy(buffer=120)
    with pytest.raises(ValueError, match="buffer must lie"):
        ReschedulingPolicy(max_buffer_loss=60, buffer=0)


def test_buffer_loss_needs_a_calendar():
    plan = [Assignment(order_id=a.order_id, op_id=a.op_id, machine=a.machine, start=a.start, end=a.end)
            for a in dispatch_plan(NO_CALENDAR, spt).assignments]
    with pytest.raises(ValueError, match="needs a calendar"):
        _buffer_loss(NO_CALENDAR, plan, plan, 120)


def test_tardiness_increase_by_hand():
    # both orders due Monday 12:00 (t = 240); the next cutoff is Tuesday 12:00 (t = 1680)
    anchor = [pack("k1", 200), pack("k2", 110)]
    late = [pack("k1", 250), pack("k2", 110)]
    # k1 had 40 minutes of buffer and misses Monday's cutoff: 0 -> 1, where the buffer trigger sees nothing
    assert _tardiness_increase(TOY, anchor, late) == 1
    assert _buffer_loss(TOY, anchor, late, 120) == 0
    assert _tardiness_increase(TOY, late, [pack("k1", 400), pack("k2", 110)]) == 0  # later, still Tuesday's cutoff
    assert _tardiness_increase(TOY, late, [pack("k1", 1700), pack("k2", 110)]) == 1  # 1 -> 2
    assert _tardiness_increase(TOY, late, anchor) == 0  # 1 -> 0: a gain
    # per order: k1's gain does not hide k2's loss
    assert _tardiness_increase(TOY, late, [pack("k1", 200), pack("k2", 250)]) == 1


def test_tardiness_trigger_fires_once_per_increase(monkeypatch):
    """`adapt_plan` with the repair replaced by given plans and a planner that changes nothing: k1's end goes 200 ->
    250 (0 -> 1 missed cutoff) -> 300 (still 1) -> 1700 (1 -> 2) -> 100 (gain)."""
    import simulation.control.rescheduling as rs

    class Shop:
        plan, t = [pack("k1", 200), pack("k2", 110)], 0

        def snapshot(self):
            return SimpleNamespace(t=self.t, frozen=())

        def current_plan(self):
            return self.plan

        def current_breaks(self):
            return ()

        def update_plan(self, plan, _breaks=None):
            self.plan = plan

    def reschedule(_ci, _snap, repaired, breaks, _policy, _decisions, triggers):
        fired.append(triggers)
        return repaired, breaks

    fired, shop = [], Shop()
    policy = ReschedulingPolicy(planner=lambda *_: None, max_tardiness_increase=0, max_buffer_loss=60, buffer=120)
    monkeypatch.setattr(rs, "_unaffected", lambda *_: False)
    monkeypatch.setattr(rs, "_reschedule", reschedule)
    anchor, seen = Anchor(shop.plan, 0), []
    for t, end in enumerate((250, 300, 1700, 100), start=1):
        shop.t = t
        monkeypatch.setattr(rs, "repair_plan", lambda *_, end=end, **__: ([pack("k1", end), pack("k2", 110)], ()))
        anchor = adapt_plan(TOY, shop, policy, [], anchor)
        seen.append(len(fired))
    assert fired == [["tardiness"], ["tardiness"]] and seen == [1, 1, 2, 2]


def test_tardiness_trigger_rejects_bad_settings():
    with pytest.raises(ValueError, match="non-negative"):
        ReschedulingPolicy(max_tardiness_increase=-1)
    plan = [Assignment(order_id=a.order_id, op_id=a.op_id, machine=a.machine, start=a.start, end=a.end)
            for a in dispatch_plan(NO_CALENDAR, spt).assignments]
    with pytest.raises(ValueError, match="needs a calendar"):
        _tardiness_increase(NO_CALENDAR, plan, plan)


def test_every_rescheduling_records_its_near_term_changes():
    """(M11, math/23) in the plan of every run, not only in the ablation's recorder: per REPLAN against the repaired
    plan, summed in the run row."""
    from simulation.metrics import run_metrics

    start = dispatch_plan(TOY, spt)
    sc = sample_scenario(Instance.model_validate(DATA), sigma=0.6, seed=1, q=1.0)
    result = execute(TOY, start.assignments, sc, ReschedulingPolicy(dispatch_planner(spt), max_work_shift=0),
                     start.breaks, keep_history=True)
    replans = [d for d in result.decisions if d["type"] == "REPLAN"]
    assert replans and all(set(d["near_term"]) == {"near", "changed", "changed_machine", "changed_start",
                                                   "changed_workers"} for d in replans)
    assert any("near_term" in r for r in result.history if r["type"] == "REPLAN")  # in the plan history too
    row = run_metrics(TOY, start.assignments, result)
    assert row["near_term_near"] == sum(d["near_term"]["near"] for d in replans)
    assert row["near_term_changed"] == sum(d["near_term"]["changed"] for d in replans)
    assert 0 <= row["near_term_share"] <= 1
