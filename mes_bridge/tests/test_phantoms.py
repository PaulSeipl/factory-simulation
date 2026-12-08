"""Phantom orders from the MES forecast (slice 8, task 8.3).

The template is the un-nested order `a31c7e44` of `problem_planned_flow.json` under a template id: the shape the MES
forecast sends (per-order keys, no plate, no blank). The recording is a Tuesday (2026-11-24), the workers work
Monday to Friday, so the next working day is Wednesday 2026-11-25.
"""

import json
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from fake_mes import FakeMes
from simulation.planners.dispatching import dispatch_planner, spt
from test_proposals import _worker
from test_runner import DATA, POLICY

from mes_bridge.api import ForecastOut, ProblemOut
from mes_bridge.assumed import assume_plates
from mes_bridge.client import MesClient
from mes_bridge.config import SolverConfig
from mes_bridge.factory import MesFactory
from mes_bridge.instance import _blanks, build_instance, epoch_of
from mes_bridge.phantoms import add_phantoms, next_working_day, phantom_id
from mes_bridge.runner import Runner

TEMPLATE = "0b4c8a3e-6f0e-5d55-9a3c-2f1e7d9b4a10"
WEDNESDAY = date(2026, 11, 25)
BERLIN = ZoneInfo("Europe/Berlin")


def _raw() -> dict:
    return json.loads((DATA / "problem_planned_flow.json").read_text(encoding="utf-8"))


def _forecast(raw: dict, wednesday: float, lead: int | None = 7) -> dict:
    inst = raw["instance"]
    o = next(x["id"] for x in inst["orders"] if x["short_id"] == "a31c7e44")
    template = {
        "order_id": o,
        "parts": [p for p in inst["parts"] if p["order_id"] == o],
        "operations": [x for x in inst["operations"] if x["order_ids"] == [o]],
    }
    means = [0.0] * 7
    means[2] = wednesday
    return {
        "as_of": raw["as_of"],
        "window_start": "2026-10-25",
        "window_end": "2026-11-24",
        "orders": 12,
        "arrivals_per_weekday": means,
        "telescopes_per_order": 4,
        "lead_days": lead,
        "template": json.loads(json.dumps(template).replace(o, TEMPLATE)),
    }


def _phantoms(problem: ProblemOut) -> list:
    return [o for o in problem.instance.orders if o.short_id.startswith("F")]


def test_the_next_working_days_mean_rounded_half_up_gives_its_phantoms():
    raw = _raw()
    problem = ProblemOut.model_validate(raw)
    out = add_phantoms(problem, ForecastOut.model_validate(_forecast(raw, 1.5)))
    phantoms = _phantoms(out)
    assert [p.id for p in phantoms] == [phantom_id(WEDNESDAY, 0), phantom_id(WEDNESDAY, 1)]
    assert {p.arrival for p in phantoms} == {datetime(2026, 11, 25, 8, tzinfo=BERLIN)}  # the day's start
    assert {p.due_date for p in phantoms} == {date(2026, 12, 2)}
    template = ForecastOut.model_validate(_forecast(raw, 1.5)).template
    for p in phantoms:
        mine = [o for o in out.instance.operations if o.order_ids == [p.id]]
        assert len(mine) == len(template.operations)
        assert all(o.key.startswith(f"order:{p.id}:") for o in mine)
        assert all(d.startswith(f"order:{p.id}:") for o in mine for d in o.predecessors)
        assert len([x for x in out.instance.parts if x.order_id == p.id]) == len(template.parts)
    assert TEMPLATE not in out.model_dump_json()
    # the same day gives the same phantoms; below a half, none
    assert add_phantoms(problem, ForecastOut.model_validate(_forecast(raw, 1.5))) == out
    assert add_phantoms(problem, ForecastOut.model_validate(_forecast(raw, 0.4))) is problem


def test_a_friday_plans_the_phantoms_of_monday():
    raw = _raw()
    raw["as_of"] = "2026-11-27T15:00:00Z"
    assert next_working_day(ProblemOut.model_validate(raw)) == date(2026, 11, 30)


def test_each_phantom_gets_its_own_plate_and_blank_and_the_instance_builds():
    raw = _raw()
    problem = ProblemOut.model_validate(raw)
    out, _ = assume_plates(add_phantoms(problem, ForecastOut.model_validate(_forecast(raw, 2, lead=None))))
    for p in _phantoms(out):
        assert p.due_date is None
        secondary = {x.id for x in out.instance.parts if x.order_id == p.id and x.part_type == "SECONDARY"}
        plates = [c for c in out.instance.carriers if secondary & set(c.part_ids)]
        assert len(plates) == 1 and set(plates[0].part_ids) == secondary
        primary = {x.id for x in out.instance.parts if x.order_id == p.id and x.part_type == "PRIMARY"}
        assert primary and any(set(ps) == primary for ps in _blanks(out.instance).values())
    instance = build_instance(out, epoch=epoch_of(problem.as_of, BERLIN))
    released = {o.id: o.release for o in instance.orders}
    epoch = epoch_of(problem.as_of, BERLIN)
    start = datetime(2026, 11, 25, 8, tzinfo=BERLIN)
    assert released[str(phantom_id(WEDNESDAY, 0))] == int((start - epoch).total_seconds() // 60)


def _factory(raw: dict) -> tuple[FakeMes, Runner, datetime]:
    fake = FakeMes(raw)
    fake.forecast = _forecast(raw, 1)
    client = MesClient(fake)
    client.login("scheduler", "pw")
    now = datetime.fromisoformat(raw["as_of"])
    factory = MesFactory(client, epoch=epoch_of(now, BERLIN), clock=lambda: now, phantoms=True)
    return fake, Runner(factory, POLICY, log=[].append), now


def test_the_scheduler_plans_and_publishes_the_phantoms_once_a_day():
    fake, r, now = _factory(_raw())
    r.tick(now, "start")
    phantom = phantom_id(WEDNESDAY, 0)
    keys = [s.key for s in fake.published[-1].steps]
    assert any(k.startswith(f"forecast:{phantom}:") for k in keys) and not any(
        str(phantom) in k for k in keys if not k.startswith("forecast:")
    )
    r.decisions.clear()
    r.tick(now, "event")  # the same phantoms: no complete rescheduling
    assert not [d for d in r.decisions if d["type"] == "REPLAN"], r.decisions


def test_the_next_day_plans_without_the_phantoms_of_yesterday():
    # found end to end (8.5): the plan still held yesterday's phantoms, gone from the problem (KeyError in the repair)
    raw = _raw()
    fake, r, now = _factory(raw)
    r.arrival = SolverConfig(kind="ga", time_limit=1).planner()  # its frozen horizon reads the current plan
    r.tick(now, "start")
    published = len(fake.published)
    tomorrow = now + timedelta(days=1)
    fake.problem = {**raw, "as_of": tomorrow.isoformat()}  # Thursday's mean is 0: no phantoms
    r.factory._clock = lambda: tomorrow
    r.tick(tomorrow, "poll")
    assert len(fake.published) == published + 1
    assert not any(k.startswith("forecast:") for k in (s.key for s in fake.published[-1].steps))


def test_an_applied_proposal_covers_the_same_phantoms():
    fake, r, now = _factory(_raw())
    _worker(r, dispatch_planner(spt), background=False, phantoms=True)
    r.tick(now, "start")
    pid = fake.request()
    r.tick(now, "event")
    phantom = phantom_id(WEDNESDAY, 0)
    keys = [s.key for s in fake.proposal_schedules[pid].steps]
    assert any(k.startswith(f"forecast:{phantom}:") for k in keys) and not any(
        str(phantom) in k for k in keys if not k.startswith("forecast:")
    )
    fake.apply(pid)
    r.decisions.clear()
    r.tick(now, "event")
    assert not [d for d in r.decisions if d["type"] == "REPLAN"], r.decisions


def test_without_a_template_nothing_is_added():
    raw = _raw()
    f = _forecast(raw, 3) | {"template": None}
    problem = ProblemOut.model_validate(raw)
    assert add_phantoms(problem, ForecastOut.model_validate(f)) is problem
