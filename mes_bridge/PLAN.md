# MES scheduler integration: implementation plan

Slices 1-6 were driven by a self-paced `/loop`; slice 7 runs task by task on the user's go, without the loop.
**Read this file top to bottom before every task.**

- **Design (binding):** MES spec `docs/specs/2026-11-22-scheduler-integration-design.md` (decisions 1–23) and
  ADR `docs/adr/0003-scheduler-publishes-a-stored-schedule.md`. If the code disagrees with the spec, that is a
  Blocked entry, not a silent fix.
- **Repositories (work only in these worktrees):**
  - simulation: `C:\Users\pauls\code\fidentis\simulation\.claude\worktrees\planner-api-loop-design-e38416`
  - MES: `C:\Users\pauls\code\fidentis\PROD_DATA_MES_V2____postgres-dbms\.claude\worktrees\planner-api-loop-design-d4a13c`
- **Rules:** each repo's own `CLAUDE.md` applies inside it. `mes_bridge/` is not thesis code: it keeps its own
  `CHANGELOG.md` and gets no `math/protocol.md` entries. A change to `src/simulation/` is thesis code: full
  `CLAUDE.md` rules there (math/, protocol entry, zero-disturbance and negative tests).
- **No stop for approval between tasks or slices:** the per-step approval of the simulation `CLAUDE.md` is
  replaced by the slice summary comment on the PRs (user, 2026-11-22). Commit, push and draft PRs are allowed
  (user, 2026-11-22).
- **Safe when merged with no scheduler running** (MES targets `main` of a production system): the `scheduler`
  user is never seeded with a default password (credentials from the environment or a one-off script; documented
  in `docs/backend/authentication.md`); the event listener does nothing when `SCHEDULER_URL` is unset; with no
  schedule rows `GET /planning/plan` returns what it returns today plus `source`, pinned by a test.

## Prerequisites (user)

- [x] `gh` logged in (checked 2026-11-22).
- [x] Claude Code permissions allow `git push` and `gh pr …` without a prompt in both worktrees (worked 2026-11-22).
- [x] ~~Local MES backend on port 8080 with its database~~ Not needed: 8080 runs the main branch (left alone);
  this branch's backend runs on 8091 against scratch databases named `mes_demo*` (`tests/e2e/demo_db.py`,
  `demo.ps1`), dropped after.

## Each round

1. Read this file, the MES spec and both `CLAUDE.md` files.
2. Read new comments on both PRs (`gh pr view <n> --comments`; the last read time is in the log). A question
   or "stop" from the user → `## Blocked`, stop the loop.
3. `## Blocked` has an unanswered entry → stop the loop.
4. Check CI of the last push (`gh pr checks`). Red → fixing it is this round's task. The simulation repo has no
   CI: "no checks reported" is not red.
5. Take the first unchecked task of the current slice. Test first where there is logic.
6. Run the gates (below). All green, not only the new tests.
7. Update docs by each repo's rules (MES: the doc table in its `CLAUDE.md`; simulation: `math/` + protocol only
   for `src/simulation/`; `mes_bridge/CHANGELOG.md` for the bridge).
8. Tick the task, add one log line (date, task, commits, findings).
9. Commit per repo (`slice N: <what>`, attribution line from the system reminder), push.
10. Slice complete → post a summary comment on both PRs (new, findings, open, commit range), then continue.
11. Everything ticked → final summary comment on both PRs, stop the loop.

**A decision that is the user's** (scope, model change, trade-off not settled in the spec) → write it under
`## Blocked` with a recommendation, post it as a PR comment, stop the loop. Facts are never the user's job:
look them up.

**Never:** merge; force-push; push to `main`; mark a PR ready; read or write the MES database from the bridge;
touch production (`deploy/`, `docker-compose.prod.yml`); skip the zero-disturbance or negative tests;
baseline a CI error.

**Pacing:** after a round, wake again in 60 s; while waiting for CI, wake after the CI's usual duration.

## Gates

- simulation: `uv run pytest` (repo root).
- mes_bridge: `uv run pytest` in `mes_bridge/`; integration tests against `localhost:8080` when it is up. If it
  is down, say so in the log; those tests do not count as passed.
- MES backend (`backend/`): `uv run pytest`, `uv run ruff check .`, `uv run ruff format --check .`,
  `uv run mypy app`, `alembic check`.
- MES frontend (`frontend/`, when touched or after API changes): `npm run generate_local:api` leaves no diff,
  `npm run check`, `npm run lint`, `npm test`.

## Slices

### Slice 1: boundary (export → rule → publish → Team plan)

- [x] 1.1 Commit the design docs (MES: ADR 0003, ADR 0002 status, spec, `CONTEXT.md`; simulation: this file,
  `CLAUDE.md` line). Push both branches, open one **draft** PR per repo into `main`; the description carries the
  slice checklist. PRs: MES FIDENTIS-GmbH/PROD_DATA_MES_V2____postgres-dbms#160, simulation
  PaulSeipl/factory-simulation#1.
- [x] 1.2 `mes_bridge/` skeleton: own uv project, editable path dependency on `simulation`, `CHANGELOG.md`, a test
  that `src/simulation` never imports `mes_bridge`. MES CI is unaffected (bridge lives here).
- [x] 1.3 MES: `scheduler` service user (created by `scripts/create_user.py --allow-no-worker`, never seeded; bearer login) and the `schedule` tables (append-only, variant,
  `snapshot_as_of`, steps, breaks) with migration; `PUT` / `GET /planning/schedule`, write restricted to the
  service user. Tests incl. one negative test per validation rule.
- [x] 1.4 MES: `GET /planning/problem` for the SECONDARY lane (decision 11), one read transaction, reusing the
  node gathering of `services/planning/plan.py`. Tests. **Reopened 2026-11-23:** add jobs (prints, mill jobs) with their parts and each order's secondary parts (decision 11); carrier-grain keys (B1). Done 2026-11-23.
- [x] 1.5 Split 2026-11-23 into three rounds (too big for one):
  - [x] 1.5a MES: `params` in the problem export (the `task_planning_params` rows of `SCOPE` and the AM / MILL job
    rows; an extension of decision 11, decision 8 already rests on them). Bridge: hand-written models for problem
    and schedule + contract test against a copied `openapi.json` (decision 15); a recorded problem response from the
    `two_plates` test state. MES test: params and the exported units reproduce each carrier's minutes.
  - [x] 1.5b Bridge: problem → `Instance` (schema of `src/simulation/model/instance.py`). Global step shape from
    `params` (`setup + setup_per_carrier × carriers` is the PLATE formula); per-instance values only where the format
    is per instance: print and mill as given runs (one per AM job, one per plate), `Run.duration` = exported main
    minutes; order operations `Operation.duration`. Time epoch (decision 17: Monday 00:00 Europe/Berlin of the
    bridge's start week, `Calendar.origin = 0`, minutes rounded up, aware subtraction). Calendar (decision 20) with
    today's break 12:00 / 60 min hard-coded until 4.3 (stopgap). REWORK left out until slice 3 (its predecessor QM
    is out of scope). Times before the epoch clamp to 0; an overdue due date clamps to the first cutoff at or after
    release (tardiness understated, logged). `Instance` validation is the loud failure; tested.
  - [x] 1.5c Bridge: `Snapshot` and the id map instance ids ↔ MES keys, matching how `operation_graph` and
    `snapshot()` name carrier and run operations (setup / main / removal); AM_PREP = print setup + main (handoff
    ends the setup), PART_POWDER_REMOVAL = removal, the mill chain likewise. Unit tests on the recorded response.
- [x] 1.6 Bridge: one-shot command: fetch problem → `spt` → `check_schedule` → `PUT`. Integration test against
  the local MES.
- [x] 1.7 (split 2026-11-23: 1.7a backend done in MES f0007fe; 1.7b done in MES ce7c923: the `source` label in the Team plan
  with a design pass, and the "plan is computed on read" block in `AGENTS.md`, the file the MES's `CLAUDE.md`
  points to, rewritten for ADR 0003) MES: `GET /planning/plan` serves the latest schedule with the facts overlay, `source` field, fallback to
  `fill.py` when stale. Regenerate the client. Team plan shows it (design pass first). Docs: `architecture.md`
  §8a, `CLAUDE.md` plan block.

### Slice 2: events and the controller

- [x] 2.1 simulation (thesis): `Factory` Protocol (`snapshot`, `current_plan`, `current_breaks`, `update_plan`) in
  `control`; `adapt_plan` typed against it; `arrived` documented as "the instance changed". Zero-disturbance test
  green; protocol entry; `math/05` change log.
- [x] 2.2 Split 2026-11-23 into three rounds:
  - [x] 2.2a Bridge: `MesFactory` (the `Factory` over the MES: snapshot from the problem, the plan last sent,
    `update_plan` checks (decision 23) and publishes) and the controller step (fetch → instance changed? → `adapt_plan`
    with `arrived` = changed set of operations, decision 18). Tests against a fake MES.
  - [x] 2.2b Bridge: the long-running loop: `POST /events` (shared token), events merged per step, periodic trigger and
    safety poll, OVERDUE / PLANNED_START timers.
  - [x] 2.2c Bridge: `anchor.json`, `decisions.jsonl` per variant; restart check against `GET /planning/schedule`
    (decision 22).
  Original text: Bridge: `MesFactory` implementing it; long-running loop with `POST /events` (shared token), event queue
  merged per step, periodic trigger and safety poll, OVERDUE / PLANNED_START timers; `anchor.json`,
  `decisions.jsonl`; restart check against `GET /planning/schedule` (decision 22); instance change → complete
  rescheduling (decision 18).
- [x] 2.3 MES: `after_commit` listener posting events (decision 14), background, fire and forget; tests that a
  rollback sends nothing. Docs.
- [x] 2.4 End-to-end test: start, handoff, finish of a task in the local MES produce a new schedule.
  Procedure (2026-11-23, `mes_bridge/tests/e2e/mes_driver.py`): scratch database (`alembic upgrade head`,
  `initial_data.py`, `create_user.py --allow-no-worker` with a generated password), `mes_driver.py seed`, this branch's
  MES on 127.0.0.1:8091 with `SCHEDULER_URL=http://127.0.0.1:8766` and a generated `SCHEDULER_EVENTS_TOKEN`, then
  `python -m mes_bridge.runner --url http://127.0.0.1:8091 --port 8766`, then `mes_driver.py act <state>/BOUND/anchor.json`
  with the same `SCHEDULER_URL` / token (its commits post the events). Exit 0 = E2E OK. Drop the database after.

### Slice 3: PRIMARY lane, QM join, job tasks

- [x] 3.1 Split 2026-11-23 (B2 answered):
  - [x] 3.1a MES: the export covers every route step after the arrival (PRIMARY lane, QM, sawing, the secondary
    part steps, the order tail); QM and SAWING per plate (carrier keys, QM grouped by the plate's secondary parts);
    parts carry their mill job; arrival of an order without secondary parts = planned (earliest part creation, B2 (2)).
  - [x] 3.1b1 Bridge: the SECONDARY lane to the packaging (QM and sawing per plate, part and order steps).
  - [x] 3.1b2 Bridge: the PRIMARY lane on blanks and the joins (QM <- primary polishing, inspection <- primary
    finishing).
  Original 3.1b: Bridge: the full route in the `Instance`: one assumed blank per order until DATA_PREP_PRIMARY, then the
    mill job's blank (B2 (1) A); QM joining both lanes; SAWING as the real separating step; part and order steps.
  - [x] 3.1c Recordings with both lanes; end-to-end with a BOTH order.
  Original text: Problem export for the PRIMARY lane and the QM cross-lane join; order tail.
- [x] 3.2 Job tasks per decision 8 (estimator until the job exists, then the entered estimate); rework as instance
  change.
- [x] 3.3 Split 2026-11-23:
  - [x] 3.3a MES: `planning_setting.scheduler_task_types` (NULL = every route step after the arrival), set through
    `PUT /planning/settings`, narrowing the export.
  - [x] 3.3b Bridge: `SchedulerConfig` (Pydantic, JSON file): solver, rescheduling policy, safety-poll interval,
    horizon; the runner and the one-shot command read it.
  Original 3.3: Scope config (decision 9): MES planning setting for planned task types; `SchedulerConfig` JSON in the
  bridge.

### Slice 4: breaks

- [x] 4.1 MES: break settings in `planning_setting` (migration, `GET/PUT /planning/settings`, settings UI).
- [x] 4.2 MES: `fill.py` plans one break per worker and day (rule + test in `test_planning_fill.py`).
- [x] 4.3 Bridge: calendar from the problem incl. breaks (decision 20); schedule PUT carries breaks.
  - [x] 4.4a MES: `GET /planning/plan` lists the breaks in its window (`PlanOut.breaks`, with `source`); a served
    schedule's break replaces the fill's for that worker and day, also in the fill's calendar.
  - [x] 4.4b Frontend: breaks as gaps in My plan, the ribbon and Team plan (design pass first).
  Original 4.4: Frontend: breaks as gaps in My plan, the ribbon and Team plan (design pass first). Split: without
  the breaks in the plan response a gap cannot be told from idle time.

### Slice 5: CP-SAT, frozen horizon, fallback

- [x] 5.1 Bridge: CP-SAT (and the GA, `planners/ga.py`) selectable in `SchedulerConfig`, with time limit.
- [x] 5.2 Frozen horizon `t + time limit` (decision 19).
- [x] 5.3 MES: "scheduler offline" notice in the frontend; staleness threshold as a setting.

### Slice 6: bound and free

- [x] 6.1 Bridge: pins from assignments (decision 4), two variants with their own anchors.
  - [x] 6.2a MES: `GET /planning/plan?variant=` (BOUND default, FREE), `PlanOut.variant`.
  - [x] 6.2b Frontend: bound / free switch and suggestions (design pass first); accepting writes an assignment
    through the existing `PUT`.
  Original 6.2: MES: `GET /planning/plan?variant=`; frontend switch and suggestions; accepting writes an assignment
  through the existing `PUT`. Split: backend and frontend in separate rounds.

### Slice 7: planned nesting flow (user, 2026-11-24; each task needs the user's OK)

Why: nesting is manual today (the worker forms the print job in `DATA_PREP_SECONDARY` and nests the blank in
`DATA_PREP_PRIMARY`). With five orders the thorough solve takes minutes (CP-SAT worker objective: 92 s at a 30 s
limit, no plan at 10 s), so it must not run on every event. An MES-only rule, not a thesis rule (no automatic
nesting exists); a real nesting system later replaces only the grouping.

Flow, mode "planned":
1. *Planning → Ready for planning* (three general tasks done) = ready for nesting. The planner selects orders and
   presses *Plan selected*. Instead of typing an estimated done date per order, the MES asks the scheduler for a
   **proposal** (thorough solve, by hand): the selected orders join the plan with **placeholder carriers** (print
   runs grouped by due date, up to 4 plates per run; one blank per order). The placeholders are internal: not
   shown (not well founded), neither as groups nor as printer slots.
2. The solve runs **in the background**. When it is done, a toast says so, with a button to the **proposal page**
   (under Planning). The toast must reach the user on any page, so the frontend watches the proposal's status
   app-wide (layout), not only on the Planning page.
3. Proposal page: per order its spec (number of telescopes, tooth numbers, material), the proposed done date
   (prefilled, editable), and what changes for the orders already planned (finish dates earlier/later, steps
   changing worker or machine, what moves today). *Apply*: `plan_order` as today (parts, routes), the proposal
   becomes the plan. *Discard*: nothing changes, the orders stay ready for planning.
4. The nesting tasks (`DATA_PREP_SECONDARY`, `DATA_PREP_PRIMARY`) are then planned, assignable steps. On the queue
   page they get **their own section "Nesting"**, apart from the other tasks, since they decide the carriers and so
   the plan. The worker forms the print job there as today (the placeholder grouping is not suggested).
5. After a nesting: the bridge **maps** the real carriers onto the placeholders' times (no re-optimization) and the
   MES shows *Plan update pending: n orders nested since hh:mm*. *Update plan* starts the same background solve,
   toast and proposal page. Nothing re-optimizes the plan without the user seeing it.
6. Events in between (start, finish, overrun, machine down, assignment) stay automatic and fast (repair or a
   short solve), as today.

Mode "classic" (today, kept): arrival when `DATA_PREP_SECONDARY` is done, estimated dates typed by hand, the bridge
re-solves on arrival. Switch: planning setting *Nesting flow: classic / planned*.

- [x] 7.1 MES + bridge: setting `nesting_flow`; in "planned" an order arrives when planned (`plan_order`), its
  nesting tasks are in scope, placeholder carriers in the export (keys per order until the print job exists).
  - [x] 7.1a MES (2026-11-24): `planning_setting.nesting_flow` (CLASSIC default | PLANNED, migration `a4d8e2f61b37`),
    settings API and page (own Save, checked in the browser); `problem.export_nodes`: PLANNED arrives every planned
    order (`_planned_arrivals`) and scopes DATA_PREP_SECONDARY (`not_scoped(flow)`, also for the scope setting and
    the params). The export keeps per-order keys until the print job exists, so the placeholders live in the bridge
    (as B2's blanks), not in the export.
  - [x] 7.1b Bridge (2026-11-24): `assumed.assume_plates` (one plate per order, next fit by due date into prints of
    up to 4 plates, keys renamed, published back under the MES keys); DATA_PREP_SECONDARY mapped, a finished one left
    out. Checked live on a scratch database: both un-nested orders planned by the scheduler incl. the nesting.
  - Found on the way (2026-11-24): the order's planning tab read the MES fill, not the served plan, so it showed
    "Unassigned" and the fill's times on steps the scheduler had planned; fixed (MES `f68e5f3`).
  - Open: `PLATES_PER_PRINT` is a constant (the export does not carry the printers' plate slots); an order with a
    started nesting is still un-nested (its plates appear only when the nesting is done); the switch CLASSIC ->
    PLANNED changes the op set, so the bridge replans completely (expected).
- [x] 7.2 Bridge: two solver profiles (fast for events, thorough for proposals); the thorough one never runs
  automatically in "planned".
  Done 2026-11-24: `SchedulerConfig.solver` is the fast profile for every automatic step (event, arrival, poll,
  periodic) in both flows; `thorough` (optional, else `solver`) is held by the `Runner` for task 7.3 and never used
  in `tick` (test `test_runner.py::test_automatic_steps_never_run_the_thorough_planner`). The demo config
  (`tests/e2e/demo_config.json`, was `demo_cpsat.json`): EDD automatically, CP-SAT worker objective 60 s thorough.
  Scenario 22/22, re-solves 1-2 s (were > 30 s with CP-SAT); its check 1 now covers arrived orders only (orders
  ready for planning are the MES fill's by design). Measured and noted in `config.py`: CP-SAT's `time_limit` holds
  per stage of the worker objective (30 -> 92 s, 60 -> 183 s on 125 operations).
- [x] 7.3 MES + bridge: proposal variant (`PROPOSED`): request, background solve, status (requested, solving,
  ready, failed), publish, the comparison with the current plan, apply / discard.
  Design (2026-11-24): not a third schedule variant but a `scheduler_proposal` row (status REQUESTED -> SOLVING ->
  READY | FAILED, then APPLIED | DISCARDED; `order_ids`: the selected orders, empty for *Update plan*) whose schedule
  is a BOUND `schedule` row with `proposal_id` set, which `schedule.latest()` skips, so served plan, staleness and
  variants stay as they are. Selected orders are not planned yet (no parts): the proposal's problem is a what-if
  export, `plan_order` for them in a transaction that is rolled back (needs the planned flow, 422 otherwise). A new
  request discards the open ones. Apply: `plan_order` for the selected orders (estimated done date: the proposal's
  finish, editable), the proposal's steps published again as the current BOUND schedule, status APPLIED. The bridge
  solves with `thorough` in a background thread (automatic steps go on), publishes, sets the status; after APPLIED
  the BOUND factory takes the proposal's plan over (`restore`) before its next step, so the new orders are not
  replanned by the fast profile. Events: a proposal requested or applied posts `PROPOSAL`; the bridge also picks up
  REQUESTED ones on start and poll.
  - [x] 7.3a MES: table, migration, service, routes, events, tests. Done 2026-11-24: `orders.scheduler_proposal`
    (migration `f779eb8937c2`), `services/planning/proposals.py`, routes under `/planning/proposals` (POST request,
    GET list / one, scheduler only: GET `{id}/problem` in a writable REPEATABLE READ session that is rolled back,
    PUT `{id}/status` SOLVING | FAILED, PUT `{id}/schedule` -> READY; POST `{id}/apply` with `done_dates`, POST
    `{id}/discard`). The applied copy gets `solved_at = max(proposal's, now)` so a fast re-solve published meanwhile
    does not hide it. `PROPOSAL` also on DISCARDED (stops a running solve). 17 tests.
  - [x] 7.3b Bridge: client, proposal worker thread, publish and status, take-over after apply, tests. Done
    2026-11-24: `proposals.ProposalWorker` (one solve at a time in its own thread, thorough planner, SOLVING ->
    publish -> READY, FAILED with why, a 409 drops it), held by the BOUND `Runner` (`proposals`, replaces
    `thorough`): started after each step, an applied one taken over before it (`restore` + anchor at now).
    `once.solve(planner=)` returns the plan. Found end to end: the step after the take-over compared machine options
    with the instance before the apply and replanned (EDD replaced the proposal); `refresh` now compares pins and
    machine options only over operations the last instance had too. `demo_scenario.py` step 10.
  - [x] 7.3c MES: the comparison in `GET /planning/proposals/{id}` (finish per order now vs proposed, steps that
    change worker or machine, steps that move today). Done 2026-11-24: `proposals.compare`, both sides served plans
    (`build_served_plan(schedule=)` serves the proposal as if applied); a selected order's current finish is the
    fill's rough estimate, its proposed one the proposal's last order-keyed step.
- [x] 7.4 Bridge + MES: after a nesting, map real carriers onto the placeholders; *Plan update pending* notice.
  Done 2026-11-24: bridge `mapping.py`: the op set changing by renaming only (parts moved from assumed to real
  carriers, prints, blanks) is not an arrival; `map_plan` gives each real owner the assignments of the assumed one
  its parts were on (the first planned of several), `retime` re-times with the dispatcher narrowed to those machines
  and workers, released at the mapped start, ranked by it (ties: earlier due date). A plan the checker rejects falls
  back to the complete rescheduling. Why not the shift repair: on the recordings an assumed print of three plates
  became a real print of two plus a new assumed one; both inherit one slot and the repair failed (overlapping runs,
  a run straddling another, a cycle). MES `GET /planning/update-pending`: orders nested (DATA_PREP_SECONDARY or
  _PRIMARY done) since the last applied proposal was requested, open orders, planned flow only. The notice itself is
  frontend work (7.5, with the toast). Recordings `problem_before_nesting.json` / `problem_after_nesting.json`
  (`mes_driver.py record-nesting`), tests `test_mapping.py` (5), MES 3 tests, `demo_scenario.py` step 11.
  Open: the blank lane is mapped by the same code but not covered by a recording (DATA_PREP_PRIMARY not driven).
- [x] 7.5 Frontend: *Plan selected* starts the proposal; app-wide status watch with the toast and its button;
  the proposal page with the order specs and the comparison (design pass first). Split (user, 2026-11-24):
  - [x] 7.5a MES + bridge + frontend: *Plan selected* (planned flow) requests the proposal; an app-wide watch shows
    that a solve runs and tells the planners when it is done. Design agreed by the user 2026-11-24; changes while
    building are marked *(built)*:
    - Duration: the thorough solve may take up to 30 min (user). *(built)* Correction: the worker objective has five
      levels with due dates (three without), and CP-SAT spends its limit on each, so 600 s could be 50 min;
      `time_limit: 360` keeps it within 30 min (`SolverConfig.max_solve_seconds`). The demo keeps 60.
    - Channel: in the app only, no email or push. The MES has no push channel (no SSE, websocket or notification
      table) and polling with `setInterval` is its pattern (`UnattendedStrip`, heartbeat). The layout polls
      `GET /planning/proposals?limit=1` every 15 s for users with planning rights, every 60 s while nothing is open.
    - While it runs: a persistent indicator in the header for planners, "Proposal: solving since hh:mm (n orders),
      ready by about hh:mm". `expected_by` comes from the bridge with SOLVING (its time limit x stages + 1 min), since
      only the bridge knows its config. Past `expected_by` + 5 min the indicator says "taking longer than expected,
      is the scheduler running?" (the offline notice's staleness covers the rest).
    - Done: READY or FAILED once shows a toast with a button to the proposal page to every planner online, and the
      indicator stays "Proposal ready, review" (or "failed: why") until it is applied or discarded. A missed toast
      (away, logged out, another page) is caught by the indicator; no per-user read state.
    - Who: the toast names who requested it and the requester's says "You requested it". All planners see it, since
      only one proposal is open at a time anyway. *(built)* No new column: the proposal's `created_by` (AuditMixin,
      stamped from the request) is the requester; `ProposalOut.requested_by` names them. The MES has no planner role,
      so "planners" is every logged-in user.
    - A solve left behind: the bridge fails SOLVING proposals it does not run on its start ("the scheduler
      restarted"). Discard during a solve: today the bridge only drops the result (409 on publish) and the thread runs
      to its limit, so a new request can wait up to 30 min; stopping CP-SAT on discard (`StopSearch` from a solution
      callback that checks a flag) is part of 7.5a if the thesis planner allows it without a model change.
      *(built)* First left out (thesis code); the user asked for the hook (2026-11-24): `cpsat_planner(stop=)`,
      protocol (133); the worker sets the event once its running proposal is no longer SOLVING. The GA has none.
    - *(built)* The proposal page itself is 7.5b: until then the Review button and the ready / failed indicator lead
      to a missing page.
  - [x] 7.5b Frontend: proposal page (order specs, editable done date, comparison), *Apply* and *Discard*.
    Done 2026-11-24: `/planning/proposals/[id]` (solving: ready by, Discard; READY: the note, per selected order its
    teeth box (`OrderTeethInfoBox`) and the proposed finish as editable done date, late marked; planned orders whose
    finish moves; steps today that move and steps with another worker or machine, 10 rows then *Show all*; Apply /
    Discard. FAILED: why, *Request again*, Discard). Breadcrumb: a uuid shows as its short id. Found: a CP-SAT
    proposal against the fast EDD plan changes about half the steps' worker (49 of 101 in the demo).
    Open: the demo orders have no telescope type or material, so the teeth box shows dashes there.
  - [x] 7.5c Frontend: *Plan update pending* banner (`GET /planning/update-pending`) and *Update plan*.
    Done 2026-11-25: `PlanUpdatePending` on the Planning page (planned flow): how many orders, since when, which;
    *Update plan* requests a proposal without orders; while a proposal is open, *Open the proposal* instead (a new
    request would discard it). The header indicator, with no proposal open, shows "Plan update pending (n)" on
    every page and links to Planning.
- [x] 7.6 Frontend: queue section "Nesting" for `DATA_PREP_SECONDARY` and `DATA_PREP_PRIMARY` (design pass first).
  Done 2026-11-25. Design pass: the queue's rows (`GeneralTasksRow`: count, machines, assigned workers, the start
  modal) already fit, so "Nesting" is one more of them, placed between the *Planning* card and the route columns, in
  flow order (primary first, as the columns). In the planned flow only: the columns then start after the nesting
  steps; the classic flow keeps the queue as it was (user: the classic flow stays as today).
- [x] 7.7 Demo (low priority, user 2026-11-24): seed, `DEMO.md`, scenario. Open: solver and time limit for the
  thorough profile.
  Done 2026-11-25: the seed and the scenario needed nothing new (the pipeline orders were seeded in 7.1, checks 10-11
  came with 7.3/7.4). Thorough profile of the demo: CP-SAT worker objective, `time_limit` 30 (was 60), so a proposal
  takes at most 2.5 min instead of 5; measured 148 s (scenario) and 125 s (browser), READY without a fallback note.
  The factory keeps the recommended 360. `DEMO.md`: step 8 *The planned nesting flow* (settings, Plan selected,
  the header while solving, Review, Apply, nesting from the queue's Nesting row, Plan update pending), the
  scenario's count 32 checks / 4.5 min.

### Slice 8: GA rescheduling, CP-SAT arrivals, phantom orders (user, 2026-11-29; each task needs the user's OK)

Decisions (user, 2026-11-29): arrivals are planned by CP-SAT automatically (this relaxes "a long solve is never
automatic" for arrivals: short limit, frozen horizon, rule fallback); the policy's complete reschedulings by the GA.
The MES computes the order arrivals per ISO weekday, mean over the last 30 days (arrival = the order became ready for
planning: GEOMETRY_CALCULATIONS done), and the telescopes of a default order (mean `count(tooth)` per order of the
same orders, floored). The bridge builds phantom orders from it; they are shown in the planning Gantt as a forecast.
Claude's choices, accepted with the plan: phantoms per day = the weekday mean rounded; their due date from the
median lead time; the MES sends a template order (its own route and duration code), the bridge clones it.
Not the thesis phantom variant (`math/33` §3, open there, full Definition of Done): `src/simulation` is unchanged,
phantoms are plain orders released at the next working day's start.

- [x] 8.1 Bridge: profile `arrival` (`SchedulerConfig.arrival`, None: `solver`): a step whose set of operations
  changed plans with it; every other step (repair, the policy's rescheduling) with `solver`.
- [x] 8.2 MES: `GET /planning/forecast` (any login, as `/planning/problem`): arrivals per weekday, telescopes per order, a template
  order (keys `order:<template>:<TT>`, so the bridge clones it as an exported order), median lead time in calendar days; window as a planning setting (30).
- [x] 8.3 Bridge: phantoms for the next working day from the forecast, ids `uuid5(date, index)` (stable, so they
  change the operation set once a day), released at that day's start, own placeholder plate and blank.
- [x] 8.4 MES + frontend: `forecast:` keys in `ScheduleIn`, served as forecast steps, greyed out with "Forecast" in
  the planning Gantt only (not My plan, not the worker's today). Checked in the browser.
- [x] 8.5 End-to-end on the demo: forecast, phantoms in the plan, a real arrival, the next day replacing them.

## Known unknowns (facts to look up, not decisions)

- ~~Does `repair_plan` fail when the current plan holds operations missing from the instance?~~ Moot (7.4): an op
  set changed by renaming only (a nesting) is mapped (`mapping.py`); any other change of the op set is a complete
  rescheduling (`MesFactory.refresh`), so the repair never sees missing operations.
- CP-SAT infeasible on real data (finding uu, 5.1): an open task over the break window makes the owed break
  impossible (C14^f). The bridge falls back to the fast rule; since 2026-11-24 a proposal planned that way says so
  (its note). The thesis fix is a model change (math/04, math/12, CP-SAT), not made.
- Does the mapping after a nesting work for the blank lane (DATA_PREP_PRIMARY)? Same code as the plate lane, but no
  recording drives it (7.4).
- ~~Can `fill.py` take one break per worker without a structural change?~~ Yes (4.2): the worker calendar's
  windows split around the break; `fill` itself is unchanged.
- ~~Does the MES test setup tolerate an `after_commit` listener?~~ Yes (2026-11-23): the tests' session commits a
  savepoint and `after_commit` fires on it; the listener is a no-op without `SCHEDULER_URL`; full suite green.
- ~~Does the seed data hold orders past `DATA_PREP_SECONDARY`?~~ No (2026-11-23, scratch database from
  `initial_data.py`): the integration round trip publishes an empty schedule. An arrived order is seeded for
  the end-to-end test 2.4.
- ~~Is `OrderPart.quadrant` set for every secondary part from `DATA_PREP_SECONDARY` on?~~ Checked 2026-11-23: only
  when the submit sends `part_quadrant_assignments` (optional, default `{}`); the export reads `TaskPart.quadrant`
  and keeps job keys for a print with a part lacking one. Unique per plate within an AM job: yes (user).
- What does the bridge do when the MES facts themselves break a model rule (a worker on two tasks at once, a
  step started before its predecessor finished)? `check_schedule` flags violations among frozen operations too,
  so decision 23 would block every publish while such a fact is in the snapshot. Look at real task data in 1.6;
  if it happens, the policy (e.g. publish when every violation is among frozen operations, log the rest) is a
  Blocked entry.
- ~~How does a rework clone or a repeated step map to a unique `Operation.id` within an order?~~ The MES
  keeps one QM key (suppressed while rework runs, reopened after); the bridge adds REWORK and RECHECK (3.2).
- ~~Do scrap and the rework clone change a `WorkTask` or `Equipment` row?~~ The listener also watches
  `OrderPart.current_status` (scrap) and `ProductionOrder` planning status / completion (2026-11-23); a rework
  clone creates a `WorkTask`, which is caught as a task status change.

## Later (not in the slices; user, 2026-11-23)

- The planner receives plate status and assigns physical plates to the carriers. It does not form carriers: the
  composition (which parts on which plate of a print) stays given.
- Plate sets: an AM job points to a `build_plate_set_id`; one load uses plates of one set only (enforced in the
  MES); once refurbishment is due, the set is unusable until it is refurbished, and it can be refurbished only
  when all its plates are free again (after sawing, or unused; the MES has states for this). A resource
  constraint the thesis model does not have yet.

- Primary blanks before DATA_PREP_PRIMARY (B2): show both options (one blank per order, A; thesis nesting, D)
  or let the worker choose the blank composition the scheduler plans with (user, 2026-11-23).

## Blocked

### B2 (2026-11-23, task 3.1): the PRIMARY lane before its blank exists, and when a primary-only order arrives — **answered 2026-11-23**

**Two questions.** (1) How should the scheduler plan an order's primary parts before a worker has put them on a
blank (DATA_PREP_PRIMARY)? (2) When does an order without secondary parts (PRIMARY_ONLY) reach the scheduler?

**Facts (checked):**
- The thesis models a blank as a carrier (`mill_blank` forms it, `separate` = PART_REMOVAL_FROM_BLANK releases it),
  with GEGENBETTEN and the flipped milling on it, like the plate. A blank holds up to 20 primary parts (MES seed
  `MILL_JOB_PRIMARY` cap 20), usually from several orders.
- The MES forms the blank only at DATA_PREP_PRIMARY: the worker creates the primary mill job and picks its blank and
  mount. Before that, the primary steps are per order (key `order:<id>:<task>`); after it, the job steps are per
  mill job (`job:<id>:<task>`). So for every order that has arrived but whose primary parts are not data-prepped yet,
  the blank composition does not exist.
- The format needs a composition: carrier operations need carriers (V15), and the carrier ids are part of the keys
  the schedule publishes.
- Arrival (decision 6) is DATA_PREP_SECONDARY done, which a PRIMARY_ONLY order never has (`CompositionEnum` has
  PRIMARY_ONLY, SECONDARY_ONLY, BOTH). Decision 6 is marked temporary, until nesting is in use.
- Settled without you (facts, follow B1): QM and SAWING run per plate in the MES's process engine (route subject
  PLATE), only the plan node is per print, so they get carrier keys like the plate steps; QM waits for the plate's
  mill chain and its orders' primary polishing (the cross-lane join). The QM ↔ REWORK cycle is repeatable per mill
  job: an open REWORK and the QM after it enter the instance with the verdict (decision 8, an instance change).

**Options for (1):**
- **A. One assumed blank per order until DATA_PREP_PRIMARY (recommended).** Like "one mill job per plate until
  formed" (B1). The bridge plans the order's primary parts on a blank of their own; the worker's real blank replaces
  it at DATA_PREP_PRIMARY (an instance change, complete rescheduling). Keys: `carrier:blank:<order id>:<task>` before,
  `carrier:blank:<mill job id>:<task>` after. Cost: no batching across orders on a blank until the worker forms it,
  so blank milling is planned pessimistically long (setup once per order, not per blank).
- **B. Order operations until DATA_PREP_PRIMARY.** The primary steps stay per order without a carrier until the blank
  exists. Simpler, but it bends the thesis route (`mill_blank` is a carrier operation) for the time before data prep.
- **C. The scheduler proposes the blank composition** (nesting of primary parts). That is a planner decision the
  user ruled out for plates ("the planner only assigns plates", 2026-11-23); listed for completeness.

**Options for (2):**
- **A. Arrival = the order is planned (`PLANNED`, after `plan_order`) for an order without secondary parts
  (recommended);** orders with secondary parts keep DATA_PREP_SECONDARY. The primary lane has no print to wait for,
  so its plan is meaningful from planning on.
- **B. Arrival = DATA_PREP_PRIMARY done** for PRIMARY_ONLY orders (the symmetric rule); the scheduler then never
  plans their data prep.
- **C. Leave PRIMARY_ONLY orders to the MES fill** in this integration.

**Recommendation: 1A and 2A.** Answer in chat or on PaulSeipl/factory-simulation#1; the loop stays stopped until
then.

**Answer (2) (user, chat 2026-11-23): A** — an order without secondary parts arrives when it is planned.

**For (1), asked back by the user: how do the thesis solvers handle this? (checked 2026-11-23)** No solver decides a
blank composition. Carriers and runs are input: the generator's `nest` (`carrier_generator.py`, math/21 §4a) emulates
nesting when an order is bound (math/07, math/33): plates filled in due-date order up to their capacity, the counted
(primary) parts next-fit onto blanks of `blank_capacity` (Fidentis 20) in the same order, so one blank holds parts of
several orders and an order may span two blanks. CP-SAT, the GA and the rules then decide machines, starts, workers,
the oven's p-batches (C10) and s-batches, never which parts share a carrier. So the thesis assumes the blank
composition is known at arrival, together with the plates; the MES knows it only at DATA_PREP_PRIMARY. Hence a fourth
option: **D. the bridge emulates the thesis nesting** for primary parts not yet on a blank (next fit by due date into
blanks of the MES cap), replaced by the real blank at DATA_PREP_PRIMARY. Thesis-faithful and batches across orders,
but it proposes a composition the worker may not follow (an instance change when they differ). A instead plans one
blank per order: with the Fidentis times (blank milling 15 setup + 62 per part, Gegenbetten 5 + 5 per part, removal
10 + 10 per part) it overestimates only the per-blank bases, about 30 minutes per extra blank.

**Answer (1) (user, chat 2026-11-23): A** for now. B2 answered.

### B1 (2026-11-23, task 1.5): grain of the mapping MES ↔ `Instance` — **answered 2026-11-23**

**Answer (user, chat 2026-11-23), with the facts it rests on:**
- **Grain, not durations.** The MES holds the real data; the bridge takes every minute from
  `GET /planning/problem`, never from `data/generator/fidentis.json`. MES plan logic and params are partly
  outdated; updating them is separate from this integration.
- **Carrier = one plate of one print, key `carrier:<am_job_id>:<quadrant>:<TASK>`** (user: "this, or the plate
  id?"; settled on the facts): the key must exist from the arrival (`DATA_PREP_SECONDARY` done) on, but
  `OrderPart.build_plate_id` is stamped only at `AM_PREP`, references the physical plate (`config.build_plate`),
  which is reused across prints, and will become a planner decision (see Later). So the physical plate is a
  resource attribute of a carrier step (like `equipment_id`), not part of its identity. A reprint overwrites
  `OrderPart.quadrant` and is an instance change. Run-level steps stay `job:<id>:<TASK>`, order steps
  `order:<id>:<TASK>`.
- **A job's load is splittable** (one task per job is today's ad-hoc MES planning). With carrier keys a split
  oven load is two keys, a cross-print s-batch several keys in one window; `schedule_step` stays unique on
  (schedule, key).
- **MES change limited to the problem export and the schedule** (user: yes). `fill.py` keeps its job grain as
  the fallback; its overhaul is a later task. Until then 1.7 shows scheduled carrier steps and falls back to
  job-grain fill steps.
- **One mill job per plate** (8-telescope cap per plate = the `DATA_PREP_SEC_MILL` cap); until a worker forms
  the mill jobs, assume one per plate.
- **Durations per carrier (no thesis change in slice 1).** Carrier-bound steps already vary per carrier with
  parts or telescopes: `per_carrier` runs (mill, QM, rework, saw, Gegenbetten, separation) take
  `base + Σ Part.times` (`model/instance.py`, `operation_graph`, per-carrier branch); the bridge sets `Part.times` so each
  carrier's sum equals the MES minutes. Only `runs="none"` carrier steps (clean, blast, oven) take one value per
  step, by the user's decision of 2026-11-17 (full base per plate, `math/21` §4). The bridge fails loudly if the
  MES gives such a step different minutes per carrier (shortcut: lifted by per-carrier durations for batch steps,
  a thesis format change, once the MES computes them per part or telescope).

**Corrections to the first two versions:** durations were never the gap (`Operation.duration` and `Part.times`
carry per-instance minutes). The secondary mill time is no mismatch: MES 120 per secondary part = simulation 30
per telescope (`math/21` §4, 2026-11-16); the earlier table compared parts with telescopes.

## Log

PR comments read until: 2026-11-24T16:30Z (none from the user since slice 6)

| Date | Task | Commits | Findings |
|---|---|---|---|
| 2026-11-22 | design | — | Design interview done; spec, ADR 0003 and this plan written, not committed. |
| 2026-11-22 | 1.1 | MES fe447ab, sim b711ade | Docs committed, branches pushed, draft PRs MES #160 and sim #1 opened. Both branches contain their `main`. Local MES on 8080 is down (needed from task 1.6). |
| 2026-11-22 | 1.2 | sim f4545d4 | `mes_bridge/` uv project (editable path dep, own `uv.lock`; root `uv.lock` unchanged), `CHANGELOG.md`, AST boundary test + detector self-test. Gates: simulation 1807 passed, bridge 2 passed. No PR comments. |
| 2026-11-22 | 1.3 | MES 4bdad16 | `orders.schedule` / `schedule_step` / `schedule_break` + migration `af51e148a37c` (round trip and `alembic check` clean on a scratch DB, dropped after); `PUT` (201, scheduler only, else 403) / `GET /planning/schedule` (latest per variant). MES has no roles: publish is restricted by `settings.SCHEDULER_USERNAME`; 422 via `GateError` (house pattern). 19 tests, one negative per rule. Gates: backend 1195 passed, ruff/format/mypy clean; client regenerated, svelte-check 0/0, lint 0 errors, vitest green. Docs: `authentication.md` (service account), `architecture.md` §8a note. Findings: `npm run check` rewrites `src/i18n/*` line endings (restore, not commit); frontend `node_modules` now installed in the worktree. |
| 2026-11-23 | 1.4 | MES 41bbf81 | `GET /planning/problem` (`services/planning/problem.py`, `schemas/problem.py`): `build_plan` split into `gather` + fill (planning tests 96 green before the export was added); `ARRIVAL` = done `DATA_PREP_SECONDARY` (arrival = its `finished_at`), `SCOPE` = SECONDARY lane `DATA_PREP_SEC_MILL`..`SECONDARY_PLATE_REMOVAL` + `REWORK`; done steps stay in the instance (`done`) with real times in the snapshot, a done step without a task (skipped REWORK) is left out; one REPEATABLE READ read-only transaction via `SnapshotDBSession` (tests override it; isolation checked on a fresh session). 11 tests (shared print node, pre-arrival order excluded, no open predecessor cut off, running / handed-off / finished snapshot, machine options). Gates: backend 1206 passed, ruff/format/mypy clean; client regenerated, svelte-check 0/0, lint 0 errors, vitest 116. Findings: (a) `fill.py` books a job's machine for every job-level step (also powder removal, cleaning); the export uses the step's params `resource` instead, so plan and schedule differ there until 1.7; (b) `_MACHINE_TYPE` maps only AM and MILL, OVEN / COM steps get no machine options; (c) until 3.1 no order finishes inside the instance (QM and tail are out), tardiness from `spt` is meaningless; (d) accepted-not-started tasks set the plan's worker but are not exported yet (needed for bound pins, 6.1); (e) 1.5 needs a recorded response: build it from the `two_nested` test state. |
| 2026-11-23 | 1.5 (blocked) | — | MES CI green on 41bbf81. Mapping onto `Instance` needs a model decision (Blocked B1): the format carries per-instance durations only via `Run.duration`, MES grains differ (plate steps per print, mill per plate), secondary mill jobs never mix prints. 1.4 reopened: `jobs with their parts` (decision 11) missing from the export. Loop stopped. |
| 2026-11-23 | B1 rewritten | — | First B1 blamed durations; wrong (`Operation.duration`, `per_carrier` + `Part.times` carry per-instance minutes). User: grain matters, MES data is the source, job loads must be splittable, one mill job per plate (8-telescope cap). Found: `build_plate_id` is the physical plate, stamped at AM_PREP; carrier id = (AM job, quadrant). Remaining question: carrier-grain keys, MES change limited to export + schedule, no thesis change in slice 1. `fixed 66` is current on every branch (math/21). |
| 2026-11-23 | B1 answered | — | Carrier key `carrier:<am_job_id>:<quadrant>:<TASK>` (plate id is a later planner decision and a resource attribute), MES change limited to export + schedule, no thesis change in slice 1: `per_carrier` steps already vary per carrier via `Part.times`, clean/blast/oven constant per plate by the 2026-11-17 decision. Corrected: mill 120 per part = 30 per telescope, no mismatch. Plate sets and planner-formed carriers recorded under Later. |
| 2026-11-23 | B1 follow-up | — | User corrections: the planner will assign physical plates, not form carriers; a plate set due for refurbishment is unusable until refurbished, which needs all its plates free; quadrant unique per plate per AM job. |
| 2026-11-23 | 1.4 (reopened) | MES d38956c | Export at carrier grain: plate steps after the print and the secondary mill chain (`CARRIER_STEPS`: cleaning, heat treatment, blasting, mill prep, plate removal, rework) split per carrier (AM job, `TaskPart.quadrant`), key `carrier:<am job>:<quadrant>:<task>`; minutes (`_durations` on the carrier's parts), done state (all its parts DONE), tasks and predecessors (own plate) per carrier; assignments fan out; the mill chain keeps its key when the mill job forms. `parts` (units, carrier), `jobs` (kind, machine, entered minutes, plate set), `carriers` (parts, mill job) added. Schedule accepts carrier keys (5 negative/positive tests). A job's machine now binds only steps of its kind. 13 new tests. Gates: backend 1219 passed, ruff/format/mypy clean; client regenerated, svelte-check 0/0, lint 0 errors, vitest 116. Findings: (f) PLATE units count distinct `build_plate_id`, unset before AM_PREP, so the job-level AM_PREP / PART_POWDER_REMOVAL of a 4-plate print are computed for 1 plate (also in `fill.py`); the bridge can count the print's carriers instead (1.5); (g) a running carrier task has an expected end only when it is the gathered node's task, else None; (h) assignment fan-out has no test; (i) a plate whose parts sit in several mill jobs reports no mill job (not intended, user). |
| 2026-11-23 | 1.5 split | — | 1.5 split into 1.5a (params export, models, contract, recording), 1.5b (`Instance`), 1.5c (`Snapshot`, id map). Decided on the facts: global step shape from exported params, not inferred from node minutes (finding f would make inference silently wrong); print and mill as given runs; REWORK out of the slice-1 instance; break 12:00 / 60 min as a stopgap until 4.3. MES CI green on d38956c. |
| 2026-11-23 | 1.5a | MES 9a3b829, sim (this commit) | MES: `params` in `GET /planning/problem` (the rows of `SCOPE` and the AM / MILL job rows, `ProblemParamsOut`); test that params + exported units reproduce every carrier's minutes. Bridge: `mes_bridge.api` (problem and schedule models, `extra="forbid"`), `tests/test_contract.py` against `tests/data/openapi.json` (caught a real drift on the first run: `ScheduleOut.created_at` is nullable), two recorded responses (`problem_mill_prep.json`, `problem_printing.json`) from the MES test helpers via a temporary test. Gates: MES backend 1220 passed, ruff/format/mypy clean, client regenerated, svelte-check 0/0, lint 0 errors, vitest 116; bridge 26 passed; simulation 1807 passed. Findings: (j) the recordings' `as_of` is the DB clock while the helpers' task times use a fixed NOW, so `as_of` lies after the task times by the recording delay (harmless; 1.5c must not assume `as_of` = NOW); (k) the MES `_mill_data_prep` test helper now sets a start time, so done mill data preps reach the snapshot. |
| 2026-11-23 | 1.5b | sim (this commit) | `mes_bridge.instance.build_instance` (plates = carriers, print and mill as given runs, plate steps without runs, s-batches for cleaning and blasting from the MES linear form, step shape from `params`, run and order minutes from the operations; epoch, calendar, due cutoffs). Both recordings map, compile, plan with `spt` and pass `check_schedule` (0 violations). 19 new tests (hand values, epoch / DST / clamp, due cutoffs incl. weekend and overdue, one negative per `MappingError` rule, a V14 failure surfacing). Gates: bridge 45 passed, simulation 1807 passed; MES CI green on 9a3b829. Findings: (l) the format needs a carrier chain to end in a separating operation (V14); slice 1 stops before SAWING, so the last carrier operation in scope takes `role="separate"` (validation only, no planning effect; slice 3 maps SAWING); (m) the oven has no machine in the export (finding b), so it is a worker step with an unattended rest and no p-batch: unlimited parallel ovens until OVEN is mapped; (n) a given run may be planned on any printer / mill of its step, not only its job's machine (the step's options are global); bound pins (6.1) or a format change fix it; harmless with one printer and one mill; (o) shift = daily minutes + the hard-coded break, so a worker keeps the capacity `fill.py` plans with. |
| 2026-11-23 | 1.5c | MES ace061b, sim (this commit) | `mes_bridge.state`: `id_map` (MES key → compiled operations: AM_PREP = print setup + run, the handoff in between; PART_POWDER_REMOVAL = removal; mill chain likewise) and `build_snapshot` (finished / running, expected end ≥ t + 1). Both recordings replan with `spt` from the snapshot and pass `check_schedule` (0 violations). 11 new tests incl. 4 negative. MES: `_mill_data_prep` test helper takes a worker and a finish time. Gates: bridge 56 passed, MES backend 1220 passed, simulation 1807 passed. Findings: (p) the first recordings broke model rules themselves (one worker on two overlapping tasks, the print before its mill data preps), and `check_schedule` flagged them although they are facts: added as a known unknown for 1.6 (decision 23 could block every publish); recordings re-made with a consistent timeline by `tests/data/record_problems.py`, now checked in; (q) a running carrier task without an MES expected end (export finding g) gets start + planned, at least t + 1. 1.5 complete. |
| 2026-11-23 | 1.6 | sim (this commit) | `mes_bridge.once` (login → problem → instance + snapshot → `spt` → `check_schedule` → `PUT` BOUND; `--dry-run`; violations printed, not published) and `mes_bridge.client` (stdlib HTTP). 10 unit tests against a fake MES replaying the recordings (a print step attended until its handoff, the oven 35 attended + 180, facts that break C12 block the publish, empty problem, dry run, auth failures). Integration: this branch's MES on 127.0.0.1:8091 with a scratch database `mes_bridge_it` (`alembic upgrade head`, `initial_data.py`, `create_user.py --allow-no-worker` with a generated password from a scratch file), `tests/test_integration.py` passed (login, problem, publish, read back), dropped after; `mes_db` not touched; 8080 is the main-branch MES, left alone. Gates: bridge 66 passed + 1 integration (passed against 8091, skipped without `MES_IT_URL`), simulation 1807 passed. Findings: (r) the seed has no arrived order, so the integration round trip publishes 0 steps: planning on real wire data first in 2.4; (s) the plan's breaks are not published until 4.3; (t) epoch = Monday of the run's week (one-shot), the long-running loop keeps it from its start (2.2). |
| 2026-11-23 | 1.7a | MES f0007fe | `services/planning/served.py`: a fresh BOUND schedule (STALE_AFTER 30 min, shortcut until 5.3) is pinned into `fill.py` (one-line change: fixed nodes book from max(now, start); fill test); a gathered node is replaced only when all its exported steps are scheduled; started steps keep their facts, a past unstarted start goes back to the fill. `PlannedStepOut.source`, `PlanOut.scheduler` (NONE / ONLINE / OFFLINE). `problem.export_nodes` extracted for reuse. 9 new tests incl. 'no schedule = fill as before' (decision 16). Gates: backend 1230 passed, ruff/format/mypy clean, client regenerated, svelte-check 0/0, lint 0 errors, vitest 116. Stopped here: usage limit. |
| 2026-11-23 | 1.7b | MES ce7c923 | Design pass (`frontend-design`, inside Carbon): the brief fixes the look, so the pass decided wording and place only: one "Planned by" row (Scheduler / MES) in the planned-bar popover, right after the period; no tag or colour, which would compete with the area colours of the bars. i18n en / de. `AGENTS.md` plan block rewritten for ADR 0003 (the MES `CLAUDE.md` is empty; `AGENTS.md` carries the rules). Gates: svelte-check 0/0, lint 0 errors, vitest 116; MES CI green on f0007fe. **Slice 1 complete**: summary comment on both PRs. |
| 2026-11-23 | 2.1 | sim (this commit) | `simulation.control.rescheduling.Factory` (Protocol: `snapshot`, `current_plan`, `current_breaks`, `update_plan`), `adapt_plan` typed against it, `arrived` documented as "the instance changed". `tests/test_factory.py` (4, incl. zero disturbance through `execute`). math/05 §5 and change log, protocol entry (90); no written thesis section mentions the interface. Gates: simulation 1811 passed, bridge 66. MES CI green on ce7c923. Finding: `adapt_plan` used only these four calls, so its body is unchanged. |
| 2026-11-23 | 2.2a | sim (this commit) | 2.2 split into 2.2a/b/c. `mes_bridge.factory`: `MesFactory` (the `Factory` over the MES) and `step` (changed set of operations → `adapt_plan(arrived=True)`; the thesis tool decides, no bridge-side copy). 7 tests against the shared fake MES. Gates: bridge 73 passed + 1 integration skipped (no MES), simulation 1811 passed. Findings: (u) `adapt_plan` compares the repaired and the current plan position by position (`_same`), so a factory must return its plan in a stable order: the DES uses operation order, `MesFactory` now too (an unchanged state republished before); (v) the arrival path of `adapt_plan` hands the old plan, which may name operations no longer in the instance, to the planner and the budget count; `dispatch_planner` ignores it and the count only looks up known operations, so it is safe for the rules; check again for CP-SAT and the GA warm start (5.1). |
| 2026-11-23 | 2.2b | sim (this commit) | `mes_bridge.runner`: event server (`POST /events`, shared token), `Runner` (events merged per step; next wake = earliest of OVERDUE, PLANNED_START, period, safety poll 5 min; a failing step is logged and retried), CLI; `MesClient` re-login on 401. 12 tests (the event server on a local socket). Gates: bridge 85 passed + 1 skipped, simulation 1811 passed. Findings: (w) the MES recomputes a running step's expected end as now + 15 min at the floor on every export, so OVERDUE wakes about every 15 min while a step overruns, not every minute as in the DES (13 §3); fine for a proposal, the safety poll bounds it anyway; (x) the bridge listens on 127.0.0.1 by default; the MES must reach it, so a deployment sets `--host` and the MES's `SCHEDULER_URL` (2.3). |
| 2026-11-23 | 2.2c | sim (this commit) | `mes_bridge.store` (`anchor.json` atomic, `decisions.jsonl`, per variant under `--state-dir`, git-ignored); `Runner.resume()` per decision 22 (resume only from the MES's current publication in the same epoch, else complete rescheduling). The fake MES serves `GET /planning/schedule`. 6 tests. Gates: bridge 91 passed + 1 skipped, simulation 1811 passed. Finding: (y) a resumed bridge compares the next problem's operations with the saved plan's, so a change while it was down (an arrival, a cancellation) is a complete rescheduling as required (decision 18), and an unchanged state republishes nothing. 2.2 complete. |
| 2026-11-23 | 2.3 | MES d2c6e53 | `services/planning/scheduler_events.py`: listener on `Session` (collect at `after_flush`: task status → START / SHARE_END / COMPLETE / ARRIVAL / INSTANCE, machine status → MACHINE, scrapped part and order planning status / completion → INSTANCE; post per type after the commit in a daemon thread with `SCHEDULER_EVENTS_TOKEN`; drop on rollback; no-op without `SCHEDULER_URL`), registered in `app/main.py`; config `SCHEDULER_URL`, `SCHEDULER_EVENTS_TOKEN`. 8 tests incl. rollback sends nothing, the real POST with the token, an unreachable scheduler. Docs: `architecture.md` §8a, `AGENTS.md`, `docs/backend/authentication.md`. Gates: backend 1238 passed, ruff / format / mypy clean. Finding: (z) a rolled-back savepoint drops what earlier flushes of the outer transaction collected (shortcut, costs only delay). |
| 2026-11-23 | 2.4 | sim (this commit) | End-to-end against this branch's MES (scratch DB `mes_bridge_e2e`, 8091) and the runner (8766): seeded intern order (2 telescopes, one plate), first real plan over the wire (8 steps), then start / finish of the mill data prep and start + handoff of the print through the MES's services: every transition woke the bridge in 0.5 s via the after-commit events; the print's entered 2000-min run led to a new publication; `GET /planning/plan` served it (ONLINE, SECONDARY lane SCHEDULER, tail MES_FILL). Cleaned up after (servers, DB, secrets); `mes_db` untouched. Gates: bridge 96 passed + 1 skipped, simulation 1811 passed. **Found and fixed** (each with a test): (aa) a task started and finished within one minute froze as start = end (format needs end > start): frozen operations last ≥ 1 min; (bb) whole minutes broke precedence among facts (the print started in the minute its mill data prep finished): `state._consistent` starts every frozen operation at its frozen predecessors' end and moves t to every finished end; (cc) a step started by another worker than proposed failed C7: `MesFactory.current_plan()` is the plan as executed (real machine, workers, times) - the proposal is not an order. Further findings: (dd) the MES's `scripts/seed_intern_order.py` is broken: its print number `SEED-xxxxxx` overflows `am_job.print_job_no` VARCHAR(4) (the driver sends its own; not fixed, outside scope); (ee) the dev seed has no equipment; the driver adds a plannable printer and mill; (ff) the thesis repair keeps planned gaps, so a step started or finished early moves nothing and is not republished; only overruns (right shifts) or a policy trigger republish. With the runner's default policy (no thresholds) the bridge never reschedules completely except on an instance change; thresholds come with the scheduler config (3.3). **Slice 2 complete.** |
| 2026-11-23 | 3.1 (blocked) | — | MES CI green on d2c6e53. Facts for 3.1 gathered: QM and SAWING run per plate in the MES process engine (route subject PLATE): carrier keys, no decision needed; QM ↔ REWORK is a repeatable cycle per mill job (decision 8, instance change). Blocked B2: how to plan primary parts before DATA_PREP_PRIMARY forms their blank, and when a PRIMARY_ONLY order arrives (decision 6 only covers secondary). Loop stopped. |
| 2026-11-23 | 3.1a | MES 1a78cb8, sim (this commit) | 3.1 split (3.1a/b/c). MES export: every route step after the arrival (`NOT_SCOPED` = pre-planning + DATA_PREP_SECONDARY); QM and SAWING per plate (`CARRIER_STEPS`; QM grouped by the plate's secondary parts); a carrier step keeps only predecessors it shares parts or orders with (found: the shared QM node gave plate 1 the plate removal of plate 2 and order b's primary polishing); parts carry `mill_job_id` (primary: DATA_PREP_PRIMARY's job); an order without secondary parts arrives at its earliest part creation (B2 (2)). 4 new tests; the served-plan test now publishes only slice-1 keys. Bridge: model + contract copy, recordings re-made, interim `MAPPED` filter (slice-1 steps) until 3.1b. Gates: MES backend 1238 passed (4 fixture errors from my recorder sharing the test DB, 15/15 green on rerun), ruff / mypy clean, client regenerated, svelte-check 0/0, vitest 116; bridge 96 passed + 1 skipped. Findings: (gg) QM's units count only the plate's secondary telescopes; the MES params count QM per tooth link over both lanes, so QM is shorter in the export than in the MES plan for orders with primary parts (revisit in 3.1b); (hh) the recordings depend on the recording time (the MES floors a past expected end): the recorded print now runs 3000 min. |
| 2026-11-23 | 3.1b1 | sim (this commit) | 3.1b split (b1 secondary tail, b2 primary lane). QM and SAWING as `per_carrier` steps over part times (math/21 §4 models them so: base once per carrier, then per part); QM on the mill as the MES params say (`resource` MILL; math/21 says QM needs no mill, user 2026-11-16: the MES data wins in the bridge, the MES params are outdated, see B1); the part and order steps to the packaging as order operations. SAWING is the real separating step now. 2 new tests + the route test. Gates: bridge 98 passed + 1 skipped (rule plan and snapshot replanning feasible on the longer route), simulation 1811 passed. MES CI green on 1a78cb8. |
| 2026-11-23 | 3.1b2 | sim (this commit) | PRIMARY lane on blanks: one assumed blank per order until DATA_PREP_PRIMARY, then the mill job's (B2 (1) A); blank milling and flipped milling as given runs per blank; Gegenbetten (curing as an unattended rest) and the removal from the blank as `per_carrier` steps; data prep, polishing, finishing as order steps; the joins QM <- primary polishing and inspection <- primary finishing. Per-carrier steps now take the params' base as estimator base (needed for a rest: V5). 4 new tests (both lanes in the route, assumed blanks, curing rest, a formed blank shared by two orders planned feasibly). Gates: bridge 101 passed + 1 skipped, simulation 1811 passed. Findings: (ii) REMOVE_MOUNT is 10 + 2 per part, but a run's removal is one value per step: the per-part 2 min go into the blank's run (machine time exact, worker misses them; shortcut in the code); (jj) a separated blank has no carrier step left and is left out of the instance (V15); (kk) QM's minutes still count only the plate's secondary telescopes (finding gg). 3.1c (recordings with a formed blank, end-to-end) needs the MES worktree back in this session. |
| 2026-11-23 | 3.1c | sim (this commit) | Third recording `problem_blank.json` (both orders' primary parts on one formed blank; the MES keys the blank steps by mill job after data prep, as mapped). It found (ll): one DATA_PREP_PRIMARY task covers two orders' parts, the export lists it under both order keys, so the snapshot froze its worker twice over the same interval (C12); fixed: one MES task over several single-operation steps is split into consecutive pieces (`state._one_task_one_worker`), with a test. End-to-end with a BOTH order (driver `seed --both`, scratch DB `mes_bridge_e2e`, MES 8091, runner 8766): 25 steps planned over the wire, every transition woke the bridge in 0.5 s, the print's overrun republished, the served plan ONLINE with all 24 open steps from the scheduler. Cleaned up (servers, DB, secrets; `mes_db` untouched). Gates: bridge 107 passed + 1 skipped, simulation 1811 passed. **3.1 complete.** |
| 2026-11-23 | 3.2 | MES 7901587, sim (this commit) | Decision 8: the export already gives a job step the params' estimate until the job exists, then `Job.estimated_duration_minutes` (`plan._durations`); MES test for a mill job (120 -> 77). Rework (read from `gates.step_done`): while a request is open, REWORK is open and QM done (suppressed); QM reopens under the same key afterwards. Bridge: REWORK mapped (a given run per plate on the mill; setup = base 20, the per-telescope attended minutes folded into the run, shortcut) and RECHECK added after it (the QM step again, no MES key, planned not published); sawing and the primary finishing wait for RECHECK. 2 new bridge tests. Gates: bridge 108 passed + 1 skipped, simulation 1811 passed. Findings: (mm) without the bridge's RECHECK the export alone would let sawing start during a rework (its QM shows done); (nn) an order whose plates are partly in rework cannot be expressed (the route is per order and kind; V18 rejects it) - rare (an order fits one plate), left as a loud failure. |
| 2026-11-23 | 3.3a | MES 7011c25 | 3.3 split. `planning_setting.scheduler_task_types` (ARRAY, NULL = whole route after the arrival; migration b7c41d2e9a10, round trip and `alembic check` clean on a scratch DB, dropped after); `PUT /planning/settings` sets it (deduplicated, sorted), keeps it when the field is left out, rejects a type done before the arrival (422) and an unknown one (422); the export filters on it. 4 new tests. Gates: backend 1247 passed, ruff / mypy clean, client regenerated, svelte-check 0/0, vitest 116; bridge contract copy refreshed. Findings: (oo) a narrowed scope can cut a carrier chain the bridge maps (e.g. cleaning without the print): the bridge's mapping then fails loudly (V14 / MappingError) rather than planning a partial chain; which scopes are sensible (prefixes of a lane, whole lanes) is for the settings UI to offer, not built here; (pp) no settings UI for the scope yet (spec: editable in the planning settings later). |
| 2026-11-23 | 3.3b | sim (this commit) | `mes_bridge.config.SchedulerConfig`: solver (sequencing + assignment rule), policy thresholds, safety poll; `--config` on `mes_bridge.runner` and `mes_bridge.once` (default: SPT, no thresholds, 5 min). No `horizon` field: the frozen horizon is decision 19 / task 5.2 and has no meaning before; an unknown key fails loudly. 10 tests (defaults, a file, 6 invalid configs, three rules plan the recording feasibly). Gates: bridge 117 passed + 1 skipped, simulation 1811 passed; MES CI green on 7011c25. **Slice 3 complete**: summary comment on both PRs. |
| 2026-11-23 | 4.1 | MES 3f07b1d | `planning_setting.break_earliest`, `break_latest`, `break_minutes` (default 12:00, 12:00, 60; check constraint; migration c3e8a1f04b22, round trip and `alembic check` clean on a scratch DB, dropped after); `PUT /planning/settings` sets them together (422: one missing, latest before earliest, 0 or > 240 min) and keeps them when left out. Settings UI: design pass (wording and place only: the Plan section, next to the day start, same Carbon TimePicker / house NumberInput, its own save button; en / de). 5 new tests. Gates: backend 1251 passed, ruff / mypy clean, client regenerated, svelte-check 0/0, lint 0 errors, vitest 116. Not checked: the page in a browser (no browser in this session). |
| 2026-11-23 | 4.2 | MES 4b15706 | `WorkerCalendar` gets the break (start, minutes); a working day becomes two windows around it and is lengthened by it (daily minutes stay working time); `plan._calendars` reads `break_earliest` and `break_minutes`. The break sits at its earliest start, as the thesis dispatching rule places it (the scheduler may place it later within its window, 4.3); a step never straddles it. `fill` itself unchanged. 4 new fill tests. Gates: backend 1255 passed, ruff / mypy clean. Finding: (qq) the MES plan shows no break as an item yet, only as the gap it leaves; 4.4 decides whether My plan needs explicit breaks (then `PlanOut` gets them). |
| 2026-11-23 | 4.3 | MES c84c9d3, sim (this commit) | MES: `ProblemCalendarOut` gets `break_earliest`, `break_latest`, `break_minutes` (from `planning_setting`, defaults when the row is missing); test; client regenerated. Bridge: the calendar's break window and length come from the problem (the hard-coded 12:00 / 60 min is gone); the published schedule carries the plan's breaks (`once.schedule_breaks`, also from `MesFactory.update_plan`); recordings re-made. 2 new tests (breaks published, one per worker and day, no step of that worker overlaps; the calendar follows custom settings). Gates: MES backend 1255 passed, bridge 119 passed + 1 skipped, simulation 1811 passed. Findings: (rr) the MES keeps no record of a taken break, so the snapshot has no started breaks (the thesis `Snapshot.breaks`); the planner places every break anew, a worker's real break is not a fact for it; (ss) a name clash (`update_plan`'s `breaks` argument shadowed the new function) was caught by the tests, renamed `schedule_breaks`. |
| 2026-11-23 | 4.4a | MES 7da6e9a | 4.4 split: My plan can show a break as a gap only if the plan response says where the breaks are; otherwise a gap is indistinguishable from idle time. `PlanOut.breaks` (worker, start, end, `source`), for the requested window and worker. `WorkerCalendar.breaks(start, end)` lists them from the same calendar the fill uses; `WorkerCalendar.moved_breaks` (day -> the schedule's break) replaces a day's break, and the served plan sets it from the schedule's breaks. So fill-placed steps (QM, order tail) leave the scheduler's break free too; before, they avoided only the 12:00 break, which differs once `break_latest > break_earliest`. Tests: 4 fill (listing, window edge + weekend, none, moved break and a step around it), 3 served (fill breaks, no window no breaks, schedule break + fill break), 1 API (window, worker filter). Gates: MES backend 1263 passed, ruff, format, mypy clean; frontend client regenerated, check 0 errors, lint 0 errors, 116 tests passed. `alembic check` not run: no model change, and the default local database is behind on migrations (left alone). PR comments: none from the user since 13:40Z. |
| 2026-11-23 | 4.4b | MES 851d987 | Design pass (wording and place only, existing patterns): My plan gets a break row (time, 'Break (60 min)'), shaded, apart from the dashed open-time rows; the dashboard ribbon a neutral hatched block with the times as its title; Team plan a `parked` bar in the worker's lane (the timeline's 'a gap, not work' style, no popover), worker grouping only, only in lanes already shown, none with an order filter. en / de strings. Finding (fixed): My plan and the ribbon still took the working window as day start + daily minutes, so since 4.2 (the day lengthened by the break) the last hour was cut off; `PlanDay.windowStart` / `windowEnd` now include the day's break and the ribbon uses them. Open time no longer counts the break. Tests: 4 My plan, 1 ribbon, 2 timeline. Gates: svelte-check 0/0, lint 0 errors, vitest 123 passed, client without drift. Not checked: the pages in a browser (none in this session). |
| 2026-11-23 | 5.1 | sim (this commit) | `SolverConfig.kind` rule / cpsat / ga, `objective` worker (thesis `worker_objective_with_slack`, as `simulation.experiment`) or makespan, `time_limit`, `deterministic_time`, `seed`; CP-SAT on one thread. Findings: (tt) CP-SAT was INFEASIBLE on every recording from the snapshot (OPTIMAL without it): the MES records no breaks, so the snapshot had none taken, and CP-SAT owed today's break although its window was past and postponed it into the night (C14^f). Fix: `state.taken_breaks` reports today's break as taken once its window has begun (assumption: the earliest start in the window clear of the worker's frozen work). (uu) Left open: the recording `problem_mill_prep` has a data prep 'running' 10:00 to past the day's end (left open in the MES) over the whole break window; the thesis model then postpones the owed break past the day's last minute (shift end + max overtime 0) and is infeasible. In the DES a postponed break apparently always fits the day; real MES data with open tasks will not. A thesis fix (C14^f: a break that cannot start before the day's last minute is not owed) is a model change, not made here: math/04, math/12 and the CP-SAT model would change. The bridge falls back to the configured rule when a solver returns no plan (`planner.last['fallback']`). (vv) The worker objective refuses an instance without due dates (MES due date optional, none in the recordings): without any, its due-date levels are dropped (shortcut). GA on the recordings: feasible within 3 s. Gates: bridge 145 passed + 1 skipped, ruff clean, simulation 1811 passed. |
| 2026-11-23 | 5.2 | sim (this commit) | `state.with_frozen_horizon`: operations of the current plan not started and planned to start before t + H are frozen with planned machine, times and workers (running, expected end = planned end); H = time limit in whole minutes, rounded up, 0 for a rule. Applied in the CP-SAT / GA planner wrapper, also to its rule fallback. The thesis has the frozen horizon only as an open point (math/05 §6, after Shiau et al. 2026, F5VQRD7Z), so nothing in `src/simulation/` changed. User question in chat (CP-SAT places breaks itself?): yes, it places one per worker and working day of the horizon (12:00 on all eight days of `problem_printing`); the 5.1 infeasibility was only today's break, owed because the snapshot lacked the taken one (the DES passes it, `sim/snapshot.py`). Branch contains simulation main a21aa76 (= origin/main). Gates: bridge 152 passed + 1 skipped, ruff clean; simulation unchanged since 5.1 (1811 passed). |
| 2026-11-23 | 5.3 | MES 355aab6 | `planning_setting.scheduler_stale_minutes` (default 30 = the old constant; check > 0; migration d5f2b7a91c03, upgrade / downgrade / upgrade and `alembic check` clean on a scratch DB, dropped after); `PUT /planning/settings` sets it (1-1440, kept when left out); `served.stale_after` reads it. `PlanOut.scheduler_solved_at` (the latest bound schedule's solve time, also while OFFLINE). Frontend: design pass (existing pattern, Carbon InlineNotification warning, low contrast, no close button, en / de), `SchedulerOfflineNotice` in My plan, the dashboard and Team plan while OFFLINE, 'last schedule from <time>'; the setting on the planning settings page next to the break. Tests: 2 settings API (editable / kept, 0 and 1441 rejected), 2 served (threshold from the setting, no solve time without a schedule), stale test updated. Gates: backend 1263 -> 1267 passed, ruff / format / mypy clean; frontend check 0 / 0, lint 0 errors, vitest 123 passed, client regenerated. Not checked: the pages in a browser. |
| 2026-11-23 | 6.1 | sim (this commit) | Pins on the compiled instance (`state.pin`): the format has machine options and qualified workers per step (`WorkerShare.qualified`), shared by every carrier, so a pin for one plate's step cannot be written there; `CompiledInstance.options` / `shares` are per operation, and the checker then enforces the pins too. Findings: (ww) a machine pin must cover the whole run (`machine_groups`): AM_PREP (setup + print) and PART_POWDER_REMOVAL (removal) are separate MES steps with separate assignments but one machine. (xx) In BOUND a changed pin must trigger a complete rescheduling: a repair keeps machine and worker, so the repaired plan would break the new pin and every publication would be rejected. Variants: one factory, anchor and state directory each; `runner.Runners` over one event queue. Not done: the end-to-end run against a live MES with two variants (the MES serves only BOUND until 6.2). Gates: bridge 166 passed + 1 skipped, ruff clean; no `src/simulation/` change (simulation 1811 at 5.1). |
| 2026-11-23 | 6.2a | MES f1a33be | 6.2 split (backend / frontend). `GET /planning/plan?variant=BOUND|FREE` (default BOUND, so every existing caller is unchanged; unknown 422); `served.build_served_plan(variant=)` serves that variant's latest schedule, the fill (with the assignments) for the rest; `PlanOut.variant`. Tests: 1 served (each variant its own schedule), 1 API (FREE, default, unknown). Gates: backend 1269 passed, ruff / format / mypy clean; client regenerated, svelte-check 0 / 0. |
| 2026-11-23 | 6.2b | MES 86c726d | Design pass (existing patterns, en / de): Team plan loads both variants; once a FREE schedule is served, a Carbon ContentSwitcher 'Plan' / 'Free plan' picks the one the timeline shows, and a suggestions list compares them: a not-started step the free plan gives another worker or starts >= 30 min earlier ('<worker> instead of <worker> · <h> earlier', largest gain first, 8 shown). Accept writes the step's worker (and machine where the step has one) as its first order's pick through the existing audited order assignment PUT (`picksFrom` / `itemsFrom` of the order page: every other pick kept; a job-level row is the job's assignment); a step no longer open or still locked is refused without writing. Shortcut: a carrier step's suggestion is accepted as its order's (or job's) row, so it holds for every carrier of that row (the MES assigns at node grain). Tests: 4 (`suggestions.test.ts`: the diff, what is left out, accept writes one pick, refusal). Gates: svelte-check 0 / 0, lint 0 errors, vitest 127 passed; no backend change. Not checked: the pages in a browser, the round trip with a live bridge publishing FREE. |
| 2026-11-24 | demo | sim b177ef6, 09ab169, fdcfc3c; MES 3834805, a3c9010, f68e5f3 | Not a plan task (user's requests): one-command demo `demo.ps1` (MES 8091, bridge 8766, frontend 5173; Timo, Lukas, Quirin, 08:00-17:30 + 120 min overtime, Printer 1, Mill 1), overtime from the MES setting, telescope demo orders, max-overtime setting and time-field fixes in the MES settings page (checked in the browser), the order planning tab shows the served plan. |
| 2026-11-24 | 7.1a | MES 47db8b1 | See 7.1a above. |
| 2026-11-24 | 7.1b | sim aaa893d | See 7.1b above. |
| 2026-11-24 | 7.2 | sim a8d678d | See 7.2 above. Thorough CP-SAT on 5 orders: 217-287 s at 60 s per stage. |
| 2026-11-24 | 7.3 | MES 7dfbf67, 1a4aa42; sim 905e5f2 | See 7.3a-c above. Scenario step 10. |
| 2026-11-24 | 7.4 | MES 7bd866f; sim 402c715 | See 7.4 above. Scenario 32/32 (step 11: MAP, no REPLAN). |
| 2026-11-24 | fix | sim 03db779 | `demo_db.py`: one secrets file per database; the scenario's had overwritten the demo's, so `demo.ps1` rebuilt `mes_demo`. |
| 2026-11-24 | review | sim 3fe9854, b90de14; MES 9bce78f | Plan review answered by the user: (1) browser pass over 4.1, 4.4b, 5.3, 6.2b: 4.1, 4.4b, 6.2b from the shots of 11-23; 5.3 re-run on the scratch DB `mes_demo_offline` (one publish, bridge stopped, staleness set to 1 min in the settings UI): the notice shows on the dashboard, My plan and Team plan; dropped after. Noted: offline, the fill has no workers (it carries assignments only, `plan.py`) and runs through the night; by design, not 5.3. (2) A proposal the fast rule planned (CP-SAT no plan) says so: `PUT .../schedule?note=` sets `scheduler_proposal.message`. (4) Plan update pending counts from the later of the last applied proposal and the switch to the planned flow (`planning_setting.nesting_flow_since`, migration `375e140ab425`, up / down / `alembic check` clean on a scratch DB, dropped). (5) 7.5 split into 7.5a-c; (3) design for the long solve in 7.5a, waits for the user. `npm run lint` / `npm test` had been skipped in slice 7, run now: lint 0 errors (36 jsdoc style warnings), vitest 128 passed. MES 1309 passed, bridge 216 passed. Commits MES 9bce78f, sim b90de14. MES CI green on 7bd866f; simulation has no CI. |
| 2026-11-24 | 7.5a | MES 8c6cca4; sim a6a99af | MES: `scheduler_proposal.expected_by` (migration `b7c1d93e5a20`, down / up / `alembic check` clean on a scratch DB), set with SOLVING; `ProposalOut.created_by` / `requested_by`; header `ProposalIndicator` (every page: requested, solving since / ready by, late, ready, failed; polls 15 s while running, 60 s otherwise) with a toast and a Review button when a watched solve finishes; toasts take an optional link action; *Plan selected* in the planned flow requests the proposal. Bridge: `expected_by` from `max_solve_seconds`, SOLVING proposals left by a restart failed once. Checked in the browser on the scratch DB `mes_demo_75a` (dropped after): request from Planning, "Solving proposal since 16:21, ready by about 16:27" on the dashboard (phone: icon only), READY after 242 s with the toast "You requested it" and Review; Review leads to the proposal page, which is 7.5b (404 until then). Found: the worker objective has five levels, so the agreed 600 s could be 50 min; 360 s for 30 min. Not done: stopping CP-SAT on discard (thesis code, open for the user). Gates: MES 1310 passed, bridge 219 passed, vitest 128, svelte-check 0 errors, eslint / prettier clean on the changed files. |
| 2026-11-24 | stop | sim c7c7b02 | User: add the stop hook. Thesis: `cpsat_planner(stop=)` / `solve(stop=)` (protocol (133), math/12 change log, test on MK10). Bridge: the runner's event is shared by the thorough planner and `ProposalWorker`, which sets it once its running proposal is no longer SOLVING; `Stopped` has no rule fallback. Checked live on `mes_demo_75b`: two proposals discarded during their solve, bridge log "dropped during the solve, stopping it" then "solve stopped" within the next step. Gates: simulation 1812 passed, bridge 221 passed. |
| 2026-11-24 | 7.5b | MES 1468dc7 | See 7.5b above. Checked in the browser on `mes_demo_75b` (dropped after): READY after 271 s, the page opened from the header (1 order with its teeth, 3 planned orders moving, 49 reassigned, 5 moving today), Apply planned the order and the proposal is APPLIED, a second proposal discarded from its page while solving (DISCARDED, solve stopped), no page errors. The follow-up (step tables cut to 10 rows with *Show all*, the short-id breadcrumb) was checked on 2026-11-25 on `mes_demo_75c` after a first run was stopped by Claude Code for low system memory: breadcrumb `d352d853`, 10 of 45 rows with *Show all 45*, all 58 after it. Gates: vitest 128, svelte-check 0 errors, eslint / prettier clean on the changed files. |
| 2026-11-25 | 7.5c | MES 165767c | See 7.5c above. Checked in the browser on the scratch DB `mes_demo_75c` (dropped after): a proposal applied, its order nested through the e2e driver (bridge: MAP), then the header said "Plan update pending (1)" on the dashboard and led to Planning; the banner named the order and the nesting time; *Update plan* requested a proposal (toast, header "requested"), the banner then offered *Open the proposal*, which opened it ("Update of the current plan"); phone width checked; no page errors. Gates: vitest 128, svelte-check 0 errors, eslint / prettier clean on the changed files. |
| 2026-11-25 | 7.6 | MES 4bd7288 | See 7.6 above. Checked in the browser on the scratch DB `mes_demo_76` (dropped after), as admin: planned flow, a "Nesting" row with *Prepare CAD/CAM data for primary part* (13 available) and *Prepare Data for secondary part* (none pending in the demo data), the primary column starting with *Prep mill for the primary parts*, the secondary with *Prepare mill data for secondary*, a nesting card opening *Start task*; classic flow: no row, the columns start with the nesting steps as before; phone width checked; no page errors. Gates: vitest 128, svelte-check 0 errors, eslint / prettier clean on the changed files. |
| 2026-11-25 | 7.7 | bridge (next commit) | See 7.7 above. Scenario `demo_scenario.py` with the 30 s limit: 32 / 32 in 4.5 min, proposal READY after 148 s. Browser on the scratch DB `mes_demo_77` (dropped after), as admin, DEMO.md step 8 as written: Plan selected for *Pipeline, urgent*, toast *Proposal ready … Review* after 125 s, the proposal page, Apply (*Proposal applied: 1 order(s) planned*), then the queue's Nesting row: *Prepare Data for secondary part* went from *No work pending* to *Available work 1* and opens *Start task* for that order; no page errors. Not walked: forming the print in the nesting dialog (the MES's existing flow; the scenario nests through its services). |
| 2026-11-25 | review | sim d5427f0, MES 781f622 | Review of both PRs (user: fix as recommended). Sim: a failing `next_wake` no longer ends the bridge; a requested proposal starts when the step fails; a restart with assignments resumes (pins after a restore are the baseline, shortcut noted); CP-SAT stop between two levels (protocol (134)); math hashes. MES: served pins respect a late predecessor; plate rows show a running step; a flow switch discards open proposals; empty scope rejected; plan window capped at the horizon; settings saves send the saved day start (checked in the browser on the running demo: break saved, day start unchanged). Each fix has a test that fails without it (fix 1, 6 by construction). Gates: simulation 1813, bridge 224, MES backend 1315, vitest 128, svelte-check 0 errors. Open: suggestions on plate steps (needs a user decision); not fixed: frozen horizon with CP-SAT/GA on the automatic path, DST drift, restore order (nit), toast and enum rules (nits). |
| 2026-11-30 | 8.1 | bridge (this commit) | `SchedulerConfig.arrival` and `arrival_planner()`; `factory.step(..., arrival)` plans a changed operation set with it, the runner passes it. Frozen horizon now `ceil(max_solve_seconds / 60)` (was the time limit alone: CP-SAT with the worker objective runs up to five limits, so a step starting during an automatic solve could be moved; the open point of the 2026-11-25 review). `scheduler.json` (GA 30 s, arrival CP-SAT 20 s per level, thorough CP-SAT 360) shipped in the image as `--config`; the image ran with the defaults (rule only) before. Demo config unchanged (rule; CP-SAT per arrival would lengthen the scenario). Gates: bridge 229 passed + 1 skipped, ruff clean; image built, config loads in it. Thesis code unchanged. |
| 2026-11-30 | 8.2 | MES cc5d218 | `services/planning/forecast.py`: an order counts on the factory day its GEOMETRY_CALCULATIONS task last finished (no status history in the MES); today is left out; mean per ISO weekday = orders on that weekday / days of that weekday in the window (a weekday without orders counts 0). Telescopes = mean `count(tooth)` per order, floored, at least 1. Lead = median (due date - ready day) in calendar days, not working days as planned (the bridge turns it into a cutoff with its own calendar). Template: a transient `ProductionOrder` (never added to the session) through `assignments._steps`, `progress.pre_planning_types`, `plan._durations` with virtual units, `_batch_wait`, machine options of the step kind, the scheduler scope and the nesting flow; REWORK left out (conditional). Deviations from the plan text: keys `order:<template>:<TT>` (the bridge clones it as an exported order and maps to the forecast key on publish, 8.4); any login, as the problem. Setting `forecast_window_days` 7..365 (migration c41f7a2d9e10; API only, the settings form follows in 8.4). Gates: backend 1324 passed (scratch DB `mes_demo_test`, dropped; Postgres container started for it and stopped again), ruff, format, mypy clean, `alembic check` clean plus downgrade/upgrade on scratch `mes_demo_alembic` (dropped); API client regenerated; vitest 128, svelte-check 0 errors. |
| 2026-11-30 | 8.3 | bridge (this commit) | `phantoms.add_phantoms` before `assume_plates`: the next working day is the first day after the problem's today with a worker's workday; count = mean of its weekday rounded half up (0.5 is one order); ids `uuid5(day, index)`, so the operation set changes once a day; arrival = the day's `day_start` in the factory zone; due = day + `lead_days`. `MesFactory(phantoms=)` and `ProposalWorker(phantoms=)` (an applied proposal without them would be replanned at once by the arrival planner); `SchedulerConfig.phantoms` (default true). Published as `order:<phantom>:<TT>` keys: the MES stores them, the served plan drops unknown orders, so nothing shows until 8.4. Found: `assume_plates` put un-nested orders of different arrivals on one assumed print, which V21 refuses; this also hit two real orders planned at different times. Now arrived orders and each future arrival get their own prints, and an assumed print's arrived orders take its latest arrival (an arrival up to a minute after the export counts as arrived: the MES reads its clock per row). Gates: bridge 237 passed + 1 skipped, ruff clean; `tests/data/openapi.json` refreshed from MES cc5d218. Not checked against a real MES template (8.5). |
| 2026-11-30 | 8.4 | MES e572ba3, bridge (this commit) | Bridge: `forecast_keys` renames a phantom's published steps to `forecast:<id>:<task>` (factory and proposal worker; the phantom ids are the orders `add_phantoms` added). MES: the schedule key accepts `forecast:`; `GET /planning/plan?forecast=true` appends them as steps flagged `forecast` at their published times, outside the fill (they book nothing in the MES fill; shortcut: a fill-placed step may overlap one until the next solve). Only the team plan (`TimelineTab withPlan`) asks for them, so My plan, the worker's today, the order tab, proposals and suggestions (a forecast step is never `assigned`) never see them. Frontend: category FORECAST (grey `#8d8d8d`, legend entry), bars "Forecast · <step>", popover note, order row "Forecast <id>"; settings field forecast window 7..365. Checked in the browser on the scratch DB `mes_demo_84` (dropped after; three geometry finishes moved to past Tuesdays, so Tuesday's mean was 0.75): the bridge with `demo_config.json` published one phantom from the real MES template (25 operations), 15 forecast steps in the plan with `forecast=true`, none without; Day view of Thursday: 4 grey "Forecast" bars on Timo's row, popover with the note, order row "Forecast 79fb490d"; settings: 30 shown, 28 saved, 400 disables Save, restored to 30; only `/planning` requested `forecast=true`. Page errors: the calendar library's `scrollLeft` error, also on production history without a plan (pre-existing). Not checked: the team plan at phone width (the tabs become a dropdown the script did not drive). Gates: MES backend 1326 passed, ruff, format, mypy clean; vitest 129, svelte-check 0 errors, prettier clean, eslint 2 warnings in an untouched file; bridge 237 passed + 1 skipped. |
| 2026-11-30 | 8.5 | sim 71d610c | End to end on the scratch DB `mes_demo_85` (dropped after) with the real `scheduler.json` (GA reschedules, CP-SAT arrivals); geometry finishes moved to past Tuesdays (3) and Wednesdays (2). (1) Monday: forecast Tue 0.75, Wed 0.5, 3 telescopes, lead 11 d; the bridge planned 5 real orders and phantom `79fb490d` (Tuesday, 25 forecast steps from Tue 08:00). (2) A real arrival (driver `seed --both`): picked up by the safety poll (the driver's shell lacked the events token, so no event), REPLAN trigger `arrival` with CP-SAT (lexicographic levels, wall-limited, 77 s); 6 real orders, the phantom kept its id. (3) The next day: `now()` one day ahead in the scratch DB only (a `fake.now()` before `pg_catalog` in the database's search_path), MES restarted: the bridge failed twice, **fixed** with tests: (a) `current_plan` still held yesterday's phantom, gone from the problem (KeyError in the repair and the frozen horizon); (b) the frozen horizon froze overdue operations of the unrepaired plan at their past starts (C6, the arrival plan rejected; pre-existing since 5.2, any arrival after a quiet stretch). After the fix: Tuesday's phantom gone, Wednesday's `0643ab21` (25 forecast steps from Wed 08:00) planned with the 6 real orders by CP-SAT (trigger `arrival`, 65 s); Monday's mean 0.2 counts the real arrival. Not checked here: the event path of an arrival (checked in 2.4); the GA live: next row. Gates: bridge 239 passed + 1 skipped, ruff clean. **Slice 8 complete.** |
| 2026-11-30 | 8.5b | sim (this commit) | GA rescheduling live (user request), scratch DB `mes_demo_86` (dropped after), `scheduler.json`: first plan by CP-SAT (trigger `arrival`, 34 s); then `mes_driver.act` with the events token: mill data prep started, finished, a print started and handed off with a 2000-min run; every transition woke the bridge by event in 0.5 s. The overrun: REPAIR max shift 5215 min > 60, so REPLAN trigger `shift` by the GA in both variants (BOUND 41 generations, FREE 32, 30 s wall-limited, makespan 12220 -> 10720, accepted, no arrival planner: the set of operations was unchanged); the printer's plan: the running print until Dec 2 07:10, the other two prints after it, no overlap. Found: `act` started steps as the seed's first worker, whom the demo retires (MappingError "not in the instance (retired?)"); run with that worker patched to Timo, fixed after (`mes_driver._fixtures`: an active worker when the seed's is retired, used by `seed`, `act`, `record-nesting`). Checked with the unchanged `act` on a fresh demo DB, twice: no mapping error, every transition woke the bridge by event in 0.5 s, both variants rescheduled with the GA (trigger `shift`). In the first of the two runs BOUND's step after the hand-off was once not published (the checker rejected its repair; the bridge logs no violations, so unknown why); the second run, with a logging wrapper, did not repeat it. Open: log a rejected plan's violations (done 2026-12-01, the runner logs up to five per rejected plan; the live rerun to catch the rejection again is still open: Docker was not running). |
| 2026-12-01 | 8.5c | sim (this commit) | Rerun of 8.5b with the violation log (scratch DB `mes_demo_86`, dropped after), this time during the working day (10:32 Berlin): `act` unchanged, no rejection, no traceback; every transition (mill data prep started, finished, print handed off with 2000 min) repaired with a large shift and rescheduled by the GA in both variants (BOUND max shift 6640, 6640, 7200 min; FREE 5215, 5760, ...; each accepted, makespan back to about 10700). The rejection of 8.5b (1 in 3 runs, at night, the three transitions coalesced into one step) is not reproduced; if it recurs, the log names the violation. Found (open, not analysed): during the day, starting the mill data prep two minutes after the plan already makes the repair shift steps by 6640 min (at night: 0), so every step during the day becomes a 30 s GA rescheduling; the repair's calendar handling is the suspect. |
| 2026-12-01 | 8.5d | sim (this commit) | The large repair shifts and the C9 rejection, analysed (user request) with a debug bridge that saves a repair's inputs when it shifts > 600 min (scratch DB `mes_demo_86`, dropped after), replayed offline. **(1) C9, fixed:** the driver started a print planned after two other runs on the printer; `current_plan` moves a started step to its real start, but the run's removal stayed planned after the other runs, and the repair orders a machine by planned start, so it put them inside the started run (setup to removal, C9): BOUND not published, FREE only rescued by the GA. The DES never starts a run out of order; fix in the bridge (`MesFactory._started_runs_first`, only when another run is planned before the rest of the started one; `src/simulation` unchanged), tests with the captured case and an in-order run. Live after the fix: no rejection. **(2) The large shifts:** after the hand-off mostly genuine (2000-min print on the only printer). The first-step shift (captured: 4320 min after a mill data prep started 3 min late): a worker's removal planned in overtime (17:51) moved by minutes may not end later than that worker's planned overtime (the repair creates no overtime, math/05), so it jumps to the next morning (+849), and a blank milling then ending Friday 20:27 waits for Monday (+4320). The documented rule, not a bug; with the policy's `repair_overtime` on, the same repair shifts at most 90 min (checker clean). Open (user decision): `repair_overtime` in `scheduler.json`. Gates: bridge 242 passed + 1 skipped, ruff clean. |
| 2026-12-01 | 8.5e | sim (this commit) | `repair_overtime` on (user decision, open item of 8.5d): `policy.repair_overtime` in `PolicyConfig`, default off, on in `scheduler.json` (f12552d). Live rerun on a fresh scratch DB `mes_demo_86` (dropped after) with the debug bridge: both variants 4 steps, all published, no rejection. The first repairs after the started steps shifted at most 23 min (8.5d without overtime: 4320). The hand-off of the 2000-min print still shifts the plan by 5760 min, the only printer being busy (genuine; replay checker clean); above the policy's `max_shift` (60) that step is a complete rescheduling (the GA) and was published (the log does not name the planner; FREE's step ended about a minute after the repair). One run, no statistics. The e2e demo config (`tests/e2e/demo_config.json`) keeps the switch off. |
| 2026-12-01 | 8.5f | sim (this commit) | `repair_overtime` on in `tests/e2e/demo_config.json` too (user, 5404eed; 8.5e still had it off). `demo_scenario.py` with it: 32 / 32 checks passed (own scratch DB `mes_demo_scenario`, dropped by the script). The scenario has no overtime check, so this shows the switch breaks nothing, not that a repair used overtime in that run. |
| 2026-12-09 | 8.6 | sim (this commit), MES `feat/planner-status-and-wake` | First real deployment planned nothing: no machine was plannable (MES default), the log said "the print has no plannable machine", the MES showed nothing. User decisions: the planner reports its step result to the MES and the MES shows it plus "no plan yet"; a *Run scheduler now* button wakes it (an ordinary event). Bridge: `Runners._report`, `MesClient.report_status`; `test_one_variant_failing_does_not_stop_the_other` checks the reports. MES: `orders.scheduler_status`, `PUT /planning/scheduler/status`, `POST /planning/scheduler/wake`, notice, button, Team plan link on My plan, `docs/deployment/planner.md` step 4 (plannable machines). Image `v0.2.0` to publish. |
| 2026-12-09 | 8.7 | sim (this commit), MES `feat/planner-status-and-wake` 8c8fac5 | User: a planner settings page with a worker switch. MES: Planning → *Planner* tab (status, readiness checklist, *Planned* per worker, *Plannable* per machine, working day, scheduler steps, nesting flow, connection); `worker.planned` (default true), the problem export leaves out a worker switched off unless they hold a started step. The rebuilt dev stack showed the v0.1.0 planner failing every step since 10:37 with `KeyError` in `repair_plan`: its plan named a worker no longer in the problem. Bridge: `MesFactory.refresh` makes that an instance change (`tests/test_resource_removed.py`, also with the deployed GA / CP-SAT profiles). Image `v0.2.0` to publish with both. |
