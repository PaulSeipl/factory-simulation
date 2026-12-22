# Rerun after `main2-*`: limits and bugs addressed

Status 2026-12-22, work in progress. This file lists what the next runs change against the finished `main2-*` runs, so
that the thesis can be written on the old rows and adapted in one pass. The details stay in the component files and in
the protocol; they carry the marker **[rerun Rn]** with the number used here. **Update the status column when a change
is committed and when its rows exist.**

Status values: *planned* (decided, no finished code), *implemented* (code and tests exist, not committed), *done*
(committed and rows complete).

## 1. Which `main2-*` rows are still valid

| Rows | Use in the thesis |
|---|---|
| three undisturbed configurations, `ga`, `ga-phantoms` and the rules | valid (R1–R4 do not occur there, and without repairs R5 cannot fire: 0 repairs in these rows) |
| three undisturbed configurations, `cpsat`, `cpsat-phantoms` | provisional: the CP-SAT fix (R1, R2) changes the start plan at arrivals, and in a first check most arrival calls gave another plan (for `cpsat-phantoms` expected, not checked); up to 30 runs to repeat |
| load 95, `main2-rule-*` (SPT + ECT) | valid for the old triggers; to be rerun because of R5 |
| load 95, `cpsat`, `cpsat-phantoms`, `cpsat-ga`, `cpsat-phantoms-ga` | provisional (R1, R2, with the GA also R3) |
| load 95, `ga`, `ga-phantoms` | provisional (R3, R4) |
| `main2-ga30-*` (10 of 20 runs) | provisional (R3) |

All of main2 is rerun (user 2026-12-21) under new names, `main3-*` (`scripts/make_main_experiments.py`,
`RERUN_PREFIX`), so its rows never overwrite or mix with the `main2*` rows, which are only for the draft of the thesis.
`main3-*` holds the planner policies without `rule`; the rule baselines are `main3-rule-*` (SPT + ECT) and
`main3-edd-*` (EDD + ECT), with their own start plan (R6, R7). Under disturbance every policy has the tardiness trigger
at 0 (R5) and the GA policies 30 s after a disturbance (R4); `main2-ga30-*` is not rerun.

## 2. What the new runs address

| No. | Kind | `main2-*` | New runs | Affects (load 95) | Status | Source |
|---|---|---|---|---|---|---|
| R1 | bug | If CP-SAT finds no solution on its first level in time, the completed feasible plan of the hint is dropped and SPT + ECT plans instead: 36–43 % of the calls after a disturbance of `cpsat` and `cpsat-phantoms`, 23–38 % of their arrival calls, 3–15 % of the arrival calls of the two mixed policies | "CP-SAT with EDD start": every call starts from the better of the current plan (if feasible) and EDD + ECT and returns it unless CP-SAT finds a strictly better one; the log shows the source and whether CP-SAT improved it | all policies with CP-SAT calls, also undisturbed | committed on main (`b89bcf2`, `77931c5`, merged as `02bc657`), rerun pending | protocol (235), [12](12_cp-sat.md) |
| R2 | limit | At an arrival the hint of CP-SAT comes from a plan that was not repaired; it did not fit the state in 134 of 752 calls, so R1 alone does not help there | as R1; new orders are placed around the current plan | arrival calls with CP-SAT, also undisturbed | committed on main (`b89bcf2`, `77931c5`, merged as `02bc657`), rerun pending | review of 2026-12-20, [12](12_cp-sat.md) |
| R3 | limit | The GA compares only with its own rebuild of the repaired plan, which loses planned overtime, waiting and the split of s-batches; its result was worse than the plan it was given in 14 of 114 checked calls, with more tardiness in 7 | after a disturbance the GA keeps the repaired plan if it finds nothing better | `ga`, `ga-phantoms`, `cpsat-ga`, `cpsat-phantoms-ga` | committed on main (`80a3ed3`), rerun pending | protocol (236), [14](14_genetic-algorithm.md) §3b |
| R4 | configuration error | After a disturbance `ga` and `ga-phantoms` had 60 s per call, the other policies 30 s | the same limit for all | `ga`, `ga-phantoms` | committed on main (`main3-*-load95`, `8d46244`), rerun pending | protocol (232), (233), [14](14_genetic-algorithm.md) §3b |
| R5 | limit | No trigger measures tardiness. The buffer trigger ignores an order once it is late, so an order with at most 60 min of buffer, or one that jumps over the cutoff in one step, becomes late without a rescheduling: at least 3–7 times per run, usually followed by another trigger within 20–80 min (median per policy) | a trigger when the repair raises the tardiness of an order against the last complete plan (`max_tardiness_increase`) | every policy, the rules included | committed on main (`80a3ed3`), in every `main3-*-load95` (`8d46244`), rerun pending | protocol (237), (238), [05](05_rescheduling-frozen-part.md) §3 |
| R6 | missing baseline | SPT + ECT ignores due dates and is a weak reference | EDD + ECT as a second rule (`main2-edd-*`). First check on daily-load95, 5 seeds: 154 tardy days and 358 min overtime, against 217 and 392 for SPT | new rows | committed on main (`80a3ed3`; `main3-edd-*`, `8d46244`), rerun pending | protocol (235), (236), [07](07_order-arrivals.md) §5 |
| R7 | limit | The start plan of `rule` came from CP-SAT with 8 workers, so its rows did not repeat | the rules also make the start plan (`main2-rule-*`, `main2-edd-*`) | `rule` | done for `main2-rule-*`, `main3-rule-*` and `main3-edd-*` pending | protocol (220), (229) |
| R8 | limit | The load 95 tables mix the commits `ee2dac6` and `11c8523` | one commit for all rows of a table | all | all of `main3-*` on `0792dcf` (protocol (282)), rerun pending | protocol (220) |
| R9 | design choice | The frozen horizon fixed everything planned to start before the same time on the next working day | half a shift within the current one, at least 30 min, none outside the regular shift; a full oven run is fixed whole, one below capacity stays open; $t^{\mathrm{fr}}$ is now a policy parameter of the model (user 2026-12-21) | every policy of all 12 `main2*` configurations (`frozen_horizon: "half_shift"`); ablation and o12 sweep keep `day` | committed on main (`afe1204`, `701c704`), rerun pending | [05](05_rescheduling-frozen-part.md) §6 |
| R10 | limit | Presolve probing took a CP-SAT level's whole share on calls of 1000 or more operations, so CP-SAT returned its start plan unchanged in 14 of 15 such calls | no probing in the level solves; the hint completion keeps it; on 20 captured calls every call then improved its start plan (user 2026-12-21) | every CP-SAT call | committed on main (`77931c5`), rerun pending | [12](12_cp-sat.md) §6, `results/cpsat-presolve/` |
| R11 | missing metric | Near-term changes (M11) only in the ablation's recorder; planner time only summed; calls that keep the plan missing from the plan history | every run records (M11) per REPLAN and sums it in the row; `plans/<policy>-<seed>-decisions.jsonl` holds every repair and rescheduling with its planner time (user 2026-12-21) | all runs | committed on main (`212e061`, `b1c0e58`), rerun pending | [23](23_metrics.md) |
| R12 | bug | The dispatcher (rules, GA decoder, EDD start plan of CP-SAT) treated a machine as free only after the end of its last frozen operation (`planners/dispatching.py`, `machine_free`; "machines stay append-only" in [11](11_dispatching-rules.md) §3, a decision of 2026-11-06 made before the frozen horizon existed). Gaps in front of or between frozen operations stayed empty, although (C7$^h$) allows them and the CP-SAT model can use them, so the planners did not implement the same model. Effect on the stored load 95 calls (one-day horizon): the plan changes in 29 of 155 calls; planned objective better/worse/equal: random GA decodes 38/37/12, EDD + ECT 10/17/2. So it is very likely not the main cause of the cost of the stability rule (protocol (263), (264), corrected) | a machine accepts an operation in such a gap when it fits whole, with its blocked run span, p-batch, s-batch and worker shares. Literature: frozen operations as machine unavailability windows and the rest planned around them (Shiau et al. 2026, `F5VQRD7Z`, p. 11, preprint), "the other jobs have to be scheduled around the frozen jobs" (Pinedo 2022, `5Y6PACF8`, PDF p. 493) | rules, `ga`, `ga-phantoms`, the GA calls of the mixed variants and CP-SAT's EDD start plan | committed on main (`a5854d8`), rerun pending; 2211 tests, 620 plans checker-clean, decoder about 1.1x slower; in the rerun for the same model in every planner, not for performance (user 2026-12-21: "Ja, Dispatcher-Korrektur aufnehmen") | protocol (263), (264) |
| R13 | inconsistency | CP-SAT starts from the current plan with the new orders placed around it, the GA only after a disturbance; at an arrival the GA re-encoded the bare current plan, which loses waiting and overtime and ranks the new operations last | the GA computes `repaired_plan` in every call, starts from it and keeps it unless it finds a strictly better plan; missing operations are also placed by a 2 s GA run with the current plan held fixed, the better placement counts, as CP-SAT's hint completion (user 2026-12-21) | `ga`, `ga-phantoms` and the GA calls of the mixed variants, also undisturbed | committed on main (`ad90573`), rerun pending | protocol (265), [14](14_genetic-algorithm.md) §3b |

Without a new run: overtime is summed over the whole run, tardy days only over the measured orders. Overtime can be
computed afterwards for the measured days from the stored plans (*planned*, review of 2026-12-20).

## 3. What stays a limit

The new runs do not change these points; the thesis has to name them.

- CP-SAT with 8 workers is not reproducible, so policies with CP-SAT vary from run to run (protocol (220)).
- Five seeds: small differences such as 139 against 146 tardy days carry no conclusion.
- The objective (O11) is lexicographic: one tardy day less justifies any overtime within the daily limit. This drives
  the high overtime of the GA policies ([06](06_due-dates.md)).
- At load 95 "CP-SAT with EDD start" often returns plain EDD: of 14 checked calls after a disturbance (30 s) CP-SAT
  improved 3, all with 550 to 867 operations, and none of the 11 from 1001 operations on. Chapter 7 has to give the
  share from the new rows.
- The start plan at time 0 of every planner variant (CP-SAT and GA alike, no `start` set) comes from `solve` without a
  hint and without the EDD plan (`experiment.py`, start plan branch); "CP-SAT with EDD start" (R1) applies only to the
  reschedulings. If CP-SAT finds no start plan, the run stops with a `RuntimeError`; in all 145 `main2-*` runs it found
  one (51 OPTIMAL, 94 FEASIBLE at the time limit). The start plan also differs from the ablation's EDD start plan and,
  with 8 threads, from run to run. Stays as it is (user 2026-12-21: "Ja, so lassen und als Grenze nennen").
- The GA starts from all rule plans, EDD included, so it is not independent of the rules ([14](14_genetic-algorithm.md)).
- At load 95 the phantoms can drop out completely when the workshop is full, e.g. in 6 of 19 arrival calls of
  `ga-phantoms` with seed 102.
- The result rows do not record CP-SAT fallbacks, infeasible hints or calls without phantoms; they have to be counted
  from the plan histories.
- The policies of one seed do not share the start plan, since CP-SAT makes it with 8 threads.
- The buffer trigger can count an order that was late in the last complete plan and is on time again with little buffer
  as a loss, so it may fire although the order improved ([05](05_rescheduling-frozen-part.md) §3).
- A released operation is not held back when a later plan moves its start. At load 95 this concerns 8 to 29 of about
  2010 operations per run, depending on the policy; the effect on tardiness is not measured (protocol (248), (249),
  [13](13_des.md)). Stays as it is (user 2026-12-20).
- `early_finish` and the accumulating overtime tolerance of the repair stay as they are ([05](05_rescheduling-frozen-part.md) §3).
- Whether load 95 exceeds the capacity over 10 measured days is not checked (protocol (188), user decision).

For the runs themselves: the configuration hash does not cover the code, so a rerun under an old configuration name is
skipped without a message as long as the old rows are in the folder. The new runs need new names.

Added logging for chapter 7 (*implemented*, protocol (241), (243), [14](14_genetic-algorithm.md) §3b): per GA call the level values of the best rule plan, of the
first population, of the search result and of the repaired plan. It compares plans within one call and does not show the
effect on the realized tardy days. The `main2-*` rows do not have these values.

## 4. Statements to check when the new rows are in

- Every number of a load 95 row, for all policies, and every ranking between CP-SAT, the GA, the mixed policies and the rules.
- "The GA reduces tardiness": always with the overtime next to it, and against EDD, not only SPT.
- "CP-SAT is worse than the rule": on the old rows this partly measures R1.
- The description of the triggers in 5.1 of the thesis (R5) and of the planner's fallback in chapter 5 (R1, R2).
- The counts in R1, R3 and R5: count again on the new rows.
- How often CP-SAT improves its start plan (`planner.improved`, R1, R10) and how often it starts from EDD (`planner.start`); stability (M11) under the half-shift horizon is not comparable with the one-day horizon (R9).
- Thesis consequences of R12: none for chapter 4, whose model (C15$^h$) already fixes operations and not machines;
  kapitel4.tex l. 851 may add that Shiau et al. plan around frozen operations as machine unavailability windows. The
  ablation (`ablation-daily-load95`, 80a3ed3) ran with the old dispatcher, so its stability arms contain R12; by the
  check above this explains little of the stability effect; say so in chapter 7.
- The ablation is rerun with the fixed dispatcher (user 2026-12-21: "Die Ablation sollte auf jeden Fall nochmal neu
  gelaufen werden, wenn da ein Fehler drinnen ist"); the 80a3ed3 rows are not used for the thesis.
- Chapter 4 defines the frozen horizon with its end $t^{\mathrm{fr}}$ as a parameter of the model and names no time
  (user 2026-12-21: "die Frozen horizon definition in kapitel 4 nicht die Zeit nennen soll, sondern einen parameter. Die
  Zeit wird dann von der config für die Experimente gesetzt"). The value (half a shift, at least 30 min; the one-day
  setting of the old runs) belongs to the experiment chapter, with `frozen_horizon` of the configuration.
- Thesis consequences of R9: kapitel4.tex l. 834 and 837 (horizon to the same minute on the next working day), l. 854 and 858 (comment and "no source found" sentence), C15$^h$ with $t^{\mathrm{fr}}$ as a parameter, anhang-constraints.tex (oven runs), kapitel5.tex sec:policy-stability (the two settings), the experiment chapter (which setting each experiment used); replacement text in the notes of the session "Frozen horizon: half a shift, full p-batches".

## 5. Change log

| Date | Commit | Change |
|---|---|---|
| 2026-12-20 | b035ccf | File created (user: mark and document in `math/` which limits and bugs the new runs address). |
| 2026-12-21 | b035ccf | R1, R2 committed; R9 (half-shift frozen horizon), R10 (no probing in CP-SAT's level solves), R11 (M11 and decisions in every run) added; all of main2 rerun. |
| 2026-12-21 | b035ccf | R12 (machine gaps in the dispatcher); thesis consequences of R12 and line numbers for R9 in §4. |
| 2026-12-21 | b035ccf | Chapter 4: frozen horizon end as a parameter, value from the configuration; ablation rerun with the fixed dispatcher (user). |
| 2026-12-21 | b035ccf | R12 corrected: small effect, not the main cause of the stability cost; in the rerun for model consistency (user). |
| 2026-12-21 | b035ccf | Limit: start plan without EDD hint or fallback (user). |
| 2026-12-22 | (this commit) | Status of R3–R8, R12, R13 after the commits and the submission of `main3-*` (protocol (282), (299)). |
