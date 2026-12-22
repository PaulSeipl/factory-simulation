# 14 Genetic algorithm (BRKGA)

Status: steps 1–4 of the GA plan done (protocol (77), (78), (80)): random keys for priority, machine, delay and
overtime, the BRKGA loop (step 1, 2), the rescheduling planner with snapshot, warm start and time
limit (step 3, §3b), NSGA-II as an offline trade-off analysis over the same keys (step 4, §3a). Since then (2026-11-20
to 2026-11-30): the join key (fifth key), parallel ranking with worker processes, stagnation stop, expected objective
and time buffers (§4), GA as planner in the experiments and for triggered reschedulings (§3b). Run on the Fidentis
case in §5a–§5b and in the rescheduling episodes of §5d–§5e (outdated numbers, see §5a); the main experiments
(`scripts/make_main_experiments.py`) are pending; their objective is (O11) buffer first for CP-SAT and the GA alike (user 2026-12-08, [06](06_due-dates.md) (O11)).

## 1. Prose description

The GA is the primary solver of the thesis. It searches over **instructions for a schedule builder**, not over
schedules. A chromosome is a vector of numbers in $[0, 1)$, called random keys (Bean, 1994). A **decoder** turns
every such vector into a feasible plan. The decoder is the dispatcher of [11](11_dispatching-rules.md), which
already respects every constraint of the model: precedence, runs, p- and s-batches, workers, shifts and breaks.
So the genetic operators only mix numbers and never produce an infeasible plan. Bean (1994, p. 154) introduces
random keys for this reason: they guarantee "feasibility of all offspring without creating additional overhead".

Per operation $o$ the chromosome holds five keys:

- a **priority key**: when the decoder chooses among candidates, the smaller key wins;
- a **machine key**: which machine of $M_o$ the operation uses (no effect if $|M_o| = 1$, as with one mill in `data/generator/fidentis.json`; with two mills
  (`fidentis-schoene-welt`, the main experiments) it chooses between them for the four mill steps; user 2026-11-19);
- a **delay key**: how far scheduling iteration $\zeta$ may look past the earliest possible start;
- an **overtime key**: how many minutes past shift end the operation's worker shares may run (up to the maximum
  overtime of the calendar);
- a **join key**: whether the operation joins another operation's s-batch (2026-11-20, §3).

The keys are independent. The delay key belongs to an iteration of the decoder, not to an operation: key $\zeta$
says how far iteration $\zeta$ looks ahead, whichever operation it then picks. Which operation it picks is decided by
the priority keys alone. A small priority key therefore means "early in the order", not "little delay".

The delay key is the reason the decoder can wait. Without it the dispatcher is **non-delay**: it starts an
operation as soon as a machine is free and a candidate is ready. For the job shop, "the optimal schedule is in the
set of all active schedules" (Gonçalves et al., 2005, p. 79), and their figure on that page draws the non-delay
schedules as a subset of the active ones; that the optimum can lie outside the non-delay subset is not stated in
the text we read **[uncertain]**. Our model (p- and s-batches, workers, shifts) is not a classical job shop, so the
dominance result does not carry over as a theorem; that waiting can be necessary here is shown by the hand example
in §5 (own). In our process waiting matters for batches: an s-batch or oven run that waits a few minutes can take
a part that becomes ready just after, and save a setup.

The search itself follows the biased random-key GA (BRKGA) of Gonçalves et al. (2011, pp. 472–473): the best
chromosomes (elite) survive unchanged, new random chromosomes (mutants) keep diversity, and children inherit each
key from their elite parent with a higher probability. The objective is any `Objective` of the project; a
lexicographic objective is one exact integer ([06](06_due-dates.md)), so the GA compares integers.

## 2. Sets, parameters, variables

New symbols (registered in [notation.md](notation.md)):

| Symbol | Meaning |
|---|---|
| $\upsilon = (\upsilon^{\mathrm{seq}}, \upsilon^{\mathrm{mach}}, \upsilon^{\mathrm{del}}, \upsilon^{\mathrm{ot}}, \upsilon^{\mathrm{join}}) \in [0,1)^{5\lvert \mathcal{O} \rvert}$ | chromosome: priority, machine, delay, overtime and join key per operation |
| $\mathrm{ot}^{\mathrm{al}}_o$ | overtime allowance of $o$: minutes past shift end its new shares may use |
| $\zeta$ | scheduling iteration of the decoder (one lead operation, with its run or s-batch, per iteration) |
| $D_\zeta$ | delay of iteration $\zeta$ in minutes |
| $D^{\max}$ | longest delay in minutes (default 100, user 2026-11-20) |
| $N^{\mathrm{pop}}$, $N^{\mathrm{el}}$, $N^{\mathrm{mut}}$ | population size, number of elite chromosomes, number of mutants per generation |
| $\mathrm{pr}^{\mathrm{in}}$ | probability that a child takes a key from its elite parent |

Introduced where they are used and registered in [notation.md](notation.md): $N^{\mathrm{pat}}$ (§3, stagnation stop),
$f^{\mathrm{exp}}$, $\mathcal{S}^{\mathrm{pl}}$, $N^{\mathrm{sc}}$ (§4a), $\varrho$, $\alpha^{\mathrm{buf}}$, $\Phi$ (§4b).

## 3. Decoding and the GA

**Decoding.** The dispatcher of [11](11_dispatching-rules.md) with:

- sequencing rule: priority of $o$ is $\upsilon^{\mathrm{seq}}_o$ (smaller first);
- assignment rule: $m(o)$ is option number $\lfloor \upsilon^{\mathrm{mach}}_o \cdot \lvert M_o \rvert \rfloor$ of
  $M_o$ (Lunardi et al., 2021, p. 420, use one real array for the assignment and one for the sequencing);
- delay of iteration $\zeta$:

$$D_\zeta = \operatorname{round}\left((D^{\max} + 1)^{\upsilon^{\mathrm{del}}_\zeta} - 1\right)$$

The delay per scheduling iteration and its key follow Gonçalves et al. (2005, p. 81), who scale linearly:
$\mathrm{Delay}_g = \mathrm{gene}_g \cdot 1.5 \cdot \mathrm{MaxDur}$. On our durations that window reached 2853
minutes (MaxDur is a 1902-minute print run) and made the GA worse (§5a). The logarithmic map is own (user
2026-11-20): key 0 gives 0, the median key 0.5 gives 9 minutes, key 0.9 gives 63, key 1 gives $D^{\max} = 100$; most
iterations wait a few minutes, few wait long. $D^{\max} = 0$ is the non-delay decoder. In iteration $\zeta$ let $t$ be the earliest possible start over all candidates. Every
candidate that can start by $t + D_\zeta$ competes, the smallest priority key wins, and the winner starts at its
own earliest start. Batch partners join if they are ready by that start ([11](11_dispatching-rules.md) §3), so a
later lead can collect more partners. With $D_\zeta = 0$ for all $\zeta$ the decoder is the non-delay dispatcher.
There are at most $\lvert \mathcal{O} \rvert$ iterations (each places at least one operation), so $\lvert \mathcal{O} \rvert$ delay keys
suffice.
- overtime allowance of $o$ (own):

$$\mathrm{ot}^{\mathrm{al}}_o = \operatorname{round}\left(\upsilon^{\mathrm{ot}}_o \cdot \overline{\mathrm{ot}}\right)$$

A new share of $o$ must lie in one part of a working day, the second part ending at $h^{\mathrm{E}} +
\mathrm{ot}^{\mathrm{al}}_o$ instead of $h^{\mathrm{E}}$; the break stays as for the rules. An s-batch is booked with
the allowance of the operation the decoder chose (the one whose join check passed), not of its first member. With
$\mathrm{ot}^{\mathrm{al}}_o = 0$ for all $o$ the decoder plans no overtime, as the rules. The allowance only
permits overtime: an operation uses it only where its earliest start falls there.
- join key of $o$ (own): $o$ joins another operation's s-batch only if $\upsilon^{\mathrm{join}}_o < 1/2$. A
  declining $o$ stays ready and may lead an s-batch of its own later, which others may join; the lead's own key is not
  asked. Key 0 joins, as the rules do, so encoded rule plans keep their s-batches. The key exists because a partner
  costs: every member of an s-batch ends at the batch end, so a partner lengthens the batch and delays the lead's
  successors (hand example 3, §5). p-batches (oven) are not affected: a p-batch partner adds no length (same
  duration, [03](03_carriers.md) C10), only a slot.

**Feasibility.** Every vector in $[0,1)^{5|\mathcal{O}|}$ decodes to a feasible plan: the decoder chooses only among
candidates it can place, at times where machine and workers are free (C1–C15 as for the rules). Overtime stays
within C13: a share ends by $h^{\mathrm{E}} + \mathrm{ot}^{\mathrm{al}}_o \le h^{\mathrm{E}} + \overline{\mathrm{ot}}$.
No repair.

**Generation** $g \to g+1$ (Gonçalves et al., 2011, pp. 472–473, 478):

1. sort the population by objective value;
2. copy the $N^{\mathrm{el}}$ best (elite) unchanged;
3. add $N^{\mathrm{mut}}$ random vectors (mutants);
4. fill up to $N^{\mathrm{pop}}$ with children: an elite parent $a$ and a non-elite parent $b$; key $i$ of the
   child is $a_i$ with probability $\mathrm{pr}^{\mathrm{in}}$, else $b_i$ (parametrized uniform crossover). The
   parents are drawn uniformly from their sets (own choice; how the source draws them was not checked in the
   text **[uncertain]**).

Defaults: $N^{\mathrm{el}} = 0.1\,N^{\mathrm{pop}}$, $N^{\mathrm{mut}} = 0.2\,N^{\mathrm{pop}}$,
$\mathrm{pr}^{\mathrm{in}} = 0.7$: the configuration Gonçalves et al. (2011, p. 478) chose for their RCPSP after a pilot
over TOP 0.10–0.20, BOT 0.15–0.30, CProb 0.70–0.80; not tuned here. `GaParams` also defaults to `generations=None` and `time_limit=10.0` s (`patience` and `target`
off). $N^{\mathrm{pop}} = 100$ (own choice; the
source uses 10 times the number of activities, p. 478, which would be 1890 on the Fidentis case with 10 orders).

**Initial population and incumbent.** All rule plans of [11](11_dispatching-rules.md) (5 sequencing × 3
assignment variants) are encoded as chromosomes: priority keys rank the operations by start, machine keys point at
the plan's machine, delay, overtime and join keys are 0. The rest is random. The best rule plan is the first incumbent, so the GA
result is never worse than the best rule under the objective. An encoded rule plan need not decode to itself
(ties and the non-delay pass); it is a starting point, not a copy.

**Stop.** After a number of generations or a wall-clock limit, whichever comes first. The time limit is checked
after every decode, also during the seeding; a generation cut by it lets its children compete with the old
population and does not count. At least one plan is always decoded (the current plan, else the first rule plan), so
under a very short limit the guarantee "never worse than the best rule" holds only for the rule plans decoded in
time. With a time limit the number of generations depends on the machine, so only a generation limit gives
reproducible results.

**Stagnation stop (2026-11-24).** Optionally also after $N^{\mathrm{pat}}$ completed generations without a better
incumbent (`GaParams.patience`, `PolicyConfig.patience`; None: off). Measured on dental workers ($\sigma = 0.45$, GA
rescheduling with 30 generations, the first 30 calls of seed 1, protocol (111); the script `scripts/ga_gain_generations.py` stops at 60 calls per seed, the analysis used 30): the last
improvement fell in generation 25 or later in 22 of 30 calls (7 in generation 30), the longest stretch without
improvement was 10 generations. Generations per call and calls that would lose a later improvement:

| $N^{\mathrm{pat}}$ | 5 | 8 | 10 | 15 |
|---|---|---|---|---|
| generations per call (of 30) | 13.4 | 24.1 | 27.1 | 29.4 |
| calls losing a later improvement | 26 | 12 | 7 | 0 |

So at this budget the GA has not converged and no $N^{\mathrm{pat}}$ saves time without losing improvements; the
stop is not the lever for the run time of §4c. Limits: one episode (consecutive, correlated calls), one instance, one
objective; how much objective a lost improvement costs was not measured. Stagnation stops are a common rule in the
literature **[uncertain]**: not checked in the Zotero library (unreachable on 2026-11-24).

### 3a. NSGA-II (offline trade-off analysis)

The same chromosome and decoder, but a vector of objectives $(f_1, \dots, f_q)$ instead of one, e.g. tardiness,
overtime and makespan. The result is the **non-dominated front**: the plans for which no other found plan is at
least as good in every objective and better in one. It answers "how much overtime buys how much tardiness" on one
instance or snapshot; it is not used as a planner in the DES, which needs one plan per rescheduling (user
2026-11-19).

One generation (Deb et al., 2002, pp. 183–186):

1. sort the population into fronts by fast non-dominated sorting (front 0 non-dominated, front 1 non-dominated
   without front 0, ...);
2. per front the **crowding distance**: per objective, the normalized gap between a member's two neighbours,
   summed; the extremes of each objective get $\infty$ (Fig. 1, p. 185; the boundary value is not legible in the
   extracted text **[uncertain]**);
3. $N^{\mathrm{pop}}$ children: two binary tournaments by the crowded-comparison operator (lower front first, then
   larger crowding distance) pick the parents; with probability 0.9 uniform crossover (each key from either parent
   with probability 0.5), else a copy of the first parent; then each key is replaced by a random key with
   probability $1 / (5\lvert \mathcal{O} \rvert)$ (own choice for random keys: the source runs a real-coded and a
   binary-coded variant, 30 bits per variable, on continuous test functions SCH, FON, POL, KUR and ZDT, pp. 187–189;
   its crossover and mutation operators are not legible in the extracted text **[uncertain]**);
4. parents and children together ($2N^{\mathrm{pop}}$) are sorted into fronts, and the next population is filled
   front by front; the front that does not fit completely is cut by crowding distance (elitism).

The initial population holds the rule plans encoded as keys, the rest is random. The front returned holds one plan
per distinct objective vector.

**Stability as an objective.** `start_deviation(reference)` evaluates a plan by its total absolute start deviation
from a reference plan, $\sum_{o} \lvert S_o - S^{\mathrm{ref}}_o \rvert$ over the reference's operations
($\lvert \mathcal{O} \rvert \cdot D_S$ of [23](23_metrics.md) when the reference is the start plan). Wu et al. (1993, pp. 4–5)
define this deviation and the "efficient frontier" of makespan against it for one-machine rescheduling, and report
that stability "can be increased significantly with little or no sacrifice in makespan" (abstract). With
(makespan, start deviation) NSGA-II gives that frontier for our case. The objective has no CP-SAT model (analysis
only).

### 3b. Rescheduling planner

`ga_planner(objective, params)` has the planner interface of the DES ([05](05_rescheduling-frozen-part.md)
§5): `planner(ci, snapshot, current) -> Plan`.

- **Frozen part:** the decoder starts from the snapshot as the rules do ([11](11_dispatching-rules.md)): frozen
  operations unchanged, machines busy until their (expected) end, nothing new before $t$.
- **Warm start:** the current (repaired) plan is encoded (priority keys by start, its machines, delay, overtime and
  join keys 0) and decoded first. A partner the current plan kept out of an s-batch may join again in that decode (the
  encoding does not record declines; own simplification, see §6). Operations it lacks (arrived since) rank after all others. The last population is not
  kept between reschedulings (own choice; the instance and the frozen part change between them).
- **Since 2026-12-21 in every call, arrivals included** (user: the same start plans as CP-SAT, [12](12_cp-sat.md) §7d): the warm start and the kept plan are `repaired_plan`, the current plan with the operations it lacks placed by EDD + ECT; if it is infeasible from the snapshot, the bare current plan is the warm start as before. If the current plan lacks operations (arrivals, phantoms), a short GA run with the whole current plan held fixed places only them (`INSERT_TIME` = 2 s, one process, outside the call's budget, as CP-SAT's hint completion), and the better of it and the EDD placement is the start plan (`edd_levels`, `insert_levels`, `insert_time` in the report).
- **The repaired plan is kept if nothing better is found** (2026-12-20, user; own): the encoding above loses the delays,
  the overtime and the declined joins of the current plan, so the search alone could end with a plan worse than the one it
  was given (14 of 114 sampled calls after a disturbance in `main2-daily-load95`, protocol (235)). In every call (until 2026-12-21
  only after a disturbance) `ga_planner` compares the GA's plan at the end with the repaired plan itself under the same objective and returns the
  repaired plan if it is strictly better (`planner.last["kept"]`, so the plan history shows it). Operations it lacks (new orders and the
  phantoms of [33](33_order-release-interface.md)) are placed around it as in the item above. A plan the
  feasibility checker rejects from the snapshot is not kept. The comparison stands at the end, not as first incumbent: the
  patience counts gains of the incumbent and would otherwise stop the search before it catches up. Tests:
  `test_ga_planner_keeps_the_repaired_plan`,
  `test_ga_planner_at_an_arrival_starts_from_the_plan_with_the_new_orders_placed`,
  `test_repaired_plan_places_missing_operations_around_the_plan`.
- **Report of the starting plans** (2026-12-20, user; for the comparison of the GA with its first population): the planner report
  of every call holds the values per level of the objective, highest first, for the best rule plan alone (`rule_levels`), the
  best plan of the first population, random vectors and the encoded current plan included (`start_levels`), the GA's own
  result (`ga_levels`), the repaired plan where it was checked (`repaired_levels`) and the plan returned (`levels`), and the number of
  rule plans decoded in time (`rule_plans`). Levels, because the weights of the single value depend on the instance of
  the call, so differences of that value cannot be compared between calls. Limit: this compares plans within one call, not
  the effect on the realized tardy days, since later calls depend on the plans before them.
- **Change budget $\kappa$ (historical: the change budget $\kappa$ was removed on 2026-11-28, protocol (139)):** a plan ranked first by its machine changes beyond $\kappa$
  (constraint domination, Deb et al., 2002, p. 192). Stability is now the frozen horizon and the promises of
  [05](05_rescheduling-frozen-part.md) §3, outside the GA.
- **In the experiments** ([07](07_order-arrivals.md) §5), until 2026-11-30: planner `"ga"`, a generation limit decides
  the result and the wall clock is a safety net; `planner.last["wall_limited"]` is true if the wall clock ended the
  search before the generation limit (as for CP-SAT). Since 2026-11-30 the time limit and the patience decide (next
  items).
- **Parallel ranking, master-slave** (2026-11-30, user): with `GaParams.workers` $> 1$ the chromosomes of one
  generation (and the random part of the initial population) are decoded and ranked in that many worker processes
  (`joblib`, loky backend; it serializes the objective's closures with cloudpickle). Only the objective values travel
  back; the parent decodes a chromosome again only when it becomes the incumbent. The parent draws every chromosome
  of a generation before ranking any, which uses the random numbers in the same order as the serial loop: with a
  generation limit and no time limit the result equals the serial one (`test_parallel_ranking_gives_the_serial_result`).
  The time limit is then checked after every generation instead of after every decode, so a call can overrun it by
  one generation. The algorithm is unchanged; the parallel version only evaluates more chromosomes per second. An
  island model (several populations that exchange individuals) would change the algorithm; Defersha & Rooyani
  (2020, Zotero `3YCCVJP7`, PDF p. 13) use one for their FJSP GA on 48 CPUs and report a gain from it. A source for
  the master-slave scheme itself is not in the library **[uncertain]**.
  Measured on the laptop (sw-peak-load95, a real call with 358 operations): one decode and evaluation takes 6 to
  18 ms, sending instance, snapshot and objective (30 to 90 kB) to 8 workers and back 35 to 60 ms (2.2 s on the
  first call: the workers import the package; `warm_workers` starts them when the planner is built). In 10 s,
  8 workers ranked 1375 chromosomes (14 generations) against 413 (3 generations) serially, a factor of 3.3, below
  the 5 to 6 the times above suggest (the seeding with the rule plans stays serial; 12 logical cores under other
  load). Not measured on the cluster.
- **Time limit and patience instead of a generation limit** (2026-11-30, user): in the schöne-Welt experiments the
  GA stops at its time limit or after $N^{\mathrm{pat}} = 20$ generations without a better incumbent (own first
  guess); `PolicyConfig.generations` is optional when `patience` is set. With the generation limit of 15 the GA
  ended long before the wall clock CP-SAT gets, so the two did not compete on the same time.
  Main experiments (user 2026-12-02, protocol (164)): 60 s per full call for the GA (`time_limit`) and for CP-SAT
  (`call_time_limit`, split over its levels with unused level time passed on (`call_budget`), [12](12_cp-sat.md)
  §7c); 30 s after a disturbance only for policies with `PolicyConfig.triggered` (`cpsat`, `cpsat-ga` and their
  phantom variants). **Deviation in `main-*` and `main2-*`** (found 2026-12-19, protocol (232)): `ga` and
  `ga-phantoms` have no `triggered` setting, so their calls after a disturbance keep the 60 s of `time_limit`. At
  load 95 their results therefore do not compare with the other policies at equal time; `cpsat` against `cpsat-ga`
  does. The undisturbed configurations are not affected. **[rerun R3, R4]** Both the unequal time and the GA's missing
  comparison with the repaired plan are addressed in the next runs ([24](24_rerun-changes.md)): in `main3-*-load95` `ga` and `ga-phantoms` set `triggered: "ga"`, so every planner variant has 30 s after a disturbance.
  `planner.last["wall_limited"]` is now true only if the time limit ended the search (`GaResult.timed_out`), not
  when the patience did.
- **Triggered reschedulings** (2026-11-30, user): with `PolicyConfig.triggered = "ga"` a CP-SAT policy hands each
  rescheduling after a disturbance (triggers, none of them an arrival, `Snapshot.triggers`) to the GA, with
  `trigger_time_limit` per call; the counterpart with CP-SAT is in
  [12](12_cp-sat.md) §7c. Both get the same wall clock; CP-SAT uses its 8 threads, the GA 8 worker processes.
  Which objective a triggered call minimizes (`experiment.run_one`, as of 2026-12-08): by default the short
  objective, the real tardiness and, with the stability rule, the promise tardiness (the tardiness levels only); with
  `PolicyConfig.kappa` ([06](06_due-dates.md) (O9)) that short objective plus the weighted last level; with
  `PolicyConfig.objective` `"flow"`, `"buffer_first"` or `"tardiness_overtime"` ((O10)–(O12)) the full objective of the
  other calls. These
  calls also stop as soon as the incumbent has value 0 (`GaParams.target = 0`): this is a lower bound only of the
  tardiness levels, so with the short default objective the stop can fire, while under (O9)–(O11) the value includes
  $\sum_k C_k$ or the weighted tail and is not 0 in general (a weighted tail with $\kappa_C = 0$ could be), so the target does not fire there. CP-SAT stops at
  the bound by itself, since it proves it. Other GA calls have no target: some objectives can be negative.
- **Population size** (2026-11-24, script `scripts/ga_population.py`): the first 10 rescheduling calls of one
  episode (dental workers, $\sigma = 0.45$, seed 1), each solved again with $(N^{\mathrm{pop}}, \text{generations})$
  and one GA seed. The GA scores all five levels in one search (the combined value of `lexicographic`); CP-SAT solves
  them one after another. Level 1 (total tardiness) is not 0 here and decides:

  | $N^{\mathrm{pop}}$, generations | 100, 30 | 30, 100 | 50, 30 | 30, 30 | 20, 50 | 100, 10 |
  |---|---|---|---|---|---|---|
  | evaluations per call | 2815 | 2745 | 1415 | 855 | 935 | 1015 |
  | seconds per call | 127 | 116 | 71 | 42 | 43 | 48 |
  | mean total tardiness | 20.7 | 21.5 | 21.5 | 22.5 | 22.6 | 23.0 |
  | calls worse / better than 100, 30 | – | 5 / 5 | 7 / 3 | 9 / 1 | 9 / 1 | 10 / 0 |

  The time follows the evaluations (about 45 ms per decode and evaluation); at equal evaluations a smaller
  population is no better (30, 100 against 100, 30: 5 calls each way), and fewer evaluations lose tardiness. So a
  smaller population does not buy speed without loss; the levers are the cost of one evaluation and the number of GA
  calls. Limits: one GA seed per variant (differences of one unit may be noise), one episode, one instance.
- **GA against CP-SAT in rescheduling** (2026-11-25, script `scripts/ga_vs_cpsat.py`): the same 10 calls
  (255 to 279 free operations), CP-SAT with a deterministic time per level (wall clock 120 s per level as the
  safety net), one seed each:

  | planner | seconds per call | mean total tardiness | plans |
  |---|---|---|---|
  | GA 100, 10 | 45 | 23.0 | 10 |
  | GA 100, 30 | 120 | 20.7 | 10 |
  | CP-SAT, deterministic time 1 | 80 to 250 | – | 0 (a level without a solution) |
  | CP-SAT, deterministic time 5 (experiments) | 475 | 20.0 | 10 (feasible, none optimal) |
  | CP-SAT, deterministic time 20 | 600 (wall clock limit on every level) | 18.6 | 10 |

  Against CP-SAT with deterministic time 5, GA 100, 30 is better in 3 of 10 calls (lexicographic order) at a
  quarter of the time; CP-SAT keeps break penalty 0 to 357 where every GA plan has 0. On this instance the GA is the
  fast planner: within about a minute it is the only one with a plan. In the `robust-start` episodes (arrivals, a
  small free part) CP-SAT was about ten times faster than the GA (protocol (110), measured 2026-11-23: 312 s against
  3496 s for one episode): the GA's cost per call is fixed by its evaluations,
  CP-SAT's depends on how hard the free part is. Limits: one episode, one seed, one laptop (one CP-SAT call with
  deterministic time 1 ran across a suspend and is left out).
- **Evaluation cost** (2026-11-22): a lexicographic objective now computes its level weights once per instance
  (`objectives._over`, one cached entry by identity). Before, every `evaluate` recomputed `horizon_bound`
  (`serial_end` per weekday), about 0.35 s per evaluation on the dental workers instance, two thirds of a 10 s GA
  run. After it the evaluation takes about 8 ms; what remains is the decoder (`dispatch_plan`, mostly the worker gap
  search). Values are unchanged (`test_lexicographic_weight_follows_the_instance`).

## 4. Objective function

Any `Objective` (`objective.evaluate(ci, assignments, breaks)`), minimized. Not affected by this file. With the
overtime key the GA can trade overtime against the other levels: under makespan alone it takes overtime where that
ends the plan earlier, under an objective with an overtime level it avoids overtime that buys nothing on a higher
level (second hand example in §5).

### 4a. Expected objective over the planner's own scenarios (2026-11-22)

A robust pro-active variant ([05](05_rescheduling-frozen-part.md) §1): the GA scores a plan not by its planned
value but by the sample mean of the objective $f$ over the schedules the DES realizes from it under $N^{\mathrm{sc}}$
scenarios $\mathcal{S}^{\mathrm{pl}}$ ([22](22_scenarios.md)), with the DES's right-shift execution and no repair:

$$f^{\mathrm{exp}} = \Big\lfloor \frac{1}{N^{\mathrm{sc}}} \sum_{s \in \mathcal{S}^{\mathrm{pl}}} f\big(\text{realized schedule of the plan under } s\big) + \tfrac12 \Big\rfloor$$

rounded half up, since objective values are integers. $\mathcal{S}^{\mathrm{pl}}$ belongs to the planner. Its seeds
must be disjoint from the seeds of the evaluation scenarios, or the planner sees the disturbances it is judged on
(no information leakage, `CLAUDE.md`). The planner scenarios have mean 1 also when the evaluation scenarios have the mean $\bar\varepsilon$ of a `load_target` ([22](22_scenarios.md) §4): by design (user 2026-12-08), the planners meet an overload they do not know. With $\sigma = 0$ in every scenario, $f^{\mathrm{exp}} = f$
(zero-disturbance). The objective changes, the model does not: format, checker, DES and CP-SAT are unchanged, so the
Definition of Done does not apply. There is no CP-SAT model: one copy of the schedule per scenario would not scale.

Hand example (`tests/test_expected_objective.py`): the toy plan of [05](05_rescheduling-frozen-part.md) (makespan 11).
With $\varepsilon_{a3} = 4$, a3 takes 8 instead of 2 and runs $[6, 14)$ on M4, and b4, next on M4, ends at 16.
Over $\{\varepsilon \equiv 1,\ \varepsilon_{a3} = 4\}$, $f^{\mathrm{exp}} = \lfloor 13.5 + 0.5 \rfloor = 14$.

**From a snapshot** (complete rescheduling, [05](05_rescheduling-frozen-part.md)): the plan holds the frozen part
with its realized or expected times. Each of the planner's scenarios replays it with the frozen part fixed: a
finished operation keeps its times; a running operation $o$ started at $\hat S_o$ ends at
$\hat S_o + \max\big(t + 1 - \hat S_o,\ \mathrm{round}(p_{o,\bar m(o)}\,\varepsilon_o)\big)$ with the planner's own
draw $\varepsilon_o$ (so its remaining time is uncertain too, and it cannot end before $t + 1$); every other
operation runs as in the static case. Only planned durations and the planner's own draws enter, no leakage. The plan
is checked against the snapshot (C7) before the replay.

**Cost (measured 2026-11-22, one run, scratch script, not a thesis result).** Each evaluation decodes once and
replays $N^{\mathrm{sc}}$ times. On `dental-carriers-example` ($\sigma = 0.45$, $N^{\mathrm{sc}} = 10$, 60 s,
seeds 0 to 2) the GA on the planned makespan made 5435 to 6703 evaluations (59 to 73 generations), the GA on
$f^{\mathrm{exp}}$ 218 to 235 (1 generation): an evaluation costs about 27 times more (decode about 10 ms, a replay
about 26 ms). Within the same time the expected GA does not search; all three seeds return the same plan (planned
1139, realized mean 1315 on 100 evaluation seeds) and it is not better than the GA on the planned value (planned
1123 to 1128, realized mean 1304 to 1314). The realized makespan lies about 17 % above the planned one under
right-shift. So the objective needs a fast evaluator (§6) before it can be compared fairly.

After the faster replay ([13](13_des.md) §8: unfinished-predecessor counter, repeated start step, no OVERDUE
events in `replay`; same script, 2026-11-22, a less loaded machine, so decodes are faster too): decode / replay
6 / 8 ms on the dental example, 37 / 17 ms on dental workers, 15 / 9 ms on Fidentis with 10 orders; an evaluation
with $N^{\mathrm{sc}} = 10$ costs 15, 5.5 and 7 times a plain one. In 60 s the GA on the planned makespan ran 109 to
112 generations, the GA on $f^{\mathrm{exp}}$ 6. The expected GA's plans realize a slightly higher mean (1316 to 1328
against 1304 to 1314) but a lower worst case over the 100 evaluation seeds (1563 to 1585 against 1659 to 1669); one
instance, three seeds, no test of significance.

### 4b. Time-buffer baseline (2026-11-22)

The cheapest robust pro-active plan: inflate every processing time by a factor $\varrho \ge 1$, plan with any planner on
the inflated instance, then give each operation its nominal duration back at the same start. The gaps left behind
are time buffers; the DES executes the plan unchanged (no operation starts before its planned start), so a delay up
to the buffer does not reach the successors. Temporal slack as a robustness device: Davenport et al. (2001, **[uncertain: venue]**,
`T67B96FW`, p. 1); Lambrechts et al. (2011, `LQFDQ743`). The factor from the duration distribution
([22](22_scenarios.md)): the $\alpha^{\mathrm{buf}}$-quantile of the mean-one log-normal,

$$\varrho = \exp\!\big(-\tfrac{\sigma^2}{2} + \Phi^{-1}(\alpha^{\mathrm{buf}})\,\sigma\big)$$

($\Phi^{-1}$ the quantile function of the standard normal distribution $\Phi$), e.g. $\varrho = 1.32$ for $\sigma = 0.45$, $\alpha^{\mathrm{buf}} = 0.8$. $\varrho \ge 1$ needs
$\alpha^{\mathrm{buf}} \ge \Phi(\sigma/2)$ (0.59 at $\sigma = 0.45$): the median of a mean-one factor lies below 1. Own choices: p-batch
steps keep their duration (a fixed program does not deviate); worker share lengths stay, so the buffer lies in the
unattended part of an operation or after it; rounding half up. Shortening moves a removal (suffix) share earlier,
which could meet another share of its worker; the shortened plan is checked and rejected if infeasible (not seen on
the rule plans of five small instances).

**First comparison (2026-11-22, `dental-carriers-example`, $\sigma = 0.45$, 100 evaluation seeds, GA 60 s, seeds 0
to 2; scratch script, one run, no test of significance):**

| plan | planned | realized mean | p90 | worst |
|---|---|---|---|---|
| best rule, $\varrho = 1$ | 1138 | 1323 | 1431 | 1726 |
| best rule, $\varrho = 1.14$ ($\alpha^{\mathrm{buf}} = 0.7$) | 1241 | 1344 | 1435 | 1690 |
| best rule, $\varrho = 1.32$ ($\alpha^{\mathrm{buf}} = 0.8$) | 1409 | 1445 | 1512 | 1644 |
| GA, $\varrho = 1$ (§4a) | 1121–1128 | 1304–1314 | 1416–1447 | 1659–1669 |
| GA, $\varrho = 1.14$ | 1212–1238 | 1324–1343 | 1415–1440 | 1603–1704 |
| GA, $\varrho = 1.32$ | 1376–1388 | 1412–1423 | 1472–1494 | 1596–1624 |
| GA on $f^{\mathrm{exp}}$, $N^{\mathrm{sc}} = 10$ (§4a) | 1147–1166 | 1316–1328 | 1438–1482 | 1563–1585 |

Under right-shift a buffer cannot lower the realized makespan on average: it delays every start, and a delay is
only absorbed up to its size. What it buys is predictability: the realized makespan lies 17 % above the planned one
with $\varrho = 1$ and 2 to 3 % with $\varrho = 1.32$, and the worst case drops. So the buffer is a baseline for objectives that
measure the promise (stability against the plan, tardiness against promised dates; [23](23_metrics.md)), not for
the makespan. On this instance the GA on $f^{\mathrm{exp}}$ has a lower mean and a lower worst case than both
buffered GAs.


**Stability and tardiness (2026-11-22, same instance and seeds; GA 60 s on a loaded machine, so fewer generations:
plain 40 to 56, buffered 52 to 81, expected 0 to 2; all GAs minimize the makespan; scratch script, one run):** per
plan the mean over 100 evaluation seeds of $D_S$ (mean absolute start deviation from the plan, [23](23_metrics.md)),
of the total tardiness against the due dates, and of the mean lateness of an order against its own planned
completion, $\frac{1}{|\mathcal{K}|}\sum_{k \in \mathcal{K}} \max(0, \hat C_k - \bar C_k)$ (own measure of the broken promise).

| plan | $D_S$ (min) | late vs. plan (min per order) | tardiness planned | tardiness realized |
|---|---|---|---|---|
| GA, $\varrho = 1$ | 76–83 | 113–127 | 2823–5670 | 7861–11225 |
| GA, $\varrho = 1.14$ | 50–53 | 77–80 | 7563–9370 | 11100–12635 |
| GA, $\varrho = 1.32$ | 20–22 | 28–33 | 12341–13958 | 13472–15306 |
| GA on $f^{\mathrm{exp}}$ | 78 | 125 | 5782 | 11338 |

The buffer does what it is for: with $\varrho = 1.32$ the shop floor deviates a quarter as much from the plan and an
order ends about half an hour after its planned completion instead of two hours. Against the due dates it is worse,
since the buffered plan already promises later completions and the planner minimizes the makespan, not the
tardiness. So a buffer trades due-date performance for a plan the shop floor can keep. A fair test against the due
dates needs the tardiness objective in all planners; the expected GA was not given enough generations here.
Tests `tests/test_buffer.py` (10): factor
values and the quantile range, inflation by hand (3 · 1.5 = 4.5 → 5), p-batch steps kept, $\varrho < 1$ rejected, the
shortened rule plans of five small instances pass the checker, keep their starts and replay unchanged without
disturbance, an infeasible shortened plan is rejected.

### 4c. Robust start plans in the predictive-reactive loop (2026-11-22)

The question that matters for the thesis: does a robust start plan still pay off when the DES repairs and
reschedules ([05](05_rescheduling-frozen-part.md))? Setup (scratch script, one run, not a thesis result): the GA
minimizes the total tardiness for every start plan (population 50, 15 generations, seed 0): plain, buffered with
$\alpha^{\mathrm{buf}} = 0.7$ and $0.8$ (§4b), and on $f^{\mathrm{exp}}$ of the total tardiness with
$N^{\mathrm{sc}} = 10$ (§4a). Each start plan runs under two policies, repair only and repair with complete
rescheduling by the EDD rule (trigger: total tardiness of the repaired plan more than 60 above the anchor, safety
net every 480 min), on the same DES seeds 0 to 9 ($\sigma = 0.45$, no start offsets). Means over the seeds; "wins":
seeds on which the total tardiness is lower than with the plain start plan under the same policy.

`dental-carriers-example` (no workers, no calendar; all 40 orders tardy even in the plan):

| start plan | policy | total tardiness | $D_S$ (min) | reschedulings | wins |
|---|---|---|---|---|---|
| plain | repair | 7826 | 84 | 0 | |
| buffer 0.7 | repair | 8330 | 52 | 0 | 2/10 |
| buffer 0.8 | repair | 9831 | 20 | 0 | 1/10 |
| expected | repair | 7596 | 83 | 0 | 9/10 |
| plain | repair + EDD | 4620 | 69 | 65 | |
| buffer 0.7 | repair + EDD | 4908 | 54 | 55 | 5/10 |
| buffer 0.8 | repair + EDD | 5764 | 70 | 50 | 1/10 |
| expected | repair + EDD | 4699 | 69 | 68 | 4/10 (3 ties) |

`dental-carriers-workers` (four workers, calendar):

| start plan | policy | total tardiness | $D_S$ (min) | reschedulings | wins |
|---|---|---|---|---|---|
| plain | repair | 54614 | 716 | 0 | |
| buffer 0.7 | repair | 64623 | 714 | 0 | 2/10 |
| buffer 0.8 | repair | 57113 | 410 | 0 | 5/10 |
| expected | repair | 53103 | 602 | 0 | 5/10 |
| plain | repair + EDD | 46605 | 592 | 8.8 | |
| buffer 0.7 | repair + EDD | 44077 | 527 | 8.2 | 6/10 |
| buffer 0.8 | repair + EDD | 43974 | 386 | 8.3 | 5/10 |
| expected | repair + EDD | 42031 | 455 | 8.1 | 8/10 |

Findings. (1) Rescheduling dominates: it lowers the total tardiness by 41 % (example) and 15 % (workers) against
repair only, more than any start plan. (2) Without workers and calendar the start plan hardly matters once the DES
reschedules (about 65 reschedulings per run replan the start plan away, the buffers too: $D_S$ of buffer 0.8 rises
from 20 to 70). (3) With workers and calendar a disturbance pushes work into later shifts (realized makespan 44 %
above the plan, $D_S$ about 12 h), the DES reschedules only about 8 times, and the start plan keeps its effect: the
expected start plan has 10 % less total tardiness than the plain one under rescheduling and wins on 8 of 10 seeds;
buffer 0.8 has the smallest deviation from the plan. 8 of 10 is not significant (two-sided sign test,
$p \approx 0.11$). One instance each, one GA seed, a rule as rescheduler; each run of `execute` takes 30 to 80 s
(the repair at every time point), which limits the number of seeds.

## 5. Implementation in code

- `planners/dispatching.py`, `dispatch_plan(..., delay=None, overtime=None, join=None)` (besides the options of [11](11_dispatching-rules.md) §5,
  e.g. `choose`, `resume`, `overtime_option`): the delay window, the
  overtime allowance per operation (`free_from` with the extended shift end, `part_fits`, the s-batch join check) and
  the join flags (a declining partner is left out of the s-batch candidates); `None` keeps the rule plans unchanged (tests `test_zero_delay_is_the_non_delay_plan`, `overtime=[0]` in
  `test_overtime_allowance_by_hand`); an allowance above $\overline{\mathrm{ot}}$ is rejected.
- `planners/ga.py`:
  - `solve_ga(ci, objective, params, snapshot, current) -> GaResult` (plan, value, generations, evaluations, best
    value per generation, `timed_out`), `ga_planner` (§3b; `planner.last`: generations, evaluations, value,
    `wall_limited`);
  - `GaParams`: $N^{\mathrm{pop}}$, elite and mutant shares, $\mathrm{pr}^{\mathrm{in}}$, $D^{\max}$ (`delay_max`),
    generation and time limits, seed (validated: at least one elite and one child), `join` (False ignores the join
    keys: the greedy join of the rules, for comparisons);
  - `N_KEYS = 5`, `delay` (the map above), `decode`, `encode`, `rule_plans`.
- `objectives.py`, `start_deviation(reference)` (§3a; test `test_start_deviation_by_hand`).
- `objectives.py`, `expected(objective, scenarios_for)` (§4a): an `Objective` whose `evaluate` replays the plan
  under each of the planner's scenarios for the instance (`scenarios_for(ci)`, e.g. `planner_scenarios(sigma,
  seeds, ...)`, keyed draws `sim.scenario.sample_planner_scenario`) and averages; `cpsat` raises; `with_snapshot`
  gives the objective for plans from a snapshot, which replays with `objectives.replay_from` (the planner's lookahead; the DES only checks the plan against the snapshot). `solve_ga` binds it when it
  plans from a snapshot (`ga_planner` in the DES). Tests `tests/test_expected_objective.py` (11): zero disturbance on
  the toy plan and on dental workers with breaks, hand example, no scenario rejected, no CP-SAT model, the planner's
  draws equal the keyed ones, the GA not worse than any rule; from a snapshot at 5 on the toy plan: zero disturbance
  gives the repaired plan, a running operation ends at its own draw but not before $t + 1$ (b1: draw 3 → ends 9,
  draw 0.5 → 6; fails if the running operation keeps its expected end), a plan that ignores the snapshot is rejected,
  `ga_planner` on $f^{\mathrm{exp}}$ reschedules in the DES.
- `planners/nsga2.py` (§3a): `NsgaParams`, `dominates`, `non_dominated_fronts`, `crowding_distances`,
  `nsga2(ci, objectives, params, snapshot) -> NsgaResult` (`NsgaParams.join` as `GaParams.join`) (front as (values, plan) pairs, generations,
  evaluations). Tests `tests/test_nsga2.py`: fronts and crowding by hand; on the late pack (hand example 2) the front
  is exactly $\{(600, 30), (1530, 0)\}$ in (makespan, overtime); front plans feasible and mutually non-dominated on the
  s-batch instance.
- Plain Python lists and `random.Random(seed)`: the decoder dominates the run time (about 20 ms per decode on the
  Fidentis case with 10 orders, 150 ms on the dental workers example, as measured on 2026-11-19; 15 ms and 37 ms
  after the dispatcher speed-up of 2026-11-20 and the faster replay of 2026-11-22, §4a), so vectorizing the keys
  would not help.

**Hand example** (`tests/test_ga.py::wait_for_batch`): two orders, each prep on M1 (1 min), then polish on M2 (5
min, setup 2 inside), polish an s-batch step ([08](08_serial-batches.md)). Every rule gives makespan 11: the first
polish starts alone at 1, the second at 6. Waiting until 2 gives one s-batch $[2, 2 + 2 + 3 + 3) = [2, 10)$, makespan
10, optimal (second prep ends at 2 at the earliest; an s-batch of both lasts 8; apart, the second polish ends at 11).
CP-SAT proves 10; the GA finds 10; a hand chromosome reproduces the batch at $[2, 10)$, and the same chromosome with
delay keys 0 gives 11.

**Hand example 2** (`tests/test_ga.py::late_pack`, default calendar: shift end 17:30, $\overline{\mathrm{ot}} = 120$):
one 90-minute pack, released Monday 16:30. Without overtime it does not fit before 17:30 and runs Tuesday 08:00 to
09:30. With an allowance of 30 minutes it runs 16:30 to 18:00 (overtime 30); with 29 it still waits for Tuesday.
The GA under makespan finds the Monday plan (makespan 600 minutes from Monday 08:00), under the overtime objective
the Tuesday plan (overtime 0).

The overtime keys are also tested together with s-batches: random chromosomes on a small instance with polish and
pack as s-batch steps, one worker and the default calendar plan overtime next to batches, and the checker accepts
every plan. Booking an s-batch with its first member's allowance instead of the chosen operation's fails these tests
(mutation check).

**Hand example 3** (`tests/test_ga.py::join_hurts`): two orders, polish on M2 (5 min, setup 2 inside, an s-batch
step), J1 then ships on M3 (10 min). Both polishes are ready at 0, so every rule puts them in one s-batch:
$[0, 2 + 3 + 3) = [0, 8)$, J1 ships $[8, 18)$, makespan 18. If J2 declines, J1 polishes alone $[0, 5)$ and ships
$[5, 15)$ while J2 polishes $[5, 10)$: makespan 15, optimal (J1 ships after a polish of at least 5). CP-SAT proves
15; the GA finds 15, with the join keys ignored 18; a hand chromosome with J2 declining gives exactly the plan
above, and a declining lead changes nothing. Further tests: all partners joining is the greedy plan; all declining
gives no s-batch of two, and the DES realizes such a plan unchanged; random join keys change the plan, pass the
checker and replay unchanged (zero disturbance). Without the filter in the join loop four of these five tests fail
(mutation check).

**Rescheduling** (`tests/test_ga.py`, toy-dag-3x4 with its hand plan): with b1 twice as long, every complete
rescheduling by the GA from the snapshot is feasible (the DES checks it). Zero disturbance: the DES realizes GA
plans exactly (toy, toy-workers, s-batch instance; Definition of Done).

## 5a. First comparison on the Fidentis case (2026-11-19; outdated, see the note below)

**Outdated data (2026-11-26).** §5a–§5e and notebooks 08 and 09 were computed with blank milling 62 and flipped
milling 60 minutes per part; the Fidentis case now has 45 and 30 (user, protocol (119)). The numbers are not rerun.

`notebooks/ga_compare.py`, results in `notebooks/results/ga_compare.json`. Fidentis case with 10 orders (189
operations), static, makespan, 60 s per GA run, 6 seeds, default parameters with the linear delay of that day
($1.5 \cdot$ the longest duration, since replaced by the logarithmic map of §3); "no-delay" is the same GA without
delay. Rule (SPT/ECT) and CP-SAT (60 s, 12 threads, with the rule plan as hint) from notebook
08's stored run. Every GA plan passes the checker.

| s-batches | planner | makespan best / mean / worst | overtime | batches | setups saved |
|---|---|---|---|---|---|
| without | rule SPT/ECT | 30790 | 0 | – | – |
| without | best rule (LRP) | 25980 | 0 | – | – |
| without | CP-SAT | 23080 | 762 | – | – |
| without | GA | 24570 / 24580 / 24590 | 743 | – | – |
| without | GA no-delay | 23100 / 23527 / 24540 | 707 | – | – |
| with | rule SPT/ECT | 30730 | 0 | 38 | 675 |
| with | best rule (MWKR) | 24850 | 0 | – | – |
| with | CP-SAT | 24500 | 916 | 25 | 465 |
| with | GA | 23190 / 23952 / 24570 | 435 | 31 | 610 |
| with | GA no-delay | 23100 / 23210 / 23460 | 881 | 33 | 515 |

Findings:

- **With s-batches the GA beats CP-SAT** at equal wall time: 23100 to 23460 (no-delay, all 6 seeds) against 24500,
  on one core against 12 threads. Without s-batches the best GA run (23100) is about level with CP-SAT (23080), the
  mean is worse. The s-batch slots make the CP-SAT model larger ([08](08_serial-batches.md) §6a); for the GA the
  decoder forms the s-batches and the chromosome does not grow.
- **The delay window as scaled hurts.** With a window of up to 2853 minutes the GA is worse than
  without delay in both variants (means 24580 against 23527, 23952 against 23210). A random delay key looks up to
  two days ahead, so most decodes wait far too long. This confirms the open point on the delay scale (§6); waiting
  helps in the hand example, but needs a range that fits our durations.
- **The makespan moves in steps of about a working day** (24540 → 23100 = 1440 minutes): the plan ends when the last
  attended operation fits into a shift, so many plans share a value and improvements come in jumps. The histories
  show long plateaus and one or two jumps per run.
- **The GA was still improving at the end** (jumps in the last generations of several runs), after only 3 to 5
  generations (without s-batches) and 9 to 11 (with). The 12 runs in parallel slowed each decode about threefold (40 ms
  and 20 ms per decode alone; about 125 ms and 60 ms in the pool), so each run had roughly 20 s of single-core time.
- **The starting population is already strong:** the best of 15 rules and 85 random chromosomes is 23500 to 24930.
  SPT/ECT, the rule of notebook 08, is the worst of the 15 rules (best: LRP 25980, MWKR 24850); random chromosomes
  can use overtime, the rules cannot.

Limits: 6 seeds, wall-clock limits (not reproducible), CPU contention between the GA runs, CP-SAT values from one
earlier run; with one thread CP-SAT gave 22055 without and 26020 with s-batches in that run (protocol (75)), so
"one core against one thread" without s-batches favours CP-SAT. Makespan is not the thesis objective; the
comparison under the lexicographic objective and in the DES is part of the experiments.

## 5b. Notebook 09: two instances, the join key, fronts (2026-11-20; outdated, see §5a)

`notebooks/09_ga.ipynb` (built by `notebooks/build_09_ga.py`, runs in `notebooks/ga_runs.py`, results in
`notebooks/results/09/`). Instances: **fidentis** (two workers: workers 12.2 calendar days of work, mill 9.5) and
**balanced** (a third worker: workers 8.1, mill 9.5, no clear bottleneck), each with and without s-batches.
Makespan, 60 s per run; the best of the 15 rule plans; CP-SAT on 12 threads hinted with that plan; the GA in three
settings, 6 seeds each, 6 runs in parallel, 15 to 28 generations: all five keys ("GA"), delay keys ignored
($D^{\max} = 0$), join keys ignored (`GaParams(join=False)`, greedy join as in the rules).

| instance | s-batches | best rule | CP-SAT | GA best / mean | GA no-delay best / mean | GA greedy join best / mean |
|---|---|---|---|---|---|---|
| fidentis | without | 25980 | 23060 | 23190 / 23205 | 23080 / 23229 | 23190 / 23208 |
| fidentis | with | 24850 | 23120 | 23060 / 23443 | 23110 / 23272 | 23100 / 23362 |
| balanced | without | 24540 | 22170 | 22180 / 22920 | 22180 / 22492 | 22180 / 22920 |
| balanced | with | 24640 | 23680 | 22170 / 22193 | 22175 / 22209 | 23080 / 23098 |

Findings (details in the notebook):

- **The join key removes the cost of s-batches on balanced.** With s-batches every seed of the GA reaches 22170 to
  22230, a working day below the greedy join (23080 to 23130) and level with the GA without s-batches (22180). The
  GA forms fewer batches there (20 against 34) and saves fewer setup minutes (335 against 545). Without s-batches
  the join keys decide nothing (same values as the greedy join). On fidentis no clear effect (one seed of each
  setting stays a day behind).
- **s-batches do not shorten the makespan** on either instance (balanced 22170 against 22180, fidentis 23060
  against 23080); their saving shows in worker minutes (300 to 400 in the GA's best plans), while the makespan moves
  in working-day steps. The earlier statement "s-batches lengthen the balanced makespan" held for the greedy join.
- **GA against CP-SAT:** level on fidentis, better on balanced with s-batches (every seed); CP-SAT reaches 22170 on
  balanced without s-batches, where the GA seeds split one day apart. CP-SAT on 12 threads is not deterministic:
  balanced with s-batches gave 23270 in the run before and 23680 now.
- **CP-SAT depends on its hint:** with the best rule plan it reaches 23120 on fidentis with s-batches, with SPT/ECT
  (§5a, notebook 08) 24500. The §5a statement "the GA beats CP-SAT with s-batches" came mostly from that weak hint.
- **Delay:** no gain under makespan.
- **Fronts (NSGA-II, 120 s, with s-batches, five keys):** balanced, makespan against overtime: 22250 at 447 minutes,
  23100 at 20, 23130 at 0. Fidentis stayed on the slow day (24540 at 50, 24570 at 0), while the run with four keys
  reached 23200 at 10; checked in §5c: the seed, not the join key.
  Against start deviation from the best rule plan, deviation falls to almost nothing within one day step (fidentis
  24720 at 5500 summed minutes, 24840 at 0), a day step moves most operations (balanced 22205 at 452225).

Limits: 6 seeds, wall-clock limits, makespan only, static instances, one NSGA-II run per front.

## 5c. Does the join key hurt NSGA-II? (2026-11-20; outdated, see §5a)

`notebooks/nsga_join_check.py`, results in `notebooks/results/nsga_join_check.json`. Fidentis with s-batches,
(makespan, overtime), 120 s per run, seeds 1 to 4, join keys used or ignored (`NsgaParams(join=False)`); every front
plan passes the checker.

| join keys | seed 1 | seed 2 | seed 3 | seed 4 |
|---|---|---|---|---|
| used | 24540 at 50 … 24570 at 0 | 24520 at 210 … 24570 at 0 | 24540 at 55 … 24600 at 0 | 24560 at 40 … 24600 at 0 |
| ignored | 23180 at 70 … 23240 at 0 | 24540 at 150 … 24620 at 0 | 24540 at 190 … 24620 at 0 | 24540 at 175 … 24640 at 0 |

(fastest and overtime-free point of each front, makespan at overtime minutes). Without join keys one of four seeds
reaches the faster working day (the 23200 of the earlier run was seed 1); with them none does. On the slower day the
fronts with join keys need less overtime (24570 at 0 against 24620 at 0 for the same seed). One of four against none
is no evidence that the join key hurts; it shows that NSGA-II at 120 s mostly misses the day the BRKGA reaches in
60 s (23060 to 23110, §5b). Plausible reason (own reading, not tested): NSGA-II keeps no elite bias and mutates one
key in $5\lvert \mathcal{O} \rvert$, so it explores less than the BRKGA's 20 % random mutants. Seeding NSGA-II with the
BRKGA's best plan would be a cheap fix if the fronts are used in the thesis.

## 5d. Rescheduling with arrivals in the DES (2026-11-22; outdated, see §5a)

Notebook 09 §6 (`resched_run` in `notebooks/ga_runs.py`, results in `notebooks/results/09/rescheduling.json`).
Fidentis case with arrivals: orders accepted over 10 working days (0.6 or 1.0 a working day; the mill manages about
0.77), 2 known at 0, due 10 working days after acceptance; nesting binds all at the next nesting time or under the
norm with a 3-day window and the arrival rate as forecast ([33](33_order-release-interface.md)); keyed disturbances
(sigma 0.2). Start plan by CP-SAT for every planner of a seed; repair between nesting times, complete rescheduling
at every nesting time with new orders. CP-SAT and the GA minimize the worker objective with a 60-minute buffer;
CP-SAT one thread, 5 deterministic seconds per level (as in the experiments); the GA 30 generations per
rescheduling (reproducible); the rule SPT/ECT. 4 seeds.


| rate | release | SPT/ECT | CP-SAT | GA |
|---|---|---|---|---|
| 0.6 | bind all | 12.8 | 5.5 | 1.8 |
| 0.6 | norm 3 d | 9.0 | 8.8 | 4.0 |
| 1.0 | bind all | 41.5 | 50.0 | 17.8 |
| 1.0 | norm 3 d | 36.2 | 38.2 | 28.8 |

- **The GA has the fewest tardy days in every setting** and on 13 of 16 seed and setting pairs at most as many as
  CP-SAT; above capacity with bind all it cuts them to less than half of both others (17.8 against 41.5 and 50.0).
  Its makespan is also shortest in every setting (16.1 to 26.5 days against 18.9 to 28.9).
- **CP-SAT is not better than the rule above capacity.** With 5 deterministic seconds per level (as in the
  experiments) it never hit the 120 s wall clock, so the budget, not a failure, stopped it; per call it used 27 to 176
  s of wall time, the GA 35 to 57 s (30 generations). At 0.6 bind all it beats the rule (5.5 against 12.8).
- **The norm helps the rule, not the optimizers.** It lowers the rule's tardy days (12.8 to 9.0, 41.5 to 36.2) but
  raises the GA's (1.8 to 4.0, 17.8 to 28.8): a planner that sequences well gains more from seeing the orders early
  than from a short queue.
- **Overtime** stays small for all (means 20 to 90 minutes over a run); no planner is consistently higher (the GA
  more with bind all, less under the norm).

Limits: 4 seeds, 4 to 11 orders per episode (seed 3 at rate 1.0 only 4), one CP-SAT budget, the rule optimizes no
objective; disturbances are only repaired. Own reading of the numbers.

To make the GA usable here, `horizon_bound` (the spread of the lexicographic weights, [06](06_due-dates.md) §4) is
computed once per instance object: a lexicographic `evaluate` asked it about 25 times per plan and took 98 % of the
time (69 ms per plan on 216 operations, now about 6 ms). `ga_planner.last` reports `wall_limited` like CP-SAT.
Test `test_ga_reschedules_arrivals_with_nesting` (dental example, three arrivals, every rescheduling accepted).

## 5e. The plan over time (2026-11-22; outdated, see §5a)

Notebook 09 §7: the plan history of the DES (`execute(..., keep_history=True)`, plan metrics (M10) of
[23](23_metrics.md)) for rate 1.0, seeds 1 and 4, both releases and all three planners (results in
`notebooks/results/09/history.json`). An animation shows the plan in force once a day (GA and CP-SAT, seed 1, bind
all; `viz.plan_at` rebuilds the plan at t from the change sets, `viz.plot_plan_state` draws it per order with finished
operations as realized), and step plots show the planned tardy days and makespan over the run.

**What the plan history shows** (rate 1.0, seeds 1 and 4):

- **Seed 1, bind all:** the GA's plan reaches 1 planned tardy day at day 2 and keeps it to the end. The rule's
  climbs with every binding to 22 by day 10.4. CP-SAT's reschedulings lower it (to 3 at days 9.2 and 10.2), but the
  repairs right after push it up again (9 at day 10.2, 14 at day 15.4, 18 at day 17.4): in that run disturbances
  triggered no rescheduling (triggered reschedulings exist since 2026-11-30, §3b), so a tight plan drifts and nothing re-sequences it. The GA's plan absorbs the same
  disturbances.
- **Under the norm the planners stay close until the late bindings** (planned tardy days at most 3 up to day 14 to
  15), when the held-back orders arrive together; from then on the GA's plan has the fewest (seed 1 day 16.2: rule 15,
  CP-SAT 11, GA 9; seed 4 at the end: 58, 55, 36).
- **Animation (seed 1, bind all):** at the end only O2 finished late with the GA (realized tardy days 1); with
  CP-SAT seven of eight orders did.

Own reading of 4 episodes per planner; the history is the plan in force, not the realized schedule (M10).

## 6. Assumptions and open points

- **Budget scaled to the free part** (open, user 2026-11-25; not in code, `GaParams` stay fixed per call): the GA's generations and population are fixed per
  call, so a small free part costs as much as a large one (§3b); they should grow with the size of the free part.
- **Delay scale.** Now logarithmic up to $D^{\max} = 100$ minutes (§3), chosen by judgement (user: median about
  10, maximum about 100), not tuned. A scale per step or per machine remains an alternative.
- **Waiting reaches only ready operations.** A lead can wait for partners that are already ready (all predecessors
  placed) but become available later; an operation whose predecessor is not placed yet cannot join. A look-ahead
  would be needed for that (later, if the experiments show it).
- **Random vectors decline half the partners.** With the threshold 1/2 a random key vector (every mutant) keeps
  about half of all partners out of s-batches. The BRKGA copes (§5b); for NSGA-II four seeds show no harm (§5c), so
  the threshold stays.
- **Join key: one flag per partner, not per pair.** An operation declines every s-batch or none; which lead it joins
  follows from the order of the decoder. The threshold 1/2 is own. The warm start encodes no declines, so a
  current plan with a partner kept out of an s-batch does not decode back to itself (it remains a starting point).
- **Not a model change.** The join key only widens which plans the decoder can reach; instance format, checker, DES
  and CP-SAT are unchanged (CP-SAT may already leave an s-batch slot empty), so the Definition of Done for a model
  feature does not apply.
- **Overtime per operation, not per worker and day.** The key allows overtime for an operation's shares; a
  worker's overtime on a day follows from the shares placed there. A key per worker and day would be closer to
  CP-SAT's $\mathrm{ot}_{z,\nu}$ ([12](12_cp-sat.md)) but needs the planning horizon in days before decoding (own
  choice, revisit if the experiments show the GA buys overtime inefficiently).
- **Parameters** ($N^{\mathrm{pop}}$, elite, mutants, $\mathrm{pr}^{\mathrm{in}}$) are taken from the source, not tuned.
- **Run time** (note for the experiments, user 2026-11-19): about 2 s per generation of 100 on one core for the
  Fidentis case (2026-11-19, before the dispatcher speed-up of 2026-11-20, §5). The 15 rule plans and the initial population are
  decoded first (then about 2.5 s on the Fidentis case, 17 s on the dental workers example; the dental example
  decoded 7 times slower than the Fidentis case for 1.5 times the operations, profiled and sped up since, [11](11_dispatching-rules.md)
  §5 "Speed"). Resolved in step 3: the time limit is checked after every
  decode, also in the seeding (§3, Stop; `ga.py`: `out_of_time()`), so a budget of 1 s ends the seeding early
  instead of being overrun; in the parallel mode it is checked after every generation (§3b). The process pool that
  lives for the whole DES run exists (`warm_workers`, §3b; starting one per rescheduling costs seconds on
  Windows). Inside the DES the GA runs with a time limit or patience (§3b), not only a generation count.
- **Single objective.** The DES needs one plan per rescheduling, so the GA minimizes the lexicographic objective.
  NSGA-II (Deb et al., 2002) with the same chromosome and decoder is the offline trade-off analysis (§3a).
  Stability is one of its objectives: `start_deviation(reference)` (§3a, test `test_start_deviation_by_hand`); the
  other candidate, machine changes against the reference, is not built.
- **NSGA-II operators and parameters** (crossover 0.9, key mutation $1/(5|\mathcal{O}|)$, $N^{\mathrm{pop}}$ 100) are own
  choices, not tuned; no change budget (an offline analysis).
- **No population carried across reschedulings.** Each rescheduling starts from the current plan, the rule plans and
  random keys.

- **Expected objective (§4a), open:** from a snapshot (2026-11-22) the replay re-simulates the past from 0 with the
  frozen times (cheap) and gives frozen shares and started s-batches one factor per operation, so their worker times
  may drift by rounding (an estimate, not the DES). Mean only: a quantile or
  the service level $P(f \le T)$ (Flores-Gómez et al. 2023) is one line more once wanted. Fixed scenario set for
  the whole run (common random numbers across chromosomes); resampling per generation (Sankary & Ostfeld 2018,
  `8M4VZ6UA`, PDF p. 4) not tried. No fast evaluator yet, and without one the expected GA does not search within 60 s (§4a); plan: a forward
  pass over the plan's precedence, machine-order and worker-order graph with the realized durations of all
  scenarios as NumPy arrays, checked for equality with `replay` on the small instances. $N^{\mathrm{sc}}$ not chosen; error falls as
  $O(1/\sqrt{N^{\mathrm{sc}}})$ (Flores-Gómez et al. 2023, PDF p. 13).

## 7. Sources

- Bean (1994): random keys, feasibility of all offspring (p. 154).
- Gonçalves et al. (2005): parameterized active schedules, priorities and delays as genes, delay formula (pp. 79,
  81).
- Gonçalves et al. (2011): BRKGA generation scheme, parametrized uniform crossover, parameter values (pp. 472–473,
  478).
- Deb et al. (2002): NSGA-II (fast non-dominated sorting, crowding distance, crowded comparison, elitist
  selection from parents and children, pp. 183–186); constraint domination (p. 192), transferred to the change
  budget (removed 2026-11-28, §3b).
- Lunardi et al. (2021): two real arrays (assignment, sequencing) with a decoder (p. 420).
- Defersha & Rooyani (2020): an alternative without machine keys, the machine that finishes soonest (p. 2);
  seeding with the ECT rule plans covers that choice.
- Flores-Gómez et al. (2023, Zotero `5LQ7XIL8`): stochastic FJSP, Monte Carlo scenarios inside a tabu search,
  service level (PDF pp. 1, 4, 7, 8, 13) (§4a, §6).
- Leon, Wu & Storer (1994, Zotero `7T6HU5N6`): robust schedules for a right-shift control policy, a surrogate
  robustness measure embedded in a GA (PDF p. 1) (§4a).
- Huang et al. (2024, Zotero `LD25WQL3`): DCE-BRKGA, populations of solutions and of scenarios co-evolve and
  evaluate each other (PDF pp. 3, 9); average and pessimistic fitness criteria (abstract, PDF p. 1) (§4a).
- Sankary & Ostfeld (2018, Zotero `8M4VZ6UA`): resampling a small suite of scenarios in each generation of an EA
  (PDF p. 4) (§6).
- Defersha & Rooyani (2020, Zotero `3YCCVJP7`): parallel island model with migration for an FJSP GA on 48 CPUs
  (PDF p. 13) (§3b, the alternative not chosen).
- Own modeling: the decoder is the project's dispatcher; the delay window applied to runs, p- and s-batches and
  workers; the overtime key; the join key; the initial population from the rule plans.

## 8. Change log

| Date | Commit | Change |
|---|---|---|
| 2026-11-19 | 6a204ee | Step 1: delay window in `dispatch_plan`, `planners/ga.py` (BRKGA with priority, machine and delay keys), `tests/test_ga.py`. |
| 2026-11-19 | 6a204ee | Step 2: overtime key (allowance per operation) in `dispatch_plan` and the chromosome ($4\lvert \mathcal{O} \rvert$ keys); hand example 2; s-batches with overtime tested. |
| 2026-11-19 | 6a204ee | Step 3: `solve_ga` from a snapshot with warm start, change budget (rank by excess) and a time check after every decode; `ga_planner`; tests in the DES, budget mutation-checked, zero disturbance. |
| 2026-11-19 | 6a204ee | Step 4: `planners/nsga2.py` over the same keys and decoder; `tests/test_nsga2.py`. |
| 2026-11-19 | 043ee7f | §5a: first comparison with rule and CP-SAT on the Fidentis case (`notebooks/ga_compare.py`). |
| 2026-11-20 | 043ee7f | Logarithmic delay map ($D^{\max} = 100$) instead of the linear one; `start_deviation` objective for NSGA-II; §5b notebook 09. |
| 2026-11-20 | 2031859 | Join key ($5\lvert \mathcal{O} \rvert$ keys): a partner may decline an s-batch; `dispatch_plan(..., join)`, `GaParams.join`; hand example 3. |
| 2026-11-20 | 2031859 | `NsgaParams.join`; §5c: the join key does not hurt NSGA-II (4 seeds). |
| 2026-11-22 | cda44bd | §3b: planner `"ga"` in the experiments, `wall_limited`; lexicographic weights cached per instance (evaluation ~0.35 s → ~8 ms on dental workers). |
| 2026-11-22 | ee64f17 | §4a from a snapshot: `with_snapshot`, `replay_from`, `planner_scenarios`; `expected` takes the scenarios per instance. |
| 2026-11-22 | 02aa20b | §4b time-buffer baseline, `planners/buffer.py`; first comparison. |
| 2026-11-22 | 02aa20b | §4a expected objective over the planner's own scenarios, `objectives.expected`. |
| 2026-11-22 | 4c1f3cd | §5d: GA, CP-SAT and rule rescheduling with arrivals in the DES; `horizon_bound` cached per instance; `ga_planner.last["wall_limited"]`. |
| 2026-11-22 | 220bec2 | §5e: plan history of the rescheduling runs, animation and metrics over time (`viz.plan_at`, `viz.plot_plan_state`). |
| 2026-11-24 | 0cf636e | Population size measured in rescheduling (§3b); script `scripts/ga_population.py`. |
| 2026-11-24 | 30a01c2 | Stagnation stop `GaParams.patience` ($N^{\mathrm{pat}}$), `PolicyConfig.patience`; measurement of the improvement generations in rescheduling (§3). |
| 2026-11-25 | 6bc0434 | GA against CP-SAT on the same rescheduling calls (§3b); script `scripts/ga_vs_cpsat.py`. |
| 2026-11-26 | f46302a | Note: §5a–§5e computed with the old blank milling times (62 and 60 per part). |
| 2026-11-27 | 2c57ef2 | Inner planner of the phantom wrapper ([33](33_order-release-interface.md) (N6)): no change to the GA; the hint is the warm start. |
| 2026-11-28 | 5298a3a | Change budget removed (`solve_ga`, `ga_planner`, `budget_excess`, `over_budget`; user); the rank is the objective value. |
| 2026-11-30 | 55c41e2 | §3b: master-slave ranking (`GaParams.workers`, `warm_workers`, joblib), `GaResult.timed_out`; GA without generation limit (time limit and patience 20) in the sw experiments; GA as the planner of triggered reschedulings (`PolicyConfig.triggered`), stop at value 0 there (`GaParams.target`). |
| 2026-12-02 | d4018be | §3b: main experiments with 60 s per full call for the GA and CP-SAT (`call_budget`), 30 s for triggered calls (user, protocol (164)). |
| 2026-12-08 | f490ffe | Consistency pass (review/math-2026-12-07): status line (join key, parallel ranking, runs on Fidentis in §5a–§5e), five keys, §6 run-time and single-objective notes updated (time check after every decode, process pool, `start_deviation`), triggered-call objective stated as in `experiment.run_one` (target 0 only with the short objective), section references (05 §5, 07 §5), Davenport year, `GaParams` defaults, duplicated `solve_ga` entry merged, "outdated" marks on §5a–§5e, s-batch wording, change-log hashes and order. |
| 2026-12-08 | f490ffe | Symbol and term decisions (user 2026-12-08): $\alpha^{\mathrm{in}}$ → $\mathrm{pr}^{\mathrm{in}}$; $z_\alpha$ → $\Phi^{-1}(\alpha^{\mathrm{buf}})$; §4a states that the planner scenarios keep mean 1 against the evaluation's $\bar\varepsilon$ (design). $q$ (number of objectives) and $s$ (scenario index) stay (clash list, [notation.md](notation.md)). |
| 2026-12-08 | f490ffe | (O11) buffer first fixed as the objective of the Fidentis experiments (user 2026-12-08); stale "objective open" passages replaced (protocol (176)). |
| 2026-12-09 | 54cb77e | Machine key: no effect only for `fidentis.json`, live for `fidentis-schoene-welt` (todo-thesis-review, 4.2.2) |
| 2026-12-19 | (this commit) | §3b: time after a disturbance corrected: `ga` and `ga-phantoms` 60 s, not 30 s, in `main-*` and `main2-*` (protocol (232)). |
| 2026-12-20 | 80a3ed3 | §3b: after a disturbance the GA keeps the repaired plan if it finds nothing better (user, protocol (236)). |
| 2026-12-20 | 80a3ed3 | §3b: report of the starting plans per level (user, protocol (243)). |
| 2026-12-21 | ad90573 | §3b: the repaired plan with the new orders placed is warm start and kept plan in every call, arrivals included (user, protocol (265)). |
