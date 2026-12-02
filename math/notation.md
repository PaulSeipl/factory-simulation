# Notation

Central list of all symbols. New symbols are added **here first**; a symbol is never assigned twice.
Introduced in: [01](01_basic-fjsp.md) = `01_basic-fjsp.md`.

**Rule (user and own, 2026-11-09):** one base letter means one quantity. Subscripts only name the index ($o$, $m$,
$k$, $z$, $\nu$, …) or a subset ($W_o \subseteq W$); accents mark variants of the *same* quantity (planned $\bar S$,
realized $\hat S$, expected $\tilde C$, lower bound $\underline{p}$). Different quantities get different letters,
never only a different subscript. Upright multi-letter names ($\mathrm{br}$, $\mathrm{ot}$, $\operatorname{day}$)
are one symbol each. Letters follow the literature where it has a common symbol (correspondence tables below);
before writing a new formula, check this file for the letter with any sub- or superscript. Same pattern in the
sources read: one quantity on two resources as $F_s$, $F_k$ (Wang et al., 2025), set and subset as $W$, $W_k$
(Berti et al., 2021).

## Sets and indices

| Symbol | Meaning | Code | Introduced |
|---|---|---|---|
| $\mathcal{K}$, $k$ | set of orders, order index | `Instance.orders`, `CompiledInstance.order_ids` | [01](01_basic-fjsp.md) |
| $\mathcal{K}(t)$ | orders known at $t$: $A_k \le t$ (visible sub-instance) | `visible_instance` | [07](07_order-arrivals.md) |
| $O$, $o$ | set of all operations, operation index (global) | `CompiledInstance.op_keys` / `op_index` | [01](01_basic-fjsp.md) |
| $O_k \subseteq O$ | operations of order $k$ | `Order.operations` | [01](01_basic-fjsp.md) |
| $k(o)$ | order(s) that operation $o$ serves: one for order operations, all orders on the carrier(s) for carrier and run operations ([03](03_carriers.md)) | `CompiledInstance.op_orders` | [01](01_basic-fjsp.md) |
| $M$, $m$ | set of machines, machine index | `Instance.machines`, `CompiledInstance.machine_ids` | [01](01_basic-fjsp.md) |
| $M_o \subseteq M$ | eligible machines of operation $o$, $M_o \neq \emptyset$ | keys of `Operation.options` | [01](01_basic-fjsp.md) |
| $O^{\emptyset} \subseteq O$ | operations without a machine (manual steps, rest); $M_o = \emptyset$, fixed duration $p_o$ | `Operation.duration` | [04](04_workers.md) |
| $W$, $z$ | set of workers, worker index (as Berti et al., 2021; not $w$: the job weight $w_j$ of the literature) | `Instance.workers` | [04](04_workers.md) |
| $\mathcal{A}_o$, $\eta$ | worker shares of operation $o$ (whole, prefix, suffix), share index ($\sigma$ is taken by the scenarios) | `Operation.worker`, `CarrierStep.worker`, `setup_attended`, `removal_attended` | [04](04_workers.md) |
| $W_o \subseteq W$ | workers qualified for operation $o$, the same for all its shares (default all; Berti et al. index by machine, $W_k$) | `WorkerShare.qualified` | [04](04_workers.md) |
| $P \subseteq O \times O$ | precedence pairs $(o, o')$: $o$ must finish before $o'$ starts; only $k(o) = k(o')$ | `Operation.predecessors` | [01](01_basic-fjsp.md) |
| $\Pi_k$ | parts of order $k$, each with a type | `Order.parts` | [03](03_carriers.md) |
| $\mathcal{B}$, $b$ | carriers (build plates with their parts) | `Instance.carriers` | [03](03_carriers.md) |
| $\Pi(b)$, $\mathcal{K}_b$, $\mathcal{B}_k$ | parts on carrier $b$; orders with parts on $b$; carriers holding parts of order $k$ | `Carrier.parts` | [03](03_carriers.md) |
| $\tau(b)$, $\tau(o)$, $\mathcal{B}_k^\tau$ | kind of carrier $b$ (type of its parts, e.g. blank: primary); part type carrier operation $o$ carries; carriers of kind $\tau$ holding parts of order $k$ | `carrier_kinds`, `Operation.carries` | [03](03_carriers.md) |
| $\operatorname{sc}(o)$ | scope of a route operation: order, a part type, or carrier | `Operation.scope` | [03](03_carriers.md) |
| $\mathcal{R}$, $G_R$ | runs (machine runs over several carriers); operations of run $R$ in sequence (setup, main, removal) | `Instance.runs`, `CompiledInstance.machine_groups` | [03](03_carriers.md) |
| $p_\pi$, $p_R$, $p^0$, $\lambda$, $p^{\mathrm{su}}_s$, $\Pi(R)$ | time of part $\pi$ alone in a run step; duration of the main operation of run $R$; fixed part and share of the run-duration estimator; base of step $s$ once per run (or s-batch), added after the clamp (a setup inside the main operation; not $s$ alone: the step index); parts of all carriers of $R$ | `Part.times`, `RunEstimator` | [03](03_carriers.md) |
| $n_k$, $Q$, $Q_R$ | size of the carried part of order $k$ (number of counted parts, dental: telescopes); capacity $Q$ of a carrier in size units and $Q_R$ of a run in carriers (one quantity on two containers, user 2026-11-09); maximum carriers per run (generator) | `CarrierGeneratorParams` | [21](21_instance-generator.md) |
| $n^{\mathrm{med}}$, $\xi$, $Q^{\mathrm{run}}$ | median and log standard deviation of a log-normal size $n_k$ (not $\sigma$: the scenarios); size units per run (telescopes per print; $Q$ per carrier, $Q_R$ carriers per run) | `count_lognormal`, `run_capacity` | [21](21_instance-generator.md) |
| $\rho_s$ | run mode of carrier step $s$: none, given (nesting), per carrier | `CarrierStep.runs` | [03](03_carriers.md) |
| $c_s$ | batch capacity of step $s$: carriers per machine run decided by the planner (p-batch), or members per s-batch (a carrier counts 1; none: no limit) | `CarrierStep.batch_capacity`, `SBatchStep.capacity` | [03](03_carriers.md), [08](08_serial-batches.md) |
| $O_j$, $C^{\mathrm{slot}}_j$ | members of batch (slot) $j$, a subset of $O$; end of slot $j$ (an s-batch: $S^{\mathrm{slot}}_j + p^{\mathrm{su}}_s + \sum_{o \in O_j} (p_{o,m} - p^{\mathrm{su}}_s)$, C15) | `Assignment.batch` | [08](08_serial-batches.md) |
| $n_o$ | units of operation $o$ against an s-batch capacity $c_s$: the order's parts of its type for a part operation, 1 for an order or carrier operation; the same quantity as $n_k$ (number of parts), indexed by the operation; equals the factor of the per-unit time in the generator | `instance.units` | [08](08_serial-batches.md) |
| $s(o)$ | process step of operation $o$ (setup and removal of a run: the run's step); a batch holds one step only (C10) | `Operation.step`, `CompiledInstance.step` | [03](03_carriers.md) |
| $u_j$, $S^{\mathrm{slot}}_j$, $g_{j,m}$, $y_{o,j}$ | CP-SAT batch slot $j$: used, start, machine choice; operation $o$ in slot $j$ | [03](03_carriers.md) |
| $\operatorname{ex}_b(o)$ | operations executing carrier operation $o$ for carrier $b$ (its own operation or the run's), with $\operatorname{first}$, $\operatorname{last}$ | `operation_graph` | [03](03_carriers.md) |
| $P^*$ | precedence pairs of the compiled graph, crossing orders only through carrier and run operations | `CompiledInstance.predecessors` | [03](03_carriers.md) |

Note: $\mathcal{K}$ instead of the common $J$ ("jobs"), because "Job" denotes a machine run in the MES (see terminology in `CLAUDE.md`).

## Parameters

| Symbol | Domain | Meaning | Code | Introduced |
|---|---|---|---|---|
| $p_{o,m}$ | $\mathbb{Z}_{>0}$ | processing time of $o$ on $m \in M_o$, in `time_unit` | values of `Operation.options` | [01](01_basic-fjsp.md) |
| $p_o$ | $\mathbb{Z}_{>0}$ | duration of an operation without machine, $o \in O^{\emptyset}$ | `Operation.duration` | [04](04_workers.md) |
| $a^{\mathrm{pre}}_o$, $a^{\mathrm{suf}}_o$ | $\mathbb{Z}_{\ge 0}$, $a^{\mathrm{pre}}_o + a^{\mathrm{suf}}_o \le \min_m p_{o,m}$ | attended prefix and suffix of $o$ (0: none; not $r_o$, which would clash with releases); a whole share occupies the worker for all of $o$ | `WorkerShare.prefix`, `suffix`, `whole` | [04](04_workers.md) |
| $p^{\mathrm{rest}}_o$ | $\mathbb{Z}_{>0}$, $< p_o$ | unattended rest at the end of an operation without machine; its worker share is the prefix $a^{\mathrm{pre}}_o = p_o - p^{\mathrm{rest}}_o$ (a duration, family $p$; not $r$: releases) | `WorkerShare.rest` | [04](04_workers.md) |
| $d_k$ | $\mathbb{Z}_{\ge 0}$, $d_k \ge r_k$ | due date of order $k$ (soft, optional) | `Order.due_date` | [06](06_due-dates.md) |
| $r_k$ | $\mathbb{Z}_{\ge 0}$ | release time of order $k$ | `Order.release`, `CompiledInstance.release` (per operation) | [01](01_basic-fjsp.md) |
| $A_k$ | $\mathbb{Z}_{\ge 0}$, $A_k \le r_k$ | arrival of order $k$ (its nesting batch is done; the planning tool knows $k$ from then on) | `Order.arrival` | [07](07_order-arrivals.md) |
| $A^{\mathrm{acc}}_k$ | $\mathbb{Z}_{\ge 0}$, $A^{\mathrm{acc}}_k \le A_k$ | acceptance of order $k$ (released for design; start of the due-date clock) | `Order.accepted` | [07](07_order-arrivals.md) |
| $\mu(w)$ | $\mathbb{R}_{\ge 0}$ | mean number of orders accepted on weekday $w$ (sampler; not $\lambda$: the estimator share) | `ArrivalParams.rates` | [07](07_order-arrivals.md) |
| $H^{\mathrm{arr}}$ | $\mathbb{Z}_{>0}$ | arrival window: acceptances in $[0, H^{\mathrm{arr}})$ | `ArrivalParams.window_days` | [07](07_order-arrivals.md) |
| $\Gamma^{\mathrm{nest}}$ | set of times | nesting times: given working weekdays at a fixed minute | `nesting_days`, `nesting_minute` | [07](07_order-arrivals.md) |
| $n^{\mathrm{due}}$ | $\mathbb{Z}_{>0}$ | due-date offset: the $n^{\mathrm{due}}$-th cutoff after the acceptance | `due_working_days` | [07](07_order-arrivals.md) |
| $n^{\mathrm{var}}$, $\bar N$, $\bar n$ | $\mathbb{Z}_{>0}$ | day variants: number of days, exact mean orders a day, exact mean size (telescopes) an order (not $D$: the delays and deviations; not $\mu$: the rate of the sampler) | `day_variants(n_days, orders, size)` | [07](07_order-arrivals.md) §3b |
| $n^{\mathrm{bl}}$ | $\mathbb{Z}_{>0}$, $\le n^{\mathrm{due}}$ | backlog due dates: a cutoff drawn uniformly among the $n^{\mathrm{bl}}$-th to $n^{\mathrm{due}}$-th after 0; default 3 | `backlog_earliest_cutoff` | [07](07_order-arrivals.md) |
| $\mathrm{cap}_{m,\nu}$, $\mathrm{rem}_{m,\nu}(t)$, $\mathrm{res}_{m,\nu}$ | minutes | capacity of resource $m$ on day $\nu$; what the current plan at $t$ leaves of it; reserve for orders expected but not bound (external input). Upright, one name each (not $C$: completion; not $Q$: carrier capacity; not $\operatorname{free}$: an earliest time) | none (scope note) | [33](33_order-release-interface.md) |
| $Q^{\mathrm{nest}}_w$, $n^{\mathrm{def}}$, $\mathcal{P}(t)$ | default orders; size units; set | release quota: default orders nesting binds per batch on weekday $w$ (budget $Q^{\mathrm{nest}}_w n^{\mathrm{def}}$ size units; family $Q$: a capacity, like $Q$, $Q^{\mathrm{run}}$); size of a default order (4 telescopes, a variant of $n_k$ like $n^{\mathrm{med}}$); pool at $t$: accepted, not yet bound orders | `ArrivalParams.quota`, `quota_size`; `release.release` | [33](33_order-release-interface.md) |
| $\overline{\mathrm{cap}}_m$, $\mathrm{wip}_m(t)$, $n^{\mathrm{win}}$, $\tilde\mu(w)$, $\hat\psi$ | minutes; minutes; days; orders; minutes | average daily capacity of resource $m$ over a month (a variant of $\mathrm{cap}_{m,\nu}$); its minutes still to process of the bound orders at $t$ (upright like $\mathrm{wr}_k$; not $V_m$: the load booked during schedule generation); window of the workload norm in working days; forecast orders on weekday $w$ (expected, hence the tilde; not $\mu$, the true rate of the sampler); mill minutes of a default order (an estimate of $\psi$) | `ReleaseNorm.capacity_per_day`, `Nesting.budget` (wip from the plan and the snapshot), `window_days`, `forecast`, `default_load` | [33](33_order-release-interface.md) |
| $M^{\mathrm{gate}}$, $M^{\mathrm{prt}}$, $\mathrm{win}_\gamma = [\mathrm{ws}_\gamma, \mathrm{we}_\gamma)$, $p^{\mathrm{prt}}$, $O^{\mathrm{ph}}_{>\gamma}$ | sets of machines; interval; minutes; set | the gated machines (mills) and the printers of the release rule; window of the capacity signal (N7) at the nesting time $\gamma$, from the day's shift start to the shift start $n^{\mathrm{win}}$ working days later (upright: not $W$, the workers; not $w$, the weekday); print run of one default order; operations of the phantoms of nesting times after $\gamma$ in the last plan | `ReleaseNorm.machines`, `printers`, `Nesting._signal`, `print_run`, `Nesting.phantom_planner` | [33](33_order-release-interface.md) |
| $\mathcal{K}^{\mathrm{ph}}$, $n^{\mathrm{ph}}$, $\tilde n_w$, $t^{\mathrm{cut}}$, $n^{\mathrm{cut}}$, $S^{\mathrm{al}}_o$, $C^{\mathrm{al}}_k$, $C^{\mathrm{kept}}_k$, $p^{\mathrm{tail}}_k$, $d^{\mathrm{ph}}_k$ | set; nesting times; size units; minute; working days; minutes | phantom (forecast) orders of a rescheduling; nesting times with phantoms; forecast order sizes on weekday $w$ (not $\tilde\mu$: a count); truncation window end and its offset (not $n^{\mathrm{win}}$: the norm's window); start and end in the plan the cut is read from (the phantom day alone, or the loaded rule plan); latest end of its kept operations; the rest, a lower bound (a duration, family $p$); the phantom's due date (a cutoff) | `phantom_planner(days, window, forecast)`, `PhantomDay` | [33](33_order-release-interface.md) |
| $N^{\mathrm{nest}}_\nu$, $N^{*}$ | $\mathbb{R}_{\ge 0}$ | orders bound by nesting on day $\nu$ (a count, family $N$) and its balance point (toy model) | none | [33](33_order-release-interface.md) |
| $\psi^{\mathrm{I}}$, $\psi^{\mathrm{II}}$ | minutes | mill time of one order on day 1 (primary parts) and day 2 (secondary parts, QM, rework) of its cycle (toy model; not $p$: a processing time of one operation) | none | [33](33_order-release-interface.md) |

## Calendar

Times of day $h^{\cdot}$ are minutes after midnight; $t$ is the model time in minutes. Only for instances with a
calendar ([04](04_workers.md)).

| Symbol | Domain | Meaning | Code | Introduced |
|---|---|---|---|---|
| $\omega$ | $[0, 7 \cdot 1440)$ | minute of the week (Monday 00:00 = 0) at $t = 0$; default 480 (Monday 08:00) | `Calendar.origin` | [04](04_workers.md) |
| $\nu$ | $\mathbb{Z}_{\ge 0}$ | day index (not $d$: the due date $d_k$); $\operatorname{start}(\nu)$ is the time of 00:00 on day $\nu$ | `calendar.day_start` | [04](04_workers.md) |
| $\operatorname{day}(t)$, $\operatorname{mod}(t)$ | | day index $\lfloor (\omega + t) / 1440 \rfloor$ (day 0 = Monday of the first week; weekday $\operatorname{day}(t) \bmod 7$) and minute of the day $(\omega + t) \bmod 1440$ | `calendar.day_index`, `minute_of_day` | [04](04_workers.md) |
| $\mathcal{D}^{\mathrm{w}}$ | $\subseteq \{0, \dots, 6\}$ | working weekdays; default Monday–Friday | `Calendar.working_days` | [04](04_workers.md) |
| $h^{\mathrm{S}}$, $h^{\mathrm{E}}$ | minutes of the day | shift start and regular shift end; default 08:00, 17:30 | `Calendar.shift_start`, `shift_end` | [04](04_workers.md) |
| $\overline{\mathrm{ot}}$ | $\mathbb{Z}_{\ge 0}$ | maximum overtime per worker and day; default 120 (not $\bar O$: $O$ are the operations) | `Calendar.max_overtime` | [04](04_workers.md) |
| $h^{\mathrm{B}-}$, $h^{\mathrm{B}+}$, $p^{\mathrm{br}}$ | minutes of the day, $\mathbb{Z}_{>0}$ | window for the start of the lunch break, its length (a duration, hence $p$; not $L$: the lateness $L_k$); default 12:00, 13:00, 60 | `Calendar.break_earliest`, `break_latest`, `break_length` | [04](04_workers.md) |
| $h^{\mathrm{C}}$, $\Gamma$ | minute of the day; set of times | shipping cutoff (courier pickup) and the set of cutoffs $\{t \ge 0 : \operatorname{day}(t) \bmod 7 \in \mathcal{D}^{\mathrm{w}},\ \operatorname{mod}(t) = h^{\mathrm{C}}\}$; default 12:00 | `Calendar.cutoff`, `calendar.cutoffs` | [04](04_workers.md) |

## Decision variables

| Symbol | Domain | Meaning | Introduced |
|---|---|---|---|
| $x_{o,m}$ | $\{0,1\}$ | 1 iff operation $o$ is processed on machine $m \in M_o$ | [01](01_basic-fjsp.md) |
| $S_o$ | $\mathbb{Z}_{\ge 0}$ | start time of $o$ | [01](01_basic-fjsp.md) |
| $C_o$ | $\mathbb{Z}_{\ge 0}$ | completion time of $o$ | [01](01_basic-fjsp.md) |
| $C_{\max}$ | $\mathbb{Z}_{\ge 0}$ | makespan | [01](01_basic-fjsp.md) |
| $v_{\eta,z}$ | $\{0,1\}$ | 1 iff worker $z$ serves share $\eta$ (not $y$: $y_{o,j}$ is the CP-SAT batch slot assignment) | [04](04_workers.md) |
| $I_\eta = [\underline{I}_\eta, \overline{I}_\eta)$ | interval | worker time of share $\eta$ (whole, prefix or suffix of its operation) | [04](04_workers.md) |
| $\mathrm{br}_{z,\nu}$ | $\mathbb{Z}_{\ge 0}$ | break start of worker $z$ on day $\nu$; upright, one name (not $b$: the carrier) | [04](04_workers.md) |
| $\widehat{\mathrm{br}}_{z,\nu}$ | $\mathbb{Z}_{\ge 0}$ | realized break start, started by snapshot time $t$ (part of the snapshot) | [04](04_workers.md) |
| $\mathrm{ot}_{z,\nu}$, $e_{z,\nu}$ | $\mathbb{Z}_{\ge 0}$ | overtime of worker $z$ on day $\nu$; end of its last share that day (planned objective term, [23](23_metrics.md) M7) | [04](04_workers.md) |
| $\underline{\mathrm{ot}}_{z,\nu}$ | $\mathbb{Z}_{\ge 0}$ | lower bound of $\mathrm{ot}_{z,\nu}$ from the frozen part (frozen work of $z$ after $h^{\mathrm{E}}$ on $\nu$); CP-SAT from a snapshot | [12](12_cp-sat.md) |

## Derived quantities (solution methods)

| Symbol | Meaning | Introduced |
|---|---|---|
| $\underline{p}_o$ | $\min_{m \in M_o} p_{o,m}$, shortest processing time of $o$ | [11](11_dispatching-rules.md) |
| $\underline{S}_o$ | ready time of $o$ during schedule generation: earliest possible start, a lower bound of $S_o$ (not $\rho$: the run mode $\rho_s$) | [11](11_dispatching-rules.md) |
| $\phi_m$ | time at which machine $m$ becomes free during schedule generation (not $f$: the objective) | [11](11_dispatching-rules.md) |
| $V_m$, $V_z$ | load of machine $m$ / worker $z$: total processing time, or share length, booked so far (one quantity on two resources, as $F_k$, $F_s$ in Wang et al., 2025; not $W$: the worker set; $V$ in [L] means operations, not ours) | [11](11_dispatching-rules.md) |
| $V^{\mathrm{q}}_m$ | backlog of machine $m$: the queued part of its load, assigned but not yet scheduled | [11](11_dispatching-rules.md) |
| $\mathrm{wr}_k$ | work remaining of order $k$ (MWKR): $\sum \underline{p}_o$ over its unscheduled operations | [11](11_dispatching-rules.md) |
| $\ell_o$ | longest remaining path from $o$ (inclusive) within its order, measured with $\underline{p}$ | [11](11_dispatching-rules.md) |
| $m(o)$ | machine assigned to $o$ by the assignment rule | [11](11_dispatching-rules.md) |
| $\upsilon = (\upsilon^{\mathrm{seq}}, \upsilon^{\mathrm{mach}}, \upsilon^{\mathrm{del}}, \upsilon^{\mathrm{ot}}, \upsilon^{\mathrm{join}})$ | GA chromosome in $[0,1)^{5\lvert O \rvert}$: priority, machine, delay, overtime and join key per operation (not $g$: the slot machine $g_{j,m}$; not $\gamma$: a nesting time in [07](07_order-arrivals.md)) | [14](14_genetic-algorithm.md) |
| $\zeta$ | scheduling iteration of the decoder (not $\ell$: the remaining path $\ell_o$) | [14](14_genetic-algorithm.md) |
| $f^{\mathrm{exp}}$, $\mathcal{S}^{\mathrm{pl}}$, $N^{\mathrm{sc}}$ | expected objective: sample mean of $f$ over the realized schedules of a plan; the planner's own scenarios (seeds disjoint from the evaluation's); their number | [14](14_genetic-algorithm.md) |
| $\varrho$, $\alpha^{\mathrm{buf}}$, $z_\alpha$, $\Phi$ | time-buffer factor (processing times inflated for planning, $\ge 1$; not $f$: the objective); its quantile level (not $q$: the start offsets); standard normal $\alpha$-quantile and distribution function $\Phi$ | [14](14_genetic-algorithm.md) |
| $D_\zeta$ | delay of iteration $\zeta$ in minutes, $\operatorname{round}((D^{\max} + 1)^{\upsilon^{\mathrm{del}}_\zeta} - 1)$ (not $\Delta$: the shifts $\Delta_o$) | [14](14_genetic-algorithm.md) |
| $D^{\max}$ | GA: longest delay in minutes, the delay of key 1 (not $D_S$: the start deviation) | [14](14_genetic-algorithm.md) |
| $\mathrm{ot}^{\mathrm{al}}_o$ | overtime allowance of $o$ in the GA's decoder, $\operatorname{round}(\upsilon^{\mathrm{ot}}_o \overline{\mathrm{ot}})$ (not $\mathrm{ot}_{z,\nu}$: CP-SAT's overtime per worker and day) | [14](14_genetic-algorithm.md) |
| $\alpha^{\mathrm{in}}$ | GA: probability of a key from the elite parent | [14](14_genetic-algorithm.md) |
| $N^{\mathrm{pop}}$, $N^{\mathrm{el}}$, $N^{\mathrm{mut}}$ | GA population size, elite chromosomes, mutants per generation | [14](14_genetic-algorithm.md) |
| $N^{\mathrm{pat}}$ | GA stagnation stop: generations without a better incumbent before the GA stops (`GaParams.patience`) | [14](14_genetic-algorithm.md) §3 |
| $\mathcal{U}$, $\vartheta$ | MCTS search tree; a node (the state after a prefix of decisions) (not $\omega$: the calendar origin) | [15](15_mcts.md) |
| $N^{\mathrm{it}}$, $N^{\mathrm{wid}}$, $N^{\mathrm{vis}}_\vartheta$ | MCTS iterations per decision, children per node, visits of node $\vartheta$ | [15](15_mcts.md) |
| $\bar f_\vartheta$, $f^{\min}$, $f^{\max}$ | mean rollout value through $\vartheta$; best and worst rollout value of the search (variants of the objective $f$) | [15](15_mcts.md) |
| $\beta$ | MCTS exploration weight of the UCB term (not $c$: the batch capacity $c_s$) | [15](15_mcts.md) |
| $\mathcal{C}_\zeta$ | eligible candidates of decision $\zeta$ (RL features, also MCTS's children) | [16](16_rl.md) |
| $\bar p$ | mean shortest processing time $\frac{1}{\lvert O \rvert}\sum_o \underline{p}_o$, time unit of the RL features | [16](16_rl.md) |
| $\mathrm{ft}(c)$ | RL feature vector of candidate $c$ (not $\phi$: machine free time; not $x$: CP-SAT assignment) | [16](16_rl.md) |
| $\mathrm{sc}(c)$, $\Pr(c \mid \mathcal{C}_\zeta)$ | RL score of candidate $c$ and the policy, the softmax of the scores over $\mathcal{C}_\zeta$ (not $\pi$: a plan; not $P$: the precedence pairs) | [16](16_rl.md) |
| $N^{\mathrm{upd}}$, $N^{\mathrm{smp}}$, $\mathrm{adv}_j$ | RL gradient steps, sampled plans per instance, advantage $(\bar f - f_j)/\mathrm{sd}_f$ of plan $j$ with $\mathrm{sd}_f$ the standard deviation of the samples' values (not $A$: the arrival $A_k$; not $s$: a step) | [16](16_rl.md) |

## Correspondence to the sources

The sources use different symbols. Ours are kept because $J$ ("jobs") would clash with the MES term "Job", and $k$ is our order index. [DP] = Dauzère-Pérès et al. (2024, p. 410), [K] = Kasapidis et al. (2021, pp. 4046–4049), [L] = Lunardi et al. (2020, pp. 4–5).

| Ours | [DP] | [K] | [L] | Meaning |
|---|---|---|---|---|
| $\mathcal{K}$, $k$ | $J$, $j$ | $J$, $u$ | (jobs only implicit) | orders / jobs |
| $O$, $o$ | $O$, $i$ | $\Omega$, $i$ | $V$, $i$ | operations |
| $O_k$ | (route of $j$) | $O_u$ (incl. dummy ops) | — | operations of one order |
| $M$, $m$ | $R$, $k$ | $M$, $k$ | $\{1..m\}$, $k$ | machines |
| $M_o$ | $R_i$ | $M_i$ | $F(i)$ | eligible machines |
| $p_{o,m}$ | $p_{ki}$ | $p_{i,k}$ | $p_{ik}$ | processing time |
| $P$ | $pr(i)$, $fr(i)$ (linear) | $A$; $PJ_i$, $SJ_i$ | $A$ | precedence (DAG) within an order/job |
| $r_k$ | $r_j$ (Table 1, $\beta$ field) | — | $r_i$ (per operation) | release time |
| $x_{o,m}$ | $\alpha_{ik}$ | $Y_{i,k}$ | (assignment binaries) | assignment |
| $S_o$ | $t_i$ | — | $s_i$ | start time |
| $C_o$ | (none; $t_i + \sum_k p_{ki}\,\alpha_{ik}$) | $C_i$ | — | completion time |
| (none) | $\beta_{ii'}$, $H$ | $X_{i,j,k}$, $M$ | (sequencing binaries) | sequencing binary and big-M of the MILP; not needed in the CP model |
| $C_{\max}$ | $C_{\max}$ | $C_{\max}$ | $\max_i$ `endOf`$(o_i)$ | makespan |

Extensions (checked in Zotero, 2026-11-09). [Be] = Berti et al. (2021, PDF p. 5), [Wa] = Wang et al. (2025, PDF p.
7), [DP] = Dauzère-Pérès et al. (2024, pp. 412, 422), [FM] = Fowler & Mönch (2022, p. 4), [PK] = Potts & Kovalyov
(2000, p. 230), [Pi] = Pinedo (2022, PDF p. 95), [Li] = Li et al. (2026, PDF p. 11), [Le] = Lee et al. (2020, PDF p.
4), [Liu] = Liu et al. (2024, PDF p. 4); full references in [references.md](references.md).

| Ours | Literature | Meaning | Note |
|---|---|---|---|
| $W$, $z$ | $W$, $z$ [Be]; $W$, $s$ [Wa] | workers, worker index | as [Be] |
| $W_o$ | $W_k$ per machine [Be] | qualified workers | per operation: machine-less operations, qualification by step |
| $V_m$, $V_z$ | $F_k$, $F_s$ total working time [Wa] | load of a machine / worker | not $F$: flow time $\bar F$ |
| $d_k$, $L_k$, $T_k$, $U_k$ | $d_j$, $L_j$, $T_j$, $U_j$ [DP], [FM] | due date, lateness, tardiness, unit penalty | as the literature |
| (none) | $w_j$ [DP], [FM], [Pi] | job weight | not used yet; reason $w$ is not the worker index |
| $\theta_i$ | $\theta_1, \theta_2$ [Pi] | weights of objectives | as [Pi] |
| $\mathrm{DDT}_k$ | $DDT$ [Li] | due-date tightness | per order (theirs per instance) |
| $c_s$ | $b$ [PK], [DP]; $B$ [FM] | batch capacity | own letter: $b$ is our carrier |
| $\mathcal{B}$, $b$ | (none); pallets $l$ [Le], fixtures $F$, $f$ [Liu] | carriers | own concept |
| $r_k$ | $r_j$ release (or ready time) [FM] | release | ready time during generation: $\underline{S}_o$ |

## Simulation (DES)

| Symbol | Meaning | Introduced |
|---|---|---|
| $\bar m(o)$, $\bar S_o$ | machine and start of $o$ in the plan | [13](13_des.md) |
| $\hat S_o$, $\hat C_o$ | realized start and completion of $o$ in the simulation | [13](13_des.md) |
| $\hat p_o$ | realized processing time of $o$ | [13](13_des.md) |
| $O^{\mathrm{pl}}$ | operations with an assignment in the current plan; the others are inert in the DES | [13](13_des.md), [07](07_order-arrivals.md) |
| $\operatorname{prev}(o)$ | operation planned directly before $o$ on $\bar m(o)$ | [13](13_des.md) |
| $\tilde C_o$ | expected completion of an operation running at snapshot time $t$: $\max(\hat S_o + p_{o,\bar m(o)}, t + 1)$; with a suffix not started $\max(\hat S_o + p_{o,\bar m(o)}, t + a^{\mathrm{suf}}_o)$; with a suffix started late at $\hat S^{\mathrm{suf}}_o$: $\max(\hat S_o + p_{o,\bar m(o)}, \hat S^{\mathrm{suf}}_o + a^{\mathrm{suf}}_o, t + 1)$ | [13](13_des.md) |
| $\operatorname{free}_z(s)$ | earliest $s' \ge s$ at which a share interval of the needed length is clear of the frozen part of worker $z$ and inside one day's shift window | [04](04_workers.md) |
| $O^{\mathrm{rm}}_t$, $\operatorname{free}_{z,o}(s)$ | running operations with a suffix (removal) not started at $t$, one per batch, in the plan's order of removal starts; $\operatorname{free}_z$ also clear of the removals before $o$ in that order that the plan gives to $z$ (C7$^o$) | [04](04_workers.md) |
| $\operatorname{free}^{\mathrm{br}}_z(s)$ | the same for a break of length $p^{\mathrm{br}}$: clear of $z$'s started shares and pending removals (at their forced times), no shift window (C14$^f$) | [04](04_workers.md) |
| $\varepsilon_o$ | disturbance factor of $o$ (realized / planned processing time before rounding) | [22](22_scenarios.md) |
| $\sigma$ | standard deviation of $\ln \varepsilon_o$ | [22](22_scenarios.md) |
| $\bar\varepsilon$, $U^{\mathrm{tgt}}$, $U^{0}$ | mean disturbance factor; target and undisturbed utilization of the bottleneck ($\bar\varepsilon = U^{\mathrm{tgt}} / U^{0}$) | [22](22_scenarios.md) |
| $\Delta_o$ | start offset of $o$ in minutes (< 0 early, > 0 late) | [22](22_scenarios.md) |
| $q$, $\Delta^{-}_{\max}$, $\Delta^{+}_{\max}$ | probability of no start offset; maximum early and late offset (offset family $\Delta_o$; not $a$, $b$: prefix/suffix and carrier) | [22](22_scenarios.md) |
| $t$ | current time / rescheduling point | [05](05_rescheduling-frozen-part.md) |
| $\bar C_o$ | completion of $o$ in the current plan | [05](05_rescheduling-frozen-part.md) |
| $\bar S'_o$, $\bar C'_o$ | start and completion of $o$ in the repaired plan | [05](05_rescheduling-frozen-part.md) |
| $\operatorname{bl}(o)$, $\operatorname{bl}(\eta)$ | blockers of $o$: predecessors and $\operatorname{prev}(o)$ (upright like $\operatorname{prev}$; not $B$: the carriers $\mathcal{B}$); of a share $\eta$: the share planned directly before it on its worker (another operation's) and the nearest earlier one of an operation not started | [05](05_rescheduling-frozen-part.md) |
| $E_q$, $E_{\eta}$ | known end of blocker $q$ (or blocker share $\eta$) at time $t$ (realized, expected or repaired) | [05](05_rescheduling-frozen-part.md) |
| $\beta_o$, $\beta'_o$ | old and new block of $o$ in the shift repair | [05](05_rescheduling-frozen-part.md) |
| $t^{\mathrm{fr}}$, $O^{\mathrm{fr}}_t$ | end of the frozen horizon (the same minute of the day as $t$ on the next working day); operations it fixes (C7$^h$) | [05](05_rescheduling-frozen-part.md) |
| $d^{\mathrm{pr}}_k$, $\mathcal{K}^{\mathrm{pr}}$, $T^{\mathrm{pr}}$ | promised shipping cutoff of order $k$ (from the first plan holding it, then fixed); orders with a promise; promise tardiness (O8) | [05](05_rescheduling-frozen-part.md) |
| $\bar S^A_o$, $\bar C^A_o$ | start and completion of $o$ in the anchor: the plan of the last complete rescheduling, at first the start plan | [05](05_rescheduling-frozen-part.md) |
| $\Delta C$, $\Delta S$, $\Delta S_{\mathrm{mean}}$ | deviation of the projected makespan, largest and mean start deviation (over the operations not started) of the repaired plan from the anchor | [05](05_rescheduling-frozen-part.md) |
| $\Delta E$, $\delta_E$ | earliness $\max_{o:\ \hat C_o = t} (\bar C_o - \hat C_o)$ of the operations completed at $t$ against the current plan; its threshold for the early-finish trigger (with tardiness or overtime $> 0$) | [05](05_rescheduling-frozen-part.md) |
| $\Delta S^{\mathrm{wk}}$, $\delta^{\mathrm{wk}}_S$, $\Delta S^{\mathrm{off}}$, $\delta^{\mathrm{off}}_S$, $\operatorname{wk}(a, b)$, $\operatorname{off}(o)$ | largest start deviation from the anchor in shift minutes; its threshold; largest loss of off-shift minutes of an operation with an unattended part; its threshold; shift minutes of $[a, b)$ on working days; off-shift minutes of $o$ (0 if a share spans it whole) | [05](05_rescheduling-frozen-part.md) |
| $\Delta B$, $\delta_B$ | largest growth of the buffer shortfall $\mathrm{sh}_k$ (O7) from the anchor to the repaired plan over the orders on time; its threshold ($B$ the buffer of [04](04_workers.md)) | [05](05_rescheduling-frozen-part.md) |
| $\delta_C$, $\delta_S$, $\delta_{S,\mathrm{mean}}$ | thresholds for $\lvert \Delta C \rvert$, $\Delta S$ and $\Delta S_{\mathrm{mean}}$ that trigger a complete rescheduling | [05](05_rescheduling-frozen-part.md) |
| $\Delta f$, $\delta_f$ | deviation of the planner's objective $f$ of the repaired plan from the anchor; its threshold | [05](05_rescheduling-frozen-part.md) |
| $\delta_t$, $t_A$ | period of the safety net (a threshold on $t - t_A$, family $\delta$; not $\tau$: the carrier kind); time of the anchor (last complete rescheduling, 0 for the start plan) | [05](05_rescheduling-frozen-part.md) |
| $\mathrm{tol}^{\mathrm{ot}}$ | minutes by which the repair may extend a worker's planned overtime of a day ($e_{z,\nu} > h^{\mathrm{E}}$), at most up to $h^{\mathrm{E}} + \overline{\mathrm{ot}}$; no overtime on a day without (not $\delta$: the trigger thresholds) | [05](05_rescheduling-frozen-part.md) |
| $\kappa$, $\chi$ | change budget; number of changed machine assignments of a new plan (both removed 2026-11-28, kept for the historical results) | [05](05_rescheduling-frozen-part.md) |
| $\bar C^{\text{new}}_o$ | completion of $o$ in the plan proposed by a complete rescheduling | [05](05_rescheduling-frozen-part.md) |
| $m^0(o)$, $S^0_o$ | machine and start of $o$ in the start plan of a run | [23](23_metrics.md) |
| $\hat C_k$ | realized completion of order $k$: $\max_{o \in O_k} \hat C_o$ | [23](23_metrics.md) |
| $\bar F$ | mean flow time of the orders | [23](23_metrics.md) |
| $D_S$, $N_M$ | mean absolute start deviation (deviation $D$ as in Wu et al., 1993); number of machine changes against the start plan (a count, family $N$) | [23](23_metrics.md) |
| $N_R$, $N_C$, $N_A$ | numbers of repairs, complete reschedulings, accepted complete reschedulings in a run | [23](23_metrics.md) |
| $\bar C_k$, $\mathcal{K}_\pi$, $N_C^{\mathrm{wall}}$ | planned completion of order $k$, $\max_{o \in O_k \cap \pi} \bar C_o$; orders with operations in plan $\pi$; complete reschedulings stopped by the wall clock | [23](23_metrics.md) |
| $\bar F^{\mathrm{acc}}$, $N_C^{\mathrm{arr}}$ | mean lead time from the acceptance; complete reschedulings triggered by an arrival | [23](23_metrics.md) |
| $p^{\mathrm{avg}}_o$ | average processing time of $o$ over $M_o$ | [06](06_due-dates.md) |
| $\Lambda_k$ | longest path through order $k$ with weights $p^{\mathrm{avg}}_o$ (shortest lead time without waiting) | [06](06_due-dates.md) |
| $\mathrm{DDT}_k$ | due-date tightness of order $k$ (Li et al., 2026: factor DDT) | [06](06_due-dates.md) |
| $C^{\mathrm{ref}}_k$ | completion of order $k$ in the reference plan used to set due dates | [06](06_due-dates.md) |
| $L_k$, $T_k$, $U_k$ | lateness $C_k - d_k$, tardiness $\max(L_k, 0)$, unit penalty $[C_k > d_k]$ of order $k$ | [06](06_due-dates.md) |
| $\mathcal{K}^d \subseteq \mathcal{K}$ | orders with a due date | [06](06_due-dates.md) |
| $\operatorname{spr}(f)$, $\theta_i$ | spread of objective $f$ (bound on the value difference of two solutions of one model); weight of level $i$ in a lexicographic objective (Pinedo, 2022: $\theta$ weights of objectives) | [06](06_due-dates.md) |
| $C^{\mathrm{act}}_{\max}$ | activity clock at the end of a plan: regular shift windows plus, per gap, the time until the last end of an operation running in it ((O6)) | [04](04_workers.md) |
| $\mathrm{gap}_\iota = [\underline{\mathrm{gap}}_\iota, \overline{\mathrm{gap}}_\iota)$, $\iota$ | gaps between the regular shift windows (nights, weekends), gap index (not $g$: the slot machine choice $g_{j,m}$; not $G$: the runs $G_R$) | [04](04_workers.md) |
| $\theta_O$ | weight of the overtime in level 1 of the worker objective: days of tardiness per minute of overtime, $\ge 0$, required (not $w_O$: $w$ is the literature's job weight) | [04](04_workers.md) |
| $\kappa_O$, $\kappa_S$, $\kappa_C$, $f^{\mathrm{w}}$, $\mathcal{K}^r$ | integer weights $\ge 0$ of overtime, cutoff-buffer shortfall and total completion $\sum_k C_k$ in the weighted last level $f^{\mathrm{w}}$ ((O9)); real orders with a due date (not $\theta$: the level weights $\theta_i$ and $\theta_O$; not $w$: the job weight) | [06](06_due-dates.md) |
| $\mathrm{buf}$, $d^{\mathrm{ship}}_k$, $\mathrm{sh}_k$, $f^{\mathrm{sl}}$ | buffer before the cutoff (minutes, $< 1440$); cutoff order $k$ ships with, $\max(d_k, \min\{c \in \Gamma : c \ge C_k\})$ (a variant of $d_k$); shortfall $\max(0, \mathrm{buf} - (d^{\mathrm{ship}}_k - C_k))$; cutoff slack $\sum_k \mathrm{sh}_k$ ((O7)) | [04](04_workers.md) |
| $f_1, f_2, f_3$ | levels of an objective in lexicographic order (worker objective: (O4)–(O6)) | [04](04_workers.md), [06](06_due-dates.md) |
| $H_0$, $H_t$, $H$, $H^{\mathrm{cal}}$ | horizons: static ($r_{\max}$ plus every operation on its slowest machine), of a model from a snapshot at $t$, the bound on $H_t - t$ used by the spreads ($= H_0$ without workers or calendar), and that bound with workers and a calendar ($H_0$ plus three days at the start and per operation with a worker share); upper case, unlike the clock times $h^{\mathrm{S}}$, $h^{\mathrm{E}}$ | [06](06_due-dates.md), [12](12_cp-sat.md) |
