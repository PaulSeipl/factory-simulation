# 12 CP-SAT model

Files `1x` describe solution methods; files `0x` describe model components.

## 1. Prose description

A constraint programming model of the FJSP, solved with OR-Tools CP-SAT. It starts from the base model ([01](01_basic-fjsp.md), C1–C5) and carries the extensions up to C15 (runs and p-batches [03], workers and calendar [04], s-batches [08]). It is built in two cases: **static** (§§2–6: the whole instance is known at time 0, no disturbances) and **from a snapshot** at time $t$ for complete rescheduling (§7, with workers and calendar §7a–b, short calls and call budgets §7c). Purpose: exact solutions and lower bounds for small instances, and the reference ("oracle") against which dispatching rules and the GA are compared. Because minimizing the makespan is NP-hard in the strong sense already for the base model that this model extends ([01](01_basic-fjsp.md), §1; the restriction argument carries over, a claim for (O11) is not made here), optimality can only be expected up to a size that has to be determined experimentally.

The model follows the interval-based CP models of the sources (Kasapidis et al., 2021, (18)–(22); Lunardi et al., 2020, (33)–(40); Naderi & Roshanaei, 2022, (8)–(12)), which are written for IBM CP Optimizer; the transfer to CP-SAT is own.

## 2. Sets, parameters, variables

No new symbols in [notation.md](notation.md) except the solver-internal auxiliary names used below and not registered there ($a_{o,m}$, $c_{o,j}$, $E_o$ in §7, $\mathrm{num}$, $\mathrm{den}$ in §7b, $f_i^*$ in §7c). Solver-internal objects:

- $S_o, C_o \in \{0, \dots, H\}$: start and completion of $o$ (integer variables)
- $x_{o,m} \in \{0, 1\}$: presence literal, $o$ runs on $m$
- $a_{o,m}$: optional interval of fixed size $p_{o,m}$ starting at $S_o$, present iff $x_{o,m} = 1$
- $H_0 = \max_k r_k + \sum_{o} \max_{m \in M_o} p_{o,m}$: horizon of the static model without calendar (every operation in sequence on its slowest machine after the last release; always feasible; an operation without machine counts with $p_o$). From a snapshot ($H_t$ of [06](06_due-dates.md) §4) it starts after $t$ and the frozen part (§7), with a calendar it is a serial plan inside the shifts (§7b), and with the makespan and a hint it is capped at the hint's end (§3); `_horizon` computes all cases

## 3. Constraints

| Constraint ([01](01_basic-fjsp.md)) | CP-SAT |
|---|---|
| C1 assignment | `add_exactly_one`$(x_{o,m} : m \in M_o)$ |
| C2 non-preemption | `add`$(C_o = S_o + \sum_{m} p_{o,m} x_{o,m})$; each $a_{o,m}$ has fixed size $p_{o,m}$ |
| C3 precedence | `add`$(S_{o'} \ge C_o)$ for every $(o, o') \in P$ |
| C4 release | lower bound of the domain of $S_o$: $S_o \ge r_{k(o)}$ |
| C5 machine capacity | `add_no_overlap`$(\{a_{o,m} : m \in M_o\})$ per machine $m$ |

All optional intervals of an operation share its start variable $S_o$. The official OR-Tools FJSP example instead creates separate start/end variables per alternative and links them with `only_enforce_if` (Google OR-Tools, `flexible_job_shop_sat` example). Both are equivalent here because the processing time is fixed per machine; the shared start needs fewer variables and no reified constraints. Absent intervals are ignored by `add_no_overlap`, so only the chosen machine is occupied.

**Runs** ([03](03_carriers.md)): C8 as $x_{o,m} = x_{\operatorname{first}(G_R),m}$ for all operations of a run; C9 as one optional interval per run and machine, $[S_{\operatorname{first}(G_R)}, C_{\operatorname{last}(G_R)})$ with variable size and presence $x_{\operatorname{first}(G_R),m}$ (`new_optional_interval_var`), which replaces the intervals of the run's operations in `add_no_overlap`. Frozen operations of a run enter only through this span.

**p-batches** ([03](03_carriers.md)): batch slots per family of operations (same step, machines, durations, capacity and worker shares; operations of one step with different shares never share a run in the model, which C10 would allow; in the instances all carriers of a step have the same shares, `_p_batch_families`): slot presence $u_j$, start $S^{\mathrm{slot}}_j$, machine $g_{j,m}$, assignment $y_{o,j}$ (`only_enforce_if` for equal start and machine), capacity $\sum_o y_{o,j} \le c_s\,u_j$, one optional interval per slot and machine in `add_no_overlap` instead of the operations' intervals; symmetry breaking by slot order.

**s-batches** ([08](08_serial-batches.md) C15, 2026-11-18, `_s_batch_slots`): slots per family (one s-batch step, the same shares including the qualified set, all with or all without machine; this is narrower than C15, which needs only the same chosen worker, and operations of one step with different shares never batch; `_s_batch_slots` key `(step, shares, has machine)`; no effect while all operations of a step have the same share, not verified in the generator or `data/routes`, **[uncertain]**), operation $i$ of a family in exactly one slot $j \le i$. Per slot: used $u_j$ ($u_j \ge u_{j+1}$), start $S^{\mathrm{slot}}_j$, end $C^{\mathrm{slot}}_j$, machine $g_{j,m}$ with $\sum_m g_{j,m} = u_j$ if the step has machines. $y_{o,j} \Rightarrow S_o = S^{\mathrm{slot}}_j \wedge C_o = C^{\mathrm{slot}}_j \wedge g_{j,m} = x_{o,m}$ (`only_enforce_if`); the length
$$C^{\mathrm{slot}}_j = S^{\mathrm{slot}}_j + p^{\mathrm{su}}_s\,u_j + \sum_o c_{o,j},\qquad c_{o,j} = \begin{cases}\sum_m (p_{o,m} - p^{\mathrm{su}}_s)\,x_{o,m} & y_{o,j}\\ 0 & \neg y_{o,j}\end{cases}$$
(for a step without machine, $p_o - p^{\mathrm{su}}_s$ replaces the sum, `fixed_duration - setup`) with $c_{o,j}$ an integer variable fixed by two reified equalities (the product $y \cdot x$ avoided); $\sum_o y_{o,j} \ge u_j$ and $\sum_o n_o\,y_{o,j} \le c_s\,u_j$ (without capacity: the family's total units). The members have no C2 and no machine interval of their own; the slot has one optional interval per machine $[S^{\mathrm{slot}}_j, C^{\mathrm{slot}}_j)$ with $g_{j,m}$ in the machine's no-overlap and one share set over the slot with presence $u_j$ (C11–C14 as for any share). Size per family of $n$ operations: $n$ slots, $n(n+1)/2$ literals $y$ and as many $c$, and per share and qualified worker one optional worker interval per slot ($n$ per share and worker). A slot with two or more members gets the batch id of its member with the smallest index. **Hint of batches**: per family the batches of the hint (an operation without batch id is one of its own) are ranked by their member with the smallest index, and batch $r$ takes slot $r$: $y_{o,j}$ hinted 1 there and 0 elsewhere (§6; until 2026-11-26 the slot of that member's position, which left gaps in the used slots).

**Horizon from the hint** (2026-11-19): with the makespan objective and a hint, every time variable is bounded by the hint's end instead of the serial bound (`serial_end`: all free operations one after another, inside the shifts; 60640 minutes = 42 days for 10 Fidentis orders): the optimal makespan is at most the hint's, and the calendar variables (a break and an overtime variable per worker and working day) shrink with the horizon. If the capped model has no solution (an infeasible hint), `solve` solves again with the full horizon. Other objectives keep the serial bound: their optimum may end after the hint.

## 4. Objective function

The objective is a parameter (`simulation.objectives.Objective`): a pair of an evaluator on a finished schedule and a builder of the CP-SAT expression. A test checks that both agree on the CP-SAT solution. Implemented: the makespan $C_{\max}$ = `add_max_equality`$(C_{\max}, \{C_o\})$, `minimize`$(C_{\max})$ (default; validation on the Brandimarte instances), and with due dates total tardiness and the number of tardy orders, also combined lexicographically ([06](06_due-dates.md) §4): `solve` minimizes the levels one after another, each bounded by its value and hinted with the previous solution (`_solve_levels`); the weights of (O3) only combine the level values into the reported objective and bound (`_value_and_bound`). Further objectives of the worker model are (O4)–(O7) ([04](04_workers.md), §7b below), those of the rescheduling experiments (O8)–(O11) ([05](05_rescheduling-frozen-part.md), [06](06_due-dates.md); §7c). The Fidentis experiments use (O11) buffer first (user 2026-12-08, [06](06_due-dates.md) (O11)).

## 5. Implementation in code

`simulation.planners.cpsat.solve(ci, objective=MAKESPAN, time_limit=10.0, workers=8, seed=0, hint=None, snapshot=None, deterministic_time=None, horizon_cap=None, symmetry=(), stop=None, call_budget=False, complete_only=False) -> CpSatResult` with `status` (CP-SAT status name, `KEPT` (§6) or `STOPPED`), `schedule` (list of `Assignment`, empty without solution), `objective`, `bound` (best proven lower bound), `wall_time`, `breaks` (§7b), `levels` (the solver's value per level), `wall_limited` and `hint_completion` (§6). Parameters beyond the first four:

- `hint`: a complete plan as solution hint (§6); `snapshot`: the model is built from the snapshot (§7).
- `deterministic_time`: work-based limit per level, so that the result does not depend on the machine's load (one worker, test in `tests/test_cpsat.py`); `CpSatResult.wall_limited` is true if the wall clock stopped an unproven level instead.
- `horizon_cap`: upper bound of all times; `None` means the hint's end for the makespan with a hint (§3), `0` the full horizon.
- `symmetry`: pairs $(a, b)$ with $S_a \le S_b$ (§6); `stop`: a `threading.Event` that ends the solve early (§10, 2026-11-24); `call_budget`: `time_limit` is the wall clock of the whole call (§7c).

**Code structure** (2026-12-01, protocol (154)). `solve` builds the model with one function per constraint group, then solves it level by level, then reads the plan from the solution. The builders run in a fixed order, because the order of the variables and constraints in the model steers CP-SAT's search: reordering them changes results under a time limit, even though no constraint changes. `_Frozen` holds the snapshot's fixed part (frozen operations, pending removals, their ends, $t$). `_Build` holds the model and its variables: $S_o$, $C_o$, $x_{o,m}$, the worker literals, the batch slots, and the intervals per machine and per worker.

| Constraints | Function |
|---|---|
| horizon $H_0$ (static), $H_t$ (snapshot) | `_horizon` |
| C1, C2, C1', C4, C6 (free operations); C7 (frozen operations) | `_add_operations` (`_add_free_operation`, `_add_frozen_operation`) |
| C3 | `_add_precedences` |
| C8, C9 | `_add_runs` |
| C11 (one worker per share) | `_add_shares`; for operations outside a batch `_add_operation_shares` |
| C10 (p-batch slots) | `_p_batch_families`, `_add_p_batch_slots` |
| C15 (s-batch slots) | `_s_batch_slots` |
| C5, C12 | `add_no_overlap` in `solve` |
| C7$^o$ (frozen worker time, pending removals) | `_add_frozen_worker_time` |
| symmetry pairs (§6) | `_add_symmetry` |
| C13, C14, C14$^f$ (§7b) | `_calendar` |
| hint (§6) | `_add_hints`, `_hint_s_batch_slots`, `_hinted_worker_time` |
| levels of (O3), hint completion (§6) | `_solve_levels` (`_complete_hint`, `_solve_level`, `_keep_previous_level`) |
| output | `_extract_schedule`, `_extract_breaks`, `_value_and_bound` |

Verification (`tests/test_cpsat.py`):

- **Independent optimality check** on the toy instances: a brute force enumerates every machine assignment and every precedence-respecting order and starts each operation as early as possible. Every semi-active schedule arises this way, and for a regular criterion such as the makespan an optimal schedule is semi-active (Dauzère-Pérès et al., 2024, p. 414). Results: toy-3x3 optimum 10, toy-dag-3x4 optimum 11; CP-SAT reports OPTIMAL with the same values.
- Every CP-SAT solution passes the feasibility checker, and the objective evaluator agrees with the CP-SAT objective value.
- mk01: CP-SAT is not worse than any dispatching rule.

Results on the Brandimarte instances (own computation, 10 s time limit, 8 workers, one run each; best rule = best of the 12 dispatching combinations of [11](11_dispatching-rules.md), computed with 12 combinations before EDD was added (now 15, 5 sequencing rules × 3 assignment variants); the table was not re-run, and since 2026-10-20 the horizon cap, the hint completion and the level machinery changed the warm-start path; warm start see section 6):

| | best rule | cold | bound | gap | warm | bound | gap |
|---|---|---|---|---|---|---|---|
| mk01 | 42 | 40 | 40 | 0.0 % | 40 | 40 | 0.0 % |
| mk02 | 30 | 26 | 26 | 0.0 % | 27 | 25 | 7.4 % |
| mk03 | 204 | 204 | 204 | 0.0 % | 204 | 204 | 0.0 % |
| mk04 | 70 | 60 | 60 | 0.0 % | 60 | 60 | 0.0 % |
| mk05 | 183 | 175 | 170 | 2.9 % | 176 | 170 | 3.4 % |
| mk06 | 73 | 66 | 37 | 43.9 % | 65 | 39 | 40.0 % |
| mk07 | 150 | 148 | 133 | 10.1 % | 145 | 133 | 8.3 % |
| mk08 | 523 | 523 | 523 | 0.0 % | 523 | 523 | 0.0 % |
| mk09 | 311 | 307 | 307 | 0.0 % | 307 | 307 | 0.0 % |
| mk10 | 227 | 251 | 183 | 27.1 % | 215 | 183 | 14.9 % |

Gap = (makespan − bound) / makespan. The optimum lies in [bound, makespan]; at gap 0 CP-SAT has proven optimality itself. No comparison with best-known values from the literature yet (these must be taken from a cited source).

**Runs are not reproducible.** With 8 workers the parallel search depends on timing: in an earlier cold run with the same settings mk02 ended at 27 with bound 25 (FEASIBLE), here at 26 with bound 26 (OPTIMAL); mk06 gave 64 / 38 and mk10 253 / 183. For reported results either use a `deterministic_time` limit with `workers=1` or with several workers and `interleave_search` (reproducible for a given seed, also for runs stopped with FEASIBLE, and independent of the machine's load; tested in `tests/test_cpsat.py` and 2026-12-17 on mk06/mk10, §7; the OR-Tools troubleshooting guide, `ortools/sat/docs/troubleshooting.md`, says the same; a wall-clock limit, or several workers without `interleave_search`, is not reproducible once the search is cut off; `_new_solver` does not set `interleave_search`, so the experiment configurations with `workers: 8` and `deterministic_time: 300` are not reproducible) or repeat runs and report mean and spread.

Observations:

- mk03 and mk08 are solved at the best rule's value: there the rule was already optimal.
- Within 10 s, CP-SAT's bound is close to simple bounds (largest forced machine load on mk07: 133 = bound; total minimum work divided by the number of machines on mk05: 168 vs. bound 170). On instances with high routing flexibility (mk02: 4.1, mk06: 3.3 eligible machines per operation on average) the bounds are weak, because a lower bound cannot know which machine receives which work. With 60 s: mk02 27 / 26, mk06 58 / 49 (one run each).

## 6. Warm start

**What.** CP-SAT receives a complete, feasible schedule as a *solution hint*: for every operation the hinted start $S_o$, end $C_o$ and machine choice ($x_{o,m} = 1$ for the hinted machine, 0 otherwise). The hint used is the best of the 15 dispatching combinations (5 sequencing rules × 3 assignment variants) under the objective (`simulation.planners.dispatching.best_dispatch`), so it is cheap (milliseconds) and always feasible (checker-tested, [11](11_dispatching-rules.md)).

**Why.** A cold start begins without any solution. On large instances the search may need most of the time limit to reach the quality a simple rule achieves immediately (mk10: cold 251–253 after 10 s vs. 227 for MWKR + ECT; measured with 12 combinations). A hint lets the search start from a good schedule and improve it.

**What it does not do.**

- A hint is **not a hard constraint**: the solver tries to stay close to it for a while and then gradually returns to its default search; partial and infeasible hints are allowed (Google OR-Tools, CP-SAT model documentation, section "Solution hinting"). "Never worse than the rule" is therefore not guaranteed by the hint. For the makespan it is guaranteed by the horizon cap (§3, since 2026-11-19): every time variable is at most the hint's end, so every solution has $C_{\max} \le$ the hint's makespan (an infeasible hint makes the capped model infeasible, and `solve` falls back to the full horizon). For the other objectives it is only observed; a guarantee would need a bound on the objective or returning the hint if CP-SAT ends worse, and neither is implemented.
- It does **not improve the lower bound**: the bound comes from the solver's reasoning about the constraints, not from known solutions (table: bounds are the same or within ±2 of the cold run). Proving optimality is not easier with a hint.
- It can **bias** the search towards the hinted region: in the run above the warm start ended worse than the cold start on mk02 (27 vs. 26) and mk05 (176 vs. 175). Because of the run-to-run variance (section 5) one run per instance does not show whether this is systematic.

**Result (one run each, 10 s):** large improvement on the largest instance (mk10: 251 → 215, now better than the rule), small improvements on mk06 and mk07, no change where cold already proves optimality, slightly worse on mk02 and mk05.

**Use in the thesis.** For the GA and the DES the relevant setting is rescheduling under a time limit, where a previous plan exists. `cpsat_planner` hints that plan (§7); the warm start of this section is the first step towards it.

**Hint of the s-batch slots and completion of the hint** (2026-11-26, own; found on the schöne Welt, [21](21_instance-generator.md) §6). The hint covers starts, ends, machines, workers and the s-batch slots $y_{o,j}$; the slots of a family are used from the front ($u_j \le u_{j-1}$). Until 2026-11-26 a hinted s-batch went into the slot of its first member's position, which leaves gaps in the used slots as soon as a family has two batches: the hint was infeasible (fixed, the model is INFEASIBLE from one day of orders on), and from about three days of orders (258 operations) CP-SAT found no plan within 30 s, also in the rolling rescheduling. Now the batches of a family (an operation without batch id is one of its own) are ranked by their member with the smallest index and batch $r$ takes slot $r$; since every earlier batch has a smaller first member, $r$ is at most that member's position, so the symmetry $j \le i$ holds. Even a feasible partial hint was not completed within 30 s at five days (430 operations); `solve` therefore first solves the model with the hinted variables fixed (the rest follows at once) and then hints every variable with that solution (a complete hint; the previous level's solution is passed on the same way, §5). An infeasible hint is left as it is. Hint of the breaks and the overtime per worker and day: from the hint's worker time (break at the earliest clear start in its window, overtime from the last share of the day). Result (schöne Welt, total tardiness, 30 s, all threads): 3 days OPTIMAL in 7 s, 5 days OPTIMAL in 25 s, 10 days (860 operations, about 8800 slot literals $y$) still UNKNOWN: the slot model grows quadratically ([08](08_serial-batches.md) §6, §6a). Test: `test_hint_with_several_s_batches_per_family_gives_a_solution_at_once` (fails on the code before the fix).

**A lexicographic level without solution** (2026-11-26, own). The levels are solved one after another, each with the previous level's solution as a complete hint (math/06 (O3)). In the rolling run of the schöne Welt (20 s per level) the third level (`active_makespan`) once found no solution within the limit, and `solve` raised. Now it keeps the previous level's solution (it satisfies every constraint of the later model): the model with every variable fixed to that solution is solved for the output, the status is FEASIBLE, `levels` holds the values of the levels solved, and the bound counts nothing for the unsolved level and the ones below. Test: `test_a_lexicographic_level_without_solution_keeps_the_previous_one` (one day, work limit 0.05: the third level gets nothing; fails on the code before).

**Completion with the first level and the rule fallback** (2026-11-26, own; found in the rolling runs with
phantoms, [33](33_order-release-interface.md) (N6)). The completion of a partial hint (above) had no objective: it
placed the new orders anywhere, often late. Without phantoms CP-SAT repaired that within the limit, with phantoms
(about 2.5 times the free operations) it did not, and the planned real tardiness grew from call to call (proof of
concept, 15 s per level: 0, 0, 11, 26, 49, 71 missed cutoffs). Now the completion minimizes the first level over the
free variables (the hinted ones fixed), within the same time limit; afterwards the same week gives 0 missed cutoffs
in the first five calls, and the run without phantoms is OPTIMAL in every call (before: FEASIBLE and two fallbacks
at 5 s). Its status is reported (`CpSatResult.hint_completion`, `planner.last["hint_completion"]`). If the first
level still found no solution, `cpsat_planner` returned the rule plan (SPT + ECT) from the snapshot with status
FALLBACK instead of raising (on every instance from 2026-12-17; before only with workers and a calendar, otherwise the planner kept the current plan, which lacks the orders that arrived since; the interface has no current breaks to fall back on); the
rolling runs had stopped at that point. Since 2026-12-20 a first level without solution keeps the completed hint and
the planner returns its start plan, the better of the current and the EDD + ECT plan (below and §7d). Test:
`test_cpsat_without_solution_returns_the_edd_plan`.

**A level without solution, first level included** (2026-12-20, own). Until then a first level that ended UNKNOWN made
`solve` return no plan, although the hint completion had a feasible one: in 243 of the 244 rule fallbacks after a
disturbance in `main2-daily-load95`, policy `cpsat`, the completion was OPTIMAL. Cause (search log): CP-SAT confirms at
once that the complete hint is feasible, but reports it as a solution only after presolve, and presolve outlasts the
level's share (a fifth of the budget with five levels: 6 of 30 s). Level 1 alone with 150 s, eight calls of a rolling
`main2-daily-load95` run on the laptop (8 threads): first solution, the hint, after 0.9 s at 550 operations, 7.6 s at
867, 11 to 24 s from 1001 to 1651. In the logs most of it is the presolve step `Probe`, run up to three times; it counts
hardly any deterministic time (0.02 units for 3.4 s), so `deterministic_time` does not bound it. The solver can also stop
before its limit ("Stopped after presolve" after 4.8 of 6 s).

**No probing in the level solves** (user 2026-12-21). Presolve rewrites the model into a smaller equivalent one (on 1651
operations from 14,371 to 7,369 variables) in up to three rounds; about 90 % of its time is the probing step, which
`cp_model_probing_level` controls (default 2) and which hardly counts deterministic time (OR-Tools 9.15,
`sat_parameters.proto`). Each level is a solve of its own, so it presolves anew. On 15 captured calls of 1000 operations
or more at the call budget, CP-SAT improved the start plan in 1 as it was, in 15 with `cp_model_probing_level = 0`, in 14
without presolve and in 13 with probing limited (`results/cpsat-presolve/README.md`; repeated runs varied about as much as
the gaps between the last three). The level solves therefore run with `cp_model_probing_level = 0`; the rest of presolve
stays. The hint completion keeps the default: there, without probing and with 8 threads, a feasible EDD plan was once
reported INFEASIBLE (`results/cpsat-keep-hint/spurious.py`); in a level such an error only keeps the plan before it.
Without probing, the wrong INFEASIBLE of presolve at a level bound (toy-workshop fixture, 2026-11-11, change log) no
longer occurs; the retry without presolve stays, and `test_later_level_survives_a_wrong_presolve_infeasible` turns
probing back on to cover it. Test: `test_the_level_solves_run_without_probing`.

Now a level without a solution keeps the solution before it (the completed hint at the first level), and the levels
below still run from there (user 2026-12-20; before, the solve ended at that level). For a kept level $i$ the bound of the
next levels is the kept value, so no level gets worse; the result is feasible, but not proven optimal, and the kept
level has lower bound 0. The fixed solve that rebuilds the kept solution has a limit of its own (`KEEP_TIME`) and counts
against the call budget. `level_statuses` holds CP-SAT's status per level. If no level finds a solution, the status is
KEPT and there is no bound. Without a completed hint a first level without solution still gives no plan. Tests
(`tests/test_cpsat.py`): `test_the_levels_below_a_failed_one_still_run`,
`test_a_kept_hint_reports_its_value_for_a_single_objective`,
`test_without_a_completed_hint_the_first_level_still_fails`, `test_a_stop_before_the_hint_is_kept_ends_the_solve`.

**Symmetry pairs** (2026-11-26, for phantoms, [33](33_order-release-interface.md) (N6) lever 4). `solve(symmetry=[(a, b), ...])` adds $S_a \le S_b$ for every pair of free operations (pairs with a frozen operation are skipped); `cpsat_planner(symmetry=f)` computes the pairs from each instance with `f(ci)`. The caller must ensure that every plan has a mirror image meeting the pairs; then the optimum is unchanged. Test: `tests/test_phantoms.py`. A pair the hint breaks ($S_a > S_b$ in the hint) is left out for that call (2026-11-27, own): with it the fixed model of the hint completion is INFEASIBLE although the hint is a feasible plan. This occurred in 1–4 calls of every rolling run with phantoms: the truncation cut two phantoms of one day to different lengths in one call (different signatures, no pair, CP-SAT ordered them freely) and to equal lengths in the next (equal signatures, the pair added, the previous phantoms hinted against it). Leaving pairs out keeps the optimum: a plan meeting all pairs meets every subset, so only the symmetry breaking of that call gets weaker. Test: `test_a_hint_breaking_a_symmetry_pair_is_completed` (fails on the code before the fix: INFEASIBLE).

## 7. Complete rescheduling from a snapshot

For a complete rescheduling at time $t$ ([05](05_rescheduling-frozen-part.md)) the model is built from the snapshot:

| Constraint | CP-SAT |
|---|---|
| C7 frozen operations | start and end are constants (realized or expected times of the snapshot); a fixed interval $[\hat S_o, E_o)$ on their machine enters `add_no_overlap`; no assignment variables, no C2 |
| C6 not before $t$ | lower bound of the start variable: $S_o \ge \max(r_{k(o)}, t)$ |
| C3 with frozen predecessors | $S_{o'} \ge E_o$ with the constant end of the frozen predecessor |

The horizon $H_t$ becomes $\max(r_{\max}, t, \max E_o) + \sum_{o \text{ free}} \max_m p_{o,m}$. The repaired plan is the hint.

`simulation.planners.cpsat.solve(..., snapshot)` and `cpsat_planner(time_limit, workers=1, seed, objective)` with the planner interface `(ci, snapshot, current_plan) -> plan`. One worker by default; with the same seed a run is reproducible only if it ends at OPTIMAL or at a `deterministic_time` limit, not at a wall-clock limit (tested 2026-12-17, `workers=1`, `seed=7`, calls from the same snapshot without hint: `toy-3x3`, `toy-dag-3x4` and mk04 OPTIMAL, identical; mk10 and mk06 stopped with FEASIBLE: `deterministic_time` 2 and 10 gave identical plans (mk10 247 and 226, mk06 62), a wall limit of 10 s gave different plans (mk10 335 / 332 / 328, mk06 75 / 70 / 70); a 2 s wall limit gave identical plans on mk10 (524), apparently stopped at the first solution; 8 workers with `deterministic_time` 10 gave different plans (mk10 218 / 217 / 218, mk06 61 three times but different plans), 8 workers with `interleave_search` and `deterministic_time` 10 identical ones (mk10 237, mk06 60)). Run time, measured locally 2026-12-18 (mk10 and mk06, `deterministic_time` 10, two calls each, machine at about 80 % load from other processes, so the wall times are inflated and only rough): 1 worker took 28 to 38 s of wall time per deterministic unit (277 to 377 s per call); 8 workers without `interleave_search` reported 31 to 70 deterministic units and took 385 to 3882 s per call, so the limit does not bound their total and their run time is hard to predict; 8 workers with `interleave_search` reported 12.4 units, took 142 to 305 s per call, the shortest of the three, and gave Cmax 60 on mk06 (1 worker 62) but 237 on mk10 (1 worker 226). Two instances and one limit are too few for a claim on solution quality, and no wall time on the cluster follows from them. `_new_solver` keeps `interleave_search` unset (user 2026-12-18: document only). Without a solution within the time limit the planner returns its start plan, the better of the current and the EDD + ECT plan from the snapshot (§7d, since 2026-12-20; before, the SPT + ECT plan with status FALLBACK), so it always returns a feasible plan (test `tests/test_cpsat_fallback.py`).

**Hand-checked optimum** (test `test_optimum_from_a_snapshot`): toy plan, snapshot at $t = 5$ with a1 finished [0, 3), a2 running on M3 and b1 overrunning on M1 (both expected to end at 6). b2 and b3 cannot start before 6; for b4 to end at 11, b3 must run on M4 in [6, 9) and b4 on M4 in [9, 11), but a3 (only M4, from 6) then ends at 13 or later; with b3 on M1, b4 ends at 12 at the earliest. CP-SAT returns 12 with status OPTIMAL.

**Change budget** (historical, **removed 2026-11-28**, protocol (139); not part of `solve` or `cpsat_planner` any more; the symbol $\kappa$ here is the old budget, unrelated to the weights $\kappa$ of (O9) and `PolicyConfig.kappa` in §7c) (tests then in `tests/test_rescheduling.py`): weak plan SPT + least load (makespan 15), b1 takes 6 instead of 4, repair at every time point, complete rescheduling with CP-SAT whenever the projected makespan changes ($\delta_C = 0$):

| $\kappa$ | realized makespan |
|---|---|
| repair only | 17 |
| 0 (only new times and sequences) | 16 |
| 1 | 15 |
| 2 or unbounded | 14 |

On the good toy plan (b1 takes 4 instead of 2) CP-SAT keeps all machines and realizes 13, the same as repair alone, whereas the rule-based rescheduling realizes 14 ([05](05_rescheduling-frozen-part.md) §5).

## 7a. Workers and operations without machine

Phase 4, Task 3 of `docs/superpowers/plans/2026-11-09-workers-phase4-repair-cpsat.md`; constraints of [04](04_workers.md) §3, symbols in [notation.md](notation.md).

| Constraint ([04](04_workers.md)) | CP-SAT |
|---|---|
| C1' operation without machine | no $x_{o,m}$, no machine interval; `add`$(C_o = S_o + p_o)$ |
| C11 one qualified worker per share | per share $\eta \in \mathcal{A}_o$ and $z \in W_o$ a literal $v_{\eta,z}$ and an optional interval $I_\eta$ with presence $v_{\eta,z}$: prefix `new_optional_fixed_size_interval_var`$(S_o, a^{\mathrm{pre}}_o)$, suffix $(C_o - a^{\mathrm{suf}}_o, a^{\mathrm{suf}}_o)$, whole `new_optional_interval_var`$(S_o, C_o - S_o, C_o)$ (the size as its own variable: interval terms must be affine); `add`$(\sum_{z} v_{\eta,z} = 1)$ |
| C12 one thing at a time | `add_no_overlap` over all intervals of worker $z$ |
| C11 p-batch or s-batch: one set of workers per run | the shares belong to the slot $j$, not to its members: intervals on $S^{\mathrm{slot}}_j$ and the slot end (its own variable): p-batch $S^{\mathrm{slot}}_j + \sum_m p_{o,m}\, g_{j,m}$ (the family has equal durations, so any member $o$), s-batch $C^{\mathrm{slot}}_j$ (§3); $\sum_z v_{\eta,z} = $ the slot's used literal; a member takes the workers of its slot |
| runs | setup and removal are whole shares of their own run operations; the gaps between them stay allowed (C9 as before) |
| C7 frozen shares | started shares: fixed intervals of their worker with the snapshot's times and share lengths (a p-batch or s-batch once) |
| C7$^o$ pending removal | the end of the running operation is the constant forced end (computed with `planners.repair.forced_removals`, as the checker computes it, not taken from it); only the qualified workers free of the frozen part then get a literal, exactly one of them; with more than one pending run (2026-11-11) only the worker `forced_removals` booked, since each forced time assumes the workers of the removals before it ([04](04_workers.md) C7$^o$; choosing the order is not modeled); a frozen p-batch blocks its machine until that end |

The solver parameter `workers` (number of threads) is unrelated to the factory's workers, which come from the instance. Output: `Assignment.workers` per share; machine `None` for operations without machine. Hints: start, end, machine and worker of the hint plan. With a calendar see §7b.

**Hand-checked optima** (tests `tests/test_cpsat_workers.py`): two machine-less operations of 10 and 20 minutes with a whole share each: makespan 30 with one worker, 20 with two (C12); toy-workers without calendar: 170, the chain print 60 → Gegenbetten 90 → packaging 20 (a lower bound, reached; Gegenbetten by A, the only qualified worker); carrier instance: 19 (the first mill run starts at 7 at the earliest, two runs of 6 each on M; reached with L1's oven $[2, 7)$ and L2's $[7, 12)$, L1's setup and L2's loading at 7 by the two workers). Each optimum passes the checker, replays unchanged (zero disturbance) and its realized makespan equals the CP-SAT value. From snapshots: the forced overstay of `tests/test_forced_overstay.py` (one worker, slow polishing: oven batch ends at 10) and the pending removal at $t = 8$ of `tests/test_repair_workers.py` (end 9 with W1 or W2, 11 if both are busy); sweeps: DES snapshots of disturbed rule runs on toy-workers, the carrier instance and the carrier instance with packaging (78 snapshots, 13 with a pending removal, all OPTIMAL and accepted), and targeted one-worker cases at every minute (12 plans with a forced overstay); `execute` with `cpsat_planner` on these instances (realized up to C2, at least one accepted rescheduling each). Solve times of the hand cases below 1 s; symmetry among identical workers (W1, W2) not broken (not needed at this size, to measure on larger instances).

## 7b. Calendar: shifts, overtime, breaks

Phase 4, Task 4 of the plan; constraints C13, C14, C6$^b$, C7$^b$, C14$^f$ of [04](04_workers.md) §3. Only workers are bound to the calendar; machines run at any time. All of the following enter the worker's `add_no_overlap` of C12, so no share has to be linked to a day.

| Constraint | CP-SAT |
|---|---|
| C13 night and weekend | per worker a fixed interval from the end of each working day's window ($h^{\mathrm{E}} + \overline{\mathrm{ot}}$) to the next working day's $h^{\mathrm{S}}$, and from $t$ to the first one |
| C13 overtime | per worker and working day $\nu$ a variable $\mathrm{ot}_{z,\nu} \in [\underline{\mathrm{ot}}_{z,\nu}, \overline{\mathrm{ot}}]$ and the interval $[\operatorname{start}(\nu) + h^{\mathrm{E}} + \mathrm{ot}_{z,\nu},\ \operatorname{start}(\nu) + h^{\mathrm{E}} + \overline{\mathrm{ot}})$ (start and size affine in $\mathrm{ot}$): every share of $z$ on $\nu$ ends by $h^{\mathrm{E}} + \mathrm{ot}_{z,\nu}$; minimal $\mathrm{ot}$ is the overtime of the plan. The lower bound $\underline{\mathrm{ot}}_{z,\nu}$ is the frozen work of $z$ after $h^{\mathrm{E}}$ that day; beyond $\overline{\mathrm{ot}}$ (an overrun) the interval is left out and the night interval starts after the frozen work |
| C14 breaks | per worker and working day of the horizon one break $\mathrm{br}_{z,\nu}$ of fixed length $p^{\mathrm{br}}$, always present (decision 2a of the phase 4 plan: a break on a day without shares is allowed), start in $[\max(h^{\mathrm{B}-}, t), h^{\mathrm{B}+}]$ |
| C7$^b$ taken breaks | fixed at $\widehat{\mathrm{br}}_{z,\nu}$, all of them in the output (also of earlier days) |
| C14$^f$ forced postponement | if no break fits in the window next to the frozen part ($\operatorname{free}^{\mathrm{br}}_z(\max(h^{\mathrm{B}-}, t)) > h^{\mathrm{B}+}$): the constant $\operatorname{free}^{\mathrm{br}}_z(\ldots)$ if a break is owed ($t \le h^{\mathrm{B}+}$, or a frozen share of $z$ started that day before $h^{\mathrm{B}+}$), else none |
| C7$^o$ near a break | a pending removal with several free workers whose interval lies near a break window keeps only the first of them, so that the frozen part of each worker (and with it C14$^f$) is known |

Every interval that would hit frozen work (an overrun past the window) starts after it. Horizon: the end of a serial plan from the next working morning after the fixed part on, every free operation on its slowest machine, its shares inside the window and outside 12:00–13:00; it is feasible, hence an upper bound (`simulation.objectives.serial_end`, `ValueError` if a share never fits). `CpSatResult.breaks` holds the breaks; `cpsat_planner` returns them in the `Plan` and, with workers and a calendar, returns its start plan without a solution (§7d; until 2026-12-20 the SPT + ECT plan from the snapshot, status FALLBACK, §6; until 2026-11-26 it raised `RuntimeError`: the planner interface has no current breaks to fall back on). The frozen operations carry the snapshot's share lengths where they differ from the planned ones (the checker reads them, as with the repair).

**Hand-checked optima** (tests `tests/test_cpsat_calendar.py`), machine-less operations with whole shares and the default calendar: two operations of 90 minutes from 10:30, one worker: $[150, 240)$, break 12:00, $[300, 390)$, makespan 390 (two workers: 240); a 240-minute operation from 15:00 ends at 19:00 (660) with 90 minutes of overtime; a 300-minute operation from 15:00 does not fit before 19:30 and runs Tuesday 08:00–13:00 with the break at 13:00 (1740; the latest start is allowed). Zero disturbance: the optima on toy-workers with its calendar and on the five sweep instances replay unchanged with their breaks, and `execute` with repair only records no repair (the repair keeps the plan's overtime per worker and day, [05](05_rescheduling-frozen-part.md) §3). From snapshots: the pending removal at 13:09 with the worker free from 12:50 gives the break at 13:10 (C14$^f$); DES snapshots of disturbed rule runs on the seven instances of `tests/test_repair_calendar.py` (152 plans, all OPTIMAL and accepted, 23 new shares in overtime, 2 forced overstays); targeted around noon (A's 120-minute packaging at factor 1.6, snapshots every minute 11:50–13:20: forced postponements planned and accepted); `execute` with `cpsat_planner` on the seven instances (realized up to C2 and C14 for breaks realized after 13:00). **Objective terms** (Task 5, [04](04_workers.md) (O4)–(O6)): `solve` passes `objectives.CalendarVars` to `Objective.cpsat`: the $\mathrm{ot}_{z,\nu}$ of the model's days (variables; a constant for a frozen overrun past $\overline{\mathrm{ot}}$), the overtime of earlier days (a constant from the frozen shares), and every break with its day (variables, forced and taken ones as constants). Level 1: $\mathrm{den}\cdot\sum T + \mathrm{num}\cdot(\sum \mathrm{ot} + \text{past})$; level 2: per break $\mathrm{br} - (\operatorname{start}(\nu) + h^{\mathrm{B}-})$ (a constant one with $\max(0, \cdot)$), per day with two or more breaks `add_max_equality` / `add_min_equality` (exact in both directions); level 3: $C^{\mathrm{act}}_{\max}$ (O6), exact in both directions: per regular shift window `add_min_equality` / `add_max_equality` for $\max(0, \min(C_{\max}, \text{end}) - \text{start})$; per gap $\iota$ and operation that can start before $\overline{\mathrm{gap}}_\iota$ (domain of $S_o$) a literal $[S_o < \overline{\mathrm{gap}}_\iota]$ (both directions) and the term $\min(C_o, \overline{\mathrm{gap}}_\iota)$ if it holds, else $\underline{\mathrm{gap}}_\iota$; the gap's part is the maximum of these minus $\underline{\mathrm{gap}}_\iota$ (operations times gaps literals). The levels are solved one after another ([06](06_due-dates.md) §4). **Deviation from (O4):** $\mathrm{ot}_{z,\nu}$ is only bounded from below by the shares (the overtime interval), not equal to the last end; on a solution that is only FEASIBLE the solver's value may exceed the evaluated one, at the optimum with $\theta_O > 0$ they are equal (with $\theta_O = 0$ the term has no weight), and the reported bound remains a lower bound of the true optimum (every schedule admits the exact $\mathrm{ot}$). Exact equality would need a day assignment per share; not needed for the optimum. Tests `tests/test_worker_objective.py`: the trade-off (A 240 minutes from Monday 15:00, then B 240, due Tuesday 12:00: with $\theta_O = 1/60$ one day late without overtime, with $1/120$ on time with 90 minutes of overtime; the threshold is $1/90$); level 1 scaled ($\theta_O = 1/120$: value 90); breaks before the makespan (a 100-minute operation from 10:30: break 12:00, operation 13:00–14:40, while the makespan alone gives 10:30–12:10 and the break at 12:10); break penalty and overtime by hand; on the trade-off instance the weighted value orders the 15 rule plans and the optimum exactly as the level tuples ($\theta_O \in \{1/60, 1/120, 0\}$); toy-workers with its calendar (170, on time) and plans from disturbed snapshots (all OPTIMAL, value = evaluated value, accepted).

## 7c. Short calls after a disturbance (2026-11-30)

**[rerun R1, R2]** The load 95 rows of `main2-*` with CP-SAT calls partly measure the fallback rule ([24](24_rerun-changes.md)).

User decision: a complete rescheduling that a disturbance triggered (triggers of [05](05_rescheduling-frozen-part.md)
§3, none of them an arrival; read from `Snapshot.triggers`) may take `ExperimentConfig.trigger_time_limit` seconds
of wall clock in total, for CP-SAT and the GA alike: 30 s in the schöne-Welt experiments (the user allowed 60 s
unless the runs got too long; under 95 % load every triggered call used its whole budget, protocol (143)). The start plan,
nesting and arrival calls keep `time_limit` per level and every level. The short call minimizes only

$$\operatorname{lex}(T,\ T^{\mathrm{pr}}),$$

the total tardiness $T$ of the real orders, then the promise tardiness $T^{\mathrm{pr}}$ (with the stability rule
only; both as in [06](06_due-dates.md) (O1) and [05](05_rescheduling-frozen-part.md) §4 (O8));
phantom tardiness, overtime and cutoff buffer are left out. CP-SAT splits the budget evenly over these levels
(`cpsat_planner(trigger_time_limit / levels, ...)`, its limit is per level). `PolicyConfig.triggered` chooses the
planner of these calls (`"cpsat"`, or `"ga"`: [14](14_genetic-algorithm.md) §3b); `planners/by_trigger.py` picks it
per call. With `PolicyConfig.kappa` (2026-12-01) the weighted last level $f^{\mathrm{w}}$ of
[06](06_due-dates.md) (O9) follows: $\operatorname{lex}(T,\ T^{\mathrm{pr}},\ f^{\mathrm{w}})$, and the budget is
split over these 2 or 3 levels. Assumption: the plan of a short call stays in force until the next trigger or arrival; the levels left
out are optimized again at the next nesting or arrival call.
With (O10) `objective = "flow"` the short call uses the full objective $\operatorname{lex}(\sum_k C_k,\ \sum \mathrm{ot})$ instead, and with (O11) `objective = "buffer_first"` or (O12) `objective = "tardiness_overtime"` its full objective ([06](06_due-dates.md), `experiment.py`: `short = objective if pc.objective is not None`).

**Equal wall clock per full call** (user 2026-12-02): with `ExperimentConfig.call_time_limit` the start plan and the
full (nesting, arrival) calls of CP-SAT get that many seconds in total, split evenly over the levels of the policy's
objective (`call_time_limit / levels` per level), as the short calls split `trigger_time_limit`. So objectives with
fewer levels (weighted (O9): 3, flow (O10): 2) get the same wall clock as the lexicographic one (4, with phantoms 5)
instead of fewer seconds. The main experiments use 60 s, and the GA gets the same 60 s per full call through
`time_limit` (user 2026-12-02, protocol (164)). It excludes a policy's `time_limit` (the per-policy equalization of
the sweep of the weights $\kappa$ of (O9), [06](06_due-dates.md)).

**Unused level time passes on** (user 2026-12-03, protocol (167)): with `solve(call_budget=True)` (and
`cpsat_planner(call_budget=True)`) `time_limit` is the wall clock of the whole call, not of one level. Level $i$ of
$n$ (counted from 0) gets the rest of the budget split evenly over the levels still to solve:
`max(0, time_limit - spent) / (n - i)`, with `spent` the wall time of the levels before it (their presolve-off
retries included). A level proven optimal early, such as a tardiness level at zero, leaves its time to the levels
below; without early proofs every level gets `time_limit / n` as before. The order of the levels and the bound
$f_i \le f_i^*$ are unchanged, so the result is the lexicographic optimum whenever every level is proven; only the
time per level differs. The hint completion keeps the even share `time_limit / n` and stays outside the budget
(user 2026-12-01). Engineering, no model change, so no new symbol in [notation](notation.md). Tests:
`test_call_budget_passes_unused_level_time_on` (fake wall times 1, 4, 2 s of 9 s: limits 3, 4, 4 s; without the
budget 9, 9, 9), `test_call_budget_keeps_the_lexicographic_optimum` (both toys, same levels). In `experiment.py` through
`ExperimentConfig.call_budget` (2026-12-03, needs `call_time_limit`; left out of the digest when false): the start plan
and the full calls get `call_time_limit`, the triggered CP-SAT calls `trigger_time_limit`, each as the budget of the
whole call; the main experiments set it. Tests `test_call_budget_passes_the_whole_call`,
`test_call_budget_needs_call_time_limit_and_keeps_old_hashes` (`tests/test_experiment_schoene_welt.py`).

## 7d. CP-SAT with EDD start (2026-12-20)

User decision (2026-12-20): CP-SAT continues from the better of the kept plan and the EDD plan; the name is "CP-SAT with
EDD start", because the result is no longer CP-SAT's alone. `cpsat_planner` builds two start plans per call:

1. the current plan (after a disturbance the repaired one) with its planned breaks. Operations it lacks (new orders,
   phantoms) are placed around it twice, by EDD + ECT and by the hint completion of §6 (`solve(complete_only=True)`,
   one level's share, outside the budget as before), and the better placement is taken. It counts only if the checker accepts it from the snapshot. At an arrival
   no repair runs ([05](05_rescheduling-frozen-part.md), `adapt_plan`), so it can contradict the snapshot: a running
   operation is late, or an operation planned before $t$ has not started (6 of 58 captured arrivals);
2. the EDD + ECT plan from the snapshot ([11](11_dispatching-rules.md)), always feasible.

The lexicographically smaller one under the call's objective is the start plan (a tie keeps the current plan). It is the
hint of `solve`, and it is returned unless CP-SAT finds a strictly smaller plan. So the planner always returns a plan, and
never a worse one than its start plan. This replaces the fallback to SPT + ECT of §6, §7 and §7b, also
under phantoms, where a FALLBACK no longer drops them ([33](33_order-release-interface.md)). The start
plan of a run (`experiment.run_one`, `solve` without a hint) is not affected by it.

**Report** (`planner.last`, in the plan history of every full and triggered call): `start` (`repaired` or `edd`), the values
per level of the objective `repaired_levels` (null if infeasible), `edd_levels`, `start_levels` and `levels` (the plan
returned), `improved` (CP-SAT strictly better than the start plan), `level_statuses` (CP-SAT's status per level) and
`status` (KEPT if no level found a solution; FALLBACK, with `solver_status`, if CP-SAT could not
even complete the start plan in its model, e.g. INFEASIBLE). `levels` was the solver's value per level solved before.

**Measured with probing off** (laptop, 8 threads, another measurement running at the same time, so the wall times are
rough): on the same 14 calls after a disturbance (30 s) and 6 arrival calls (60 s) every call improved its start plan, and
each plan is lexicographically at least as good as with probing; the gains after a disturbance are mostly in buffer
shortfall and total completion, at arrivals also in tardy days (13 to 9 in one call). Wall time per call 31 to 36 s at
30 s and 65 to 78 s at 60 s, the hint completion and the start plans included. Rows: `results/cpsat-keep-hint/check-noprobe.csv`.

**Measured before probing was turned off** (laptop, 8 threads; calls captured from rolling `main2-daily-load95` runs planned by SPT or by EDD): the EDD
plan is the start plan in 141 of 143 calls after a disturbance from 800 operations on. After a disturbance (14 calls, 30 s, 550 to 1651 operations) CP-SAT
improved the start plan in the three smallest; the 11 calls from 1001 operations on returned the EDD plan (KEPT). At load
95 arrivals (6 calls, 60 s) it improved 4, none in tardy days. Against the code before, on the 18 arrival calls of one
`main2-daily-undisturbed` run (seed 101, 60 s): tardy days fewer in 2, equal in 14, more in 2 (by one day), over all
levels better in 11, equal in 2, worse in 5. With the new orders placed by EDD alone tardy days were more in 3 (5 against
1), so CP-SAT's placement stays. Single calls; whole runs are not compared. With phantoms the EDD plan can push real
orders back: 18 of 57 calls of one run had more tardy days than EDD without phantoms, none fewer (from 800 operations on
1.7 days more on average, at a level of 75). Rows: `results/cpsat-keep-hint/`.

Implementation: `repaired_plan` in `planners/dispatching.py`, `planners/cpsat.py` `cpsat_planner`. Tests
(`tests/test_cpsat.py`): `test_the_planner_returns_the_better_start_plan_if_cpsat_finds_nothing`,
`test_an_infeasible_current_plan_starts_from_edd`, `test_a_current_plan_without_the_new_operation_is_completed_by_edd`;
with phantoms `test_a_kept_start_plan_plans_the_phantoms_too`, `test_cpsat_without_solution_returns_the_edd_plan`.

## 8. Assumptions and open points

- Warm start: for the makespan the horizon cap gives "not worse than the hint" (§3, §6, 2026-11-19); for the other objectives there is no guarantee (§6).
- Horizon: the serial bound $H_0$ (with a calendar `serial_end`, §7b); tighter only for the makespan with a hint (cap at the hint's end, §3). A tighter horizon for the other objectives is not built.
- Time limit and number of workers are fixed for the table above; the dependency on both, and the variance between runs, are not studied systematically.
- Objectives: makespan, total tardiness, number of tardy orders (§4), the worker objectives (§7b) and (O9)–(O11) (§7c); the objective of the Fidentis experiments is (O11) buffer first (user 2026-12-08, [06](06_due-dates.md) (O11)).
- **Open (uncertain):** `solve` repeats a capped solve with the full horizon for every status other than OPTIMAL, FEASIBLE, KEPT and STOPPED (cpsat.py `solve`), so also for UNKNOWN (time limit without a solution), not only for an infeasible hint. The wall clock can then double and exceed `call_budget`. Not verified whether this is intended.

## 9. Sources

- CP models of the FJSP with arbitrary precedence / release times: Kasapidis et al. (2021), (18)–(22), p. 4049; Lunardi et al. (2020), (33)–(40), p. 8; Naderi & Roshanaei (2022), (8)–(12), p. 5.
- Semi-active schedules contain an optimum for regular criteria: Dauzère-Pérès et al. (2024), p. 414.
- OR-Tools API and the alternative formulation with `only_enforce_if` linking: Google OR-Tools, example `flexible_job_shop_sat`; solution hints: Google OR-Tools, CP-SAT model documentation; see [references.md](references.md).
- Own: transfer to CP-SAT with a shared start variable, horizon, objective interface, warm start from the best dispatching rule.

## 10. Change log

| Date | Commit | Change |
|---|---|---|
| 2026-10-20 | 75065e4 | Static CP-SAT model of C1–C5 with makespan objective; brute-force verification on toys; Brandimarte results. |
| 2026-10-20 | 75065e4 | Warm start from the best dispatching schedule (`hint`); cold/warm result table; run-to-run variance documented. |
| 2026-10-30 | 17d05a8–28ac70f | Complete rescheduling from a snapshot: frozen operations as fixed intervals, C6 as lower bound, change budget as constraint, `cpsat_planner`; hand-checked optimum and budget table. |
| 2026-10-30 | 17d05a8–28ac70f | Tardiness objectives available (mapping in 06). |
| 2026-10-30 | 17d05a8–28ac70f | Lexicographic objectives (see 06). |
| 2026-11-02 | ee3b2b1–cd7ca2b | Runs: C8 (equal machine choices) and C9 (span interval). |
| 2026-11-03 | 31b7574–91ebc7c | Batches: slot formulation. |
| 2026-11-09 | ef6f798 | Symbols renamed (protocol 2026-11-09 (24)): slot start $S^B_j$ → $S^{\mathrm{slot}}_j$, slot machine choice $z_{j,m}$ → $g_{j,m}$ ($z$ is the worker index). |
| 2026-11-09 | `7274636`–`1580102` | Objective terms of the worker model (§7b, phase 4 task 5): `CalendarVars`, overtime and break levels; horizon asserted against $H$, spreads checked against $2^{53}$. |
| 2026-11-09 | `7274636`–`1580102` | Calendar (§7b, phase 4 task 4): night and weekend intervals, overtime variable per worker and day, one break per worker and working day, taken breaks fixed, C14$^f$, serial horizon; breaks in the result and the planner's `Plan`. |
| 2026-11-09 | `7274636`–`1580102` | Workers and machine-less operations (§7a, phase 4 task 3): share intervals with $v_{\eta,z}$, no overlap per worker, batch shares per slot, frozen shares and the forced removal from a snapshot; guard only for a calendar with workers. |
| 2026-11-10 | `1580102` | Level 3 as the activity clock (literals per operation and gap); lexicographic objectives level by level (`CpSatResult.levels`); `serial_end` shared with the horizon bound. |
| 2026-11-11 | `1580102` | C7$^o$ with several pending runs: removal worker fixed to the one `forced_removals` booked. Level-by-level solve: a later level that comes back INFEASIBLE is solved once more without presolve (OR-Tools 9.15.6755 presolve rejected the bound "level 1 ≤ 87" at exactly the level-1 optimum on a toy-workshop snapshot, feasible without presolve and with bound 88; fixture `tests/fixtures/workshop-presolve-*.json`). |
| 2026-11-12 | c72a018 | Change budget counts only operations of the reference plan: arrived operations (not in the reference) are free ([07](07_order-arrivals.md)). |
| 2026-11-18 | `6a204ee` | s-batch slots with variable length, one share set per slot, units capacity ([08](08_serial-batches.md) step 6); frozen s-batches once (step 4). |
| 2026-11-19 | `6a204ee` | Horizon capped at the hint's end for makespan (fallback to the full horizon); hint of the plan's s-batches into the slots. |
| 2026-11-24 | `c7c7b02` | Stop hook (engineering, no model change): `solve(stop=)` / `cpsat_planner(stop=)` take a `threading.Event`; set from another thread, OR-Tools' `stop_search` ends the running level and no further level starts (status `STOPPED`, empty schedule; the planner raises `Stopped`). For the MES bridge: a discarded proposal no longer waits for its time limit. |
| 2026-11-25 | `d5427f0` | Stop hook: `stop_search` repeated after a stop (it acts only during a solve, so a stop between two levels was lost); a stopped capped solve returns at once; protocol (117). |
| 2026-11-26 | `f46302a` | s-batch hint ranked from the front (was infeasible), hint completed by a fixed solve, breaks and overtime hinted (§6). |
| 2026-11-26 | `f46302a` | A lexicographic level without solution keeps the previous level's solution (FEASIBLE) instead of raising (§6). |
| 2026-11-26 | `f46302a` | Symmetry pairs $S_a \le S_b$ as an argument of `solve` and `cpsat_planner` (§6, phantoms). |
| 2026-11-26 | `f46302a` | Hint completion minimizes the first level; its status reported; no solution: the rule plan from the snapshot (FALLBACK) instead of an error (§6). |
| 2026-11-27 | `2c57ef2` | Symmetry pairs that the hint breaks are left out, so the hint completion is no longer INFEASIBLE with phantoms (§6). |
| 2026-11-28 | 5298a3a | Change budget removed from `solve` and `cpsat_planner` (user); the planner without a solution also reports `solver_status`. |
| 2026-11-30 | `55c41e2` | §7c: short calls after a disturbance (`trigger_time_limit`, tardiness levels only, `PolicyConfig.triggered`, `planners/by_trigger.py`). |
| 2026-12-01 | `55c41e2` | §7c: with `PolicyConfig.kappa` the short calls end with the weighted level (O9) of math/06; budget split by the number of levels. |
| 2026-12-01 | `af74219` | Bug fix: the hint for the next lexicographic level covers only the solved model's variables; a level without variables had added a constant variable whose hint value was read past the end of the response (random, protocol (154)). |
| 2026-12-01 | `8499870`, `5d9c908`, `ae56ab4`, `a936811` | Refactor without a model change: `solve` (390 lines) split into named builders, the level loop and the output (§5 code structure); the models and every `CpSatResult` on the 205 CP-SAT tests are unchanged (protocol (154)). |
| 2026-12-02 | `d4018be` | §7c: `ExperimentConfig.call_time_limit`, equal CP-SAT wall clock per full call over objectives with different level counts (user). |
| 2026-12-02 | `c43b283` | Text brought in line with the code (protocol (155), (156)): horizon cases (§2), p-batch families need equal shares and the rank rule for the s-batch hint (§3), levels solved one after another (§4), the makespan cap guarantees "not worse than the hint" (§6), FALLBACK instead of keeping the plan or raising (§7, §7b), the obsolete `NotImplementedError` (§7a). No model change. |
| 2026-12-03 | `b0eb5e8` | §7c: `call_budget`, unused level time passes on to the levels below (user). |
| 2026-12-03 | `7fb7f4d` | §7c: `ExperimentConfig.call_budget` wires the call budget into the experiments (full and triggered calls). |
| 2026-12-08 | f490ffe | Consistency pass (review/math-2026-12-07): scope of title and §1 (static and snapshot, C1–C15); `solve` parameters and result fields in §5; "12 dispatching combinations" now 15 (old table marked as computed with 12, before EDD); §7a heading, p-batch/s-batch wording and C11 row; $H_0$/$H_t$; `serial_end`; section references (05 §4 (O8), 08 §6/§6a, 01 §4); (O11) next to (O10) in §7c; FALLBACK only with workers and calendar; change budget marked removed; §8 stale open points replaced (budget, warm start guarantee, horizon); "job" → operation; commit hashes and date order in this log. |
| 2026-12-08 | f490ffe | (O11) buffer first fixed as the objective of the Fidentis experiments (user 2026-12-08); stale "objective open" passages replaced (protocol (176)). |
| 2026-12-09 | 54cb77e | §1: NP-hardness limited to makespan; §2: s-batch slots narrower than C15 (todo-thesis-review, 4.2.1, 4.2.5) |
| 2026-12-17 | (this commit) | FALLBACK (rule plan) on every instance, not only with workers and a calendar (§6, §7); `workers=1` reproducibility tested: identical at OPTIMAL and with `deterministic_time`, different plans with a wall-clock limit or with 8 workers without `interleave_search`, identical with `interleave_search` (mk06/mk10) (todo-thesis-review, own-claim review) |
| 2026-12-18 | (this commit) | §7: local run time per deterministic unit for 1 worker, 8 workers and 8 workers with `interleave_search` (mk06/mk10, loaded machine); `interleave_search` stays unset (user) |
| 2026-12-20 | b89bcf2 | CP-SAT with EDD start (§7d, user): hint and fallback are the better of the current and the EDD + ECT plan. A level without solution, the first included, keeps the solution before it and the next ones still run (§6); status KEPT, `level_statuses`. Cause measured: presolve outlasts the level's share. |
| 2026-12-21 | 77931c5 | §6: no presolve probing in the level solves (user); measured on captured calls (§7d). |
