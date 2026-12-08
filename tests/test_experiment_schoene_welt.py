"""Schöne-Welt experiments (user 2026-11-28): scripted day scenarios, a target load for the disturbances, phantoms and
the stability rule as policy options (src/simulation/experiment.py, math/07 §3b, math/22 §3)."""

import math
from pathlib import Path
from statistics import mean

import pytest
from pydantic import ValidationError

from simulation.arrival_generator import day_variants
from simulation.carrier_generator import CarrierGeneratorParams
from simulation.experiment import Days, ExperimentConfig, run_one
from simulation.io.json_loader import read_model
from simulation.sim.scenario import sample_scenario
from test_phantoms import nesting

ROOT = Path(__file__).parents[1]
BASE = read_model(ROOT / "data/generator/fidentis-schoene-welt.json", CarrierGeneratorParams).model_dump(mode="json")
SEEDS = (1, 2, 3)


def config(policies, days=None, **changes) -> ExperimentConfig:
    arrivals = {"seed": 0, "base": BASE, "rates": {}, "window_days": 7, "backlog": 4, "due_working_days": 5}
    days = days or {"kind": "constant", "warmup": 1, "measure": 2, "runout": 1}
    return ExperimentConfig.model_validate({"name": "sw", "arrivals": arrivals, "seeds": list(SEEDS), "days": days,
                                            "sigma": 0.0, "q": 1.0, "time_limit": 20, "deterministic_time": 1.0,
                                            "policies": policies} | changes)


def test_day_schedules_by_hand():
    mean_day = (5, 5, 5, 5)
    d = Days(kind="constant", warmup=1, measure=3, runout=1)
    assert d.schedule(1, SEEDS) == (mean_day,) * 5
    peak = Days(kind="peak", warmup=1, measure=4, runout=0, peak_start=1, peak_length=2)
    assert peak.schedule(1, SEEDS) == (mean_day, mean_day, (5,) * 5, (5,) * 5, mean_day)
    one = Days(kind="one_day", warmup=1, measure=3, runout=0, deviation_day=2)
    variants = day_variants(0, len(SEEDS), 4, 5, (2, 8), 0.35)
    assert [one.schedule(s, SEEDS)[3] for s in SEEDS] == list(variants)  # the i-th seed takes the i-th variant
    assert all(one.schedule(s, SEEDS)[:3] == (mean_day,) * 3 for s in SEEDS)
    daily = Days(kind="daily", warmup=2, measure=20, runout=1)
    days = daily.schedule(7, SEEDS)
    assert days[:2] == (mean_day,) * 2 and days[-1] == mean_day and days[2:22] == day_variants(7, 20, 4, 5, (2, 8), 0.35)


def test_the_deviating_day_averages_to_the_mean_over_the_seeds():
    seeds = tuple(range(1, 21))
    one = Days(kind="one_day", warmup=0, measure=1, runout=0, deviation_day=0)
    days = [one.schedule(s, seeds)[0] for s in seeds]
    assert mean(len(d) for d in days) == 4 and mean(x for d in days for x in d) == 5


@pytest.mark.parametrize("bad", [{"kind": "one_day", "measure": 3, "deviation_day": 3},
                                 {"kind": "peak", "measure": 4, "peak_start": 2, "peak_length": 3},
                                 {"kind": "weekly"}])
def test_bad_day_schedules_rejected(bad):
    with pytest.raises(ValidationError):
        Days.model_validate(bad)


def test_the_mean_factor_scales_the_disturbances():
    inst = nesting().instance()
    plain = sample_scenario(inst, 0.2, 3, keyed=True)
    scaled = sample_scenario(inst, 0.2, 3, keyed=True, mean=1.2)
    assert all(math.isclose(b.factor, 1.2 * a.factor) for a, b in zip(plain.factors, scaled.factors, strict=True))
    assert all(f.factor == pytest.approx(1.1) for f in sample_scenario(inst, 0.0, 3, keyed=True, mean=1.1).factors)
    c = config({"rule": {"planner": "rule"}}, load_target=0.95)
    assert c.mean_factor == pytest.approx(0.95 / 0.78) and config({"rule": {"planner": "rule"}}).mean_factor == 1


def test_phantoms_need_scripted_days_and_no_hindsight():
    data = config({"rule": {"planner": "rule"}}).model_dump()
    with pytest.raises(ValidationError, match="phantoms need scripted"):
        ExperimentConfig.model_validate(data | {"days": None, "policies": {"p": {"planner": "rule", "phantoms": "loaded"}}})
    with pytest.raises(ValidationError, match="not hindsight"):
        config({"p": {"planner": "cpsat", "stable": True, "hindsight": True}})


def test_old_configurations_keep_their_hash():
    from test_experiment import config as old

    c = old()
    explicit = ExperimentConfig.model_validate(c.model_dump() | {"days": None, "load_target": None, "base_load": 0.5,
                                                                "policies": {k: p.model_dump() | {"stable": False}
                                                                             for k, p in c.policies.items()}})
    assert explicit.digest() == c.digest()


def test_a_short_run_per_policy_kind(tmp_path):
    """Rule, CP-SAT with phantoms and the stability rule, the GA with phantoms; disturbances at 95 % load."""
    c = config({"rule": {"planner": "rule"},
                "cpsat-stable": {"planner": "cpsat", "phantoms": "loaded", "stable": True},
                "ga-stable": {"planner": "ga", "generations": 2, "phantoms": "empty", "stable": True}},
               days={"kind": "constant", "warmup": 1, "measure": 1, "runout": 0}, sigma=0.2, q=0.5, load_target=0.95,
               deterministic_time=0.3)
    for p in c.policies:
        row = run_one(c, p, 1, tmp_path)
        assert row["measured_orders"] == 4 and row["measured_tardy"] >= 0 and row["arrival_reschedulings"] >= 1
        assert ("measured_broken_promises" in row) == c.policies[p].stable


@pytest.mark.parametrize(("kappa", "message"), [((0, 0, 0), "at least one weight positive"),
                                                 ((5, -1, 1), "greater than or equal to 0"),
                                                 ((5, 2), "Field required")])
def test_bad_kappa_rejected(kappa, message):
    with pytest.raises(ValidationError, match=message):
        config({"p": {"planner": "cpsat", "kappa": kappa}})


def test_policy_time_limit_only_for_cpsat():
    with pytest.raises(ValidationError, match="for planner 'cpsat' only"):
        config({"p": {"planner": "rule", "time_limit": 5.0}})
    c = config({"p": {"planner": "cpsat", "time_limit": 5.0}})
    assert c.digest() != config({"p": {"planner": "cpsat"}}).digest()


def test_overtime_tolerance_in_the_policy():
    with pytest.raises(ValidationError, match="greater than or equal to 0"):
        config({"p": {"planner": "rule", "overtime_tolerance": -1}})
    assert (config({"p": {"planner": "rule", "overtime_tolerance": 30}}).digest()
            != config({"p": {"planner": "rule"}}).digest())


def test_kappa_needs_scripted_days():
    fields = config({"p": {"planner": "rule"}}).model_dump(mode="json")
    with pytest.raises(ValidationError, match="kappa needs scripted"):
        ExperimentConfig.model_validate(fields | {"days": None, "policies": {"p": {"planner": "cpsat",
                                                                                  "kappa": (5, 2, 1)}}})


def test_weighted_tail_with_triggered_cpsat_runs(tmp_path):
    """math/06 (O9) as the last level, in the triggered calls too; the digest tells it from the lexicographic one."""
    pol = {"planner": "cpsat", "stable": True, "triggered": "cpsat", "max_night_loss": 60}
    c = config({"lex": pol, "w": pol | {"kappa": (5, 2, 1)}},
               days={"kind": "constant", "warmup": 1, "measure": 1, "runout": 0}, sigma=0.2, q=0.5, load_target=0.95,
               time_limit=5, deterministic_time=0.3, trigger_time_limit=1.5)
    row = run_one(c, "w", 1, tmp_path)
    assert row["measured_orders"] == 4 and row["reschedulings"] >= 1
    lex, w = (c.model_copy(update={"policies": {"p": c.policies[k]}}).digest() for k in ("lex", "w"))
    assert lex != w


@pytest.mark.parametrize(("policy", "message"), [({"planner": "cpsat", "objective": "flow", "kappa": (5, 2, 1)},
                                                  "no kappa"),
                                                 ({"planner": "cpsat", "objective": "lex"},
                                                  "Input should be 'flow', 'buffer_first' or 'tardiness_overtime'"),
                                                 ({"planner": "cpsat", "objective": "buffer_first", "kappa": (5, 2, 1)},
                                                  "no kappa"),
                                                 # math/06 (O12): theta_o with its objective only, and never negative
                                                 ({"planner": "cpsat", "objective": "buffer_first", "theta_o": "1/360"},
                                                  "theta_o is required"),
                                                 ({"planner": "cpsat", "theta_o": "1/360"}, "theta_o is required"),
                                                 ({"planner": "cpsat", "objective": "tardiness_overtime"},
                                                  "theta_o is required"),
                                                 ({"planner": "cpsat", "objective": "tardiness_overtime",
                                                   "theta_o": "-1/360"}, "theta_o must be >= 0")])
def test_bad_flow_objective_rejected(policy, message):
    with pytest.raises(ValidationError, match=message):
        config({"p": policy})


def test_flow_objective_needs_scripted_days():
    fields = config({"p": {"planner": "rule"}}).model_dump(mode="json")
    with pytest.raises(ValidationError, match="objective needs scripted"):
        ExperimentConfig.model_validate(fields | {"days": None, "policies": {"p": {"planner": "cpsat",
                                                                                  "objective": "flow"}}})


@pytest.mark.parametrize("policy", [{"planner": "cpsat", "triggered": "cpsat", "phantoms": "loaded"},
                                    {"planner": "cpsat", "triggered": "ga", "patience": 2},
                                    {"planner": "ga", "patience": 2, "phantoms": "loaded", "triggered": "ga"}])
@pytest.mark.parametrize(("objective", "levels"), [
    ("flow", lambda p: ["total_completion", "overtime"]),
    ("buffer_first", lambda p: ["total_tardiness[real]", "promise_tardiness", *(["total_tardiness[phantom]"] if p else []),
                                "cutoff_slack(480)[real]", "overtime", "total_completion[real]"]),
    ({"objective": "tardiness_overtime", "theta_o": "1/360"},
     lambda p: ["360*total_tardiness[real]+1*overtime", "promise_tardiness",
                *(["total_tardiness[phantom]"] if p else []), "cutoff_slack(480)[real]", "total_completion[real]"])])
def test_flow_objective_in_every_call(policy, objective, levels, monkeypatch, tmp_path):
    """(O10), the arm `flow` of protocol (149): lex(sum C_k, overtime) in the start plan, the full and the triggered
    calls, CP-SAT and the GA alike, phantoms inside; the digest tells it from the lexicographic objective."""
    import simulation.experiment as ex

    seen = []
    real_solve = ex.solve

    def solve(ci, objective, *a, **k):
        seen.append(objective)
        return real_solve(ci, objective, *a, **k)

    monkeypatch.setattr(ex, "solve", solve)
    monkeypatch.setattr(ex, "cpsat_planner", lambda *a, objective, **k: seen.append(objective))
    monkeypatch.setattr(ex, "ga_planner", lambda objective, *a, **k: seen.append(objective))

    class Stop(Exception):
        pass

    def stop(*a, **k):
        raise Stop

    monkeypatch.setattr(ex, "execute", stop)
    objective = objective if isinstance(objective, dict) else {"objective": objective}
    c = config({"p": policy | objective | {"stable": True, "max_night_loss": 60}}, buffer=480,
               days={"kind": "constant", "warmup": 1, "measure": 1, "runout": 0}, trigger_time_limit=1.0)
    with pytest.raises(Stop):
        run_one(c, "p", 1, tmp_path)
    assert len(seen) == 3  # start plan, full planner, triggered planner
    assert all([f.name for f in o.levels] == levels("phantoms" in policy) for o in seen)
    plain = config({"p": policy | {"stable": True, "max_night_loss": 60}}, trigger_time_limit=1.0)
    assert c.model_copy(update={"days": plain.days}).digest() != plain.digest()


@pytest.mark.parametrize(("policy", "levels"), [({"planner": "cpsat"}, 4),
                                                ({"planner": "cpsat", "phantoms": "loaded"}, 5),
                                                ({"planner": "cpsat", "kappa": (5, 0, 1)}, 3),
                                                ({"planner": "cpsat", "objective": "flow"}, 2)])
def test_call_time_limit_is_split_over_the_levels(policy, levels, monkeypatch, tmp_path):
    """user 2026-12-02: the same CP-SAT wall clock per full call for every objective, start plan and planner alike."""
    import simulation.experiment as ex

    limits = []

    def solve(ci, objective, limit, *a, **k):  # no real solve: only the limit matters here
        limits.append(limit)
        return ex.CpSatResult(status="FEASIBLE", schedule=["plan"], objective=None, bound=None, wall_time=0.0)

    class Stop(Exception):
        pass

    def stop(*a, **k):
        raise Stop

    monkeypatch.setattr(ex, "solve", solve)
    monkeypatch.setattr(ex, "cpsat_planner", lambda limit, *a, **k: limits.append(limit))
    monkeypatch.setattr(ex, "execute", stop)
    c = config({"p": policy | {"stable": True}}, days={"kind": "constant", "warmup": 1, "measure": 1, "runout": 0},
               time_limit=1.0, call_time_limit=2.0)
    with pytest.raises(Stop):
        run_one(c, "p", 1, tmp_path)
    assert limits == [pytest.approx(2.0 / levels)] * 2


def test_call_time_limit_excludes_a_policy_time_limit():
    with pytest.raises(ValidationError, match="not both"):
        config({"p": {"planner": "cpsat", "time_limit": 5.0}}, call_time_limit=120.0)
    assert config({"p": {"planner": "rule"}}, call_time_limit=120.0).digest() != config({"p": {"planner": "rule"}}).digest()


@pytest.mark.parametrize("policy", [{"planner": "cpsat", "triggered": "cpsat", "phantoms": "loaded"},
                                    {"planner": "cpsat", "triggered": "cpsat", "objective": "flow"}])
def test_call_budget_passes_the_whole_call(policy, monkeypatch, tmp_path):
    """user 2026-12-03: with call_budget the start plan, the full and the triggered calls get their whole budget and
    call_budget=True (solve passes unused level time on, math/12 §7c)."""
    import simulation.experiment as ex

    calls = []

    def solve(ci, objective, limit, *a, **k):  # no real solve: only the limit matters here
        calls.append((limit, k.get("call_budget", False)))
        return ex.CpSatResult(status="FEASIBLE", schedule=["plan"], objective=None, bound=None, wall_time=0.0)

    class Stop(Exception):
        pass

    def stop(*a, **k):
        raise Stop

    monkeypatch.setattr(ex, "solve", solve)
    monkeypatch.setattr(ex, "cpsat_planner", lambda limit, *a, **k: calls.append((limit, k.get("call_budget", False))))
    monkeypatch.setattr(ex, "execute", stop)
    c = config({"p": policy | {"stable": True, "max_night_loss": 60}},
               days={"kind": "constant", "warmup": 1, "measure": 1, "runout": 0}, call_time_limit=2.0,
               call_budget=True, trigger_time_limit=1.0)
    with pytest.raises(Stop):
        run_one(c, "p", 1, tmp_path)
    assert calls == [(2.0, True), (2.0, True), (1.0, True)]


def test_call_budget_needs_call_time_limit_and_keeps_old_hashes():
    with pytest.raises(ValidationError, match="call_budget needs call_time_limit"):
        config({"p": {"planner": "rule"}}, call_budget=True)
    plain = config({"p": {"planner": "rule"}}, call_time_limit=60.0)
    assert config({"p": {"planner": "rule"}}, call_time_limit=60.0, call_budget=False).digest() == plain.digest()
    assert config({"p": {"planner": "rule"}}, call_time_limit=60.0, call_budget=True).digest() != plain.digest()
