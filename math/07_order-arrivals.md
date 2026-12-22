# 07 Order arrivals

Status (2026-12-08): steps 1–5 of the design `docs/superpowers/specs/2026-11-11-order-arrivals-design.md` (a working
document outside `math/`) are implemented — instance format, visibility, DES event, arrival trigger, sampler, and (step
5, 2026-11-13) the experiment runner with plan history and the metrics (M8)–(M10) of [23](23_metrics.md) — and so is the
scripted arrival of §3b (2026-11-25, experiment scenarios 2026-11-28).

## 1. Prose description

The company makes to order: new orders reach the planning tool while the current plan runs. In the real process
(user 2026-11-12) sales releases an order for design; designed orders are prioritized (due date, maybe more) and
nested, with capacity information from the MES; after nesting they reach the planning tool, already bound to their
carriers. An order therefore has three times:

- **acceptance** $A^{\mathrm{acc}}_k$: sales releases the order for design; the due-date clock starts here (a fixed
  number of working days to the shipping cutoff, §3a; the lead-time bound is in [06](06_due-dates.md)),
- **arrival** $A_k$: its package is nested; from now on the planning tool knows the order,
- **release** $r_k$: earliest start of its operations (C4, [01](01_basic-fjsp.md)).

The instance is the **hindsight container**: it holds every order of an experiment, including those that arrive
later. The planning tool never sees an order before its arrival; at time $t$ it works on the **visible
sub-instance**, the orders with $A_k \le t$ together with their carriers and runs.

**Packages.** An arrival is a package: its orders, with their carriers and runs. A carrier and a given run (V21) never mix
orders of different arrivals, so the visible sub-instance is always complete (no carrier with an order the planner
does not know) and the planner cannot learn of a future order through a shared carrier. Planner-formed oven runs and
s-batches may mix packages: they contain only visible operations, so nothing about a future order leaks. Own modeling; it simplifies
the nesting interface of [32](32_target-data-model.md) §2, where nesting runs late against free printer gaps, and it
excludes topping up an existing, not yet started carrier with a later order (lower carrier utilization, to be named
as a limitation).

## 2. Sets, parameters, variables

New symbols, registered in [notation.md](notation.md):

| Symbol | Meaning |
|---|---|
| $A_k$ | arrival of order $k$: the planning tool knows $k$ from $A_k$ on (Li et al. 2026 use $A_i$ for the arrival of a job, in the source's wording, [06](06_due-dates.md) §1) |
| $A^{\mathrm{acc}}_k$ | acceptance of order $k$ (released for design); start of the due-date clock |
| $\mathcal{K}(t)$ | orders known at $t$: $\{k \in \mathcal{K} : A_k \le t\}$ |
| $\mu(\nu)$ | mean number of orders accepted on day $\nu$ (sampler); periodic, $\mu(\nu) = \mu(\nu + 7)$, so one value per weekday $\nu \bmod 7$ |
| $H^{\mathrm{arr}}$ | arrival window: acceptances in $[0, H^{\mathrm{arr}})$ (a horizon like $H_0$, $H^{\mathrm{cal}}$) |
| $\Gamma^{\mathrm{nest}}$ | nesting times (a set of times like the cutoffs $\Gamma$); $\gamma \in \Gamma^{\mathrm{nest}}$ is one nesting time |
| $n^{\mathrm{due}}$ | due-date offset in shipping cutoffs after the acceptance |
| $n^{\mathrm{bl}}$ | earliest cutoff for the due dates of the backlog |
| $n^{\mathrm{var}}$, $\bar N$, $\bar n$ | day variants (§3b): number of days, exact mean orders a day, exact mean size (telescopes) of an order |

Used in §3a without a new row: $\nu$, the day index ([notation.md](notation.md), source [04](04_workers.md)); the weekday
is $\nu \bmod 7$ (Monday = 0), and quantities that depend on it repeat every 7 days.

**Visible sub-instance at $t$** (definition): the orders $\mathcal{K}(t)$, the carriers $\{b : \mathcal{K}_b \subseteq
\mathcal{K}(t)\}$ and their runs. The planning tool at $t$ plans over it. By (V21) it is a valid instance on its own.

## 3. Constraints

No new plan constraint. Two new validation rules of the instance ([02](02_instance-validation.md)): (V20) the order
of the times $A^{\mathrm{acc}}_k \le A_k \le r_k$, and (V21) packages (the orders of a carrier and the carriers of a
given run arrive together).

C4 is unchanged: with $A_k \le r_k$ a plan of the full instance never starts an operation before its arrival.

## 3a. Arrival process (step 4, own modeling)

Used to generate experiment instances; no source in the library for any of the three choices **[uncertain]**.

- **Acceptances:** on every working day $\nu$ of the window $[0, H^{\mathrm{arr}})$ the number of accepted orders is
  Poisson with the mean $\mu(\nu)$ of its weekday (the MES gives expected numbers per weekday); each one is
  accepted at a uniform minute of that day's regular shift $[h^{\mathrm{S}}, h^{\mathrm{E}})$, cut to the window.
- **Arrival:** at the first nesting time at or after the acceptance,
  $$A_k = \min\{\gamma \in \Gamma^{\mathrm{nest}} : \gamma \ge A^{\mathrm{acc}}_k\}, \qquad r_k = A_k$$
  with $\Gamma^{\mathrm{nest}}$ the nesting times (given working weekdays at a fixed minute: daily, or e.g. weekly as
  the advisor proposes for higher volume). This holds when nesting binds every accepted order (the default); with
  a release quota (2026-11-17) the arrival is the first nesting time at which the release rule binds the order,
  $A_k \ge \min\{\gamma \in \Gamma^{\mathrm{nest}} : \gamma \ge A^{\mathrm{acc}}_k\}$, and never after $d_k$
  ([33](33_order-release-interface.md) (N4)); with a norm (N5) the rule decides during the run, so $A_k$ depends on
  the run and the instance holds only the orders bound so far (hindsight then undefined). Orders with the same $A_k$ form one package and are nested together
  (next fit in due-date order, [21](21_instance-generator.md) §4a). Acceptances inside the window may arrive after
  it (the weekly nesting time after its end).
- **Due dates:** either the $n^{\mathrm{due}}$-th shipping cutoff strictly after the acceptance (company rule, about 4
  working days to shipping), or the lead-time bound with a tightness factor from the arrival ([06](06_due-dates.md)),
  moved to the next cutoff. The offset must leave a shipping day after the latest possible arrival: for every two
  consecutive nesting times $\gamma < \gamma'$ the $n^{\mathrm{due}}$-th cutoff after $\gamma$ lies at or after the first
  cutoff after $\gamma'$ (otherwise the parameters are rejected; daily nesting needs $n^{\mathrm{due}} \ge 2$, weekly
  nesting on Fridays $\ge 6$). This keeps (V10) and rules out combinations without sense (user).
- **Backlog:** orders known at $t = 0$ ($A^{\mathrm{acc}}_k = A_k = 0$); with the fixed rule its due date is the
  cutoff drawn uniformly among the $n^{\mathrm{bl}}$-th to $n^{\mathrm{due}}$-th after 0, as if it had been
  accepted over the working days before (user agreed), instead of one burst on the same day. The spread starts at
  $n^{\mathrm{bl}} = 3$ (user 2026-11-12, `backlog_earliest_cutoff`): the first cutoff lies 4 h after $t = 0$, and a
  backlog order starts from scratch at 0 (its route begins with design), so it would be late by construction; in
  the end-to-end run of 2026-11-12 (spread from 1) the start plan already had tardiness 2.

## 3b. Scripted arrivals: day variants (2026-11-25)

For the capacity and forecast experiments of the "schöne Welt" ([21](21_instance-generator.md) §6) the arrivals are
given, not drawn per run (user 2026-11-25): a list of working days from $t = 0$, each with the sizes $n_k$ of the
orders accepted that day. Every such order is accepted at the day's shift start $h^{\mathrm{S}}$, so it is in the
pool of that day's nesting, and arrives as in §3a. The first orders of the first day may form the backlog
(bound at $t = 0$, due dates as in §3a): a run needs orders at its start; the backlog belongs to the warm-up, which is
not measured. With a list the rates $\mu$ are not used.

**Day variants** (user: the deviating days must average exactly to the schöne Welt, with outliers; own procedure):
for $n^{\mathrm{var}}$ days with a mean of $\bar N$ orders a day and $\bar n$ telescopes an order, the order counts are drawn
Poisson($\bar N$) and the sizes log-normal (median $\bar n$, given $\xi$, rounded and clipped to the size range, as
in [21](21_instance-generator.md) §4a); then the totals are moved to exactly $n^{\mathrm{var}} \bar N$ orders and
$n^{\mathrm{var}} \bar N \bar n$ telescopes by one unit at a time on uniformly drawn days (never below 0) and orders
(within the size range). The draws stay almost unchanged, so spread and outliers stay, and the means are exact. Not
chosen: drawing $n^{\mathrm{var}} - 1$ days
and fixing the last one, which puts the whole deviation on one day (it can become extreme or negative). Poisson fixes
the variance of the count at its mean; if the spread to be determined from the MES is smaller, another count
distribution is needed. Code: `ArrivalParams.days`, `arrival_generator.day_variants` (stream `days-{seed}`),
`CarrierGeneratorParams.sizes` (given sizes replace the draw after it, so the stream of the durations stays);
tests in `tests/test_arrival_generator.py` (by hand: days with 2, 0 and 1 orders; weekend; backlog; exact means;
four negative tests) and `tests/test_carrier_generator.py` (sizes, two negative tests).

**Experiment scenarios** (user 2026-11-28; `ExperimentConfig.days`, `experiment.Days`): every run has a warm-up of
5 days at the mean ($\bar N = 4$ orders of $\bar n = 5$), 20 measured days and a run-out of 5 at the mean; metrics
`measured_*` over the orders nested on the measured days. The measured days are
1. *constant*: the mean every day (the seeds vary only the disturbances);
2. *one_day*: measured day 5 (counting from 0, `deviation_day`) is variant $i$ of $n^{\mathrm{var}} = |\text{seeds}|$ variants for the $i$-th seed, so over the
   seeds the deviating day is exactly the mean;
3. *daily*: every measured day a variant, 20 per seed, a new set per seed (each exact);
4. *peak*: measured days 5 to 9 (counting from 0, `peak_start`) have 5 orders instead of 4 (a week 25 % above the mean); the phantoms' forecast stays the
   mean, so it is wrong for that week (own proposal, accepted).
Each with three disturbance levels: none, and 85 % or 95 % target utilization ([22](22_scenarios.md) §3).
Configurations `experiments/sw-*.json`, written by `scripts/make_schoene_welt_experiments.py`; policies CP-SAT and
the GA, each plain and with phantoms from the loaded shop ([33](33_order-release-interface.md) (N6)), and SPT + ECT,
all with the stability rule ([05](05_rescheduling-frozen-part.md) §3). The loaded levels (85 %, 95 %) add the
policies `cpsat-ga` and `cpsat-phantoms-ga` (`planner` cpsat, `triggered` ga). Seeds
(checked in `experiments/sw-*.json`, 2026-12-08): constant and peak 1–5 on every level; one_day and daily 1–20
undisturbed and 1–10 at 85 % and 95 %. Further configurations `experiments/sw-kappa-*.json` (3 seeds) are not described here.
Tests `tests/test_experiment_schoene_welt.py`: the schedules by hand, the deviating day's exact mean over 20 seeds,
three negative tests, the mean factor, two validation rules, unchanged hashes of the older configurations, a short
run per policy kind.

## 4. Objective function

Not affected.

## 5. Implementation in code

- `simulation.model.instance.Order`: `accepted`, `arrival` (both `NonNegativeInt`, default 0: known from the start,
  so every existing instance keeps its meaning). Introduced with schema version 0.7 (`schemas/instance-0.7.json`); the
  current version is 0.8 (`instance.py:249`), and all instances in `data/instances` write 0.8.
- `Instance.check_references`: (V20) per order; `_check_carriers`: (V21) per carrier and per given run (runs per
  carrier inherit the carrier's arrival).
- `simulation.model.instance.visible_instance(inst, t)`: the visible sub-instance (§2), same name as the full instance (scenarios and
  snapshots match by name). A carrier is filtered by its first order, a run by its first carrier, which (V21) makes
  this sufficient. Not re-validated (`model_copy`); the tests re-validate it.
- Tests `tests/test_arrivals.py`: defaults; valid times; two packages (toy-carriers twice, the second arriving at
  10); a negative test per rule (arrival after release, accepted after arrival, negative times, carrier across
  packages, run across packages); visible sub-instance at $t = 0, 9, 10$ (valid, compiles, same name), equal to the
  instance after the last arrival.

**Step 2, DES** ([13](13_des.md) §3): `CompiledInstance.arrival` (per order), `compile_visible(inst)` (t → compiled
visible sub-instance, one object per set of known orders, so a planning tool can detect an arrival by identity);
`Simulation(..., visible=)`: ARRIVAL events, the set `planned` ($\mathcal{O}^{\mathrm{pl}}$), plan checks against `visible(t)`;
`planned_batches(..., planned)`. Tests in `tests/test_arrivals.py`: zero disturbance (a hindsight plan with arrivals
replays unchanged); an unplanned package stays idle and the run ends with "operations never completed"; a plan
holding an unknown order is rejected (C0, no leakage); carriers: two packages with their own carriers and runs,
replanned at the arrival with CP-SAT; an arrival during a print run (the started run R1 unchanged, C8/C9 hold); an
arrival at a planned start. Since step 3 these tests run through `execute`.

**Step 3, planning tool** ([05](05_rescheduling-frozen-part.md) §3): `execute(..., visible=compile_visible(inst))`;
when the visible instance grows, `adapt_plan(..., arrived=True)` skips the repair and reschedules completely (trigger
`arrival`), new anchor; arrived operations are recorded as `inserted` (`_reschedule`). Arrivals without a planner
(no policy, or repair only): `ValueError`. Tests in `tests/test_arrivals.py`: CP-SAT (REPLAN at 10, `inserted` =
the 20 operations of package 2: 8 order, 6 carrier, 6 run operations), dispatching rule SPT + ECT, no planner rejected, four disturbed runs ($\sigma = 0.3$, start
offsets, shift threshold 1, period 20: repairs, threshold reschedulings and the arrival rescheduling mixed; realized
schedules violate only C2), and a hand-computed mini instance: $a_1$ on $M_1$ (4) known at 0, $b_1$ ($M_1$: 2,
$M_2$: 5) arriving at 2; at 2 $a_1$ runs on $M_1$ until 4, so $b_1$ on $M_1$ ends at 6, on $M_2$ at 7; CP-SAT puts
$b_1$ on $M_1$ at $[4, 6)$, makespan 6, equal to the hindsight optimum.

**Step 4, sampler** (§3a): `simulation.arrival_generator`: `ArrivalParams` (Pydantic, frozen, JSON: seed, `base`
carrier-generator parameters with calendar and workers, `rates` per weekday, `window_days`, `nesting_days`,
`nesting_minute`, `due_working_days` or `due_tightness`, `backlog`; more fields: `name`, `quota`, `quota_size`, `norm`,
`days`, `backlog_earliest_cutoff`, see [33](33_order-release-interface.md) and §3b), `sample_arrivals` (own stream `arrival-{seed}`),
`nth_cutoff`, `nesting_times`, `generate_arrival_instance` (one carrier-generator call for all orders, then times,
due dates, nesting per package with IDs `P<batch>C…`, `P<batch>R…`, `P<batch>B…`; the ids still say batch). Tests
`tests/test_arrival_generator.py` (25 at step 4; 35 on 2026-12-08, with §3b): cutoffs by hand (Monday 10:00 + 4 → Thursday 12:00, Monday 13:00 + 4 →
Friday), weekly nesting times, determinism, acceptances in the shift on working days, arrival at the next nesting time,
weekly nesting, the rate in the mean (300 seeds), instance times and due dates, backlog due dates, one package
per arrival, lead-time due dates, a small episode with CP-SAT rescheduling at every later nesting time, negative tests
(eleven at step 4, now 12 parameter cases incl. the shortest offsets: daily 2, weekly 6; the §3b tests are listed there).

**Step 5, experiments** (2026-11-13): `simulation.experiment`: `ExperimentConfig` (JSON in `experiments/`: the
`ArrivalParams`, seeds, scenario, cutoff buffer, CP-SAT limits, named policies `PolicyConfig(planner, hindsight,
thresholds)`), `run_one` (one episode: instance and scenario per seed, start plan, `execute` with the plan history,
CSV row with configuration hash and commit), `run` (all configurations, policies and seeds in a process pool; one CSV
per configuration in `experiments/results/`, plan histories in `experiments/results/<config>/plans/`, not in git).
CP-SAT: worker objective with cutoff slack, one thread (until 2026-11-28, see below), fixed seed, deterministic limit (`cpsat_planner(...,
deterministic_time=)`), so runs are reproducible. GA (planner `"ga"`, 2026-11-22): `ga_planner` with the same objective, a
generation limit per complete rescheduling (`PolicyConfig.generations`; the GA needs `generations`, `patience` or both,
`patience` alone since 2026-11-30, [14](14_genetic-algorithm.md); `generations` only with the GA) as the
limit that decides the result, the configuration's `time_limit` as the wall-clock safety net (a run it cuts counts as
`wall_limited`), and the run's seed; the start plan comes from CP-SAT by default, as for every policy
([14](14_genetic-algorithm.md) §3b). The configuration hash leaves `generations` out where it is unset, so the
configurations before it keep their hash and their result rows. MCTS (planner `"mcts"`, [15](15_mcts.md)) in the same way, with the required
`PolicyConfig.iterations` ($N^{\mathrm{it}}$) in place of the generations. Robust start plans (2026-11-23,
[14](14_genetic-algorithm.md) §4a–4c): `PolicyConfig.start` `"cpsat"` (default), `"ga"` (the GA plans the start
plan with `generations`) or `"rule"` (since 2026-12-18: SPT + ECT, `dispatch_plan`, only for the rolling plan; then the
rule policy never calls CP-SAT; configurations `main2-rule-*`); `PolicyConfig.rule` `"edd"` (2026-12-20) takes EDD + ECT instead of SPT + ECT for planner and start `"rule"` (configurations `main2-edd-*`); `robust` `"expected"` (the GA, at the start and when rescheduling, minimizes the expected
objective over `n_scenarios` of its own scenarios, seeds from $10^6 (\text{seed} + 1)$ on, so never an episode seed;
it knows $\sigma$, $q$ and the offset range of the configuration, not the draws) or `"buffer"` (the GA start plan on
durations inflated to their `alpha` quantile, shortened back); each needs the GA, `n_scenarios` and `alpha` only with
their kind. Unset, these fields are left out of the hash (the seven configurations keep theirs, checked against the
committed code). Configuration `experiments/robust-start.json`: arrivals and workers of `arrivals-rate6`,
$\sigma = 0.45$ (milling runs, [22](22_scenarios.md) §5), four policies with the same triggers ($\delta_C = 10$,
$\delta_S = 30$, period 120): CP-SAT, GA, GA on the expected objective, GA with a buffered start plan. `execute(..., keep_history=True)` records the start plan and every
plan the factory receives as a change set (time, cause, changed assignments, breaks), the basis for an animation of
the plan over time later. Metrics (M8), (M9) in [23](23_metrics.md). Configurations: load levels 4, 6, 8 orders per
working day and 8 with doubled machines and workers; 6 undisturbed (the gap to hindsight is pure information); daily
against weekly nesting (due 6 cutoffs after the acceptance). Policies: rule at arrivals, CP-SAT at arrivals,
CP-SAT with thresholds and period, hindsight with the same thresholds. Notebook `notebooks/07_arrivals.ipynb` reads
the results. Tests `tests/test_experiment.py` (row and history, reproducibility), `tests/test_arrivals.py` (history,
metrics with arrivals).

**Which limit stopped CP-SAT** (2026-11-16): reproducibility rests on the deterministic limit, but every call also
has a wall-clock limit as a safety net. If a level ends unproven (FEASIBLE or UNKNOWN) with less deterministic time
used than its limit, the wall clock stopped it, and the result depends on the machine and its load.
`CpSatResult.wall_limited` records it; the CP-SAT planner reports it per call (`planner.last`, read by the
rescheduling into the decision and the plan history), the run row counts $N^{\mathrm{res},\mathrm{wall}}$ and
`start_wall_limited` ([23](23_metrics.md) (M10)). Results with $N^{\mathrm{res},\mathrm{wall}} > 0$ are not reproducible on
other machines; the wall limit then has to be raised. In the first run (`arrivals-rate4`, hindsight) a complete
rescheduling took 22 s on average against the 30 s wall limit, which prompted the check. The rerun (hindsight,
seed 1, commit `ca7081a`) gave $N^{\mathrm{res},\mathrm{wall}} = 22$ of $N^{\mathrm{res}} = 189$; the wall limit is therefore 120 s
(2026-11-16, user), the deterministic limit stays 5.0. The git commit of a row is
read at the start of the run (before: at its end, so edits during a run marked it `+dirty`).

**Several CP-SAT threads** (2026-11-28, user): `ExperimentConfig.workers` (default 1) sets the CP-SAT threads of
every call, the start plan, hindsight and rescheduling alike; every configuration in `experiments/` sets 8 (32 files on
2026-12-08, 8 when this was introduced). With one thread
CP-SAT is far from its parallel portfolio, so in a realistic time per call it finds worse plans than the factory
would use. According to the OR-Tools documentation, 8 workers is the minimum that starts the full parallel portfolio
(LNS, feasibility jump, several linear relaxations); 16 mainly adds subsolvers for the lower bound (Google OR-Tools,
`ortools/sat/docs/troubleshooting.md`, branch `stable`, read 2026-11-28 via Context7; software documentation, not in
the Zotero library). Above one thread a run is not reproducible: thread timing decides, so the machine and its load
enter the plans. The tables therefore average over more seeds (user: more seeds, not repeats of a seed) and take
every row from one machine type (Slurm nodes `abakus21/22`, `scripts/README.md` rule 3). The hash leaves `workers`
out while it is 1, so rows from one thread keep theirs.

**Command line** (2026-11-13, user): `uv run experiment list | run | task | merge [names]` (names of files in
`experiments/` or paths, no name: all). Every run has an index (configurations sorted by name, then policies, then
seeds) and writes its row to its own file (`<config>/rows/<policy>-<seed>.json`, with the host), so runs can go to
separate machines (`task --index i`, default `SLURM_ARRAY_TASK_ID`: one Slurm array task per run); `merge` (also at
the end of `run`) writes the CSV of a configuration from the rows whose configuration hash matches and reports
missing or stale runs. Tests in `tests/test_experiment.py` (task by Slurm index, merge with a missing run, stale rows
after a configuration change, index out of range, unknown configuration).

**Continuing** (2026-11-19, user): a run counts as done on a machine when its row file exists with the current
configuration hash and `host` equal to that machine's host name (`simulation.experiment.done`). `run` only runs
what is not done there (`--restart`: all), `list --missing` shows those runs with their unchanged index, and
`list`/`run` take `--policy` and `--seed` (repeatable) to select runs by name instead of index (`select`). A row of
another host counts as missing because its timings come from other hardware; running it here overwrites that row
file. The commit is not part of "done": after a code change, rerun with `--restart`. Test in
`tests/test_experiment.py` (continue, row of another host, restart, unknown policy and seed).

## 6. Assumptions and open points

- Arrival = nesting of its package; when nesting runs (daily, on given weekdays) is a sampler setting (step 4), not
  decided at the company.
- No top-up of a not yet started carrier by a later order (V21).
- $A_k < r_k$ is allowed by the format (an order known before its material is ready); the generators set
  $r_k = A_k$.
- Without `visible` the DES and `execute` treat every order as known (a hindsight run: the plan must hold all of
  them).
- An arrival always triggers a complete rescheduling; insertion with the old operations fixed (CP-SAT) is kept for
  later (user, large instances).

## 7. Sources

- Arrival notation $A_i$: Li et al. 2026 (`6GGUPZNL`), as used in [06](06_due-dates.md) §1.
- New job arrival (the sources' wording) as a dynamic event in FJSP: Li et al. 2021 (`7VCTD9GM`, p. 1, 3); Song et al. 2025 (`999TFMAJ`,
  p. 14–15).
- Own modeling: three times per order, packages (V21), visible sub-instance.

## 8. Change log

| Date | Commit | Change |
|---|---|---|
| 2026-11-12 | a48812c | Created: acceptance, arrival, packages, visible sub-instance (step 1); schema 0.7. |
| 2026-11-12 | c72a018 | V1, V2 renamed V20, V21 (catalogue [02](02_instance-validation.md)); V3 became the definition of the visible sub-instance (§2) (old numbering: V3 of 02 is now "Duration source"). |
| 2026-11-12 | c72a018 | Step 2: ARRIVAL event, unplanned operations inert, plan check against the visible instance. |
| 2026-11-12 | c72a018 | Step 3: arrival trigger in `execute` / `adapt_plan`, budget over old operations, `inserted`; hand-computed mini instance. |
| 2026-11-12 | c72a018 | Step 4: arrival process (§3a) and `arrival_generator`. |
| 2026-11-13 | ef52b1e | Step 5: experiment runner, plan history, metrics with arrivals. |
| 2026-11-13 | 8b001d7 | Command line `experiment` (list, run, task, merge); one row file per run; host column. |
| 2026-11-16 | c1cb04d | Wall limit per CP-SAT call 30 s → 120 s ($N_C^{\mathrm{wall}} = 22$ of 189 with 30 s). |
| 2026-11-16 | ca7081a | Which limit stopped CP-SAT (`wall_limited`); plan metrics in the history; commit read at the run start. |
| 2026-11-17 | c3c7387 | §3a: with a release quota the arrival is the first nesting time the rule binds the order ([33](33_order-release-interface.md) (N4)). |
| 2026-11-18 | 530e309 | §3a: with a norm the arrival comes from the run ([33](33_order-release-interface.md) step B3). |
| 2026-11-19 | 6a204ee | `run` continues the runs this host has not done (`--restart`), `list --missing`, `--policy`/`--seed`. |
| 2026-11-22 | d49bd60 | Planner `"mcts"` with `iterations`; hash unchanged for older configurations. |
| 2026-11-22 | cda44bd | Planner `"ga"` in `PolicyConfig` with `generations`; hash unchanged for older configurations. |
| 2026-11-23 | d85023d | `PolicyConfig.start`, `robust`, `n_scenarios`, `alpha`; configuration `robust-start`. |
| 2026-11-25 | f46302a | §3b: scripted arrivals (`days`) and day variants with exact means. |
| 2026-11-28 | 03fd1fa | §5: `ExperimentConfig.workers` (CP-SAT threads per call), 8 in every configuration. |
| 2026-11-28 | 5298a3a | The change budget and its arrival test removed ([05](05_rescheduling-frozen-part.md), user). |
| 2026-11-28 | 5298a3a | §3b: experiment scenarios of the schöne Welt (constant, one day, daily, peak) with three disturbance levels (user). |
| 2026-12-08 | f490ffe | Consistency pass (review/math-2026-12-07): status line, schema 0.8, test and configuration counts, seeds per `sw-*` file, GA limit (`patience`), §2 table (`\gamma`, `n^{var}`, `\bar N`, `\bar n`), section reference for the due-date offset, day indices of §3b, change-log hashes and order. |
| 2026-12-08 | f490ffe | Symbol and term decisions (user 2026-12-08): 'nesting batch' → package (the orders bound at one nesting time) or nesting time; ids `P<batch>…` and `planned_batches` unchanged; counts $N_C^{\mathrm{wall}}$, $N_C$ → $N^{\mathrm{res},\mathrm{wall}}$, $N^{\mathrm{res}}$ ([23](23_metrics.md); the 2026-11-16 row keeps the old name); weekday via the day index $\nu$: $\mu(w)$ → $\mu(\nu)$, periodic with period 7 (user 2026-12-08). |
| 2026-12-09 | 54cb77e | Packages: "a carrier and a given run (V21) never mix arrivals"; planner-formed oven runs and s-batches may mix packages (todo-thesis-review, 4.2.6) |
| 2026-12-18 | bcfc77e | `PolicyConfig.start` `"rule"`: start plan by SPT + ECT; configurations `main2-rule-*` (user). |
| 2026-12-20 | 80a3ed3 | `PolicyConfig.rule` `"edd"`: EDD + ECT as second rule baseline; configurations `main2-edd-*` (user, protocol (236)). |
