# 21 Instance generator

Files `2x` describe data generation and experiments; `0x` model components; `1x` solution methods and simulation; `3x` the literature note, the target data model and the order-release interface ([31](31_llm-in-scheduling.md), [32](32_target-data-model.md), [33](33_order-release-interface.md)).

## 1. Prose description

The generator creates random instances of the base model ([01](01_basic-fjsp.md)) from a small set of parameters: number of machines, orders and operations, order length, routing flexibility, durations, release times, and the precedence structure of the orders. It is deterministic per seed. The parameters are stored as a separate JSON file next to the instance (`<name>.json` and `<name>.params.json`), so that every generated instance can be reproduced.

Instance and scenario are generated separately ([terminology](terminology.md)): an instance is generated once, disturbance scenarios are sampled for it per seed ([22](22_scenarios.md)). This keeps the effect of disturbances separable from the effect of the instance.

## 2. Parameters

| Parameter | Meaning | Default |
|---|---|---|
| `seed` | random seed | (required) |
| `n_machines`, `n_orders`, `n_operations` | totals, including template orders and their operations | (required) |
| `min_order_length` | minimum number of operations of a generated order | 1 |
| `max_machines_per_op` | number of eligible machines per operation, uniform in $1..$`max` | 1 |
| `duration_range` | base duration $b_o$ of an operation, uniform integer in [min, max] | (1, 10) |
| `max_duration_spread` | $p_{o,m} = b_o + \delta_{o,m}$, $\delta_{o,m}$ uniform in $0..$spread; so $\max_m p_{o,m} - \min_m p_{o,m} \le$ spread | 0 |
| `release_range` | release $r_k$, uniform integer in [min, max] | (0, 0) |
| `routing_modes` | allowed precedence structures; each generated order draws one uniformly | (`chain`) |
| `max_branches` | maximum number of parallel branches in `split`, `join`, `split_join` | 2 |
| `templates` | orders with a given precedence structure (see section 4) | none |
| `due_date_tightness` | set of tightness factors $\mathrm{DDT}$; each order draws one uniformly, $d_k = r_k + \lfloor \mathrm{DDT}_k \Lambda_k + 1/2 \rfloor$ ([06](06_due-dates.md)); own random stream | () = no due dates |
| `name` | instance name; default `gen-m{machines}-k{orders}-o{operations}-s{seed}` | derived |

Both generators write schema version 0.8 (`generator.py:99`, `carrier_generator.py:285`); the "schema 0.3" of the change log is the version of 2026-10-30.

Validation (`GeneratorParams`): ranges with min ≤ max; `max_machines_per_op` ≤ `n_machines`; `min_order_length` at least the minimum length of every allowed routing mode; enough operations for all generated orders at their minimum length.

## 3. Construction

1. Machines $M_1, \dots, M_n$.
2. Order lengths: every generated order gets `min_order_length` operations; each remaining operation is added to a uniformly drawn generated order.
3. Precedence per order of length $n$, depending on the drawn routing mode:

| Mode | Structure | Minimum length |
|---|---|---|
| `chain` | $1 \to 2 \to \dots \to n$ | 1 |
| `split` | head operation $\to$ $k$ parallel branches (chains), no rejoin | 3 |
| `join` | $k$ parallel branches $\to$ tail operation | 3 |
| `split_join` | head $\to$ $k$ branches $\to$ tail (fork and reconvergence) | 4 |

   $k$ is uniform in $2..\min(\text{max\_branches}, \text{number of branch operations})$; the branch operations are split into $k$ non-empty consecutive chains at uniformly drawn cut points.
4. Per operation: number of eligible machines uniform in $1..$`max_machines_per_op`, machines drawn without replacement, base duration and spread as in section 2.
5. Release per order from `release_range`.

`split_join` reproduces the structure of the dental orders on a basic level (one path for the secondary part, paths for the primary parts, reconvergence at QM); identical primary-part paths are not generated automatically but can be given as a template.

The generated instance passes the same validation as every JSON instance (`Instance`), in particular acyclicity.

## 4. Templates

A template gives the operations of one order with their predecessors; per operation it may also give the eligible machines with durations. Given options are kept, missing ones are generated as in section 3. Template orders are named `T1, T2, ...`, generated orders `O1, O2, ...`, operations of generated orders `1..n`.

## 4a. Instances with carriers

A second generator builds instances with carriers ([03](03_carriers.md)), stated generally and parameterized for the dental case (user, 2026-11-02):

| General rule | Dental case |
|---|---|
| Every order follows one route template with scopes (order, part type, carrier) | design → milling of the primary parts → print → oven → QM → saw → finish |
| Every order has one **carried** part; its **size** $n_k$ is the number of **counted** parts of the order, $n_k \sim U\{a, \dots, b\}$ | one secondary part with $n_k$ telescopes, one per primary part; $n_k \in \{1, \dots, 7\}$, median 4 |
| Carrier capacity $Q$ in size units | 12 telescopes (e.g. 3 secondary parts with 4 telescopes) |
| At most $Q_R$ carriers per run of the run step | 4 plates per print |
| An operation scoped to a part type takes $n \cdot p$ for $n$ parts of that type, $p$ drawn per order (s-batch without setup) | milling of $n_k$ primary parts |
| Part time for the run estimator: $n_k \cdot$ `unit_time` | print time per telescope |

**Nesting emulation.** Nesting is external in the real process (it delivers carriers and print runs). The generator emulates it: orders in due-date order (then release, then index), carriers filled one after another (next fit) up to $Q$, consecutive carriers grouped into runs of $Q_R$. With `carrier_by_due_date` (2026-11-26, user: "bei gleicher Prio greedy füllen, sonst nach Prio separieren", i.e. fill greedily at equal priority, otherwise separate by priority) a carrier holds orders of one due date only, the due date standing in for the priority; default off, so earlier instances stay unchanged. Other priority classes are not modeled. Next fit keeps urgent parts together but can leave carriers underfilled; real nesting may fill them better.

**Blanks** (second carrier kind, [03](03_carriers.md) G1): if route operations carry the counted type, the counted parts (dental: primary parts) go on blanks, next fit in the same order up to the blank capacity $Q^B$, one part at a time, so an order may span two blanks. In the real process a worker composes the blank (whether a planner should, is open); the emulation stands in for it. **Steps per carrier** (`per_carrier`): every carrier is its own run (setup, main, removal); the main operation is the sum of the part times, a part's time being its size times `unit_time` (plate: telescopes, blank: one per primary part). **Machine pools** (`machine_pool`): several steps on the same machines (blank and carrier milling on the mills; separation and polishing on the bench, a stand-in for workers before the workers component, [04](04_workers.md)).

Due dates (if a tightness set is given) are drawn before nesting from the lead-time bound $\Lambda_k$ incl. carrier steps ([06](06_due-dates.md)), own random stream as in `assign_due_dates`; with a calendar moved to the next shipping cutoff (V11).

**Workers and calendar** (2026-11-12, user): the route template carries the worker share of each step ([04](04_workers.md)): `worker` (whole, prefix, suffix, qualified) on an order or part operation stays on the operation, on a carrier operation it goes to the carrier step (one share of the main operation, for a batch step one per machine run); `attended` (setup, removal) marks the setup and removal operations of a step in runs as needing a worker. The parameters take `workers` and a `calendar`. Before, the generator had no workers, so no operation was tied to shifts: in a check (6 orders of the dental example with the default calendar, CP-SAT makespan) 35 of 66 operations started outside 08:00–17:30, and the factory had roughly 3.5 times the capacity of a real week. Without these parameters the output is unchanged (checked against dumps of four parameter sets).

**Options for the Fidentis case** (2026-11-16, user): `count_lognormal` $(n^{\mathrm{med}}, \xi)$: $n_k = $ round of $e^{X}$,
$X \sim N(\ln n^{\mathrm{med}}, \xi^2)$, clipped to `count_range` (median $n^{\mathrm{med}}$; the mean is larger,
$n^{\mathrm{med}} e^{\xi^2/2}$ before rounding and clipping, 4.5 for $n^{\mathrm{med}} = 4$, $\xi = 0.5$; not $m$:
the machine, not $\sigma$: the scenarios); `run_capacity` $Q^{\mathrm{run}}$: size units per run
(telescopes per print), consecutive carriers form a run while at most $Q_R$ carriers and $Q^{\mathrm{run}}$ size
units; `base_durations`: time once per order or part operation on top of $n \cdot p$ (a setup per order;
2026-11-17); `unit_base`: run-step part time $p_\pi = $ `unit_base` $+ n_k \cdot$ `unit_time`; `no_machine`: order, part
and carrier steps without a machine, not the run step or p-batch steps (a `duration`; they need a worker share, [V6]); `sizes` (added 2026-11-25): the given size $n_k$ of every order (tuple of length `n_orders`, within `count_range`), used instead of the draw and applied after it, so the random stream of the durations stays the same (scripted day variants, [07](07_order-arrivals.md) §3b; also the phantom days of `control/phantoms.py`). Unset, they change nothing: the
instances of all parameter files and experiment configurations and the configuration hashes of the running
experiments are unchanged (tests with the digests from before; the new parameters are left out of the serialized
form at their default).

**Fidentis case** (`data/routes/fidentis.json`, `data/generator/fidentis.json`): route and times from the MES
(`seed_routes.py`, the seed table `SEED_STEPS` of `services/kpi/capacity.py`; both files are in the MES backend, `backend/app/services/process/seed_routes.py` and `backend/app/services/kpi/capacity.py` of `../PROD_DATA_MES_V2____postgres-dbms`, not in this repository), with the user's corrections of
2026-11-16 and 2026-11-17. Each MES step becomes one operation. Since 2026-11-17 (user) no step amortizes its
setup over a batch of $B$ units ($\mathrm{base} \cdot u / B + \mathrm{per\_unit} \cdot u$, the MES capacity model): a
carrier-bound step (members fixed by the carrier: QM, recheck, sawing, Gegenbetten, separation) pays its base once
per carrier inside the main operation of a per-carrier run (base $p^{\mathrm{su}}_s$, [03](03_carriers.md)), then the per-unit time; cleaning and blasting pay the full base per
plate; order and part operations the full setup once per order, $\mathrm{base} + \mathrm{per\_unit} \cdot u$ (user 2026-11-17: the
amortized share assumes s-batches across orders that nothing in the model formed then; pessimistic until s-batches
existed, done 2026-11-19, §6), rounded:

| MES step(s) | Operation | Resource | Time |
|---|---|---|---|
| DATA_PREP_SECONDARY | `data_prep_sec` (order) | none; worker prefix 45 | 120 |
| DATA_PREP_SEC_MILL | `data_prep_sec_mill` (order) | worker | 20 |
| AM_PREP, AM_PRINT, PART_POWDER_REMOVAL | `print` run: setup, main, removal | printer; setup and removal attended | 90 + 5 per plate; estimator below; 15 + 5 per plate |
| PART_CLEANING, SAND_BLASTING | `clean`, `blast` (plate) | worker, no machine | 15 + 10, 5 + 5 per plate |
| HEAT_TREATMENT | `oven` (plate, p-batch of 2) | oven; worker prefix and suffix 20 | 220 |
| MILL_PREP_SECONDARY, MILL_JOB_SECONDARY, SECONDARY_PLATE_REMOVAL | `mill_carrier` per plate | mill; setup, removal attended | 15 + 30 per telescope + 5 |
| REWORK_CHECKOUT | `qm`, `recheck1`, `recheck2` (plate) | worker, no machine | 15 + 15 per telescope |
| REWORK | `rework1`, `rework2` (plate) | mill; setup, removal attended | 15 + 70 per telescope + 5 |
| SAWING | `saw` (plate, separating) | worker, no machine | 15 + 15 per secondary part |
| SUPPORT_REMOVAL … POLISH | per secondary part | worker | 30, 55, 15, 30 |
| DATA_PREP_PRIMARY | per primary part | worker | 15 + 15 per part |
| MILL_PREP_PRIMARY, MILL_JOB_PRIMARY, REMOVE_MOUNT | `mill_blank` per blank (forming) | mill; setup, removal attended | 15 + 45 per part + 10 |
| GEGENBETTEN | `gegenbetten` (blank) | worker for $5 + 5n$, then 15 curing (rest), no machine | 5 + 5 per part + 15 |
| PREP_MILL_FLIPPED | `mill_flipped` per blank | mill; setup, removal attended | 10 + 30 per part + 5 |
| PART_REMOVAL_FROM_BLANK, PRIMARY_POLISHING, FINISHING_PRIMARY | `separate` (blank), per primary part | worker, no machine | 10 + 10 per part; 10 + 20, 10 + 10 per part |
| INSPECTION, DOCUMENTATION, PACKAGING_SHIPPING | order | worker | 20 each |

**Main-experiment route** (`data/routes/fidentis-schoene-welt.json`, data at commit `ee2dac6`, 2026-12-15, protocol (198)): `rework1`, `rework2` and `mill_flipped` have `attended: ["setup", "removal"]`, with `per_carrier` setup 3 and removal 2 in `data/generator/fidentis-schoene-welt.json`. They have a setup, so the earlier state (setup 0, attended removal only; `2275bd3`, protocol (180)) no longer holds. The table above is the MES-times route `fidentis.json` (setup 15 / 10, removal 5), not this one.

Print: part time $150 + 45\,n_k$, estimator $p^0 = 66$, $\lambda = 0.8$, which reproduces the MES rule
$(150 + 45 n)(1 + 0.8(B - 1))$ for $B$ parts of $n = 4$ telescopes ($p^0 = 0.2 \cdot 330$). Precedence as in the
MES: QM needs the milled plate and the polished primary parts (cross-lane dependency), finishing of the primary
parts needs the last recheck, inspection needs both lanes. Parameters: plate 16 telescopes, print at most 4 plates
and 40 telescopes, blank 20 primary parts, $n_k$ log-normal with median 4 and $\xi = 0.35$ in $[2, 8]$ (user: 2 to 8; $\xi$ own, §6),
2 workers, 1 printer, 1 mill, 1 oven, default calendar. Hand values for one order of 4 telescopes: mill time of the
primary lane $205 + 135 = 340$ (until 2026-11-26: $273 + 255 = 528$), of the secondary lane $140 + 2 \cdot 300 = 740$.

Corrections against the seed table (user 2026-11-16): the primary milling was split into two passes without
adjusting the times, so each pass takes 60 per part (seed: 120 each); QM does not occupy the mill; COM is no
machine, only "a worker on a part, carrier or order"; the secondary mill run (MES step MILL_JOB_SECONDARY) is not split (120 per secondary part,
here 30 per telescope).

## 4b. Instances with order arrivals

`simulation.arrival_generator` wraps the carrier generator for arrival experiments ([07](07_order-arrivals.md) §3a): it samples acceptances (Poisson per weekday, uniform in the shift) and arrivals (next nesting time), calls `generate_carrier_instance` once for all orders (so all packages share the same carrier steps and drawn durations), then sets acceptance, arrival = release and due date per order and nests every package separately with the same `nest` helper (IDs prefixed `P<batch>`; the ids still say batch). The base parameters must have a calendar, `release_range` (0, 0) and no `due_date_tightness` (both come from the arrivals). The first version (2026-11-13) had only this; the later options of `ArrivalParams` (`arrival_generator.py`; model in [07](07_order-arrivals.md) §3a, §3b and [33](33_order-release-interface.md)):

- **Due date:** either `due_working_days` (the $n$-th shipping cutoff after the acceptance, default 4) or `due_tightness` (lead-time bound times a factor, [06](06_due-dates.md)); exactly one of the two.
- **Backlog** (`backlog`, `backlog_earliest_cutoff`): orders known at $t = 0$, with due dates as if accepted on the working days before; the cutoff of a backlog order is drawn uniformly from the `backlog_earliest_cutoff`-th (default 3) to the `due_working_days`-th.
- **Release quota** (`quota`, `quota_size`; 2026-11-17): `_release_by_quota` sets arrival = release per accepted order by a quota per nesting weekday, counted in default orders of `quota_size` (default 4) telescopes, instead of every order at the next nesting time; the backlog stays bound at $t = 0$ ([33](33_order-release-interface.md) step A).
- **Scripted days** (`days`, 2026-11-25; `day_variants` draws them): the order sizes of each working day replace the Poisson rates; the sizes reach the carrier generator as `CarrierGeneratorParams.sizes` (§4a), so the durations stay unchanged ([07](07_order-arrivals.md) §3b).
- **`assemble`:** builds the instance of a given set of orders, every distinct arrival nested as one package `P1, P2, ...` in arrival order; used for the hindsight instance (`generate_arrival_instance`) and, during a run with release, for the orders bound so far ([33](33_order-release-interface.md) step B3).

`nest` was extracted from `generate_carrier_instance` (2026-11-12); the output of the carrier generator is unchanged (dumps of four parameter sets before and after).

## 5. Implementation in code

`simulation.generator`: `GeneratorParams` (Pydantic, frozen, `extra="forbid"`; also the format of the parameter file), `generate_instance(params) -> Instance`. Random numbers from `random.Random(seed)` (standard library).

Tests (`tests/test_generator.py`): same seed gives the same instance, another seed another one; counts, order lengths, numbers of eligible machines, duration ranges, spread and release ranges hold; each routing mode has its shape (sources, sinks, forks, merges, branch count); templates keep structure and given options; one test per parameter inconsistency; a generated instance round-trips together with its parameter file and has a feasible dispatching schedule.

Carriers: `simulation.carrier_generator.CarrierGeneratorParams` (route as `RouteOperation`s, machines per step, duration ranges per step, `carried_type`, `counted_type`, `count_range`, `carrier_capacity`, `carriers_per_run`, `run_step`, `setup`, `removal`, `unit_time`, `estimator`, `batch_capacity` (p-batch carrier step → carriers per planner-decided run, e.g. oven 3), `per_carrier` (carrier step → setup, removal, `unit_time`, `part_base` (per part, independent of its size; part time `part_base` + size · `unit_time` > 0)), `machine_pool` (step → machines of another step), `blank_capacity`, `due_date_tightness`, `workers`, `calendar`; per route operation `worker` and `attended`; for the Fidentis case `count_lognormal`, `run_capacity`, `unit_base`, `base_durations`, `no_machine`, `s_batch_steps`, `setup_per_carrier`, `removal_per_carrier`, `carrier_by_due_date`, §4a; `sizes`, §4a, §4b) and `generate_carrier_instance`. Validation: ranges, machines (via the pool) and durations for every step of the route, maximum size within the capacity, run step is a carrier step and carries no blank parts, estimator needs `unit_time`, `per_carrier` only for carrier steps that are neither run nor batch steps, carrier operations carry only the carried or the counted type, `blank_capacity` exactly when carrier operations carry the counted type. Options since 2026-11-16 (`check_consistency`, `carrier_generator.py`): `attended` only on carrier operations; `base_durations` not for carrier steps; `no_machine`, `base_durations`, `machine_pool` and `s_batch_steps` only for steps of the route, `no_machine` not for the run step or p-batch steps and not for steps that also have machines; `count_lognormal` median within `count_range`; `run_capacity` at least `carrier_capacity`; `unit_base` needs `unit_time`; `sizes` as long as `n_orders` and within `count_range` (tests `test_invalid_fidentis_options_rejected`, `test_invalid_sizes_rejected`). **Route files** (2026-11-13, user): `route` is either the list of route operations or the path of a JSON file holding it, relative to the file being read (`simulation.io.json_loader.resolve_reference`, resolved by `read_model`); the routes live once in `data/routes/` (`dental.json` without, `dental-workers.json` with worker shares, two files because shares without workers are rejected ([V7])) and are referenced by the generator parameter files and the experiment configurations. Generated instances stay self-contained (every operation written out): an instance is the record of an experiment, and a later change of a route file must not change it; the config digest hashes the resolved content, so a changed route gives a new hash. Tests: a referenced route resolves like the inline one, also relative to an experiment configuration; a missing file and a reference without a file being read are rejected. Example parameter file: `data/generator/dental-carriers-example.json` (40 orders; **the durations are placeholders, not Fidentis data**). Tests (`tests/test_carrier_generator.py`): nesting by hand (7 orders of size 4, capacity 12, 2 carriers per run: carriers O1–O3, O4–O6, O7; runs C1+C2, C3); determinism; for 10 seeds capacity, run size and due-date order of the nesting; part-type operations scale with $n_k$; generated instances solvable by rules and CP-SAT and replayed unchanged; nine negative tests (`test_invalid_parameters_rejected`). With blanks: nesting by hand (3 orders of 4 primary parts, blank capacity 6: B1 = O1 + half of O2, B2 = other half of O2 + O3), part times (plate $4 \cdot 4 = 16$, primary part 12), both milling steps on the same mills, blank milling $6 \cdot 12$, polishing of O2 waits for both blanks; solvable and replayed unchanged; eight negative tests. Workers (2026-11-12): shares reach the instance (order operations, carrier steps, attended run setup and removal), due dates on cutoffs; a generated instance with workers is solved by CP-SAT, checked (C11–C14) and replayed unchanged, and every whole share lies within a shift on a working day; `attended` only on carrier operations; shares without workers rejected ([V7]). Example file with workers `data/generator/dental-carriers-workers.json`: the dental example plus workers A–D, the default calendar, whole shares for design, separation, polishing, QM, saw and finish, attended setup and removal for blank milling, print and carrier milling, oven loading and removal 10 each (placeholders, own). For its 40 orders (287 operations) CP-SAT finds feasible plans within 60 s but proves little: makespan 3043 against the bound 1552, total tardiness 43 against 0. Example file (2026-11-03): blanks of 16 parts, blank milling 8 per part, carrier milling 3 per telescope, setup and removal 10 each, separation 5–10, polishing 3–6 per part (all placeholders).

## 6. Assumptions and open points

- Blanks: capacity in parts, not by size or material; next fit per part; the composition is fixed before planning.
- Carriers: one carried part per order; all machines of a step identical; carrier steps take one duration per step and instance; next-fit nesting in due-date order without priority classes; placeholder durations in the example file.

- Uniform distributions throughout; no correlation between the durations of an operation on different machines beyond the common base duration.
- Branches are chains; nested splits are only possible via templates.
- Loads are not generated beyond the carrier rules; workers enter through the route template (all workers identical except `qualified`).
- The example route still contains design, which in the real process precedes nesting; finishing the dental route is a separate todo (user, 2026-11-12).
- **Fidentis case, own modeling choices.** Two rework rounds are confirmed as a modeling choice (user 2026-11-30, Timeplan D5); clearance of the number for the thesis is open; the other choices in this bullet are still to be confirmed with the user: rework as two full rounds (`rework1`,
  `recheck1`, `rework2`, `recheck2`), an expected 2 rework passes per telescope (no symbol: $\rho$ is the run mode) (user: "definitely more
  than 1, go with 2"); partial rework shows only in the expectation; stochastic rounds are the intended later
  version (user). The attended 10 per telescope of a rework round is folded into its unattended main part (worker
  time about 20 per telescope too low). Worker-only carrier steps (cleaning, blasting, QM, recheck, sawing,
  Gegenbetten, separation) have **no machine** since 2026-11-17 (`CarrierStep.duration`, generator `no_machine`
  also for carrier steps; [03](03_carriers.md)), with a whole share each; before, they ran on a stand-in pool
  `hand` of one machine per worker, which had to grow with the workers and, with the curing of Gegenbetten as an
  unattended removal, blocked a stand-in machine while no worker was needed (the dental example keeps its `bench`
  pool of 2 for 4 workers, its instances are pinned). Gegenbetten: one operation of $20 + 5n$ (base 5 plus the
  15 of curing) with a share `rest: 15` ([04](04_workers.md)): the worker works $5 + 5n$, then the blank cures
  without anyone. The base once per carrier of the carrier-bound steps is the base
  $p^{\mathrm{su}}_s$ of the per-carrier run (`PerCarrierStep.base`), inside the main operation: one share, one
  worker, no gap (2026-11-17; the first version of the same day used a separate setup operation, which let another
  worker continue after a gap, user: not realistic). Powder removal is the removal of the print run (the printer stays
  blocked until a worker empties it). Print setup $90 + 5$ per plate and powder removal $15 + 5$ per plate (`setup_per_carrier`,
  `removal_per_carrier`, 2026-11-18; before: fixed 95 and 25). Removal of the
  mount without its 2 per part (folded into the 45 of `mill_blank`; 62 and 60 until 2026-11-26, user: per part too long). The secondary mill run scales per telescope,
  exact only at 4 telescopes per secondary part; sawing scales per secondary part (`part_base` of a per-carrier
  step: time per part independent of its size).
- **Order size** (user 2026-11-16: 2 to 8 telescopes, default 4; no data for the spread; "probably a normal
  distribution"): log-normal kept (own choice): the range is skewed around the default (2 below, 4 above), which a
  symmetric normal clipped to $[2, 8]$ would not reproduce; $\xi = 0.35$ puts about 95 % of the unclipped mass
  in $[2, 8]$ ($\ln 8 - \ln 4 \approx 2 \cdot 0.35$). 1000 draws: 2: 9 %, 3: 28 %, 4: 27 %, 5: 20 %, 6: 9 %,
  7: 4 %, 8: 3 %, mean 4.18. Adjustable; to be replaced when Fidentis data exist.
- **Shift limit:** a whole share must fit one part of the shift (08:00–12:00 or 13:00–17:30, no preemption at the
  break; 510 worker minutes per day is right, user), so a manual operation is at most 270 minutes: QM per plate
  $16 \cdot 16 = 256$ (16.5 rounded down to fit), polishing of the primary parts of one order $21 \cdot 8 = 168$.
  Polishing is an s-batch over parts in the MES (one to many parts per run, user); here one operation per order and
  part type covers all its parts (operations per part are a todo, [32](32_target-data-model.md) §2).
- **Blanks do not match practice** (user 2026-11-16): a worker composes a blank at milling time from primary parts
  of several orders, depending on the remaining blanks, their height and the parts; here a blank is formed at
  nesting and never spans packages (V21), so daily packages of one or two orders get blanks of 4–16 of 20 parts
  and a full setup each. **Kept (user 2026-11-16: "more realistic")** against the alternative of per-order primary
  milling without blanks (setup amortized as in `capacity.py`). Errors in both directions: package blanks pay more
  setups than reality (pessimistic, about 40 mill minutes per blank against about 1080 per order, the hand values above; 1268 before 2026-11-26), but no order
  waits for others to fill a blank (optimistic). Per-order milling with amortized setup would be optimistic in
  both, with a full setup per order the most pessimistic.
- **s-batches across orders (user 2026-11-17: needed, e.g. for the primary data preparation; the planner must form
  them; done 2026-11-19, commit `6a204ee`):** in the MES many worker steps run as s-batches over parts of several
  orders with one setup (`max_batch`, [32](32_target-data-model.md) §2). Before 2026-11-19 the order and part
  operations of the Fidentis case paid the full setup per order (`base_durations`), the pessimistic side; the former
  amortized times (setup $/ B$ per part) were optimistic, since no operation waited for an s-batch to fill.
  **Done 2026-11-19** ([08](08_serial-batches.md)): `data/generator/fidentis.json` lists `s_batch_steps`, the ten order and part steps
  with their `base_durations` as setup, `clean` (setup 15) and `blast` (setup 5) with at most 4 plates; the
  durations are unchanged (setup inside), the planners form the batches.
- **Volume:** one mill at about 1080 minutes for an order of 4 telescopes alone (setups not shared; $340 + 740$, hand
  values above; the earlier 1268 was $528 + 740$ before the milling correction of 2026-11-26) bounds the case;
  arrival rates of experiments with this route must follow from it, not from the 4–8 per day of the configurations
  of 2026-11-13. Corrected arithmetic of the earlier "about one order per working day": one working day of the mill
  has 570 minutes (08:00–17:30) plus at most one overnight run, so $1080 / 570 \approx 1.9$ working days per order
  without an overnight run (1268: 2.2), and $1080 / 1440 = 0.75$ days per order if the mill ran the whole 24 hours
  (1268: 0.88). The earlier statement therefore holds only as a bound for a mill that runs nearly around the clock;
  the basis it was derived from is not recorded, so the working-day bound is **left open** (to be recomputed with
  `average_daily_capacity` of the case, not done here). Due rule of the company case: 10 working days after the
  acceptance (user; `due_working_days` of the experiment, not of the generator).
- **"Schöne Welt" variant** (German for "beautiful world", the supervisor's idealized average day; `data/generator/fidentis-schoene-welt.json`, route `data/routes/fidentis-schoene-welt.json`;
  2026-11-25, own calibration on the user's assumption, not data): the supervisor's average day of 4 orders of 5
  telescopes, finished within 5 working days, with 3 workers, 2 mills, 1 printer, and the bottleneck at 75–80 %
  (assumed, user). With the MES times above this day needs 6000 mill minutes against about $2 \cdot 1543$ (194 %)
  and 3890 worker minutes against $3 \cdot 510$ (254 %). Every time of the case (durations, setups, removals, unit
  times, worker shares, estimator) is multiplied by $\mathrm{sf}$, rounded, at least 1, so the proportions stay about the
  same (user: "only approximately"). First $\mathrm{sf} = 0.27$ (2026-11-25), calibrated with `average_daily_capacity`
  (last start at 19:00 with overtime, the longest operation on every mill every night: 79 %); the rule planner then
  used the mills only 197 minutes a night and the run was not stationary (protocol (116)). Since 2026-11-26
  (user): **$\mathrm{sf} = 0.23$, plates of 10 telescopes, one due date per plate** (`carrier_capacity` 10,
  `carrier_by_due_date`, §4a), blank milling 45 and flipped milling 30 per part before scaling (protocol (119)).
  Mills, like workers, have two capacities (user): without overtime a worker sets up a mill until shift end, so a
  mill works 08:00–17:30 (570) plus one typical overnight run, the mean of a rework run and the blank milling of
  one day, $(160 + 200)/2 = 180$; with overtime the last start is 19:30 and the longest run (200) follows
  (`average_daily_capacity(..., overtime=False)` and the default). Target (user): 75–80 % without overtime. One day
  (4 × 5, plates of 2 orders, no backlog) before the worker minimum: mills $1156 / 1500 = 77\,\%$ without,
  65 % with overtime; $\mathrm{sf} = 0.22$ gives 75 %, $0.24$ 80 % (calibration script in the scratchpad, not in the
  repository). **Minimum worker time 5** (user 2026-11-26): after scaling, every worker share of a default order is
  at least 5 minutes: fixed whole-worker durations (blast), the base of whole-worker order and part operations
  ($\max(\text{base}, 5 - p)$: steam, finish, inspect, document, pack), the attended setups and removals of the
  mill runs, the print removal ($\max(\text{removal}, 5 - \text{removal per plate})$); the s-batch setups equal the
  new bases, those of cleaning and blasting stay (they must be shorter than an operation, [V23]). Result: no share
  below 5; mills $1175 / 1500 = 78\,\%$ without, 66 % with overtime (bottleneck); workers 878 of $3 \cdot 510$,
  57 % (47 % with overtime; upper bound, s-batch setups not merged).
  Exception (user 2026-12-15): rework and flipped milling have an attended setup of 3 and an attended removal of 2
  (5 together, as the single removal of 5 before), so these two shares break the minimum on purpose ("Dann soll
  dafür halt die Regel von min 5 gebrochen werden"); mill and worker minutes per run are unchanged.
- The parameter file stores the generator parameters, not the generator version; a change of the generator code changes the instance for the same parameters. The tests pin the current behavior only indirectly.

## 7. Sources

Own design. Benchmark generators from the literature (e.g. the generation of the Brandimarte instances) have not been read and are not followed.

## 8. Change log

| Date | Commit | Change |
|---|---|---|
| 2026-10-22 | 2b20b69 | Instance generator with routing modes chain, split, join, split_join, templates, parameter file. |
| 2026-10-30 | 17d05a8–28ac70f | Parameter `due_date_tightness` (due dates, see 06); schema 0.3. |
| 2026-11-02 | ee3b2b1–cd7ca2b | Generator for instances with carriers: one carried part per order with size = number of counted parts, carrier capacity, runs, nesting emulation in due-date order; dental example parameters. |
| 2026-11-03 | 31b7574–91ebc7c | Generator parameter batch_capacity (oven runs). |
| 2026-11-03 | 31b7574–91ebc7c | Blanks, steps per carrier and machine pools in the carrier generator; dental example with blank milling, separation, polishing and carrier milling. |
| 2026-11-12 | c72a018 | `nest` extracted; arrival generator (§4b). |
| 2026-11-12 | c72a018 | Workers and calendar in the carrier generator (`worker`, `attended` in the route; `workers`, `calendar` in the parameters); due dates on cutoffs; example `dental-carriers-workers.json`. |
| 2026-11-13 | 0bd8faf | Route files: `route` may be a path (`data/routes/`), referenced by the generator parameter files and the experiment configurations; resolved content unchanged. |
| 2026-11-16 | c3c7387 | Options `count_lognormal`, `run_capacity`, `unit_base`, `no_machine` (unset: instances and configuration hashes unchanged); Fidentis route and parameter file from the MES seed times with the user's corrections. |
| 2026-11-17 | see protocol (64) | Fidentis Gegenbetten with a share `rest: 15` (worker $5 + 5n$, curing 15 unattended). |
| 2026-11-17 | see protocol (64) | Fidentis worker-only carrier steps without a machine (`hand` removed); `no_machine` also for carrier steps (not the run step or batch steps). |
| 2026-11-17 | see protocol (63) | `PerCarrierStep.base` (base inside the main operation); Fidentis carrier-bound steps without a separate setup operation. |
| 2026-11-17 | see protocol (62) | `PerCarrierStep.part_base`; Fidentis carrier-bound steps (QM, recheck, sawing, Gegenbetten, separation) with the base once per carrier as run setup, cleaning and blasting with the full base per plate (user). |
| 2026-11-17 | c3c7387 | Option `base_durations`; Fidentis order and part operations with the full setup per order. |
| 2026-11-19 | 6a204ee | Option `s_batch_steps` (pass-through, omitted when empty); Fidentis case with 12 s-batch steps ([08](08_serial-batches.md)). |
| 2026-11-25 | f46302a | "Schöne Welt" variant of the Fidentis case: all times × 0.27, 3 workers, 2 mills (§6). |
| 2026-11-26 | f46302a | Schöne Welt: $f = 0.23$ (75–80 % of the mills without overtime), worker shares at least 5, plates of 10 by due date (`carrier_by_due_date`, §4a), capacity without overtime (§6). |
| 2026-11-26 | f46302a | Blank milling 45 and flipped milling 30 per part (were 62 and 60, user); schöne Welt 10 and 7 at $f = 0.23$ (12 and 8 at the earlier $f = 0.27$). |
| 2026-12-08 | f490ffe | Consistency pass (review/math-2026-12-07): stale pointers (terminology, 22, 04, MES paths), §4b names the later arrival options, `sizes` and the validation of the options of 2026-11, s-batch bullet marked done, mill minutes 1268 → 1080 with the corrected volume arithmetic, test count 7 → 9, Schöne-Welt blank/flipped milling 10 and 7, hashes filled in, rows sorted by date. |
| 2026-12-08 | f490ffe | Symbol and term decisions (user 2026-12-08): time-scale factor of the Schöne-Welt variant $f$ → $\mathrm{sf}$ (the rows of 2026-11-26 keep $f$); "nesting batch" → nesting time or package (ids `P<batch>…` unchanged). The MES formula with the batch size $B$ and the units $u$ (§4) is quoted and keeps $B$. |
| 2026-12-08 | 2275bd3 | Removal 5 on `rework1`, `rework2` and `mill_flipped`, attended (user 2026-12-08: these steps have a removal); taken from the setup so the mill and worker time per run stay the same (user): rework setup 20 → 15, flipped milling 15 → 10. Schöne Welt: removal 5 as `mill_carrier` there (not scaled by sf, user), setup 5 → 0, so only the removal is attended (route `attended: ["removal"]`); protocol (180). |
| 2026-12-09 | 54cb77e | Two rework rounds confirmed as modeling choice, clearance open (todo-thesis-review, 4.2.2) |
| 2026-12-15 | ee2dac6 | Schöne Welt: rework and flipped milling attended setup 3 + removal 2 (were setup 0, removal 5; user 2026-12-15: "rework hat rüsten und removal genauso wie mill_flipped"), route `attended: ["setup", "removal"]`; the sum 5 and the minutes per run stay; the 5-minute minimum is broken for these two shares (user). Main configurations as `main2-*`; protocol (198). |
| 2026-12-17 | (this commit) | §4a: setup and removal of rework and flipped milling in the main-experiment route stated as the data has them since `ee2dac6` (todo-thesis-review, own-claim review) |
