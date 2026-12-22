"""Runs the ablation of the rescheduling policy seed by seed, so that an abort leaves complete comparisons.

    uv run python scripts/run_ablation.py                       # every open run (continues after a stop)
    uv run python scripts/run_ablation.py --smoke --out <dir>   # 3 short days, 5 s / 3 s per call, seed 101, every arm
    uv run python scripts/run_ablation.py --config <name> --run full-101 --out <dir>    # this run only (cluster)

One run at a time in this process (the GA uses every core). Besides the files of `experiment run`, every complete
rescheduling is recorded with what it changes in the near term (math/23 (M11)) in `<out>/<config>/stability/`, and
the row gets the sums and the promise metrics of (M12), by one rule for every arm. The recorder wraps
`rescheduling._reschedule`, because the plan history holds the repair and the rescheduling of one time point as one
change; it changes no decision."""

import argparse
import json
from pathlib import Path

from simulation import experiment
from simulation.arrival_generator import nesting_times
from simulation.calendar import days_late, next_cutoff
from simulation.control import rescheduling
from simulation.control.stability import order_ends, same_time_working_days_later
from simulation.io.json_loader import write_jsonl
from simulation.metrics import near_term_changes
from simulation.model.schedule import Assignment

REPEAT, REPEAT_SEEDS = "full-repeat", {
    "ablation-daily-load95": (101, 102), "ablation2-daily-load95": (101,), "ablation3-peak-load95": (101,)}


class Recorder:
    """The near-term changes and the promises of one run; stands in for `rescheduling._reschedule`."""

    def __init__(self, inner):
        self.inner, self.changes, self.promises, self.ci = inner, [], {}, None

    def __call__(self, ci, snap, repaired, repaired_breaks, policy, decisions, triggers):
        plan = self.inner(ci, snap, repaired, repaired_breaks, policy, decisions, triggers)
        until = same_time_working_days_later(ci.calendar, snap.t, 1)
        started = {(f.order_id, f.op_id) for f in snap.frozen}
        self.changes.append({"t": snap.t, "triggers": triggers}
                            | near_term_changes(repaired, plan.assignments, started, until))
        self.ci = ci  # the last call is at or after the last arrival: it holds every order
        for k, end in order_ends(ci, plan.assignments).items():  # the rule of math/05 (O8), whether or not planned with
            self.promises.setdefault(k, next_cutoff(ci.calendar, end))
        return plan


def extra_metrics(config, rec: Recorder, realized: list[Assignment]) -> dict:
    """(M11) summed over the run and (M12) over the measured orders with a promise."""
    ci, cal, days = rec.ci, rec.ci.calendar, config.days
    times = nesting_times(config.arrivals, 10**7)
    lo, hi = times[days.warmup], times[days.warmup + days.measure - 1]
    ends, due = order_ends(ci, realized), dict(zip(ci.order_ids, ci.due_date, strict=True))
    orders = [k for k, a in zip(ci.order_ids, ci.arrival, strict=True) if lo <= a <= hi and k in rec.promises]
    late = [days_late(cal, rec.promises[k], ends[k]) for k in orders]
    total = {k: sum(c[k] for c in rec.changes) for k in rec.changes[0] if k not in ("t", "triggers")}
    return {f"near_term_{k}": v for k, v in total.items()} | {
        "near_term_share": round(total["changed"] / max(1, total["near"]), 4),
        "promise_tardy": sum(x > 0 for x in late), "promise_tardy_days": sum(late),
        "promise_days_after_due": sum(days_late(cal, due[k], rec.promises[k]) for k in orders)}


def run(config, policy: str, seed: int, out: Path) -> dict:
    inner = rescheduling._reschedule
    rescheduling._reschedule = rec = Recorder(inner)
    try:
        row = experiment.run_one(config, policy, seed, out)
    finally:
        rescheduling._reschedule = inner
    folder = out / config.name
    lines = (folder / "plans" / f"{policy}-{seed}-realized.jsonl").read_text(encoding="utf-8").splitlines()
    row |= extra_metrics(config, rec, [Assignment.model_validate_json(x) for x in lines])
    if "measured_broken_promises" in row and row["measured_broken_promises"] != row["promise_tardy"]:
        raise RuntimeError(f"{policy}-{seed}: promises recomputed {row['promise_tardy']}, "
                           f"in the run {row['measured_broken_promises']}")
    for name in ("stability", "rows"):
        (folder / name).mkdir(parents=True, exist_ok=True)
    write_jsonl(rec.changes, folder / "stability" / f"{policy}-{seed}.jsonl")
    (folder / "rows" / f"{policy}-{seed}.json").write_text(json.dumps(row) + "\n", encoding="utf-8")
    return row


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, default=Path("results/ablation"))
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--config", default="ablation2-daily-load95")
    parser.add_argument("--run", help="<policy>-<seed>: only this run")
    args = parser.parse_args()
    config = experiment.load([args.config])[0]
    repeats = REPEAT_SEEDS[config.name]
    if args.smoke:
        config = config.model_copy(update={
            "name": "ablation-smoke", "seeds": (101,), "time_limit": 5.0, "trigger_time_limit": 3.0,
            "days": config.days.model_copy(update={"warmup": 1, "measure": 1, "runout": 1, "peak_start": 0,
                                                    "peak_length": 1})})
    arms = [p for p in config.policies if p != REPEAT]
    todo = [(p, s) for s in config.seeds for p in arms] + [(REPEAT, s) for s in repeats if s in config.seeds]
    if args.run:
        todo = [(p, s) for p, s in todo if f"{p}-{s}" == args.run]
        if not todo:
            parser.error(f"no run {args.run} in {config.name}")
    for policy, seed in todo:
        if experiment.done(config, policy, seed, args.out):
            continue
        row = run(config, policy, seed, args.out)
        print(policy, seed, {k: row[k] for k in (  # noqa: T201
            "wall_time", "planner_time", "reschedulings", "measured_tardy_days", "overtime", "near_term_near",
            "near_term_changed", "promise_tardy_days")}, flush=True)
    if not args.run:  # single runs share the folder; `experiment merge <name> --out <dir>` at the end
        experiment.merge([config], args.out)
