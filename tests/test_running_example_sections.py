"""Route sections of the running example (diagrams/running_example_sections.py, thesis chapter 4): each stored
section instance is planned by CP-SAT, the plan passes the checker, and it shows what the thesis text says."""

import json
from pathlib import Path

from simulation.check.feasibility import check_schedule
from simulation.model.compiled import compile_instance
from simulation.model.instance import Instance
from simulation.planners.cpsat import solve

DIR = Path(__file__).parents[1] / "data" / "instances" / "running-example-sections"


def _plan(name: str):
    ci = compile_instance(Instance.model_validate(json.loads((DIR / f"{name}.json").read_text(encoding="utf-8"))))
    r = solve(ci, time_limit=30, workers=1, seed=0)
    assert r.status == "OPTIMAL"
    assert check_schedule(ci, r.schedule, breaks=r.breaks) == []
    return r


def test_s1_base_machine_choice() -> None:
    r = _plan("s1-base")
    assert r.objective == 240  # both first sides on M1 would end at 300
    first = {a.order_id: a.machine for a in r.schedule if a.op_id == "mill1"}
    assert sorted(first.values()) == ["M1", "M2"]  # one first side takes the slower mill instead of waiting


def test_s3_carriers_runs() -> None:
    r = _plan("s3-carriers")
    assert r.objective == 390  # the drawn plan has this makespan (diagrams/running_example_sections.py)
    ops = {(a.order_id, a.op_id) for a in r.schedule}
    assert {("R1", "setup"), ("R1", "print"), ("R1", "removal")} <= ops
    for k in ("K1", "K2"):
        for mill in ("mill1", "mill2"):  # every mill run has a setup and a removal, as in the main experiments
            assert {(k, f"{mill}/setup"), (k, mill), (k, f"{mill}/removal")} <= ops
    assert not any(a.order_id in "ABC" for a in r.schedule)  # carriers and runs execute every operation here


def test_s4_removal_waits_for_next_shift() -> None:
    r = _plan("s4-workers")
    removal = next(a for a in r.schedule if a.order_id == "R1" and a.op_id == "removal")
    assert removal.start == 24 * 60 and removal.workers == ("W",)  # shift starts at origin


def test_s5_one_sbatch() -> None:
    r = _plan("s5-sbatch")
    assert r.objective == 15 + 2 * 30 and len({a.batch for a in r.schedule}) == 1
