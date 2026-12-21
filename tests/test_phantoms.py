"""Phantom (forecast) orders in the plan (math/33 §3, variant with phantoms)."""

import re
from pathlib import Path

import pytest

from simulation.arrival_generator import ArrivalParams
from simulation.calendar import cutoffs, next_cutoff
from simulation.carrier_generator import CarrierGeneratorParams
from simulation.check.feasibility import check_schedule
from simulation.control.nesting import Nesting
from simulation.control.phantoms import (
    PhantomDay,
    _chains,
    _contract,
    _grown,
    _working_day_end,
    is_phantom,
    phantom_planner,
    phantom_symmetry,
)
from simulation.control.rescheduling import ReschedulingPolicy, execute
from simulation.io.json_loader import read_model
from simulation.model.compiled import compile_instance
from simulation.objectives import TOTAL_TARDINESS, on_orders, phantom_objective
from simulation.planners.cpsat import cpsat_planner, solve
from simulation.planners.dispatching import dispatch_plan, dispatch_planner, ect, edd, spt
from simulation.sim.scenario import sample_scenario
from simulation.sim.snapshot import Snapshot

BASE = read_model(Path(__file__).parents[1] / "data/generator/fidentis-schoene-welt.json", CarrierGeneratorParams)
FORECAST = dict.fromkeys(range(5), (5, 5, 5, 5))  # 4 orders of 5 on every weekday


def nesting(days: int = 3) -> Nesting:
    return Nesting(ArrivalParams(seed=1, base=BASE, rates={}, window_days=7, due_working_days=5, backlog=4,
                                 days=((5,) * 4,) * days))


def test_contract_links_the_predecessors_by_hand():
    ops = [{"id": "a", "predecessors": ()}, {"id": "b", "predecessors": ("a",)},
           {"id": "c", "predecessors": ("b",)}, {"id": "d", "predecessors": ("b", "a")}]
    assert _contract(ops, {"b"}) == [{"id": "a", "predecessors": ()}, {"id": "c", "predecessors": ("a",)},
                                     {"id": "d", "predecessors": ("a",)}]


def test_window_end_by_hand():
    cal = BASE.calendar  # t = 0 is Monday 08:00; 5 working days on: Monday 08:00 of the next week
    assert _working_day_end(cal, 0, 5) == 7 * 1440
    assert _working_day_end(cal, 4 * 1440 + 600, 1) == 7 * 1440  # Friday 18:00 + 1 working day: Monday 08:00


@pytest.fixture(scope="module")
def day():
    n = nesting()
    return PhantomDay(n, n.next, (5, 5, 5, 5))


def test_a_wide_window_keeps_the_route_without_s_batch_steps(day):
    due = day.orders[0]["due_date"]
    part = day.truncated(day.t + 10 * 1440)
    steps = {op["step"] for op in part[0]["operations"]}
    assert not steps & set(BASE.s_batch_steps) and {"print", "mill_blank", "saw", "separate"} <= steps
    assert all(o["due_date"] == due for o in part)  # only the short s-batch tail is left: same cutoff


def test_a_narrow_window_cuts_the_chains_and_moves_the_due_date(day):
    part = day.truncated(day.t + 1440)
    o = part[0]
    ids = {op["id"] for op in o["operations"]}
    assert "saw" not in ids and {"print", "mill_blank"} <= ids
    for chain in _chains(o["operations"]):  # V14 holds: form first, separate last
        roles = {op["id"]: op["role"] for op in o["operations"]}
        assert roles[chain[0]] == "form" and roles[chain[-1]] == "separate"
    assert o["due_date"] < day.orders[0]["due_date"] and o["due_date"] in cutoffs(BASE.calendar, o["due_date"])


def test_a_rest_longer_than_the_due_window_keeps_the_due_date_at_the_release(day):
    """A loaded shop can push a phantom's end past due - release; the moved due date stays a cutoff at or after
    the release (V10), and the orders still validate."""
    op_times, order_end = day.alone
    late = {k: e + 30 * 1440 for k, e in order_end.items()}
    part = day.truncated(day.t + 1440, (op_times, late))
    assert part and all(o["due_date"] == next_cutoff(BASE.calendar, o["release"]) for o in part)
    _grown(nesting().instance(), [(day, part)])  # raises on V10


def test_a_window_before_the_forming_operations_leaves_the_day_out(day):
    assert day.truncated(day.t + 60) == []


def snap(ci, t):
    return Snapshot(instance=ci.name, t=t, frozen=())


def test_the_planner_rejects_an_instance_other_than_the_bound_orders():
    n = nesting()
    other = compile_instance(Nesting(n.params.model_copy(update={"backlog": 2})).instance())  # 2 of the 4 orders
    with pytest.raises(ValueError, match="differs from the orders nesting has bound"):
        phantom_planner(dispatch_planner(spt, ect), n, FORECAST)(other, snap(other, 0), [])


def test_cpsat_with_phantoms_gives_a_feasible_plan_of_the_real_orders():
    n = nesting()
    ci = compile_instance(n.instance())
    inner = cpsat_planner(objective=phantom_objective(60, is_phantom), workers=1, deterministic_time=1.0,
                          time_limit=60, symmetry=phantom_symmetry)
    planner = phantom_planner(inner, n, FORECAST, days=2)
    plan = planner(ci, snap(ci, 0), dispatch_plan(ci, spt, ect).assignments)
    assert planner.last["status"] in ("OPTIMAL", "FEASIBLE")
    assert not any(is_phantom(a.order_id) for a in plan.assignments)
    assert check_schedule(ci, plan.assignments, breaks=plan.breaks) == []
    start = {(a.order_id, a.op_id): a.start for a in planner.phantoms}
    # a phantom starts at its nesting time (in its IDs) at the earliest
    assert start and all(s >= int(re.match(r"F(\d+)", k[0]).group(1)) for k, s in start.items())


def test_symmetric_phantoms_by_hand(day):
    n = nesting()
    seen = {}

    def inner(c, s, cur):
        seen["ci"] = c
        return dispatch_planner(spt, ect)(c, s, cur)

    ci = compile_instance(n.instance())
    phantom_planner(inner, n, FORECAST, days=1)(ci, snap(ci, 0), [])
    c = seen["ci"]
    pairs = {(c.op_keys[a], c.op_keys[b]) for a, b in phantom_symmetry(c)}
    t = n.next  # 4 orders of 5 on two plates of 10 (orders 1, 2 and 3, 4) and one blank of 20
    assert pairs == {((f"F{t}_1", "data_prep_sec"), (f"F{t}_2", "data_prep_sec")),
                     ((f"F{t}_3", "data_prep_sec"), (f"F{t}_4", "data_prep_sec")),
                     ((f"F{t}C1", "oven"), (f"F{t}C2", "oven"))}


def test_on_orders_counts_only_the_kept_orders():
    n = nesting()
    ci = compile_instance(n.instance())
    plan = dispatch_plan(ci, spt, ect).assignments
    first = ci.order_ids[0]
    only = on_orders(TOTAL_TARDINESS, lambda k: k == first, "first")
    none = on_orders(TOTAL_TARDINESS, lambda k: False, "none")
    late = TOTAL_TARDINESS.evaluate(ci, plan)
    assert none.evaluate(ci, plan) == 0 and none.spread(ci) == 0
    assert only.evaluate(ci, plan) + on_orders(TOTAL_TARDINESS, lambda k: k != first, "rest").evaluate(ci, plan) == late


def test_zero_disturbance_with_phantoms_the_factory_follows_the_plan():
    """No disturbance: every operation starts as the last plan before its start says (phantoms never reach it)."""
    n = nesting(3)
    planner = phantom_planner(dispatch_planner(spt, ect), n, FORECAST)
    plans = []

    def logged(ci, s, cur):
        plans.append((s.t, plan := planner(ci, s, cur)))
        return plan

    first = n.instance()
    ci0 = compile_instance(first)
    start = dispatch_plan(ci0, spt, ect)
    zero = lambda inst: sample_scenario(inst, sigma=0.0, seed=0)  # noqa: E731
    res = execute(ci0, start.assignments, zero(first), ReschedulingPolicy(planner=logged), start.breaks,
                  nesting=n, scenario_for=zero)
    ci = compile_instance(n.instance())
    assert len(plans) >= 2 and not any(is_phantom(a.order_id) for a in res.schedule)
    assert check_schedule(ci, res.schedule, breaks=res.breaks) == []
    planned = {(a.order_id, a.op_id): a.start for a in start.assignments}
    history = [(0, planned)] + [(t, {(a.order_id, a.op_id): a.start for a in p.assignments}) for t, p in plans]
    for a in res.schedule:
        last = [p for t, p in history if t <= a.start and (a.order_id, a.op_id) in p][-1]
        assert last[a.order_id, a.op_id] == a.start


def test_cpsat_without_solution_returns_the_edd_plan():
    """2026-11-26: the rolling runs stopped with 'CP-SAT found no plan'; now the rule plan from the snapshot, since
    2026-12-20 by EDD + ECT (math/12 §7d)."""
    n = nesting()
    ci = compile_instance(n.instance())
    planner = cpsat_planner(objective=phantom_objective(60, is_phantom), workers=1, deterministic_time=1e-6,
                            time_limit=60)
    plan = planner(ci, snap(ci, 0), [])  # no current plan and almost no work: nothing found
    assert (planner.last["status"], planner.last["start"], planner.last["solver_status"]) == ("FALLBACK", "edd", "UNKNOWN")
    rule = dispatch_plan(ci, edd, ect, snap(ci, 0))
    assert plan.assignments == rule.assignments and check_schedule(ci, plan.assignments, breaks=plan.breaks) == []


def test_a_kept_start_plan_plans_the_phantoms_too(monkeypatch):
    """math/12 §7d: CP-SAT finds nothing; the start plan, here the current plan with the phantoms placed around it or
    the EDD plan of all orders, is the plan and the phantoms stay for the reserve (N1)."""
    from simulation.planners import cpsat

    def timeout(model, solver, retry_infeasible):
        solver.parameters.max_time_in_seconds = 0.0
        return solver.solve(model), 0.0

    monkeypatch.setattr(cpsat, "_solve_level", timeout)
    n = nesting()
    ci = compile_instance(n.instance())
    current = dispatch_plan(ci, spt, ect).assignments
    planner = phantom_planner(cpsat_planner(objective=phantom_objective(60, is_phantom), workers=1, time_limit=60,
                                            symmetry=phantom_symmetry), n, FORECAST, days=1)
    plan = planner(ci, snap(ci, 0), current)
    assert planner.last["status"] == "KEPT" and planner.phantoms
    assert check_schedule(ci, plan.assignments, breaks=plan.breaks) == []
    assert planner.last["repaired_levels"] is not None  # the phantoms fit around the current plan
    assert planner.last["levels"] == min(planner.last["repaired_levels"], planner.last["edd_levels"])


def test_a_loaded_shop_cuts_at_least_as_much_as_an_empty_one():
    """truncation="loaded": the phantoms wait behind the bound orders and the earlier phantoms, so each keeps at most
    the operations it keeps in the empty shop, with a due date at most as late; the plan stays feasible."""
    n = nesting()
    ci = compile_instance(n.instance())
    seen = {}

    def inner(c, s, cur):
        seen.setdefault("ci", []).append(c)
        return dispatch_planner(spt, ect)(c, s, cur)

    plans = [phantom_planner(inner, n, FORECAST, truncation=mode)(ci, snap(ci, 0), []) for mode in ("empty", "loaded")]
    empty, loaded = seen["ci"]
    ops = [{k: [c.op_keys[o] for o in range(c.n_ops) if i in c.op_orders[o]] for i, k in enumerate(c.order_ids)
            if is_phantom(k)} for c in (empty, loaded)]  # every operation serving a phantom, carrier ones too
    assert set(ops[1]) <= set(ops[0]) and all(len(v) <= len(ops[0][k]) for k, v in ops[1].items())
    assert sum(map(len, ops[1].values())) < sum(map(len, ops[0].values()))  # the later phantom days are cut more
    due = [dict(zip(c.order_ids, c.due_date, strict=True)) for c in (empty, loaded)]
    assert all(due[1][k] <= due[0][k] for k in ops[1])
    assert all(check_schedule(ci, p.assignments, breaks=p.breaks) == [] for p in plans)


def test_the_hint_holds_the_real_orders_alone():
    """2026-11-30: the phantoms of the last plan were hinted as they were, not repaired with the real orders; after a
    disturbance they overlapped and the hint completion was INFEASIBLE. The next call gets the current plan only."""
    n = nesting()
    ci = compile_instance(n.instance())
    hints = []

    def inner(c, s, cur):
        hints.append(list(cur))
        return dispatch_planner(spt, ect)(c, s, cur)

    planner = phantom_planner(inner, n, FORECAST, days=1)
    current = planner(ci, snap(ci, 0), []).assignments
    assert planner.phantoms  # the last plan has phantoms, which earlier went into the next hint
    planner(ci, snap(ci, 0), current)
    assert hints[-1] == list(current) and not any(is_phantom(a.order_id) for a in hints[-1])


def test_an_unknown_truncation_is_rejected():
    with pytest.raises(ValueError, match="truncation must be"):
        phantom_planner(dispatch_planner(spt, ect), nesting(), FORECAST, truncation="full")


def test_ga_with_phantoms_gives_a_feasible_plan_of_the_real_orders():
    """user 2026-11-27: the GA as inner planner; generations only, so the test is deterministic."""
    from simulation.planners.ga import GaParams, ga_planner

    n = nesting()
    ci = compile_instance(n.instance())
    inner = ga_planner(phantom_objective(60, is_phantom), GaParams(population=12, generations=2, time_limit=None))
    planner = phantom_planner(inner, n, FORECAST, days=2)
    plan = planner(ci, snap(ci, 0), dispatch_plan(ci, spt, ect).assignments)
    assert planner.last["generations"] == 2
    assert planner.phantoms and not any(is_phantom(a.order_id) for a in plan.assignments)
    assert check_schedule(ci, plan.assignments, breaks=plan.breaks) == []


def test_zero_disturbance_with_phantoms_and_the_ga_the_factory_follows_the_plan():
    from simulation.planners.ga import GaParams, ga_planner

    n = nesting(3)
    inner = ga_planner(phantom_objective(60, is_phantom), GaParams(population=12, generations=1, time_limit=None))
    planner = phantom_planner(inner, n, FORECAST, days=2)
    plans = []

    def logged(ci, s, cur):
        plans.append((s.t, plan := planner(ci, s, cur)))
        return plan

    first = n.instance()
    ci0 = compile_instance(first)
    start = dispatch_plan(ci0, spt, ect)
    zero = lambda inst: sample_scenario(inst, sigma=0.0, seed=0)  # noqa: E731
    res = execute(ci0, start.assignments, zero(first), ReschedulingPolicy(planner=logged), start.breaks,
                  nesting=n, scenario_for=zero)
    ci = compile_instance(n.instance())
    assert len(plans) >= 2 and check_schedule(ci, res.schedule, breaks=res.breaks) == []
    history = [(0, {(a.order_id, a.op_id): a.start for a in start.assignments})] + [
        (t, {(a.order_id, a.op_id): a.start for a in p.assignments}) for t, p in plans]
    for a in res.schedule:
        last = [p for t, p in history if t <= a.start and (a.order_id, a.op_id) in p][-1]
        assert last[a.order_id, a.op_id] == a.start


def _broken(ci, hint, pairs):
    start = {ci.op_index[a.order_id, a.op_id]: a.start for a in hint}
    return [(a, b) for a, b in pairs if a in start and b in start and start[a] > start[b]]


@pytest.fixture(scope="module")
def hint_against_symmetry():
    """The real orders with one phantom day, and its rule plan with the times of orders 1 and 3 swapped: a feasible
    plan in which order 1 starts after order 2 (the rule starts the orders of a plate together: 1, 2 before 3, 4)."""
    n = nesting()
    seen = {}

    def inner(c, s, cur):
        seen["ci"] = c
        return dispatch_planner(spt, ect)(c, s, cur)

    ci = compile_instance(n.instance())
    phantom_planner(inner, n, FORECAST, days=1)(ci, snap(ci, 0), [])
    c, t = seen["ci"], n.next
    plan = dispatch_plan(c, spt, ect)
    first = {a.order_id: a.start for a in plan.assignments if a.op_id == "data_prep_sec"}
    assert first[f"F{t}_1"] == first[f"F{t}_2"] < first[f"F{t}_3"], "the swap would not break the pair"
    swap = {f"F{t}_1": f"F{t}_3", f"F{t}_3": f"F{t}_1"}
    hint = [a.model_copy(update={"order_id": swap.get(a.order_id, a.order_id)}) for a in plan.assignments]
    assert check_schedule(c, hint, breaks=plan.breaks) == []
    assert [(c.op_keys[a], c.op_keys[b]) for a, b in _broken(c, hint, phantom_symmetry(c))] == [
        ((f"F{t}_1", "data_prep_sec"), (f"F{t}_2", "data_prep_sec"))]
    return c, hint


def test_a_hint_breaking_a_symmetry_pair_is_completed(hint_against_symmetry):
    """The pair the hint breaks is left out, the others hold (2026-11-27: with every pair the completion of this
    feasible hint was INFEASIBLE; seen in the rolling runs with phantoms, math/12 §6)."""
    c, hint = hint_against_symmetry
    pairs = phantom_symmetry(c)
    r = solve(c, phantom_objective(60, is_phantom), 60, 1, hint=hint, snapshot=snap(c, 0), deterministic_time=1.0,
              symmetry=pairs)
    assert r.hint_completion in ("OPTIMAL", "FEASIBLE") and r.status in ("OPTIMAL", "FEASIBLE")
    broken = _broken(c, hint, pairs)
    assert _broken(c, r.schedule, [p for p in pairs if p not in broken]) == []


def test_the_phantom_planner_hands_its_phantoms_to_nesting():
    # the reserve of the capacity signal (N1, math/33) is read from the phantoms of the last plan
    n = nesting()
    ci = compile_instance(n.instance())
    planner = phantom_planner(dispatch_planner(spt, ect), n, FORECAST)
    assert n.phantom_planner is planner
    planner(ci, snap(ci, 0), [])
    assert n.phantom_planner.phantoms and all(is_phantom(a.order_id) for a in n.phantom_planner.phantoms)
