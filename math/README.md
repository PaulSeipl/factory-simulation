# Mathematical documentation

Formal model of the scheduling problem; basis for the modeling chapter of the thesis. Tracked in the Git repository (since commit `6463434`).

| File | Content |
|---|---|
| [notation.md](notation.md) | Central notation: all sets, indices, parameters and variables, with correspondence to the notation of the sources. |
| [terminology.md](terminology.md) | Binding terminology (order, operation, part, carrier, run, load, …); imported by `simulation/CLAUDE.md` and `seipl27/CLAUDE.md`. |
| [01_basic-fjsp.md](01_basic-fjsp.md) | Base model: FJSP with arbitrary precedence graphs (Kasapidis et al. 2021) plus release times; constraints, makespan, CP-SAT mapping. |
| [02_instance-validation.md](02_instance-validation.md) | Validation of the instance (input, not plan constraints): V0 well-formed, V1–V23 semantic rules per component, `[Vn]` tags in the error messages, negative tests per rule. |
| [03_carriers.md](03_carriers.md) | Carriers (build plates and blanks, persistent binding from forming to separation), loads and runs: format with parts, scopes and carrier kinds, derivation rule for the synchronization, QM per carrier, C8 (one machine per run), C9 (blocked span), C10 (oven p-batches); implemented in all parts. |
| [04_workers.md](04_workers.md) | Workers and work calendar: shifts, lunch break (common start only a soft goal in (O5)–(O6), not (O11)), overtime, shipping cutoffs, worker shares (whole, prefix, suffix), operations without machine, constraints C1', C11–C14 and checker, tardiness in missed shipping days; implemented in checker, DES, dispatching rules, shift repair and CP-SAT (phases 1–4). |
| [05_rescheduling-frozen-part.md](05_rescheduling-frozen-part.md) | Rescheduling: predictive-reactive strategy, frozen part, C6/C7, stability in the rolling plan (frozen horizon C7$^h$, promises O8), shift repair (left and right shift, gaps kept), thresholds triggering a complete rescheduling (any planner: rules, CP-SAT, GA, MCTS); roles of DES and planning tool; accumulated drift fixed by an anchor, stability by the frozen horizon and the promises (implemented 2026-11-28); open points trigger direction, max-vs-mean ablation, dynamic threshold, QM rework. |
| [06_due-dates.md](06_due-dates.md) | Due dates per order (soft): instance format, generation from the longest path or from a reference plan with a tightness factor, lead-time bound, objectives total tardiness (also in missed shipping days) and number of tardy orders, their lexicographic combination (O3) with promises and buffer-first variants (O8)–(O11), CP-SAT mapping, EDD. |
| [07_order-arrivals.md](07_order-arrivals.md) | Order arrivals: acceptance, arrival and release per order, packages (a carrier and a run never span arrivals), visible sub-instance of the planning tool; DES event, arrival trigger, sampler, scripted arrivals and experiment runner implemented. |
| [08_serial-batches.md](08_serial-batches.md) | s-batches across orders: one worker share and one setup per batch, chosen by the planner; format, V23, duration with the setup inside the singleton time; checker C15, DES, rule and CP-SAT implemented (all 8 steps done), Fidentis case with s-batch steps. |
| [11_dispatching-rules.md](11_dispatching-rules.md) | Dispatching: sequencing rules (SPT, FIFO, MWKR, LRP, EDD) with assignment rules (least load, ECT) or joint (15 combinations); workers, calendar, p- and s-batches and overtime candidates; hand-computed examples; Brandimarte results. |
| [12_cp-sat.md](12_cp-sat.md) | CP-SAT model of C1–C15 (static and from a snapshot for complete rescheduling): runs and p-/s-batches, workers and calendar, makespan and lexicographic objective levels, warm start, short calls and call budget, brute-force verification, Brandimarte results. |
| [13_des.md](13_des.md) | Discrete-event simulation, version 3: the factory: execution of a plan under disturbances (start offsets, late ones counted from actual readiness, OVERDUE events for overruns, planned machine and order kept), event heap, event log; snapshot with frozen part (no information leakage); plan updates from the planning tool. |
| [14_genetic-algorithm.md](14_genetic-algorithm.md) | GA (BRKGA): random keys for priority, machine, delay, overtime and join (batch partners) per operation, decoded by the dispatcher into parameterized active schedules (waiting for batch partners, overtime allowance); generation scheme, seeding with the rule plans, hand examples; rescheduling planner (snapshot, warm start, time limit); NSGA-II over the same keys as offline trade-off analysis. |
| [15_mcts.md](15_mcts.md) | Monte Carlo tree search over the dispatcher's decisions (hook `choose`): root commitment, UCB selection, fixed-width expansion in rule order, rule plans as incumbent; rescheduling planner; hand case against CP-SAT. |
| [16_rl.md](16_rl.md) | Learned dispatching policy (RL) on the dispatcher's candidates: scale-free features per candidate; features (R1), REINFORCE training (R2) and lexicographic advantage with validation (R2b) implemented; imitation pretraining (R2c), planner (R3) and evaluation (R4) open. |
| [21_instance-generator.md](21_instance-generator.md) | Random instance generator: parameters, routing modes (chain, split, join, split_join), templates, parameter file; instances with carriers (plates and blanks), instances with order arrivals, the Fidentis case. |
| [22_scenarios.md](22_scenarios.md) | Disturbance scenarios: log-normal processing-time factor per operation (mean 1), start offsets (probability $q$, maximum offsets $\Delta^{\pm}_{\max}$), realized durations. |
| [23_metrics.md](23_metrics.md) | Metrics of an execution run (M1–M12): realized makespan, mean flow time, start deviation and machine changes against the start plan, number of repairs and reschedulings, planner time, due-date, worker (overtime) and lead-time metrics, bottleneck load, plan metrics; CSV output. |
| [24_rerun-changes.md](24_rerun-changes.md) | Limits and bugs of the `main2-*` runs that the next runs address (R1–R13), which old rows stay valid, what stays a limit, and which thesis statements to check afterwards. |
| [25_research-questions-experiments.md](25_research-questions-experiments.md) | Points for the thesis: proposed research questions, the reasons for the phantom orders and for CP-SAT at arrivals with the GA after disturbances, the metrics of the phantom pairs, and what the experiments show about the model. |
| [31_llm-in-scheduling.md](31_llm-in-scheduling.md) | Literature note: LLMs in scheduling (assessment of the field, Shiau et al. 2026), own assessment, options A/B/C; decision A (no LLM for now). |
| [32_target-data-model.md](32_target-data-model.md) | Comparison with the target data model of the Adaptive Scheduler (diagrams; comparison of 2026-11-04, status per decision updated 2026-12-08): correspondence, decisions and todos (attended time, plate sets, capacity interface to nesting, s-batches, operations per part, workload balance); partly implemented in 04, 05, 08, 33. |
| [33_order-release-interface.md](33_order-release-interface.md) | Scope note: arrival forecast and capacity reserve as parameters of order release (nesting), capacity signal from the plan, toy model of the daily cycle, workload-control sources; release quota, norm (N5) and phantoms in the plan (N6) implemented. |
| [references.md](references.md) | All cited sources. |
| [todo-thesis-review.md](todo-thesis-review.md) | Open math/ fixes found by the thesis review of section 4.2 (2026-12-08); delete once done. |
| [protocol.md](protocol.md) | Working protocol: per pass the decisions, work, findings and open points, with references; newest first. |

Numbering: `0x` model components, `1x` solution methods and simulation, `2x` data generation and experiments, `3x` literature notes and scope decisions.

The folder `Claude outputs/` holds three Python files (`feasibility.py`, `test_feasibility.py`, `toy_cpsat.py`); they are not part of the model documentation above.

## Constraint labels in the thesis

The thesis numbers the constraints in reading order (user, 2026-12-07); the labels here and in the checker stay unchanged. Keep this table in sync with `seipl27/Text/anhang-constraints.tex` (the rows C14$^b$ and C15$^b$ are not yet in that file).

| Thesis | `math/` and checker | Meaning |
|---|---|---|
| C1–C5 | C1–C5 | base FJSP with precedence graph per order |
| C6 | C8 | one machine per run |
| C7 | C9 | blocked span of a run |
| C8 | C10 | oven p-batches |
| C1' | C1' | operations without a machine |
| C9 | C11 | one qualified worker per share |
| C10 | C12 | one share at a time per worker |
| C11 | C13 | shift window and overtime bound |
| C12 | C14 | lunch break |
| C12$^f$ | C14$^f$ | forced break postponement |
| C13 | C15 | s-batches |
| C14 | C6 | no start before the snapshot time |
| C14$^b$ | C6$^b$ | no break planned before the snapshot time |
| C15 | C7 | started operations unchanged |
| C15$^b$ | C7$^b$ | started breaks unchanged |
| C15$^h$ | C7$^h$ | frozen horizon |
| C15$^o$ | C7$^o$ | forced overstay |
