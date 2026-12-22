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
(Berti et al., 2021). A bar also marks a mean ($\bar N$, $\bar F$, $\bar p$, $\bar\varepsilon$) or an upper bound
($\overline{\mathrm{ot}}$, $\overline{\mathrm{cap}}_m$, $\overline{I}_\eta$).
A prime marks a second element of the same kind: $o'$ is another operation, $k'$ another order. It carries no fixed role; the role comes from where it stands, as in $(o, o') \in P$ ($o$ before $o'$) or $o' \in \operatorname{pred}(o)$ (user 2026-12-08; as the free element $j \in PJ_i$ of Kasapidis et al., 2021, PDF p. 3).

**Known clashes (user decisions 2026-12-08; resolved ones removed).** The decisions of 2026-12-08 renamed utilization
($\mathrm{util}$), the buffer trigger ($\Delta\mathrm{buf}$, $\delta_{\mathrm{buf}}$), the predecessor index ($o'$), the
time-scale factor ($\mathrm{sf}$), the overtime allowance ($\mathrm{ot}^{\mathrm{al}}$), the quantile ($\Phi^{-1}$), the
elite probability ($\mathrm{pr}^{\mathrm{in}}$), the time arguments ($t_1$, $t_2$), the counts ($N^{\mathrm{rep}}$,
$N^{\mathrm{res}}$, $N^{\mathrm{mc}}$) and the load of a default order ($\psi^{\mathrm{def}}$), and moved the change budget
to the Historical symbols below. What is left is open or kept on purpose; each row of the tables below that carries one of
these symbols is correct for its file.

- $\operatorname{sc}$: scope of a route operation ([03](03_carriers.md)) and RL score of a candidate ([16](16_rl.md)). Ignored: RL not used in the thesis (user 2026-12-08).
- $\pi$: part ([03](03_carriers.md), [21](21_instance-generator.md)) and policy or sampled plan ([15](15_mcts.md), [16](16_rl.md)). The plan in [23](23_metrics.md) moved to $\mathcal{O}^{\mathrm{pl}}$ (user 2026-12-08); 15 and 16 keep $\pi$ (not used in the thesis).
- $\beta$: old and new block $\beta_o$ ([05](05_rescheduling-frozen-part.md)) and MCTS exploration weight ([15](15_mcts.md)). Kept: MCTS probably not used in the thesis (user 2026-12-08).
- $w$: free as a symbol. The weekday no longer has its own letter: it is the day index $\nu$ ([07](07_order-arrivals.md), [33](33_order-release-interface.md); user 2026-12-08). The literature's job weight $w_j$ stays reserved (see the rows of $W$, $\theta_O$, $\kappa_\cdot$); $w$ is also the superscript of $\mathcal{D}^{\mathrm{w}}$ and $f^{\mathrm{w}}$ (working, weighted).
- $B$: carrier set $\mathcal{B}$ ([03](03_carriers.md)) and the batch size $B$ with the units $u$ in the quoted MES formula of [21](21_instance-generator.md) (local MES formula).
- $q$: probability of no start offset ([22](22_scenarios.md)) and number of objectives ([14](14_genetic-algorithm.md)).
- $c$: batch capacity $c_s$ ([03](03_carriers.md), [08](08_serial-batches.md)); $c_{o,j}$ ([12](12_cp-sat.md)) looks like $c_s$; the cutoff element is no longer $c$ (user 2026-12-08: $\Gamma \cap [\cdot,\cdot)$ without a bound letter, $\gamma^{\mathrm{c}} \in \Gamma$ where an element is needed, [04](04_workers.md), [06](06_due-dates.md)). The RL candidate $c$ ([16](16_rl.md)) is ignored (RL not used in the thesis).
- $L$: lateness $L_k$ and the serial-plan length $L_\nu$, local to [06](06_due-dates.md).
- $s$: the step and the scenario index in [14](14_genetic-algorithm.md).
- $R$: run $R$ ([03](03_carriers.md)) and $R_o$, release-and-ready time ([13](13_des.md)); $N$ (set of operations not started, [05](05_rescheduling-frozen-part.md)) against $\mathcal{N}$ (normal distribution, [22](22_scenarios.md)).
- Local to one file, not registered: $b_o$, $\delta_{o,m}$ ([21](21_instance-generator.md)); $\varphi_o$, $\lambda_{k,c}$ ([06](06_due-dates.md)) against $\phi_m$, $\lambda$.

## Sets and indices

| Symbol | Meaning | Code | Introduced |
|---|---|---|---|
| $\mathcal{K}$, $k$ | set of orders, order index | `Instance.orders`, `CompiledInstance.order_ids` | [01](01_basic-fjsp.md) |
| $\mathcal{K}(t)$ | orders known at $t$: $A_k \le t$ (visible sub-instance) | `visible_instance` | [07](07_order-arrivals.md) |
| $\mathcal{O}$, $o$ | set of all operations, operation index (global) | `CompiledInstance.op_keys` / `op_index` | [01](01_basic-fjsp.md) |
| $\mathcal{O}_k \subseteq \mathcal{O}$ | operations of order $k$ | `Order.operations` | [01](01_basic-fjsp.md) |
| $k(o)$ | order(s) that operation $o$ serves: one for order operations, all orders on the carrier(s) for carrier and run operations ([03](03_carriers.md)) | `CompiledInstance.op_orders` | [01](01_basic-fjsp.md) |
| $k(b)$ | an order with parts on carrier $b$ ($k(b) \in \mathcal{K}_b$); used where all orders on $b$ arrive together, so the choice does not matter (V21) | none | [02](02_instance-validation.md) |
| $M$, $m$ | set of machines, machine index | `Instance.machines`, `CompiledInstance.machine_ids` | [01](01_basic-fjsp.md) |
| $M_o \subseteq M$ | eligible machines of operation $o$, $M_o \neq \emptyset$ for $o \notin \mathcal{O}^{\emptyset}$ | keys of `Operation.options` | [01](01_basic-fjsp.md) |
| $\mathcal{O}^{\emptyset} \subseteq \mathcal{O}$ | operations without a machine (manual steps, rest); $M_o = \emptyset$, fixed duration $p_o$ | `Operation.duration` | [04](04_workers.md) |
| $W$, $z$ | set of workers, worker index (as Berti et al., 2021; not $w$: the job weight $w_j$ of the literature) | `Instance.workers` | [04](04_workers.md) |
| $\mathcal{A}_o$, $\eta$ | worker shares of operation $o$ (whole, prefix, suffix), share index ($\sigma$ is taken by the scenarios) | `Operation.worker`, `CarrierStep.worker`, `setup_attended`, `removal_attended` | [04](04_workers.md) |
| $\mathcal{A} = \bigcup_{o} \mathcal{A}_o$ | all worker shares; a share that the members of a p- or s-batch carry counts once (thesis C10–C12, protocol 213) | — | [04](04_workers.md) |
| $W_o \subseteq W$ | workers qualified for operation $o$, the same for all its shares (default all; Berti et al. index by machine, $W_k$) | `WorkerShare.qualified` | [04](04_workers.md) |
| $P \subseteq \mathcal{O} \times \mathcal{O}$ | precedence pairs $(o, o')$: $o$ must finish before $o'$ starts; only $k(o) = k(o')$ | `Operation.predecessors` | [01](01_basic-fjsp.md) |
| $\operatorname{pred}(o)$, $\operatorname{succ}(o)$ | direct predecessors $\{o' : (o', o) \in P\}$ and direct successors $\{o' : (o, o') \in P\}$ of $o$ (in $P^*$ for the compiled graph); as $PJ_i$, $SJ_i$ of Kasapidis et al. (2021, PDF p. 3). Not $pr$: $pr(i)$ is the single route predecessor of Dauzère-Pérès et al. (2024) | `CompiledInstance.predecessors`, `CompiledInstance.successors` | [01](01_basic-fjsp.md) |
| $\Pi_k$ | parts of order $k$, each with a type | `Order.parts` | [03](03_carriers.md) |
| $\mathcal{B}$, $b$ | carriers (build plates with their parts) | `Instance.carriers` | [03](03_carriers.md) |
| $\Pi(b)$, $\mathcal{K}_b$, $\mathcal{B}_k$ | parts on carrier $b$; orders with parts on $b$; carriers holding parts of order $k$ | `Carrier.parts` | [03](03_carriers.md) |
| $\tau(b)$, $\tau(o)$, $\mathcal{B}_k^\tau$ | kind of carrier $b$ (type of its parts, e.g. blank: primary); part type carrier operation $o$ carries; carriers of kind $\tau$ holding parts of order $k$ | `carrier_kinds`, `Operation.carries` | [03](03_carriers.md) |
| $\operatorname{sc}(o)$ | scope of a route operation: order, a part type, or carrier | `Operation.scope` | [03](03_carriers.md) |
| $\mathcal{R}$, $G_R$ | runs (machine runs over several carriers); operations of run $R$ in sequence (setup, main, removal) | `Instance.runs`, `CompiledInstance.machine_groups` | [03](03_carriers.md) |
| $\mathcal{R}^{\mathrm{given}}$, $\mathcal{R}^{\mathrm{given}}_s$, $R_{b,o}$ | runs given by nesting (run mode $\rho_s$ = given), and those of step $s$; the run of carrier $b$ for its carrier operation $o$ of a step with $\rho_s$ = per carrier (one per operation, so a repeated step such as rework gives several), so $\mathcal{R} = \mathcal{R}^{\mathrm{given}} \cup \{R_{b,o}\}$ | `Instance.runs`, `CompiledInstance.machine_groups` | [03](03_carriers.md), [02](02_instance-validation.md) |
| $p_\pi$, $p_R$, $p^0$, $\lambda$, $p^{\mathrm{su}}_s$, $\Pi(R)$ | time of part $\pi$ alone in a run step; duration of the main operation of run $R$; fixed part and share of the run-duration estimator; base of step $s$ once per run (or s-batch), added after the clamp (a setup inside the main operation; not $s$ alone: the step index); parts of all carriers of $R$ | `Part.times`, `RunEstimator` | [03](03_carriers.md) |
| $n_k$, $Q$, $Q_R$ | size of the carried part of order $k$ (number of counted parts, dental: telescopes); capacity $Q$ of a carrier in size units and $Q_R$ of a run in carriers (one quantity on two containers, user 2026-11-09); maximum carriers per run (generator) | `CarrierGeneratorParams` | [21](21_instance-generator.md) |
| $Q^{\mathrm{B}}$ | capacity of a blank in counted parts (variant of $Q$ for the second carrier kind) | `CarrierGeneratorParams.blank_capacity` | [21](21_instance-generator.md) |
| $n^{\mathrm{med}}$, $\xi$, $Q^{\mathrm{run}}$ | median and log standard deviation of a log-normal size $n_k$ (not $\sigma$: the scenarios); size units per run (telescopes per print; $Q$ per carrier, $Q_R$ carriers per run) | `count_lognormal`, `run_capacity` | [21](21_instance-generator.md) |
| $\rho_s$ | run mode of carrier step $s$: none, given (nesting), per carrier | `CarrierStep.runs` | [03](03_carriers.md) |
| $c_s$ | batch capacity of step $s$: carriers per machine run decided by the planner (p-batch), or units per s-batch ($\sum_{o \in \mathcal{O}^{\mathrm{sb}}_j} n_o \le c_s$, see $n_o$; a carrier counts 1; none: no limit) | `CarrierStep.batch_capacity`, `SBatchStep.capacity` | [03](03_carriers.md), [08](08_serial-batches.md) |
| $\mathcal{O}^{\mathrm{sb}}_j$, $C^{\mathrm{slot}}_j$ | members of s-batch (slot) $j$, a subset of $\mathcal{O}$ (thesis macro `\Members`; not $\mathcal{O}_k$, the operations of order $k$); end of slot $j$ (an s-batch: $S^{\mathrm{slot}}_j + p^{\mathrm{su}}_s + \sum_{o \in \mathcal{O}^{\mathrm{sb}}_j} (p_{o,m} - p^{\mathrm{su}}_s)$, C15; $p_o$ for $p_{o,m}$ without machine) | `Assignment.batch` | [08](08_serial-batches.md) |
| $n_o$ | units of operation $o$ against an s-batch capacity $c_s$: the order's parts of its type for a part operation, 1 for an order or carrier operation; the same quantity as $n_k$ (number of parts), indexed by the operation; equals the factor of the per-unit time in the generator | `instance.units` | [08](08_serial-batches.md) |
| $\operatorname{step}(o)$ | process step of operation $o$ (renamed from $s(o)$ 2026-12-15, since $s$ is the step index) (setup and removal of a run: the run's step); a batch holds one step only (C10) | `Operation.step`, `CompiledInstance.step` | [03](03_carriers.md) |
| $u_j$, $S^{\mathrm{slot}}_j$, $g_{j,m}$, $y_{o,j}$ | CP-SAT batch slot $j$: used, start, machine choice; operation $o$ in slot $j$ | none (CP-SAT variables) | [03](03_carriers.md), [08](08_serial-batches.md) |
| $\operatorname{ex}_b(o)$ | operations executing carrier operation $o$ for carrier $b$ (its own operation or the run's), with $\operatorname{first}$, $\operatorname{last}$ | `operation_graph` | [03](03_carriers.md) |
| $P^*$ | precedence pairs of the compiled graph, crossing orders only through carrier and run operations | `CompiledInstance.predecessors` | [03](03_carriers.md) |

Note: $\mathcal{K}$ instead of the common $J$ ("jobs"), because "Job" denotes a machine run in the MES (see [terminology.md](terminology.md)).

## Parameters

| Symbol | Domain | Meaning | Code | Introduced |
|---|---|---|---|---|
| $p_{o,m}$ | $\mathbb{Z}_{>0}$ | processing time of $o$ on $m \in M_o$, in `time_unit` | values of `Operation.options` | [01](01_basic-fjsp.md) |
| $p_o$ | $\mathbb{Z}_{>0}$ | duration of an operation without machine, $o \in \mathcal{O}^{\emptyset}$ | `Operation.duration` | [04](04_workers.md) |
| $a^{\mathrm{pre}}_o$, $a^{\mathrm{suf}}_o$ | $\mathbb{Z}_{\ge 0}$, $a^{\mathrm{pre}}_o + a^{\mathrm{suf}}_o \le \min_m p_{o,m}$ ($\le p_o$ for $o \in \mathcal{O}^{\emptyset}$) | attended prefix and suffix of $o$ (0: none; not $r_o$, which would clash with releases); a whole share occupies the worker for all of $o$ | `WorkerShare.prefix`, `suffix`, `whole` | [04](04_workers.md) |
| $p^{\mathrm{rest}}_o$ | $\mathbb{Z}_{>0}$, $< p_o$ | unattended rest at the end of an operation without machine; its worker share is the prefix $a^{\mathrm{pre}}_o = p_o - p^{\mathrm{rest}}_o$ (a duration, family $p$; not $r$: releases) | `WorkerShare.rest` | [04](04_workers.md) |
| $d_k$ | $\mathbb{Z}_{\ge 0}$, $d_k \ge r_k$ | due date of order $k$ (soft, optional) | `Order.due_date` | [06](06_due-dates.md) |
| $r_k$ | $\mathbb{Z}_{\ge 0}$ | release time of order $k$ | `Order.release`, `CompiledInstance.release` (per operation) | [01](01_basic-fjsp.md) |
| $A_k$ | $\mathbb{Z}_{\ge 0}$, $A_k \le r_k$ | arrival of order $k$ (its package is nested; the planning tool knows $k$ from then on) | `Order.arrival` | [07](07_order-arrivals.md) |
| $A^{\mathrm{acc}}_k$ | $\mathbb{Z}_{\ge 0}$, $A^{\mathrm{acc}}_k \le A_k$ | acceptance of order $k$ (released for design; start of the due-date clock) | `Order.accepted` | [07](07_order-arrivals.md) |
| $\mu(\nu)$ | $\mathbb{R}_{\ge 0}$ | mean number of orders accepted on day $\nu$ (sampler; periodic, $\mu(\nu) = \mu(\nu + 7)$, one value per weekday $\nu \bmod 7$; not $\lambda$: the estimator share) | `ArrivalParams.rates` | [07](07_order-arrivals.md) |
| $H^{\mathrm{arr}}$ | $\mathbb{Z}_{>0}$ | arrival window: acceptances in $[0, H^{\mathrm{arr}})$ | `ArrivalParams.window_days` | [07](07_order-arrivals.md) |
| $\Gamma^{\mathrm{nest}}$, $\gamma$ | set of times | nesting times: given working weekdays at a fixed minute; $\gamma \in \Gamma^{\mathrm{nest}}$ is one nesting time ([33](33_order-release-interface.md) writes $t$ in (N1), $\gamma$ from (N4) on) | `nesting_days`, `nesting_minute` | [07](07_order-arrivals.md) |
| $n^{\mathrm{due}}$ | $\mathbb{Z}_{>0}$ | due-date offset: the $n^{\mathrm{due}}$-th cutoff after the acceptance | `due_working_days` | [07](07_order-arrivals.md) |
| $n^{\mathrm{var}}$, $\bar N$, $\bar n$ | $\mathbb{Z}_{>0}$ | day variants: number of days, exact mean orders a day, exact mean size (telescopes) an order (not $D$: the delays and deviations; not $\mu$: the rate of the sampler) | `day_variants(n_days, orders, size)` | [07](07_order-arrivals.md) §3b |
| $n^{\mathrm{bl}}$ | $\mathbb{Z}_{>0}$, $\le n^{\mathrm{due}}$ | backlog due dates: a cutoff drawn uniformly among the $n^{\mathrm{bl}}$-th to $n^{\mathrm{due}}$-th after 0; default 3 | `backlog_earliest_cutoff` | [07](07_order-arrivals.md) |
| $\mathrm{sf}$ | $\mathbb{R}_{>0}$ | time-scale factor of the Schöne-Welt variant: every time of the Fidentis case is multiplied by it, rounded, at least 1 (calibration of the case file, 0.23 since 2026-11-26; upright: not $f$, the objective) | none (applied when the case file was built) | [21](21_instance-generator.md) |
| $\mathrm{cap}_{m,\nu}$, $\mathrm{rem}_{m,\nu}(t)$, $\mathrm{res}_{m,\nu}$ | minutes | capacity of resource $m$ on day $\nu$; what the current plan at $t$ leaves of it; reserve for orders expected but not bound (external input). Upright, one name each (not $C$: completion; not $Q$: carrier capacity; not $\operatorname{free}$: an earliest time) | none (scope note); the code has the window forms $\mathrm{rem}(\gamma)$, $\mathrm{res}(\gamma)$ of (N7) for the gated machines $M^{\mathrm{gate}}$ and the window $\mathrm{win}_\gamma$ (`Nesting._signal`) | [33](33_order-release-interface.md) |
| $Q^{\mathrm{nest}}_\nu$, $n^{\mathrm{def}}$, $\mathcal{P}(t)$ | default orders; size units; set | release quota: default orders nesting binds per package on day $\nu$ (periodic with period 7; budget $Q^{\mathrm{nest}}_\nu n^{\mathrm{def}}$ size units; family $Q$: a capacity, like $Q$, $Q^{\mathrm{run}}$); size of a default order (4 telescopes, a variant of $n_k$ like $n^{\mathrm{med}}$); pool at $t$: accepted, not yet bound orders | `ArrivalParams.quota`, `quota_size`; `release.release` | [33](33_order-release-interface.md) |
| $\overline{\mathrm{cap}}_m$, $\mathrm{wip}_m(t)$, $n^{\mathrm{win}}$, $\tilde\mu(\nu)$, $\psi^{\mathrm{def}}$ | minutes; minutes; days; orders; minutes | average daily capacity of resource $m$ over a month (a variant of $\mathrm{cap}_{m,\nu}$); its minutes still to process of the bound orders at $t$ (upright like $\mathrm{wr}_k$; not $V_m$: the load booked during schedule generation); window of the workload norm in working days; forecast orders on day $\nu$ (periodic with period 7; expected, hence the tilde; not $\mu$, the true rate of the sampler); mill minutes of a default order (a planning value of the release rule, `default_load`; the superscript marks the default order, as in $n^{\mathrm{def}}$; the letter $\psi$ is a mill time of an order, as in the toy-model $\psi^{\mathrm{I}}$, $\psi^{\mathrm{II}}$ of day 1 and day 2) | `ReleaseNorm.capacity_per_day`, `Nesting.budget` (wip from the plan and the snapshot), `window_days`, `forecast`, `default_load` | [33](33_order-release-interface.md) |
| $\mathrm{budget}(\gamma)$ | size units (telescopes) | load that nesting may bind at nesting time $\gamma$, in telescopes, the unit of the order load in (N4) ($n_k$): (N5) $(n^{\mathrm{win}}\overline{\mathrm{cap}}_{\mathrm{mill}} - \mathrm{wip}_{\mathrm{mill}}(\gamma) - \tilde\mu(\nu')\,\psi^{\mathrm{def}}) / (\psi^{\mathrm{def}} / n^{\mathrm{def}})$, the minute budget converted at $\psi^{\mathrm{def}} / n^{\mathrm{def}}$ minutes per telescope (`default_load / quota_size`; a linear approximation: fixed per-order portions make small orders lighter and large ones heavier than their mill minutes); (N7) $(\mathrm{rem}(\gamma) - \mathrm{res}(\gamma)) / (\psi^{\mathrm{def}} / n^{\mathrm{def}})$ (upright, one name) | `Nesting.budget` | [33](33_order-release-interface.md) |
| $M^{\mathrm{gate}}$, $M^{\mathrm{prt}}$, $\mathrm{win}_\gamma = [\mathrm{ws}_\gamma, \mathrm{we}_\gamma)$, $p^{\mathrm{prt}}$, $\mathcal{O}^{\mathrm{ph}}_{>\gamma}$ | sets of machines; interval; minutes; set | the gated machines (mills) and the printers of the release rule; window of the capacity signal (N7) at the nesting time $\gamma$, from the day's shift start to the shift start $n^{\mathrm{win}}$ working days later (upright: not $W$, the workers); print run of one default order; operations of the phantoms of nesting times after $\gamma$ in the last plan | `ReleaseNorm.machines`, `printers`, `Nesting._signal`, `print_run`, `Nesting.phantom_planner` | [33](33_order-release-interface.md) |
| $\mathcal{K}^{\mathrm{ph}}$, $n^{\mathrm{ph}}$, $\tilde n_\nu$, $t^{\mathrm{cut}}$, $n^{\mathrm{cut}}$, $S^{\mathrm{al}}_o$, $C^{\mathrm{al}}_k$, $C^{\mathrm{kept}}_k$, $p^{\mathrm{tail}}_k$, $d^{\mathrm{ph}}_k$ | set; nesting times; size units; minute; working days; minutes | phantom (forecast) orders of a rescheduling; nesting times with phantoms; forecast order sizes on day $\nu$ (periodic with period 7; not $\tilde\mu$: a count); truncation window end and its offset (not $n^{\mathrm{win}}$: the norm's window); start and end in the plan the cut is read from (the phantom day alone, or the loaded rule plan); latest end of its kept operations; the rest, a lower bound (a duration, family $p$); the phantom's due date (a cutoff) | `phantom_planner(days, window, forecast)`, `PhantomDay` | [33](33_order-release-interface.md) |
| $N^{\mathrm{nest}}_\nu$, $N^{*}$ | $\mathbb{R}_{\ge 0}$ | orders bound by nesting on day $\nu$ (a count, family $N$) and its balance point (toy model) | none | [33](33_order-release-interface.md) |
| $\psi^{\mathrm{I}}$, $\psi^{\mathrm{II}}$ | minutes | mill time of one order on day 1 (primary parts) and day 2 (secondary parts, QM, rework) of its cycle (toy model; not $p$: a processing time of one operation) | none | [33](33_order-release-interface.md) |

## Calendar

Times of day $h^{\cdot}$ are minutes after midnight; $t$ is the model time in minutes. Only for instances with a
calendar ([04](04_workers.md)).

| Symbol | Domain | Meaning | Code | Introduced |
|---|---|---|---|---|
| $\omega$ | $[0, 7 \cdot 1440)$ | minute of the week (Monday 00:00 = 0) at $t = 0$; default 480 (Monday 08:00) | `Calendar.origin` | [04](04_workers.md) |
| $\nu$ | $\mathbb{Z}_{\ge 0}$ | day index (not $d$: the due date $d_k$); $\operatorname{start}(\nu)$ is the time of 00:00 on day $\nu$ | `calendar.day_start` | [04](04_workers.md) |
| $\operatorname{day}(t)$, $\operatorname{mod}(t)$ | | day index $\lfloor (\omega + t) / 1440 \rfloor$ (day 0 = Monday of the first week; weekday $\operatorname{day}(t) \bmod 7$; quantities that depend on the weekday are indexed by the day $\nu$ and are periodic with period 7, e.g. $\mu(\nu) = \mu(\nu + 7)$) and minute of the day $(\omega + t) \bmod 1440$ | `calendar.day_index`, `minute_of_day` | [04](04_workers.md) |
| $\mathcal{D}^{\mathrm{w}}$ | $\subseteq \{0, \dots, 6\}$ | working weekdays; default Monday–Friday | `Calendar.working_days` | [04](04_workers.md) |
| $h^{\mathrm{S}}$, $h^{\mathrm{E}}$ | minutes of the day | shift start and regular shift end; default 08:00, 17:30 | `Calendar.shift_start`, `shift_end` | [04](04_workers.md) |
| $\overline{\mathrm{ot}}$ | $\mathbb{Z}_{\ge 0}$ | maximum overtime per worker and day; default 120 (not $\bar O$: $\mathcal{O}$ are the operations) | `Calendar.max_overtime` | [04](04_workers.md) |
| $h^{\mathrm{B}-}$, $h^{\mathrm{B}+}$, $p^{\mathrm{br}}$ | minutes of the day, $\mathbb{Z}_{>0}$ | window for the start of the lunch break, its length (a duration, hence $p$; not $L$: the lateness $L_k$); default 12:00, 13:00, 60 | `Calendar.break_earliest`, `break_latest`, `break_length` | [04](04_workers.md) |
| $h^{\mathrm{C}}$, $\Gamma$, $\gamma^{\mathrm{c}}$ | minute of the day; set of times | shipping cutoff (courier pickup) and the set of cutoffs $\{t \ge 0 : \operatorname{day}(t) \bmod 7 \in \mathcal{D}^{\mathrm{w}},\ \operatorname{mod}(t) = h^{\mathrm{C}}\}$; default 12:00; $\gamma^{\mathrm{c}}$ a single cutoff of $\Gamma$ (CP-SAT literals of (O1'), (O7)) | `Calendar.cutoff`, `calendar.cutoffs` | [04](04_workers.md) |

## Decision variables

| Symbol | Domain | Meaning | Introduced |
|---|---|---|---|
| $x_{o,m}$ | $\{0,1\}$ | 1 iff operation $o$ is processed on machine $m \in M_o$ | [01](01_basic-fjsp.md) |
| $S_o$ | $\mathbb{Z}_{\ge 0}$ | start time of $o$ | [01](01_basic-fjsp.md) |
| $C_o$ | $\mathbb{Z}_{\ge 0}$ | completion time of $o$ | [01](01_basic-fjsp.md) |
| $C_{\max}$ | $\mathbb{Z}_{\ge 0}$ | makespan | [01](01_basic-fjsp.md) |
| $C_k$ | $\mathbb{Z}_{\ge 0}$ | completion of order $k$, $\max_{o \in \mathcal{O}_k} C_o$ (variants $\hat C_k$, $\bar C_k$, $C^{\mathrm{ref}}_k$) | [06](06_due-dates.md) |
| $v_{\eta,z}$ | $\{0,1\}$ | 1 iff worker $z$ serves share $\eta$ (not $y$: $y_{o,j}$ is the CP-SAT batch slot assignment) | [04](04_workers.md) |
| $I_\eta = [\underline{I}_\eta, \overline{I}_\eta)$ | interval | worker time of share $\eta$ (whole, prefix or suffix of its operation) | [04](04_workers.md) |
| $\mathrm{br}_{z,\nu}$ | $\mathbb{Z}_{\ge 0}$ | break start of worker $z$ on day $\nu$; upright, one name (not $b$: the carrier) | [04](04_workers.md) |
| $\widehat{\mathrm{br}}_{z,\nu}$ | $\mathbb{Z}_{\ge 0}$ | realized break start, started by snapshot time $t$ (part of the snapshot) | [04](04_workers.md) |
| $\mathrm{ot}_{z,\nu}$, $e_{z,\nu}$ | $\mathbb{Z}_{\ge 0}$ | overtime of worker $z$ on day $\nu$; end of its last share that day (planned objective term, [23](23_metrics.md) M7) | [04](04_workers.md) |
| $\underline{\mathrm{ot}}_{z,\nu}$ | $\mathbb{Z}_{\ge 0}$ | lower bound of $\mathrm{ot}_{z,\nu}$ from the frozen part (frozen work of $z$ after $h^{\mathrm{E}}$ on $\nu$); CP-SAT from a snapshot | [12](12_cp-sat.md) |

## Derived quantities (solution methods)

| Symbol | Meaning | Introduced |
|---|---|---|
| $\underline{p}_o$ | $\min_{m \in M_o} p_{o,m}$, shortest processing time of $o$; $= p_o$ for $o \in \mathcal{O}^{\emptyset}$ (machine-less, fixed duration) | [11](11_dispatching-rules.md) |
| $a_{o,m}$, $c_{o,j}$ | CP-SAT auxiliaries: optional interval of fixed size $p_{o,m}$ starting at $S_o$, present iff $x_{o,m} = 1$ (named also in the CP-SAT mapping of [01](01_basic-fjsp.md); not $a^{\mathrm{pre}}_o$, $a^{\mathrm{suf}}_o$); net length of $o$ in s-batch slot $j$, $\sum_m (p_{o,m} - p^{\mathrm{su}}_s)\,x_{o,m}$ if $y_{o,j}$, else 0 (not $c_s$: the capacity) | [12](12_cp-sat.md) |
| $\underline{S}_o$ | ready time of $o$ during schedule generation: earliest possible start, a lower bound of $S_o$ (not $\rho$: the run mode $\rho_s$) | [11](11_dispatching-rules.md) |
| $\phi_m$ | time at which machine $m$ becomes free during schedule generation (not $f$: the objective) | [11](11_dispatching-rules.md) |
| $V_m$, $V_z$ | load of machine $m$ / worker $z$: total processing time, or share length, booked so far (one quantity on two resources, as $F_k$, $F_s$ in Wang et al., 2025; not $W$: the worker set; $V$ in [L] means operations, not ours) | [11](11_dispatching-rules.md) |
| $V^{\mathrm{q}}_m$ | backlog of machine $m$: the queued part of its load, assigned but not yet scheduled | [11](11_dispatching-rules.md) |
| $\mathrm{wr}_k$ | work remaining of order $k$ (MWKR): $\sum \underline{p}_o$ over its unscheduled operations | [11](11_dispatching-rules.md) |
| $\ell_o$ | longest remaining path from $o$ (inclusive) within its order, measured with $\underline{p}$ | [11](11_dispatching-rules.md) |
| $m(o)$ | machine assigned to $o$ by the assignment rule | [11](11_dispatching-rules.md) |
| $\upsilon = (\upsilon^{\mathrm{seq}}, \upsilon^{\mathrm{mach}}, \upsilon^{\mathrm{del}}, \upsilon^{\mathrm{ot}}, \upsilon^{\mathrm{join}})$ | GA chromosome in $[0,1)^{5\lvert \mathcal{O} \rvert}$: priority, machine, delay, overtime and join key per operation (not $g$: the slot machine $g_{j,m}$; not $\gamma$: a nesting time in [07](07_order-arrivals.md)) | [14](14_genetic-algorithm.md) |
| $\zeta$ | scheduling iteration of the decoder (not $\ell$: the remaining path $\ell_o$) | [14](14_genetic-algorithm.md) |
| $f^{\mathrm{exp}}$, $\mathcal{S}^{\mathrm{pl}}$, $N^{\mathrm{sc}}$ | expected objective: sample mean of $f$ over the realized schedules of a plan; the planner's own scenarios (seeds disjoint from the evaluation's); their number | [14](14_genetic-algorithm.md) |
| $\varrho$, $\alpha^{\mathrm{buf}}$, $\Phi$ | time-buffer factor (processing times inflated for planning, $\ge 1$; not $f$: the objective); its quantile level (not $q$: the start offsets); distribution function $\Phi$ of the standard normal (its inverse $\Phi^{-1}$ gives the quantile, $\varrho = \exp(-\sigma^2/2 + \Phi^{-1}(\alpha^{\mathrm{buf}})\,\sigma)$) | [14](14_genetic-algorithm.md) |
| $D_\zeta$ | delay of iteration $\zeta$ in minutes, $\operatorname{round}((D^{\max} + 1)^{\upsilon^{\mathrm{del}}_\zeta} - 1)$ (not $\Delta$: the shifts $\Delta_o$) | [14](14_genetic-algorithm.md) |
| $D^{\max}$ | GA: longest delay in minutes, the delay of key 1 (not $D_S$: the start deviation) | [14](14_genetic-algorithm.md) |
| $\mathrm{ot}^{\mathrm{al}}_o$, $\mathrm{ot}^{\mathrm{al}}$ | overtime allowance of $o$ in the GA's decoder, $\operatorname{round}(\upsilon^{\mathrm{ot}}_o \overline{\mathrm{ot}})$; without index: the allowance of an overtime candidate $(t', o, m, p, \mathrm{ot}^{\mathrm{al}})$ of the dispatcher, $0 < \mathrm{ot}^{\mathrm{al}} \le \overline{\mathrm{ot}}$, which choosing the candidate sets as $\mathrm{ot}^{\mathrm{al}}_o$ ([15](15_mcts.md) uses the one level $\overline{\mathrm{ot}}$) (not $\mathrm{ot}_{z,\nu}$: CP-SAT's overtime per worker and day) | [14](14_genetic-algorithm.md), [11](11_dispatching-rules.md) |
| $\mathrm{pr}^{\mathrm{in}}$ | GA: probability of a key from the elite parent | [14](14_genetic-algorithm.md) |
| $N^{\mathrm{pop}}$, $N^{\mathrm{el}}$, $N^{\mathrm{mut}}$ | GA population size, elite chromosomes, mutants per generation | [14](14_genetic-algorithm.md) |
| $N^{\mathrm{pat}}$ | GA stagnation stop: generations without a better incumbent before the GA stops (`GaParams.patience`) | [14](14_genetic-algorithm.md) §3 |
| $\mathcal{U}$, $\vartheta$ | MCTS search tree; a node (the state after a prefix of decisions) (not $\omega$: the calendar origin) | [15](15_mcts.md) |
| $N^{\mathrm{it}}$, $N^{\mathrm{wid}}$, $N^{\mathrm{vis}}_\vartheta$ | MCTS iterations per decision, children per node, visits of node $\vartheta$ | [15](15_mcts.md) |
| $\bar f_\vartheta$, $f^{\min}$, $f^{\max}$ | mean rollout value through $\vartheta$; best and worst rollout value of the search (variants of the objective $f$) | [15](15_mcts.md) |
| $\beta$ | MCTS exploration weight of the UCB term (not $c$: the batch capacity $c_s$) | [15](15_mcts.md) |
| $\mathcal{C}_\zeta$ | eligible candidates of decision $\zeta$ (RL features) | [16](16_rl.md) |
| $\bar p$ | mean shortest processing time $\frac{1}{\lvert \mathcal{O} \rvert}\sum_o \underline{p}_o$, time unit of the RL features | [16](16_rl.md) |
| $\mathrm{ft}(c)$ | RL feature vector of candidate $c$ (not $\phi$: machine free time; not $x$: CP-SAT assignment) | [16](16_rl.md) |
| $t_c$, $t^0$ | start time of candidate $c$ (its first component) and the time of the decision $t^0 = \min_{c \in \mathcal{C}_\zeta} t_c$ | [16](16_rl.md) |
| $d_o$, $\mathrm{wr}^0_k$ | earliest due date of the orders $k(o)$ (a variant of $d_k$; RL feature due_slack); $\mathrm{wr}_k$ before any operation is scheduled. The RL features also use $\operatorname{succ}(o)$, registered in the $\operatorname{pred}$ row (`CompiledInstance.successors`) | [16](16_rl.md) |
| $\mathrm{sc}(c)$, $\Pr(c \mid \mathcal{C}_\zeta)$ | RL score of candidate $c$ and the policy, the softmax of the scores over $\mathcal{C}_\zeta$ (not $\pi$: a plan; not $P$: the precedence pairs) | [16](16_rl.md) |
| $N^{\mathrm{upd}}$, $N^{\mathrm{smp}}$, $\mathrm{adv}_j$ | RL gradient steps, sampled plans per instance, advantage $(\bar f - f_j)/\mathrm{sd}_f$ of plan $j$ with $\mathrm{sd}_f$ the standard deviation of the samples' values (not $A$: the arrival $A_k$; not $s$: a step) | [16](16_rl.md) |

## Correspondence to the sources

The sources use different symbols. Ours are kept because $J$ ("jobs") would clash with the MES term "Job", and $k$ is our order index. The operation index is $o$, not $i$ as in all three sources: $o \in \mathcal{O}$ reads as "operation", and the index is global over order, carrier and run operations rather than a position within one job. Only the set symbol follows [DP] ($\mathcal{O}$). [DP] = Dauzère-Pérès et al. (2024, p. 410), [K] = Kasapidis et al. (2021, pp. 4046–4049), [L] = Lunardi et al. (2020, pp. 4–5).

| Ours | [DP] | [K] | [L] | Meaning |
|---|---|---|---|---|
| $\mathcal{K}$, $k$ | $J$, $j$ | $J$, $u$ | (jobs only implicit) | orders / jobs |
| $\mathcal{O}$, $o$ | $\mathcal{O}$, $i$ | $\Omega$, $i$ | $V$, $i$ | operations |
| $\mathcal{O}_k$ | (route of $j$) | $O_u$ (incl. dummy ops) | — | operations of one order |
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
| (none) | $w_j$ [DP], [FM], [Pi] | job weight | not used yet; reserved: $w$ is neither the worker index nor the weekday (that is the day index $\nu$) |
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
| $\hat a^{\mathrm{pre}}_o$, $\hat a^{\mathrm{suf}}_o$, $\hat S^{\mathrm{suf}}_o$ | realized prefix and suffix length of $o$ (the planned $a^{\mathrm{pre}}_o$, $a^{\mathrm{suf}}_o$ scaled with $\varepsilon_o$, together at most $\hat p_o$); realized start of the suffix (removal) of $o$, after the machine part when its worker was busy (`SimState.suffix_start`) | [13](13_des.md), [22](22_scenarios.md) |
| $R_o$ | time at which $o$ is released and ready: planned start (or earlier, by an early offset), predecessors and machine predecessor done, release reached, and with workers, calendar and batches also the members ready and the workers free; $\hat S_o = R_o + \max(\Delta_o, 0)$ (not $r_k$: the release of the order; not $R$: a run) | [13](13_des.md) |
| $\mathcal{O}^{\mathrm{pl}}$ | operations with an assignment in a plan: the plan written as its set of operations (in the DES the current plan, the others are inert; in the plan metrics of [23](23_metrics.md) any plan of the history) | [13](13_des.md), [07](07_order-arrivals.md), [23](23_metrics.md) |
| $\operatorname{prev}(o)$ | operation planned directly before $o$ on $\bar m(o)$ | [13](13_des.md) |
| $\tilde C_o$ | expected completion of an operation running at snapshot time $t$: $\max(\hat S_o + p_{o,\bar m(o)}, t + 1)$; with a suffix not started $\max(\hat S_o + p_{o,\bar m(o)}, t + a^{\mathrm{suf}}_o)$; with a suffix started late at $\hat S^{\mathrm{suf}}_o$: $\max(\hat S_o + p_{o,\bar m(o)}, \hat S^{\mathrm{suf}}_o + a^{\mathrm{suf}}_o, t + 1)$ | [13](13_des.md) |
| $\operatorname{free}_z(t_1)$ | earliest $t_2 \ge t_1$ at which a share interval of the needed length is clear of the frozen part of worker $z$ and inside one day's shift window | [04](04_workers.md) |
| $\mathcal{O}^{\mathrm{rm}}_t$, $\operatorname{free}_{z,o}(t_1)$ | running operations with a suffix (removal) not started at $t$, one per batch, in the plan's order of removal starts; $\operatorname{free}_z$ also clear of the removals before $o$ in that order that the plan gives to $z$ (C7$^o$) | [04](04_workers.md) |
| $\operatorname{free}^{\mathrm{br}}_z(t_1)$ | the same for a break of length $p^{\mathrm{br}}$: clear of $z$'s started shares and pending removals (at their forced times), no shift window (C14$^f$) | [04](04_workers.md) |
| $\varepsilon_o$ | disturbance factor of $o$ (realized / planned processing time before rounding) | [22](22_scenarios.md) |
| $\sigma$ | standard deviation of $\ln \varepsilon_o$ | [22](22_scenarios.md) |
| $\bar\varepsilon$, $\mathrm{util}^{\mathrm{tgt}}$, $\mathrm{util}^{0}$ | mean disturbance factor; target and undisturbed utilization of the bottleneck ($\bar\varepsilon = \mathrm{util}^{\mathrm{tgt}} / \mathrm{util}^{0}$) | [22](22_scenarios.md) |
| $\Delta_o$ | start offset of $o$ in minutes (< 0 early, > 0 late) | [22](22_scenarios.md) |
| $q$, $\Delta^{-}_{\max}$, $\Delta^{+}_{\max}$ | probability of no start offset; maximum early and late offset (offset family $\Delta_o$; not $a$, $b$: prefix/suffix and carrier) | [22](22_scenarios.md) |
| $t$ | current time / rescheduling point | [05](05_rescheduling-frozen-part.md) |
| $\bar C_o$ | completion of $o$ in the current plan | [05](05_rescheduling-frozen-part.md) |
| $\bar S'_o$, $\bar C'_o$, $\bar x'_{o,m}$ | start and completion of $o$ and its assignment to $m$ (the indicator $x_{o,m}$ of that plan) in the repaired plan; at an arrival (no repair) the current plan | [05](05_rescheduling-frozen-part.md) |
| $\operatorname{bl}(o)$, $\operatorname{bl}(\eta)$ | blockers of $o$: predecessors and $\operatorname{prev}(o)$ (upright like $\operatorname{prev}$; not $B$: the carriers $\mathcal{B}$); of a share $\eta$: the share planned directly before it on its worker (another operation's) and the nearest earlier one of an operation not started | [05](05_rescheduling-frozen-part.md) |
| $E_{o'}$, $E_{\eta}$, $E_o$ | known end of blocker $o'$ (or blocker share $\eta$) at time $t$ (realized, expected or repaired); $E_o$ the same for an operation $o$ frozen or running in a snapshot, a constant of the CP-SAT model ([12](12_cp-sat.md) §7) and part of the horizon $H_t$ ([06](06_due-dates.md) §4) | [05](05_rescheduling-frozen-part.md), [12](12_cp-sat.md) |
| $\beta_o$, $\beta'_o$ | old and new block of $o$ in the shift repair | [05](05_rescheduling-frozen-part.md) |
| $t^{\mathrm{fr}}$, $\mathcal{O}^{\mathrm{fr}}_t$ | end of the frozen horizon, $t^{\mathrm{fr}} \ge t$, a parameter set by the rescheduling policy (settings `day`: the same minute of the day as $t$ on the next working day; `half_shift`: the earlier of $t + 285$ min and the shift end, at least 30 minutes, $t$ outside the regular shift); operations it fixes (C7$^h$) | [05](05_rescheduling-frozen-part.md) |
| $d^{\mathrm{pr}}_k$, $\mathcal{K}^{\mathrm{pr}}$, $T^{\mathrm{pr}}$ | promised shipping cutoff of order $k$ (from the first plan holding it, then fixed); real orders with a promise, with or without a due date, no phantoms (not a subset of $\mathcal{K}^d$); promise tardiness (O8) | [05](05_rescheduling-frozen-part.md) |
| $T^{\mathrm{ph}}$ | phantom tardiness, $\sum_{k \in \mathcal{K}^{\mathrm{ph}}} T_k$: the level of the lexicographic objective with phantoms right below $T^{\mathrm{pr}}$ | [05](05_rescheduling-frozen-part.md), [06](06_due-dates.md) |
| $\bar S^A_o$, $\bar C^A_o$ | start and completion of $o$ in the anchor: the plan of the last complete rescheduling, at first the start plan | [05](05_rescheduling-frozen-part.md) |
| $\Delta C$, $\Delta S$, $\Delta S_{\mathrm{mean}}$ | deviation of the projected makespan, largest and mean start deviation (over the operations not started) of the repaired plan from the anchor | [05](05_rescheduling-frozen-part.md) |
| $N$ | set of operations not started at $t$ (domain of $\Delta S$, $\Delta S_{\mathrm{mean}}$; not $\mathcal{N}$: the normal distribution in [22](22_scenarios.md)) | [05](05_rescheduling-frozen-part.md) |
| $\Delta E$, $\delta_E$ | earliness $\max_{o:\ \hat C_o = t} (\bar C_o - \hat C_o)$ of the operations completed at $t$ against the current plan; its threshold for the early-finish trigger (with tardiness or overtime $> 0$) | [05](05_rescheduling-frozen-part.md) |
| $\Delta S^{\mathrm{wk}}$, $\delta^{\mathrm{wk}}_S$, $\Delta S^{\mathrm{off}}$, $\delta^{\mathrm{off}}_S$, $\operatorname{wk}(t_1, t_2)$, $\operatorname{off}(o)$ | largest start deviation from the anchor in shift minutes; its threshold; largest loss of off-shift minutes of an operation with an unattended part; its threshold; shift minutes of $[t_1, t_2)$ on working days; off-shift minutes of $o$ (0 if a share spans it whole) | [05](05_rescheduling-frozen-part.md) |
| $\operatorname{fit}_o(\beta_o)$ | earliest start from the old block $\beta_o$ at which every share of $o$ lies in a working day's shift window and outside its worker's break (`fit`; shift repair with a calendar, an operation is tight if $\bar S_o = \operatorname{fit}_o(\beta_o)$) | [05](05_rescheduling-frozen-part.md) |
| $\Delta\mathrm{buf}$, $\delta_{\mathrm{buf}}$ | largest growth of the buffer shortfall $\mathrm{sh}_k$ (O7) from the anchor to the repaired plan over the orders on time; its threshold ($\mathrm{buf}$ the buffer of [04](04_workers.md), (O7)) | [05](05_rescheduling-frozen-part.md) |
| $\Delta T$, $\delta_T$ | largest growth of an order's missed shipping cutoffs $T_k$ from the anchor to the repaired plan; its threshold | [05](05_rescheduling-frozen-part.md) |
| $\delta_C$, $\delta_S$, $\delta_{S,\mathrm{mean}}$ | thresholds for $\lvert \Delta C \rvert$, $\Delta S$ and $\Delta S_{\mathrm{mean}}$ that trigger a complete rescheduling | [05](05_rescheduling-frozen-part.md) |
| $\Delta f$, $\delta_f$ | deviation of the planner's objective $f$ of the repaired plan from the anchor; its threshold | [05](05_rescheduling-frozen-part.md) |
| $\delta_t$, $t_A$ | period of the safety net (a threshold on $t - t_A$, family $\delta$; not $\tau$: the carrier kind); time of the anchor (last complete rescheduling, 0 for the start plan) | [05](05_rescheduling-frozen-part.md) |
| $\mathrm{tol}^{\mathrm{ot}}$ | minutes by which the repair may extend a worker's planned overtime of a day ($e_{z,\nu} > h^{\mathrm{E}}$), at most up to $h^{\mathrm{E}} + \overline{\mathrm{ot}}$; no overtime on a day without (not $\delta$: the trigger thresholds) | [05](05_rescheduling-frozen-part.md) |
| $\bar C^{\text{new}}_o$ | completion of $o$ in the plan proposed by a complete rescheduling | [05](05_rescheduling-frozen-part.md) |
| $m^0(o)$, $S^0_o$ | machine and start of $o$ in the start plan of a run | [23](23_metrics.md) |
| $\hat C_k$ | realized completion of order $k$: $\max_{o \in \mathcal{O}_k} \hat C_o$ | [23](23_metrics.md) |
| $\bar F$ | mean flow time of the orders | [23](23_metrics.md) |
| $D_S$, $N^{\mathrm{mc}}$ | mean absolute start deviation (deviation $D$ as in Wu et al., 1993); number of machine changes against the start plan (a count, family $N$; the superscript mc: machine changes) | [23](23_metrics.md) |
| $\mathcal{O}^{\mathrm{near}}_t$, $\mathcal{O}^{\mathrm{chg}}_t$ | operations not started at a complete rescheduling at $t$ and planned to start before $t^{\mathrm{fr}}$ in the plan it replaces; those of them whose machine, start or worker it changes | [23](23_metrics.md) |
| $N^{\mathrm{rep}}$, $N^{\mathrm{res}}$ | numbers of repairs that changed the plan (rep) and of complete reschedulings (res) in a run (a third count $N_A$, accepted complete reschedulings, was removed on 2026-11-28 with the change budget, see Historical symbols) | [23](23_metrics.md) |
| $\bar C_k$, $\mathcal{K}^{\mathrm{pl}}$, $N^{\mathrm{res},\mathrm{wall}}$ | planned completion of order $k$, $\max_{o \in \mathcal{O}_k \cap \mathcal{O}^{\mathrm{pl}}} \bar C_o$; orders with operations in the plan $\mathcal{O}^{\mathrm{pl}}$; complete reschedulings stopped by the wall clock | [23](23_metrics.md) |
| $\bar F^{\mathrm{acc}}$, $N^{\mathrm{res},\mathrm{arr}}$ | mean lead time from the acceptance; complete reschedulings triggered by an arrival | [23](23_metrics.md) |
| $p^{\mathrm{avg}}_o$ | average processing time of $o$ over $M_o$ | [06](06_due-dates.md) |
| $\Lambda_k$ | longest path through order $k$ with weights $p^{\mathrm{avg}}_o$ (shortest lead time without waiting) | [06](06_due-dates.md) |
| $\mathrm{DDT}_k$ | due-date tightness of order $k$ (Li et al., 2026: factor DDT) | [06](06_due-dates.md) |
| $C^{\mathrm{ref}}_k$ | completion of order $k$ in the reference plan used to set due dates | [06](06_due-dates.md) |
| $L_k$, $T_k$, $U_k$ | lateness $C_k - d_k$, tardiness $\max(L_k, 0)$, unit penalty $[C_k > d_k]$ of order $k$; with a work calendar (O1') $T_k$ counts the missed shipping cutoffs, in days instead of minutes | [06](06_due-dates.md) |
| $\mathcal{K}^d \subseteq \mathcal{K}$ | orders with a due date | [06](06_due-dates.md) |
| $\operatorname{spr}(f)$, $\theta_i$ | spread of objective $f$ (bound on the value difference of two solutions of one model); weight of level $i$ in a lexicographic objective (Pinedo, 2022: $\theta$ weights of objectives) | [06](06_due-dates.md) |
| $C^{\mathrm{act}}_{\max}$ | activity clock at the end of a plan: regular shift windows plus, per gap, the time until the last end of an operation running in it ((O6)) | [04](04_workers.md) |
| $\mathrm{gap}_\iota = [\underline{\mathrm{gap}}_\iota, \overline{\mathrm{gap}}_\iota)$, $\iota$ | gaps between the regular shift windows (nights, weekends), gap index (not $g$: the slot machine choice $g_{j,m}$; not $G$: the runs $G_R$) | [04](04_workers.md) |
| $\theta_O$, $\mathrm{num}$, $\mathrm{den}$ | weight of the overtime in level 1 of the worker objective: days of tardiness per minute of overtime, $\ge 0$, required (not $w_O$: $w$ is the literature's job weight); in code the fraction $\theta_O = \mathrm{num}/\mathrm{den}$ of integers, which scale level 1 to $\mathrm{den} \sum_k T_k + \mathrm{num} \sum \mathrm{ot}$ (upright, one name each; also in the spread of [06](06_due-dates.md) §4) | [04](04_workers.md) |
| $\kappa_O$, $\kappa_S$, $\kappa_C$, $f^{\mathrm{w}}$, $\mathcal{K}^r$ | integer weights $\ge 0$ of overtime, cutoff-buffer shortfall and total completion $\sum_k C_k$ in the weighted last level $f^{\mathrm{w}}$ ((O9); $\mathcal{K}^r$ also in (O11), (O12)); real orders with a due date (not $\theta$: the level weights $\theta_i$ and $\theta_O$; not $w$: the job weight) | [06](06_due-dates.md) |
| $\mathrm{buf}$, $d^{\mathrm{ship}}_k$, $\mathrm{sh}_k$, $f^{\mathrm{sl}}$ | buffer before the cutoff (minutes, $< 1440$); cutoff order $k$ ships with, $\max(d_k, \min\big(\Gamma \cap [C_k, \infty)\big))$ (a variant of $d_k$); shortfall $\max(0, \mathrm{buf} - (d^{\mathrm{ship}}_k - C_k))$; cutoff slack $\sum_k \mathrm{sh}_k$ ((O7)) | [04](04_workers.md) |
| $f$, $f_1, f_2, f_3$, $f_i^*$ | the planner's objective $f$ (value of a plan; for a lexicographic objective the vector of its levels); levels $f_1, f_2, \dots$ in lexicographic order (worker objective: (O4)–(O6)); optimal value of level $i$ proven by CP-SAT, the bound $f_i \le f_i^*$ for the levels below ([12](12_cp-sat.md) §7c) | [04](04_workers.md), [06](06_due-dates.md) |
| $H_0$, $H_t$, $H$, $H^{\mathrm{cal}}$ | horizons: static ($r_{\max}$ plus every operation on its slowest machine), of a model from a snapshot at $t$, the bound on $H_t - t$ used by the spreads ($= H_0$ without workers or calendar), and that bound with workers and a calendar (since 2026-11-10 the serial-plan bound $r_{\max} + \max_o \max_m p_{o,m} + 8 \cdot 1440 + \max_{\nu \in \{0, \dots, 6\}} L_\nu$ of [06](06_due-dates.md) §4, $L_\nu$ local to 06; before, $H_0$ plus three days per operation with a worker share); upper case, unlike the clock times $h^{\mathrm{S}}$, $h^{\mathrm{E}}$ | [06](06_due-dates.md), [12](12_cp-sat.md) |

## Historical symbols

Removed from the model on 2026-11-28 (protocol (139)); they appear only in historical remarks and old results of [05](05_rescheduling-frozen-part.md), [12](12_cp-sat.md), [14](14_genetic-algorithm.md) and [23](23_metrics.md). Not live: do not reuse the letters without a decision.

- $\kappa$: change budget, the bound on $\chi$ per rescheduling. The live weights $\kappa_O$, $\kappa_S$, $\kappa_C$ of (O9) ([06](06_due-dates.md); the bare $\kappa$ in the text of [06](06_due-dates.md) and [12](12_cp-sat.md) §7c means these weights) are other quantities.
- $\chi$: number of changed machine assignments of a new plan, compared with $\kappa$.
- $N_A$: number of accepted complete reschedulings (with the budget; the live counts are $N^{\mathrm{rep}}$, $N^{\mathrm{res}}$).
