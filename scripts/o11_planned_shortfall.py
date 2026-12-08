"""Planned vs realized cutoff-buffer shortfall of the (O11) short test (protocol (174), user 2026-12-08: why does
(O11) realize more shortfall than the lexicographic objective although it ranks the buffer above overtime?).

    uv run python scripts/o11_planned_shortfall.py [results dir]

Reads the plan histories `plans/<policy>-<seed>.jsonl` (start plan, then the changed assignments of every call and
repair) and the realized schedules of the o11-* configurations; no rerun. Per measured order (nested on a measured
day, as `experiment.measured`) the shortfall sh_k of math/04 (O7) in three schedules:
- `nested`: the plan right after the call that took the order in (its first plan),
- `last_call`: the plan of the last full or triggered call (REPLAN) before the order's completion,
- `realized`: the executed schedule (checked against the row's `measured_buffer_shortfall`).
Order completion is the latest end of the order's own operations: they follow the carrier and run operations by
precedence (checked by the realized sums). Writes `planned_shortfall.csv` into the results directory."""

import csv
import json
import sys
from pathlib import Path

from simulation.arrival_generator import ArrivalParams, nesting_times
from simulation.calendar import days_late, next_cutoff
from simulation.control.nesting import Nesting
from simulation.experiment import ExperimentConfig
from simulation.io.json_loader import read_model
from simulation.model.compiled import compile_instance

ROOT = Path(__file__).parents[1]
RESULTS = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "results-abaki/o11/experiments/results"
CONFIGS = ("o11-constant-undisturbed", "o11-daily-load95", "o11-ga-constant-undisturbed", "o11-ga-daily-load95")


def setup(config: ExperimentConfig, seed: int):
    """Due dates, calendar and measured window of one run, built as `experiment.run_one` builds them."""
    days = config.days
    arrivals = config.arrivals.model_copy(update={"seed": seed})
    n = days.warmup + days.measure + days.runout
    arrivals = ArrivalParams(**dict(arrivals) | {"rates": {}, "days": days.schedule(seed, config.seeds),
                                                  "window_days": 7 * (n // 5 + 2)})
    nesting = Nesting(arrivals)
    due = {o["id"]: o["due_date"] for o in nesting.data["orders"]}
    cal = compile_instance(nesting.instance()).calendar
    times = nesting_times(arrivals, 10**7)
    return due, cal, times[days.warmup], times[days.warmup + days.measure - 1]


def ends(plan) -> dict[str, int]:
    out: dict[str, int] = {}
    for (k, _op), a in plan.items():
        out[k] = max(out.get(k, 0), a["end"])
    return out


def shortfall(cal, buffer: int, d: int, c: int) -> int:
    return max(0, buffer - (max(d, next_cutoff(cal, c)) - c))


def run(config: ExperimentConfig, policy: str, seed: int) -> dict:
    due, cal, lo, hi = setup(config, seed)
    plans = RESULTS / config.name / "plans"
    lines = (plans / f"{policy}-{seed}-realized.jsonl").read_text(encoding="utf-8").splitlines()
    realized = ends({(a["order_id"], a["op_id"]): a for a in map(json.loads, lines)})
    plan: dict = {}
    nested: dict[str, int] = {}  # order -> its C_k in its first plan
    arrival: dict[str, int] = {}
    calls: list[tuple[int, dict[str, int]]] = []  # (t, C_k per order) after every REPLAN/START
    for rec in map(json.loads, (plans / f"{policy}-{seed}.jsonl").read_text(encoding="utf-8").splitlines()):
        plan.update({(c["order_id"], c["op_id"]): c for c in rec["changed"]})
        if rec["type"] in ("START", "REPLAN"):
            e = ends(plan)
            for k in e.keys() - nested.keys() & due.keys():
                nested[k], arrival[k] = e[k], rec["t"]
            calls.append((rec["t"], {k: e[k] for k in e if k in due}))
    measured = [k for k in due if k in arrival and lo <= arrival[k] <= hi]
    last = {k: next(e[k] for t, e in reversed(calls) if t < realized[k] and k in e) for k in measured}
    buf = config.buffer
    return {"config": config.name, "policy": policy, "seed": seed, "measured_orders": len(measured),
            "sh_nested": sum(shortfall(cal, buf, due[k], nested[k]) for k in measured),
            "sh_last_call": sum(shortfall(cal, buf, due[k], last[k]) for k in measured),
            "sh_realized": sum(shortfall(cal, buf, due[k], realized[k]) for k in measured),
            "tardy_days_nested": sum(days_late(cal, due[k], nested[k]) for k in measured),
            "tardy_days_last_call": sum(days_late(cal, due[k], last[k]) for k in measured),
            "tardy_days_realized": sum(days_late(cal, due[k], realized[k]) for k in measured),
            # the realized shortfall of the orders that ship on time; the rest is that of late orders (before the
            # later cutoff they ship with)
            "sh_realized_on_time": sum(shortfall(cal, buf, due[k], realized[k]) for k in measured
                                       if days_late(cal, due[k], realized[k]) == 0)}


if __name__ == "__main__":
    rows = []
    for name in CONFIGS:
        config = read_model(ROOT / "experiments" / f"{name}.json", ExperimentConfig)
        for f in sorted((RESULTS / name / "rows").glob("*.json")):
            r = json.loads(f.read_text())
            row = run(config, r["policy"], r["seed"])
            # the reconstruction must reproduce the run's own metrics
            assert row["measured_orders"] == r["measured_orders"], (row, r["measured_orders"])
            assert row["sh_realized"] == r["measured_buffer_shortfall"], (row, r["measured_buffer_shortfall"])
            assert row["tardy_days_realized"] == r["measured_tardy_days"], (row, r["measured_tardy_days"])
            rows.append(row)
            print(*row.values())  # noqa: T201
    with open(RESULTS / "planned_shortfall.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
