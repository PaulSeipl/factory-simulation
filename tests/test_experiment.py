"""Experiment runner (src/simulation/experiment.py): one run, its CSV row and its plan history."""

import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from simulation.carrier_generator import CarrierGeneratorParams
from simulation.experiment import ExperimentConfig, run_one
from simulation.io.json_loader import read_model

BASE = read_model(Path(__file__).parents[1] / "data" / "generator" / "dental-carriers-workers.json",
                  CarrierGeneratorParams).model_dump(mode="json")  # the route reference resolved


def config(**changes) -> ExperimentConfig:
    arrivals = {"seed": 0, "base": BASE | {"release_range": [0, 0], "due_date_tightness": []},
                "rates": {"0": 3.0, "1": 3.0}, "window_days": 2, "backlog": 1}
    return ExperimentConfig.model_validate({"name": "tiny", "arrivals": arrivals, "seeds": [1],
                                            "policies": {"rule": {"planner": "rule"}, "cpsat": {"planner": "cpsat"}}}
                                           | changes)


def test_one_run_writes_its_row_and_plan_history(tmp_path):
    row = run_one(config(), "cpsat", 1, tmp_path)
    assert row["policy"] == "cpsat" and row["config_hash"] == config().digest()
    assert row["arrival_reschedulings"] >= 1 and "tardy_days" in row and "overtime" in row
    assert row["start_wall_limited"] in (True, False) and 0 <= row["wall_limited_reschedulings"] <= row["reschedulings"]
    history = [json.loads(line) for line in (tmp_path / "tiny" / "plans" / "cpsat-1.jsonl").read_text().splitlines()]
    assert history[0]["type"] == "START" and any("arrival" in h["triggers"] for h in history)
    decisions = [json.loads(line) for line in (tmp_path / "tiny" / "plans" / "cpsat-1-decisions.jsonl").read_text()
                 .splitlines()]
    replans = [d for d in decisions if d["type"] == "REPLAN"]
    assert len(replans) == row["reschedulings"] and sum(d["planner_time"] for d in replans) == row["planner_time"]


def test_same_seed_same_row(tmp_path):
    a, b = (run_one(config(), "rule", 1, tmp_path) for _ in range(2))
    for key in ("wall_time", "planner_time", "commit"):
        a.pop(key), b.pop(key)
    assert a == b


def test_ga_policy_runs_and_repeats(tmp_path):
    ga = config(policies={"ga": {"planner": "ga", "generations": 1}})
    a, b = (run_one(ga, "ga", 1, tmp_path) for _ in range(2))
    assert a["reschedulings"] >= 1
    for key in ("wall_time", "planner_time", "commit"):
        a.pop(key), b.pop(key)
    assert a == b


def test_mcts_policy_runs_and_repeats(tmp_path):
    mcts = config(policies={"mcts": {"planner": "mcts", "iterations": 1}})
    a, b = (run_one(mcts, "mcts", 1, tmp_path) for _ in range(2))
    assert a["reschedulings"] >= 1
    for key in ("wall_time", "planner_time", "commit"):
        a.pop(key), b.pop(key)
    assert a == b


@pytest.mark.parametrize("policy", [{"planner": "ga"}, {"planner": "rule", "generations": 5},
                                    {"planner": "ga", "generations": 0}, {"planner": "mcts"},
                                    {"planner": "ga", "generations": 5, "iterations": 5},
                                    {"planner": "mcts", "iterations": 0}])
def test_search_limits_only_and_always_for_their_planner(policy):
    with pytest.raises(ValidationError):
        config(policies={"p": policy})


def test_cli_task_by_slurm_index_then_merge(tmp_path, monkeypatch, capsys):
    import csv

    import pytest

    from simulation.experiment import main

    path = tmp_path / "tiny.json"
    path.write_text(config().model_dump_json(), encoding="utf-8")
    out = tmp_path / "results"
    main(["list", str(path)])
    assert len(capsys.readouterr().out.splitlines()) == 2  # rule-1, cpsat-1
    monkeypatch.setenv("SLURM_ARRAY_TASK_ID", "1")
    main(["task", str(path), "--out", str(out)])
    assert (out / "tiny" / "rows" / "cpsat-1.json").is_file()
    main(["merge", str(path), "--out", str(out)])
    assert "1 runs missing" in capsys.readouterr().err  # rule-1 not run yet: CSV with the run that exists
    main(["task", "--index", "0", str(path), "--out", str(out)])
    main(["merge", str(path), "--out", str(out)])
    with (out / "tiny.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert [r["policy"] for r in rows] == ["rule", "cpsat"] and rows[0]["host"]
    # the configuration changes: its old rows are not merged
    path.write_text(config(sigma=0.3).model_dump_json(), encoding="utf-8")
    main(["merge", str(path), "--out", str(out)])
    assert "2 runs missing or from another configuration" in capsys.readouterr().err
    with pytest.raises(SystemExit, match="outside 0..1"):
        main(["task", "--index", "2", str(path), "--out", str(out)])


def test_cli_run_continues_missing_runs_of_this_host(tmp_path, capsys):
    import pytest

    from simulation.experiment import main

    path = tmp_path / "tiny.json"
    path.write_text(config().model_dump_json(), encoding="utf-8")
    out = tmp_path / "results"
    main(["run", str(path), "--out", str(out), "--processes", "1", "--policy", "rule"])
    capsys.readouterr()
    main(["list", "--missing", str(path), "--out", str(out)])
    assert capsys.readouterr().out.split() == ["1", "tiny", "cpsat", "1"]  # the index of the full list
    rule = out / "tiny" / "rows" / "rule-1.json"
    row = json.loads(rule.read_text(encoding="utf-8"))
    rule.write_text(json.dumps(row | {"host": "other-machine"}), encoding="utf-8")
    main(["list", "--missing", "--seed", "1", str(path), "--out", str(out)])
    assert len(capsys.readouterr().out.splitlines()) == 2  # a row of another host does not count
    main(["run", str(path), "--out", str(out), "--processes", "1"])
    assert "2 runs to do" in capsys.readouterr().err
    main(["run", str(path), "--out", str(out), "--processes", "1"])
    assert "0 runs to do" in capsys.readouterr().err
    main(["run", str(path), "--out", str(out), "--processes", "1", "--restart", "--policy", "rule"])
    assert "1 runs to do" in capsys.readouterr().err
    with pytest.raises(SystemExit, match="not in these configurations: hindsight 7"):
        main(["list", str(path), "--policy", "hindsight", "--seed", "7"])


def test_cli_run_with_one_process_needs_no_pool(tmp_path, monkeypatch):
    """`--processes 1` runs in this process: in a daemonic Pool worker joblib would drop the GA's workers to 1."""
    import simulation.experiment as ex

    def no_pool(*args, **kwargs):
        raise AssertionError("Pool used")

    monkeypatch.setattr(ex, "Pool", no_pool)
    path = tmp_path / "tiny.json"
    path.write_text(config().model_dump_json(), encoding="utf-8")
    out = tmp_path / "results"
    ex.main(["run", str(path), "--out", str(out), "--processes", "1", "--policy", "rule"])
    assert (out / "tiny" / "rows" / "rule-1.json").exists()


def test_cli_unknown_configuration_rejected():
    import pytest

    from simulation.experiment import main

    with pytest.raises(SystemExit, match="no configuration"):
        main(["list", "does-not-exist"])


@pytest.mark.parametrize("policy", [
    {"planner": "rule", "start": "ga"},  # GA start without generations
    {"planner": "rule", "robust": "expected", "n_scenarios": 2},  # robust without the GA
    {"planner": "ga", "generations": 1, "robust": "buffer", "alpha": 0.8},  # buffer needs a GA start plan
    {"planner": "ga", "generations": 1, "robust": "expected"},  # expected without n_scenarios
    {"planner": "ga", "generations": 1, "n_scenarios": 2},  # n_scenarios without expected
    {"planner": "rule", "start": "ga", "generations": 1, "robust": "buffer"},  # buffer without alpha
    {"planner": "rule", "start": "ga", "generations": 1, "alpha": 0.8},  # alpha without buffer
    {"planner": "rule", "start": "ga", "generations": 1, "robust": "buffer", "alpha": 1.0},  # alpha outside (0, 1)
    {"planner": "rule", "start": "rule", "hindsight": True},  # the hindsight plan is CP-SAT's
    {"planner": "rule", "patience": 3},  # patience without the GA
    {"planner": "cpsat", "rule": "edd"},  # a rule where none plans
    {"planner": "ga", "generations": 5, "patience": 0},  # patience below one
])
def test_robust_settings_rejected(policy):
    with pytest.raises(ValidationError):
        config(policies={"p": policy})


@pytest.mark.parametrize(("changes", "message"), [
    ({"policies": {"p": {"planner": "cpsat", "triggered": "ga"}}}, "needs generations, patience or both"),
    ({"policies": {"p": {"planner": "cpsat", "triggered": "cpsat"}}}, "trigger_time_limit is required"),
    ({"trigger_time_limit": 10, "policies": {"p": {"planner": "cpsat"}}}, "only allowed there"),
    ({"trigger_time_limit": 10, "policies": {"p": {"planner": "rule", "triggered": "cpsat"}}}, "needs planner"),
    ({"trigger_time_limit": 10, "policies": {"p": {"planner": "cpsat", "hindsight": True, "triggered": "cpsat"}}},
     "not hindsight"),
])
def test_triggered_settings_rejected(changes, message):
    with pytest.raises(ValidationError, match=message):
        config(**changes)


def test_ga_with_patience_and_no_generation_limit_runs(tmp_path):
    ga = config(time_limit=2.0, policies={"ga": {"planner": "ga", "patience": 2}})
    assert run_one(ga, "ga", 1, tmp_path)["reschedulings"] >= 1


@pytest.mark.parametrize("triggered", ["cpsat", "ga"])
def test_triggered_planner_runs_after_disturbances_only(tmp_path, triggered):
    # max_work_shift 0: nearly every disturbance triggers; the GA's info (generations) marks the calls it planned
    c = config(trigger_time_limit=2.0, policies={"p": {"planner": "cpsat", "triggered": triggered, "max_work_shift": 0,
                                                       **({"patience": 2} if triggered == "ga" else {})}})
    run_one(c, "p", 1, tmp_path)
    history = [json.loads(line) for line in (tmp_path / "tiny" / "plans" / "p-1.jsonl").read_text().splitlines()]
    replans = [h for h in history if h["type"] == "REPLAN" and h.get("planner")]
    disturbed = [h for h in replans if h["triggers"] and "arrival" not in h["triggers"]]
    assert disturbed and len(disturbed) < len(replans)
    by_ga = lambda h: "generations" in h["planner"]  # noqa: E731
    assert all(by_ga(h) == (triggered == "ga" and h in disturbed) for h in replans)


def test_existing_configurations_keep_their_hash():
    # the new fields are left out of the digest while unset (start "cpsat"): stored result rows stay valid
    plain = config(policies={"p": {"planner": "rule"}})
    explicit = config(policies={"p": {"planner": "rule", "start": "cpsat"}})
    assert plain.digest() == explicit.digest() != config(policies={"p": {"planner": "rule", "start": "ga",
                                                                         "generations": 1}}).digest()
    assert config(workers=1).digest() == config().digest() != config(workers=8).digest()
    triggered = config(trigger_time_limit=30, policies={"p": {"planner": "rule"}, "q": {"planner": "cpsat",
                                                                                        "triggered": "cpsat"}})
    assert config(policies={"p": {"planner": "rule"}}).digest() != triggered.digest()


def test_cpsat_with_several_workers_runs(tmp_path):
    row = run_one(config(workers=2), "cpsat", 1, tmp_path)
    assert row["policy"] == "cpsat" and row["config_hash"] == config(workers=2).digest()


def test_zero_workers_rejected():
    with pytest.raises(ValidationError):
        config(workers=0)


def test_expected_ga_start_and_rescheduling_run_and_repeat(tmp_path):
    robust = config(policies={"exp": {"planner": "ga", "generations": 1, "start": "ga", "robust": "expected",
                                      "n_scenarios": 2}})
    a, b = (run_one(robust, "exp", 1, tmp_path) for _ in range(2))
    assert a["start_status"] == "GA" and a["reschedulings"] >= 1
    for key in ("wall_time", "planner_time", "commit"):
        a.pop(key), b.pop(key)
    assert a == b


def test_rule_start_never_calls_cpsat_and_repeats(tmp_path, monkeypatch):
    import simulation.experiment as ex

    def no_solver(*_, **__):
        raise AssertionError("CP-SAT called")

    monkeypatch.setattr(ex, "solve", no_solver)
    c = config(workers=8, policies={"rule": {"planner": "rule", "start": "rule"}})
    assert c.digest() != config(workers=8, policies={"rule": {"planner": "rule"}}).digest()
    a, b = (run_one(c, "rule", 1, tmp_path) for _ in range(2))
    assert a["start_status"] == "RULE" and a["planned_makespan"] > 0 and a["reschedulings"] >= 1
    for key in ("wall_time", "planner_time", "commit"):
        a.pop(key), b.pop(key)
    assert a == b


def test_edd_rule_plans_start_and_reschedulings(tmp_path, monkeypatch):
    import simulation.experiment as ex

    def no_spt(*_):
        raise AssertionError("SPT used")

    monkeypatch.setattr(ex, "spt", no_spt)
    c = config(policies={"edd": {"planner": "rule", "start": "rule", "rule": "edd"}})
    row = run_one(c, "edd", 1, tmp_path)
    assert row["start_status"] == "RULE" and row["reschedulings"] >= 1
    assert c.digest() != config(policies={"edd": {"planner": "rule", "start": "rule"}}).digest()


def test_buffered_ga_start_runs(tmp_path):
    buffered = config(policies={"buf": {"planner": "rule", "start": "ga", "generations": 1, "robust": "buffer",
                                        "alpha": 0.8}})
    row = run_one(buffered, "buf", 1, tmp_path)
    assert row["start_status"] == "GA" and row["planned_makespan"] > 0
