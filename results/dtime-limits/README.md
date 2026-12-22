# One kind of limit for the experiments: deterministic time? (2026-12-21)

Question (user 2026-12-21): "We should stick to one. Either wall time or deterministic time. ... I would tend to
deterministic time for running the experiments on the cluster." This folder checks what that means on captured calls
and proposes a design. Nothing in `src/` was changed.

Code measured: `src/simulation/planners/cpsat.py` at `b1c0e58` ("CP-SAT with EDD start") with the level solves'
probing off, as on branch `claude/cpsat-keep-hint-9f0fe8` (uncommitted there: `cp_model_probing_level = 0` before
`_solve_levels`), applied by a wrapper in `measure.py`. OR-Tools 9.15.6755, Windows laptop (12 logical CPUs), seed 101,
`buffer_first(480, promises)`. Calls captured from rolling `main2-daily-load95` runs planned by SPT
(`scratchpad/580288739503/calls`, as in `results/cpsat-keep-hint/` and `results/cpsat-presolve/`).

**Load caveat.** Other sessions ran on the laptop during the measurement. Every row records the CPU % of the machine
and the CPU seconds of other processes during the call (`cpu_pct`, `others_cpu_s`). Wall times and wall/dtime ratios
are therefore upper values with noise; dtime values with 1 worker or `interleave_search` do not depend on the load.

## Sources (OR-Tools docs, via Context7, `/google/or-tools`)

- `max_deterministic_time`: "The deterministic time should be correlated with the real time used by the solver, the
  time unit being as close as possible to a second" (`ortools/sat/sat_parameters.proto`, field 67).
- The counter is not a clock: `ortools/util/time_limit.h` says the deterministic time "has to be advanced manually"
  (each algorithm adds its own work estimate).
- Reproducible results (`ortools/sat/docs/troubleshooting.md`, "Getting deterministic results"): `num_workers = 1`,
  or several workers with `interleave_search` ("much slower than the default parallel search, and ... some subsolvers
  are disabled"), plus `max_deterministic_time` instead of `max_time_in_seconds`. And: "results are only reproducible
  with the same version of OR-Tools on the same platform", since floating point and hashing differ between operating
  systems, CPUs and compilers.
- `interleave_search` (`sat_parameters.proto`, field 136): "The search is deterministic (independently of
  num_workers!)", tasks are scheduled in batches of `interleave_batch_size` and synchronized after each batch.
- How dtime adds up over several workers is not stated in the docs found; it is measured below.

## Files

- `measure.py`: the planner on captured calls under a wall budget (as today) or a dtime budget per call (prototype of
  the proposal, in the script only); one row per call (`run1/calls.csv`) and per solve (`run1/solves.csv`).
- `ga.py`: wall time per GA generation, generation limit and patience only (`ga.csv`).

## Run 1 (`run1/`, summary `run1-summary.txt`)

Calls: 101-010626-trigger (550 operations), 102-016398-trigger (1065), 101-031755-trigger (1651) with 30 s or a dtime
budget per call; 102-026160-arrival (1539) with 60 s or dtime 3. Two repetitions per setting. Probing off in the level
solves except in `probe` rows.

### 1. Wall seconds per dtime unit, level solves (sums over all level solves of a call size and setting)

| ops | setting | presolve s/d | probe s/d (probing on) | search s/d |
|---|---|---|---|---|
| 550 | 1 worker | 261 | - | 28 |
| 1065 | 1 worker | 59 | 61 | 32 |
| 1539 | 1 worker | 71 | - | 29 |
| 1651 | 1 worker | 47 | 56 | 23 |
| 550-1651 | 8 workers | 53-291 | - | 3.5-6.9 |
| 550-1651 | 8 workers, interleave | 74-300 | - | 2.5-6.4 |

- With 1 worker the search itself runs at 23-32 s per dtime unit, not 1. The process used about as much CPU as wall
  time (`own_cpu_s` 59.5 of 60 s and 73.3 of 74 s, `probe` rows), so the thread was scheduled all the time. CPU
  seconds do not show how fast it ran: other processes used about 10 cores meanwhile, and contention for shared cores
  and caches slows a thread without showing in its CPU time. What the data supports: far more than 1 s per unit.
- Presolve counts 2-10 times less dtime per wall second than the search (47-300 s/d), probing alone about 60 s/d.
- 8 workers accrue dtime 5-8 times faster per wall second than 1 worker (search 3.5-6.9 s/d against 23-32): the
  response's dtime grows with the number of workers (measured; the docs found do not say how it adds up).

### 2. Per call: wall, dtime, result

`improved`: CP-SAT returned a better plan than its start plan (2 of 2 repetitions or 0 of 2).

| call (ops) | setting | wall s | dtime used | improved | same plan twice |
|---|---|---|---|---|---|
| 550 | wall 30 s, 8 w (today) | 31 | 7.7-8.1 | 2/2 | no |
| 550 | wall 30 s, 1 w | 31 | 0.8-0.9 | 2/2 | no |
| 550 | dtime 1, 1 w | 36-38 | 1.00 | 2/2 | yes |
| 550 | dtime 3, 1 w | 74 | 3.00 | 2/2 | yes |
| 550 | dtime 1 / 3, 8 w interleave | 8 / 21 | 1.02 / 3.09 | 2/2 | yes |
| 550 | dtime 1 / 3, 8 w | 11 / 38-48 | 1.4-1.7 / 8.3 | 2/2 | no |
| 1065 | wall 30 s, 8 w (today) | 33 | 5.9-7.7 | 2/2 | no |
| 1065 | dtime 1 / 3, 1 w | 47-50 / 92-112 | 1.00 / 3.01 | 0/2 | yes |
| 1065 | dtime 1 / 3, 8 w interleave | 12 / 15 | 1.19 / 3.35 | 0/2 | yes |
| 1651 | wall 30 s, 8 w (today) | 33 | 11.1-11.4 | 2/2 | yes |
| 1651 | dtime 1 / 3, 1 w | 29 / 75-77 | 1.00 / 3.01 | 0/2 | yes |
| 1651 | dtime 1 / 3, 8 w interleave | 12 / 17-18 | 1.42 / 3.69 | 0/2 | yes |
| 1539 arrival | wall 60 s, 8 w (today) | 75-76 | 19.0-23.4 | 2/2 | no |
| 1539 arrival | dtime 3, 1 w | 111-120 | 3.63 | 0/2 | yes |
| 1539 arrival | dtime 3, 8 w interleave | 80-81 | 8.28 | 0/2 | yes |

- Reproducible: 1 worker and 8 workers with `interleave_search`, every call, every budget. Plain 8 workers: not on the
  550 call (two different plans at equal settings); on the larger calls only because both repetitions returned the
  start plan.
- At dtime 1-3 per call no setting improved the start plan from 1065 operations on; today's wall budget with 8
  workers did (by small amounts on the third level: 9071 against 9418 at 1065, 11428 against 11452 at 1651, 7434
  against 7533 at the arrival). Today's 30 s buy 6-11 dtime with 8 workers, 60 s about 19-23.
- `interleave_search` overshoots a level's dtime: 8.28 used of 3 on the arrival, up to 0.85 of a 0.25 share on 550.
  The overshoot is the same in every repetition (it is reproducible), but the budget is then not the budget.
  On 550 it gave the worst third level (2992 against 1420 for 1 worker at dtime 3).
- Hint and plan completions (`C`, `P` rows of `solves.csv`) are small except the completion of a partial current plan
  at the arrival: 6 solves, 197 s wall for 21.9 dtime summed over the run1 settings.

### 3. Probing under a dtime budget (1 worker, dtime 3)

Probing on in the level solves: same returned plan as probing off on both calls (start plan kept). Probing used 0.55
and 0.68 of the 3 dtime units (18-23 % of the budget) for 33 and 39 s of wall time (55 % and 52 % of the call). So
under a dtime budget probing takes a smaller share of the budget than of the wall clock, and it can no longer leave a
level without its share (the reason it was turned off under the wall budget); it still costs wall time, and here
it bought nothing.

## Run 2 (`run2/`): dtime 10 per call on the two large triggered calls, one repetition

| call (ops) | setting | wall s | dtime used | dtime per level | improved | levels |
|---|---|---|---|---|---|---|
| 1065 | dtime 10, 1 w | 271 | 10.00 | 2.00 2.00 2.00 0.01 3.99 | no | start plan |
| 1065 | dtime 10, 8 w interleave | 44 | 11.40 | 2.91 4.41 2.40 0.01 1.66 | yes | 9382 against 9418 (level 3) |
| 1651 | dtime 10, 1 w | 228 | 10.00 | 2.00 2.00 2.00 0.02 3.98 | no | start plan |
| 1651 | dtime 10, 8 w interleave | 28 | 10.11 | 5.78 4.32 0 0 0 | no | start plan |

`own_cpu_s` = wall within 2 % for 1 worker (266 of 271 s, 226 of 228 s): about 23-27 CPU seconds per dtime unit,
whatever the load (others used 2500-2900 CPU s meanwhile). Interleave on 1651: the first two levels overshot their
shares and used the whole budget, the last three levels got nothing.

## GA (`ga.csv`): 40 generations, patience 20, no time limit, two repetitions, 8 and 1 processes

| call (ops) | s per generation, 8 processes | 1 process | generations in 30 s / 60 s (8 proc.) | same plan (4 runs) |
|---|---|---|---|---|
| 550 | 0.65-0.67 | 1.96-2.04 | about 45 | yes |
| 1065 | 1.63-1.79 | 5.55-6.06 | about 17 | yes |
| 1651 | 2.21-2.35 | 9.6-15.4 | about 13 | yes |
| 1539 arrival | 2.69-3.81 | 11.7-12.7 | about 16-22 (60 s) | yes |

- With a generation limit and patience, and no time limit, the GA gives the same plan with 1 and 8 processes in every
  run: it is reproducible already (generations decide; `time_limit` would be the safety net, as `experiment.py`
  describes it). Patience 20 never stopped it within 40 generations here.
- A wall budget gives the GA fewer generations on larger calls (45 at 550 operations, 13 at 1651 in 30 s, laptop).
- Side observation, not checked further: on the three calls from 1065 operations on, the GA's 40-generation plan has a
  lower first level (real tardiness 51 / 208 / 163) than the start plan CP-SAT returned (62 / 231 / 187).


## Which subsolvers run (`subsolvers.txt`, `subsolvers.py`, one level-1 solve of the 550 call)

- 1 worker: "1 full problem subsolver: [main]", no LNS, no first-solution subsolvers.
- 8 workers: 6 full-problem subsolvers, 2 first-solution subsolvers, 13 interleaved ones, among them the four
  `scheduling_*_lns` neighbourhoods.
- 8 workers + `interleave_search`: "Starting deterministic search ... batch size of 0", 9 full-problem subsolvers and
  10 LNS subsolvers (the four `scheduling_*_lns` included), 24 tasks per batch.
- In the OR-Tools source (`ortools/sat/cp_model_solver.cc`, via Context7) `interleave_search` with `num_workers = 1`
  interleaves the whole portfolio, LNS included, on the one thread.

So 1 worker without interleave runs no LNS at all. That is why it kept the start plan on every large call, even at
dtime 10, more than today's 8 workers spend per call.

## Run 3 (`run3/`): 8 workers + interleave, dtime 10 and 30, two repetitions each

| call (ops) | dtime | wall s | dtime used | per level (share of level 1: budget / 5) | improved | same plan |
|---|---|---|---|---|---|---|
| 1539 arrival | 10 | 117-129 | 20.9 (with the plan completion) | 7.52 3.28 0 0 0 (share 2: 3.8x) | no | yes |
| 1539 arrival | 30 | 155-167 | 42.0 | 9.51 7.71 7.17 0.02 7.51 (share 6: 1.6x) | yes: 7521 vs 7533 | yes |
| 1651 | 10 | 26-29 | 10.1 | 5.78 4.32 0 0 0 (share 2: 2.9x) | no | yes |
| 1651 | 30 | 146 | 33.0 | 6.50 7.70 5.38 0.02 13.37 (share 6: 1.1x) | yes: level 5 only | yes |

The pass-on split absorbs the overshoot only if the budget is large against one batch of interleaved tasks: at dtime
10 the first two levels take everything and three of five levels get nothing; at 30 every level gets its turn.
`interleave_batch_size` is described in the proto only as the number of tasks to wait for before synchronizing; no
documentation found on how the dtime limit is checked between batches, so it was not tried as a fix.

## Run 4 (`run4/`): 1 worker + interleave (the full portfolio on one thread)

| call (ops) | dtime | wall s | dtime used | per level | improved | levels (start plan) |
|---|---|---|---|---|---|---|
| 550 | 3 | 37 | 3.00 | 0.00 0.29 0.90 0.90 0.90 | yes | 2 10 2141 39 (2 11 2559 18) |
| 550 | 10 | 113 / 125 | 10.00 | 0.00 0.29 3.02 3.35 3.34 | yes, same plan twice | 2 10 1075 348 |
| 1065 | 3 / 10 | 18 / 48 | 3.1 / 10.4 | | no / no | start plan |
| 1065 | 30 | 366 | 30.0 | 6.00 6.00 6.03 5.98 5.98 | yes | **60 51** 9633 219 (62 53 9418 63) |
| 1651 | 3 / 10 | 18 / 41 | 3.3 / 10.7 | | no / no | start plan |
| 1651 | 30 | 300 | 30.0 | 6.03 6.94 5.68 0.02 11.34 | yes | 231 175 11427 271 (… 11452) |
| 1539 arrival | 30 | 353 | 36.0 (with the plan completion) | 6.08 7.17 7.19 0.02 9.55 | yes | 187 148 7450 109 (… 7533) |

- It keeps the level limits (at most 1.2 times the share), unlike 8 workers + interleave.
- At dtime 30 it improved all three large calls, on 1065 even the tardiness levels (60 / 51 against 62 / 53, which
  today's 30 s with 8 workers did not reach: 62 / 53 / 9071). On 1651 and the arrival its third level is about
  today's (11427 vs 11428; 7450 vs 7434).
- Cost: 300-366 s wall per call at dtime 30 on the loaded laptop (10-12 s per unit), against 30 / 60 s today.
- At dtime 3-10 it behaved like 1 worker without interleave on the large calls (start plan kept).

## The premise "on the cluster dtime and wall time would be similar"

It does not hold:

1. dtime is a work count that each algorithm advances by its own estimate (`time_limit.h`), not a clock. On the
   laptop, 1 worker: search 23-32 s per unit, presolve 47-300, probing about 60; 1 worker + interleave 4-12. A cluster
   core shortens this by its speed factor **[not measured; no cluster runs in this pass]**. A factor of 10-30 is not
   plausible, and the ratio presolve : search comes from the code's accounting on any machine.
2. dtime grows with the number of workers (5-8 times faster per wall second at 8 workers), so a budget has to name the
   worker setting.
3. Plans reproduce only "with the same version of OR-Tools on the same platform" (troubleshooting.md): cluster runs
   repeat on the cluster, not on the laptop.

Today's `deterministic_time: 300` per level never binds in a 30 / 60 s call (6-23 dtime per call at 8 workers): today
the wall clock alone decides.

## Final proposal

Two options, both measured on 4 calls of one load-95 run (Windows laptop, loaded by other sessions):

**A. Keep the wall clock for the main2 rerun (recommended for Tuesday).** 8 workers, 60 s per full call, 30 s per
triggered call, `call_budget`, as today; drop or ignore the inert `deterministic_time: 300`. Not reproducible
(accepted by the user on 2026-12-18), but measured, implemented and run on the cluster already. Reasons: the
deterministic option below needs code, tests, `math/` and a Slurm script change before Tuesday 06:00; its wall time
on a cluster core is unknown; and its run time per run is about 8 times today's.

**B. Deterministic, if reproducibility is worth the run time:** `num_workers = 1`, `interleave_search = True`,
`max_deterministic_time` as a budget **per call of 30 units** for the full and the triggered calls, split over the
levels with pass-on (prototype in `measure.py`), plan completions budget / 5 each, `_keep_previous_level` unchanged, a
wall net per solve that should never bind (e.g. 30 min, reported as `wall_limited`); GA with a fixed number of
generations plus patience 20 and 1 process, `time_limit` only as the net. Expected wall time (laptop): 300-370 s per
CP-SAT call; a load-95 run with about 19 full and 111 triggered calls (`results/main2-pc`, `reschedulings` 130): about
111 x 330 + 19 x 350 s = 12 h per run (today about 1-1.5 h). With 8 one-thread runs side by side per 8-core task the
throughput per task is about today's (8 runs in about 12 h against 8 runs one after another at 1-1.5 h each); cluster
timing must be checked on one call per size before submitting. GA at 1 process: 2-15 s per generation (laptop), so
20 generations take 40-300 s per call.

Rejected: 1 worker without interleave (no LNS; kept the EDD plan on every call from 1065 operations on, even at
dtime 10: half of a load-95 run's calls are that large, 63 of 129 captured calls in `rules-edd-run.csv` of
`results/cpsat-keep-hint/`); 8 workers + interleave (overshoots the level limits, starves levels below dtime 30);
8 plain workers with dtime (neither reproducible nor bounded).

## Open decisions (user)

1. A or B for the main2 rerun; B means CP-SAT keeps today's quality on the large calls only at about 8 times the wall
   time per run.
2. Under B, fairness CP-SAT vs GA: no common unit any more (today equal wall per call, protocol (164)); calibrate
   generations to the same median wall per call on the cluster, or report the budgets as they are. Side observation
   (not checked further): with 40 generations the GA reached a lower real tardiness than every CP-SAT setting on all
   three calls from 1065 operations on (51 / 208 / 163 against 60-62 / 231 / 187).
3. Under B: budget values after a cluster calibration (dtime 30 tested; full calls with 60 not tested), and 8 runs
   per Slurm task (script change, second-model review before any submission).
