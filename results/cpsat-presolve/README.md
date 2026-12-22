# CP-SAT presolve in our planner calls (2026-12-21)

Question (user): presolve is on; what does it do here, and does it pay off?
Code measured: "CP-SAT with EDD start" `src/simulation/planners/cpsat.py` of worktree `cpsat-keep-hint-9f0fe8`,
uncommitted when the first batch started (11:31) and committed unchanged in path as `b89bcf2` (11:38) by the parent
session; the later commits `212e061`, `b1c0e58` do not touch the planner path. base2 (12:10) reproduces base (11:31)
exactly. This session changed nothing in `src/`. OR-Tools 9.15.6755, 8 workers, seed 101,
`buffer_first(480, promises)`, `deterministic_time=300`, `call_budget=True`. Calls from rolling main2-daily-load95,
seeds 101/102, planned by SPT (`scratchpad/580288739503/calls`).

## What presolve is and what it does on our models

- `cp_model_presolve` (default true): "Whether we presolve the cp_model before solving it."
  (`ortools/sat/sat_parameters.proto`, tag v9.15, field 86). The presolver rewrites the model into a smaller
  equivalent one and keeps a mapping model for postsolve; fixing either variable set gives a feasible solution of the
  other problem with the same objective (comment above `class CpModelPresolver`, `ortools/sat/cp_model_presolve.h`,
  v9.15).
- It loops up to `max_presolve_iterations` (default 3) times "in case of large reduction". One pass includes probing,
  `cp_model_probing_level` (default 2): "How much effort do we spend on probing. 0 disables it completely."
  Probing is capped by `probing_deterministic_time_limit` (default 1.0). The proto's TODO says one of the two probing
  limits is for CP-SAT and the other for pure SAT presolve; the measurement below shows that
  `probing_deterministic_time_limit` caps `CpModelPresolver::Probe` here, and `presolve_probing_deterministic_time_limit`
  (default 30) does not (`knob.csv`).
- Sources were read on GitHub (raw files at tag v9.15); Context7 only returned the `cp_model_presolve` definition.

The CP-SAT log of one level on 101-031755 (1651 operations, `logs-base-101-031755.log`):

- The model shrinks from 14,371 to 7,369 variables (2,399 unused variables removed, 4,345 affine relations, intervals
  and duplicate constraints merged, 56 Booleans fixed by probing, 379 new bounds).
- Presolve takes about 5 s of the level's 6 s share. Two iterations run, and each spends about 2.2 s in `Probe`
  (12,918 literals probed) at only 0.064 deterministic time. So Probe stops on its own, far below its dtime limit of
  1.0; the slow wall clock (about 35 s per dtime unit) is the problem, not the limit.
- The log says "The solution hint is complete and is feasible" at the start of presolve. The solver still reports the
  hint only after presolve and model loading, so with 0.6 s left no level finds even the hint.
- Every other presolve step is below 0.2 s.

## Variants

All set on every solver the planner builds (hint completion, levels, keeping a level), by wrapping
`cpsat._new_solver` (`measure.py`).

| variant | setting |
|---|---|
| base | the code as it is |
| off | `cp_model_presolve=False` |
| limited | `max_presolve_iterations=1`, `probing_deterministic_time_limit=0.01` (and `presolve_probing_deterministic_time_limit=0.01`, which has no effect) |
| iter1 | `max_presolve_iterations=1` |
| noprobe | `cp_model_probing_level=0` |
| base2 | base again, on the 3 largest triggered calls (noise check) |

## Results

Cell: `K` = KEPT (no level found a solution, the start plan is returned), `F` = at least one level found a solution;
then the returned plan minus the start plan per level (L1 real tardiness, L2 promise tardiness, L3 cutoff-buffer
shortfall, L4 overtime, L5 total completion; negative = better, lexicographic); then the mean presolve wall time per
level. Full rows: `triggered.csv`, `arrivals.csv` (levels, level statuses, Probe time and dtime, time to first
solution, every solve). Tables made by `summary.py`.

### Triggered calls (30 s)

| call | ops | base | off | limited | iter1 | noprobe | base2 |
|---|---|---|---|---|---|---|---|
| 101-010626 | 550 | F 0 -1 -1484 153 -4539 (0.5 s) | F 0 -1 -1484 254 -4520 (0.0 s) | F 0 -1 -1484 153 -4503 (0.2 s) | F 0 -1 -1484 171 -4361 (0.2 s) | F 0 -1 -1484 153 -4469 (0.1 s) |  |
| 102-014922 | 867 | F -2 0 939 8 429 (3.1 s) | F -1 0 222 22 -189 (0.0 s) | F -2 0 405 0 -1950 (0.8 s) | F -2 0 878 0 -8 (1.2 s) | F -1 0 199 8 -863 (0.3 s) |  |
| 101-013456 | 803 | F -2 -2 917 104 -226 (2.8 s) | F -3 -4 -232 0 -7840 (0.0 s) | F -3 -4 1211 63 -911 (0.8 s) | F -2 -2 968 78 -216 (1.0 s) | F 0 0 -6 0 -75 (0.3 s) |  |
| 102-016398 | 1065 | K (5.1 s) | F -1 -1 473 13 -91 (0.1 s) | F 0 0 -22 0 -33 (2.3 s) | K (4.9 s) | F 0 0 -253 1 -882 (1.0 s) |  |
| 101-014880 | 1001 | K (5.8 s) | F 0 0 -2 0 -4 (0.2 s) | F 0 0 0 0 -4 (2.6 s) | K (5.4 s) | F 0 0 -498 0 -1778 (1.1 s) |  |
| 101-016365 | 1144 | K (5.8 s) | F 0 0 0 0 -21 (0.2 s) | F 0 0 0 0 0 (3.2 s) | K (5.8 s) | F 0 0 -34 0 -42 (1.4 s) |  |
| 102-020560 | 1267 | K (5.7 s) | F 0 0 0 0 -44 (0.2 s) | F 0 0 -12 0 -42 (1.5 s) | F 0 0 -8 0 -68 (4.2 s) | F 0 0 -8 0 -86 (1.0 s) |  |
| 101-020715 | 1287 | K (5.3 s) | F 0 0 -24 0 -36 (0.1 s) | F 0 0 0 0 0 (1.2 s) | F 0 0 -11 0 -13 (3.5 s) | F 0 0 -8 0 -29 (0.7 s) |  |
| 102-023269 | 1306 | K (5.5 s) | F 0 0 -3 0 -31 (0.1 s) | F -2 -2 955 0 -249 (1.1 s) | F -1 -1 472 0 -78 (2.9 s) | F -2 -2 954 4 -138 (0.7 s) |  |
| 101-023158 | 1382 | K (5.6 s) | F 0 0 -6 0 -24 (0.1 s) | F 0 0 -4 0 -4 (1.9 s) | K (5.2 s) | F 0 0 -7 0 -19 (0.9 s) |  |
| 102-026242 | 1539 | K (5.5 s) | F 0 0 -6 0 -158 (0.1 s) | F 0 0 -14 0 -38 (1.7 s) | F 0 0 0 0 -4 (3.6 s) | F 0 0 -25 0 -33 (0.8 s) | K (5.1 s) |
| 101-025996 | 1560 | K (4.9 s) | F 0 0 -6 0 -67 (0.1 s) | F 0 0 -20 0 -81 (1.5 s) | F 0 0 -16 0 -84 (4.7 s) | F 0 0 -8 0 -69 (1.4 s) |  |
| 102-030783 | 1630 | K (5.8 s) | F 0 0 0 0 0 (0.2 s) | F 0 0 -18 0 -18 (2.5 s) | K (5.8 s) | F 0 0 -28 0 -76 (1.2 s) | K (5.8 s) |
| 101-031755 | 1651 | K (5.8 s) | F 0 0 -18 0 -92 (0.2 s) | F 0 0 -7 0 -7 (1.4 s) | K (4.3 s) | F 0 0 -14 0 -50 (1.2 s) | K (5.0 s) |

### Arrival calls (60 s; the four largest arrival calls, both seeds)

| call | ops | base | off | limited | noprobe |
|---|---|---|---|---|---|
| 101-031920 | 1742 | K (10.8 s) | F 0 0 -8 0 -8 (0.2 s) | F 0 0 -4 0 -18 (1.9 s) | F 0 0 -274 7 -845 (1.4 s) |
| 102-030480 | 1630 | K (9.6 s) | F 0 0 -2 0 -37 (0.2 s) | F 0 0 -4 0 -7 (2.4 s) | F 0 0 -54 0 -93 (1.2 s) |
| 101-024720 | 1560 | K (11.0 s) | F 0 0 0 0 -43 (0.1 s) | F 0 0 0 0 -4 (1.6 s) | F 0 0 -54 0 -71 (1.0 s) |
| 102-026160 | 1539 | F 0 0 -15 0 -37 (7.6 s) | F 0 0 -30 0 -60 (0.1 s) | F 0 0 -9 0 -63 (1.5 s) | F 0 0 -104 0 -112 (0.9 s) |

Checker violations: 0 in all 98 rows (89 here, 9 in the noise table below). No alarm in any row (no FALLBACK, no INFEASIBLE level, no INFEASIBLE hint
completion), also not with off or noprobe. `F 0 0 0 0 0`: a level found a solution, but only the start plan's
values.

## Second runs (noise) and noprobe in the levels only (30 s, the three largest triggered calls)

Levels L1 L2 L3 L5 of the returned plan (L4 is 271 / 109 / 109 in every run); `noise.log`, rows in `triggered.csv`.

| call | off | off2 | noprobe | noprobe2 | noprobe-levels | limited |
|---|---|---|---|---|---|---|
| 101-031755 | 231 175 11434 1744864 | 231 175 11434 1744864 | 231 175 11438 1744906 | 231 175 11446 1744950 | 231 175 11452 1744826 | 231 175 11445 1744949 |
| 102-030783 | 230 182 10228 1800494 (not improved) | **229 181** 10707 1800441 | 230 182 10200 1800418 | 230 182 10204 1800452 | 230 182 10208 1800418 | 230 182 10210 1800476 |
| 102-026242 | 187 153 7527 1558217 | 187 153 7527 1558347 | 187 153 7508 1558342 | 187 153 7503 1558343 | 187 153 7509 1558342 | 187 153 7519 1558337 |

`noprobe-levels`: `cp_model_probing_level=0` only in the level solves; the hint completion (where the one observed
false INFEASIBLE happened, `results/cpsat-keep-hint/spurious.py`) and the completion of a partial current plan keep the
default presolve.

## Findings

1. **Presolve as it is costs more than it gives on every call from 1000 operations.** base returns the start plan
   (KEPT) on 11 of 11 triggered calls with 1001 to 1651 operations and on 3 of 4 arrival calls at 60 s. Each level's
   presolve takes 5 to 6 s of a 6 s share (10 to 12 s of 12 s at 60 s). About 90 % of that is `Probe`.
   base2 reproduces base exactly on the three largest calls. That only shows that KEPT is stable there (presolve takes
   the whole share); it says nothing about the noise of a found solution.
2. **Every variant that cuts probing improves the start plan on almost every large call.** Improved (strictly better
   than the start plan) on the 15 calls from 1000 operations: base 1, iter1 5 of 11 (one iteration with full probing
   still takes 3 to 5 s), limited 13, off 14, noprobe 15.
3. **The gains on large calls are small and mostly in L3 and L5.** L1 and L2 stay at the EDD start values in almost all
   large calls. Exceptions: on 102-023269 limited and noprobe cut L1 and L2 by 2; on 102-016398 off cuts L1 and L2 by 1;
   on 102-030783 off2 cuts them by 1 while off (same setting, first run) improved nothing.
4. **The order among off, limited and noprobe is not established.** In single runs noprobe gave the lexicographically
   best of the three on 10 of 15 large calls and a better plan than off on 12 of 15. The second runs show run-to-run
   differences of 4 to 8 in L3 for noprobe and an L1 difference for off, about as large as the gaps between the
   variants. off was better than noprobe on 101-031755 in both runs.
5. **Small calls (550 to 867 operations): presolve takes 0.5 to 3 s, and base already improves the start plan.** No
   variant is consistently better there (single runs; off best on 101-013456, worse than base on L1 of 102-014922,
   noprobe worst on 101-013456).
6. **Presolve still halves the model** (variables 14,371 to 7,369 on 1651 operations). With noprobe that reduction
   stays (presolve 0.7 to 1.4 s per level), only probing goes. With off the full model is searched; it still finds
   solutions.
7. **Wall time per call** (logging on in every variant, so an upper bound): at 30 s base 29 to 38 s (mean 33.0),
   noprobe 31 to 35 s (33.1), limited 31 to 36 s (33.3), off 31 to 38 s (34.8). At 60 s base 64 to 76 s (70.8), limited
   66 to 78 s (74.6), noprobe 67 to 78 s (75.0), off 74 to 80 s (77.4). The overrun beyond the budget is the hint
   completion and the EDD/repair start plans, which lie outside the budget; a variant that finds solutions spends its
   levels' full share instead of ending a level early on UNKNOWN, so it adds about 0 to 2 s at 30 s and 4 to 7 s at 60 s.
8. **No hidden INFEASIBLE.** `_solve_level` retries an INFEASIBLE level without presolve and records only the retry's
   status; every row has exactly 5 level solves (`solves` column), so no retry happened in any variant.

## Recommendation (the user decides; the default is unchanged)

**Cut probing; do not keep presolve as it is.** On calls from 1000 operations, the current setting makes CP-SAT a
no-op that returns the EDD start plan; every probing cut lets it improve the plan. Which cut is best is not decided by
this measurement (finding 4). Suggested: `cp_model_probing_level=0` in the level solves only (`noprobe-levels`): it
keeps presolve's model reduction, improved the start plan on 15 of 15 large calls as noprobe (3 of 3 for
noprobe-levels itself), and leaves the hint completion, where the one false INFEASIBLE was seen, as it is. That
completion takes about 0.2 s with default presolve, so it costs nothing. In the code this is a setting on the level
solver (`solve` creates it with `new_solver()` before the completion's own solver), not in `_new_solver`, which also
makes the completion solver. noprobe-levels ran on 3 calls only; noprobe (everywhere) on all 18.
Not helpful: `presolve_probing_deterministic_time_limit` (no effect) and `max_presolve_iterations=1` alone.

Risk:

- **A false INFEASIBLE without probing** in a level solve (seen once in the completion, never in a level, never in
  these 98 runs). A level reporting INFEASIBLE is retried without presolve (`_solve_level`, retries only from level 2
  on), and a level without a solution keeps the previous one, so the effect is losing an improvement, not a wrong plan.
  If the completion failed and level 1 found nothing, the planner returns the start plan with status FALLBACK instead
  of KEPT; that status is only written to the decision log (`control/rescheduling.py:395`), nothing branches on it, and
  every plan passes the checker before it is used (same place).
- `_solve_level`'s INFEASIBLE retry exists because of an OR-Tools 9.15 presolve bug (protocol 2026-11-11 (40)); with
  presolve off (`off`) that retry would do nothing, with noprobe it stays.
- Evidence: one run per (call, variant) except the noise table, 18 calls, load 95, one instance family, one laptop.
  The direction (base KEPT from 1000 operations; every probing cut improves) is clear; the ranking is not.
- Logging (`log_search_progress` to a callback) was on in every variant: times are comparable with each other, not one
  to one with `results/cpsat-keep-hint/compare.csv`.
- A change of the setting changes CP-SAT results of earlier runs (main2 etc.) and needs a `math/12` and protocol entry.

## Files

- `measure.py`: the measurement, one CSV row per (call, variant), appended as soon as it is done.
- `dumplog.py`: the full CP-SAT log of one call (`logs-base-101-031755.log`, `logs-limited-101-031755.log`).
- `summary.py`, `summary.md`: the tables above.
- `triggered.csv`, `triggered.log`: 14 calls x 5 variants, plus base2, noprobe2, off2, noprobe-levels on 3 calls. CPU load before the start: 9 %, no other
  measurement running (only idle MCP servers).
- `arrivals.csv`, `rest.log`: base2 and the arrival calls. CPU load before: 16 %.
- `noise.log`: noprobe2, off2, noprobe-levels (rows in `triggered.csv`).
- `knob.csv`: which dtime limit caps Probe (101-031755).
- `triggered-v0.csv`, `triggered-v0.log`: an aborted first run with a `limited` that set only the ineffective limit;
  not used.
