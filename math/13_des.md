# 13 Discrete-event simulation (DES)

Files `1x` describe solution methods and the simulation; files `0x` describe model components.

## 1. Prose description

The DES represents the factory over time. It receives a **plan** from a planner (dispatching rules, CP-SAT, the GA of [14](14_genetic-algorithm.md)) and executes it event by event. It **decides nothing**: machine, order per machine and start times come from the plan. Planning and execution are strictly separated; the planner sees only a snapshot of the DES state, never the sampled disturbances (`CLAUDE.md`).

**Version 3 (current): execution of a plan under disturbances.** Realized processing times and start offsets come from a disturbance scenario ([22](22_scenarios.md)). The DES keeps the plan it has: when an operation runs longer, later operations wait (shifted to the right); when it runs shorter, nothing moves forward. Changing the plan (repair, complete rescheduling) is the task of the planning tool ([05](05_rescheduling-frozen-part.md)): between processing the events of a time point and starting operations it reads the snapshot and may hand the DES a new plan. Without a scenario (or with $\sigma = 0$ and no start offsets) the realized schedule equals the plan, with and without the planning tool (zero-disturbance test).

Version 1 (replay without disturbances, error on any deviation) is the special case without a scenario.

## 2. Sets, parameters, variables

New symbols, registered in [notation.md](notation.md):

- $\bar m(o)$, $\bar S_o$: machine and start of $o$ in the (current) plan
- $\Delta_o$: start offset of $o$ from the scenario ([22](22_scenarios.md))
- $\hat S_o$, $\hat C_o$: realized start and completion of $o$ in the simulation
- $\hat p_o$: realized processing time, $\hat p_o = \max(1, \operatorname{round}(p_{o,\bar m(o)}\, \varepsilon_o))$ with the disturbance factor $\varepsilon_o$ of the scenario ([22](22_scenarios.md)); without a scenario $\hat p_o = p_{o,\bar m(o)}$. $\operatorname{round}$ rounds halves up (`realized_duration`). Exceptions: $\varepsilon_o := 1$ for every operation of a p-batch step (`batch_capacity > 1`, fixed program; the start offset $\Delta_o$ still applies); for a machine-less operation only its prefix and suffix shares scale and the rest of $p_o$ stays fixed; the length of an s-batch is given in §3.
- $\operatorname{prev}(o)$: the operation planned directly before $o$ on $\bar m(o)$ (by planned start), if any

## 3. Events and execution semantics

**Carriers and runs** ([03](03_carriers.md)): carrier and run operations are ordinary operations of the compiled graph, so the event logic is unchanged. A run blocks its machine between its main operation and a waiting removal because the DES keeps the planned order per machine: the next operation on the machine is the removal, nothing else may start before it (test `test_late_removal_blocks_the_printer`).

**p-batches** ([03](03_carriers.md)): operations of a p-batch step planned on one machine with the same start start jointly once all are ready; the largest late offset among them delays the p-batch; their duration does not deviate (factor 1, fixed program; also for operations added by `grow`).

**s-batches** ([08](08_serial-batches.md), 2026-11-18): the operations with one batch id in the plan start jointly the same way (all ready, largest late offset, one share for the worker, carried by the first member) and all end together (batch availability) after the realized length $\operatorname{round}(p^{\mathrm{su}}_s\,\varepsilon_{o_1}) + \sum_{o \in \mathcal{O}^{\mathrm{sb}}_j} \operatorname{round}((p_{o,m} - p^{\mathrm{su}}_s)\,\varepsilon_o)$, $o_1$ the member with the smallest index ([22](22_scenarios.md)); a batch of one member lasts $\operatorname{round}(p_{o,m}\,\varepsilon_o)$ as before. The planned length of the batch counts for the expected end (OVERDUE, snapshot) and for the shift fit of its share, so a batch that no longer fits the shift waits for the next shift even if one member would fit. The batch id travels with the plan (`current_plan()`, `realized()`, the snapshot's `FrozenOperation.batch`), so a started batch stays one batch in every new plan.

**Order arrivals** ([07](07_order-arrivals.md), 2026-11-12): only operations with an assignment in the current plan, $\mathcal{O}^{\mathrm{pl}}$, take part in the execution; the others (orders the planning tool has not placed yet) are inert: no PLANNED_START, not in the order per machine or per worker, not in batches, not in `current_plan()` / `realized()`, and the snapshot skips them as not started. An ARRIVAL event at $A_k > 0$ only marks a time point for the planning tool, like WAKE. A plan update that places an operation for the first time gives it its PLANNED_START. The plan is checked against the instance the tool knows at $t$ (`visible`, default: the whole instance), so before its arrival no plan may hold an order (C0). A plan of the full instance (all arrivals known, hindsight) runs as before: $\bar S_o \ge r_{k(o)} \ge A_{k(o)}$.

**Plan validation.** Before the run, the plan is checked with the feasibility checker (all constraints C0–C15, [01](01_basic-fjsp.md) §5; with a snapshot to start from, `validate_from`, also C6 and C7). An infeasible plan raises `PlanNotExecutable` with all violations. Without this check, waiting would silently repair a broken plan (e.g. two overlapping operations would simply run one after the other).

**Execution rule.** Every operation $o$ runs on $\bar m(o)$, in the planned order per machine (no overtaking). It is **released** to the shop floor at $\bar S_o + \min(\Delta_o, 0)$, with the start offset $\Delta_o$ from the scenario ([22](22_scenarios.md)); if the planning tool updates the plan, $\bar S_o$ may still change until then, and the release time moves with it. A released operation is **ready** as soon as its predecessors are finished, its machine is idle, it is next in the planned order of its machine, and $t \ge r_{k(o)}$ (an early start must not precede the release of the order). Let $R_o$ be the first time at which $o$ is released and ready. Then

- $\Delta_o \le 0$ (on time or early): $o$ starts at $R_o$;
- $\Delta_o > 0$ (late): $o$ starts at $R_o + \Delta_o$. The worker comes $\Delta_o$ minutes late relative to the moment the operation could actually start, not relative to the planned start; meanwhile the machine stays reserved for $o$ (no overtaking). The start time is fixed once at $R_o$, so later plan updates cannot count the delay twice.

Without repair and with fixed $\bar S_o$:

$$R_o = \max\Big(\bar S_o + \min(\Delta_o, 0),\ \max_{o' \in \operatorname{pred}(o)} \hat C_{o'},\ \hat C_{\operatorname{prev}(o)},\ r_{k(o)}\Big), \qquad \hat S_o = R_o + \max(\Delta_o, 0), \qquad \hat C_o = \hat S_o + \hat p_o$$

The formula holds for machine operations without workers, calendar and batches. Otherwise $R_o$ is the first time at which all of this also holds: the members of its p-batch or s-batch are ready, and the workers of its non-suffix shares are free, next in their order and inside their shift window (see Workers and Work calendar below); the late offset is counted from that time (`late_start_at`).

**Why relative to readiness (decision 2026-10-30).** With the earlier rule (late release fixed at $\bar S_o + \Delta_o$), a late worker was absorbed whenever the operation had to wait anyway, and with repair, which moves $\bar S_o$ behind delayed predecessors, the offset was added on top of the predecessor delay: on mk01 ($q = 0.5$, $\Delta^{\pm}_{\max} = 5$) repair alone realized a makespan of 65 against 45 without repair. Relative to readiness, the delay of the worker acts the same with and without repair (on the same mk01 runs both modes now realize equal makespans), and it is not hidden by waiting time.

This keep-the-plan-and-shift-right reaction is the baseline that repair and rescheduling have to beat ([05](05_rescheduling-frozen-part.md)). With $\Delta_o = 0$ no operation starts before its planned start.

**Events** are kept in a priority queue (binary heap) ordered by $(t,\ \text{type},\ \text{insertion counter})$:

| Type | Priority at equal $t$ | Effect |
|---|---|---|
| COMPLETE | 0 | $\hat C_o = t$; machine $\bar m(o)$ becomes idle; the next operation of the planned order on that machine may start |
| SHARE_END | 1 | a worker share ends: the worker is free (§3 Workers) |
| SUFFIX_DUE | 2 | the machine part of an operation with a suffix (oven removal) ends: its removal can start as soon as its worker is free and next (§3 Workers) |
| LATE_START | 3 | $R_o + \Delta_o$ reached for a late operation: marks the time point at which the start step starts it |
| PLANNED_START | 4 | $\bar S_o + \min(\Delta_o, 0)$ reached: $o$ is released; a PLANNED_START event moved by a plan update is stale and skipped (named DUE before 2026-10-30; renamed to avoid confusion with due dates, [06](06_due-dates.md)) |
| OVERDUE | 5 | expected end of a running $o$ reached ($\hat S_o + p_{o,\bar m(o)}$ with the planned duration, then every minute): if $o$ is still running, the next OVERDUE is scheduled at $t + 1$; if it has completed, the event is stale |
| WAKE | 6 | time point requested by the planning tool (`wake_at(t)`, e.g. periodic rescheduling, [05](05_rescheduling-frozen-part.md) §3) or by the DES itself (waiting worker, break, order release); no effect in the factory |
| ARRIVAL | 7 | an order arrives ([07](07_order-arrivals.md)): a time point for the planning tool; no effect in the factory |

**OVERDUE.** The planning tool only acts at time points with an event. Without OVERDUE, an operation running past its planned end would only be noticed at the next unrelated event (in the worst case at its own completion), while the snapshot assumes it ends at $t + 1$. The OVERDUE event creates a time point exactly when that assumption fails: first at the planned end, then every minute, matching the expected end $\max(\hat S_o + p_{o,\bar m(o)}, t + 1)$ of the snapshot (§6). It changes nothing in the factory and carries no scenario information: it is scheduled from the planned duration, and that an operation is still running at $t$ is observable on the shop floor (an MES reports it). A better estimate of the remaining time (e.g. conditional on the distribution of the factor) would change the snapshot's expected end and the OVERDUE times together; not implemented.

Per time point $t$ the DES

1. processes **all** events at $t$,
2. gives the planning tool the chance to send a new plan (`update_plan`): it is checked against the frozen part (all constraints C0–C15, with C6 and C7 against the snapshot) and the PLANNED_START events of operations not yet released are moved,
3. makes the start step, repeated at $t$ until a pass starts nothing (a start can enable a swap, §8): every released operation that is ready starts at $t$ (a late one: schedules LATE_START at $t + \Delta_o$ the first time it is ready, and starts when that time is reached); a COMPLETE event is scheduled at $t + \hat p_o$.

4. **every start is an event** (2026-11-11, user): if the start step started anything (an operation, a removal, a
   break; a takeover by the swap rule happens at such a start), the planning tool is called again at $t$, now with
   these starts in the snapshot, and a new plan may release further operations at $t$, which start in another start
   step. Each operation starts once, so the loop ends. An early, on-time or late start, a swapped worker and a
   started removal thus reach the planning tool at once, independent of the plan; finishes already did (COMPLETE,
   SHARE_END). Before, the tool saw a start only at the next event time. `Simulation.start_operations()` returns the
   number of starts; `control.rescheduling.execute` loops. Test `test_an_early_start_reaches_the_planning_tool_at_once`
   (Y planned at 5 starts at 2: REPAIR at 2, before at 10). Cost: one more repair per time point with a start (full
   test suite 283 s → 288 s, measured before the suite ran in parallel with pytest-xdist, `310a204`).

Without workers, a start cannot enable another start at the same $t$ under the same plan (it occupies a machine and completes at $t + \hat p_o > t$), so one pass would suffice. With workers it can: a start makes the planned worker of another due share busy, which enables the swap rule for that share at the same $t$ (§8); hence the start step is repeated (`start_operations` loops `_start_pass` until it starts nothing). Processing all events of a time point before repair and start step makes the result independent of the order in the heap among equal times: a machine finishing at $t$ is always free for an operation released at $t$ (touching intervals $[S, C)$, as in C5), and the repair sees a consistent state.

**Workers** ([04](04_workers.md), phase 2 task 1). Every share $\eta$ is served by its planned worker, in the planned order per worker (sorted by the planned start of the share; no overtaking, as for machines). An operation starts only when, in addition, the workers of its whole share and its prefix are free and this share is next in their order; the worker is busy for the realized share length (event SHARE_END). An operation with a suffix (oven removal) raises SUFFIX_DUE when its machine part ends ($t + \hat p_o - \hat a^{\mathrm{suf}}_o$); the removal starts as soon as its worker is free and next, and the operation (all members of its batch) completes $\hat a^{\mathrm{suf}}_o$ later. Waiting minutes are logged as OVERSTAY (soft suffix, user 2026-11-05); the machine stays blocked meanwhile. The shares of a p-batch or an s-batch count once (its first operation carries them). Operations without machine wait only for predecessors, release and workers. Event priorities at equal time: COMPLETE, SHARE_END, SUFFIX_DUE, LATE_START, PLANNED_START, OVERDUE, WAKE, so a worker free at $t$ can start a share at $t$.

**Work calendar** (phase 2 task 2; user rules and own defaults, 2026-11-05). With a calendar, a worker starts a share only (i) on a working day at or after $h^{\mathrm{S}}$, (ii) not during or while due for a break, and (iii) if the *planned* share length fits before $h^{\mathrm{E}} + \overline{\mathrm{ot}}$ (planned, not realized: no leakage); otherwise a WAKE event is pushed for the next possible time (next shift start, end of the break), so Friday 19:20 waits until Monday 08:00. A share that then runs past $h^{\mathrm{E}} + \overline{\mathrm{ot}}$ is finished, not preempted (overrun, visible as C13 on the realized schedule). Planned breaks are taken at their planned start; a worker busy then takes it right after the current share (individual postponement, possibly beyond the window: visible as C14). The DES invents no break for a day without a planned one (the planning tool plans breaks; a missing break on such a day shows as C14). Realized breaks are returned with the result (`SimResult.breaks`), and realized share lengths with each assignment (`Assignment.share_lengths`), so that the checker evaluates the realized worker times. Overtime is read off the realized schedule (metrics, task 4).

**Swap rule** (phase 2 task 3; user 2026-11-05, tie-break own). When a share is due (the operation could start, or its machine part has ended) and its planned worker is busy (on a share or a break), a worker $z' \in W_o$ takes it if $z'$ is free now, may work now (shift window, no break due) and its next planned share starts no earlier than $t + a_\eta$ ($a_\eta$ the planned share length; planned values only, no leakage). Among several, the one with the most room before its next planned share, then the lowest index. The share moves from the planned worker's order to the front of $z'$'s remaining order, all members of a batch get $z'$, and the DES writes $z'$ into its current plan (`current_plan()`), so a later repair sees the real state. Without disturbances no worker is busy at a due share (the plan is feasible), so the rule never fires and the zero-disturbance test holds. It also applies to the oven removal and can thereby avoid an overstay. Logged as SWAP (share kind, planned and actual worker).

The log contains one START record (actual start) and one COMPLETE record per operation, and an OVERSTAY record (minutes) per delayed removal; PLANNED_START, LATE_START and OVERDUE events are internal. Decisions of the planning tool (REPAIR, REPLAN) are recorded by the planning tool ([05](05_rescheduling-frozen-part.md)).

## 4. State

`SimState` holds the state that changes during the run, as plain containers; the table lists its core fields. The whole `Simulation` object is copyable mid-run (test `test_simulation_state_can_be_copied_mid_run`, for later use, e.g. MCTS):

| Field | Meaning |
|---|---|
| `t` | simulation clock |
| `events`, `seq` | event heap and insertion counter |
| `planned_start[o]`, `planned_end[o]` | current plan $\bar S_o$, $\bar C_o$ (changed by plan updates) |
| `planned_start_at[o]` | time of the valid PLANNED_START event of $o$, none once processed |
| `running[m]` | operation running on machine $m$, or none |
| `next_pos[m]` | position of the next operation in the planned order of machine $m$ |
| `released` | operations released to the shop floor but not started |
| `start[o]`, `end[o]` | $\hat S_o$, $\hat C_o$ once known |

Further `SimState` fields: `machine` and `order_on` (current plan: machine per operation and planned order per machine, replaced by plan updates, §7), `late_start_at`, `batch`, `batch_id`, the worker fields (`worker`, `worker_order`, `worker_next`, `worker_on`, `share_done`, `started_batch`, `followers`, `suffix_due`, `suffix_start`, `break_until`, `pending_breaks`, `break_start`, `wakes`; [04](04_workers.md), [08](08_serial-batches.md)). The scenario's factors and start offsets are fixed per operation (`Simulation.factor`, `offset`; `grow` keeps those of old operations); the realized durations and share lengths on the current machines (`Simulation.duration`, `share_len`) are derived from them and recomputed at every plan update. They and a few caches (`open_preds`, `planned`, `_finished`) live in `Simulation`, outside `SimState`.

**Growing instance** (2026-11-18, release during the run, [33](33_order-release-interface.md) step B2): when nesting binds new orders during the run, their carriers and runs exist only from then on. `Simulation.grow(ci', scenario', visible')` continues on the larger instance: every per-operation entry of the state (plan, machine, workers, realized start and end, durations and share lengths, disturbances, released, running, started batches, pending removals, the event heap) moves from its old index to the new index of the same key (owner, operation), since compilation lists order operations first and new orders shift every carrier and run index; the per-machine and per-worker orders, batches and positions are derived again from the current plan. Machines and workers must stay the same; no operation may disappear. The new operations are unplanned and inert until a plan holds them ($\mathcal{O}^{\mathrm{pl}}$); their disturbances come from the keyed scenario of the new instance ([22](22_scenarios.md) §3), the old operations keep theirs. The time of the growth must be a time point of the run (the nesting time, a wake). Equivalence (test): a run on the instance known before $t$ grown at $t$ equals, in realized schedule, log, breaks and snapshot, the run on the full instance that sees the package arrive at $t$.

## 5. Implementation in code

`simulation.sim.des.Simulation(ci, plan, scenario, breaks=(), visible=None, overdue=True, validate_from=None)` with `process_events()`, `start_operations()`, `snapshot()`, `current_plan()`, `update_plan(plan, breaks=None)`, `realized()`; `replay(ci, plan, scenario=None, breaks=()) -> SimResult(schedule, log, breaks)` and `run(ci, plan, scenario, until)` execute without a planning tool; `log` is a list of records `{t, type, order_id, op_id, machine}`, written as JSON Lines with `simulation.io.json_loader.write_jsonl`.

Hand-computed example (test `test_longer_operation_shifts_its_successors_and_keeps_the_machine_order`): the hand-checked plan of `toy-dag-3x4` (makespan 11), with factor 2 on b1 (all other factors 1):

| Op | Plan | Realized | Why |
|---|---|---|---|
| b1 | M1 [3, 5) | M1 [3, 7) | $\hat p = 2 \cdot 2 = 4$ |
| b2 | M2 [5, 8) | M2 [7, 10) | waits for predecessor b1 |
| b3 | M1 [5, 9) | M1 [7, 11) | waits for b1 (predecessor and machine) |
| b4 | M4 [9, 11) | M4 [11, 13) | waits for b3 |
| c2 | M2 [8, 10) | M2 [10, 12) | could start at 8 (M2 idle, c1 done), but b2 is planned before it on M2 |
| others | | unchanged | |

Realized makespan 13. With factor 0.5 on a1 instead ($\hat p = \operatorname{round}(1.5) = 2$), a1 ends at 2, but b1 still starts at its planned 3 on M1.

Tests (`tests/test_des.py`):

- Zero-disturbance: for every instance (2 toys, mk01–mk10), the best dispatching plan and a CP-SAT plan replay exactly and keep their makespan; a scenario with $\sigma = 0$ gives the same result as no scenario.
- The hand-computed example above and the faster-operation case.
- With random scenarios ($\sigma = 0.3$, 5 seeds, all instances): the realized schedule satisfies C1, C3, C4, C5 (C2 differs by design: $\hat p_o \ne p_{o,m}$), every operation stays on its planned machine, starts no earlier than planned, and the order per machine is the planned one.
- One negative test per plan violation (C1 missing/duplicate/ineligible, C2 wrong duration, C3, C4, C5): rejected before the run.
- COMPLETE before START at equal time; event log: one START and one COMPLETE per operation, in time order; JSON Lines roundtrip.

Zero-disturbance result (version 1, `notebooks/03_des_and_disturbances.ipynb`, one run; CP-SAT with warm start and 5 s): makespan of the plan / of the executed plan.

| | toy-3x3 | toy-dag | mk01 | mk02 | mk03 | mk04 | mk05 | mk06 | mk07 | mk08 | mk09 | mk10 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| best rule | 11 / 11 | 12 / 12 | 42 / 42 | 30 / 30 | 204 / 204 | 70 / 70 | 183 / 183 | 73 / 73 | 150 / 150 | 523 / 523 | 311 / 311 | 227 / 227 |
| CP-SAT | 10 / 10 | 11 / 11 | 40 / 40 | 27 / 27 | 204 / 204 | 60 / 60 | 177 / 177 | 64 / 64 | 144 / 144 | 523 / 523 | 307 / 307 | 222 / 222 |

First robustness observation (`notebooks/03_des_and_disturbances.ipynb`, one run, 30 scenario seeds per row, same seeds for both plans; CP-SAT with warm start and 5 s): planned makespan / mean realized makespan [min, max].

| | $\sigma$ | best rule | CP-SAT |
|---|---|---|---|
| toy-dag-3x4 | 0.1 | 12 / 12.4 [11, 14] | 11 / 11.2 [11, 13] |
| toy-dag-3x4 | 0.3 | 12 / 13.7 [11, 18] | 11 / 12.6 [10, 16] |
| mk01 | 0.1 | 42 / 43.5 [42, 46] | 40 / 41.9 [40, 44] |
| mk01 | 0.3 | 42 / 46.2 [42, 52] | 40 / 46.0 [40, 56] |
| mk06 | 0.1 | 73 / 75.7 [74, 78] | 63 / 66.5 [64, 68] |
| mk06 | 0.3 | 73 / 84.0 [77, 93] | 63 / 76.2 [70, 88] |

- The realized makespan is on average **above** the planned one although $E[\varepsilon_o] = 1$: delays propagate through precedence and machine order, while speed-ups are not passed on (no operation starts before its planned start), and the makespan is a maximum over paths. A realized makespan below the plan is possible only through a shorter last operation (toy, $\sigma = 0.3$: min 10).
- On mk01 with $\sigma = 0.3$ the advantage of the CP-SAT plan almost disappears (46.0 vs. 46.2) and its worst case is larger (56 vs. 52): a tight optimal plan has little slack. On mk06 the CP-SAT plan keeps a clear advantage. One run per row and no statistical test; this motivates replanning and robustness as thesis topics, it does not establish them.

## 6. Snapshot and frozen part

**Pausing.** `run(ci, plan, scenario, until=t)` executes the plan up to and including time point $t$ (all events at $t$ and the start step at $t$) and returns the state with clock $t$. `replay` is `run` to the end.

**Snapshot** at time $t$ (`simulation.sim.snapshot.snapshot(ci, plan, state)`): what a planner may see when it replans. Every operation is in exactly one of three groups:

| Group | Condition | In the snapshot |
|---|---|---|
| finished | $\hat C_o \le t$ | fixed: machine, $\hat S_o$, $\hat C_o$ (realized: they lie in the past) |
| running | $\hat S_o \le t < \hat C_o$ | **frozen**: machine and $\hat S_o$ fixed, expected completion $\tilde C_o$ |
| free | not started | absent: everything about it may be replanned |

**Workers in the snapshot** (phase 2 task 4). `FrozenOperation.machine` is `None` for operations without machine; their expected completion uses the fixed duration $p_o$. `FrozenOperation.workers` holds the actual worker of every started share and `None` for a share not started yet: the removal of a running oven (suffix) may still be given to another worker, by the swap rule or by rescheduling. After a swap the snapshot shows the actual worker. C7 keeps the workers of the started shares ([04](04_workers.md)). A running operation whose suffix has not started
is expected to end at $\max(\hat S_o + p_{o,\bar m(o)},\ t + a^{\mathrm{suf}}_o)$ instead of $t + 1$: its removal
cannot start before $t$ (the OVERDUE events stay on the $t + 1$ rhythm). One whose removal started late, at
$\hat S^{\mathrm{suf}}_o$ (after the machine part, because its worker was busy), is expected to end at
$\max(\hat S_o + p_{o,\bar m(o)},\ \hat S^{\mathrm{suf}}_o + a^{\mathrm{suf}}_o,\ t + 1)$, the planned removal
length from its start (2026-11-11; `SimState.suffix_start`). Before, the snapshot kept $\hat S_o + p_{o,\bar m(o)}$,
so the started removal seemed to lie before its real start, overlapping its worker's previous share; the repair
then returned a plan with a C12 overlap (toy-workshop, CP-SAT start plan, seed 4, $t = 381$; test
`test_snapshot_expects_a_late_started_removal_to_its_own_end`). A new plan may give that suffix another
worker and, if forced, a later end (C7$^o$); `update_plan` then takes the new worker for the share not started
(before 2026-11-09 the plan's worker was ignored for running operations). `FrozenOperation.share_lengths` (2026-11-09): per share the realized length if done (observed), at least until $t + 1$ for a running prefix, the planned length otherwise (no leakage). `Snapshot.breaks` holds the breaks started by
$t$ with their realized starts $\widehat{\mathrm{br}}_{z,\nu}$ (a postponed break with its actual start); breaks planned but not yet
started are not in the snapshot, the planner decides them anew (C6$^b$, C7$^b$, C14$^f$ in [04](04_workers.md)).

Finished and running operations together form the **frozen part** of the factory (started runs and their loads are ordinary operations, §3). The expected completion of a running operation uses the planned processing time, never the scenario:

$$\tilde C_o = \max\big(\hat S_o + p_{o,\bar m(o)},\ t + 1\big)$$

The second term covers an operation that has overrun its planned end: it is still running at $t$, so it cannot end before $t + 1$. The planner can see that the operation is running, so this is no leak. Operations that are due but waiting (e.g. for a delayed predecessor) are free.

**No information leakage.** The snapshot depends only on the past: finished operations (observed) and the starts and machines of running operations. A test changes the future processing-time factors of a scenario (those of running operations upwards, those of not yet started operations arbitrarily) and checks that the snapshot stays identical (mk01, 3 seeds, 4 time points). It varies only factors: start offsets, workers, calendar, s-batches and swaps are not varied, and only the snapshot content is compared, not the set of time points at which the planning tool is called.

Hand-computed example (toy plan of section 5, factor 2 on b1, $t = 5$): a1 finished M1 [0, 3); a2 running on M3 since 3, $\tilde C = 3 + 3 = 6$; b1 running on M1 since 3, planned end 5 has passed, so $\tilde C = \max(5, 6) = 6$ (realized end 7, invisible); b2 is due at 5 but waits for b1, so it is free. With factor 3 on b1 (realized end 9) the snapshot is identical.

Snapshots are Pydantic models (`Snapshot`, `FrozenOperation`) and can be stored as JSON. `Snapshot.planned_breaks` and `Snapshot.triggers` are set by the planning tool (information only), and `with_frozen_horizon` additionally freezes planned operations that have not started and start before a horizon, as if they ran; this is a rescheduling rule, see [05](05_rescheduling-frozen-part.md) §6, not a state of the DES, so the three groups above describe the DES state only.

## 7. Replanning and outlook

- **Breaks in a plan update (2026-11-09):** `update_plan(plan, breaks=None)` checks plan and breaks against the snapshot (all constraints C0–C15, with C6 and C7 against the snapshot, including C6$^b$, C7$^b$, C14$^f$); `None` keeps the current breaks (`current_breaks()`: taken ones with their realized start, pending ones with their planned start), otherwise the taken breaks stay and the pending ones are replaced (new wake-ups at their starts). `realized_breaks()` keeps working on the merged list.
- **Plan update (implemented):** the DES offers `snapshot()`, `current_plan()` and `update_plan(plan)` to the planning tool ([05](05_rescheduling-frozen-part.md)). An updated plan must satisfy the constraints of the feasibility checker (C0–C15, with C6 and C7 against the snapshot); then machines and planned times of the operations not started are replaced, the realized durations of reassigned operations are recomputed from their factor and the new machine, the planned order per machine is rebuilt (finished operations first, then the running one, then the new plan), and the PLANNED_START events of operations not yet released are moved. Machine and order per machine are therefore part of `SimState`. The DES itself never calls a planner.
- **Further disturbances:** order arrivals are implemented (ARRIVAL, §3 and [07](07_order-arrivals.md)); machine breakdowns are not implemented (no breakdown event in `src/`).
- Online dispatching (no plan, a rule decides at every event) is "replan at every event with a rule planner" (`dispatch_planner`, [11](11_dispatching-rules.md)) and needs no rule logic inside the DES.

## 8. Assumptions and open points

- Right-shift without overtaking: a machine may stay idle although a later planned operation could run; resolving this is the planner's task (replanning).
- A shorter operation does not pull successors forward (planned start is binding).
- Rounding of realized durations to integers ([22](22_scenarios.md)).
- **Order release as a time point (fixed 2026-11-22):** an operation released to the floor early ($\Delta_o < 0$)
  before its order's release $r_{k(o)}$ waited for the next unrelated event instead of starting at $r_{k(o)}$ as in
  $R_o$ (§3); toy-dag, spt plan, $\Delta_{b1} = -4$: b1 started at 3 (end of a1), now at 2. A WAKE at $r_{k(o)}$ is
  pushed when the operation is released before it (`_on_planned_start`); regression test
  `test_early_release_waits_for_the_order_release_not_for_the_next_event` (fails without the fix). Disturbed runs
  with early offsets before an order release change; earlier numbers with $q < 1$ are slightly off.
- **Repeated start step (fixed 2026-11-22, user):** the start step assumed "a start cannot enable another one",
  but with workers it can: a start makes the planned worker of another due share busy, which enables the swap rule
  for that share at the same $t$, after it was already checked in that pass. It then swapped at the next time
  point, whichever event that was (dental workers, spt plan, seed 2: design of O37 swapped to C at 613 because an
  OVERDUE event of another operation fell at 613; without that event at 625 to B). Now the start step repeats at
  $t$ until a pass starts nothing (`start_operations` over `_start_pass`); O37's design starts at 612 with C (test
  `test_a_start_enables_a_swap_in_the_same_minute`, fails with a single pass). Effect on dental workers (spt plan,
  $\sigma = 0.45$, offsets, 10 seeds, scratch run): makespan unchanged on every seed, 0 to 10 of 287 operations start
  up to 11 min earlier in 4 seeds, 3 operations get another worker; zero disturbance identical.
- **Replay without OVERDUE (2026-11-22):** `replay` builds the simulation with `overdue=False`, since OVERDUE only
  gives a planning tool time points; with the repeated start step and the WAKE at the order release the result is
  equal to the full run (test `tests/test_replay_overdue.py`: schedule, breaks and log on five small instances, two
  plans, four seeds with offsets). `execute` keeps them.

## 9. Sources

- Execution semantics, event types, state: own design following the architecture in `CLAUDE.md`.
- Right-shift as reaction to disturbances: **[source needed]**.

## 10. Change log

| Date | Commit | Change |
|---|---|---|
| 2026-10-21 | `6300e52` | Version 1: event loop with replay of a plan, start check, event log; zero-disturbance tests. |
| 2026-10-21 | `bf25ab4` | Zero-disturbance makespan check extended to all instances (rule and CP-SAT plans); result table. |
| 2026-10-22 | 2b20b69 | Version 2: disturbance scenarios, right-shift execution keeping machine and planned order, DUE events and start step per time point, plan validated with the feasibility checker before the run. |
| 2026-10-23 | d7ca0e5 | Pausable run (`until`), snapshot with frozen part (finished and running operations), expected completion of running operations, leakage test. |
| 2026-10-29 | 17d05a8–28ac70f | Start offsets (early/late release, late offset fixed once), RELEASE events, repair step between event processing and start step, state with current plan; release time checked at start. |
| 2026-10-29 | 17d05a8–28ac70f | Replanning: snapshot before the start step, plan swap (machines, order per machine, durations of reassigned operations, DUE events); machine and order moved into the state. |
| 2026-10-30 | 17d05a8–28ac70f | DES as `Simulation` object (process_events, start_operations, snapshot, current_plan, update_plan); repair and rescheduling moved to the planning tool (math/05). |
| 2026-10-30 | 17d05a8–28ac70f | Late start offset counted from actual readiness $R_o$ (released and ready), not from the planned start; RELEASE event replaced by LATE_START. Reason: with repair the old rule added the offset to predecessor delays (mk01: 65 vs 45). |
| 2026-10-30 | 17d05a8–28ac70f | OVERDUE event at the expected end of a running operation (planned end, then every minute). |
| 2026-10-30 | 17d05a8–28ac70f | Event DUE renamed to PLANNED_START (`due_at` to `planned_start_at`), no change in behavior. |
| 2026-10-30 | 17d05a8–28ac70f | WAKE event for time points requested by the planning tool; `has_unstarted`. |
| 2026-11-02 | ee3b2b1–cd7ca2b | Carriers and runs run unchanged; blocking of a run through the planned order per machine. |
| 2026-11-03 | 31b7574–91ebc7c | Batches: joint start, fixed duration. |
| 2026-11-05 | e5348b0–78e228d | Work calendar (phase 2, task 2): shift window with wake-ups, planned breaks taken or postponed, realized breaks and share lengths in the result; tests `tests/test_des_calendar.py`. |
| 2026-11-05 | e5348b0–78e228d | Workers (phase 2, task 1): shares in planned order per worker, suffix with OVERSTAY, machine-less operations, SHARE_END and SUFFIX_DUE events; `Simulation(..., breaks)`, `replay(..., breaks)`, `SimResult.breaks`; tests `tests/test_des_workers.py`. |
| 2026-11-06 | 78e228d | Snapshot with workers (phase 2, task 4): machine optional, workers of started shares, expected end of machine-less operations; `ExecutionResult.breaks`. |
| 2026-11-06 | 78e228d | Swap rule (phase 2, task 3): free qualified worker takes a due share of a busy one if it fits before its next planned share; SWAP log; tests `tests/test_des_swap.py`. |
| 2026-11-08 | 78e228d | `Snapshot.breaks`: breaks started by $t$ with their realized starts. |
| 2026-11-09 | ef6f798 | Expected end $t + a^{\mathrm{suf}}_o$ for a pending suffix; `update_plan` takes the plan's worker for a share not started of a running operation. |
| 2026-11-09 | 7274636 | `update_plan(plan, breaks)`, `current_breaks()`: taken breaks kept, pending ones replaced. |
| 2026-11-09 | 7274636 | `FrozenOperation.share_lengths`; swap-rule worker written $z' \in W_o$; $\overline{\mathrm{ot}}$. |
| 2026-11-11 | `1580102` | Every start is an event: the planning tool is called again after the start step (`start_operations` returns the number of starts; user). |
| 2026-11-11 | `1580102` | Expected end of a running operation whose removal started late: from the removal's start ($\hat S^{\mathrm{suf}}_o$, `SimState.suffix_start`). |
| 2026-11-12 | `c72a018` | Order arrivals: ARRIVAL event, unplanned operations inert ($\mathcal{O}^{\mathrm{pl}}$), plan checked against the visible instance (`Simulation(..., visible=)`); tests in `tests/test_arrivals.py`. |
| 2026-11-18 | `530e309` | `Simulation.grow`: continue on a larger instance, state moved by key; tests `tests/test_des_grow.py` (equivalence with the full run for two toy packages at 10 and at 3, during a running operation, and for the dental example with workers and calendar (not the Fidentis case), seeds 2, 3, 5, 7; rejected: other machines, lost operations). |
| 2026-11-18 | `6a204ee` | s-batches ([08](08_serial-batches.md) step 4): joint start by batch id, realized batch length, planned batch length for expected end and shift fit, batch id in plan, realized schedule and snapshot. |
| 2026-11-22 | `02aa20b` | Start step repeated at $t$ until nothing starts (user); `replay` without OVERDUE events (`Simulation(..., overdue=False)`), equality test. |
| 2026-11-22 | `02aa20b` | WAKE at the order release for an early-released operation (§8); unfinished-predecessor counter per operation (`Simulation.open_preds`, decremented on COMPLETE, recomputed in `grow`): same results, replay 1.3 to 2 times faster. |
| 2026-11-23 | `b129aba` | Snapshot reuses the entries of finished operations (`Simulation._finished`, by key; a finished operation's entry never changes, C7); test `tests/test_snapshot_cache.py` (equal to a fresh snapshot at every time point, with plan updates). |
| 2026-11-23 | `6bf8899` | `current_plan` cached (cleared by `_apply` and swaps); `replay_from` moved to `objectives` (the planner's lookahead is not part of the DES); `Simulation(..., validate_from=)` checks a plan against a snapshot. |
| 2026-12-08 | f490ffe | Consistency pass (review/math-2026-12-07): event table with the 8 event types and code priorities; checker range C0–C15 (C6/C7 with a snapshot); p-batch factor 1 and rounding half up in §2; start step repeated with workers; state table and `SimState` fields; signatures of `Simulation`/`replay`; leakage test scope; outlook; terminology (task, p-batch/s-batch); hashes and order of the change log; grow test row (dental example, seeds 2, 3, 5, 7). |
| 2026-12-08 | f490ffe | Symbol decision (user 2026-12-08): the predecessor index $q$ in the ready time $R_o$ → $o'$. |
| 2026-12-08 | f490ffe | Precedence written with the sets $\operatorname{pred}(o)$, $\operatorname{succ}(o)$ ([notation](notation.md); $o'$ has no fixed role, user 2026-12-08). |
| 2026-12-09 | uncommitted | s-batch members $\mathcal{O}^{\mathrm{sb}}_j$ (todo-thesis-review, 4.2.5) |
