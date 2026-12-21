# 05 Rescheduling and frozen part

## 1. Prose description

In production the plan is executed under disturbances: operations take longer or shorter than planned, and workers start them earlier or later. The plan therefore has to be adapted during execution. The thesis follows the **predictive-reactive** strategy: a plan is generated in advance and revised when events occur. Completely reactive scheduling (no plan, rules decide on the fly) and robust pro-active scheduling (a plan that absorbs disturbances in advance) are the other two strategies named in the literature (Li et al., 2021, PDF p. 5; Dauzère-Pérès et al., 2024, p. 415; Ouelhadj & Petrovic, 2009, pp. 419–420).

Two kinds of revision are distinguished; the split into schedule repair and complete rescheduling is that of Ouelhadj & Petrovic (2009, p. 419), who cite Vieira et al. (2003) among their sources for it:

- **Schedule repair:** a local adjustment of the current plan; cheap, and the plan stays stable (Ouelhadj & Petrovic, 2009, p. 419). Right-shift rescheduling postpones remaining operations by the time needed to make the schedule feasible again (Vieira et al., 2003, p. 54); it only postpones, the left shift of this thesis is own.
- **Complete rescheduling:** all operations not yet processed are scheduled anew; Vieira et al. (2003, p. 55) call it "regeneration" and count it among the repair methods (pp. 54, 58), so their term "repair" is wider than ours. Pinedo (2022, p. 494) warns that a plan generated from scratch may differ completely from the original one and cause confusion on the shop floor; minor disruptions may need only a simple change, major ones substantial changes.

**Policy of the thesis (version 1):** at every event the plan is repaired (cheap); only if the repair causes a substantial change is a complete rescheduling triggered. This is a variant of the hybrid policy, which reschedules periodically and additionally when special events occur (Vieira et al., 2003, pp. 51–52 **[uncertain: page]**; Ouelhadj & Petrovic, 2009, p. 420); here exceptions are detected by thresholds on the effect of the repair instead of by event type. Implemented: the repair, all triggers below and the complete rescheduling with dispatching rules, CP-SAT (`cpsat_planner`), the GA (`ga_planner`) and MCTS (`mcts_planner`).

**Roles.** The DES is the factory: it executes the plan it receives, under the disturbances of the scenario, and decides nothing. Repair and complete rescheduling are done by the **planning tool** (the application layer between planner and MES), which observes the factory only through the snapshot and sends it a new plan. Terminology (binding, [terminology.md](terminology.md)): **repair** = shift repair (left/right shift, machine assignment and order per machine unchanged; "schedule repair" in Ouelhadj & Petrovic, 2009, p. 419; Vieira et al., 2003, count right shift as one repair method); **complete rescheduling** = a planner generates a new plan for all operations not yet started ("regeneration" in Vieira et al., 2003, p. 55).

The **frozen part** of the factory at time $t$ consists of the operations that have already started (finished or running). They cannot be changed by any revision of the plan. The operations of a started machine run (load, [03](03_carriers.md)) that have not started yet are not frozen in time: they are bound to the run's machine and continue back to back on it (C8, C9), and the planner places them (`simulation.sim.snapshot` freezes only started operations).

## 2. Sets, parameters, variables

New symbols, registered in [notation.md](notation.md):

- $t$: current time (rescheduling point)
- $\bar S_o, \bar C_o$: start and completion of $o$ in the **current plan** (the plan last sent to the MES), $\bar C_o = \bar S_o + p_{o,\bar m(o)}$ for operations not started
- $\bar S'_o, \bar C'_o$: start and completion of $o$ in the **repaired plan**
- $\operatorname{bl}(o)$: blockers of $o$: its predecessors $\operatorname{pred}(o)$ and the operation $\operatorname{prev}(o)$ planned directly before it on $\bar m(o)$; $\operatorname{bl}(\eta)$: blocker shares of a share $\eta$ on its worker (§3, with workers)
- $E_{o'}$, $E_\eta$: known end of a blocker operation or share at $t$
- $\tilde C_o$: expected completion of a running operation ([13](13_des.md))

## 3. Constraints and repair rule

Every revised plan must satisfy, in addition to the other constraints of the feasibility checker (C0–C5 and C8–C15, [01](01_basic-fjsp.md) §5):

(C6) No operation that has not started is planned before the current time.
$$\bar S'_o \ge t \qquad \forall o \text{ not started at } t$$

(C7) The frozen part is unchanged: finished operations keep their realized times, running operations their machine, realized start and expected end (the forced end in case of C7$^o$), and the batch id and the workers of the started shares stay (`frozen_changed` in `check/feasibility.py`).
$$\bar S'_o = \hat S_o,\quad \bar C'_o = \hat C_o \text{ (finished) or } \tilde C_o \text{ (running)},\quad \bar m'(o) = \bar m(o) \text{ for } o \notin \mathcal{O}^{\emptyset},\quad \text{batch id and workers of started shares unchanged} \qquad \forall o \text{ started at } t$$
The machine equation holds only for operations with a machine. C2 (the duration equals the planned one) is not checked for frozen operations: they carry realized or expected times, so a running overrun is no violation.

With workers and a calendar, C6 and C7 also hold for breaks (C6$^b$, C7$^b$), and a forced postponement past the
break window is allowed (C14$^f$); a running operation whose removal has not started may end later only as a
forced overstay (C7$^o$); see [04](04_workers.md) §3.

**Shift repair.** Machine and order per machine stay as planned. Known end of a blocker:
$$E_{o'} = \begin{cases} \hat C_{o'} & o' \text{ finished} \\ \tilde C_{o'} = \max(\hat S_{o'} + p_{o',\bar m(o')},\ t+1) & o' \text{ running} \\ \bar C'_{o'} & o' \text{ not started (already repaired)} \end{cases}$$
Here $p_{o',\bar m(o')}$ is the planned duration (for an s-batch member the batch's length, for an operation without machine $p_{o'}$). Two cases of a running operation with a removal share (suffix, [04](04_workers.md); `sim/snapshot.py`) change $\tilde C$ in the formula above: (a) removal not started: $t + 1$ is replaced by $t + a^{\mathrm{suf}}_{o'}$, so the expected end is at least $t$ plus the removal's length; (b) removal started late (after the planned end of the machine part): $\tilde C_{o'}$ is at least the start of the removal plus $a^{\mathrm{suf}}_{o'}$.

For every operation not started, in the order of $\bar S_o$ (a feasible plan lists blockers first):
$$\beta_o = \max\big(r_{k(o)},\ \max_{o' \in \operatorname{bl}(o)} \bar C_{o'}\big) \quad \text{(old block)}, \qquad \beta'_o = \max\big(t,\ r_{k(o)},\ \max_{o' \in \operatorname{bl}(o)} E_{o'}\big) \quad \text{(new block)}$$
$$\bar S'_o = \begin{cases} \beta'_o & \text{if } \bar S_o = \beta_o \quad \text{(tight: moves with its blocker, earlier or later)} \\ \max(\bar S_o,\ \beta'_o) & \text{otherwise (gap: kept unless the blocker now ends later)} \end{cases}, \qquad \bar C'_o = \bar S'_o + p_{o,\bar m(o)}$$

Consequences:

- Without any deviation $\beta'_o = \beta_o$ and the plan is unchanged; gaps in the plan (e.g. of a CP-SAT plan) are kept. This keeps the zero-disturbance test valid.
- An early finish pulls only the operations forward that were waiting for it (left shift); a late finish pushes them back (right shift).
- C6 holds since $\beta'_o \ge t$; C7 holds since started operations are not touched; C3–C5 hold for the planned durations by construction.
- A p-batch (operations of a p-batch step with the same machine and planned start, [03](03_carriers.md)) and an s-batch (the members with the same batch id, [08](08_serial-batches.md)) move as one: within the batch nobody waits for a fellow member, and all members start at the latest start any of them needs. Every member of an s-batch gets the batch's length (setup once plus each member without it, `s_batch_length`, C15 of [08](08_serial-batches.md)) instead of its own $p_{o,m}$ (`planned_durations`, `planned_batches` with the plan's batch id).
- The repair uses only the snapshot information (realized past, starts of running operations, planned durations), never the scenario.

**With workers** ([04](04_workers.md)). Workers and the order of the shares per worker stay as planned, like machines. Operations without machine have no $\operatorname{prev}(o)$ and the fixed duration $p_o$. A share $\eta \in \mathcal{A}_o$ of worker $z$ has the blockers $\operatorname{bl}(\eta)$: the share planned directly before it on $z$ that belongs to another operation, and the nearest earlier one on $z$ of an operation not started (a frozen share may end out of the planned order; for the not started ones the order is transitive). A not started p-batch or s-batch counts once. With the share's offset $\underline{I}_\eta - \bar S_o$ (constant, since the duration is), the blocks become
$$\beta_o = \max\Big(r_{k(o)},\ \max_{o' \in \operatorname{bl}(o)} \bar C_{o'},\ \max_{\eta \in \mathcal{A}_o,\ \eta' \in \operatorname{bl}(\eta)} \big(\overline{I}_{\eta'} - (\underline{I}_\eta - \bar S_o)\big)\Big), \qquad \beta'_o = \max\Big(t,\ r_{k(o)},\ \max_{o' \in \operatorname{bl}(o)} E_{o'},\ \max_{\eta \in \mathcal{A}_o,\ \eta' \in \operatorname{bl}(\eta)} \big(E_{\eta'} - (\underline{I}_\eta - \bar S_o)\big)\Big)$$
with $\overline{I}_{\eta'}$ from the plan (planned share length) and $E_{\eta'}$ the known end of $\eta'$ (frozen: the snapshot's times and share lengths, a running prefix at least until $t+1$; otherwise repaired). The tight/gap rule is unchanged. Then $\bar S'_o$ is the earliest start from the rule's value at which no share of $o$ overlaps a share of a started operation (C12 against the frozen part, e.g. a pending removal).

- A pending removal of a running operation (C7$^o$, [04](04_workers.md) §3) ends at the forced end the checker requires, computed independently in the repair: at $\tilde C_o$ if a qualified worker is free of the frozen part then, otherwise at the earliest time one is. It keeps its planned worker if that one is free then; otherwise the first free qualified worker takes it. This is the only worker change of the repair, forced by the frozen part like the overstay itself (the min in C7$^o$ is over all of $W_o$, so keeping the planned worker could end later than the checker allows). Several pending removals are booked one after another as C7$^o$ orders them (`forced_removals`, 2026-11-11): always the one with the earliest possible start next, ties by the earliest due date, then by operation index, each also clear of the removals booked before it; the members of a p-batch or an s-batch share one. Before, they were booked in snapshot order, which could give the only free worker to a later removal and push an earlier one past the time the checker required (found on an earlier draft of toy-workshop with print and mill removals; covered by `tests/test_competing_removals.py`).
- The share order is acyclic per worker but not across workers: the prefix of $X$ before the suffix of $Y$ on one worker and the prefix of $Y$ before the suffix of $X$ on another is a feasible plan whose blockers form a cycle $X \to Y \to X$. The repair therefore iterates the rule until nothing changes, with passes in the order of $\bar S_o$; all terms are monotone in the blockers' ends, and a feasible plan has no positive cycle. Start values of an operation not yet placed: completion 0 (blocks nobody), start $\bar S_o$, so a prefix blocker ends at $\bar S_o + a^{\mathrm{pre}}_o$ (a suffix blocker at $0$). Without workers the first pass is final (blockers come first), so the result is the one-pass rule as before.
- Trade-off of these start values (own): in a zero-weight cycle (two operations covered completely by prefix and suffix, workers swapped, starting together) each is tight only to the other. Starting from the planned prefix ends nothing moves without a deviation (zero-disturbance test kept; a start from 0 would left-shift both to $t$), but such a cycle is not pulled forward by an early finish upstream either. Test `test_zero_weight_cycle_stays_unchanged`.

**With the calendar** ([04](04_workers.md) §2–3). The repair receives the current breaks (taken ones with their realized start $\widehat{\mathrm{br}}_{z,\nu}$, pending ones with their planned start) and returns breaks with the plan. Machines run at any time; only shares are bound to the calendar.

- **Shares:** after the tight/gap rule and the no-overlap with the frozen part, $\bar S'_o$ is moved to the earliest start from which every share of $o$ lies inside one working day's shift window and outside its worker's break of that day. The window ends at $\max(h^{\mathrm{E}}, \text{end of } z\text{'s last planned share on } \nu)$ per worker $z$ and day $\nu$ (at most $h^{\mathrm{E}} + \overline{\mathrm{ot}}$): the repair creates no overtime, $\mathrm{ot}_{z,\nu}$ never grows, and planned overtime (CP-SAT, Task 4) stays possible, so the zero-disturbance test holds for such plans too. A share that no longer fits before the shift end goes to the next working morning. **Long shares** (2026-11-24, user; found as an endless loop, protocol (90)): the validation admits shares up to the longest share of [04](04_workers.md) (before a break at $h^{\mathrm{B}+}$, or from $\min(h^{\mathrm{B}+}, h^{\mathrm{B}-} + p^{\mathrm{br}})$ into overtime), but with the new break of a day at $h^{\mathrm{B}-}$ and no overtime a day holds only $\max(h^{\mathrm{B}-} - h^{\mathrm{S}}, h^{\mathrm{E}} - h^{\mathrm{B}-} - p^{\mathrm{br}})$ (240 and 270 in the default calendar), so a share of 271 to 390 minutes moved to another day fitted no day. Two rules: (a) **break behind the share**: if a share starting before its worker's pending break would, behind the break, leave the day, the break moves behind the share instead, provided it then starts in the window ($\le h^{\mathrm{B}+}$, C14) and clear of the frozen part; (b) **overtime for a long share**: a share longer than $\max(h^{\mathrm{B}+} - h^{\mathrm{S}}, h^{\mathrm{E}} - h^{\mathrm{B}-} - p^{\mathrm{br}})$ (300) fits no day without overtime and gets the window up to $h^{\mathrm{E}} + \overline{\mathrm{ot}}$, as the DES would start it; the rule "no new overtime" stays for every other share. With both, every share the validation admits fits some day; a share that still fits none (only an instance outside the validation) raises `ValueError` after two weeks instead of looping. Tests `test_a_share_that_fits_before_the_latest_break_moves_the_break_behind_it`, `test_a_share_longer_than_every_part_without_overtime_gets_overtime`, `test_a_share_that_fits_after_the_break_keeps_the_break`, `test_a_share_that_fits_no_day_raises_instead_of_hanging`. **Tight through the calendar** (2026-11-11, user): with a calendar, $o$ counts as tight also if $\bar S_o = \operatorname{fit}_o(\beta_o)$, the earliest start from $\beta_o$ at which its shares lie in the shift and outside the breaks (`fit`): a share the repair moved behind a break or to the next morning moves back with its blocker when that one ends earlier. Before, such a share counted as planned with a gap and stayed (toy-workshop, cutoff-slack start plan, seed 2: k8's QM and B's packings stayed at Tuesday 13:00 after k7's QM ended at 09:19 instead of 10:30, and k3 and k4 missed the cutoff; with the rule both are on time, as without a planning tool). Test `test_a_share_behind_the_break_comes_back_when_its_blocker_ends_early` (o0 10:00–11:50, o1 planned 13:00; o0 ends at 10:55: o1 at 10:55, before 13:00). Remaining case (seed 8): a DES swap gives the blocking share to another worker, the blocker set changes and the share behind the break no longer equals $\operatorname{fit}_o(\beta_o)$, so it stays (kept, user: the repair stays simple; §6). **Option** `ReschedulingPolicy(repair_overtime=True)` (`repair_plan(..., overtime=True)`, user 2026-11-11): the window ends at $h^{\mathrm{E}} + \overline{\mathrm{ot}}$ for every worker and day, the limit the factory itself applies when it starts a share with its planned length ([13](13_des.md)); the repair may then create overtime. Found on toy-workshop, seed 1: k7's QM (A only, planned 150) became ready at 16:28; without the option it went to Tuesday 08:00 and pushed k8 and k4 past Tuesday's cutoff, with it it ran until 18:52 and nothing was late, as without a planning tool. Tests `tests/test_repair_calendar.py` (one worker, o0 16:00–17:00 starting 25 minutes late, o1 30 minutes: Tuesday 08:00 without the option, 17:25 with it; also through `execute`). **Tolerance on planned overtime** (user 2026-12-01; `ReschedulingPolicy(overtime_tolerance=...)`, `repair_plan(..., tolerance=...)`, policy field `overtime_tolerance` of the experiments): on a day on which the plan gives worker $z$ overtime ($e_{z,\nu} > h^{\mathrm{E}}$), the window ends at $\min(e_{z,\nu} + \mathrm{tol}^{\mathrm{ot}},\ h^{\mathrm{E}} + \overline{\mathrm{ot}})$ instead of $e_{z,\nu}$; on a day without planned overtime it stays at $h^{\mathrm{E}}$. The repair still creates no overtime on a day the planner left without, but a slip of a few minutes of the evening's last share no longer sends it to the next morning. Found in the kappa sweep (protocol (152)): complete reschedulings came in cascades, the next one within 5 minutes after 20 of 75 (lexicographic) and 115 of 207 (k5-0-1, seed 2), almost always after a plan with overtime on the same evening and fired by $\Delta S^{\mathrm{off}}$ and $\Delta S^{\mathrm{wk}}$ together (a night run set up in overtime moved to the morning loses its night, its successors move by its length); $\mathrm{tol}^{\mathrm{ot}} = 0$ (default) is the rule above. The main experiments use $\mathrm{tol}^{\mathrm{ot}} = 15$ minutes in every policy (user 2026-12-02, protocol (152), (159)): over seeds 1-3 and both CP-SAT objectives it lowered reschedulings, cascades and tardiness in all six seed pairs and raised the realized overtime 2.3 to 14 times. `repair_overtime=True` is the wider option and contains the tolerance. Tests `test_the_tolerance_extends_planned_overtime` (o0 [16:30, 17:30), o1 [17:30, 18:00), o0 25 minutes late: o1 at 17:55 for $\mathrm{tol}^{\mathrm{ot}} \ge 25$, Tuesday 08:00 below), `test_the_tolerance_creates_no_overtime_on_a_day_without`, `test_the_tolerance_stays_inside_the_window`.
- **Pending breaks** stay at their planned start, unless they are due ($\mathrm{br}_{z,\nu} \le t$, the worker was busy) or clash with the frozen part (a started share or a pending removal): then they start at the earliest time from $\max(\mathrm{br}_{z,\nu}, t)$ clear of it. If that is after the window, the break starts at $\operatorname{free}^{\mathrm{br}}_z(\max(\operatorname{start}(\nu) + h^{\mathrm{B}-}, t))$ instead, the forced postponement of C14$^f$ (also when a pending removal is the cause, user 2026-11-09; test `test_pending_removal_postpones_the_break`: removal at 13:09, worker free from 12:50, break at 13:10). The DES takes breaks after the planning tool's step of a time point, so a due break that is still pending is seen exactly at the end of its worker's frozen share, where $\max(\mathrm{br}_{z,\nu}, t)$ is that end.
- **Owed breaks** (C14): every (worker, day) with a share starting before $h^{\mathrm{B}+}$, frozen or new, gets a break; a missing one is placed where the dispatching rule places it ([11](11_dispatching-rules.md) §3): from $h^{\mathrm{B}-}$ (on the snapshot's day not before $t$) clear of the frozen part. Cases: a share moved to a day without a planned break; a frozen removal planned at 13:00 that starts earlier because its machine part ended early (found in the sweep: C14 without a break on that day before this rule). Shares placed before a new break are placed again (one more round). A break left on a day where no share starts before $h^{\mathrm{B}+}$ any more stays (C14 allows it).
- The pending removal (C7$^o$) uses the shift window with overtime and the taken breaks, as the checker; pending breaks do not block it (they are planner decisions).

**Trigger.** At every repair that changes the plan, three metrics compare the repaired plan with the **anchor** $\bar S^A_o, \bar C^A_o$: the new plan of the last complete rescheduling (it always replaces the repaired plan, see Acceptance below), at first the start plan:
$$\Delta C = \max_o \bar C'_o - \max_o \bar C^A_o \quad \text{(deviation of the projected makespan)}, \qquad \Delta S = \max_{o \in N} |\bar S'_o - \bar S^A_o| \quad \text{(largest start deviation)}$$
$$\Delta S_{\mathrm{mean}} = \frac{1}{|N|} \sum_{o \in N} |\bar S'_o - \bar S^A_o| \quad \text{(mean start deviation)}, \qquad N = \{o \text{ not started}\}$$
A complete rescheduling is triggered if $|\Delta C| > \delta_C$ or $\Delta S > \delta_S$ or $\Delta S_{\mathrm{mean}} > \delta_{S,\mathrm{mean}}$. Each threshold is optional (`None`: that trigger is off), so the max and the mean can be compared in an ablation. Left shifts count as well: a substantial improvement is also a substantial change (direction of the triggers: open, §6).

Why the mean next to the max: the max reacts to a single operation, however many others stay on time; the mean is the average shift an order, worker or carrier planned on these start times has to absorb. The total $\sum_{o \in N} |\bar S'_o - \bar S^A_o|$ (Wu et al., 1993, `TLCUQTJ9`, PDF p. 4: total start time deviation) is not used: it falls over a run since $N$ shrinks, and it grows with the instance, so one threshold would have to depend on $|N|$; the mean is that total divided by $|N|$. The completion of the last operation is already covered by $\Delta C$, so a delay of 3 minutes that pushes 40 operations by 3 minutes each is $\Delta C = 3$, $\Delta S = 3$, $\Delta S_{\mathrm{mean}} \approx 3$, but a sum of 120. Sources for the idea: a trigger when the progress differs from the schedule by more than a limit (Vieira et al., 2003, `H76SDH6L`, PDF p. 13, printed p. 49–50 **[uncertain: page]**), start-time deviation as the stability measure (Wu et al., 1993, `TLCUQTJ9`, PDF p. 2–4, there as an objective, not as a trigger; Shiau et al., 2026, `F5VQRD7Z`, PDF p. 12, mean, max and sum). No source found for the max or the mean as a trigger against an anchor: own design.

**Trigger on the planner's objective.** If the planner optimizes another objective $f$ than the makespan (e.g. total tardiness, [06](06_due-dates.md)), the makespan threshold may fire too late or for the wrong reason. A third metric compares the projected value of $f$:
$$\Delta f = f(\text{repaired plan}) - f(\text{anchor}), \qquad \text{trigger if } |\Delta f| > \delta_f$$
Example (test `test_trigger_on_the_planners_objective`): toy plan, due dates A 10, B 11, C 10, a3 takes 8 instead of 2. At $t = 9$ a3 is expected to end at 10 (A on time), b4 (next on M4) moves to $[10, 12)$ and B becomes 1 late: $\Delta f = 1$ fires with $\delta_f = 0$, while $\Delta C = 1$ does not exceed $\delta_C = 2$ (the makespan trigger fires only at $t = 11$).

**Periodic safety net (hybrid policy).** Independently of the thresholds, a complete rescheduling is triggered at the latest $\delta_t$ minutes after the last one (time of the anchor): at $t \ge t_A + \delta_t$, as long as operations are not started yet. Event-driven triggers plus a periodic one form the hybrid policy (Vieira et al., 2003, pp. 51–55; Ouelhadj & Petrovic, 2009, pp. 419–420). A triggered rescheduling restarts the period. Since the factory may have no event at $t_A + \delta_t$, the planning tool asks the DES for that time point (WAKE event, [13](13_des.md) §3). Examples (tests `test_periodic_safety_net_without_disturbance`, `test_period_restarts_after_a_triggered_rescheduling`): toy plan without disturbance, $\delta_t = 4$: reschedulings at 4 and 8 (b4 starts at 9, nothing to plan after it), CP-SAT keeps all machines; with b1 taking 4 instead of 2 and $\delta_C = 1$: periodic at 4, threshold at 6, periodic at 10 (not 8).

**Early-finish trigger** (2026-11-11, user; own design). The deviation triggers above react to what the repair
changes, and the repair moves an operation earlier only if its planned start was tight: an operation with a gap
keeps its start, so the time an early finish frees goes unused, although a complete rescheduling could lower the
tardiness or the overtime with it. The earliness of the operations completed at $t$,
$$\Delta E = \max_{o:\ \hat C_o = t} \big(\bar C_o - \hat C_o\big)$$
($\bar C_o$ the completion in the current plan), triggers a complete rescheduling if $\Delta E \ge \delta_E$ and the
repaired plan still has $\sum_k T_k > 0$ or $\sum \mathrm{ot} > 0$ (otherwise there is nothing to gain), and not twice
at one time point. It fires also when the repaired plan equals the current one (exactly the case of an unused early
finish). `ReschedulingPolicy(early_finish=δ_E)`, `None` = off. Hand-checked (`tests/test_early_finish_trigger.py`):
one machine, a1 $[0, 10)$, b1 planned with a gap $[20, 30)$, due 15; a1 ends at 5: with $\delta_E = 3$ CP-SAT moves
b1 to 5 (on time, trigger `early_finish` at 5); no rescheduling without the trigger, with $\delta_E = 6$, or with b1
due 40 (nothing to gain). This also answers part of the open point on the direction of the triggers (§6): an
improvement triggers through $\Delta E$ only where there is something to gain.

**Order arrival** ([07](07_order-arrivals.md), 2026-11-12): when the visible instance $\mathcal{K}(t)$ grows, the
tool skips the repair (it cannot place a new order: machines and order per machine stay) and reschedules completely
at once; the result becomes the new anchor; the arrived operations are recorded as `inserted`. Without a planner
an instance with arrivals is rejected (`execute`: "arrivals need a planner"). Following Song et al. 2025
(`999TFMAJ`, PDF p. 14), who reschedule event-driven at every arrival; an insertion that keeps the old operations
fixed is kept for later (design D8, user).

**Triggers in working time** (2026-11-29, user; own design). With a calendar, $\Delta S$ counts calendar minutes:
an operation planned at 16:55 that the repair moves to 08:05 the next morning shifts by about 15 hours, although it
loses only a few minutes of shift time. Two metrics separate the cases:
$$\Delta S^{\mathrm{wk}} = \max_{o \in N} \operatorname{wk}\big(\min(\bar S'_o, \bar S^A_o),\ \max(\bar S'_o, \bar S^A_o)\big), \qquad
\Delta S^{\mathrm{off}} = \max_{o \in N} \big(\operatorname{off}^A(o) - \operatorname{off}'(o)\big),$$
with $\operatorname{wk}(t_1, t_2)$ the minutes of $[t_1, t_2)$ inside the shift $[\text{shift start}, \text{shift end})$ of
working days (overtime and nights not), and $\operatorname{off}(o) = \bar C_o - \bar S_o - \operatorname{wk}(\bar S_o,
\bar C_o)$ the minutes of $o$ outside the shift if no share of $o$ spans it whole (a run whose main part runs
unattended, [04](04_workers.md)), else 0; $A$ the anchor, $'$ the repaired plan. $\Delta S^{\mathrm{wk}}$ is the shift
time an operation loses or gains; $\Delta S^{\mathrm{off}}$ is the unattended time a run loses that it had in the
anchor, typically a mill run that no longer starts before the end of the shift and so loses its night: that machine
time is gone for good, so a smaller threshold applies. Gaining night time is no loss. A complete rescheduling is
triggered if $\Delta S^{\mathrm{wk}} > \delta^{\mathrm{wk}}_S$ or $\Delta S^{\mathrm{off}} > \delta^{\mathrm{off}}_S$;
`ReschedulingPolicy(max_work_shift=δ^wk_S, max_night_loss=δ^off_S)`, both need a calendar (`ValueError` otherwise).
Hand-checked (`tests/test_working_triggers.py`, toy-workers, shift 08:00–17:30): $\operatorname{wk}$ from Monday
16:00 to Tuesday 09:00 is 150; the print (prefix share only) moved from 17:00–18:00 to Tuesday 08:00–09:00 gives
$\Delta S^{\mathrm{wk}} = 30$, $\Delta S^{\mathrm{off}} = 30$; the same move of a packaging (whole share) gives 30 and 0.
**Buffer trigger** (2026-11-29, user; own design). A shrinking buffer before the shipping cutoff should trigger
before it turns into tardiness. The objective trigger on the total shortfall (O7) would fire almost always: the sum
grows with the number of open orders (the argument against the total start deviation above), it counts gains as
well, and an order that misses a cutoff drops its shortfall (it then ships with the next cutoff), so a delay would
look like a gain. The trigger is therefore one-sided and per order, over the orders still on time in the repaired
plan:
$$\Delta\mathrm{buf} = \max_{k:\ C'_k \le d_k} \big(\mathrm{sh}'_k - \mathrm{sh}^A_k\big), \qquad \mathrm{sh}_k = \max\big(0,\ \mathrm{buf} - (d^{\mathrm{ship}}_k - C_k)\big),$$
triggered if $\Delta\mathrm{buf} > \delta_{\mathrm{buf}}$; a late order is left to the other triggers (`early_finish` for a chance to
catch up). `ReschedulingPolicy(max_buffer_loss=δ_buf, buffer=buf)`, both together, $0 < \mathrm{buf} < 1440$, needs a calendar.
Hand-checked (`tests/test_working_triggers.py`, toy-workers, due Monday 12:00, $\mathrm{buf} = 120$): an order end moved from
10:30 to 11:20 gives $\Delta\mathrm{buf} = 80 - 30 = 50$; moved earlier, or late after 12:00, gives 0.

Each REPLAN record lists its triggers (`makespan`, `shift`, `mean_shift`, `work_shift`, `night_loss`, `buffer_loss`, `objective`,
`period`, `early_finish`, `arrival`).

Hand-checked (test `test_mean_shift_trigger_next_to_the_max_shift_trigger`): toy plan, b1 takes 4 instead of 2, repair only (anchor = start plan). At $t = 5$ the operations not started are a3, b2, b3, b4, c1, c2; b2, b3, b4, c2 start 1 later: $\Delta S = 1$, $\Delta S_{\mathrm{mean}} = 4/6$. At $t = 6$ (a3 and c1 start only after the repair) the same four start 2 later: $\Delta S = 2$, $\Delta S_{\mathrm{mean}} = 8/6$. With $\delta_{S,\mathrm{mean}} = 0.5$ the first complete rescheduling is at $t = 5$ (`mean_shift`); with $\delta_S = 1$ it is at $t = 6$ (`shift`).

The anchor is deliberately not the reference (the plan last sent to the MES, which the next repair works on; before 2026-11-28 also the base of the change budget). Measured against the reference, each repair is compared only with the previous repair, and many small deviations never exceed the threshold (drift, observed on mk01: with $\delta_C = 2$ almost no rescheduling while the makespan grew by far more, §5). Measured against the anchor, the deviations add up until a complete rescheduling looks at the plan again. The anchor moves to the new plan after every complete rescheduling (there is no rejection any more), so that the same deviation does not trigger the planner again at every following time point.

Hand-checked (tests `test_small_repairs_add_up_against_the_anchor`, `test_anchor_moves_to_the_plan_of_a_complete_rescheduling`): toy plan (makespan 11), b1 takes 4 instead of 2, $\delta_C = 1$, planner SPT. The repairs at $t = 5$ and $t = 6$ each change the projected makespan by 1; the deviation from the anchor is 1, then 2 > 1, so a complete rescheduling happens at $t = 6$. With b1 taking 5, the rescheduling at $t = 6$ returns a plan with makespan 14; the new plan expects b1 to end at 7; at $t = 7$ b1 is overdue (OVERDUE event, [13](13_des.md) §3) and the repair deviates from the new plan by 1 (against the start plan it would be 4), so no further rescheduling; realized makespan 15.

Overrun without other events (tests `test_overrun_is_seen_every_minute_after_the_planned_end`, `test_overrun_triggers_rescheduling_without_other_events`): a3 planned $[6, 8)$ on M4 takes 8. From $t = 9$ every OVERDUE event moves b4 (next on M4) by one minute; repair alone realizes b4 in $[14, 16)$. With $\delta_C = 2$ the deviation from the anchor reaches 3 at $t = 11$, the rule planner moves b4 to M2 $[11, 14)$, realized makespan 14.

**Complete rescheduling.** The planner receives the snapshot at $t$ (frozen part with realized or expected times, [13](13_des.md) §6) and the repaired plan, and returns a new complete plan. The new plan must satisfy all constraints of the feasibility checker (C0–C15, with C6 and C7 against the snapshot); C2 is not checked for frozen operations, since they carry realized or expected times.

**Acceptance.** The plan of a complete rescheduling always replaces the repaired plan. Until 2026-11-28 a change
budget $\kappa$ (historical symbol, [notation.md](notation.md)) on the number of changed machine assignments could reject it (rules), bound it (CP-SAT) or rank it
(GA, MCTS); it was removed (user): stability is now the frozen horizon (C7$^h$) and the promises (O8) below, the
same for every planner. The number of operations planned before that run on another machine is still recorded
(`changed_assignments`). The projected makespan of the new plan is recorded but is deliberately no acceptance criterion: the makespan is not the only relevant objective (see the observation in section 5).

**Stability in the rolling plan** (user 2026-11-28; outside the planner, so the same for CP-SAT, the GA and the
rules). The near future should not be thrown over, and a real order's delivery date may move earlier, not
later. Two parts:

*Frozen horizon.* Its end $t^{\mathrm{fr}} \ge t$ is a parameter of the model, set by the rescheduling policy at each
complete rescheduling at $t$ ($t^{\mathrm{fr}} = t$: no horizon); the model itself fixes no length (user 2026-12-21).
The fixed set $\mathcal{O}^{\mathrm{fr}}_t$ is the largest set of operations not started with
$\bar S'_o < t^{\mathrm{fr}}$ (also when they end after $t^{\mathrm{fr}}$) such that
- a p-batch run ([03](03_carriers.md) C10) is in it with all its carriers or not at all, and only if the policy fixes
  full runs and the run holds as many carriers as the capacity $c_s$ in the base plan: a run below its capacity stays
  open, so further carriers may join it (a full one can take none);
- every predecessor of a member is started or a member (the dispatcher, and so the GA, plans forward and cannot keep
  a fixed successor of an operation it still plans);
- an s-batch is in it with all its members or not at all (a further member would lengthen it and move what follows).

Under disturbances, found in the experiment runs (2026-11-28): at an arrival the planning tool
does not repair the current plan, so it may no longer fit the snapshot; an operation is fixed only if it still fits
the started part (start at or after $t$, after the expected end of every started predecessor, no overlap with a
started operation's time on its machine, with its workers' started shares or taken breaks), per machine only a
prefix of its sequence is fixed (a run blocks its machine from setup to removal, C9; a free removal must still fit
before the next fixed operation), and a planned break is kept only if it fits the started part; for one that does
not, the worker's shares in that day's break window stay free, so the planner can place the break in its window
(C14).

*Settings of the policy* (policy field `frozen_horizon`; `control/stability.py`):
- `day` (default; used 2026-11-28 to 2026-12-21, the main-, main2- (before the rerun), ablation and o12 runs):
  $t^{\mathrm{fr}}$ is the same minute of the day as $t$ on the next working day (`same_time_working_days_later`);
  no p-batch run is fixed, full or not.
- `half_shift` (user 2026-12-21, the main2 rerun): at most half a shift, within the current one, at least 30 minutes
  (`half_shift_end`, `MIN_HORIZON`):
$$t^{\mathrm{fr}} = \begin{cases} \max\{t + 30,\ \min\{t + (h^{\mathrm{E}} - h^{\mathrm{S}})/2,\ \text{regular shift end } h^{\mathrm{E}} \text{ of the day of } t\}\} & t \text{ in the regular shift } [h^{\mathrm{S}}, h^{\mathrm{E}}) \text{ of a working day} \\ t & \text{otherwise (overtime, night, weekend): no horizon} \end{cases}$$
  (dental calendar: 285 minutes at most, less late in the shift, but at least 30 minutes: at 17:29 the horizon
  reaches 17:59, into the overtime); full p-batch runs are fixed.

The stability metric (M11) keeps its window of one working day under both settings ([23](23_metrics.md); user
2026-12-21): with the window of the horizon it would be 0 almost by construction.

Before all of this, a pending removal of a running operation is fixed at its forced time (C7$^o$, [04](04_workers.md)), computed on the snapshot as the checker does, with the base plan's worker if free then, else the first free one, and the fit test counts it as started (found 2026-12-17 in job 249420: timed against the horizon's fixed operations and breaks, the removal moved past the time C7$^o$ requires while a successor fixed from the base plan stayed before it; `with_removals`).

(C7$^h$) An operation of the horizon keeps its machine, times and workers from the base plan, the repaired plan (at an order arrival no repair runs, so the base plan is the current plan, `control/rescheduling.py`, `adapt_plan`):
$$x_{o,m} = \bar x'_{o,m},\quad S_o = \bar S'_o,\quad C_o = \bar C'_o,\quad \text{workers of } o \text{ unchanged} \qquad \forall o \in \mathcal{O}^{\mathrm{fr}}_t$$
and a break of the base plan not started yet that starts before $t^{\mathrm{fr}}$ keeps its start, as if taken
(C7$^b$; user 2026-11-28: the breaks too, where possible: they are, since the repaired plan is feasible; at an arrival the current plan may no longer fit the snapshot, hence the fit test above).

*Promises.* The first complete rescheduling whose plan contains order $k$ promises it the shipping cutoff it ends before,
$$d^{\mathrm{pr}}_k = \min\{\gamma^{\mathrm{c}} \in \Gamma : \gamma^{\mathrm{c}} \ge \bar C_k\},$$
with $\bar C_k$ read from the plan this rescheduling returns (which becomes the current plan; with phantoms, [33](33_order-release-interface.md) (N6): a plan that holds
the forecast load, user 2026-11-28); later plans keep $d^{\mathrm{pr}}_k$ fixed. The start plan gives no promise (`stable_planner` wraps only the complete reschedulings, `experiment.py`, `control/stability.py`), so orders known at the start (backlog) have none; in the experiments with scripted days they belong to the warm-up. Missing a promise is the objective level (O8).

## 4. Objective function

(O8) Promise tardiness (user 2026-11-28): missed cutoffs after the promise,
$$T^{\mathrm{pr}} = \sum_{k \in \mathcal{K}^{\mathrm{pr}}} \left|\Gamma \cap [d^{\mathrm{pr}}_k, C_k)\right|,$$
over the orders with a promise $\mathcal{K}^{\mathrm{pr}}$; the tardiness of [04](04_workers.md) with $d^{\mathrm{pr}}_k$
for $d_k$. Ending earlier costs nothing. It is the level right below the real tardiness. In (O11), the objective of the Fidentis experiments (user 2026-12-08, protocol (176)), the order is
$\operatorname{lex}(T, T^{\mathrm{pr}}, [T^{\mathrm{ph}}], \text{slack}, OT, \textstyle\sum C)$ ([06](06_due-dates.md)); above $T^{\mathrm{pr}}$, keeping an old promise
could make a new order late. In the general form of the lexicographic objective with phantoms the order is $\operatorname{lex}(T, T^{\mathrm{pr}}, [T^{\mathrm{ph}}], OT, \text{slack})$. Without disturbances the plan of the last call keeps every promise, so the level is
0 at the optimum; with disturbances it is soft. The variants (O9) weighted last level, (O10) flow (without the tardiness and promise levels), (O11) buffer first (buffer and overtime levels swapped) and (O12) (real tardiness and overtime merged into one weighted first level, local sweep only) of [06](06_due-dates.md) change the order, and [04](04_workers.md) (O7) puts the slack before the overtime where `phantom_objective` puts the overtime first. Decided (user 2026-12-08): the slack stands before the overtime, as in (O7) and (O11), the objective of the Fidentis experiments (protocol (176)); the overtime-first order of `phantom_objective` and the default branch is not used there. Sources: stability as an objective term, Dauzère-Pérès et al.
(2024, p. 415); a promise on the shipping cutoff instead of start times: own modeling.

The repair has no objective. The complete rescheduling uses the objective of the experiment ([04](04_workers.md) §4, [06](06_due-dates.md)), not the makespan of [01](01_basic-fjsp.md) §4; stability enters it as (O8) and as the frozen horizon (C7$^h$), §3.

## 5. Implementation in code

- `simulation.planners.repair.shift_repair(ci, t, machine, order_on, planned_start, planned_end, start, end, workers, share_len, fit, batch_id)`: the repair rule on index arrays (`machine[o]` None for an operation without machine; `workers[o]` worker per share, `share_len[o]` the snapshot's share lengths of a started operation; both empty without workers; `fit(o, s)` the shift fit of the calendar, None without; `batch_id[o]` the plan's s-batch id, empty without s-batches). It receives no realized durations and no scenario, so it cannot leak future information. Fixpoint passes over the not started batch leaders in the order of $\bar S_o$; `ValueError` if no fixpoint after as many passes as operations (a cyclic plan).
- `simulation.planners.repair.repair(ci, snapshot, plan)`: the repair with the planner interface (wraps `shift_repair`); it computes the forced end and worker of a pending removal itself (`_pending_removal`, `_frozen_worker_time`, `_free_from`; not taken from the checker, which has to verify the result independently) and passes the snapshot's expected or forced end of every running operation. Output: the plan's workers (the pending remover possibly changed), `share_lengths` of a started operation only where they differ from the planned ones (the checker reads them). `adapt_plan` compares plans up to share lengths (`_same`): the factory's plan (`Simulation.current_plan()`) carries none, so a repair that only restates them is no change and no `REPAIR` record. With the calendar `repair_plan(ci, snapshot, plan, breaks) -> Plan` (`repair` returns its assignments): `_calendar` gives the breaks per (worker, day), the shift fit `fit(o, s)` passed to `shift_repair` and `owe` for owed breaks; `calendar.shift_window` (shared with the dispatching rule, moved there from its closure). `adapt_plan` passes `Simulation.current_breaks()`, hands the repaired breaks to `update_plan` and counts a change of the breaks as a change (compared in any order, `_same_breaks`).
- The planning tool: `simulation.control.rescheduling.execute(ci, plan, scenario, policy)` with `ReschedulingPolicy` (fields: `planner`, `max_makespan_change`, `max_shift`, `max_mean_shift`, `max_work_shift`, `max_night_loss`, `max_buffer_loss`, `buffer`, `objective`, `max_objective_change`, `period`, `repair_overtime`, `overtime_tolerance`, `early_finish`, each described in §3; validated in `__post_init__`: `objective` and `max_objective_change` together, `max_buffer_loss` and `buffer` together with $0 < \mathrm{buf} < 1440$, `period` > 0, `early_finish` > 0, `overtime_tolerance` $\ge 0$; the calendar triggers need a calendar); the anchor is `Anchor(plan, t, breaks)`. Per time point of the DES, after its events and before anything starts (and once more after the starts of the same time point, [13](13_des.md) §3): snapshot, repair, thresholds $\delta_C$, $\delta_S$, $\delta_{S,\mathrm{mean}}$ against the anchor (kept by `execute`, returned by `adapt_plan`), complete rescheduling with the planner, `Simulation.update_plan(new plan)`. Its decisions are recorded separately from the factory log: `REPAIR` (change caused by this repair: `makespan_change`, `max_shift`, `mean_shift`; deviation from the anchor that the trigger uses: `makespan_deviation`, `shift_deviation`, `mean_shift_deviation`) and `REPLAN` (`triggers`, `changed_assignments`, `inserted`, `makespan_before`, `makespan_after`, `planner_time` and, for CP-SAT, `planner`). `planner=None` means repair only.
- The factory interface (2026-11-23): `simulation.control.rescheduling.Factory`, a `Protocol` with `snapshot()`, `current_plan()`, `current_breaks()` and `update_plan(plan, breaks)`. `adapt_plan(ci, factory, policy, decisions, anchor, arrived)` needs nothing else from the factory, so the same planning tool can drive the DES or a real shop floor behind an adapter (own design; outside the thesis, an MES bridge). `arrived` means "the instance changed since the last step": an order arrival in the DES, in general any change of the set of operations; the current plan then no longer covers the instance, so a complete rescheduling runs at once (as for arrivals, [07](07_order-arrivals.md) step 3). Tests `tests/test_factory.py`: the DES is a `Factory`; a factory that is not the DES gets no plan without disturbance and one complete rescheduling on a changed instance; zero disturbance through `execute`.
- The DES (`simulation.sim.des.Simulation`) accepts a new plan only if it satisfies the checker (C0–C15, C6 and C7 against its own snapshot); released operations are not moved any more ([13](13_des.md) §3).
- Breaks through rescheduling (2026-11-09, Task 3 of `docs/superpowers/plans/2026-11-08-breaks-rescheduling.md`): `execute(ci, plan, scenario, policy, breaks)` starts the DES with the start plan's breaks and returns the realized ones in `ExecutionResult.breaks` (before: always empty); the repair keeps the breaks (`update_plan(plan)` checks against `Simulation.current_breaks()`: taken ones with their realized start, pending ones with their planned start); a complete rescheduling hands its breaks over (`update_plan(plan, breaks)`): taken breaks stay, pending ones are replaced; `_reschedule` checks the planner's plan with its breaks (C6$^b$, C7$^b$, C14$^f$). With workers and a calendar since Task 2 of the phase 4 plan, where the repair moves and adds breaks itself.
- Repair with the calendar (2026-11-09, Task 2 of the phase 4 plan). Tests `tests/test_repair_calendar.py`: zero disturbance (`execute` with repair only and the start breaks, all 15 rule plans on toy-workers with its calendar and the five instances of `tests/test_rule_snapshot_calendar.py`: no `REPAIR` record, realized = plan, realized breaks = planned); by hand on toy-workers (print, Gegenbetten prefix by A $[60, 90)$, A's packaging tight after it, breaks at 12:00): prefix still running at 230 → packaging $[231, 251)$ would cross the break → 13:00; prefix until 250, A's break not taken (B took it) → A's break moves to 250, the packaging to 310; Gegenbetten still running at 555 → B's packaging would end after 17:30 → Tuesday 08:00, with a new break for B at Tuesday 12:00. End to end (`test_execute_with_repair_and_rule_rescheduling`): the five instances (6 seeds, $\sigma = 0.6$, offsets) and two targeted ones (20 seeds, factors only): A alone with a 120-minute packaging 10:00–12:00 (overrun past 13:00), and the oven run (p-batch) with one worker who packs until one minute before the removal around 11:50; repair only and rule rescheduling ($\delta_S = 30$). All plans pass `update_plan`; the realized schedules pass up to C2 and C14 for breaks realized after 13:00 (forced, legal against the snapshot of their time; one C14 per such break). Coverage over the 140 runs (counted, asserted > 0): 274 due breaks moved, 8 forced postponements, 66 forced overstays, 34 shares moved to another day, 9 breaks added. A first sweep (40 seeds, $\sigma = 0.8$) found the missing break for an early frozen removal (now `owe`).
- Repair with workers, no calendar (2026-11-09, Task 1 of the phase 4 plan). Tests `tests/test_repair_workers.py`: zero disturbance (`execute` with repair only, all 15 rule plans on toy-workers without calendar and the carrier instance: no `REPAIR` record, realized = plan); by hand on toy-workers (print prefix by A planned $[0, 15)$, A's packaging after it): tight at 15 and the prefix still running at 15 → 16; prefix done at 9 → 9; with a gap (planned at 20) kept for a prefix done at 9 or running at 19, pushed to 22 when still running at 21; the cross-worker cycle (X on M1 $[50, 200)$, Y on M2 $[0, 110)$, prefixes and suffixes swapped between A and B): unchanged at $t = 0$, at $t = 5$ Y moves to 5 and X keeps its gap; pending removal of the oven run (p-batch) at $t = 8$ (carrier instance with two machine-less packagings for W2 or W1): kept by W2 if free, W1 at the expected end 9 if W2 is busy (forced worker change), W1 at 10, end 11 if both are busy (forced overstay), mill runs after 11; every hand result passes the checker against its snapshot; sweep: 6 seeds × 3 rules × 3 instances, $\sigma = 0.4$, offsets ±5, realized schedules pass the checker up to C2. Coverage of the sweep (counted): 246 pending removals at a repair, 6 remover changes, 117 left and 1806 right shifts, but no forced overstay. Sweep for it (`test_sweep_with_forced_overstays`): the carrier instance with one worker and a packaging released at 6 (2 min), rules FIFO and MWKR + least load, 20 seeds each (5 forced overstays at a repair), and the one-worker hand plan of `tests/test_forced_overstay.py` with the polishing at factors 1.0–3.0 (34 more); all repaired plans pass `update_plan`'s checker, all realized schedules pass up to C2. With two workers no rule plan forced one in 20 seeds (one is free at the removal). The DES releases an operation at its planned start before the repair of that time point runs, so a late prefix seen only at the packaging's planned start does not move it there: a free qualified worker takes it (DES swap, [13](13_des.md)); the hand cases therefore call `repair` with a snapshot.
- Planner interface: `planner(ci, snapshot, current_plan) -> Plan(assignments, breaks)` (`model.schedule.Plan`, a NamedTuple; breaks empty without a calendar); dispatching rules via `simulation.planners.dispatching.dispatch_planner(sequencing, assignment)`, which runs `dispatch_plan(..., snapshot)` ([11](11_dispatching-rules.md) §5); CP-SAT via `simulation.planners.cpsat.cpsat_planner(time_limit, ...)` ([12](12_cp-sat.md) §7); the GA via `simulation.planners.ga.ga_planner(objective, params)` ([14](14_genetic-algorithm.md)); MCTS via `simulation.planners.mcts.mcts_planner(objective, params)` ([15](15_mcts.md)).
- The feasibility checker with snapshot: `check_schedule(ci, plan, snapshot)` reports C6 and C7 ([01](01_basic-fjsp.md) §5).
- The frozen part as seen by a planner: `simulation.sim.snapshot` ([13](13_des.md) §6).

Hand-computed examples on `toy-dag-3x4` (tests `tests/test_repair.py`, `tests/test_des.py`), plan of [13](13_des.md) §5 (makespan 11):

| Disturbance | Without repair | With repair |
|---|---|---|
| none (also with a gap: c2 planned at 9 instead of 8) | plan | plan, no repair |
| a1 takes 2 instead of 3 | makespan 11 | tight chain moves 1 earlier: a2 [2,5), b1 [2,4), b2 [4,7), b3 [4,8), a3 [5,7), c1 [5,7), b4 [8,10), c2 [7,9); makespan 10 |
| same, c2 with gap | – | c2 keeps [9,11) |
| b1 takes 4 instead of 2 | makespan 13 | same realized schedule; repairs at t = 5 and 6 (b1 overruns), makespan change +1 each |
| a2 starts 2 late | a2 [5,8), makespan 12 | same; the delay is counted once |

Complete rescheduling on the same plan, b1 takes 4 instead of 2, $\delta_C = 0$, planner joint SPT ([11](11_dispatching-rules.md)):

| Policy | Rescheduling | Realized makespan |
|---|---|---|
| repair only | – | 13 |
| with rescheduling | t = 5: projected 13 instead of 12, accepted; t = 6: 14, accepted (the acceptance step was removed 2026-11-28; now every plan is taken) | 14 (worse than repair only) |
| with rescheduling, budget $\kappa = 0$ (historical: the change budget $\kappa$ was removed on 2026-11-28, protocol (139)) | both rejected (2 changed machines each) | 13 |

**Observation:** a rule-based complete rescheduling of a good plan can make the makespan worse than simply repairing it. An earlier version rejected such plans (improvement condition); it was removed because the makespan is not the only relevant objective; stability enters as the frozen horizon (C7$^h$) and (O8), §3 and §4.

Starting instead from the weaker plan SPT + least load (makespan 15), b1 takes 6 instead of 4, planner ECT + SPT: repair alone realizes 17; at $t = 6$ the new plan projects 14 < 16 and is accepted; realized makespan 14.

With CP-SAT as planner the same cases give: good plan 13 (all machines kept, no worse than repair); weak plan 14 (with a change budget $\kappa = 0 / 1$ also 16 / 15 (historical: the change budget $\kappa$ was removed on 2026-11-28, protocol (139))).

On the Brandimarte instances with random disturbances ($\sigma = 0.3$, start offsets $q = 0.5$, $a = b = 5$, 2 seeds, best dispatching plan, $\delta_C = 2$, $\delta_S = 10$, planner ECT + SPT, no budget) 36 complete reschedulings were triggered and accepted (measured before the acceptance step was removed on 2026-11-28; no budget, so none was rejected); all realized schedules satisfy C1, C3, C4, C5 (tests).

mk01, 10 scenarios per setting (seeds 0–9), best dispatching plan as start plan (planned 42), mean realized makespan (notebook `04_rescheduling`, own computation, one run; trigger against the anchor):

| policy | durations only ($\sigma = 0.3$) | durations + offsets ($q = 0.5$, $a = b = 5$) |
|---|---|---|
| no planning tool | 46.1 | 58.7 |
| repair only | 45.3 | 58.7 |
| rule SPT + ECT, $\delta_C = 2$, $\delta_S = 10$ | 44.3 (1.6 reschedulings) | 55.0 (5.7) |
| CP-SAT 0.5 s, $\delta_C = 2$, $\delta_S = 10$ | 43.7 (1.6) | 51.7 (6.1) |
| CP-SAT, $\delta_C = 0$ | 42.8 (8.4) | 50.0 (21.0) |
| CP-SAT $\kappa = 5$, $\delta_C = 0$ (historical: the change budget $\kappa$ was removed on 2026-11-28, protocol (139)) | 41.9 (7.9) | 50.3 (21.3) |

With the OVERDUE event the means are unchanged on mk01 (overruns are seen through other events soon enough there); only the numbers of reschedulings rise slightly. Before the anchor, $\delta_C = 2$ triggered 0.1 reschedulings per run with offsets and realized 58.7 (drift). Repair alone gains nothing with start offsets: late workers keep the plan behind, so an operation is rarely ready before its planned start (no use for a left shift).

- **Repair skipped when the factory ran as planned** (2026-11-22, speed): `control.rescheduling._unaffected` before
  the shift repair: every started operation has its planned start, end, machine, share lengths and workers (a running
  one's expected end included), no operation not started was planned before $t$, every break planned before $t$ was
  taken at its planned start. Then the repair would return the plan unchanged and is not run. Not a model change:
  test `tests/test_repair_skip.py` compares every run with the run that always repairs (schedule, decisions without
  the wall-clock `planner_time`, breaks; four small instances incl. dental workers, offsets, repair only and rule
  rescheduling); dropping the "planned before $t$" condition fails it. Effect small under disturbance (dental
  example, $\sigma = 0.45$: 27 s → 26 s per run): almost every time point brings a deviation.

- **Stability in the rolling plan (2026-11-28):** `simulation.control.stability`: `stable_planner(inner, promises,
  days=1)` (frozen horizon and promises around any planner; `planner.frozen`, `planner.broken` per call),
  `frozen_keys` ($\mathcal{O}^{\mathrm{fr}}_t$), `same_time_working_days_later` ($t^{\mathrm{fr}}$), `order_ends`;
  `simulation.sim.snapshot.with_frozen_horizon(snapshot, current, until, open_ops)` fixes the set as running
  operations and the planned breaks before `until` as taken ones (moved from the MES bridge, its decision 19; the
  bridge calls it). The planner sees the repaired plan's breaks not started yet as `Snapshot.planned_breaks` (set by
  `rescheduling._reschedule`; planners ignore them). `objectives.promise_tardiness(promises)`
  (O8), `phantom_objective(..., promises)`. CP-SAT and the rules need no change for (C7$^h$): the frozen part is C7.
  Except (2026-12-21, protocol (263), (264)): the dispatcher (rules, GA decoder, CP-SAT's EDD start) freed a machine
  only after its last frozen operation, so gaps in front of the horizon's operations stayed empty although (C7$^h$)
  allows them; since then a frozen operation starting after $t$ is a fixed window on its machine and new operations
  go into gaps that hold them whole ([11](11_dispatching-rules.md) §3). The ablation rows of protocol (246) and the
  main2 rows before the rerun were made without it.
  Fix in `dispatching._dispatch`: a frozen operation is never made ready when its last predecessor is placed (before,
  a frozen s-batch member after an open predecessor was planned twice; from a DES snapshot every predecessor of a
  frozen operation is frozen, so this never occurred). Run modes `-stable` in `notebooks/phantom_runs.py`. Tests
  `tests/test_stability.py` (10): $t^{\mathrm{fr}}$ by hand, (O8) by hand, the horizon keeps what starts before it
  except the p-batches, closed under predecessors, an s-batch only whole
  (`test_an_s_batch_is_fixed_only_with_all_its_members`), a later plan keeps the first promise,
  CP-SAT keeps the promises of its hint, the fixed operations keep their workers and the breaks before the
  horizon's end stay (rule and CP-SAT), zero-disturbance with the rule, phantoms and promises; what no longer
  fits the snapshot stays free (`test_what_no_longer_fits_the_snapshot_stays_free`), and after a free operation
  its machine stays free (`test_after_a_free_operation_its_machine_stays_free`).
- **Half-shift horizon (2026-12-21, user):** `stable_planner(..., half_shift=True)` takes $t^{\mathrm{fr}}$ from
  `half_shift_end` and passes `full_batches=True` to `frozen_keys`, which then groups p-batch runs by their key
  (`model.compiled.batch_key`, C10) and fixes a run that reaches its capacity only whole; `until <= t` means no
  horizon (no removal fixing, no breaks kept, as with `days=0`). Set per policy by `PolicyConfig.frozen_horizon`
  (`experiment.py`; `"day"` is left out of the configuration hash, so older configurations keep their rows). Tests
  `tests/test_stability.py`: `test_half_shift_end_by_hand`,
  `test_half_shift_fixes_a_full_p_batch_run_whole_and_leaves_one_below_capacity_open`,
  `test_stable_planner_with_the_half_shift_horizon` (09:40 and overtime 18:00), and the zero-disturbance test with both
  horizons.

## 6. Assumptions and open points

- The reference is always the plan last sent to the MES, i.e. after every repair the repaired plan, after every complete rescheduling the new plan (the trigger measures against the anchor, §3).
- **Tight starts and further resources:** "tight" is decided with the modeled blockers only (release, predecessors, previous operation on the same machine, previous share of each of its workers since 2026-11-09). Loads add no blocker of their own: a p-batch or s-batch moves as one. Breaks and shift ends are no blockers but limits (a share avoids them), so a share planned tight after a break is not pulled forward when its blocker finishes early inside the break; it stays after the break.
- **Break pushed past the window by a pending removal (resolved 2026-11-09, user):** C14$^f$ extended to pending removals at their forced time, and generalized to "the earliest clear start from $\max(h^{\mathrm{B}-}, t)$" ([04](04_workers.md) §3). The alternative (the removal waits for the break, an overstay caused by a break) was not chosen.
- **Accumulated drift:** observed on mk01 with the trigger measured against the reference (§5). Fixed by the anchor (§3); in addition the periodic safety net $\delta_t$ (§3, implemented 2026-10-30). The choice of $\delta_t$ is open (experiments).
- **Tightness after a swap (decided 2026-11-11, user: kept as is, a repair should stay simple):** when the DES gives a blocking share to another worker, the blocker set of the next share changes; a share the repair had moved behind the break is then neither at its new blocker's end nor at $\operatorname{fit}_o(\beta_o)$ and keeps its start (toy-workshop, cutoff-slack start plan, seed 8: k5 one day late with repair only, on time without a tool). Not changed; the same holds for postponing a break by a few minutes to keep a cutoff, which the factory does and the repair does not. Complete rescheduling covers both.
- **Direction of the triggers (open, user's objection 2026-11-04):** $\Delta C$, $\Delta S$ and $\Delta f$ are two-sided: a repaired plan that is better than the anchor also triggers. Argument for it (own, untested): an early finish frees capacity that the repair cannot use beyond left-shifting tight operations (machines and order stay), a complete rescheduling might. Against it: for tardiness the value cannot fall below 0, so a trigger from 1 to 0 has nothing to gain; for the makespan the gain is speculative. Candidate: $\Delta f > \delta_f$ one-sided (only a projected worsening), the makespan and shift triggers decided by an ablation (two-sided vs. one-sided).
- **Ablation of the start-shift trigger (open):** max ($\delta_S$) vs. mean ($\delta_{S,\mathrm{mean}}$) vs. both vs. neither on mk01 (notebook `04_rescheduling`); the mean is implemented (2026-11-04), not yet evaluated.
- **Dynamic threshold (later):** a threshold that depends on the state, e.g. relative to the remaining work, $\lvert \Delta C \rvert > \delta \cdot (\max_o \bar C^A_o - t)$. Own idea, no source yet **[uncertain]**; to be checked in the literature before use.
- **Stability:** until 2026-11-28 a change budget $\kappa$ on the changed machine assignments (rejection for
  the rules, a constraint for CP-SAT, an ε-constraint in the sense of Dauzère-Pérès et al., 2024, p. 416; a rank for
  the GA and MCTS). Removed (user): stability is the frozen horizon (C7$^h$) and the promises (O8), §3, the same for
  every planner; stability as an objective term in the sense of Dauzère-Pérès et al. (2024, p. 415) is (O8).
- **Frozen horizon (implemented 2026-11-28 as (C7$^h$), one working day, p-batches open; 2026-12-21 the half-shift
  variant, full p-batch runs fixed, user; still open: joining further carriers to a fixed oven run below its
  capacity instead of leaving it open):** the operations of the plan in force that start before $t^{\mathrm{fr}}$ (a policy parameter, §3: one working day or half a shift) are kept at a complete rescheduling with machine, start times and workers (decided: C7$^h$); new orders and the rest are planned around them. Open: the length of the horizon is a policy setting, chosen per experiment. Literature check (2026-10-30):
  - Zotero (collection MA), check before Shiau et al. (2026) was added: no source used the term. Closest: Pinedo (2022, `5Y6PACF8`, ch. 17, PDF p. 483, 487, exercise 17.7 on PDF p. 493; printed pages not checked) describes interactive systems in which a user freezes single jobs and reoptimizes the rest around them, optionally with tolerances so that frozen jobs may still move a little.
  - Not in the library, found by web search, metadata checked, full text not read **[uncertain]**: Sridharan, V., Berry, W. L., & Udayabhanu, V. (1987). Freezing the master production schedule under rolling planning horizons. *Management Science*, 33(9), 1137–1149. https://doi.org/10.1287/mnsc.33.9.1137 (freezing method, freeze interval length, planning horizon length as decision variables; order-based freezing better than period-based); Blackburn, J. D., Kropp, D. H., & Millen, R. A. (1986). A comparison of strategies to dampen nervousness in MRP systems. *Management Science*, 32(4), 413–429. https://doi.org/10.1287/mnsc.32.4.413 (freezing and change costs dominant). Both are MPS/MRP level, not shop-floor scheduling; to be added to Zotero and read before citing.
  - Industry (no scientific source): an MES/APS vendor documentation describes a "frozen period" in which the replanning tries to keep resource assignments and sequences, not start times, and replans normally if it becomes infeasible (Critical Manufacturing help, Replanning).
  - In the library since 2026-10-30: Shiau, Chen & Fan (2026, `F5VQRD7Z`, preprint, not peer-reviewed). Full rescheduling under a frozen horizon $H$: operations starting within $H$ after the event keep **machine and start time**; operations directly hit by the event are excluded from the frozen set, and once a step of a job is released, all its later steps are released too (p. 10, "Every operation of F keeps its machine and start time", p. 17). Their validation shows the trade-off: on their small instance a full rescheduling recovers 62.5 % of the event damage for $H \le 4$ h, while for $H \ge 8$ h every full candidate is worse than right-shift repair (Table 11, p. 21). They motivate $H$ as the span genuinely committed on the shop floor (material kitted, set-ups done), not a constant.
  - Related guard (same source, p. 13): **anti-thrashing**, a minimum interval between two full reschedulings unless the event is severe. It is the counterpart of our periodic safety net (a maximum interval).
- **OVERDUE (resolved 2026-10-30):** before, an operation running past its planned end was only noticed at the next unrelated event (toy: a3 planned end 8, actual 14; no repair between 10 and 14). Now an OVERDUE event fires at the expected end, then every minute ([13](13_des.md) §3). Open: a re-estimated remaining time instead of the minute steps (fewer repairs, needs a model of the remaining time).
- **Metrics:** implemented in [23](23_metrics.md) (basic set 2026-10-30; due-date metrics (M6) and plan metrics (M10) since); still open: a sequence-deviation measure ([23](23_metrics.md), open points).
- Repair and rescheduling take no simulated time; the computation time is recorded as `planner_time` in every REPLAN record (2026-10-30; Li et al., 2021, PDF p. 2, stress the response time). Kept on 2026-11-16 (user,
  protocol (58)): CP-SAT needs at most 120 s against operations of minutes to hours; to be revisited with bigger
  instances and the GA.
- **Robust pro-active scheduling for the QM rework loops (later):** rework is modeled as two fixed rounds of carrier scope in the route template (`qm -> rework1 -> recheck1 -> rework2 -> recheck2 -> saw`, `data/routes/fidentis.json`): a round covers all orders on the plate and lies before the sawing; a different number of rounds needs a different route; stochastic or per-order rework (operations occurring zero, one or several times) needs new mechanics in instance format, scenario and DES. Inserting idle time is one rule for robust schedules (Pinedo, 2022, p. 497).

## 7. Sources

- Strategies (completely reactive, predictive-reactive, robust pro-active): Li et al. (2021), PDF p. 5; Dauzère-Pérès et al. (2024), p. 415; Ouelhadj & Petrovic (2009), pp. 419–420.
- Split into schedule repair and complete rescheduling: Ouelhadj & Petrovic (2009), p. 419 (`DG38JM6L`). "Regeneration" (complete rescheduling) and right shift, both counted by them among the repair methods: Vieira et al. (2003), pp. 54–55, 58 (`H76SDH6L`). Policies periodic/event-driven/hybrid, nervousness: Vieira et al. (2003), pp. 51–55; Ouelhadj & Petrovic (2009), pp. 419–420.
- Confusion caused by regenerated plans; robustness measure with unchanged sequences; idle-time rule: Pinedo (2022), pp. 494–497.
- Own: the tight/gap rule of the shift repair (left and right shift), the trigger metrics and thresholds measured against the anchor, the start rule for offsets: late offsets count from actual readiness ([13](13_des.md) §3), the separation of DES and planning tool.

## 8. Change log

| Date | Commit | Change |
|---|---|---|
| 2026-10-29 | 17d05a8–28ac70f | Shift repair (left and right shift, gaps kept) at every time point of the DES; C6, C7; trigger metrics logged; open points thresholds, drift, stability, QM rework. |
| 2026-10-29 | 17d05a8–28ac70f | Thresholds trigger a complete rescheduling with a planner on the snapshot; acceptance with change budget and improvement condition; checker C6/C7; examples. |
| 2026-10-30 | 17d05a8–28ac70f | Roles: repair and complete rescheduling done by the planning tool (`simulation.control.rescheduling`), not the DES; improvement condition removed (observation kept); terminology repair / complete rescheduling; open point tight starts with workers and loads. |
| 2026-10-30 | 17d05a8–28ac70f | CP-SAT as planner for the complete rescheduling, change budget as constraint; results for the toy cases. |
| 2026-10-30 | 17d05a8–28ac70f | Brandimarte count recomputed after the late-offset rule changed (13 §3). |
| 2026-10-30 | 17d05a8–28ac70f | mk01 comparison of the policies over 10 scenarios (notebook). |
| 2026-10-30 | 17d05a8–28ac70f | Trigger measured against the anchor (plan of the last complete rescheduling, at first the start plan) instead of the plan last sent; fixes the drift. Dynamic threshold noted for later. |
| 2026-10-30 | 17d05a8–28ac70f | mk01 results with the anchored trigger, durations only and with offsets. |
| 2026-10-30 | 17d05a8–28ac70f | Literature check for the frozen horizon; open points OVERDUE event and metrics. |
| 2026-10-30 | 17d05a8–28ac70f | OVERDUE event: overruns are seen every minute after the planned end; hand-checked toy cases. |
| 2026-10-30 | 17d05a8–28ac70f | Metrics moved to 23; planner time in REPLAN records. |
| 2026-10-30 | 17d05a8–28ac70f | Trigger on the planner's objective ($\delta_f$) and periodic safety net ($\tau$, hybrid policy, WAKE event); hand-checked toy cases. |
| 2026-10-30 | 17d05a8–28ac70f | Frozen horizon and anti-thrashing from Shiau et al. (2026) recorded as open points. |
| 2026-11-03 | 31b7574–91ebc7c | Repair moves batches as one. |
| 2026-11-04 | 31b7574–91ebc7c | Mean start deviation $\Delta S_{\mathrm{mean}}$ as a third trigger (`max_mean_shift`), max kept for the ablation; sources for deviation triggers; open: direction of the triggers. Tardiness-trigger examples in notebook `04_rescheduling`. |
| 2026-11-08 | 78e228d | C6 and C7 for breaks, forced postponement (reference to [04](04_workers.md) §3). |
| 2026-11-09 | ef6f798 | C7 relaxed for a forced overstay (C7$^o$, [04](04_workers.md) §3). |
| 2026-11-09 | ef6f798 | Symbols renamed (protocol 2026-11-09 (24)): period $\tau$ → $\delta_t$ (threshold family; $\tau$ is the carrier kind in [03](03_carriers.md)), blockers $B(o)$ → $\operatorname{bl}(o)$. |
| 2026-11-09 | 7274636 | Planner returns `Plan(assignments, breaks)`; `execute` with start breaks and realized breaks; `update_plan(plan, breaks)`. |
| 2026-11-09 | 1580102 | Pending break after the window at $\operatorname{free}^{\mathrm{br}}_z$ (C14$^f$ extended); open point closed. |
| 2026-11-09 | 1580102 | Shift repair with the calendar (phase 4, task 2): shift window without new overtime, breaks avoided, pending breaks moved when due or clashing (C14$^f$), owed breaks added, repaired breaks through `adapt_plan`; open point break pushed by a pending removal. |
| 2026-11-09 | 1580102 | Shift repair with workers (phase 4, task 1): share blockers $\operatorname{bl}(\eta)$ in $\beta_o$, $\beta'_o$, no overlap with the frozen part, pending removal at the C7$^o$ end (forced worker change), fixpoint iteration for cross-worker cycles; machine-less operations. |
| 2026-11-11 | a48812c | Tight through the calendar: $\bar S_o = \operatorname{fit}_o(\beta_o)$ counts as tight (user). |
| 2026-11-11 | 1580102 | Early-finish trigger ($\Delta E \ge \delta_E$ with tardiness or overtime $> 0$, `early_finish`; user); the tool is called again after the starts of a time point ([13](13_des.md) §3). |
| 2026-11-11 | 1580102 | Repair option `repair_overtime`: shift window up to the overtime limit (user). |
| 2026-11-11 | 1580102 | Pending removals booked as C7$^o$ orders them (`forced_removals`: earliest possible start, due date, index), not in snapshot order (user decision on C7$^o$, [04](04_workers.md)). |
| 2026-11-12 | c72a018 | Arrival trigger: complete rescheduling at once, never rejected, budget over old operations only, `inserted` in the REPLAN record; `execute(..., visible=)`; CP-SAT budget skips arrived operations ([07](07_order-arrivals.md)). |
| 2026-11-13 | 048d94c | Shift repair faster, rule unchanged (performance only): worker time of the frozen shares once per `shift_repair` call (only shares ending after $t$ + min. offset; a share not started lies from $S_o \ge t$ on), share offsets and $\beta_o$ from the plan computed once, share blockers by a backward scan instead of a list per share, `share_interval(..., length)` instead of `Share._replace`. Equal outputs on 5,200 recorded calls (one-week arrival episodes, seeds 1-3, $\sigma$ 0.2/0.6) and equal decisions and realized schedules end to end; repair time per episode 2.5x lower (protocol (53)). |
| 2026-11-13 | 4a6589b | `_same` (plans equal up to share lengths) compares the fields per assignment instead of copies, semantics unchanged; ≈ 9× faster, same answer on 10,400 recorded calls (protocol (53)). |
| 2026-11-19 | 6a204ee | Change budget implemented for the GA (rank by changes beyond the budget, warm start keeps every machine; [14](14_genetic-algorithm.md) §3b). |
| 2026-11-22 | 6bf8899 | Repair skipped when the factory ran as planned (`_unaffected`, §5); speed only, no change to the rule. |
| 2026-11-23 | `538e3c1` | Factory interface: `Factory` protocol, `adapt_plan` typed against it; `arrived` read as "the instance changed" (§5). No change to the repair rule or the triggers. |
| 2026-11-24 | 4bc202c | Long shares with the calendar (user): the pending break moves behind a share that would otherwise leave the day; a share longer than every part without overtime gets overtime; a share that fits no day raises after two weeks instead of looping (protocol (90)). |
| 2026-11-28 | 03fd1fa | Stability in the rolling plan: frozen horizon (C7$^h$) with p-batches open, closed under predecessors, s-batches whole; promises $d^{\mathrm{pr}}_k$ and (O8) below the real tardiness (user). Dispatcher fix: frozen operations never made ready. |
| 2026-11-28 | 5298a3a | Change budget $\kappa$ removed (acceptance, CP-SAT constraint, GA and MCTS rank; user); the frozen horizon keeps the planned breaks before its end too (C7$^b$). |
| 2026-11-28 | 5298a3a | $\mathcal{O}^{\mathrm{fr}}_t$ only what still fits the snapshot, per machine a prefix, breaks only if they fit (else the window stays free); found in the experiment smoke runs under disturbances. |
| 2026-11-29 | 5298a3a | Triggers in working time: $\Delta S^{\mathrm{wk}}$ (start shift in shift minutes) and $\Delta S^{\mathrm{off}}$ (lost unattended off-shift time of a run); buffer trigger $\Delta B$, one-sided per on-time order (user). |
| 2026-12-01 | 6f3609c | Tolerance $\mathrm{tol}^{\mathrm{ot}}$ on planned overtime in the repair's shift window (user); against replan cascades, protocol (152). |
| 2026-12-02 | d4018be | $\mathrm{tol}^{\mathrm{ot}} = 15$ for the main experiments (user), protocol (159). |
| 2026-12-08 | f490ffe | Consistency pass (review/math-2026-12-07): anchor without acceptance/rejection, objective and class/record field lists, `shift_repair` signature, p-batch/s-batch (s-batch length rule), $\mathrm{buf}$ for the buffer, checker range C0–C15, stale status and todo notes, frozen-horizon open point, test counts, protocol references, change-log hashes and order. |
| 2026-12-08 | f490ffe | Symbol decisions (user 2026-12-08): buffer trigger $\Delta B$, $\delta_B$ → $\Delta\mathrm{buf}$, $\delta_{\mathrm{buf}}$ (the row of 2026-11-28 keeps $\Delta B$); predecessor and blocker index $q$ → $o'$ ($E_{o'}$, $\bar C_{o'}$, $\operatorname{bl}(o) = \{o' : (o', o) \in P\}$); $\operatorname{wk}(a, b)$ → $\operatorname{wk}(t_1, t_2)$. The change budget $\kappa$ and $\chi$ appear only as history ([notation.md](notation.md), Historical symbols). |
| 2026-12-08 | f490ffe | Precedence written with the sets $\operatorname{pred}(o)$, $\operatorname{succ}(o)$ ([notation](notation.md); $o'$ has no fixed role, user 2026-12-08). |
| 2026-12-08 | d51d10b | A1 decided (user 2026-12-08): slack before overtime, noted in §4; $T^{\mathrm{pr}}$ written with $\Gamma \cap [d^{\mathrm{pr}}_k, C_k)$. |
| 2026-12-09 | uncommitted | Source split repair / complete rescheduling (Ouelhadj & Petrovic p. 419; Vieira p. 55, 54, 58); started runs not frozen in time; C7 with end, batch id, workers, C2 exemption; expected end with removal cases; C7$^h$ base plan; promises from the first complete rescheduling, $\gamma^{\mathrm{c}}$; (O11) order first in (O8); rework as two fixed rounds (todo-thesis-review, 4.2.6, 4.2.7, 4.2.2). |
| 2026-12-17 | (this commit) | Frozen horizon: pending removals of running operations fixed first at their forced time (C7$^o$), `control/stability.py` `with_removals`; found in job 249420 (C7/C3 violation of `cpsat-ga-104`), protocol (220). |
| 2026-12-21 | uncommitted | Half-shift horizon (user): $t^{\mathrm{fr}}$ half a shift after $t$, at most to the regular shift end, at least 30 minutes, none outside the regular shift; full p-batch runs fixed whole, runs below capacity open; (M11) keeps one working day; `half_shift_end`, `stable_planner(half_shift=...)`, `frozen_keys(full_batches=...)`, `PolicyConfig.frozen_horizon`. |
| 2026-12-21 | (this commit) | $t^{\mathrm{fr}}$ a parameter of the model set by the policy (user: not the whole shift in the formal model); settings `day` and `half_shift`; the p-batch rule (full runs fixed whole, others open) among the membership conditions of $\mathcal{O}^{\mathrm{fr}}_t$. |
| 2026-12-21 | (this commit) | §5: the dispatcher places new operations in machine gaps in front of the frozen horizon (protocol (264)); before, a machine was free only after its last frozen operation. |
