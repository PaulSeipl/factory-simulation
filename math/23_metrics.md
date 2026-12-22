# 23 Metrics of an execution run

Files `2x` describe data generation and experiments.

## 1. Prose description

An experiment executes a start plan under a scenario with a policy of the planning tool ([05](05_rescheduling-frozen-part.md)) and compares the outcome. Vieira et al. (2003, p. 47) group rescheduling performance measures into schedule efficiency, schedule stability and cost. This file defines a basic set of the first two plus the effort of the planning tool, computed once per run from the realized schedule, the start plan and the decision log. Cost measures need cost data from the company and are left out.

- **Efficiency:** realized makespan; mean flow time of the orders (time from release to completion of the last operation; in the dental process this is the lead time of an order inside production). Tardiness, lateness and tardy orders need due dates and exist only for instances with due dates ((M6), [06](06_due-dates.md)).
- **Stability against the start plan:** how far the realized schedule is from the plan the shop floor was given first. Stability as "deviation from the original predictive schedule", measured by start-time deviations and by sequence deviations, goes back to Wu et al. (via Ouelhadj & Petrovic, 2009, p. 418; Vieira et al., 2003, p. 47); Dauzère-Pérès et al. (2024, p. 415) name the deviation of operation start times for the FJSP. In a flexible job shop a change of machine is a second, stronger kind of change; it is counted separately (own choice, analogous to the change budget $\kappa$ of [05](05_rescheduling-frozen-part.md), which was removed on 2026-11-28).
- **Effort / nervousness:** number of plan revisions and of complete reschedulings, and the computation time of the planner. Vieira et al. (2003, p. 46) define stability as the number of revisions a schedule undergoes during execution; Aytug et al. (2005, p. 97) interpret the number of rescheduling activities as a surrogate for the disruption to the shop floor.

The deviation of the realized schedule from the start plan mixes two causes: the disturbances themselves (also without any planning tool) and the plan changes of the planning tool. The comparison between policies on the same scenarios separates them.

## 2. Sets, parameters, variables

New symbols, registered in [notation.md](notation.md):

| Symbol | Meaning |
|---|---|
| $m^0(o)$, $S^0_o$ | machine and start of $o$ in the start plan |
| $\hat C_k = \max_{o \in \mathcal{O}_k} \hat C_o$ | realized completion of order $k$ |
| $\bar F$ | mean flow time of the orders |
| $D_S$, $N^{\mathrm{mc}}$ | mean absolute start deviation; number of machine changes against the start plan |
| $N^{\mathrm{rep}}$, $N^{\mathrm{res}}$ | number of repairs that changed the plan, number of complete reschedulings in one run (a third count $N_A$, accepted complete reschedulings, was removed on 2026-11-28 with the change budget) |

## 3. Definitions

(M1) Realized makespan:
$$\hat C_{\max} = \max_{o \in \mathcal{O}} \hat C_o$$
With a work calendar also the activity clock at the end, $\hat C^{\mathrm{act}}_{\max}$ (`active_makespan`, definition (O6) of [04](04_workers.md) on the realized schedule): only time in the regular shift windows or with an operation in progress counts (a print until 22:00 counts, the dead night after it does not).

(M2) Mean flow time: average time an order spends from its release to its completion.
$$\bar F = \frac{1}{|\mathcal{K}|} \sum_{k \in \mathcal{K}} \big(\hat C_k - r_k\big)$$

(M3) Mean absolute start deviation from the start plan:
$$D_S = \frac{1}{|\mathcal{O}|} \sum_{o \in \mathcal{O}} \big\lvert \hat S_o - S^0_o \big\rvert$$

(M4) Machine changes against the start plan:
$$N^{\mathrm{mc}} = \big\lvert \{ o \in \mathcal{O} : \hat m(o) \neq m^0(o) \} \big\rvert$$

(M5) Effort: $N^{\mathrm{rep}}$ (repairs that changed the plan, i.e. plan revisions sent to the factory), $N^{\mathrm{res}}$ (complete reschedulings triggered), and the total wall-clock time of the planner calls in seconds. (Until 2026-11-28 also $N_A \le N^{\mathrm{res}}$, the accepted reschedulings; removed with the change budget, there is no acceptance step any more.)

(M6) Due-date metrics, only for instances with due dates (orders $k \in \mathcal{K}^d$, [06](06_due-dates.md)): total tardiness $\sum_k T_k$, number of tardy orders $\sum_k U_k$, maximum lateness $L_{\max} = \max_k L_k$ (negative if every order is early). Computed from the realized order completions $\hat C_k$. With a work calendar also the number of missed shipping cutoffs, $\sum_k$ (days late of $k$) (`tardy_days`, the unit of the due-date objective of [06](06_due-dates.md)).

(M7) Worker metrics (instances with workers, [04](04_workers.md); own definitions; the planned objective terms (O4), (O5) of [04](04_workers.md) use the same quantities over a plan). Without a calendar: overstay, the sum of the minutes by which oven removals were delayed by a busy worker, and the number of swaps (a free worker takes over a due share whose planned worker is busy, swap rule of [13](13_des.md) §8). With a work calendar, from the realized share intervals and the realized breaks, per worker $z$ and day $\nu$:
- overtime $\sum_{z,\nu} \max(0,\ e_{z,\nu} - h^{\mathrm{E}})$ with $e_{z,\nu}$ the end of worker $z$'s last share on day $\nu$ (minutes after the regular shift end);
- overruns, the number of shares ending after $h^{\mathrm{E}} + \overline{\mathrm{ot}}$;
- break postponement $\sum_{\text{breaks}} \max(0, \operatorname{mod}(\mathrm{br}) - h^{\mathrm{B}-})$;
- break spread $\sum_\nu (\max_z \mathrm{br}_{z,\nu} - \min_z \mathrm{br}_{z,\nu})$ over the days with breaks.

**With order arrivals** ([07](07_order-arrivals.md), 2026-11-13): (M3) and (M4) sum only over the operations of the start plan (orders that arrive later are not in it; the denominator of $D_S$ is their number). Since $r_k = A_k$, (M2) measures from the arrival. With an empty start plan (nothing known at 0, [33](33_order-release-interface.md)) no operation is in it: $D_S = 0$ and $N^{\mathrm{mc}} = 0$. Two more, for instances with arrivals:

(M8) Mean lead time from the acceptance (what the customer sees; includes the wait until its package is nested):
$$\bar F^{\mathrm{acc}} = \frac{1}{|\mathcal{K}|} \sum_{k \in \mathcal{K}} \big(\hat C_k - A^{\mathrm{acc}}_k\big)$$
and $N^{\mathrm{res},\mathrm{arr}} \le N^{\mathrm{res}}$, the complete reschedulings triggered by an arrival (`mean_lead_time`, `arrival_reschedulings`).

(M8') Pool time (experiment runner, with the release during the run, [33](33_order-release-interface.md) (N5)): mean and largest minutes from acceptance to binding, $A_k - A^{\mathrm{acc}}_k$ (`mean_pool_time`, `max_pool_time`); the part of the lead time (M8) spent waiting for nesting.

(M8'') Cutoff-buffer shortfall of the orders nested on the measured days (scripted days, 2026-12-01): $\sum_k \mathrm{sh}_k$ of [04](04_workers.md) (O7) on the realized schedule, in minutes (`measured_buffer_shortfall`). The realized schedule is written next to the plan history (`plans/<policy>-<seed>-realized.jsonl`), so metrics such as machine hours per day can be computed later without a rerun.

(M9) Bottleneck load (experiment runner): the largest share of the realized makespan that one machine is busy, $\max_m \sum_{o : \hat m(o) = m} (\hat C_o - \hat S_o) / \hat C_{\max}$, around the clock (machines may run at night); a rough load indicator for comparing load levels, not a utilization within the shifts.

(M10) Plan metrics (plan history, 2026-11-16, user): for every plan the factory receives (start plan, repairs, reschedulings), with $\mathcal{O}^{\mathrm{pl}}$ its operations, $\bar C_k = \max_{o \in \mathcal{O}_k \cap \mathcal{O}^{\mathrm{pl}}} \bar C_o$ over the orders with operations in it ($\mathcal{K}^{\mathrm{pl}}$; orders not yet arrived do not count): planned makespan $\max_{o \in \mathcal{O}^{\mathrm{pl}}} \bar C_o$, total tardiness $\sum_{k \in \mathcal{K}^{\mathrm{pl}}} \max(0, \bar C_k - d_k)$, and with a calendar the missed cutoffs (as `tardy_days`) and the overtime (as in the worker metrics (M7), on the plan). Plans from CP-SAT, the GA and MCTS also carry the planner's report (`planner.last`): for CP-SAT status, value per level, bound, hint completion, for the GA generations, evaluations, value, for MCTS evaluations, decisions, value, rollout rule; all three report whether the wall clock stopped it (`wall_limited`). In the run row: $N^{\mathrm{res},\mathrm{wall}} \le N^{\mathrm{res}}$, the complete reschedulings stopped by the wall clock (`wall_limited_reschedulings`), and `start_wall_limited` for the start plan.

(M11) Near-term changes (2026-12-20, for the ablation of the rescheduling policy; own definition). For a complete rescheduling
at $t$, with the repaired plan $'$ it replaces (at an arrival the current plan, [05](05_rescheduling-frozen-part.md)) and the new plan:
$$\mathcal{O}^{\mathrm{near}}_t = \{o \text{ not started at } t:\ \bar S'_o < t^{\mathrm{fr}}\}, \qquad
\mathcal{O}^{\mathrm{chg}}_t = \{o \in \mathcal{O}^{\mathrm{near}}_t:\ \text{machine, start or a worker differs in the new plan}\}.$$
Reported per run: the number of changes $\sum_t \lvert\mathcal{O}^{\mathrm{chg}}_t\rvert$ and the share
$\sum_t \lvert\mathcal{O}^{\mathrm{chg}}_t\rvert / \sum_t \lvert\mathcal{O}^{\mathrm{near}}_t\rvert$, also by kind. Both, because a policy with fewer
reschedulings can have the same share and far fewer changes. An operation counts once per rescheduling that changes it. The shifts of
the repair do not count. With the frozen horizon the share is small by construction (only what the horizon leaves free can
change), so there it checks the mechanism and is no finding.

(M12) Promises by one rule for every policy (2026-12-20, same purpose): the promise $d^{\mathrm{pr}}_k$ of
[05](05_rescheduling-frozen-part.md) §3 computed from the plans of a run whether or not the policy plans with it, over the measured orders
with a promise: orders missing it, missed cutoffs after it ($\sum_k$ as (O8), on the realized schedule), and the cutoffs between
$d_k$ and $d^{\mathrm{pr}}_k$ where the promise is later than the due date. The last one belongs to it, since a policy with later
promises breaks fewer.

## 4. Objective function

Not affected: the metrics evaluate runs; the planners still minimize the makespan ([01](01_basic-fjsp.md) §4).

## 5. Implementation in code

- `simulation.metrics.run_metrics(ci, plan, result) -> dict`: one flat record per run with the keys `planned_makespan` (makespan of the start plan, $\max_{o} \bar C_o$ over `plan`), `makespan` (M1), `mean_flow_time` (M2), `mean_start_deviation` (M3), `machine_changes` (M4), `repairs`, `reschedulings`, `planner_time` (M5; `accepted_reschedulings` until 2026-11-28, when the change budget was removed); with a calendar `active_makespan` (M1); with arrivals `mean_lead_time`, `arrival_reschedulings` (M8); `wall_limited_reschedulings` (M10) if a REPLAN carries a planner report; with due dates `total_tardiness`, `tardy_orders`, `max_lateness` and, with a calendar, `tardy_days` (M6); with workers the (M7) keys. The due-date keys are left out for instances without due dates, so that the rows of one experiment have the same columns (one CSV per instance set); rows of different policies can still differ (e.g. `wall_limited_reschedulings`). `plan` is the start plan, `result` the `ExecutionResult` of `simulation.control.rescheduling.execute`.
- `simulation.metrics.plan_metrics(ci, plan) -> dict` (M10): for every plan of the plan history, stored in its record under `"metrics"` (`control/rescheduling.py`, `execute`). Keys `makespan` (not `planned_makespan`; that is the run-row key for the start plan), `total_tardiness`, and with a calendar `tardy_days` and `overtime`. Orders without operations in the plan do not count.
- **Worker metrics (M7)** (instances with workers, [04](04_workers.md)): keys `overstay` (sum of the OVERSTAY minutes of the factory log), `swaps` (number of SWAP records); with a work calendar in addition `overtime`, `overruns`, `break_postponement`, `break_spread`, computed from the realized share intervals (`check.feasibility.worker_intervals`, realized share lengths) and the realized breaks (`ExecutionResult.breaks`). Hand values (`tests/test_worker_snapshot_metrics.py`): packaging 19:00–19:40 → overtime 130, 1 overrun; A's break at 12:20, B's at 12:00 → postponement 20, spread 20; one swap; one-worker oven removal 3 minutes late → overstay 3; without disturbance all 0.
- **Run row of the experiment runner** (`experiment.run_one`): the columns `config`, `config_hash`, `commit`, `host`, `policy`, `seed`, `orders`, `operations`, `start_status`, `start_levels`, `start_bound`, `start_wall_limited`, `wall_time` (seconds of the whole run, planner and DES), `bottleneck_load` (M9), then the `run_metrics` keys, with the release during the run `mean_pool_time`, `max_pool_time` (M8'), and with scripted days (`experiment.measured`, over the orders nested between the first and last measured day): `measured_orders` (their number), `measured_tardy` (those that miss at least one cutoff), `measured_tardy_days` (missed cutoffs, summed), `measured_lead_time` (mean minutes from acceptance to completion, rounded to one decimal), `measured_buffer_shortfall` (M8''), and with the stability rule `measured_broken_promises` (orders whose next shipping cutoff after their completion lies after the promise given for them, [33](33_order-release-interface.md)).
- (M11) `simulation.metrics.near_term_changes(before, after, started, until)`; test `test_near_term_changes_by_hand`.
  Since 2026-12-21 every run records it: `control/rescheduling.py` `_reschedule` writes it into each REPLAN decision
  and plan-history record (`near_term`), and `run_metrics` sums it into the row keys `near_term_*` and
  `near_term_share` (test `test_every_rescheduling_records_its_near_term_changes`); `scripts/run_ablation.py` keeps its
  own recorder for (M12). (M12) and the
  sums of (M11) come from `scripts/run_ablation.py`, whose recorder wraps `_reschedule` (the plan history holds repair and
  rescheduling of one time point as one change): row keys `near_term_near`, `near_term_changed`, `near_term_changed_machine`,
  `near_term_changed_start`, `near_term_changed_workers`, `near_term_share`, `promise_tardy`, `promise_tardy_days`,
  `promise_days_after_due`; per rescheduling `stability/<policy>-<seed>.jsonl`. With `stable` the script checks `promise_tardy` against
  `measured_broken_promises`.
- The planner time is measured in `_reschedule` around the planner call (`time.perf_counter`) and stored in each `REPLAN` record as `planner_time`. It is the only non-deterministic value of a run.
- `simulation.io.json_loader.write_csv(rows, path)`: results as CSV, one row per run; the columns are the keys of the first row. `experiment.merge` takes the union of the keys of all rows of a configuration (in task order) and fills a missing key with an empty cell, because columns can differ by policy.
- Tests (`tests/test_metrics.py`), hand-computed on the toy plan (releases A 0, B 2, C 4):
  - no disturbance: makespan 11, order ends 8, 11, 10, $\bar F = (8 + 9 + 6)/3 = 23/3$, $D_S = 0$;
  - a3 takes 8 instead of 2, repair only: makespan 16, $\bar F = (14 + 14 + 6)/3 = 34/3$, b4 starts at 14 instead of 9, $D_S = 5/9$, $N^{\mathrm{rep}} = 6$;
  - same with rescheduling ($\delta_C = 2$, rule SPT): b4 on M2 $[11, 14)$, makespan 14, $\bar F = 32/3$, $D_S = 2/9$, $N^{\mathrm{mc}} = 1$, $N^{\mathrm{res}} = 1$.

**First results** (notebook `04_rescheduling`, mk01, 10 scenarios, best dispatching plan as start plan, $\sigma = 0.3$ with start offsets $q = 0.5$, $a = b = 5$; own computation, one run):

| policy | $\hat C_{\max}$ | $\bar F$ | $D_S$ | $N^{\mathrm{mc}}$ | $N^{\mathrm{res}}$ |
|---|---|---|---|---|---|
| no planning tool | 58.7 | 39.3 | 6.9 | 0 | 0 |
| repair only | 58.7 | 39.2 | 7.0 | 0 | 0 |
| rule SPT + ECT, $\delta_C = 2$, $\delta_S = 10$ | 55.0 | 37.2 | 5.7 | 5.2 | 5.7 |
| CP-SAT, $\delta_C = 2$, $\delta_S = 10$ | 51.7 | 40.6 | 8.1 | 8.1 | 6.1 |
| CP-SAT, $\delta_C = 0$ | 50.0 | 40.6 | 8.6 | 8.9 | 21.0 |
| CP-SAT $\kappa = 5$, $\delta_C = 0$ (historical: the change budget $\kappa$ was removed on 2026-11-28, protocol (139)) | 50.3 | 40.2 | 8.1 | 8.2 | 21.3 |

CP-SAT, which minimizes the makespan only, has the lowest makespan but a higher mean flow time and more machine changes than the rule planner. The budget $\kappa$ limited changes per rescheduling, not per run, so $N^{\mathrm{mc}}$ over a run was barely lower.

## 6. Assumptions and open points

- Due dates are generated ([06](06_due-dates.md)); which delivery dates the company actually has is still to be clarified.
- No sequence-deviation measure yet. Wu et al. (1993, `TLCUQTJ9`, p. 4) define two deviations of a new schedule: $D_o$, the total absolute deviation of the start times from the original schedule (our $D_S$ up to the factor $1/|\mathcal{O}|$), and $D_s$, called sequence deviation, which is the total absolute deviation of the start times from the **right-shift schedule** (original sequence kept, operations pushed right; "jobs" in Wu et al.). So their sequence deviation is not a count of swapped pairs but a start-time deviation against the plan that keeps the sequence. Our analogue: the start deviation of a policy's realized schedule from the run with repair only on the same scenario (a comparison of two runs, not a single-run metric); to be added if needed.
- Candidate set of stability measures from Shiau, Chen & Fan (2026, `F5VQRD7Z`, preprint, pp. 11–12): (i) start-time shift (mean, maximum, sum), (ii) share of moved operations with a tolerance, (iii) machine changes, (iv) **sequence similarity per machine as Kendall's concordance** of the pairs of operations kept on the same machine (in per cent; original Kendall 1938 not in the library), (v) changes inside the frozen window; aggregated into a stability score in [0, 100] with weights 0.35 / 0.25 / 0.15 / 0.15 / 0.10 chosen by the authors (no calibration). (iv) is a concrete sequence-deviation measure for single runs; (i) and (iii) correspond to $D_S$ and $N^{\mathrm{mc}}$.
- Stability is measured only for the realized schedule against the start plan, not between successive plan revisions (e.g. the average absolute change of start and completion times per revision, Cowling & Johansson, cited in Vieira et al., 2003, p. 46; original not in the library).
- $D_S$ averages over all operations, including those that did not move; a robust alternative (share of operations that moved, maximum deviation) can be added if the distribution matters.
- Machine utilization is not computed; the bottleneck load (M9) is only a rough indicator.

## 7. Sources

- Classification efficiency / stability / cost; stability as number of revisions; deviation from the initial schedule: Vieira et al. (2003), pp. 46–47.
- Start-time and sequence deviation as stability measures: Wu et al. (1993), p. 4; Ouelhadj & Petrovic (2009), p. 418.
- Number of rescheduling activities as surrogate for shop-floor disruption: Aytug et al. (2005), p. 97.
- Deviation of operation start times as stability criterion in the FJSP: Dauzère-Pérès et al. (2024), p. 415.
- Own: machine changes as separate measure, flow time from order release, the run record.

## 8. Change log

| Date | Commit | Change |
|---|---|---|
| 2026-10-30 | 17d05a8–28ac70f | First version: M1–M5, planner time in the decision log, CSV output. |
| 2026-10-30 | 17d05a8–28ac70f | Definition of the sequence deviation of Wu et al. (1993) read and recorded. |
| 2026-10-30 | 17d05a8–28ac70f | M6 due-date metrics (total tardiness, tardy orders, maximum lateness); test with hand values (a3 overrun, due dates 10/11/10: lateness 4, 5, 0). |
| 2026-10-30 | 17d05a8–28ac70f | Stability measures of Shiau et al. (2026) recorded as candidates (Kendall concordance for sequences). |
| 2026-11-06 | 78e228d | M7 worker metrics: overstay, swaps; with a calendar overtime, overruns, break postponement and spread; hand values in `tests/test_worker_snapshot_metrics.py`. |
| 2026-11-08 | ef6f798 | Break start written $\mathrm{br}_{w,d}$ (renamed from $b_{w,d}$, [notation](notation.md)). |
| 2026-11-09 | ef6f798 | Symbols renamed (protocol 2026-11-09 (24)): worker $z$, day $\nu$ in M7; machine changes $D_M$ → $N_M$ (a count, like $N_R$, $N_C$, $N_A$; $D$ stays for deviations). |
| 2026-11-09 | 7274636 | Maximum overtime written $\overline{\mathrm{ot}}$ (missed in the rename). |
| 2026-11-10 | 1580102 | M1: `active_makespan` (activity clock, (O6) of [04](04_workers.md)) for instances with a calendar. |
| 2026-11-13 | ef52b1e | With arrivals: (M3), (M4) over the start-plan operations; lead time from the acceptance and arrival reschedulings (then numbered (M7)), bottleneck load (then (M8)); both renumbered on 2026-11-16, see below. |
| 2026-11-16 | ca7081a | (M10) plan metrics; lead time and bottleneck load renumbered (M8), (M9): M7 already named the worker metrics per plan of the history; CP-SAT report per rescheduling; $N_C^{\mathrm{wall}}$. |
| 2026-11-18 | 530e309 | (M8') pool time of the runner with the release during the run. |
| 2026-11-28 | 5298a3a | `accepted_reschedulings` removed with the change budget (user). |
| 2026-12-01 | 962075c | (M8'') cutoff-buffer shortfall of the measured orders; realized schedule written per run. |
| 2026-12-08 | f490ffe | Consistency pass (review/math-2026-12-07): $N_A$ and the change budget marked removed (2026-11-28); (M5) before (M6); (M7) worker metrics defined in §3; (M6) `tardy_days`; code mapping of `plan_metrics` and of the run row (`measured_*`, `wall_time`, `tardy_days`), `write_csv`/`merge` column behaviour; planner report of GA and MCTS; stale tardiness sentence, "(below)", loose "job", hashes and row order of this log. |
| 2026-12-08 | f490ffe | Symbol and term decisions (user 2026-12-08): counts $N_R$, $N_C$, $N_M$, $N_C^{\mathrm{wall}}$, $N_C^{\mathrm{arr}}$ → $N^{\mathrm{rep}}$, $N^{\mathrm{res}}$, $N^{\mathrm{mc}}$, $N^{\mathrm{res},\mathrm{wall}}$, $N^{\mathrm{res},\mathrm{arr}}$ (the labels $R$, $C$, $M$ clashed with run, completion, machine; the rows of 2026-11-09 and 2026-11-16 keep the old names; code keys unchanged); (M8) 'nesting batch' → package. $N_A$ stays as the historical name of the removed count. (M10): plan written $\mathcal{O}^{\mathrm{pl}}$ (set of its operations), orders $\mathcal{K}^{\mathrm{pl}}$, no longer $\pi$, $\mathcal{K}_\pi$ (user 2026-12-08). |
| 2026-12-20 | 80a3ed3, b035ccf | (M11) near-term changes, (M12) promises by one rule, for the ablation of the rescheduling policy (protocol (246)). |
