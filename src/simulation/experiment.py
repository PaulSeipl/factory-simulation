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
from fractions import Fraction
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

from simulation.arrival_generator import ArrivalParams, day_variants, generate_arrival_instance, nesting_times
from simulation.calendar import days_late, next_cutoff
from simulation.control.nesting import Nesting
from simulation.control.phantoms import is_phantom, phantom_planner, phantom_symmetry
from simulation.control.rescheduling import ReschedulingPolicy, execute
from simulation.control.stability import order_ends, stable_planner
from simulation.io.json_loader import read_model, write_csv, write_jsonl
from simulation.metrics import run_metrics
from simulation.model.compiled import CompiledInstance, compile_instance, compile_visible
from simulation.objectives import (
    OVERTIME,
    TOTAL_COMPLETION,
    TOTAL_TARDINESS,
    buffer_first,
    cutoff_slack,
    expected,
    lexicographic,
    on_orders,
    phantom_objective,
    planner_scenarios,
    promise_tardiness,
    tardiness_overtime_first,
    weighted_tail,
    worker_objective_with_slack,
)
from simulation.planners.buffer import inflate, quantile_factor, shorten
from simulation.planners.by_trigger import by_trigger
from simulation.planners.cpsat import CpSatResult, cpsat_planner, solve
from simulation.planners.dispatching import dispatch_plan, dispatch_planner, ect, edd, spt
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
    # math/05 §3, user 2026-11-29: start shift in working minutes, lost off-shift minutes of an unattended run,
    # an early finish while tardiness or overtime remains, an on-time order losing cutoff buffer (O7, `buffer`)
    max_work_shift: NonNegativeInt | None = None
    max_night_loss: NonNegativeInt | None = None
    early_finish: PositiveInt | None = None
    max_buffer_loss: NonNegativeInt | None = None
    # an order missing more shipping cutoffs than in the anchor by more than this (math/05 §3, user 2026-12-20)
    max_tardiness_increase: NonNegativeInt | None = None
    # minutes by which the repair may extend a worker's planned overtime of a day, never overtime on a day without
    # (math/05 §3, user 2026-12-01). None: 0
    overtime_tolerance: NonNegativeInt | None = None
    # GA only: generations per complete rescheduling (decide the result, as CP-SAT's deterministic time does; the
    # configuration's time_limit is the wall-clock safety net). The GA needs generations, patience or both
    generations: PositiveInt | None = None
    # MCTS only, and required there: iterations per decision N^it (decide the result, as generations do)
    iterations: PositiveInt | None = None
    # the start plan: CP-SAT (default), the GA (with `generations`; math/14 section 4c) or the rule (math/07 step 5)
    start: Literal["cpsat", "ga", "rule"] = "cpsat"
    # the sequencing rule of planner and start "rule", always with ECT; None: SPT (user 2026-12-20)
    rule: Literal["edd"] | None = None
    # GA only: stop after this many generations without a better incumbent (`GaParams.patience`); None: all generations
    patience: PositiveInt | None = None
    # robust GA (math/14 sections 4a, 4b): "expected" scores plans by the expected objective over `n_scenarios` of
    # the planner's own scenarios (start plan and rescheduling); "buffer" plans the start plan with durations
    # inflated to their `alpha` quantile. None: the planned objective
    robust: Literal["expected", "buffer"] | None = None
    n_scenarios: PositiveInt | None = None
    alpha: float | None = Field(default=None, gt=0, lt=1)
    # phantom orders of the next nesting days in the plan (math/33 (N6)), cut from the empty or the loaded shop;
    # needs scripted `days` (the forecast is their mean). None: no phantoms
    phantoms: Literal["empty", "loaded"] | None = None
    # the stability rule of math/05 §3: frozen horizon of one working day and promised shipping cutoffs (O8)
    stable: bool = False
    # its frozen horizon: "day" one working day, p-batches open; "half_shift" half a shift within the current one,
    # none outside it, full p-batch runs fixed (user 2026-12-21, math/05 §6)
    frozen_horizon: Literal["day", "half_shift"] = "day"
    # the planner of a rescheduling after a disturbance (triggers, none an arrival; user 2026-11-30), with the
    # configuration's trigger_time_limit per call and only the tardiness levels (real orders, then promises).
    # None: `planner` for every call
    triggered: Literal["cpsat", "ga"] | None = None
    # weights (kappa_O, kappa_S, kappa_C) of the weighted last level of math/06 (O9): overtime, cutoff-buffer
    # shortfall and total completion of the real orders, in every call, the triggered ones too (user 2026-12-01).
    # Needs scripted `days`. None: the lexicographic levels overtime, then cutoff buffer
    kappa: tuple[NonNegativeInt, NonNegativeInt, NonNegativeInt] | None = None
    # CP-SAT seconds per level for this policy (start plan and full reschedulings), instead of the configuration's
    # time_limit: equal wall clock per call for objectives with fewer levels (user 2026-12-01). None: time_limit
    time_limit: PositiveFloat | None = None
    # "flow": lex(sum_k C_k, overtime) in every call (start plan, full and triggered, CP-SAT and GA), with no tardiness
    # or promise level and the phantoms inside sum_k C_k: the arm `flow` of results/norm-sw/run.py, protocol (149),
    # as an option (2026-12-02). Needs scripted `days`. None: the objectives above
    # "buffer_first": math/06 (O11), lex(real T, promises, phantom T, cutoff-buffer shortfall, overtime, sum C_k of the
    # real orders) in every call, the triggered ones too (user 2026-12-03)
    # "tardiness_overtime": math/06 (O12), (O11) with real T and overtime merged into one level weighted by theta_o
    # (days of tardiness per minute of overtime, required there and only there), in every call (user 2026-12-08)
    objective: Literal["flow", "buffer_first", "tardiness_overtime"] | None = None
    theta_o: Fraction | None = None

    @model_validator(mode="after")
    def check_search_limits(self):
        ga = "ga" in (self.planner, self.start, self.triggered)
        if ga and self.generations is None and self.patience is None:
            raise ValueError("the GA (planner, start or triggered 'ga') needs generations, patience or both")
        if self.generations is not None and not ga:
            raise ValueError("generations needs the GA (planner, start or triggered 'ga')")
        if (self.planner == "mcts") != (self.iterations is not None):
            raise ValueError("iterations is required for planner 'mcts' and only allowed there")
        if self.patience is not None and not ga:
            raise ValueError("patience needs the GA (planner, start or triggered 'ga')")
        if self.triggered is not None and (self.planner not in ("cpsat", "ga") or self.hindsight):
            raise ValueError("triggered needs planner 'cpsat' or 'ga' and the rolling plan (not hindsight)")
        if self.time_limit is not None and self.planner != "cpsat":
            raise ValueError("a policy's time_limit is for planner 'cpsat' only")
        if self.kappa is not None and not any(self.kappa):
            raise ValueError(f"kappa {self.kappa}: at least one weight positive")
        if self.objective is not None and self.kappa is not None:
            raise ValueError(f"objective '{self.objective}' replaces every level: no kappa")
        if (self.objective == "tardiness_overtime") != (self.theta_o is not None):
            raise ValueError("theta_o is required for objective 'tardiness_overtime' and only allowed there")
        if self.theta_o is not None and self.theta_o < 0:
            raise ValueError(f"theta_o must be >= 0, got {self.theta_o}")
        if self.rule is not None and "rule" not in (self.planner, self.start):
            raise ValueError("rule needs planner 'rule' or start 'rule'")
        if self.start == "rule" and self.hindsight:
            raise ValueError("start 'rule' is for the rolling plan, not hindsight (its plan is CP-SAT's)")
        if self.robust is not None and not ga:
            raise ValueError(f"robust '{self.robust}' needs the GA (planner or start 'ga')")
        if self.robust == "buffer" and self.start != "ga":
            raise ValueError("robust 'buffer' shapes the start plan: needs start 'ga'")
        if (self.robust == "expected") != (self.n_scenarios is not None):
            raise ValueError("n_scenarios is required for robust 'expected' and only allowed there")
        if (self.robust == "buffer") != (self.alpha is not None):
            raise ValueError("alpha is required for robust 'buffer' and only allowed there")
        return self


class Days(BaseModel):
    """Scripted arrivals of the schöne Welt (math/07 §3b, user 2026-11-28): `warmup` days of `orders` orders of `size`
    telescopes, `measure` days by `kind`, `runout` days as the warm-up. Metrics `measured_*` cover the orders nested
    on the measured days.

    - constant: every day the mean;
    - one_day: measured day `deviation_day` is variant i of `day_variants(variants_seed, len(seeds))` for the i-th
      seed, so over all seeds the deviating day averages exactly to the mean;
    - daily: every measured day a variant, `day_variants(seed, measure)` (exact mean over the measured days);
    - peak: measured days `peak_start` .. `peak_start + peak_length - 1` have `peak_orders` orders (the forecast of
      the phantoms stays the mean)."""

    model_config = ConfigDict(frozen=True, extra="forbid")
    kind: Literal["constant", "one_day", "daily", "peak"]
    orders: PositiveInt = 4
    size: PositiveInt = 5
    warmup: NonNegativeInt = 5
    measure: PositiveInt = 20
    runout: NonNegativeInt = 5
    size_range: tuple[PositiveInt, PositiveInt] = (2, 8)  # the variants' sizes (the base's count_range)
    size_sigma: PositiveFloat = 0.35  # log-normal sigma of the sizes (the base's count_lognormal)
    deviation_day: NonNegativeInt = 5
    variants_seed: int = 0
    peak_orders: PositiveInt = 5
    peak_start: NonNegativeInt = 5
    peak_length: PositiveInt = 5

    @model_validator(mode="after")
    def check_days(self):
        if self.kind == "one_day" and self.deviation_day >= self.measure:
            raise ValueError(f"deviation_day {self.deviation_day} outside the {self.measure} measured days")
        if self.kind == "peak" and self.peak_start + self.peak_length > self.measure:
            raise ValueError("the peak must lie within the measured days")
        return self

    def schedule(self, seed: int, seeds: tuple[int, ...]) -> tuple[tuple[int, ...], ...]:
        """Sizes of the orders accepted on each working day (`ArrivalParams.days`)."""
        mean = (self.size,) * self.orders
        measured = [mean] * self.measure
        variants = lambda s, n: day_variants(s, n, self.orders, self.size, self.size_range, self.size_sigma)  # noqa: E731
        if self.kind == "one_day":
            measured[self.deviation_day] = variants(self.variants_seed, len(seeds))[seeds.index(seed)]
        elif self.kind == "daily":
            measured = list(variants(seed, self.measure))
        elif self.kind == "peak":
            for d in range(self.peak_start, self.peak_start + self.peak_length):
                measured[d] = (self.size,) * self.peak_orders
        return (mean,) * self.warmup + tuple(measured) + (mean,) * self.runout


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
    # per rescheduling after a disturbance (PolicyConfig.triggered), wall clock for the whole call, CP-SAT and GA alike
    # (user 2026-11-30); CP-SAT splits it evenly over its levels
    trigger_time_limit: PositiveFloat | None = None
    # CP-SAT seconds per full call (start plan and full reschedulings), split evenly over the levels of the policy's
    # objective, so that objectives with fewer levels get the same wall clock per call (user 2026-12-02); the
    # triggered calls split trigger_time_limit the same way. None: time_limit per level
    call_time_limit: PositiveFloat | None = None
    # CP-SAT: time a level leaves unused passes on to the levels below (`solve(call_budget=True)`, math/12 §7c, user
    # 2026-12-03), in the full calls (call_time_limit) and the triggered ones (trigger_time_limit). False: even shares
    call_budget: bool = False
    # scripted arrivals (schöne Welt); then nesting binds every order and the objective is that of the rolling plan
    # (real tardiness, [promises], [phantoms], overtime, cutoff buffer; math/33 §4). None: `arrivals` as given
    days: Days | None = None
    # target utilization of the bottleneck with disturbances (user 2026-11-28): the duration factors get the mean
    # load_target / base_load (math/22 §3); base_load is the bottleneck's utilization without disturbances
    load_target: float | None = Field(default=None, gt=0, lt=1.5)
    base_load: float = Field(default=0.78, gt=0, le=1)  # the schöne Welt's mills without overtime, protocol (122)
    policies: dict[str, PolicyConfig] = Field(min_length=1)

    @model_validator(mode="after")
    def check_days(self):
        if self.days is not None and self.arrivals.days is not None:
            raise ValueError("give the scripted days either in `days` or in `arrivals.days`")
        if bad := sorted(k for k, p in self.policies.items() if p.phantoms is not None and self.days is None):
            raise ValueError(f"policies {bad}: phantoms need scripted `days` (their forecast)")
        if bad := sorted(k for k, p in self.policies.items() if p.kappa is not None and self.days is None):
            raise ValueError(f"policies {bad}: kappa needs scripted `days` (the objective of math/06 (O9))")
        if bad := sorted(k for k, p in self.policies.items() if p.objective is not None and self.days is None):
            raise ValueError(f"policies {bad}: objective needs scripted `days`")
        if bad := sorted(k for k, p in self.policies.items() if (p.stable or p.phantoms) and p.hindsight):
            raise ValueError(f"policies {bad}: phantoms and the stability rule are for the rolling plan, not hindsight")
        return self

    @model_validator(mode="after")
    def check_triggered(self):
        if (self.trigger_time_limit is None) != all(p.triggered is None for p in self.policies.values()):
            raise ValueError("trigger_time_limit is required for policies with `triggered` and only allowed there")
        if self.call_time_limit is not None and (bad := sorted(k for k, p in self.policies.items() if p.time_limit)):
            raise ValueError(f"policies {bad}: a policy's time_limit or the configuration's call_time_limit, not both")
        if self.call_budget and self.call_time_limit is None:
            raise ValueError("call_budget needs call_time_limit (the budget of a full call)")
        return self

    @property
    def mean_factor(self) -> float:
        return 1.0 if self.load_target is None else self.load_target / self.base_load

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
        for k, p in self.policies.items():  # added 2026-11-28
            unset["policies"][k] |= {f for f, v in (("phantoms", None), ("stable", False)) if getattr(p, f) == v}
            unset["policies"][k] |= {f for f in ("max_work_shift", "max_night_loss", "early_finish", "max_buffer_loss")
                                     if getattr(p, f) is None}  # added 2026-11-29
        unset |= {f: True for f in ("days", "load_target") if getattr(self, f) is None}  # added 2026-11-28
        unset |= {"trigger_time_limit": True} if self.trigger_time_limit is None else {}  # added 2026-11-30
        unset |= {"call_time_limit": True} if self.call_time_limit is None else {}  # added 2026-12-02
        unset |= {"call_budget": True} if not self.call_budget else {}  # added 2026-12-03
        for k, p in self.policies.items():
            unset["policies"][k] |= {"triggered"} if p.triggered is None else set()
            unset["policies"][k] |= {f for f in ("kappa", "time_limit", "overtime_tolerance")
                                     if getattr(p, f) is None}  # added 2026-12-01
            unset["policies"][k] |= {"objective"} if p.objective is None else set()  # added 2026-12-02
            unset["policies"][k] |= {"theta_o"} if p.theta_o is None else set()  # added 2026-12-08
            unset["policies"][k] |= {f for f in ("rule", "max_tardiness_increase")
                                     if getattr(p, f) is None}  # added 2026-12-20
            unset["policies"][k] |= {"frozen_horizon"} if p.frozen_horizon == "day" else set()  # added 2026-12-21
        if self.load_target is None:
            unset["base_load"] = True
        return hashlib.sha256(self.model_dump_json(exclude=unset).encode()).hexdigest()[:12]


PLANNER_SEEDS = 1_000_000  # the robust GA's scenario seeds start at PLANNER_SEEDS * (seed + 1): never an episode seed


def _ga_start(ci: CompiledInstance, pc: PolicyConfig, objective, config: ExperimentConfig, seed: int) -> CpSatResult:
    """The GA's start plan (math/14 section 4c), as a CpSatResult so the run row stays the same; with robust
    'buffer' planned on inflated durations and shortened back (section 4b)."""
    rho = quantile_factor(config.sigma, pc.alpha) if pc.robust == "buffer" else 1.0
    limit = config.hindsight_time_limit if pc.hindsight else config.time_limit
    t0 = time.perf_counter()
    r = solve_ga(inflate(ci, rho), objective, GaParams(generations=pc.generations, time_limit=limit, seed=seed,
                                                       patience=pc.patience, workers=config.workers))
    plan = shorten(ci, r.plan.assignments, r.plan.breaks) if rho > 1 else r.plan.assignments
    return CpSatResult(status="GA", schedule=plan, objective=r.value, bound=None,
                       wall_time=time.perf_counter() - t0, breaks=r.plan.breaks,
                       wall_limited=r.timed_out)


def run_one(config: ExperimentConfig, policy_name: str, seed: int, out: Path) -> dict:
    """One episode; returns its CSV row and writes its plan history."""
    commit = _commit()  # at the start: the code this run imported (edits during a long run do not count)
    pc = config.policies[policy_name]
    arrivals = config.arrivals.model_copy(update={"seed": seed})
    if (days := config.days) is not None:  # validated again: the window must cover the scripted days
        n = days.warmup + days.measure + days.runout
        arrivals = ArrivalParams(**dict(arrivals) | {"rates": {}, "days": days.schedule(seed, config.seeds),
                                                      "window_days": 7 * (n // 5 + 2)})
    # release during the run (math/33 (N5)); with scripted days every accepted order is bound at its nesting
    nesting = Nesting(arrivals) if arrivals.norm is not None or days is not None else None
    inst = nesting.instance() if nesting else generate_arrival_instance(arrivals)
    ci, at = compile_instance(inst), compile_visible(inst)
    promises: dict[str, int] = {}  # promised shipping cutoffs (math/05 (O8)), filled by the stability rule
    real = lambda k: not is_phantom(k)  # noqa: E731
    promise = [promise_tardiness(promises)] if pc.stable else []
    tail = [weighted_tail(config.buffer, real, pc.kappa)] if pc.kappa is not None else []  # math/06 (O9)
    if days is None:
        objective = worker_objective_with_slack(config.buffer)
    elif pc.objective == "flow":  # math/06 (O10)
        objective = lexicographic(TOTAL_COMPLETION, OVERTIME)
    elif pc.objective == "buffer_first":  # math/06 (O11)
        objective = buffer_first(config.buffer, is_phantom, promises if pc.stable else None, pc.phantoms is not None)
    elif pc.objective == "tardiness_overtime":  # math/06 (O12)
        objective = tardiness_overtime_first(pc.theta_o, config.buffer, is_phantom, promises if pc.stable else None,
                                             pc.phantoms is not None)
    elif tail:  # the weighted last level instead of overtime, then cutoff buffer
        phantom = [on_orders(TOTAL_TARDINESS, is_phantom, "phantom")] if pc.phantoms is not None else []
        objective = lexicographic(on_orders(TOTAL_TARDINESS, real, "real"), *promise, *phantom, *tail)
    elif pc.phantoms is not None:
        objective = phantom_objective(config.buffer, is_phantom, promises if pc.stable else None)
    else:
        objective = lexicographic(TOTAL_TARDINESS, *([promise_tardiness(promises)] if pc.stable else []), OVERTIME,
                                  cutoff_slack(config.buffer))
    # the robust GA's objective: its own scenarios, seeds disjoint from the episode's (the DES uses `seed` itself)
    planner_objective = objective if pc.robust != "expected" else expected(objective, planner_scenarios(
        config.sigma, range(PLANNER_SEEDS * (seed + 1), PLANNER_SEEDS * (seed + 1) + pc.n_scenarios), config.q,
        config.max_early, config.max_late))
    sequencing = edd if pc.rule == "edd" else spt
    # CP-SAT seconds of a full call: per level, or with call_budget for the whole call
    budget = {"call_budget": True} if config.call_budget else {}
    level_time = pc.time_limit or (config.call_time_limit if config.call_budget else
                                   config.call_time_limit / len(objective.levels or (objective,))
                                   if config.call_time_limit is not None else config.time_limit)
    if not at(0).n_ops:  # nothing known at 0 (no backlog): the first plan comes with the first arrival
        start = CpSatResult(status="EMPTY", schedule=[], objective=None, bound=None, wall_time=0.0)
    elif pc.hindsight:
        start = solve(ci, objective, config.hindsight_time_limit, config.workers, seed,
                      deterministic_time=config.hindsight_deterministic_time)
    elif pc.start == "ga":
        start = _ga_start(ci if pc.hindsight else at(0), pc, planner_objective, config, seed)
    elif pc.start == "rule":
        plan = dispatch_plan(at(0), sequencing, ect)
        start = CpSatResult(status="RULE", schedule=plan.assignments, objective=None, bound=None, wall_time=0.0,
                            breaks=plan.breaks)
    else:
        start = solve(at(0), objective, level_time, config.workers, seed,
                      deterministic_time=config.deterministic_time, **budget)
    if not start.schedule and start.status != "EMPTY":
        raise RuntimeError(f"{config.name}/{policy_name}/{seed}: no start plan ({start.status})")
    planner = {
        "cpsat": lambda: cpsat_planner(level_time, config.workers, seed, objective=objective,
                                       deterministic_time=config.deterministic_time, **budget,
                                       symmetry=phantom_symmetry if pc.phantoms else None),
        "rule": lambda: dispatch_planner(sequencing, ect),
        "ga": lambda: ga_planner(planner_objective, GaParams(generations=pc.generations, time_limit=config.time_limit,
                                                     seed=seed, patience=pc.patience, workers=config.workers)),
        "mcts": lambda: mcts_planner(objective, MctsParams(iterations=pc.iterations, time_limit=config.time_limit)),
    }[pc.planner]()
    if pc.triggered is not None:  # after a disturbance: the tardiness levels only, one budget per call
        short = lexicographic(on_orders(TOTAL_TARDINESS, real, "real"), *promise, *tail)  # with kappa: (O9)'s tail
        short = objective if pc.objective is not None else short  # (O10)-(O12): the full objective
        limit = config.trigger_time_limit
        if pc.triggered == "cpsat":  # the budget over the levels (CP-SAT's limit is per level without call_budget)
            triggered = cpsat_planner(limit if config.call_budget else limit / len(short.levels or (short,)),
                                      config.workers, seed, objective=short,
                                      deterministic_time=config.deterministic_time, **budget,
                                      symmetry=phantom_symmetry if pc.phantoms else None)
        else:
            triggered = ga_planner(short, GaParams(generations=pc.generations, time_limit=limit, seed=seed,
                                                   patience=pc.patience, workers=config.workers, target=0))
        planner = by_trigger(planner, triggered)
    if pc.phantoms is not None:  # the forecast: every nesting weekday the mean day
        forecast = dict.fromkeys(arrivals.nesting_days, (days.size,) * days.orders)
        planner = phantom_planner(planner, nesting, forecast, truncation=pc.phantoms)
    if pc.stable:  # outermost: the promises come from the plan with the phantoms (user 2026-11-28)
        planner = stable_planner(planner, promises, half_shift=pc.frozen_horizon == "half_shift")
    buffer_loss = ({"max_buffer_loss": pc.max_buffer_loss, "buffer": config.buffer}
                   if pc.max_buffer_loss is not None else {})
    policy = ReschedulingPolicy(planner=planner, max_makespan_change=pc.max_makespan_change,
                                max_shift=pc.max_shift, period=pc.period, max_work_shift=pc.max_work_shift,
                                max_night_loss=pc.max_night_loss, early_finish=pc.early_finish,
                                max_tardiness_increase=pc.max_tardiness_increase,
                                overtime_tolerance=pc.overtime_tolerance or 0, **buffer_loss)
    def scenario_for(instance):  # keyed with nesting: an operation's draws do not depend on the packages (math/22)
        return sample_scenario(instance, config.sigma, seed, config.q, config.max_early, config.max_late,
                               keyed=nesting is not None, mean=config.mean_factor)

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
    # every repair and rescheduling, also those that leave the plan unchanged, with its planner time (user 2026-12-21)
    write_jsonl(result.decisions, plans / f"{policy_name}-{seed}-decisions.jsonl")
    # the realized schedule, so that later metrics (e.g. machine hours per day) need no rerun (user 2026-11-26)
    write_jsonl((a.model_dump(mode="json") for a in result.schedule), plans / f"{policy_name}-{seed}-realized.jsonl")
    return {"config": config.name, "config_hash": config.digest(), "commit": commit, "host": socket.gethostname(),
            "policy": policy_name, "seed": seed, "orders": len(inst.orders), "operations": ci.n_ops,
            "start_status": start.status, "start_levels": " ".join(map(str, start.levels)), "start_bound": start.bound,
            "start_wall_limited": start.wall_limited, "wall_time": round(time.perf_counter() - t0, 1),
            "bottleneck_load": bottleneck_load(result.schedule)} | run_metrics(ci, start.schedule, result) | (
        {"mean_pool_time": sum(o.arrival - o.accepted for o in inst.orders) / len(inst.orders),
         "max_pool_time": max(o.arrival - o.accepted for o in inst.orders)} if nesting is not None else {}) | (
        measured(ci, inst, arrivals, days, result.schedule, promises, pc.stable, config.buffer)
        if days is not None else {})


def measured(ci, inst, arrivals: ArrivalParams, days: Days, schedule, promises: dict[str, int], stable: bool,
             buffer: int) -> dict:
    """Metrics over the orders nested on the measured days (math/23): count, tardy orders, missed cutoffs, mean
    lead time from acceptance (minutes), the cutoff-buffer shortfall (minutes, math/04 (O7)), and with the stability
    rule the orders shipping after their promise."""
    times = nesting_times(arrivals, 10**7)
    lo, hi = times[days.warmup], times[days.warmup + days.measure - 1]
    ends, cal = order_ends(ci, schedule), ci.calendar
    orders = [o for o in inst.orders if lo <= o.arrival <= hi]
    late = [days_late(cal, o.due_date, ends[o.id]) for o in orders]
    return {"measured_orders": len(orders), "measured_tardy": sum(x > 0 for x in late),
            "measured_tardy_days": sum(late),
            "measured_lead_time": round(sum(ends[o.id] - o.accepted for o in orders) / max(1, len(orders)), 1),
            "measured_buffer_shortfall": on_orders(cutoff_slack(buffer), {o.id for o in orders}.__contains__,
                                                   "measured").evaluate(ci, schedule)} | (
        {"measured_broken_promises": sum(next_cutoff(cal, ends[o.id]) > promises[o.id] for o in orders
                                         if o.id in promises)} if stable else {})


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
    if processes == 1:
        # in this process: Pool workers are daemonic, so joblib/loky in them falls back to n_jobs=1 and
        # the GA's `workers` would be ignored (UserWarning "Loky-backed parallel loops cannot be called ...")
        for _, c, p, s in todo:
            run_task(c, p, s, out)
        merge(configs, out)
        return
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
