"""Biased random-key genetic algorithm (BRKGA) with the dispatcher as decoder (math/14_genetic-algorithm.md).

A chromosome is a vector of 5|O| keys in [0, 1) (Bean 1994): per operation a priority key, a machine key, a delay key,
an overtime key and a join key. `decode` turns any vector into a feasible plan through `dispatch_plan`: the priority key is the
sequencing rule (smaller first), the machine key picks the machine from M_o, delay key ζ lets scheduling iteration ζ
look D_ζ = (D^max + 1)^key - 1 minutes past the earliest start (parameterized active schedules, Gonçalves et al. 2005;
the logarithmic map is own: most keys give a few minutes), and
the overtime key lets o's shares run up to key · max overtime past shift end (own), and a join key of at least 1/2 keeps
o out of other operations' s-batches (own; 0, as encoded, joins like the rules). So no operator needs repair:
every child is a valid vector and decodes to a feasible plan. From a snapshot the decoder keeps the frozen part.

One generation (Gonçalves et al. 2011): the N^el best are copied, N^mut new random vectors are added, the rest are
children of an elite and a non-elite parent, each key from the elite parent with probability α^in. The population
starts with the current plan (warm start, rescheduling) and the rule plans encoded as keys; the best rule plan is the
first incumbent, so the result is never worse than the best rule under the objective.

With `workers` > 1 the vectors of one generation (and the random part of the seeding) are decoded and ranked in
worker processes (master-slave, math/14): the parent draws all vectors of a generation first, which uses the random
numbers in the same order as the serial loop, so with a generation limit and no time limit the result equals the
serial one. The time limit is then checked after every generation instead of after every decode.
"""

import random
import time
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING

from joblib import Parallel, delayed

from simulation.check.feasibility import check_schedule
from simulation.model.compiled import CompiledInstance
from simulation.model.schedule import Assignment, Plan
from simulation.objectives import MAKESPAN, Objective
from simulation.planners.by_trigger import disturbed
from simulation.planners.dispatching import ASSIGNMENT_RULES, SEQUENCING_RULES, dispatch_plan, ect, edd
from simulation.sim.snapshot import with_frozen_horizon

if TYPE_CHECKING:
    from simulation.sim.snapshot import Snapshot

type Chromosome = list[float]
type Rank = int  # objective value, smaller is better
N_KEYS = 5  # keys per operation: priority, machine, delay, overtime, join


@dataclass(frozen=True, slots=True)
class GaParams:
    population: int = 100  # N^pop (own choice)
    elite: float = 0.1  # N^el / N^pop (Gonçalves et al. 2011, p. 478: TOP 10 %)
    mutants: float = 0.2  # N^mut / N^pop (ibid.: BOT 20 %)
    inherit: float = 0.7  # α^in, probability of a key from the elite parent (ibid.: CProb 0.7)
    delay_max: int = 100  # D^max, minutes of the longest delay (user 2026-11-20; median key 0.5 gives 9 minutes)
    join: bool = True  # False: the join keys are ignored, every partner joins (greedy, as the rules; for comparisons)
    generations: int | None = None  # stop after this many generations; None: only the time limit
    time_limit: float | None = 10.0  # seconds, checked after every decode; None: only the generation limit
    seed: int = 0
    # stop after this many completed generations without a better incumbent (stagnation rule, math/14 section 3);
    # None: only the generation and time limits
    patience: int | None = None
    workers: int = 1  # processes that decode and rank (master-slave); 1: serial in this process
    # stop as soon as the incumbent reaches this value: a known lower bound of the objective (0 for tardiness);
    # None: no such stop (an objective can be negative, e.g. a slack bonus)
    target: Rank | None = None


    def __post_init__(self):
        if self.generations is None and self.time_limit is None:
            raise ValueError("give a generation limit, a time limit or both")
        if self.workers < 1:
            raise ValueError(f"workers {self.workers}: at least one")
        if self.patience is not None and self.patience < 1:
            raise ValueError(f"patience {self.patience}: at least one generation")
        n_el, n_mut = self.n_elite, self.n_mutants
        if n_el < 1 or n_el + n_mut >= self.population:
            raise ValueError(f"population {self.population}: needs at least one elite and one child "
                             f"(elite {n_el}, mutants {n_mut})")

    @property
    def n_elite(self) -> int:
        return round(self.elite * self.population)

    @property
    def n_mutants(self) -> int:
        return round(self.mutants * self.population)


@dataclass(frozen=True, slots=True)
class GaResult:
    plan: Plan
    value: int  # objective value of the plan
    generations: int  # completed generations
    evaluations: int  # decoded plans (rule plans and chromosomes)
    history: tuple[int, ...]  # incumbent's value after the seeding and after every generation
    timed_out: bool = False  # the time limit ended the search (not the generation limit or the patience)
    # what the search adds to its starting plans (math/14 §3b): the best plan of the first population, random vectors
    # included (value history[0]); the best rule plan alone (None: the time limit came first); rule plans decoded
    start_plan: Plan | None = None
    rule_plan: Plan | None = None
    rule_plans: int = 0


def delay(key: float, delay_max: int) -> int:
    """D_ζ = round((D^max + 1)^key - 1): 0 at key 0, D^max at key 1, logarithmic in between."""
    return round((delay_max + 1) ** key - 1)


def decode(ci: CompiledInstance, genes: Sequence[float], delay_max: int, snapshot: Snapshot | None = None,
           join: bool = True) -> Plan:
    """The feasible plan of a chromosome (module docstring); from a snapshot with its frozen part. `join` False:
    the join keys are ignored, every partner joins."""
    n = ci.n_ops
    seq, mach = genes[:n], genes[n:2 * n]

    def sequencing(_ci, _state, o, _m, _p):
        return (seq[o],)

    def assignment(_ci, _state, o):
        opts = ci.options[o]
        return opts[int(mach[o] * len(opts))][0]

    max_ot = ci.calendar.max_overtime if ci.calendar is not None else 0
    return dispatch_plan(ci, sequencing, assignment, snapshot, delay=[delay(g, delay_max) for g in genes[2 * n:3 * n]],
                         overtime=[round(g * max_ot) for g in genes[3 * n:4 * n]],
                         join=[g < 0.5 for g in genes[4 * n:5 * n]] if join else None)


def _ranks(ci: CompiledInstance, objective: Objective, snapshot: Snapshot | None, delay_max: int, join: bool,
           vectors: Sequence[Chromosome]) -> list[Rank]:
    """Objective values of decoded vectors; runs in a worker process (only the ranks travel back, not the plans)."""
    ranks = []
    for genes in vectors:
        plan = decode(ci, genes, delay_max, snapshot, join)
        ranks.append(objective.evaluate(ci, plan.assignments, plan.breaks))
    return ranks


def warm_workers(workers: int) -> None:
    """Start the worker processes and their imports once, so the first GA call does not pay for it (about 2 s)."""
    if workers > 1:
        Parallel(n_jobs=workers)(delayed(_ranks)(None, None, None, 0, True, []) for _ in range(workers))


def encode(ci: CompiledInstance, plan: Sequence[Assignment]) -> Chromosome:
    """Keys that rank the plan's operations by start, pick its machines, wait nowhere, plan no overtime and join every
    s-batch (delay, overtime and join keys 0). Operations the plan lacks (arrived since) rank after all others, machine key 0.5. Decoding the
    keys need not give the plan back exactly: the decoder only reproduces what a non-delay pass reaches."""
    n = ci.n_ops
    by_op = {ci.op_index[a.order_id, a.op_id]: a for a in plan}
    order = sorted(range(n), key=lambda o: (o not in by_op, by_op[o].start if o in by_op else 0, o))
    rank = {o: i for i, o in enumerate(order)}
    mach = []
    for o in range(n):
        ms = [m for m, _ in ci.options[o]]
        a = by_op.get(o)
        m = ci.machine_index.get(a.machine) if a is not None and a.machine is not None else None
        mach.append((ms.index(m) + 0.5) / len(ms) if m in ms else 0.5)
    return [(rank[o] + 0.5) / n for o in range(n)] + mach + [0.0] * (3 * n)


def rule_plans(ci: CompiledInstance, snapshot: Snapshot | None = None) -> Iterator[Plan]:
    """All sequencing x (assignment + joint) rule plans, as in best_dispatch; lazily, so a time limit can stop them."""
    return (dispatch_plan(ci, SEQUENCING_RULES[s], ASSIGNMENT_RULES[a] if a else None, snapshot)
            for s in SEQUENCING_RULES for a in [*ASSIGNMENT_RULES, None])


def solve_ga(
    ci: CompiledInstance, objective: Objective, params: GaParams | None = None, snapshot: Snapshot | None = None,
    current: Sequence[Assignment] | None = None,
) -> GaResult:
    """The best plan the BRKGA finds within the limits (module docstring). `current`: the plan to start from (warm
    start)."""
    start, params = time.perf_counter(), params or GaParams()
    if snapshot is not None and objective.with_snapshot is not None:  # e.g. `expected`: replay from the snapshot
        objective = objective.with_snapshot(snapshot)
    rng = random.Random(params.seed)
    unit, n_keys = params.delay_max, N_KEYS * ci.n_ops
    evaluations = 0

    def out_of_time() -> bool:
        return params.time_limit is not None and time.perf_counter() - start >= params.time_limit

    def rank(plan: Plan) -> Rank:
        nonlocal evaluations
        evaluations += 1
        return objective.evaluate(ci, plan.assignments, plan.breaks)

    def scored(genes: Chromosome) -> tuple[Rank, Chromosome, Plan]:
        plan = decode(ci, genes, unit, snapshot, params.join)
        return rank(plan), genes, plan

    def random_vector() -> Chromosome:
        return [rng.random() for _ in range(n_keys)]

    pool = Parallel(n_jobs=params.workers) if params.workers > 1 else None

    def scored_all(vectors: list[Chromosome]) -> list[tuple[Rank, Chromosome, Plan | None]]:
        """Serial: decode one by one, stop at the time limit (the rest is dropped). Parallel: one chunk per worker,
        plan None (decoded again in the parent only if it becomes the incumbent)."""
        nonlocal evaluations
        if pool is None:
            out = []
            for genes in vectors:
                out.append(scored(genes))
                if out_of_time():
                    break
            return out
        chunks = [vectors[k::params.workers] for k in range(params.workers)]
        ranks = pool(delayed(_ranks)(ci, objective, snapshot, unit, params.join, c) for c in chunks if c)
        evaluations += len(vectors)
        by_chunk = {k: iter(r) for k, r in enumerate(ranks)}
        return [(next(by_chunk[i % params.workers]), genes, None) for i, genes in enumerate(vectors)]

    # seeding, each decode followed by a time check: the current plan first, then the rule plans, then random vectors
    population = [scored(encode(ci, current))] if current is not None else []
    if population:
        best_rank, best_plan = population[0][0], population[0][2]
    else:
        best_rank, best_plan = 1 << 62, None
    rule_rank, rule_plan, n_rules = 1 << 62, None, 0  # the rule plans alone, for the report
    for plan in rule_plans(ci, snapshot):
        if best_plan is not None and out_of_time():
            break
        n_rules += 1
        if (r := rank(plan)) < rule_rank:
            rule_rank, rule_plan = r, plan
        if r < best_rank:
            best_rank, best_plan = r, plan
        if len(population) < params.population and not out_of_time():
            population.append(scored(encode(ci, plan.assignments)))
    if not out_of_time():
        population += scored_all([random_vector() for _ in range(params.population - len(population))])
    population.sort(key=lambda s: s[0])  # stable: ties keep their order, so a seed gives one result
    history, generation = [], 0

    last_gain = 0  # generation of the last better incumbent (0: the seeding)

    def improve() -> None:
        nonlocal best_rank, best_plan, last_gain
        if population and population[0][0] < best_rank:
            r, genes, plan = population[0]
            best_rank, best_plan, last_gain = r, plan or decode(ci, genes, unit, snapshot, params.join), generation
        history.append(best_rank)

    improve()
    start_plan = best_plan
    n_el, n_mut = params.n_elite, params.n_mutants

    def stop() -> bool:
        return (len(population) <= n_el or (params.generations is not None and generation >= params.generations)
                or (params.patience is not None and generation - last_gain >= params.patience) or out_of_time()
                or (params.target is not None and best_rank <= params.target))

    while not stop():
        elite, rest = population[:n_el], population[n_el:]
        vectors = []
        for i in range(params.population - n_el):
            if i < n_mut:
                vectors.append(random_vector())
            else:
                a, b = rng.choice(elite)[1], rng.choice(rest)[1]
                vectors.append([x if rng.random() < params.inherit else y for x, y in zip(a, b, strict=True)])
        children = scored_all(vectors)  # serial: cut at the time limit; its children compete with the old population
        if len(children) < params.population - n_el:
            population = sorted(population + children, key=lambda s: s[0])[:params.population]
        else:
            population = sorted(elite + children, key=lambda s: s[0])
            generation += 1
        improve()
    assert best_plan is not None  # the first rule plan is always decoded
    return GaResult(best_plan, best_rank, generation, evaluations, tuple(history), out_of_time(), start_plan, rule_plan,
                    n_rules)


def repaired_plan(ci: CompiledInstance, snapshot: Snapshot, current: Sequence[Assignment]) -> Plan | None:
    """The current (repaired) plan with its breaks, and the operations it lacks (phantoms, math/33) placed around it
    by EDD + ECT; None if that is no feasible plan from the snapshot (math/14 §3b)."""
    held = with_frozen_horizon(snapshot, current, until=1 << 62)  # every operation and planned break of the plan
    plan = Plan(list(current), held.breaks) if len(current) == ci.n_ops else dispatch_plan(ci, edd, ect, held)
    return None if check_schedule(ci, plan.assignments, snapshot, plan.breaks) else plan


def ga_planner(objective: Objective = MAKESPAN, params: GaParams | None = None):
    """Planner for the complete rescheduling: planner(ci, snapshot, current_plan) -> new complete plan. The current
    (repaired) plan is the warm start, and after a disturbance it is kept if the GA finds nothing better: its encoding
    loses delays and overtime, so the GA alone can end worse. At an arrival the plan is not repaired and lacks the new
    orders, so it is only the warm start. Use a time limit in the DES."""
    if params is not None:
        warm_workers(params.workers)

    def planner(ci: CompiledInstance, snapshot: Snapshot, current: Sequence[Assignment]) -> Plan:
        result = solve_ga(ci, objective, params, snapshot, current)
        scored = objective if objective.with_snapshot is None else objective.with_snapshot(snapshot)

        def levels(plan: Plan | None) -> list[int] | None:
            """The value per level, highest first, as in CP-SAT's report: the weights of `value` differ by instance."""
            return None if plan is None else [f.evaluate(ci, plan.assignments, plan.breaks)
                                              for f in scored.levels or (scored,)]

        found = levels(result.plan)
        planner.last = {"generations": result.generations, "evaluations": result.evaluations,
                        "value": result.value,
                        # the time limit stopped it (as CP-SAT's wall_limited)
                        "wall_limited": result.timed_out,
                        # best rule plan, best of the first population, the GA's own result, the plan returned
                        "rule_plans": result.rule_plans, "rule_levels": levels(result.rule_plan),
                        "start_levels": levels(result.start_plan), "ga_levels": found, "levels": found}
        if disturbed(snapshot) and (kept := repaired_plan(ci, snapshot, current)) is not None:
            planner.last["repaired_levels"] = levels(kept)
            if (value := scored.evaluate(ci, kept.assignments, kept.breaks)) < result.value:
                planner.last |= {"value": value, "levels": planner.last["repaired_levels"], "kept": True}
                return kept
        return result.plan

    return planner
