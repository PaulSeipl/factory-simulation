# Norm in the schöne Welt: user answers (2026-11-30)

Session "Norm in der schönen Welt" (started from the session of protocol (144)).

Round 1 (AskUserQuestion):
- Norm: (N5) with window 2 working days and the reserve of the forecast (4 orders of 5 a day).
- Held-back orders: due date from acceptance (as `Nesting` does today); measured orders chosen by acceptance day,
  lead time from acceptance (own computation in the runner, `experiment.measured` selects by release).
- Scenario: `sw-daily-load95`.
- Policies: no choice. The user's idea instead: if more orders come than expected, more may be released, and fewer
  the next day; the phantoms should represent this, depending on the load.

Round 2:
- The user is unsure and asks where the boundary between the planner and nesting lies. Process at Fidentis: the
  planner has the current plan and the expectation for tomorrow and returns the capacity (print and mill) for
  nesting; nesting gets a list of orders with priorities, the free mill time and the free print time. The
  functionality is needed, but it need not be part of the thesis.
- Phantom rule, order of the runs, seeds: open (follow the answer to the boundary question).

Proposal of this session (to confirm): the boundary is the capacity signal (N1) of math/33, read from the plan with
the phantoms; nesting itself stays a fixed stand-in (N4), the same for every planner. No runs yet.

Round 3 (after the boundary was explained from math/33 §1: nesting is the release function above the planner, the
planner's only output to it is the capacity signal (N1); nesting in the experiments is the fixed stand-in (N4)):
- (N1) against (124): both as variants. (N5) stays the common, planner-independent reference; (N1) from each
  planner's plan with phantoms is a variant (own session, full Definition of Done). Measured from acceptance.
- Policies now with (N5): `rule` and `cpsat-phantoms`, each with a no-norm reference on the same code state
  (the short runs of (144) kept no schedule or instance, so they cannot be re-measured by acceptance).
- Seed 3, 5 measured + 2 run-out days. Runs one after another, never in parallel.

Smoke test (rule, norm, 1 + 1 days, 2026-11-30): capacity_per_day 1500 (`average_daily_capacity(cal, 180, 2,
overtime=False)`, night run (160 + 200)/2 of a 4 x 5 day, as (118)/(122)); default_load 315 (`default_order_load`,
5 telescopes alone), `quota_size` 5 (the budget's telescopes per default order). The norm binds about 3 of the 4
daily orders already in the warm-up: budget 3000 - 1260 - wip(~700) = ~1000 min = ~16 telescopes = 3 orders of 5.
The pool grows; release mostly by the timing rule. A looser variant (3 days + reserve, or 2 days without) was put
to the user; the question was declined and the user said "Continue", so the runs use the chosen norm.

Round 4 (2026-12-01): add the looser norm 3 days + reserve (arm `norm3`) for `rule` and `cpsat-phantoms`, besides
2 days + reserve (user). Metrics as listed in the task, all over the orders accepted on the measured days (user).
