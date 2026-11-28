"""Arrival experiments (math/07_order-arrivals.md §6): configuration, one run, parallel runner.

    uv run experiment list                      # every run (index, configuration, policy, seed)
    uv run experiment list --missing            # only runs this host has no row for (current configuration hash)
    uv run experiment run arrivals-rate6 [...]  # by name (experiments/<name>.json) or path; no name: all;
                                                # skips runs this host has done (--restart: all); --policy, --seed
    uv run experiment task --index 7            # one run by index (Slurm: index from SLURM_ARRAY_TASK_ID)
    uv run experiment merge                     # row files -> one CSV per configuration

Each run writes its row (`<out>/<config>/rows/<policy>-<seed>.json`, with the configuration hash, the git commit
and the host) and its plan history as JSON Lines (`<out>/<config>/plans/<policy>-<seed>.jsonl`: the start plan,
then every plan the factory receives as a change set); `merge` (also at the end of `run`) writes one CSV per
configuration from the rows whose hash matches the configuration. CP-SAT runs with one thread, a fixed seed and a
deterministic limit, so a run is reproducible; all policies of one seed start from the same instance and scenario.
"""

import argparse
import hashlib
import json
import os
import socket
import subprocess
import sys
import time
from multiprocessing import Pool
from pathlib import Path
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    NonNegativeFloat,
    NonNegativeInt,
    PositiveFloat,
    PositiveInt,
    model_validator,
)

from simulation.arrival_generator import ArrivalParams, generate_arrival_instance
from simulation.control.nesting import Nesting
from simulation.control.rescheduling import ReschedulingPolicy, execute
from simulation.io.json_loader import read_model, write_csv, write_jsonl
from simulation.metrics import run_metrics
from simulation.model.compiled import CompiledInstance, compile_instance, compile_visible
from simulation.objectives import expected, planner_scenarios, worker_objective_with_slack
from simulation.planners.buffer import inflate, quantile_factor, shorten
from simulation.planners.cpsat import CpSatResult, cpsat_planner, solve
from simulation.planners.dispatching import dispatch_planner, ect, spt
from simulation.planners.ga import GaParams, ga_planner, solve_ga
from simulation.planners.mcts import MctsParams, mcts_planner
from simulation.sim.scenario import sample_scenario


class PolicyConfig(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")
    # complete rescheduling with the worker objective: CP-SAT, SPT + ECT, the GA (math/14) or MCTS (math/15)
    planner: Literal["cpsat", "rule", "ga", "mcts"]
    # hindsight: start from a plan of the full instance (every arrival known) and never see arrivals as events
    hindsight: bool = False
    max_makespan_change: NonNegativeInt | None = None  # thresholds of math/05 §3
    max_shift: NonNegativeInt | None = None
    period: NonNegativeInt | None = None
    # GA only, and required there: generations per complete rescheduling (decide the result, as CP-SAT's
    # deterministic time does; the configuration's time_limit is the wall-clock safety net)
    generations: PositiveInt | None = None
    # MCTS only, and required there: iterations per decision N^it (decide the result, as generations do)
    iterations: PositiveInt | None = None
    # the start plan: CP-SAT (default) or the GA (with `generations`); math/14 section 4c
    start: Literal["cpsat", "ga"] = "cpsat"
    # GA only: stop after this many generations without a better incumbent (`GaParams.patience`); None: all generations
    patience: PositiveInt | None = None
    # robust GA (math/14 sections 4a, 4b): "expected" scores plans by the expected objective over `n_scenarios` of
    # the planner's own scenarios (start plan and rescheduling); "buffer" plans the start plan with durations
    # inflated to their `alpha` quantile. None: the planned objective
    robust: Literal["expected", "buffer"] | None = None
    n_scenarios: PositiveInt | None = None
    alpha: float | None = Field(default=None, gt=0, lt=1)

    @model_validator(mode="after")
    def check_search_limits(self):
        ga = "ga" in (self.planner, self.start)
        if ga != (self.generations is not None):
            raise ValueError("generations is required for the GA (planner or start 'ga') and only allowed there")
        if (self.planner == "mcts") != (self.iterations is not None):
            raise ValueError("iterations is required for planner 'mcts' and only allowed there")
        if self.patience is not None and not ga:
            raise ValueError("patience needs the GA (planner or start 'ga')")
        if self.robust is not None and not ga:
            raise ValueError(f"robust '{self.robust}' needs the GA (planner or start 'ga')")
        if self.robust == "buffer" and self.start != "ga":
            raise ValueError("robust 'buffer' shapes the start plan: needs start 'ga'")
        if (self.robust == "expected") != (self.n_scenarios is not None):
            raise ValueError("n_scenarios is required for robust 'expected' and only allowed there")
        if (self.robust == "buffer") != (self.alpha is not None):
            raise ValueError("alpha is required for robust 'buffer' and only allowed there")
        return self


class ExperimentConfig(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")
    name: str
    arrivals: ArrivalParams  # its seed is replaced by each seed of `seeds`
    seeds: tuple[int, ...] = Field(min_length=1)
    sigma: NonNegativeFloat = 0.2  # scenario (math/22)
    q: float = Field(default=0.5, ge=0, le=1)
    max_early: NonNegativeInt = 5
    max_late: NonNegativeInt = 5
    buffer: NonNegativeInt = 60  # cutoff slack of the worker objective (math/04 (O7))
    time_limit: PositiveFloat = 120.0  # per CP-SAT call (wall clock, a safety net; 30 s cut 12 % of hindsight calls)
    deterministic_time: PositiveFloat = 5.0  # per CP-SAT call (work-based: decides the result)
    hindsight_time_limit: PositiveFloat = 600.0  # the start plan of the full instance
    hindsight_deterministic_time: PositiveFloat = 120.0
    # CP-SAT threads per call (start plan and rescheduling). Above 1 the result is not reproducible: it depends on
    # thread timing, so the machine and its load enter the plans (one machine type per table, scripts/README.md)
    workers: PositiveInt = 1
    policies: dict[str, PolicyConfig] = Field(min_length=1)

    @model_validator(mode="after")
    def check_hindsight(self):
        if self.arrivals.norm is not None and (bad := sorted(k for k, p in self.policies.items() if p.hindsight)):
            raise ValueError(f"policies {bad}: hindsight needs fixed arrivals, but with a norm they come from the run "
                             "(math/33)")
        return self

    def digest(self) -> str:
        # generations, iterations (added 2026-11-22) only where set: older configurations keep their hash and so their
        # result rows
        unset = {"policies": {k: {f for f in ("generations", "iterations", "robust", "n_scenarios", "alpha", "patience")
                                  if getattr(p, f) is None} | ({"start"} if p.start == "cpsat" else set())
                              for k, p in self.policies.items()}}  # start, robust, ... added 2026-11-23
        if self.workers == 1:  # added 2026-11-28
            unset["workers"] = True
        return hashlib.sha256(self.model_dump_json(exclude=unset).encode()).hexdigest()[:12]


PLANNER_SEEDS = 1_000_000  # the robust GA's scenario seeds start at PLANNER_SEEDS * (seed + 1): never an episode seed


def _ga_start(ci: CompiledInstance, pc: PolicyConfig, objective, config: ExperimentConfig, seed: int) -> CpSatResult:
    """The GA's start plan (math/14 section 4c), as a CpSatResult so the run row stays the same; with robust
    'buffer' planned on inflated durations and shortened back (section 4b)."""
    rho = quantile_factor(config.sigma, pc.alpha) if pc.robust == "buffer" else 1.0
    limit = config.hindsight_time_limit if pc.hindsight else config.time_limit
    t0 = time.perf_counter()
    r = solve_ga(inflate(ci, rho), objective, GaParams(generations=pc.generations, time_limit=limit, seed=seed, patience=pc.patience))
    plan = shorten(ci, r.plan.assignments, r.plan.breaks) if rho > 1 else r.plan.assignments
    return CpSatResult(status="GA", schedule=plan, objective=r.value, bound=None,
                       wall_time=time.perf_counter() - t0, breaks=r.plan.breaks,
                       wall_limited=r.generations < pc.generations)


def run_one(config: ExperimentConfig, policy_name: str, seed: int, out: Path) -> dict:
    """One episode; returns its CSV row and writes its plan history."""
    commit = _commit()  # at the start: the code this run imported (edits during a long run do not count)
    pc = config.policies[policy_name]
    arrivals = config.arrivals.model_copy(update={"seed": seed})
    nesting = Nesting(arrivals) if arrivals.norm is not None else None  # release during the run (math/33 (N5))
    inst = nesting.instance() if nesting else generate_arrival_instance(arrivals)
    ci, at = compile_instance(inst), compile_visible(inst)
    objective = worker_objective_with_slack(config.buffer)
    # the robust GA's objective: its own scenarios, seeds disjoint from the episode's (the DES uses `seed` itself)
    planner_objective = objective if pc.robust != "expected" else expected(objective, planner_scenarios(
        config.sigma, range(PLANNER_SEEDS * (seed + 1), PLANNER_SEEDS * (seed + 1) + pc.n_scenarios), config.q,
        config.max_early, config.max_late))
    if not at(0).n_ops:  # nothing known at 0 (no backlog): the first plan comes with the first arrival
        start = CpSatResult(status="EMPTY", schedule=[], objective=None, bound=None, wall_time=0.0)
    elif pc.hindsight:
        start = solve(ci, objective, config.hindsight_time_limit, config.workers, seed,
                      deterministic_time=config.hindsight_deterministic_time)
    elif pc.start == "ga":
        start = _ga_start(ci if pc.hindsight else at(0), pc, planner_objective, config, seed)
    else:
        start = solve(at(0), objective, config.time_limit, config.workers, seed,
                      deterministic_time=config.deterministic_time)
    if not start.schedule and start.status != "EMPTY":
        raise RuntimeError(f"{config.name}/{policy_name}/{seed}: no start plan ({start.status})")
    planner = {
        "cpsat": lambda: cpsat_planner(config.time_limit, config.workers, seed, objective=objective,
                                       deterministic_time=config.deterministic_time),
        "rule": lambda: dispatch_planner(spt, ect),
        "ga": lambda: ga_planner(planner_objective, GaParams(generations=pc.generations, time_limit=config.time_limit,
                                                     seed=seed, patience=pc.patience)),
        "mcts": lambda: mcts_planner(objective, MctsParams(iterations=pc.iterations, time_limit=config.time_limit)),
    }[pc.planner]()
    policy = ReschedulingPolicy(planner=planner, max_makespan_change=pc.max_makespan_change,
                                max_shift=pc.max_shift, period=pc.period)
    def scenario_for(instance):  # keyed with nesting: an operation's draws do not depend on the packages (math/22)
        return sample_scenario(instance, config.sigma, seed, config.q, config.max_early, config.max_late,
                               keyed=nesting is not None)

    t0 = time.perf_counter()
    result = execute(ci, start.schedule, scenario_for(inst), policy, start.breaks,
                     visible=None if pc.hindsight else at, keep_history=True, nesting=nesting,
                     scenario_for=scenario_for)
    if nesting is not None:  # the instance of every order as nesting bound it
        inst = nesting.instance()
        ci = compile_instance(inst)
    plans = out / config.name / "plans"
    plans.mkdir(parents=True, exist_ok=True)
    write_jsonl(result.history, plans / f"{policy_name}-{seed}.jsonl")
    return {"config": config.name, "config_hash": config.digest(), "commit": commit, "host": socket.gethostname(),
            "policy": policy_name, "seed": seed, "orders": len(inst.orders), "operations": ci.n_ops,
            "start_status": start.status, "start_levels": " ".join(map(str, start.levels)), "start_bound": start.bound,
            "start_wall_limited": start.wall_limited, "wall_time": round(time.perf_counter() - t0, 1),
            "bottleneck_load": bottleneck_load(result.schedule)} | run_metrics(ci, start.schedule, result) | (
        {"mean_pool_time": sum(o.arrival - o.accepted for o in inst.orders) / len(inst.orders),
         "max_pool_time": max(o.arrival - o.accepted for o in inst.orders)} if nesting is not None else {})


def bottleneck_load(schedule) -> float:
    """Largest share of the realized makespan that one machine is busy (around the clock; machines run at night)."""
    busy: dict[str, int] = {}
    for a in schedule:
        if a.machine is not None:
            busy[a.machine] = busy.get(a.machine, 0) + a.end - a.start
    return round(max(busy.values(), default=0) / max(a.end for a in schedule), 3)


def _commit() -> str:
    try:
        sha = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, check=True)
        dirty = subprocess.run(["git", "status", "--porcelain", "--", "src"], capture_output=True, text=True)
        return sha.stdout.strip() + ("+dirty" if dirty.stdout.strip() else "")
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


CONFIGS = Path("experiments")


def load(names: list[str]) -> list[ExperimentConfig]:
    """Configurations by name (experiments/<name>.json) or path; no names: every file in experiments/."""
    paths = [Path(n) if n.endswith(".json") else CONFIGS / f"{n}.json" for n in names] or sorted(CONFIGS.glob("*.json"))
    for path in paths:
        if not path.is_file():
            raise SystemExit(f"no configuration {path}")
    return [read_model(path, ExperimentConfig) for path in paths]


def tasks(configs: list[ExperimentConfig]) -> list[tuple[ExperimentConfig, str, int]]:
    """Every (configuration, policy, seed) in a fixed order; the index of a run is its position here."""
    return [(c, p, s) for c in configs for p in c.policies for s in c.seeds]


def run_task(config: ExperimentConfig, policy: str, seed: int, out: Path) -> Path:
    """One run; its row goes to its own file, so runs on several machines never write the same file."""
    row = run_one(config, policy, seed, out)
    path = out / config.name / "rows" / f"{policy}-{seed}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(row) + "\n", encoding="utf-8")
    return path


def merge(configs: list[ExperimentConfig], out: Path) -> None:
    """One CSV per configuration from its row files, in task order; rows of another configuration hash (the file
    changed since) or missing runs are reported, not merged."""
    for c in configs:
        rows, missing = [], []
        for _, p, s in tasks([c]):
            path = out / c.name / "rows" / f"{p}-{s}.json"
            row = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None
            if row is None or row["config_hash"] != c.digest():
                missing.append(f"{p}-{s}")
            else:
                rows.append(row)
        if missing:
            note = f"{c.name}: {len(missing)} runs missing or from another configuration: {' '.join(missing)}"
            print(note, file=sys.stderr)  # noqa: T201
        if rows:
            keys = list(dict.fromkeys(k for r in rows for k in r))  # columns can differ by policy (e.g. no replans)
            write_csv([{k: r.get(k) for k in keys} for r in rows], out / f"{c.name}.csv")


def done(config: ExperimentConfig, policy: str, seed: int, out: Path) -> bool:
    """A row of this configuration hash from this host; a row of another machine does not count (timings differ)."""
    path = out / config.name / "rows" / f"{policy}-{seed}.json"
    if not path.is_file():
        return False
    row = json.loads(path.read_text(encoding="utf-8"))
    return row["config_hash"] == config.digest() and row.get("host") == socket.gethostname()


def select(configs: list[ExperimentConfig], policies=(), seeds=(), missing_in: Path | None = None):
    """(index, configuration, policy, seed) of `tasks`, the index unchanged: only the given policies and seeds (none:
    all) and, with `missing_in`, only the runs not `done` there."""
    known_p, known_s = {p for c in configs for p in c.policies}, {s for c in configs for s in c.seeds}
    if bad := sorted(set(policies) - known_p) + sorted(set(seeds) - known_s):
        raise SystemExit(f"not in these configurations: {' '.join(map(str, bad))}")
    return [(i, c, p, s) for i, (c, p, s) in enumerate(tasks(configs))
            if (not policies or p in policies) and (not seeds or s in seeds)
            and (missing_in is None or not done(c, p, s, missing_in))]


def run(configs: list[ExperimentConfig], out: Path, processes: int | None = None, policies=(), seeds=(),
        restart: bool = False) -> None:
    """The selected runs in parallel (without `restart`: only those this host has not done), then merge."""
    todo = select(configs, policies, seeds, None if restart else out)
    print(f"{len(todo)} runs to do", file=sys.stderr)  # noqa: T201
    with Pool(processes) as pool:
        # chunksize=1: the default hands each worker a block of ~len/(4*processes) neighbouring runs, so the
        # hindsight runs (neighbours in `tasks`) queue behind one worker while the others idle
        pool.starmap(run_task, [(c, p, s, out) for _, c, p, s in todo], chunksize=1)
    merge(configs, out)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="experiment", description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    for name, text in [("list", "show every run with its index"), ("run", "run configurations in parallel"),
                       ("task", "run one run by index"), ("merge", "write the CSVs from the row files")]:
        cmd = sub.add_parser(name, help=text)
        if name == "task":
            cmd.add_argument("--index", type=int, default=None, help="index from `list` (default: SLURM_ARRAY_TASK_ID)")
        cmd.add_argument("configs", nargs="*", help="names in experiments/ or paths (default: all)")
        cmd.add_argument("--out", type=Path, default=Path("experiments/results"))
        if name in ("list", "run"):
            cmd.add_argument("--policy", action="append", default=[], help="only this policy (repeatable)")
            cmd.add_argument("--seed", type=int, action="append", default=[], help="only this seed (repeatable)")
        if name == "list":
            cmd.add_argument("--missing", action="store_true", help="only runs without a row from this host")
        if name == "run":
            cmd.add_argument("--processes", type=int, default=None, help="default: number of CPUs")
            cmd.add_argument("--restart", action="store_true", help="also rerun runs this host has done")
    args = parser.parse_args(argv)
    configs = load(args.configs)
    if args.command == "list":
        for i, c, p, s in select(configs, args.policy, args.seed, args.out if args.missing else None):
            print(f"{i:4d}  {c.name:<28} {p:<22} {s}")  # noqa: T201
    elif args.command == "run":
        run(configs, args.out, args.processes, args.policy, args.seed, args.restart)
    elif args.command == "task":
        index = args.index if args.index is not None else int(os.environ.get("SLURM_ARRAY_TASK_ID", -1))
        all_tasks = tasks(configs)
        if not 0 <= index < len(all_tasks):
            raise SystemExit(f"task index {index} outside 0..{len(all_tasks) - 1}")
        c, p, s = all_tasks[index]
        print(run_task(c, p, s, args.out))  # noqa: T201
    else:
        merge(configs, args.out)


if __name__ == "__main__":
    main()
