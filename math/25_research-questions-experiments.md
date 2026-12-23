# 25 Research questions and what the experiments show (points for the thesis)

2026-12-22, from the discussion "Why we chose the testing variants". These are points, not thesis text. The thesis
session drafts under the rules of `seipl27/CLAUDE.md`.
Labels: **[user]** said by the user, **[checked]** read in code, configurations or results, **[proposal]** from Claude,
not yet approved by the user.
Paths without a prefix are relative to `simulation/`.

## 1. Research questions (for chapter 3)

| No. | Question | Contribution | Evidence | Status |
|---|---|---|---|---|
| RQ1 | How can a production chain with splits and joins, persistent carriers, p- and s-batches and workers be modeled as an extended FJSP? | Model | Chapter 4 (requirements table), verification in 6.5 | [proposal] |
| RQ2 | What do the triggers and the stability rule contribute when orders arrive and durations deviate? | Rescheduling policy | Ablation, protocol (308) | [proposal] |
| RQ3 | Do phantom orders keep capacity free for coming orders, and do they make promised dates more reliable? | Rescheduling policy | main3, pairs with and without phantoms | aims [user], wording [proposal] |
| RQ4 | How do the rules, CP-SAT, the GA and the combination of CP-SAT at arrivals with the GA after disturbances compare on tardiness, and at what cost in overtime? | Computational study | main3 | [user] agreed on the comparison and named the combination as a goal; wording [proposal] |

## 2. RQ3: why phantom orders exist

- [user] Two aims: (a) more reliable completion dates (chat 2026-11-25), (b) a steady routine: the planner should not
  use all spare capacity of the next days for the current orders, but keep some for orders that may come.
- [user] Example: 8 orders arrive on day 1 and fill all capacity of the next 3 days. On the following days no new
  print can start, so capacity is lost.
- [checked] The daily pattern contains such days (orders per measured day, `main3-daily-*`): seed 101 has a day with
  8 orders, seed 102 has 8 and then 7, seed 105 has 10 and then 8. The peak pattern has 5 instead of 4 orders on five
  days, a milder and longer overload.
- [checked] Limits of the effect in the current design:
  - Tardiness of real orders ranks above tardiness of phantoms, so phantoms cannot hold capacity against real orders
    that would otherwise be late. This is the caveat in `seipl27/Timeplan.md:79`.
  - Tardiness of phantoms ranks above overtime, so phantoms can cause overtime.
  - Every arrival triggers a complete rescheduling. Only started work and the frozen horizon (half a shift) stay
    fixed, so a plan that fills 3 days is not binding for 3 days. The jam in the example must come from work already
    started.
- **Decided [user, 2026-12-22]: phantoms are judged by both metrics below.** Decided before any main3 phantom result was
  read in this session. The exact definitions are [proposal]:
  - aim (a): broken promises, together with the days by which promises lie after the due date (M12 in
    `math/23_metrics.md`), since later promises are easier to keep. For main3 this must be computed from the stored
    plans; computed in protocol (337).
  - aim (b): print starts per working day, and working days without a print start, from the realized schedules
    (`plans/*-realized.jsonl`), in particular on the days after a day with many orders. Computed in
    protocol (337), not split by the days after a day with many orders.
- Tardy days stay the primary metric of the main study (RQ4) and are reported next to both for the phantom pairs.
  Chapter 6.3 needs the two metrics for RQ3; print starts are not in its list of metrics yet.

## 3. RQ4: why CP-SAT and the GA are combined

- [user] This is the setup envisioned for production: CP-SAT plans when new orders arrive and may take up to 30
  minutes; during production, where things change again and again, only the GA makes quick fixes. A long CP-SAT plan is
  not worth it if it is thrown away 5 minutes later.
- [checked] First said in the chat of 2026-11-29. Protocol (143) records the decision without this reason, and protocol
  (310) says that no entry records one. The present sentence in 6.2 ("help to locate where a difference arises") is a
  second, later reason.
- [checked] main3 tests the division of work, not the envisioned time: CP-SAT and the GA have 60 s at arrivals and
  30 s after a trigger. Reason [user, 2026-12-22]: 30 minutes per call would have made the runs far too long. Chapter 6 or the limitations must say this. No claim about 30 minutes is possible.
- [checked] The simulated clock does not advance while a planner computes; only the wall-clock time is recorded. The
  effect of a 30-minute computation on the shop floor is therefore not modeled.
- [checked] How often the plan changes (ablation, arm `full`, GA, daily arrivals at 95 %, six seeds): the median time
  between two complete reschedulings is 71 simulated minutes, nights included; 13 % follow within 5 minutes and 33 %
  within 30 minutes. This supports the argument for a quick planner after disturbances.
- Does the frozen horizon contradict the idea? [user] "a bit". [proposal] Mostly not:
  - It fixes only the near term. The rest of a CP-SAT plan can still be replaced after the next trigger.
  - The GA starts from the repaired current plan and keeps it unless it finds a strictly better one, so a good CP-SAT
    plan is not simply thrown away.
  - During the shift the horizon is at least 30 minutes long. In production, the shop could follow the fixed part while
    CP-SAT computes. This is an outlook, not a result.
  - What it does limit: the GA cannot change the near term, so a quick fix acts only after the horizon.

## 4. RQ1: what the experiments show about the model

- Running the experiments shows that the model is implemented consistently and usable at the size of the case
  (verification). It does not show that the model matches the shop floor (validation), nor that each feature is needed.
- Evidence: requirements table R1-R10 (R1 and R10 only partly met), comparison with complete enumeration on small
  instances, zero-disturbance tests, feasibility check of all plans. The realized main3 schedules
  were checked in protocol (337): only C2, C13 and C14, as the disturbances allow.
- Limitations: no shop-floor data; no runs with single features switched off; worker qualifications are modeled but not
  evaluated.

## 5. RQ2: ablation results (protocol (308))

- Without triggers: 48 tardy days per run on average against 1.7. Price of the triggers: 124 reschedulings against 16,
  more overtime and more near-term changes.
- Without the stability rule: no detectable effect on tardiness, but 14406 near-term changes against 5238.
- Scope: GA only, daily arrivals at 95 %, no phantoms, six seeds, exploratory.
- Both stability arms are close to 0 tardy days, so a cost could stay hidden. ablation3 tests this at the peak load
  (protocol (313), no results yet).

## 6. To fix in the thesis before submission

1. **Shortened durations** (factor 0.23, [21](21_instance-generator.md) §6): done in 6.1.1, protocol (311). The
   limitation sentence for chapter 7 is drafted in `seipl27/Chapter5-8-backlog.md`. Do not cite the 194 % of protocol
   (115) as the unscaled load: it holds for older milling times and larger plates (protocol (311)).
2. **The planners do not know the longer durations at 95 %.** They plan with the nominal durations, while the realized
   ones are about 22 % longer on average (0.95/0.78). Intended (user, protocol (175)), but not clearly said in chapter 6.
3. **"The metrics were fixed before its results were seen"**: tardy days of `cpsat`, `ga` and `rule` for seed 101 of main3
   are already in protocol (307). No main3 result with phantoms was found there. Check the sentence.
4. **Undisturbed against 95 %** is not the pure effect of disturbances: mean duration and variation change together.
   Prepared, not run (protocol (339)): `main3-daily-load78` and its rule and EDD files, disturbed with mean factor 1.
5. **main2** need not be named [user]. The sentence that the design was revised after an earlier study on the same seeds
   has to stay, since it is the reason why the study is called exploratory.

## 7. Notes for chapter 3 [user], with comments [proposal]

- User's order: resources and expected expansion (hence 2 mills, 3 workers); production chain from simple to complex;
  FJSP; workers (dual resource); splits and joins, carriers and loads, s- and p-batches; stochastic and rescheduling;
  problems of the company; objectives tardiness, overtime, stability.
- Rescheduling belongs to the dynamic environment, not to the production chain.
- Stability is not a third objective of the same kind: it is a rule (frozen horizon) plus one objective term (promises).
- Process chain and requirements are already in 4.1. Avoid repeating them in chapter 3.
- Stating the expansion plans needs clearance by Fidentis (`seipl27/Timeplan.md`, D4, has the same open point for other
  industries).

## 8. Change log

| Date | Commit | Change |
|---|---|---|
| 2026-12-22 | this commit | File created from the discussion notes of the session "Why we chose the testing variants" (user). |
