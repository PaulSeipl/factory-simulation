# 01 Basic FJSP

## 1. Prose description

A set of customer orders has to be processed on a set of machines. Each order consists of operations. Each operation can run on one of several alternative (eligible) machines, with a machine-dependent processing time. Within an order, operations are linked by precedence relations that form a directed acyclic graph (DAG). An order cannot start before its release time. Each machine processes at most one operation at a time, and operations are not interrupted.

This is the **flexible job shop scheduling problem with arbitrary precedence graphs** of Kasapidis et al. (2021, §2), extended by **release times**:

- The classical FJSP (Dauzère-Pérès et al., 2024, §2, p. 410) assumes a linear route per job (order). Replacing the route by an arbitrary DAG per job is the extension studied by Kasapidis et al. (2021). The review calls it *non-linear routes*, $\beta = bom$ (Dauzère-Pérès et al., 2024, §6.1, p. 421), and notes that it requires no decisions beyond those of the classical FJSP. Lunardi et al. (2020) use the same structure for the online printing shop. With a chain per order, the model reduces to the classical FJSP (Kasapidis et al., 2021, p. 4049); the Brandimarte instances are of this type.
- Release times replace the assumption that all jobs (orders) are available at time 0 (Dauzère-Pérès et al., 2024, assumption 2, p. 410; extension $\beta = r_j$, Table 1, p. 412). Lunardi et al. (2020) include release times per operation; ours are per order (see C4).

The remaining assumptions coincide with the sources: every machine is available from time 0, an operation is executed once by one machine, a machine executes at most one operation at a time, no preemption (Dauzère-Pérès et al., 2024, p. 410; Kasapidis et al., 2021, p. 4046).

**Complexity.** Lenstra & Rinnooy Kan (1979, Sec. 3.6, pp. 134–135, bib `lenstraComputationalComplexityDiscrete1979`) show by a reduction from 3-PARTITION that deciding whether a three-machine job shop with unit processing times has a schedule of length $\le D$ is NP-complete; Brucker (2007, Table 6.8, p. 240) lists the problem as NP-hard in the strong sense (star in Table 6.8; legend on p. 105, read as applying to Table 6.8 as well, both pages checked by the user 2026-12-18). Because all processing times are one, a pseudo-polynomial algorithm would solve these instances in polynomial time, so the strong sense follows unless P = NP (own argument, as in thesis 4.2.1). Garey et al. (1976, Theorem 3, p. 128) was used before; its two-machine instance contains tasks of length zero, which the present model excludes ($p_{o,m} > 0$), so it is no longer the main argument. The unit-time job shop is a special case of the present model: one eligible machine per operation ($|M_o| = 1$), all $p_{o,m} = 1$, chains as precedence graphs (an order may have a single operation), and $r_k = 0$. Hence minimizing the makespan over C1–C5 is NP-hard in the strong sense as well, and no polynomial-time exact algorithm is to be expected unless P = NP. The same holds for the total tardiness, the first level of the lexicographic objective (O11) of [06](06_due-dates.md), where $T_k$ is measured in the time unit of the schedule without a calendar (O1, not the day-rounded form of O1' and not the cutoff count). Precedent: Brucker (2007, Sec. 3.3, p. 48; PDF p. 59 = printed p. 48, checked in Zotero `EQ3R97Y2`) reduces $C_{\max}$ to $L_{\max}$ by $d_j = 0$ and $L_{\max}$ to $\sum_j T_j$: $L_{\max} \le k$ iff $\sum_j T_j = 0$ for the due dates $d_j + k$ (the printed text writes "Thus $L_{\max}$ reduces to $\sum T_j$ and $\sum U_j$"). Own: the application to the base problem. If all orders have the common due date $D$ (all known at time $0$, no workers, calendar or carriers, $\mathcal{K}^r$ contains all orders), then $\sum_k T_k = 0$ iff $C_{\max} \le D$, so deciding whether the optimum of the first level is $0$ is the decision problem above; later levels do not matter. Own: the strong sense carries over because the source instances have unit processing times, so $D$ is at most the number of operations and all numbers stay polynomially bounded. With a calendar the first term counts missed cutoffs ([06](06_due-dates.md) (O1')), and this argument does not cover that case. This is a worst-case statement; up to which instance size CP-SAT proves optimality in practice has to be determined experimentally (for CP models on the Brandimarte instances see Naderi & Roshanaei, 2022, p. 20).

Order-internal precedence with reconvergence at QM, loads, workers and dynamic events are added as separate components on top of this base model.

## 2. Sets, parameters, variables

All symbols are defined in [notation.md](notation.md), including correspondence tables to the notation of the sources. Introduced here:

- Sets: $\mathcal{K}$, $\mathcal{O}$, $\mathcal{O}_k$, $k(o)$, $M$, $M_o$, $P$
- Parameters: $p_{o,m}$, $r_k$
- Variables: $x_{o,m}$, $S_o$, $C_o$, $C_{\max}$

## 3. Constraints

Equation numbers refer to the MILP of Dauzère-Pérès et al. (2024, (1)–(8), p. 410) [DP], the MIP (9)–(17) and CP model (18)–(22) of Kasapidis et al. (2021, pp. 4048–4049) [K], and the MILP (1)–(9) and CP model (33)–(40) of Lunardi et al. (2020, pp. 5, 8) [L].

(C1) Assignment: every operation is processed on exactly one of its eligible machines. [DP] (2), [K] (10); CP form: [K] (19) `Alternative`.
$$\sum_{m \in M_o} x_{o,m} = 1 \qquad \forall o \in \mathcal{O} \setminus \mathcal{O}^{\emptyset}$$
With workers ([04](04_workers.md)), operations without machine $\mathcal{O}^{\emptyset}$ are exempt from C1 and C2; C1' replaces both (fixed duration $p_o$; the checker keeps the label C2 for the duration check). The base model has $\mathcal{O}^{\emptyset} = \emptyset$.

(C2) Non-preemption: an operation runs without interruption for the processing time of its assigned machine. [DP] use only start times and write $t_i + \sum_k p_{ki}\,\alpha_{ik}$ inside (3) and (6); [K] use only completion times $C_i$. Using both $S_o$ and $C_o$ linked by C2 is equivalent; in CP models it is implicit in the interval variable (size $= p_{o,m}$, [K] p. 4049; [L] (40)).
$$C_o = S_o + \sum_{m \in M_o} p_{o,m}\, x_{o,m} \qquad \forall o \in \mathcal{O} \setminus \mathcal{O}^{\emptyset}$$

(C3) Precedence within an order: an operation $o'$ starts at the earliest when its predecessor $o$ has finished. [K] (11) for all job predecessors $j \in PJ_i$ of a DAG; CP form [K] (20), [L] (34) `EndBeforeStart`. [DP] (3) is the special case of a linear route.
$$S_{o'} \ge C_o \qquad \forall (o, o') \in P$$

(C4) Release: no operation of an order starts before the order's release time. [L] (8) and, in CP form, (37) state $S_i \ge r_i$ with a release time $r_i$ per operation; ours is the special case $r_i = r_{k(i)}$ for all operations of an order. Only operations without predecessors are actually restricted, since C3 propagates the bound along $P$.
$$S_o \ge r_{k(o)} \qquad \forall o \in \mathcal{O}$$

(C5) Machine capacity: two operations assigned to the same machine do not overlap. [DP] (4)–(5) and [K] (12)–(13) linearize this disjunction with sequencing binaries and a big-M constant; CP form [K] (21), [L] (36) `NoOverlap` per machine. Here it is stated as the logical disjunction (solver independent); the CP model uses `add_no_overlap` over the optional intervals of each machine (§5), which is equivalent for fixed assignments.
$$x_{o,m} = x_{o',m} = 1 \;\Rightarrow\; C_o \le S_{o'} \;\lor\; C_{o'} \le S_o \qquad \forall o \ne o' \in \mathcal{O},\; m \in M_o \cap M_{o'}$$

## 4. Objective function

The constraints C1–C5 do not depend on the objective. The objective is a **parameter** of the model: solver, GA and dispatching-rule evaluation take it as an input, so further objectives can be added without changing C1–C5.

**Makespan** is used only for validation against the Brandimarte benchmarks, where it is the standard criterion ([DP] (1), (6); [K] (9), (15) and CP (18), (22); [L] (33); Dauzère-Pérès et al., 2024, p. 410, call it the most classical FJSP criterion). It is not the objective of the thesis.
$$\min C_{\max} \quad \text{s.t.} \quad C_{\max} \ge C_o \qquad \forall o \in \mathcal{O}$$

**Objectives beyond the makespan:** implemented since the due-date component ([06](06_due-dates.md) §4): total tardiness (O1) and the number of tardy orders (O2) with the due date $d_k$ per order (`Order.due_date`, schema 0.8), combined lexicographically (O3) or by a weighted sum; further objectives of the worker calendar and of the rescheduling experiments are (O4)–(O7) in [04](04_workers.md), (O8) in [05](05_rescheduling-frozen-part.md) and (O9)–(O11) in [06](06_due-dates.md). CP-SAT side: [12](12_cp-sat.md) §4. The Fidentis experiments (main experiments, `scripts/make_main_experiments.py`) use (O11) buffer first for every CP-SAT and GA policy (user 2026-12-08, after the short test of protocol (174)); see [06](06_due-dates.md) (O11).

## 5. Implementation in code

| Formal | Code (state 2026-12-08) |
|---|---|
| $\mathcal{K}$, $\mathcal{O}_k$, $r_k$ | `simulation.model.instance.Order` (`id`, `operations`, `release`) |
| $\mathcal{O}$, $o$ | global index `0..n_ops-1` in `simulation.model.compiled.CompiledInstance`; `op_keys[o] = (order_id, op_id)`, `op_index` inverse. Operations are indexed in file order: first the operations of every order (contiguous per order), then the operations of carriers and runs ([03](03_carriers.md)); with carriers, $\mathcal{O}_k$ is therefore no index range (carrier-scope operations of the route are replaced by carrier and run operations that serve several orders). |
| $M$, $m$ | `Instance.machines`; `CompiledInstance.machine_ids` / `machine_index` |
| $M_o$, $p_{o,m}$ | `Operation.options: dict[machine_id, duration] | None` (`None` for operations without machine, which carry `duration` ([04](04_workers.md)), and for carrier operations ([03](03_carriers.md))); compiled: `options[o] = ((m, p_{o,m}), ...)` |
| $P$ | `Operation.predecessors` (local operation IDs of the same order); compiled: `predecessors[o]`, `successors[o]` |
| $r_{k(o)}$ | `CompiledInstance.release[o]` (copied from the order to each order operation; for carrier and run operations the latest release of the orders they serve, i.e. $r_{k(o)} := \max_{k \in k(o)} r_k$ once $k(o)$ is a set, [03](03_carriers.md)) |
| $x_{o,m}$, $S_o$, $C_o$ | `simulation.model.schedule.Assignment(order_id, op_id, machine, start, end)`: $x_{o,m} = 1$ for `machine`, $S_o$ = `start`, $C_o$ = `end` |

Guaranteed by the instance validation (`Instance.check_references`, field constraints): $M_o \ne \emptyset$ for $o \notin \mathcal{O}^{\emptyset}$ (operations without machine, [04](04_workers.md), have $M_o = \emptyset$ and a `duration`); $M_o \subseteq M$; $p_{o,m} > 0$; $r_k \ge 0$; $P$ only within one order, no duplicate pairs; $(\mathcal{O}_k, P)$ acyclic (otherwise C3 would be infeasible). `CompiledInstance.topo_order` is one topological order of $(\mathcal{O}, P)$. Integer data (times and durations) is assumed as in Lunardi et al. (2021, §4, p. 423), who note that rational data can be made integer by a change of units.

`Schedule` only checks $S_o \ge 0$ and $C_o > S_o$ (structure, not feasibility).

**Feasibility checker** `simulation.check.feasibility.check_schedule(ci, assignments, snapshot=None, breaks=())` checks C0–C15 against a `CompiledInstance` and returns every violation, labelled with the constraint number used here (C1–C5 are defined in this file; C6, C7 in [05](05_rescheduling-frozen-part.md), C8–C10 in [03](03_carriers.md), C11–C14 in [04](04_workers.md), C15 in [08](08_serial-batches.md)):

| Label | Check |
|---|---|
| C0 | the assignment references an operation that is not in the instance (no counterpart in the model; input error) |
| C1 | every $o \in \mathcal{O}$ assigned exactly once (missing or duplicate assignment means $\sum_m x_{o,m} \ne 1$); machine $\in M_o$ (an unknown machine is never in $M_o$) |
| C2 | $C_o - S_o = p_{o,m}$ for the assigned machine (only checked if C1 holds for the machine) |
| C3 | $S_{o'} \ge C_o$ for every $(o, o') \in P$ with both assigned |
| C4 | $S_o \ge r_{k(o)}$ |
| C6, C7 | only with a snapshot (revised plan, [05](05_rescheduling-frozen-part.md)): operations not started are not planned before $t$ (C6); frozen operations appear unchanged (C7); C2 is not checked for frozen operations |
| C5 | per machine, every pair of overlapping half-open intervals $[S_o, C_o)$; intervals that only touch ($C_o = S_{o'}$) do not overlap. Before the sweep, `machine_overlaps` merges the operations of a run (C9, [03](03_carriers.md)), of a p-batch (C10) and of an s-batch (C15, [08](08_serial-batches.md)) into one interval each |
| C8–C15 | carriers and runs (C8–C10, [03](03_carriers.md)), workers (C11–C14, [04](04_workers.md)), s-batches (C15, [08](08_serial-batches.md)) |

The checker is objective-agnostic (no makespan) and independent of CP-SAT, as required in `CLAUDE.md`. Dispatching rules: [11](11_dispatching-rules.md). CP-SAT: [12](12_cp-sat.md). The DES: [13](13_des.md); it validates every plan with this checker.

CP-SAT mapping (implemented in `simulation.planners.cpsat`, details in [12](12_cp-sat.md)). The CP models in the sources ([K] (18)–(22), [L] (33)–(40), Naderi & Roshanaei (2022) (8)–(12)) are written for IBM CP Optimizer. The transfer to OR-Tools CP-SAT is **own**:

| Source (CP Optimizer) | CP-SAT |
|---|---|
| optional interval $a_{o,m}$ of size $p_{o,m}$ ([L] (40), [K] $\phi_{i,k}$) | `new_optional_fixed_size_interval_var` on the shared start variable $S_o$ with presence literal $x_{o,m}$ |
| `Alternative`$(o, \{a_{o,m}\})$ (C1, [K] (19), [L] (35)) | `add_exactly_one`$(x_{o,m})$; all $a_{o,m}$ start at $S_o$, and $C_o = S_o + \sum_m p_{o,m} x_{o,m}$ (C2), so no `only_enforce_if` linking is needed |
| `EndBeforeStart` (C3, [K] (20), [L] (34)) | linear `add(start[o'] >= end[o])` |
| `startOf` $\ge r$ (C4, [L] (37)) | lower bound of the start variable |
| `NoOverlap` per machine (C5, [K] (21), [L] (36)) | `add_no_overlap` over the optional intervals of machine $m$ |
| $\max$ `EndOf` (objective, [K] (22), [L] (33)) | objective builder of `simulation.objectives` (makespan: `add_max_equality`), then `minimize` |

## 6. Assumptions and open points

- Time is integer in `time_unit` (default minutes). Brandimarte instances carry no unit; the loader assumes `"min"`.
- No setup times, no transport times, no time lags, no machine unavailability in this component. Dauzère-Pérès et al. (2024, §5) survey these as additional constraints; Lunardi et al. (2020) model unavailability, setup times and partial overlap for the printing shop.
- Release times are defined per order, not per operation (special case of Lunardi et al., 2020).
- Some Brandimarte instances contain machines with $\{o : m \in M_o\} = \emptyset$ (mk08: 1, mk10: 4). They are part of $M$ but can never be busy. This does not affect the bottleneck load (M9, a maximum over machines, [23](23_metrics.md)); a machine utilization is not computed.
- **Order structure in practice (covered since by the `split_join` route template and the route scopes of [21](21_instance-generator.md) and [03](03_carriers.md)):** a typical order splits into several paths: one for the secondary part and several identical paths for the primary parts (the same route repeated once per part), reconverging at QM. Other orders have simpler routes. As long as all paths are processed and the number of parts is known per order, this is a DAG per order and fits the present model ($\beta = bom$); the identical paths are copies of one subgraph. Lunardi et al. (2020, Fig. 1, p. 2) show structurally similar job DAGs (a cutting operation splitting into independent sequences; cover and pages assembled by binding).
- **Objective interface (implemented):** every objective has two implementations, an evaluator on a finished schedule (GA, rules, DES, reporting) and an expression builder for CP-SAT: `simulation.objectives.Objective(name, evaluate, cpsat, spread, levels, with_snapshot)`. The test `test_cpsat_value_agrees_with_evaluation_also_when_not_optimal` (`tests/test_objectives.py`) checks that both agree on CP-SAT solutions. Several objectives are combined by `lexicographic` or `weighted` (a single value, no tuple; [06](06_due-dates.md) (O3), [12](12_cp-sat.md) §4); a Pareto front (ε-constraint, Dauzère-Pérès et al., 2024, p. 416) is not implemented. Non-regular objectives would invalidate decoders that build semi-active/active schedules (same, p. 415).
- **Carriers and runs extend this component** ([03_carriers.md](03_carriers.md), 2026-11-02): carrier and run operations serve several orders, so $k(o)$ becomes a set and the compiled precedence $P^*$ crosses orders, but only through carrier and run operations. C3 applies unchanged to the compiled graph; C1 and C2 are replaced by C1' for $\mathcal{O}^{\emptyset}$ ([04](04_workers.md)) and C2 by C15 for s-batch members ([08](08_serial-batches.md)); C2 is not checked for frozen operations (C6, C7); C4 holds with $r$ the latest release of the served orders ([03](03_carriers.md)); C5 is modified by C9 (a run blocks its machine as one interval), C10 (p-batches) and C15 (s-batches) (merged intervals); C8–C10 are added for runs and p-batches, further constraints are C11–C14 ([04](04_workers.md)) and C15 ([08](08_serial-batches.md)).
- **Decided (user 2026-12-08):** the Fidentis experiments use (O11) buffer first ([06](06_due-dates.md) §4), with the level order given there; the rule plans without an objective.

## 7. Sources

- Problem definition and assumptions of the classical FJSP; constraints C1, C3 (linear case), C5 and the objective as MILP: Dauzère-Pérès et al. (2024), §2.1, p. 410. Non-linear routes: same, §6.1, p. 421.
- FJSP with arbitrary precedence graphs, MIP and CP models matching C1–C3, C5 and the objective: Kasapidis et al. (2021), §2.2–2.3, pp. 4048–4049.
- Release times per operation, C4 as MILP (8) and CP (37); DAG precedence: Lunardi et al. (2020), §2–3, pp. 5, 8.
- CP model for the classical FJSP: Naderi & Roshanaei (2022), §2.2, p. 5. They report that their CP model outperforms the MIP model in optimality gaps and number of optima found on existing benchmarks (p. 20).
- Integer data assumption, random-key representation for GA/DE with DAG precedence (relevant later for the GA): Lunardi et al. (2021), §4.
- Complexity: Lenstra & Rinnooy Kan (1979), Sec. 3.6, pp. 134–135 (three-machine job shop with unit processing times, NP-complete by a reduction from 3-PARTITION); Brucker (2007), Table 6.8, p. 240 (strong sense; legend on p. 105, both pages checked by the user 2026-12-18); tardiness: Brucker (2007), Sec. 3.3, p. 48 ($C_{\max} \propto L_{\max} \propto \sum T_j$); own: the application to the base problem and the strong-sense step. Earlier version: Garey et al. (1976), Theorem 3, p. 128, dropped because its instance needs tasks of length zero.
- Batching variants in the disjunctive graph: Dauzère-Pérès et al. (2024), §5.3, p. 418. Ganging operations: Lunardi et al. (2020), p. 1.
- Name "FJSP", instance format and benchmark instances: Brandimarte (1993).
- Own: the CP-SAT transfer table in §5; per-order release as a special case of [L].

Full references in [references.md](references.md).

## 8. Change log

| Date | Commit | Change |
|---|---|---|
| 2026-10-19 | `1217f7e` | Initial documentation of the base model, as implemented in the instance format, Brandimarte loader and `compile_instance`. |
| 2026-10-19 | `1217f7e` (code unchanged) | Constraints referenced to the MILP in Dauzère-Pérès et al. (2024); C4 marked as own; DAG precedence identified as non-linear routes ($\beta = bom$). |
| 2026-10-19 | `1217f7e` (code unchanged) | Referenced Kasapidis et al. (2021), Lunardi et al. (2020, 2021), Naderi & Roshanaei (2022). Problem identified as FJSP with arbitrary precedence graphs; C4 now referenced to Lunardi et al. (2020) instead of own; CP-SAT mapping table added; order path structure noted as open point. |
| 2026-10-19 | `1217f7e` (code unchanged) | Complexity statement (Garey et al., 1976); objective declared a parameter, makespan only for benchmarks, two thesis objectives open; loads noted as breaking $k(o)$ and order-local $P$, options (a)/(b) listed. |
| 2026-10-19 | e8617db | Feasibility checker for C1–C5 implemented (`simulation.check.feasibility`); label table in §5; objective-interface notes in §6; loads moved to draft `03_carriers.md`. |
| 2026-10-20 | 75065e4 | CP-SAT mapping implemented (shared start variable instead of `only_enforce_if` linking); links to 11 and 12. |
| 2026-10-29 | 17d05a8–28ac70f | Checker extended by C6 and C7 for revised plans (math/05). |
| 2026-11-05 | e5348b0–78e228d | C1 note: operations without machine (C1' in [04](04_workers.md)); checker skips them in the machine sweep. |
| 2026-12-08 | f490ffe | Consistency pass (review/math-2026-12-07): objective paragraph, DES note, objective interface and open points brought to the current state (due dates, schema 0.8, `Objective`, `lexicographic`/`weighted`); code table (operation indices with carriers, `options` may be `None`, `release` of carrier operations); checker signature and label table C0–C15; $M_o \ne \emptyset$ only outside $\mathcal{O}^{\emptyset}$; typos; "JPC" replaced. |
| 2026-12-08 | f490ffe | (O11) buffer first fixed as the objective of the Fidentis experiments (user 2026-12-08); stale "objective open" passages replaced (protocol (176)). |
| 2026-12-09 | 54cb77e | Complexity (decision version, zero-length tasks, makespan only, (O11) argument), C5 wording, C1/C2 restricted to $\mathcal{O} \setminus \mathcal{O}^{\emptyset}$, carriers paragraph (todo-thesis-review, 4.2.1) |
| 2026-12-15 | (this commit) (code unchanged) | Complexity source aligned with the thesis (4.2.1): Lenstra & Rinnooy Kan (1979) and Brucker (2007) instead of Garey et al. (1976), whose reduction needs zero-length tasks (protocol 204). |
| 2026-12-15 | (this commit) (doc only) | C5 quantifier as $\forall o \ne o' \in \mathcal{O},\ m \in M_o \cap M_{o'}$ (separate $\forall m \in M$ dropped), as in the thesis; thesis equation review, protocol 210. |
| 2026-12-17 | (this commit) (doc only) | Complexity: tardiness hardness attributed to Brucker (2007, p. 48), own part reduced to the application and the strong-sense step, scope minute tardiness without a calendar (todo-thesis-review, own-claim review). |
