from functools import cache
from itertools import product
from pathlib import Path

import pytest

from simulation.check.feasibility import assert_feasible, check_schedule
from simulation.io.brandimarte_loader import load_fjs
from simulation.io.json_loader import read_model
from simulation.model.compiled import CompiledInstance, compile_instance
from simulation.model.instance import Instance
from simulation.model.schedule import Plan
from simulation.objectives import MAKESPAN
from simulation.planners.cpsat import solve
from simulation.planners.dispatching import best_dispatch
from simulation.sim.snapshot import FrozenOperation, Snapshot

DATA = Path(__file__).parents[1] / "data"
TOYS = [DATA / "instances" / "toy-3x3.json", DATA / "instances" / "toy-dag-3x4.json"]


def compiled(path: Path) -> CompiledInstance:
    return compile_instance(load_fjs(path) if path.suffix == ".fjs" else read_model(path, Instance))


def linear_extensions(ci: CompiledInstance, done: tuple[int, ...] = ()):
    """All operation orders that respect the precedence graph."""
    if len(done) == ci.n_ops:
        yield done
        return
    for o in range(ci.n_ops):
        if o not in done and all(q in done for q in ci.predecessors[o]):
            yield from linear_extensions(ci, (*done, o))


@cache
def brute_force_makespan(path: Path) -> int:
    """Independent oracle: every assignment x every order, each op started as early as possible.

    Every semi-active schedule arises this way (order the ops by start time), and for a regular
    objective such as the makespan an optimal schedule is semi-active.
    """
    ci = compiled(path)
    orders = list(linear_extensions(ci))
    best = None
    for machines in product(*ci.options):
        for order in orders:
            free, end = [0] * ci.n_machines, [0] * ci.n_ops
            for o in order:
                m, p = machines[o]
                end[o] = max(ci.release[o], free[m], *(end[q] for q in ci.predecessors[o])) + p
                free[m] = end[o]
                if best is not None and end[o] >= best:  # cannot improve: makespan >= end[o]
                    break
            else:
                best = max(end)
    return best


@pytest.mark.parametrize("warm", [False, True], ids=["cold", "warm"])
@pytest.mark.parametrize("path", TOYS, ids=lambda p: p.stem)
def test_toy_optimum_matches_brute_force(path, warm):
    ci = compiled(path)
    result = solve(ci, time_limit=10, hint=best_dispatch(ci)[1] if warm else None)
    assert result.status == "OPTIMAL"
    assert result.objective == result.bound == brute_force_makespan(path)


@pytest.mark.parametrize("path", TOYS, ids=lambda p: p.stem)
def test_solution_is_feasible_and_objective_agrees(path):
    ci = compiled(path)
    result = solve(ci, time_limit=10)
    assert_feasible(ci, result.schedule)
    assert MAKESPAN.evaluate(ci, result.schedule) == result.objective


def test_mk01_feasible_and_not_worse_than_any_dispatching_rule():
    ci = compiled(DATA / "benchmarks" / "brandimarte" / "BrandimarteMk1.fjs")
    result = solve(ci, time_limit=5)
    assert result.status in ("OPTIMAL", "FEASIBLE")
    assert_feasible(ci, result.schedule)
    assert result.bound <= result.objective == MAKESPAN.evaluate(ci, result.schedule)
    assert result.objective <= MAKESPAN.evaluate(ci, best_dispatch(ci)[1])


def test_warm_start_on_mk10_not_worse_than_the_best_rule():
    # cold, CP-SAT stays above the best rule (227) within 10 s; with the rule as hint it starts from there. For the
    # makespan the hint also caps the horizon (math/12 §3), so "not worse" holds by construction once a solution is
    # found: this checks that the capped, hinted model gives a feasible plan within 2 s
    ci = compiled(DATA / "benchmarks" / "brandimarte" / "BrandimarteMk10.fjs")
    _, hint = best_dispatch(ci)
    result = solve(ci, time_limit=2, hint=hint)
    assert_feasible(ci, result.schedule)
    assert result.objective <= MAKESPAN.evaluate(ci, hint)


def test_an_objective_too_large_for_exact_values_is_refused():
    # solver values are doubles: a spread of 2^53 or more could round the objective (math/06 §4)
    import dataclasses

    huge = dataclasses.replace(MAKESPAN, spread=lambda _ci: 2**53)
    with pytest.raises(ValueError, match="too large for exact values"):
        solve(compiled(TOYS[0]), huge, time_limit=5, workers=1)


def test_a_horizon_above_its_bound_is_refused(monkeypatch):
    # the lexicographic weights assume horizon - t <= horizon_bound(ci) (math/06 §4); a bound below it must stop solve
    import simulation.planners.cpsat as cpsat

    monkeypatch.setattr(cpsat, "horizon_bound", lambda _ci: 0)
    with pytest.raises(AssertionError, match="exceeds the bound"):
        solve(compiled(TOYS[0]), time_limit=5, workers=1)


def test_without_solution_returns_empty_result():
    # a time limit of 0 seconds stops before any solution is found
    result = solve(compiled(DATA / "benchmarks" / "brandimarte" / "BrandimarteMk10.fjs"), time_limit=0.0)
    assert result.status == "UNKNOWN"
    assert result.schedule == [] and result.objective is None and result.bound is None


# --- from a snapshot (complete rescheduling, math/05) ------------------------------------------

TOY_SNAPSHOT = Snapshot(instance="toy-dag-3x4", t=5, frozen=[
    FrozenOperation(order_id="A", op_id="a1", machine="M1", start=0, end=3, running=False),
    FrozenOperation(order_id="A", op_id="a2", machine="M3", start=3, end=6, running=True),
    FrozenOperation(order_id="B", op_id="b1", machine="M1", start=3, end=6, running=True),  # overrunning
])


def test_optimum_from_a_snapshot():
    # b2, b3 start at 6 at the earliest (b1), so b4 >= 9 + 2 = 11 needs b3 on M4 [6,9) and b4 on M4 [9,11),
    # but a3 (only M4, p 2, from 6) then ends at 13 or later; otherwise b3 on M1 ends at 10 and b4 at 12.
    # Hence 12 is optimal (math/12_cp-sat.md, section 7).
    ci = compiled(TOYS[1])
    result = solve(ci, time_limit=10, workers=1, snapshot=TOY_SNAPSHOT)
    assert result.status == "OPTIMAL" and result.objective == result.bound == 12 and not result.wall_limited
    assert check_schedule(ci, result.schedule, TOY_SNAPSHOT) == []



def test_wall_limited_tells_which_limit_stopped_the_solver():
    from simulation.carrier_generator import CarrierGeneratorParams, generate_carrier_instance
    from simulation.io.json_loader import read_model
    from simulation.model.compiled import compile_instance
    from simulation.objectives import MAKESPAN

    path = Path(__file__).parents[1] / "data" / "generator" / "dental-carriers-example.json"
    big = compile_instance(generate_carrier_instance(read_model(path, CarrierGeneratorParams)))
    by_work = solve(big, MAKESPAN, time_limit=600, workers=1, deterministic_time=0.05)
    assert by_work.status != "OPTIMAL" and not by_work.wall_limited  # stopped by the work limit: reproducible
    by_clock = solve(big, MAKESPAN, time_limit=0.5, workers=1)
    assert by_clock.status != "OPTIMAL" and by_clock.wall_limited


def test_a_stop_from_another_thread_ends_the_solve_early():
    """The stop hook (engineering, not the model): a caller that no longer wants the plan (a discarded proposal in
    the MES bridge) ends a long solve at once instead of waiting for its time limit."""
    import threading
    import time

    from simulation.planners.cpsat import Stopped, cpsat_planner

    ci = compiled(DATA / "benchmarks" / "brandimarte" / "BrandimarteMk10.fjs")  # cold: not optimal within 10 s
    stop = threading.Event()
    threading.Timer(0.5, stop.set).start()
    t0 = time.monotonic()
    result = solve(ci, time_limit=60, workers=1, stop=stop)
    assert result.status == "STOPPED" and result.schedule == [] and time.monotonic() - t0 < 10
    assert solve(ci, time_limit=60, workers=1, stop=stop).wall_time == 0  # set before: no level is solved
    with pytest.raises(Stopped):
        cpsat_planner(time_limit=60, stop=stop)(ci, None, [])
    stop.clear()
    assert solve(compiled(TOYS[0]), time_limit=5, workers=1, stop=stop).status == "OPTIMAL"  # unset: as before


def test_a_level_without_variables_hints_only_solved_variables(monkeypatch):
    """2026-12-01: a level whose expression is a plain int (e.g. no tardiness terms) made `expr <= value` the bool
    True, `model.add(True)` a new constant variable, and the hint for the next level read solver.value of it past the
    end of the response: a random hint value, so two runs with one seed differed."""
    import dataclasses

    from ortools.sat.python import cp_model

    from simulation.objectives import lexicographic

    value = cp_model.CpSolver.value

    def checked_value(self, x):
        assert getattr(x, "index", -1) < len(self.response_proto.solution), f"read of {x} past the solution"
        return value(self, x)

    monkeypatch.setattr(cp_model.CpSolver, "value", checked_value)
    zero = dataclasses.replace(MAKESPAN, name="zero", cpsat=lambda *_a, **_k: 0, evaluate=lambda *_a, **_k: 0,
                               spread=lambda _ci: 1)
    ci = compiled(TOYS[0])
    result = solve(ci, objective=lexicographic(zero, MAKESPAN), time_limit=5, workers=1)
    assert result.status == "OPTIMAL" and result.levels[0] == 0


def test_a_stop_between_two_levels_still_ends_the_next_level(monkeypatch):
    """Review 2026-11-25: a stop set while the next level is built (no solve running) was lost, and that level ran
    its whole time limit. Set here by the second level's `minimize`, after the loop's check, which then takes a
    moment more (a big objective to build), so the stop arrives while no solve is running."""
    import threading
    import time

    from ortools.sat.python import cp_model

    from simulation.objectives import MAKESPAN, lexicographic

    ci = compiled(DATA / "benchmarks" / "brandimarte" / "BrandimarteMk10.fjs")
    stop, calls, stopped_at = threading.Event(), [], []
    minimize = cp_model.CpModel.minimize

    def minimize_then_stop(self, expr):
        calls.append(1)
        if len(calls) == 2:
            stop.set()
            stopped_at.append(time.monotonic())
            time.sleep(0.3)
        return minimize(self, expr)

    monkeypatch.setattr(cp_model.CpModel, "minimize", minimize_then_stop)
    result = solve(ci, objective=lexicographic(MAKESPAN, MAKESPAN), time_limit=5, workers=1, stop=stop)
    assert result.status == "STOPPED" and time.monotonic() - stopped_at[0] < 2  # not the level's 5 s


def test_call_budget_passes_unused_level_time_on(monkeypatch):
    """math/12 §7c: with `call_budget` the time limit is for the whole call and level i gets the rest split over the
    levels i..n-1. Fake wall times 1 s, 4 s, 2 s of a 9 s budget: the levels get 3, (9-1)/2 = 4 and (9-5)/1 = 4 s;
    without the budget every level gets the full 9 s."""
    from simulation.objectives import lexicographic
    from simulation.planners import cpsat

    real, fake = cpsat._solve_level, iter([1.0, 4.0, 2.0] * 2)
    limits = []

    def recorded(model, solver, retry_infeasible):
        limits.append(solver.parameters.max_time_in_seconds)
        return real(model, solver, retry_infeasible)[0], next(fake)

    monkeypatch.setattr(cpsat, "_solve_level", recorded)
    objective = lexicographic(MAKESPAN, MAKESPAN, MAKESPAN)
    ci = compiled(TOYS[0])
    assert solve(ci, objective, time_limit=9, workers=1, call_budget=True).status == "OPTIMAL"
    assert solve(ci, objective, time_limit=9, workers=1).status == "OPTIMAL"
    assert limits == pytest.approx([3, 4, 4, 9, 9, 9])


def test_call_budget_keeps_the_lexicographic_optimum():
    """The budget changes only the time per level: on the toys every level is proven, so the levels are the same."""
    from simulation.objectives import ACTIVE_MAKESPAN, lexicographic

    for path in TOYS:
        ci = compiled(path)
        objective = lexicographic(ACTIVE_MAKESPAN, MAKESPAN)
        by_level = solve(ci, objective, time_limit=10, workers=1)
        by_call = solve(ci, objective, time_limit=20, workers=1, call_budget=True)
        assert by_call.status == by_level.status == "OPTIMAL" and by_call.levels == by_level.levels
        assert_feasible(ci, by_call.schedule)


def _without_levels(monkeypatch, *failing):
    """The given levels (0: the first) end with UNKNOWN, as when presolve outlasts their time (math/12 §6)."""
    from simulation.planners import cpsat

    real, calls = cpsat._solve_level, []

    def solve_level(model, solver, retry_infeasible):
        calls.append(0 if not retry_infeasible else calls[-1] + 1)
        if calls[-1] in failing:
            limit, solver.parameters.max_time_in_seconds = solver.parameters.max_time_in_seconds, 0.0
            status = solver.solve(model)
            solver.parameters.max_time_in_seconds = limit
            return status, 0.0
        return real(model, solver, retry_infeasible)

    monkeypatch.setattr(cpsat, "_solve_level", solve_level)


def _toy_call():
    """A snapshot of the toy at t = 5 and its optimal plan (makespan 12, `test_optimum_from_a_snapshot`)."""
    ci = compiled(TOYS[1])
    return ci, solve(ci, time_limit=10, workers=1, snapshot=TOY_SNAPSHOT).schedule


def _later(plan, minutes):
    """The plan with every operation not in the snapshot that much later: feasible, but worse."""
    return [a if a.op_id in ("a1", "a2", "b1") else a.model_copy(
        update={"start": a.start + minutes, "end": a.end + minutes}) for a in plan]


@pytest.mark.parametrize("call_budget", [False, True])
def test_the_planner_returns_the_better_start_plan_if_cpsat_finds_nothing(monkeypatch, call_budget):
    """math/12 §7d (user 2026-12-20): until then 243 of 244 rule fallbacks after a disturbance threw away a feasible
    plan. The start plan is the better of the current and the EDD + ECT plan, and the report says which."""
    from simulation.objectives import lexicographic
    from simulation.planners.cpsat import cpsat_planner
    from simulation.planners.dispatching import dispatch_plan, ect, edd

    ci, optimal = _toy_call()
    rule = dispatch_plan(ci, edd, ect, TOY_SNAPSHOT).assignments
    end = max(a.end for a in rule)
    assert end > 12  # else the two sources cannot be told apart
    _without_levels(monkeypatch, 0, 1)
    planner = cpsat_planner(time_limit=10, objective=lexicographic(MAKESPAN, MAKESPAN), call_budget=call_budget)
    for current, source, value, expected in ((optimal, "repaired", 12, optimal), (_later(optimal, 50), "edd", end, rule)):
        plan = planner(ci, TOY_SNAPSHOT, current)
        assert plan.assignments == expected and check_schedule(ci, plan.assignments, TOY_SNAPSHOT) == []
        assert planner.last == {
            "status": "KEPT", "levels": [value] * 2, "bound": None, "wall_limited": True, "hint_completion": "OPTIMAL",
            "start": source, "start_levels": [value] * 2, "repaired_levels": [12 if source == "repaired" else 62] * 2,
            "edd_levels": [end] * 2, "improved": False, "level_statuses": ["UNKNOWN"] * 2}


def test_an_infeasible_current_plan_starts_from_edd():
    """At an arrival the plan is not repaired: here c2 starts with its predecessor c1 (C3)."""
    from simulation.planners.cpsat import cpsat_planner
    from simulation.planners.dispatching import repaired_plan

    ci, optimal = _toy_call()
    at = next(a for a in optimal if a.op_id == "c1").start
    broken = [a.model_copy(update={"start": at, "end": at + a.end - a.start}) if a.op_id == "c2" else a
              for a in optimal]
    assert repaired_plan(ci, TOY_SNAPSHOT, broken) is None
    planner = cpsat_planner(time_limit=10)
    plan = planner(ci, TOY_SNAPSHOT, broken)
    assert check_schedule(ci, plan.assignments, TOY_SNAPSHOT) == []
    last = planner.last
    assert (last["start"], last["repaired_levels"], last["start_levels"]) == ("edd", None, last["edd_levels"])
    assert last["improved"] and last["levels"] == [12] < last["start_levels"] and last["status"] == "OPTIMAL"


def test_a_current_plan_without_the_new_operation_is_completed_by_edd():
    """An arrival: b4 is new. It is placed around the current plan, which stays as it is."""
    from simulation.planners.dispatching import repaired_plan

    ci, optimal = _toy_call()
    current = [a for a in optimal if a.op_id != "b4"]
    plan = repaired_plan(ci, TOY_SNAPSHOT, current)
    assert check_schedule(ci, plan.assignments, TOY_SNAPSHOT) == [] and len(plan.assignments) == ci.n_ops
    times = {(a.order_id, a.op_id): (a.machine, a.start, a.end) for a in plan.assignments}
    assert all(times[a.order_id, a.op_id] == (a.machine, a.start, a.end) for a in current)


def test_the_levels_below_a_failed_one_still_run(monkeypatch):
    """User 2026-12-20: a level without solution keeps the plan and its value, and the next ones improve it."""
    from simulation.objectives import TOTAL_COMPLETION, lexicographic

    instance = read_model(TOYS[1], Instance)  # due dates for the total completion
    ci = compile_instance(instance.model_copy(update={"orders": tuple(
        o.model_copy(update={"due_date": 100}) for o in instance.orders)}))
    _, optimal = _toy_call()
    late = _later(optimal, 3)
    objective = lexicographic(MAKESPAN, TOTAL_COMPLETION)
    _without_levels(monkeypatch, 0)
    result = solve(ci, objective, time_limit=10, workers=1, hint=late, snapshot=TOY_SNAPSHOT)
    assert result.level_statuses == ("UNKNOWN", "OPTIMAL") and result.status == "FEASIBLE"
    assert result.levels[0] == max(a.end for a in late) >= max(a.end for a in result.schedule)
    assert result.levels[1] == TOTAL_COMPLETION.evaluate(ci, result.schedule) < TOTAL_COMPLETION.evaluate(ci, late)
    assert check_schedule(ci, result.schedule, TOY_SNAPSHOT) == [] and result.bound <= result.objective


def test_new_operations_are_placed_by_cpsat_if_that_is_better(monkeypatch):
    """An arrival: b4 is new. The kept plan is the better of EDD's and CP-SAT's placement around the current plan."""
    from simulation.planners import cpsat
    from simulation.planners.dispatching import repaired_plan

    ci, optimal = _toy_call()
    current = [a for a in optimal if a.op_id != "b4"]
    weak = [a.model_copy(update={"start": 14, "end": 16}) if a.op_id == "b4" else a for a in optimal]
    assert check_schedule(ci, weak, TOY_SNAPSHOT) == [] and repaired_plan(ci, TOY_SNAPSHOT, current) is not None
    monkeypatch.setattr(cpsat, "repaired_plan", lambda *_: Plan(weak))
    _without_levels(monkeypatch, 0)
    planner = cpsat.cpsat_planner(time_limit=10)
    plan = planner(ci, TOY_SNAPSHOT, current)
    assert check_schedule(ci, plan.assignments, TOY_SNAPSHOT) == []
    assert (planner.last["start"], planner.last["repaired_levels"], planner.last["hint_completion"]) == (
        "repaired", [12], "OPTIMAL")


@pytest.mark.parametrize("failing", [(1,), (0, 1), (2,)])
def test_a_kept_level_binds_the_levels_below_it(monkeypatch, failing):
    """A level kept in the middle: its value is that of the plan before it, and the next level may not worsen it."""
    from simulation.objectives import ACTIVE_MAKESPAN, lexicographic

    ci, optimal = _toy_call()
    _without_levels(monkeypatch, *failing)
    objective = lexicographic(MAKESPAN, ACTIVE_MAKESPAN, MAKESPAN)
    result = solve(ci, objective, time_limit=10, workers=1, hint=_later(optimal, 3), snapshot=TOY_SNAPSHOT)
    assert [s == "UNKNOWN" for s in result.level_statuses] == [i in failing for i in range(3)]
    final = [f.evaluate(ci, result.schedule) for f in objective.levels]
    assert all(v <= kept for v, kept in zip(final, result.levels, strict=True))
    assert check_schedule(ci, result.schedule, TOY_SNAPSHOT) == []


def test_a_worse_cpsat_plan_is_not_returned(monkeypatch):
    from simulation.planners import cpsat

    ci, optimal = _toy_call()
    worse = cpsat.CpSatResult("FEASIBLE", _later(optimal, 3), 15, 0, 1.0, levels=(15,), level_statuses=("FEASIBLE",))
    monkeypatch.setattr(cpsat, "solve", lambda *_, **__: worse)
    planner = cpsat.cpsat_planner(time_limit=10)
    assert planner(ci, TOY_SNAPSHOT, optimal).assignments == optimal
    assert (planner.last["improved"], planner.last["levels"], planner.last["status"]) == (False, [12], "FEASIBLE")


def test_a_kept_hint_reports_its_value_for_a_single_objective(monkeypatch):
    ci, optimal = _toy_call()
    _without_levels(monkeypatch, 0)
    result = solve(ci, time_limit=10, workers=1, hint=optimal, snapshot=TOY_SNAPSHOT)
    assert (result.status, result.objective, result.bound, result.levels) == ("KEPT", 12, None, (12,))
    assert check_schedule(ci, result.schedule, TOY_SNAPSHOT) == []


def test_a_stop_before_the_hint_is_kept_ends_the_solve(monkeypatch):
    """The stop hook: a stop set during level 1 ends with STOPPED, not with the kept hint."""
    import threading

    from simulation.planners import cpsat

    stop = threading.Event()

    def stopped_level(model, solver, retry_infeasible):
        stop.set()
        solver.parameters.max_time_in_seconds = 0.0
        return solver.solve(model), 0.0

    ci, optimal = _toy_call()
    monkeypatch.setattr(cpsat, "_solve_level", stopped_level)
    assert solve(ci, time_limit=10, workers=1, hint=optimal, snapshot=TOY_SNAPSHOT, stop=stop).status == "STOPPED"


def test_without_a_completed_hint_the_first_level_still_fails(monkeypatch):
    _without_levels(monkeypatch, 0)
    ci = compiled(TOYS[1])
    result = solve(ci, time_limit=10, workers=1, snapshot=TOY_SNAPSHOT)
    assert (result.status, result.schedule, result.level_statuses) == ("UNKNOWN", [], ("UNKNOWN",))


def test_the_level_solves_run_without_probing(monkeypatch):
    """User 2026-12-21: probing off in the level solves only; the hint completion keeps CP-SAT's default."""
    from simulation.planners import cpsat

    seen = {"levels": [], "completion": []}
    real_level, real_complete = cpsat._solve_level, cpsat._complete_hint

    def level(model, solver, retry_infeasible):
        seen["levels"].append(solver.parameters.cp_model_probing_level)
        return real_level(model, solver, retry_infeasible)

    def complete(model, completion):
        seen["completion"].append(completion.parameters.cp_model_probing_level)
        return real_complete(model, completion)

    monkeypatch.setattr(cpsat, "_solve_level", level)
    monkeypatch.setattr(cpsat, "_complete_hint", complete)
    ci, optimal = _toy_call()
    solve(ci, time_limit=10, workers=1, hint=[a for a in optimal if a.op_id != "b4"], snapshot=TOY_SNAPSHOT)
    assert seen["levels"] and set(seen["levels"]) == {0} and set(seen["completion"]) == {2}
