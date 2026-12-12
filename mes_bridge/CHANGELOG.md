# Changelog

`mes_bridge` only; thesis changes go to `math/protocol.md`. Newest first.

## Unreleased

- `publish.py` (2026-12-12): `uv run mes_bridge/publish.py v1.2.3` checks, tests, builds, pushes and tags the
  planner image in one command (`--build-only` for a local build); PUBLISH.md *Every release* uses it.
- A plan the checker rejects now shows in the MES (2026-12-12, found live): `Runner` keeps the newest rejection
  (`not_published`, first violation plus the count of the others) and `Runners` reports it as the scheduler error until
  a plan goes through. A rejection raises nothing, so the next step used to report no error and clear the message.
- After a rejected plan the next step plans completely instead of repairing (`MesFactory.replan`, 2026-12-12, found
  live: `shift_repair` "int + None" on the steps after a rejection). The factory keeps its last published plan,
  which may not cover every operation, or there is none: repairing it crashed (`KeyError` in `_unaffected` in the
  test). Test `test_a_plan_not_published_shows_in_the_mes_until_one_goes_through`.
- The checker owes no break on a day before the snapshot's day (2026-12-12, simulation `1e52655`, protocol (187)): the
  MES records no breaks taken, so from the second working day of a week every plan was rejected.
- `.dockerignore` lets `.python-version` into the build context (2026-12-09): the Dockerfile copies it since the uv
  0.13.13 entry below, but the whitelist kept it out, so the image did not build from a clean checkout.
- A worker who leaves the problem no longer wedges the planner (2026-12-09, found on the dev stack: `KeyError` in
  `repair_plan` on every step since a worker was retired): `MesFactory.refresh` counts a worker the plan names but the
  problem no longer has as an instance change, so the step plans completely (the arrival profile) instead of
  repairing a plan that uses them. Their work and breaks leave the old plan first: CP-SAT gets it as a hint and
  failed on the lookup too (`tuple.index(x): x not in tuple`, then the SPT fallback). Checked over the plan, so a
  resume with a saved plan sees it too. The MES's new
  *Planned* switch per worker (MES `feat/planner-status-and-wake`) takes workers out the same way; a machine switched
  off was already a change (its options). `tests/test_resource_removed.py`.
- Step result reported to the MES (2026-12-09, user: a failing planner was visible only in its log): after each wake
  `Runners` sends `PUT /planning/scheduler/status` with why the step failed (per message the variants it failed,
  e.g. `BOUND, FREE: the print has no plannable machine`) or None once both went through, only when the result
  changed; a failed report is logged and not retried until the result changes again (an older MES answers 404). The
  MES shows it with the plan (MES branch `feat/planner-status-and-wake`); its *Run scheduler now* posts an ordinary
  event, so this image needs no change for that. Publish as `v0.2.0`.
- Dockerfile (2026-12-08, user): uv in the build stage from `ghcr.io/astral-sh/uv:0.13.13` (was 0.12.6), the version
  used locally. The build-backend pin is `uv_build>=0.13.13,<0.14.0` (was `>=0.12.6,<0.13.0`), here and in the
  thesis `pyproject.toml` (protocol (185)). Image built, `simulation` and `mes_bridge.runner` import.
- Merge of the thesis `main` (2026-12-08): `state.with_frozen_horizon` chooses its operations with the thesis's
  `control.stability.frozen_keys` (not overdue, predecessors started or fixed, a batch whole, a prefix per machine)
  and keeps a planned break only from t on and clear of started work, as `stable_planner` does; the bridge's own rule
  of 8.5 is gone. Main's bridge called `sim.snapshot.with_frozen_horizon` alone, which froze yesterday's operations
  and breaks before t (C6; `test_the_next_day_plans_without_the_phantoms_of_yesterday`). `uv.lock`: the thesis's
  new dependency `joblib`.
- Demo scenario, overtime check (2026-12-01, user): after the overrun print (step 7), both variants' attended steps
  must lie inside the day plus overtime, from the problem's calendar as the bridge maps it; the detail counts the
  steps in overtime. The scenario runs on the wall clock, so it cannot force a repair into overtime: 34 / 34 passed
  with 0 steps in overtime. The helper was checked offline on a made-up plan (past overtime, before the day, a Saturday).
- `policy.repair_overtime` (2026-12-01, user): the thesis policy's option, on in `scheduler.json`. The repair may move
  a step into overtime up to the overtime window; off, a step planned in overtime that moved by minutes jumped to the
  next shift (captured 8.5d: +4320 min over a weekend, so the GA replanned; on: at most 90 min, checker clean).
  Default off; on in `tests/e2e/demo_config.json` too (user).
- A run started out of the planned order (2026-12-01, 8.5d): `MesFactory.current_plan` moves its steps not started
  yet (the removal) right behind its started ones when another run is planned before them on that machine; the
  repair orders a machine by planned start and put the other runs inside the started run (C9, the plan was not
  published). Test with the captured live case (`tests/data/repair_run_started_out_of_order.json`).
- The runner logs why a plan was not published (2026-12-01): up to five of its violations, `  not published: [C..]`,
  after the step's line (found end to end, 8.5b: a rejected step said only "1 not published").
- End to end (2026-11-30, task 8.5), two fixes found by it: the plan as executed (`MesFactory.current_plan`) leaves
  out operations the instance no longer has (yesterday's phantoms, a cancelled order; the repair raised a KeyError);
  the frozen horizon (`state.with_frozen_horizon`, now with `ci`) no longer freezes an overdue operation (planned
  before t, not started) at its past start (C6, the arrival plan was rejected), nor its successors, a batch it is
  in, or an operation the instance no longer has.
- Forecast keys (2026-11-30, task 8.4): phantom steps are published as `forecast:<id>:<task>` (`phantoms.forecast_keys`,
  in the factory and the proposal worker); the MES (e572ba3) shows them greyed as a forecast in the team plan only.
- Phantom orders (2026-11-30, task 8.3): the bridge reads `GET /planning/forecast` and plans round(mean of the next
  working day's weekday) clones of the MES's template order, released at that day's start, due `lead_days` later,
  ids stable per day (`phantoms.py`; `SchedulerConfig.phantoms`, default on). The factory and the proposal worker
  both add them, so an applied proposal covers the same phantoms. They are published under their order keys, which
  the MES does not serve until task 8.4. Fix found with it: an assumed print no longer mixes orders of different
  arrivals (V21 refused the instance); arrived orders on one assumed print take its latest arrival, phantoms get
  prints of their own.
- Arrivals with their own solver (2026-11-30, task 8.1): `SchedulerConfig.arrival` plans a step whose set of
  operations changed; every other automatic step uses `solver`. The frozen horizon is now the longest solve
  (`max_solve_seconds`), not one time limit. `scheduler.json` (GA reschedules, CP-SAT plans arrivals and proposals)
  is the image's configuration; before, the image planned everything with the rule.
- Thesis changes (2026-11-28): `policy.change_budget` is removed (the thesis dropped the change budget; a config
  with it is now rejected as an unknown key). `cpsat_planner` without a solution returns its own rule plan with
  status `FALLBACK` (and `solver_status`); the solver reads that as no plan and uses its configured rule, as before.
  `with_frozen_horizon` now calls the thesis's `simulation.sim.snapshot.with_frozen_horizon`.

- Docker image for the MES (2026-11-27): `Dockerfile` (built from the repository root, both packages installed
  non-editable, runs `mes_bridge.runner` as a non-root user, state in the volume `/data`, secrets only from the
  environment), a root `.dockerignore` that admits only the packages, and `PUBLISH.md` (push to
  `ghcr.io/fidentis-gmbh/mes-planner:<version>`). The thesis' torch is now an optional extra, so the image is 364 MB.
  Checked against the demo MES: dry run, publish, events (401 with a wrong token), resume after a restart. The MES
  side: service `planner` (profile `planner`) and `docs/deployment/planner.md` in the MES repository.
- Merge of the thesis `main` (2026-11-26): `adapt_plan` now skips the repair when the factory ran as planned
  (`_unaffected`). `MesFactory.current_plan()` copied a running step's expected end into the plan, so an overrun
  looked as planned and its successors were not moved. The plan as executed now keeps the planned length from the
  real start (as in the DES). A step running longer within its slack is therefore republished once with its new end
  (before: not republished); nothing else moves.
- Review fixes (2026-11-25): a fact the bridge cannot map no longer ends the process (`_loop` retries a failing
  `next_wake` after `RETRY`); a requested proposal starts even when the automatic step fails (`Runner.tick`); a
  restart with assignments resumes instead of replanning completely (`MesFactory.refresh` takes the pins after a
  restore as the baseline; shortcut: a pin changed while the bridge was down counts only with the next change); a
  discarded proposal's CP-SAT solve also stops between two objective levels (thesis, protocol (134)).
- Demo (slice 7, task 7.7): `demo_config.json`'s thorough profile at 30 s per level (was 60), so a proposal takes at
  most 2.5 min (measured 125-148 s); `DEMO.md` step 8 walks the planned nesting flow, and the scenario count is now
  32 checks.
- A discarded proposal stops its solve (user 2026-11-24): the BOUND runner's `ProposalWorker` and the thorough
  planner share a `threading.Event`, the thesis CP-SAT stop hook (`cpsat_planner(stop=)`, protocol (133)). While a
  solve runs, each step asks the MES about its proposal; once it is no longer SOLVING (discarded, or replaced by a new
  request) the event is set, CP-SAT ends at once, and nothing is reported (`Stopped`; no rule fallback in
  `SolverConfig.planner`). The GA runs to its limit (shortcut). Tests: `test_proposals.py`, `test_config.py`.
- The long solve, watched (slice 7, task 7.5a): `ProposalWorker` sends `expected_by` with SOLVING (now + the
  thorough profile's `SolverConfig.max_solve_seconds` + 1 min: CP-SAT's limit times the worker objective's five
  levels, the GA's once, 0 for a rule), so the MES shows "ready by". On its first step it fails every SOLVING
  proposal it does not run ("the scheduler restarted"): a solve lost with the old process would otherwise show as
  solving forever. A thorough solve may take up to 30 min (user): `time_limit: 360` for CP-SAT with the worker
  objective. Tests in `test_proposals.py` (3).
- A proposal the fast rule planned says so (user 2026-11-24): when the thorough planner found no plan and fell back
  (`planner.last['fallback']`, e.g. CP-SAT infeasible on real data, finding uu), `ProposalWorker` publishes the
  schedule with a note (`PUT .../schedule?note=`, the MES stores it in the proposal's `message`); the proposal is
  READY all the same. `MesClient.publish_proposal(note=)`; test `test_a_proposal_the_fast_rule_planned_says_so`.
- After a nesting (slice 7, task 7.4; user 2026-11-24: nothing re-optimizes the plan unseen): new `mapping.py`.
  `MesFactory.refresh` treats an operation set that changed only by renaming (the parts moved from assumed to real
  plates, prints or blanks) as no arrival: `map_plan` gives every real owner the machine, workers and start of the
  assumed one its parts were on, `step` re-times it (`retime`: `dispatch_plan` narrowed to those machines and
  workers, each operation released at its mapped start and ranked by it, ties by due date) and records a `MAP`
  decision; a result the checker rejects falls back to the complete rescheduling. The shift repair was tried first
  and failed on the recordings (an assumed print of three plates split into a real print of two and a new assumed
  one: overlapping runs on the printer, a run straddling another on the mill, a non-converging order). Recordings
  `tests/data/problem_before_nesting.json`, `problem_after_nesting.json` (scratch MES, `mes_driver.py
  record-nesting`), tests `tests/test_mapping.py` (5: successors, MAP not REPLAN, the urgent print keeps its slot and
  printer and the left-over one is queued after it, no step changes worker or machine or moves earlier, an arrival
  is still a complete rescheduling). `demo_scenario.py` step 11 (nesting the order the proposal planned).
- Proposals (slice 7, task 7.3; user 2026-11-24: the long solve runs on request, in the background, and the planner
  applies or discards it): new `proposals.ProposalWorker` takes the oldest REQUESTED proposal of the MES
  (`/planning/proposals`), sets it SOLVING, solves the what-if problem (the selected orders planned) with the thorough
  profile in its own thread and publishes the schedule to the proposal (READY), or reports FAILED with why; a
  proposal discarded meanwhile refuses the publication (409) and the solve is dropped. One solve at a time; the
  automatic steps go on with the fast profile. The BOUND `Runner.proposals` (replaces `Runner.thorough`) starts it
  after each step and, once the planner applied one, takes its plan over before the next step (`restore`, anchor at
  now), so the new orders are repaired, not replanned. `once.solve(planner=)` and `Outcome.plan`;
  `MesClient.proposals / proposal / proposal_problem / proposal_status / publish_proposal`; `api.ProposalStatusIn`,
  partial `api.ProposalOut`. Fix found end to end: `MesFactory.refresh` compared machine options (and pins) over all
  operations, so the step after the take-over saw the new order's operations as a machine change and replanned with
  EDD (makespan 12420 -> 16410 min); now only over operations the last instance had too (a new one is the set
  change). Tests `tests/test_proposals.py` (7, one reproducing the replan), fake MES proposal endpoints,
  `test_contract.py`; `demo_scenario.py` step 10 (planned flow, Plan selected, apply, take-over).
- Two solver profiles (slice 7, task 7.2; user 2026-11-24: a long solve is never automatic): `SchedulerConfig.solver`
  plans every automatic step, `thorough` (new, optional) only a requested proposal (`thorough_planner()`, held by
  `Runner.thorough` for task 7.3, never used in `tick`; since 7.3 by `Runner.proposals`). Demo config renamed `tests/e2e/demo_config.json`: EDD rule
  automatically, CP-SAT (worker objective, 60 s) thorough; `demo.ps1 -Solver config|rule`. `demo_scenario.py` check 1
  covers arrived orders only (orders ready for planning are planned by the MES fill by design); 22/22 again, re-solves
  1-2 s. Tests: `test_config.py` (profiles, invalid thorough), `test_runner.py` (automatic steps never call it).
- Planned nesting flow (slice 7, task 7.1): in the MES setting `nesting_flow = PLANNED` an order reaches the scheduler
  once planned, before DATA_PREP_SECONDARY nested it, so its secondary parts have no plate and its print and plate
  steps are keyed per order. New `assumed.assume_plates` (called in `MesFactory.refresh` and `once.solve`) gives each
  such order an assumed plate and fills the plates in due-date order into assumed prints of up to
  `PLATES_PER_PRINT = 4` (user, 2026-11-24; stable `uuid5` ids per grouping), renaming the per-order keys to job and
  carrier keys; `once.steps(aliases=)` publishes each step under the MES's own keys again. DATA_PREP_SECONDARY is
  mapped (an order operation); a finished one is left out (`instance.is_mapped`): it decides nothing, and nestings
  clicked through within one minute clashed as frozen facts (C12, found with the recording). Recording
  `tests/data/problem_planned_flow.json` (scratch MES, 2026-11-24), tests `tests/test_assumed.py` (8). Checked live:
  both un-nested orders fully planned by the scheduler, nesting with a worker, one assumed print, order tab and Team
  plan show it.
- Overtime: `api.ProblemCalendarOut.max_overtime_minutes` (default 0, so older recordings still load) is the MES
  planning setting of the same name (spec decision 20: global, default 0); `instance._calendar` passes it as
  `Calendar.max_overtime` instead of the hard-coded 0. `tests/data/openapi.json` refreshed from the MES. Test
  `tests/test_instance.py::test_the_calendar_takes_the_mes_max_overtime_and_defaults_to_none`.
- Keep-alive: the MES serves a schedule only while it is younger than the planning setting `scheduler_stale_minutes`
  (default 30), else it shows "Scheduler offline"; the bridge published only on a change, so a quiet stretch
  (overnight, an unchanged FREE variant) marked a healthy scheduler offline. `MesClient.settings()` reads
  `GET /planning/settings` (`api.PlanningSettingsOut`, other fields ignored); `MesFactory.last_published_at` and
  `keep_alive(stale_minutes)` republish the current plan unchanged (through `update_plan`, so checked) once the last
  publication is older than half the threshold (also the first tick after `restore()`); `Runner.tick` calls it per
  variant after the step (a failure is logged, the step stands) and `next_wake` wakes at the deadline ("keep_alive").
  Cost: one extra schedule row per variant every stale/2 minutes while nothing changes. Tests `tests/test_runner.py`
  (5 new), `fake_mes` serves the settings.
- Startup: `runner._login_when_up` retries the login while the MES is unreachable (`OSError`, e.g. connection
  refused) every 5 s, up to 60 attempts (about 5 min), then re-raises; one log line per retry. An HTTP error
  status (`MesError`, e.g. 401) is raised at once. Tests `tests/test_runner.py` (3 new).
- `instance._options`: a machine whose MES status is DOWN or DECOMMISSIONED is no option of a step (the export
  lists it with its status); kept if a started task runs on it (the snapshot freezes that operation there) or if
  it would leave the step without a machine (warning logged, a repair follows). A status change changes the built
  instance, so the factory's change detection sees it (a complete rescheduling). `state.out_of_service` then removes
  such a machine per operation from every operation not started (options are per step in the format, so a started
  print would otherwise keep it open to the whole step); runner and `once` both apply it.
- Showcase: `tests/e2e/demo_db.py` (demo database), `mes_driver.py demo` (three arrived orders with due dates, a
  second printer), `tests/e2e/demo_scenario.py` (the showcase of `DEMO.md` end to end over the MES API: 22 checks).
- 6.1: bound and free (decision 4). `state.pin`: in BOUND an MES assignment pins every operation of its step that
  has not started: the assigned machine is its only option (for the whole run: setup, main and removal share one
  machine), the assigned worker the only qualified one; on the compiled instance, where both are per operation (in
  the format they are per step, shared by the carriers). A started step keeps its facts; a pin naming a machine or
  worker the operation cannot use is skipped and reported (`Pins.skipped`). FREE ignores the assignments.
  `MesFactory(variant=...)` publishes its variant; in BOUND a new, changed or removed pin is an instance change (a
  complete rescheduling, decision 18), since a repaired plan would break the new pin and never pass the checker.
  `runner.Runners`: one `Runner` per variant (own factory, anchor and state directory), one event queue, every wake
  steps each variant, BOUND first, and one failing variant does not stop the other. `SchedulerConfig.variants`
  (default both; FREE can be left out if two solves are too slow). `mes_bridge.once` publishes each configured
  variant. Tests `tests/test_variants.py` (14).
- 5.2: the frozen horizon (decision 19). CP-SAT and the GA plan from the snapshot plus every operation of the
  current plan that has not started and is planned to start before t + the time limit (whole minutes, rounded up):
  fixed with its planned machine, times and workers (`state.with_frozen_horizon`, after Shiau, Chen & Fan 2026 as
  math/05 records it; the thesis has the frozen horizon as an open point, so it lives in the bridge). The rule
  plans at once, so its horizon is 0. Tests: the fixed operations and their fields, no horizon, CP-SAT keeps them
  and its plan passes the checker against the real snapshot, the horizon per solver.
- 5.1: CP-SAT and the GA in `SchedulerConfig.solver` (`kind`: `rule` | `cpsat` | `ga`; `objective`: `worker`, the
  thesis worker objective with the cutoff buffer as in `simulation.experiment`, or `makespan`; `time_limit` in
  seconds; `deterministic_time` for CP-SAT; `seed`). CP-SAT runs on one thread, so a seed reproduces a plan.
  Shortcut: without any due date the worker objective drops its two due-date levels (the thesis objective refuses
  an instance without due dates; the MES due date is optional). Fallback: a solver that returns no plan for every
  operation (no solution in time, an infeasible model) hands over to the configured rule; `planner.last["fallback"]`
  says why. The snapshot now carries today's break as taken once its window has begun (`state.taken_breaks`,
  assumption: the earliest start in the window clear of the worker's frozen work), because the MES records no
  breaks and CP-SAT otherwise owes a break whose window is past and postpones it into the night (infeasible on
  every recording). Tests: both solvers and objectives on two recordings, with due dates, the objective's levels,
  the fallback on `problem_mill_prep.json`, 8 for the taken break.
- 4.3: breaks (decision 21). The calendar takes the break window and length from the problem (the MES's
  `planning_setting`, no longer hard-coded 12:00 / 60 min); the published schedule carries the plan's breaks (one
  per worker and day, `schedule_breaks`), from the one-shot command and the runner. Recordings re-made with the
  new calendar fields.
- 3.3b: `mes_bridge.config.SchedulerConfig` (decision 9; Pydantic, `extra="forbid"`, JSON via `--config` on the runner
  and the one-shot command): the solver (a sequencing and an assignment rule of the thesis), the rescheduling policy's
  thresholds (math/05 §3) and the safety-poll interval. CP-SAT and the GA join in 5.1, the frozen horizon in 5.2.
- 3.2: a rework round (decision 8). While a plate's rework request is open, the MES has its QM done (suppressed) and
  REWORK open; the bridge plans the thesis route QM -> REWORK (a mill run per plate) -> RECHECK -> sawing, so sawing
  and the primary finishing wait for the re-check. RECHECK has no MES key until QM reopens (an instance change), so it
  is planned but not published. Shortcut: REWORK's per-telescope attended minutes go into its run (setup = the base).
  Decision 8's estimates (params until the job exists, then the entered minutes) come from the export; a MES test
  pins it for a mill job.
- 3.1c: a third recording `problem_blank.json` (both orders' primary parts on one formed blank) in every
  recording test. Fix it found: one MES task can stand for several single-operation steps (a DATA_PREP_PRIMARY over
  two orders); the snapshot splits its time into consecutive pieces, one per step, so the worker is not frozen twice
  at once (`state._one_task_one_worker`). `tests/e2e/mes_driver.py seed --both` seeds an order with both lanes; the
  end-to-end run passed with it (25 steps planned over the wire, the served plan entirely from the scheduler).
- 3.1b2: the PRIMARY lane on blanks (B2 (1) A). A blank is the primary mill job's once DATA_PREP_PRIMARY formed it,
  before that one assumed blank per order (`B:<mill job>` / `B:<order>`). Blank milling (MILL_PREP_PRIMARY setup +
  run, REMOVE_MOUNT removal) and the flipped milling (PREP_MILL_FLIPPED setup + run) are given runs per blank;
  Gegenbetten (work, then curing as an unattended rest) and the removal from the blank (the separating step) are
  `per_carrier` steps; data prep, primary polishing and finishing are order steps. Per-carrier steps take the
  params' base once per carrier as the estimator base (math/21 §4), the rest of the MES minutes as part times. QM
  waits for its orders' primary polishing, inspection for the primary finishing (the cross-lane joins). Shortcut:
  REMOVE_MOUNT's per-part minutes (10 + 2 per part) are added to the blank's run, since a run's removal is one value
  per step; the mill's time stays exact, the worker misses 2 min per part. The interim `MAPPED` filter now lists the
  whole route.
- 3.1b1: the SECONDARY lane to the packaging. QM and sawing are `per_carrier` steps (one run per plate, main =
  sum of part times, estimator fixed 0 / share 1; the plate's MES minutes split over its parts; QM on the mill the
  MES params name); support removal, grinding, steam cleaning, polishing, inspection, documentation and packaging
  are order steps. SAWING is now the real separating step. The PRIMARY lane and its joins follow in 3.1b2.
- The MES export covers the whole route since 3.1a; `ProblemPartOut.mill_job_id` added (model, `openapi.json`
  copy, recordings re-made). Until 3.1b the bridge maps only the slice-1 steps (`instance.MAPPED`, a marked
  shortcut); the rest stays the MES fill's. The recorded print runs 3000 min, so its expected end lies after any
  recording time (the MES floors an end in the past to now + 15 min). Contract test: `SchedulerStateEnum` (the
  plan's) excluded.
- End-to-end (task 2.4): `tests/e2e/mes_driver.py` (MES side: seed an arrived order, then start / finish the mill
  data prep and start and hand off the print through the MES's services, each commit posting its event). Passed
  against this branch's MES and a running `mes_bridge.runner`: every transition woke the bridge within 0.5 s, the
  overrunning print led to a new publication, and `GET /planning/plan` served it (`scheduler` ONLINE, SECONDARY lane
  `SCHEDULER`, the tail `MES_FILL`). Fixes it found: a frozen operation lasts at least one minute; frozen operations
  keep the model's precedence and the snapshot time covers every finished end (`state._consistent`: whole minutes
  where the MES has seconds); `MesFactory.current_plan()` is the plan as executed (the real machine, workers and
  times of a started step, since a worker may start it differently than proposed). Tests for all three.
- State on disk (decision 22): `mes_bridge.store.Store` keeps `anchor.json` (epoch, anchor, the plan last published,
  its publication id; written atomically) and `decisions.jsonl` per variant under `--state-dir`
  (`mes_bridge_state/`, git-ignored). `Runner.resume()` continues from it only if the MES's current schedule of
  the variant is that publication and the epoch is this week's; otherwise the first step is a complete
  rescheduling. `MesFactory.restore`, `MesFactory.publication`. Tests `tests/test_store.py` (6: save and decisions
  per step, resume, someone else published, another epoch, an unreadable file, nothing saved).
- The long-running scheduler: `python -m mes_bridge.runner [--url] [--host] [--port]` (secrets
  `MES_SCHEDULER_PASSWORD`, `MES_EVENTS_TOKEN` from the environment). `runner.event_server`: `POST /events` with
  the shared bearer token (401 without, 400 for a body that is not a JSON object, 404 elsewhere), into a queue.
  `Runner`: one `factory.step` per wake for all events since the last (merged); next wake = the earliest of
  OVERDUE (a running step's expected end), PLANNED_START (a planned start), the policy's period and the safety
  poll (5 min); a failing step (MES down) is logged and retried at the next wake. `MesClient` logs in again once
  on a 401 (the 8 h token). Tests `tests/test_runner.py` (12; the event server on a real local socket).
- `mes_bridge.factory`: `MesFactory`, the MES as a `simulation.control.rescheduling.Factory` (snapshot from the
  problem, the plan last published in operation order, `update_plan` checks against the snapshot and publishes;
  a plan with violations is recorded in `rejected` and not published), and `step` (fetch, rebuild the instance; a
  changed set of operations is `adapt_plan`'s `arrived` case, decision 18; a planner plan the checker rejects is
  recorded, the factory keeps its plan). Tests `tests/test_mes_factory.py` against the shared `tests/fake_mes.py`:
  first step plans completely, an unchanged state publishes nothing, a longer print is repaired and published, a
  changed set of operations reschedules completely, facts that break a rule block the publish.
- One-shot scheduling: `python -m mes_bridge.once [--url] [--dry-run]` logs in as the scheduler (password from
  `MES_SCHEDULER_PASSWORD`), fetches the problem, plans with the SPT rule from the snapshot, checks it and
  publishes it as the BOUND schedule; a plan with violations is printed, not published (decision 23).
  `mes_bridge.client` (standard-library HTTP, swappable `send` for tests); `once.steps` turns the plan into one
  schedule step per open MES step (attended until the handoff or the end of the worker's share). Unit tests
  against a fake MES replaying the recordings; `tests/test_integration.py` against a running MES of this branch
  (skipped without `MES_IT_URL`).
- `mes_bridge.state`: `id_map` (MES key → its compiled operations in time order: AM_PREP = print setup + run,
  PART_POWDER_REMOVAL = removal, the mill chain likewise, every other step one operation) and `build_snapshot`
  (a started MES task freezes its operations: done with real times, running with the MES's expected end, at
  least t + 1; the handoff ends a setup and starts the run). A done step without a start, a started task without
  a worker, a worker outside the instance or a machine the operation cannot use raise `MappingError`. Tests:
  both recordings replan with `spt` from the snapshot and pass `check_schedule`; setup still running, handed off
  and finished; one negative test per rule. Recordings re-made with a consistent timeline (one worker, no
  overlap, the print after its mill data preps) by `tests/data/record_problems.py`, now kept here.
- `mes_bridge.instance.build_instance`: MES problem → thesis `Instance` (slice 1, SECONDARY lane). Plates are
  carriers; the print a given run per AM job (AM_PREP = setup + main, PART_POWDER_REMOVAL = removal), the
  secondary mill a given run per plate (MILL_PREP_SECONDARY = setup + main, SECONDARY_PLATE_REMOVAL = removal);
  cleaning, heat treatment, blasting carrier steps without runs (cleaning and blasting as s-batches of the MES
  linear form); DATA_PREP_SEC_MILL an order operation. Step shape from `params`, run and order minutes from the
  operations (an entered job estimate wins). Epoch Monday 00:00 in the MES time zone, minutes rounded up,
  instants before it clamped to 0; global calendar (shift = daily minutes + break). Shortcuts, each marked in
  the code: break 12:00 / 60 min until 4.3; REWORK left out until slice 3; the last carrier operation in scope
  takes the separating role the format needs (V14); an overdue due date clamps to the first cutoff after release;
  the oven is a worker step with an unattended rest and no p-batch (no oven machine in the export). Anything
  else the format cannot hold raises `MappingError`. Tests: both recordings map, compile, plan with `spt` and
  pass `check_schedule`; hand values; one negative test per `MappingError` rule; a V14 failure surfaces.
- `mes_bridge.api`: hand-written models of `GET /planning/problem` and `PUT` / `GET /planning/schedule`
  (`extra="forbid"`, MES enums as strings). `tests/test_contract.py` compares them field by field with the
  checked-in copy `tests/data/openapi.json` (decision 15); a detector self-test. Recorded problem responses
  `tests/data/problem_mill_prep.json` (two orders on two plates of one print, one mill job formed, one mill
  data prep running) and `problem_printing.json` (both mill jobs formed, AM_PREP handed off), from the MES
  test helpers of `tests/services/test_planning_problem.py` via a temporary test (not committed).
- Skeleton: own uv project with an editable path dependency on `simulation` (no workspace, so the thesis lock
  stays untouched); test that `src/simulation` never imports `mes_bridge`.
