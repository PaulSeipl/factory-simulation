# 33 Interface to order release (nesting, forecast, reserve)

Scope note (2026-11-16). Records where the arrival forecast and the capacity reserve of the advisor's vision belong
in the model, what the literature in the library says about it, and what is in and out of scope. **Implemented:
step A, the open-loop quota (N4), §5 (2026-11-17); the norm (N5) and phantoms (N6); the capacity signal from the
plan (N1) as rule (N7), 2026-12-01, closed the same day as explored, not pursued (§6; code and tests stay). The norm
(N5) is not used in the main experiments either: release "bind all" (user 2026-12-03, §6).** It refines the entries "Interface to nesting by capacities" and "Arrival forecast" of
[32](32_target-data-model.md) §2.

## 1. Prose description

**Real process.** Designed orders wait in a queue until nesting binds them to carriers ([07](07_order-arrivals.md)
§1). Nesting receives the free mill time and print time (and the free plate sets, ignored here: there are enough
today, user 2026-11-16) and binds only what fits. Orders it does not bind stay in the queue and take part in the
next nesting with their due date unchanged.

**Vision of the advisor (user 2026-11-13, 2026-11-16).** A routine: one print per day, post-processing of a print
takes almost three days (a *cycle*), a new cycle starts every day. Day 1 of a cycle prints the secondary parts and
mills the primary parts; day 2 mills the secondary parts, with QM and rework; day 3 finishes. If too many orders
are bound on one day, the mill is filled by their secondary parts on the next day, nesting finds no mill time for a
new print, the next print comes a day later and is large again. To prevent this, capacity of the next day is
reserved for the orders expected then. The expected numbers are a forecast given by Fidentis (MES or elsewhere),
not computed by the planning tool.

**Where it belongs.** In the terms of workload control (WLC) the nesting queue is the pool of unreleased jobs (the WLC term; here: orders) and
nesting is the job release function: WLC "buffer[s] the shop floor against external dynamics by creating a pool of
unreleased jobs", and workload norms should make the queues on the shop floor stationary (Land & Gaalman 1996,
p. 535). For make-to-order companies the pre-shop pool is meant to make the shop floor "independent of variations
in the incoming order stream" (Stevenson et al. 2005, PDF p. 10). The forecast and the reserve are therefore
parameters of the **release rule**, one level above the planning tool of this thesis, which schedules what has
been released. The planning tool is involved in one place only: the free capacity handed to nesting is read from
its current plan.

**Decision (user 2026-11-16).** The interface is documented here and in the modeling chapter of the thesis as an
external input with its goal (level the load, daily cycle). The planning tool does not form carriers. Forms of
influence that keep the model are listed in §6.

## 2. Sets, parameters, variables

New symbols, registered in [notation.md](notation.md). The table lists the symbols of the scope note (N1)–(N3); the
symbols of (N4)–(N7) ($Q^{\mathrm{nest}}_\nu$, $n^{\mathrm{def}}$, $\overline{\mathrm{cap}}$, $\mathrm{wip}$,
$n^{\mathrm{win}}$, $\tilde\mu$, $\psi^{\mathrm{def}}$, $M^{\mathrm{gate}}$, $M^{\mathrm{prt}}$, $n^{\mathrm{ph}}$, $n^{\mathrm{cut}}$, $S^{\mathrm{al}}$,
$C^{\mathrm{al}}$, $p^{\mathrm{tail}}$, $d^{\mathrm{ph}}$ and others) are defined inline in §3. The symbols below are quantities of the
scope note and have no code name; the code has only the window forms $\mathrm{rem}(\gamma)$, $\mathrm{res}(\gamma)$ of
(N7) (`Nesting._signal`), taken for the gated machines and the window instead of a resource $m$ and a day $\nu$, and
$\overline{\mathrm{cap}}$ (`ReleaseNorm.capacity_per_day`).

| Symbol | Meaning |
|---|---|
| $\mathrm{cap}_{m,\nu}$ | capacity of resource $m$ (mill, printer) on day $\nu$, in minutes |
| $\mathrm{rem}_{m,\nu}(t)$ | remaining capacity at $t$: $\mathrm{cap}_{m,\nu}$ minus the time of the frozen and planned operations of the current plan on $m$ on day $\nu$ |
| $\mathrm{res}_{m,\nu}$ | reserve on $m$ and day $\nu$ for orders expected but not yet bound; external input (Fidentis) |
| $N^{\mathrm{nest}}_\nu$ | number of orders nesting binds on day $\nu$ (toy model, §3) |
| $\psi^{\mathrm{I}}$, $\psi^{\mathrm{II}}$ | mill time one order needs on day 1 of its cycle (primary parts) and on day 2 (secondary parts, QM, rework) (toy model) |

The forecast itself is the mean number of orders per weekday, $\mu(\nu)$ of [07](07_order-arrivals.md) §3a (periodic in the day index $\nu$ with period 7).

## 3. Rules (not plan constraints)

(N1) Capacity signal. At a nesting time $t \in \Gamma^{\mathrm{nest}}$ nesting may use on resource $m$ and day $\nu$
at most the remaining capacity minus the reserve:
$$\max\bigl(0,\ \mathrm{rem}_{m,\nu}(t) - \mathrm{res}_{m,\nu}\bigr)$$
For printers the signal has to be free gaps, not a total per day ([32](32_target-data-model.md) §2).

**Toy model of the cycle (own derivation).** One mill with capacity $\mathrm{cap}$ per day, identical orders,
deterministic times, a queue that is never empty. Day $\nu$ carries the primary parts of the orders bound that day
and the secondary parts of the orders bound the day before:

(N2) $$\psi^{\mathrm{I}} N^{\mathrm{nest}}_\nu + \psi^{\mathrm{II}} N^{\mathrm{nest}}_{\nu-1} \le \mathrm{cap}$$

If nesting binds greedily, (N2) holds with equality, with the balance point
$N^{*} = \mathrm{cap} / (\psi^{\mathrm{I}} + \psi^{\mathrm{II}})$, and a deviation from it is multiplied by
$-\psi^{\mathrm{II}} / \psi^{\mathrm{I}}$ from one day to the next. For $\psi^{\mathrm{II}} > \psi^{\mathrm{I}}$
(the case at the company: secondary milling includes QM and rework, user 2026-11-16) the deviation alternates in
sign and grows: a large day, a small day, a larger day, a day without a print. Example $\mathrm{cap} = 18$,
$\psi^{\mathrm{I}} = 1$, $\psi^{\mathrm{II}} = 2$, start at 7: $7, 4, 10, 0, 18$. With $\psi^{\mathrm{I}} = 2$,
$\psi^{\mathrm{II}} = 1$: $7, 5.5, 6.25, 5.875 \to 6$.

(N3) Reserve for the next day. Binding on day $\nu$ must leave the primary milling of the $\mu$ orders expected on
day $\nu + 1$:
$$\psi^{\mathrm{II}} N^{\mathrm{nest}}_\nu + \psi^{\mathrm{I}} \mu \le \mathrm{cap}$$
With $\mu = N^{*}$ this gives $N^{\mathrm{nest}}_\nu \le N^{*}$: the reserve from a forecast and a fixed daily quota
are the same rule in the stationary case; the forecast version adapts when $\mu$ differs by weekday. (N3) is (N1)
with $\mathrm{res} = \psi^{\mathrm{I}} \mu$ on the mill of the next day.

The toy model shows the mechanism, not the size of the effect: one mill, two days, no workers, no rework rounds,
no disturbances.

(N4) Release rule (step A, 2026-11-17, own). The size of an order is $n_k$, the number of its counted parts
(`counted_type`, by default the primary part; the dental case counts telescopes, `carrier_generator.py`), and a
telescope is one such unit ([21](21_instance-generator.md)). At a nesting time $\gamma \in \Gamma^{\mathrm{nest}}$ (the
$t$ of (N1)) with the next nesting time $\gamma'$, the
pool $\mathcal{P}(\gamma)$ (accepted at or before $\gamma$, not yet bound) is taken in nesting order (due date, then
acceptance, then index) and an order $k$ is bound if

- **timing:** $d_k \le \gamma'$ (it cannot wait: at $\gamma'$ it would arrive at or after its due date), or
- **balancing:** the load bound so far (forced orders first) plus $n_k$ stays within the budget
  $Q^{\mathrm{nest}}_\nu \cdot n^{\mathrm{def}}$ telescopes: $Q^{\mathrm{nest}}_\nu$ default orders on the day $\nu = \operatorname{day}(\gamma)$
  of $\gamma$ (periodic with period 7: one value per weekday), a default order having $n^{\mathrm{def}} = 4$ telescopes (user 2026-11-17: the quota is in orders,
  counted as default orders, so an order of 8 telescopes counts as two), or
- **large order:** $n_k$ exceeds the whole budget and $k$ alone has the earliest due date of the orders not forced;
  it is bound and takes the whole budget (no balancing after it; user 2026-11-17), or
- **starvation:** nothing else is bound and $k$ is the first order of the pool, so a non-empty pool never waits.

An order that does not fit is skipped and a smaller later one may take its place (user 2026-11-17); a large order
lets orders with the same due date go first and is bound once it is alone at the front. The tension between timing and balancing is the one Land &
Gaalman (1996, `ZNV6S3HF`, p. 535) name for the release function. The budget is external (Fidentis, e.g. the free
capacity minus the reserve (N1), here a fixed number per weekday, set by Fidentis or by the experiment, user); the
load unit of (N4) is the size of an order in telescopes, in step A and in step B (`release` takes the load per order as a function; `Nesting.bind` passes `self.size[o.id]`, `control/nesting.py`; the minute budget of (N5) is converted, see there).

(N5) Budget against the work still to be milled (decided by the user 2026-11-18, own formulation; implemented
in step B3, `Nesting.budget`, §5). The workload norm is the average daily mill capacity times a window, and the work counted against it
is what the shop floor still has to mill; part of the norm is held back for the orders forecast for the next
nesting day:
$$\text{budget}(\gamma) = n^{\mathrm{win}}\,\overline{\mathrm{cap}}_{\mathrm{mill}} - \mathrm{wip}_{\mathrm{mill}}(\gamma)
  - \tilde\mu(\nu')\,\psi^{\mathrm{def}}$$
with $\overline{\mathrm{cap}}_{\mathrm{mill}}$ the mill capacity of a month divided by its working days (advisor; the
code averages the working days of four weeks, `average_daily_capacity(weeks=4)`;
a day's capacity from shift start to the last start at shift end + max overtime plus the longest mill operation,
capped at the next shift start, user 2026-11-18), $n^{\mathrm{win}}$ the window in working days,
$\mathrm{wip}_{\mathrm{mill}}(\gamma)$ the mill minutes of all bound orders not yet processed (planned durations; a
running operation with its expected remainder; from the snapshot, no planner needed), $\tilde\mu(\nu')$ the forecast
number of orders for the day $\nu' = \operatorname{day}(\gamma')$ of the next nesting day (Fidentis, may differ from the true rate $\mu$) and
$\psi^{\mathrm{def}}$ the mill minutes of a default order. The load of an order in (N4) is its size in telescopes, not its mill minutes (user decision 2026-12-08: the text follows the code): `Nesting.bind` passes `self.size[o.id]` to `release`, and `Nesting.budget` converts the minute budget above to telescopes at $\psi^{\mathrm{def}} / n^{\mathrm{def}}$ minutes per telescope (`default_load / quota_size`). This is a linear approximation: the fixed per-order portions of the milling do not scale with the size, so a small order counts lighter and a large one heavier in telescopes than in mill minutes. Reason: the unit telescopes was chosen in step A because the mill and print load scale with telescopes (protocol 2026-11-17 (61), decided by Claude, the unit put back to the user); why step B converts the minute budget instead of passing mill minutes as the load: reason not recorded. The reserve is
only for orders not yet arrived: when they arrive they count in $\mathrm{wip}$ instead. Closed loop on the actual
load (workload control, Land & Gaalman 1996, p. 535: norms meant to keep the shop-floor queues stationary;
whether they define the load as released, unfinished work is **[uncertain]**, not checked in the text). Arrivals
then depend on the realized run, so the hindsight comparison does not apply. The window $n^{\mathrm{win}}$ is a
required parameter of the norm (`window_days`); the decision runs of (N5) use 3 working days (§6); (N7) uses 5. The
printer is handled in (N7) as a yes/no gap, workers as metrics only (user). The reserve lasts one nesting interval: at the next nesting the
forecast is replaced by the orders actually in the pool, so if fewer came, the waiting ones are bound then (nesting
is daily, nothing binds in between); the planner never leaves capacity idle for the reserve, since it plans only
real orders.

**Variant with phantom orders (proposed by the user 2026-11-18; implemented in a different design as (N6),
2026-11-26, see below):** the reserve as forecast orders (order kind
FORECAST, [32](32_target-data-model.md) §2) with release on the next nesting day, planned by the planning tool and
never executed; the budget is then the free mill time in the plan within the window, so it knows *when* the mill
is free, not only how much. At the next nesting the phantoms are replaced by the real orders and the plan is
rescheduled completely (as at every arrival), so slots of phantoms that did not come are refilled. Phantoms hold
capacity in the plan, so real orders are planned around slots that may stay empty until the next rescheduling;
that is their purpose (user). Their release is the next nesting time, at which they are replaced (user), so the DES
never reaches a phantom's release and never starts one. A phantom needs its own default carriers; a model feature
with the full Definition of Done (format, metrics without them; (N6) took another route). **Order (user
2026-11-18): the norm (N5) first, phantoms later, both as compared variants** (done: (N5) 2026-11-18, (N6) 2026-11-26). Own assessment: more precise in an undisturbed plan, but the
precision is in a plan that changes with every disturbance, while the aggregate norm (N5) is what workload control
uses **[uncertain]**, not checked in the library.

**(N6) Phantoms in the plan (implemented 2026-11-26, user decisions of that day; own formulation).** Unlike the
variant above, phantoms are no feature of the instance format: the planning tool adds them before each complete
rescheduling and removes them from the plan it hands to the factory, so the DES, the checker and the format are
unchanged (deviation from the Definition of Done planned above, justified because a phantom never reaches the
factory). At a rescheduling at $t$ the phantoms are the orders forecast for the next $n^{\mathrm{ph}}$ nesting times
$\gamma \in \Gamma^{\mathrm{nest}}$, $\gamma > t$: on the day $\nu = \operatorname{day}(\gamma)$ of $\gamma$ the sizes $\tilde n_\nu$ (periodic with period 7; Fidentis; not the
real future orders, which the planning tool does not know), accepted at shift start of that day, $A_k = r_k = \gamma$,
due date $d_k$ the $n^{\mathrm{due}}$-th cutoff after the acceptance. Each phantom day is nested on its own with the
generator's nesting ([21](21_instance-generator.md) §4a): its own plates and print run, never mixed with real
carriers (user). To keep the model small (user's choice of levers, 2026-11-26):

1. **No s-batch operations:** every operation of an s-batch step is removed and its successors take its
   predecessors (the s-batch slots of [12](12_cp-sat.md) §6 grow quadratically; here the first primary step
   `data_prep_pri` is an s-batch step, so cutting at the first one would remove the primary milling).
2. **Truncation:** let $S^{\mathrm{al}}_o$, $C^{\mathrm{al}}_k$ be the plan of the phantom day alone (rule SPT + ECT,
   empty shop, full route) and $t^{\mathrm{cut}}$ the shift start $n^{\mathrm{cut}}$ working days after the day of $t$.
   A phantom keeps the remaining operations with $S^{\mathrm{al}}_o < t^{\mathrm{cut}}$; a carrier chain keeps its
   forming operation and at least one more, its last kept operation becomes the separating one (V14); a day whose
   forming operations start after $t^{\mathrm{cut}}$ is left out.
   **Variant "loaded"** (user 2026-11-26, to compare with the empty shop): $S^{\mathrm{al}}_o$, $C^{\mathrm{al}}_k$ are
   read from one rule plan per rescheduling of the real orders from the snapshot together with every phantom day
   with its full route, so a phantom waits behind the work in progress and the earlier phantoms. The empty shop
   underestimates this: a phantom day alone ends about 2 days after its nesting, so with
   $n^{\mathrm{cut}} = 5$ only the last phantom day was cut (user: the floor is blocked by the next phantoms). The
   rule plan is worse than CP-SAT's, so it cuts rather more and moves due dates rather earlier: phantoms reserve
   too early rather than too late.
3. **Rest as due-date shift:** with $C^{\mathrm{kept}}_k$ the latest end of a kept operation of $k$ in the plan alone,
   the rest $p^{\mathrm{tail}}_k = C^{\mathrm{al}}_k - C^{\mathrm{kept}}_k$ is a lower bound on the time still needed,
   and the phantom's due date is
   $$d^{\mathrm{ph}}_k = \min\{c \in \text{cutoffs} : c \ge \max(d_k - p^{\mathrm{tail}}_k,\ r_k)\}$$
   i.e. the rest acts as a time lag after the kept part without being a model element. The rounding (a due date
   must be a cutoff, V11) is lenient by less than a day: the lag would shift every counted cutoff, the rounding
   only the first. The floor $r_k$ (release) keeps V10 ($d_k \ge r_k$): in a loaded shop the rest can exceed
   $d_k - r_k$, and the phantom is then late from its first cutoff on (smoke run 2026-11-30, load 95 %).
4. **Symmetry:** two carriers of one phantom day with the same operations, durations and due dates, and two
   phantom orders on the same carriers, are interchangeable; the first operation of the lower-numbered one starts
   first, $S_a \le S_b$. Plates swapped together with their orders keep the order within each plate, so both
   kinds of constraint hold in a mirror image of every plan.
5. **Hint:** the current plan of the real orders alone; all phantoms are placed by the hint completion of
   [12](12_cp-sat.md) §6 (the GA: ranked last in the encoding). Until 2026-11-30 the phantoms of the last plan
   were hinted as they were (they keep their IDs). The shift repair moves only the real orders, so after a
   disturbance the shifted real operations overlapped the old phantom slots on machines (C9) and workers (C12)
   and the hint completion was INFEASIBLE; in the CP-SAT smoke run at 95 % load 12 of 81 triggered calls then
   found no plan within the short limit (FALLBACK). Repairing the combined plan does not help: its order per
   machine and worker, read from the overlapping start times, contains cycles or keeps a phantom operation inside
   a real run (protocol (145)).

**(N7) Capacity signal from the plan (implements (N1); user decisions 2026-12-01, own formulation; status:
explored, not pursued, user 2026-12-01, §6).** A variant
next to the norm (N5), which stays the planner-independent reference (user 2026-11-30). At a nesting time
$\gamma \in \Gamma^{\mathrm{nest}}$ with the next one $\gamma'$ nesting reads, from the plan the factory executes
at $\gamma$ (the last complete rescheduling, repaired since; frozen operations at their realized or expected
times), the window $\mathrm{win}_\gamma = [\mathrm{ws}_\gamma, \mathrm{we}_\gamma)$ from the shift start of the day of
$\gamma$ to the shift start $n^{\mathrm{win}}$ working days later, and with $|[S_o, C_o) \cap \mathrm{win}_\gamma|$ the
minutes of operation $o$ inside the window, with $M^{\mathrm{gate}}$ the gated machines, the mills
(`ReleaseNorm.machines`):
$$\mathrm{rem}(\gamma) = n^{\mathrm{win}}\,\overline{\mathrm{cap}} - \sum_{o \text{ real, on } M^{\mathrm{gate}}}
  |[S_o, C_o) \cap \mathrm{win}_\gamma|$$
$$\mathrm{res}(\gamma) = \begin{cases}
  \sum_{o \in \mathcal{O}^{\mathrm{ph}}_{>\gamma} \text{ on } M^{\mathrm{gate}}} |[S_o, C_o) \cap \mathrm{win}_\gamma|
    & \text{with phantoms (N6)} \\
  \psi^{\mathrm{def}} \sum_{\gamma'' \in \Gamma^{\mathrm{nest}} \cap (\gamma, \mathrm{we}_\gamma)} \tilde\mu(\operatorname{day}(\gamma''))
    & \text{otherwise}
\end{cases}$$
with $\mathcal{O}^{\mathrm{ph}}_{>\gamma}$ the operations of the phantoms of nesting times after $\gamma$ in the
last plan: the phantoms of $\gamma$ itself are being replaced by the real orders nesting binds now and would count
twice (user). The budget of (N4) in telescopes is
$$\text{budget}(\gamma) = \frac{\mathrm{rem}(\gamma) - \mathrm{res}(\gamma)}{\psi^{\mathrm{def}} / n^{\mathrm{def}}}
  \quad\text{if a print run fits, else } \min(\cdot, 0)$$
with the capacity $(n^{\mathrm{win}}\overline{\mathrm{cap}} - \mathrm{res}(\gamma)) / (\psi^{\mathrm{def}} / n^{\mathrm{def}})$.
A print run fits if some printer $m \in M^{\mathrm{prt}}$ (the printers, `ReleaseNorm.printers`) has no real or later phantom operation in
$[t_1, t_1 + p^{\mathrm{prt}})$ for some $t_1 \in [\gamma, \gamma')$ that lies within a working day's shift
$[h^{\mathrm{S}}, h^{\mathrm{E}})$ of [04](04_workers.md) (a worker sets the print up; user 2026-12-01), with $p^{\mathrm{prt}}$ the print run of one
default order ((N1): for printers the signal is a gap, not a sum; user: a yes/no gap). Nesting then binds by
(N4) unchanged (timing override, overtaking, large order; user), so the arms differ only in the budget.
Parameters (user 2026-12-01): $n^{\mathrm{win}} = 5$ working days (the due window, $n^{\mathrm{due}} = 5$, and the
phantom horizon $n^{\mathrm{cut}} = 5$; the 2 days of (N5) came from the norm); without phantoms the reserve holds
every forecast nesting day in the window, i.e. four; the plan's nominal durations as they are (no correction for
the realized factor, as (N5)).

## 4. Objective function

Not affected by (N1)–(N5), (N7). With phantoms (N6), user 2026-11-26 (`objectives.phantom_objective(buffer,
is_phantom, promises)`): lexicographically
$$\Bigl(\sum_{k \in \mathcal{K}^d \setminus \mathcal{K}^{\mathrm{ph}}} T_k,\ \bigl[T^{\mathrm{pr}}\bigr],\
  \sum_{k \in \mathcal{K}^{\mathrm{ph}}} T_k,\
  \mathrm{OT},\ \sum_{k \in \mathcal{K}^d \setminus \mathcal{K}^{\mathrm{ph}}} sh_k\Bigr)$$
with $T_k$ the missed cutoffs ([04](04_workers.md)), for a phantom against $d^{\mathrm{ph}}_k$, OT the overtime
and $sh_k$ the shortfall of the cutoff buffer ([04](04_workers.md) (O7)). The promise level $T^{\mathrm{pr}}$
([05](05_rescheduling-frozen-part.md) (O8), user 2026-11-28) stands right below the real tardiness and is present
only when promises are given (stability rule); without it the objective has the four levels of the first formulation.
Phantom tardiness ranks above overtime:
overtime may be booked to keep the forecast orders on time (user). The cutoff buffer replaces the active makespan
(user: a plan with slack is more robust under disturbances than a compact one); a phantom's buffer is not counted,
since its end is only estimated.

In `experiment.run_one` with scripted days the objective is chosen by `PolicyConfig` ([06](06_due-dates.md)
(O9)–(O11)). The form above is the branch for policies with phantoms (`pc.phantoms`) and no other choice. With
`kappa` ((O9)): real tardiness, promises, phantom tardiness (only with `pc.phantoms`), then one weighted level of
overtime, buffer shortfall and total completion. With `objective = "buffer_first"` ((O11),
`objectives.buffer_first(..., phantoms=True)`): real tardiness, promises, phantom tardiness (only with `pc.phantoms`),
buffer shortfall, overtime and the total completion of the real orders, so the buffer stands above the overtime, the
other way round than above. With `objective = "tardiness_overtime"` ((O12)): the same with real tardiness and
overtime in one first level weighted by $\theta_O$, so no overtime level below. With `objective = "flow"` ((O10)): `lexicographic(TOTAL_COMPLETION, OVERTIME)`, without
a tardiness level. Decided (user 2026-12-08): the slack stands before the overtime, as in (O7) and (O11); the Fidentis experiments use
(O11) (protocol (176)). The overtime-first order of `phantom_objective` and the default branch stays in the code but
is not used there; this section describes what the code does.

## 5. Implementation in code

**Step A (2026-11-17), open loop:** `simulation.release` (`PoolOrder`, `release(pool, budget, load, next_nesting)`:
(N4), pure, the load per order passed in; `Nesting.bind` passes the size in telescopes in step B too, see (N5));
`ArrivalParams.quota` (nesting weekday → default orders per package, `quota_size` telescopes each, default 4;
None: bind all; both left out of the serialized form at their default so
the configuration hashes stay valid; needs `due_working_days`, since due dates from the arrival would depend on the
release); `arrival_generator._release_by_quota` sets arrival = release per order after the due dates; the backlog
stays bound at $t = 0$. Arrivals stay exogenous (equal for all policies), so hindsight still works. The release
rule is no plan constraint: checker and CP-SAT are unchanged; the DES and the planners see only later arrivals.
Tests `tests/test_release.py` (26): the rule by hand (due-date order within the budget, no budget, a smaller later
order overtakes one that does not fit, an order larger than the budget is bound alone at the front and waits
behind a tie or an earlier order, timing override at $d_k = \gamma'$ and not at $\gamma' + 1$, no later
nesting binds all); without quota the instances of all seven experiment configurations are unchanged (digests from
before); for 5 seeds with quota 2 (orders of 4): acceptance and due dates unchanged, arrival not earlier than
without quota and not after the due date, every order beyond the second of a package could not wait, backlog at 0;
a huge quota equals binding all; five negative tests; a Fidentis episode with quota 1.5 runs through `run_one`.

**Step B (2026-11-18), the norm (N5) during the run:** B1 keyed scenario streams ([22](22_scenarios.md) §3);
B2 `Simulation.grow` ([13](13_des.md) §4); B3:
- `arrival_generator.ReleaseNorm` (`machines`, `capacity_per_day` $\overline{\mathrm{cap}}$, `window_days`
  $n^{\mathrm{win}}$, required, user 2026-11-18, `default_load` $\psi^{\mathrm{def}}$, `forecast` $\tilde\mu(\nu)$),
  `ArrivalParams.norm` (exclusive with `quota`, needs `due_working_days`, left out of the serialized form at None);
  `arrival_orders` and `assemble` split from `generate_arrival_instance` (static instances unchanged, digests).
- `control.nesting.Nesting`: the orders with acceptance and due date from the start, the backlog bound at 0, the
  pool; `budget` = (N5) in telescopes, $\mathrm{wip}$ from the current plan and the snapshot (planned durations on
  the gated machines; a running operation's expected remainder; no realized durations, no leakage); `bind(t, plan,
  snapshot)` releases by (N4) with `capacity` $= n^{\mathrm{win}}\overline{\mathrm{cap}} - \text{reserve}$ and
  returns the grown instance (packages numbered as in the static instance). Helpers `average_daily_capacity`
  (user's rule: from shift start to the last start at shift end + max overtime, plus the longest operation, at most
  until the next shift start, averaged over four weeks; `overtime=False` (2026-11-26, user): last start at shift end,
  and the caller passes a typical overnight run instead of the longest operation; the norm uses this capacity for
  every planner, rule, CP-SAT and GA alike, while CP-SAT and GA may still book overtime (user 2026-11-26: the norm
  is a release decision before the planner; different norms per planner would compare different release volumes)) and `default_order_load` (one order of $n^{\mathrm{def}}$
  parts nested alone: minutes on the gated machines and the longest operation).
- (N4) with a varying budget: an order is "larger than the whole budget" against the capacity, not today's budget;
  it is bound only while the budget is positive; no starvation guard (the timing override binds every order by its
  due date).
- `execute(..., nesting=, scenario_for=)`: a wake at every nesting time; at a nesting time the orders bound join
  through `grow`, the planning tool reschedules completely as at every arrival; the run ends only when the pool is
  empty (otherwise an error).
- `run_one`: with a norm the release runs inside the run (keyed scenario), the row adds `mean_pool_time`,
  `max_pool_time` (minutes from acceptance to binding; the further run-row keys `measured_*` are in [23](23_metrics.md) §5); hindsight with a norm rejected (arrivals come from the run);
  an empty start plan when nothing is known at 0 (fixes the `backlog = 0` crash, also for fixed arrivals).
- Tests `tests/test_nesting.py` (15 for (N5); with the 10 of (N7) below 25 collected on 2026-12-08; the small dental example, not the Fidentis case, user 2026-11-18): binding all
  during the run equals the static arrivals in realized schedule and decisions (seeds 1, 2; zero-change test of
  the feature); the budget by hand (norm 2000, wip 900 from a running and a planned operation, reserve 500: 4.8
  telescopes, capacity 12); `average_daily_capacity` by hand ((4 · 1440 + 1930) / 5 for the longest operation 1240;
  690 + 300); `default_order_load` by hand (84, 32); a tight norm holds orders back and every order arrives by its
  due date; four negative tests; hindsight with a norm rejected; `run_one` with a norm (backlog 0 and 1) and
  without a norm with backlog 0.

**Phantoms (N6), 2026-11-26:** `control.phantoms`: `PhantomDay` (orders, carriers, runs and the plan alone of one
phantom day; `truncated(t_cut)`), `phantom_planner(inner, nesting, forecast, days=4, window=5, truncation="empty" | "loaded")`
($n^{\mathrm{ph}} = 4$, $n^{\mathrm{cut}} = 5$, own defaults: the last of four phantom days then keeps about one
working day of its route), `is_phantom` (owner IDs `F<nesting time>_<i>`, `F<t>C<j>`, `F<t>B<j>`, `F<t>R<j>`),
`phantom_symmetry` (pairs for `solve(symmetry=...)`, `cpsat_planner(symmetry=...)`); `planner.phantoms` holds the
phantom part of the last plan (for display, e.g. to show the reserved slots; not the next hint, §3 item 5). Runs:
`notebooks/phantom_runs.py`, notebook `10_phantoms` (proof of concept 5 + 3 days; full run 20 + 5 days).
`objectives.on_orders(objective, keep, label)` (an objective over a subset of the orders: the others count as without
due date) and `phantom_objective(buffer, is_phantom)`. Works for any planner with the interface
`planner(ci, snapshot, current)`; levers 4 and 5 are CP-SAT only. The GA of [14](14_genetic-algorithm.md) runs
as inner planner unchanged (user 2026-11-27): the hint is its warm start, encoded with the operations it lacks ranked
last; modes `plain-ga`, `phantom-ga`, `phantom-loaded-ga` of `notebooks/phantom_runs.py`, one core and $4 \cdot$ the
CP-SAT time per level per call (the bound of CP-SAT's four levels without its hint completion; own choice).
Tests `tests/test_phantoms.py` (20 collected on 2026-12-08, one of them for (N7) below): contraction
and window end by hand; truncation of a wide and a narrow window (chains, due date a cutoff), no day before the
forming operations; the symmetric pairs by hand (4 orders of 5: plates 1–2 and 3–4, one blank); CP-SAT with
phantoms: a feasible plan of the real orders, phantoms not before their nesting time; `on_orders` adds up;
negative tests (an instance other than the bound orders, an unknown truncation); the loaded shop
keeps at most the operations of the empty one, with due dates at most as late, and cuts more in total; the rule fallback of `cpsat_planner`; zero-disturbance: with phantoms every operation starts as
the last plan before its start says, no phantom in the realized schedule, checker clean; the same with the GA
as inner planner, and the GA with phantoms gives a feasible plan of the real orders.

**Capacity signal (N7), 2026-12-01:** `ReleaseNorm.source` (`"wip"` the norm (N5), default; `"plan"` the
signal), `printers` $M^{\mathrm{prt}}$, `print_run` $p^{\mathrm{prt}}$ (both required with `"plan"`, forbidden with
`"wip"`); the three fields are left out of the serialized form at `"wip"`, so the configuration hashes of the norm
runs stay valid. Since the signal is a `ReleaseNorm`, the existing checks hold for it (`due_working_days` needed,
exclusive with `quota`, hindsight rejected in `ExperimentConfig`, `Nesting` created in `run_one`).
`Nesting.budget` calls `Nesting._signal` for `"plan"`; `Nesting.phantom_planner` is set by `phantom_planner` (one
line), its last `phantoms` hold the reserve; if that list is empty (no phantom planner; until 2026-12-20 also a
FALLBACK of the inner planner, which since keeps the phantoms of its start plan, [12](12_cp-sat.md) §7d) the forecast is the reserve. Phantom nesting times are read from the owner IDs `F<t>...`. Tests
`tests/test_nesting.py` (+10): the signal by hand (window [0, 2880) at $\gamma = 240$, used
$120 + 280 + 300 + 80 = 780$, reserve one forecast order 500: 5.76 of 12 telescopes), no print gap (budget 0), a gap only at night (budget 0), with
phantoms (today's phantoms ignored, a later one 180 inside the window: 8.32 of 14.56), the norm serializes as before,
four negative tests, a run on the dental example with a tight capacity (one default order a day): the signal holds orders back and every order arrives by its due date;
`tests/test_phantoms.py` (+1, included in the 20): the phantom planner hands its phantoms to nesting. Runner
`results/n1-sw/run.py` (copy of `results/norm-sw/run.py`, policy `rule-phantoms` added for the smoke test).

State of the code against the rest of this note (before (N5)–(N7); kept for the history):

- Nesting is emulated in the arrival generator before the run ([07](07_order-arrivals.md) §3a,
  [21](21_instance-generator.md) §4a): every accepted order is bound at the first nesting time, without a look at
  the plan. Arrivals are exogenous and equal for all policies; the comparison with hindsight rests on this.
- Consequence: the pattern of §1 (no print on a day) cannot occur in the current experiments. A large package is
  printed and waits before the mill instead. The experiments neither confirm nor refute the vision.
- (N1) with $\mathrm{rem}$ from the plan makes the arrivals depend on the policy (closed loop): nesting would have
  to run inside the DES loop and the common instance of the hindsight comparison would be lost.
- A fixed quota per day (orders above it roll to the next nesting time) needs no plan and stays in the generator.

## 6. Assumptions and open points

- **Parametrization of the norm** (first run 2026-11-19, notebook `08_s_batches_and_forecast`, Fidentis case, rule
  planner, 2 seeds): with $n^{\mathrm{win}} = 2$ and a forecast of one default order a working day the reserve
  (1268 minutes) exceeds the mill's capacity ($\overline{\mathrm{cap}} = 970$ minutes, 0.76 orders a day); the
  budget $1940 - 1268 - \mathrm{wip}$ is negative once more than half a default order is on the mill, so mostly the
  timing override binds. Result: pool times up to about 13 days, longer makespan, no fewer tardy days (rate 1.0,
  seed 1: 22 → 41). To try in the sweep: a reserve below capacity and a longer window; the rate-0.6 episodes (4
  and 7 orders) are too short to conclude.
- **Out of scope:** forming carriers by the planning tool (integrated nesting and scheduling). (The closed loop of
  (N1) in the DES was out of scope until 2026-12-01; it is (N7) now, nesting itself stays the fixed stand-in (N4).)
- **(N7), assumptions and findings (2026-12-01):** the signal reads nominal durations, so at load 95 % (realized
  about $\times 1.22$) it overstates the free mill time (user: keep, as (N5)). The print gap requires a start within the
  shift, without overtime, and treats the setup as one minute (the real setup share is not read). The two reserves are not the same size. In the smoke run (`sw-daily-load95`, seed
  3, 1 + 1 days, logged per nesting in `results/n1-sw/n1-rule-phantoms-3-nesting.jsonl`) the forecast reserve is
  $4 \cdot 4 \cdot 315 = 5040$ minutes, while the later phantoms hold 0-2060 minutes of the window (1690, 1175,
  2055, 2060, 680, 0 at the six nesting times). Both leave out the nesting at $\gamma$ itself (its phantom block, 1010-1175 minutes, is what the orders bound now
  replace), so that is not the cause. Causes: (b) the last plan often has fewer than
  $n^{\mathrm{ph}} = 4$ phantom days: the truncation "loaded" leaves out a day whose forming operations start after
  $t^{\mathrm{cut}}$, so at $\gamma = 3120$ only the days 3120 and 4560 were in the plan of 1680, at 11760 only the
  day 11760 itself; (c) the phantom planner cuts at $n^{\mathrm{cut}}$ working days from its last call, $\mathrm{win}_\gamma$
  counts from $\gamma$, so after a call on the day before (or on Friday for Monday) the last days of the window hold
  no phantom work while the capacity counts them. A full phantom day is 1175 mill minutes; the later days in one plan hold less the further out they lie (e.g. 1010,
  680, 365 at $\gamma = 4560$), the mechanism in the truncation is not checked. So `rule` binds about 3 of
  4 orders a day and the pool grows, `rule-phantoms` binds all. Open (user): whether and how to align them; raising
  $n^{\mathrm{ph}}$ alone does not close (b) and (c).
- **(N5), decision runs (2026-12-03, protocol (151), (165)): not in the main experiments, release "bind all"
  (user: the norm is a rule outside the planner that holds orders back).** At load 95 % with daily varying arrivals
  (`sw-daily-load95`, seeds 1-5) the norm 3 d + reserve lowered the tardy days by 27 % (cpsat-phantoms) and 18 %
  (rule), at the price of up to 3 working days in the pool for 11-20 of 104 orders; it failed the pool guard fixed
  before the runs. Kept as a possible outlook (future work); normal load untested.
- **(N7), closed (user 2026-12-01): explored, not pursued.** The code and tests stay; no experiments use it. Reasons:
  its reserve couples the release rule to the truncation of the phantoms (N6), which keeps only what starts before
  the window end of the last call and drops whole days in a loaded shop, so the reserve with phantoms was a third
  of the forecast reserve and the two arms were not comparable; aligning them would have needed one more
  correction per day on top of the nominal-duration bias; every fix of the release side exposed the next
  coupling, without a measured gain (smoke runs only, 1 seed). Kept from it: the phantoms (N6) serve the
  promised completion dates (relevant for Fidentis), judged by the broken promises, not by the release; the free
  capacity for nesting as an aggregate (the norm (N5)) needs no plan. Open items of (N7) that were not done: the
  printer only as a yes/no gap; workers not in the signal; seeded scenarios (the schöne Welt has an
  exact forecast). The title's "persistent batch dependency" covers scheduling given carriers; it does not exclude
  forming them, but that exceeds scope and time budget (user 2026-11-16).
- **Influence that keeps the model:** the planning tool reports the capacity signal (N1) (recommended, the
  interface of this note); outlook: it decides which carriers share a print run, or holds a package back.
- **Possible experiment (not decided):** fixed quota on/off in the generator, once the routes match the real
  process (the current routes are shorter, user). Lead times must then be measured from the acceptance
  ($\bar F^{\mathrm{acc}}$, [23](23_metrics.md)), not from the arrival: a pool can shorten the time on the shop
  floor without shortening the total time (Kanet, as reported by Stevenson et al. 2005, PDF p. 13).
- **Risk of the release rule:** release rules with limited balancing "often show a deteriorated lead time
  performance" in simulations (Land & Gaalman 1996, p. 538).
- **To clarify with the advisor:** the size of $\psi^{\mathrm{II}} / \psi^{\mathrm{I}}$ with real times; whether the
  failure rate rises with the packing density of a plate (unknown, user), which would make $\psi^{\mathrm{II}}$
  grow with $N^{\mathrm{nest}}$; who computes the signal (MES or planning tool).
- Rework rounds are not in the routes ([32](32_target-data-model.md) §2), so the model's secondary milling is
  lighter than the real one.

- **Phantoms (N6):** the oven (p-batch) may still batch a phantom plate with a real one; the real plate then runs
  alone, possibly later than needed (not observed, not forbidden). Phantom workers' shares stay in the model (user:
  lever "phantoms without workers" not taken). The plan alone uses the rule, not an optimum, so $S^{\mathrm{al}}$ and
  $p^{\mathrm{tail}}$ are estimates; the removed s-batch operations (3–6 minutes each) are missing from the phantom's
  chain. In the schöne Welt the forecast is exact, so phantoms there are perfect foresight: an upper bound of their
  value; only seeded scenarios test a forecast. Open: buffer of the cutoff slack (test 60, 240, 480 minutes, user);
  $n^{\mathrm{ph}}$ and $n^{\mathrm{cut}}$; the time budget of the GA against CP-SAT (one core against all
  threads).

## 7. Sources

Checked in Zotero (collection MA), 2026-11-16; full references in [references.md](references.md).

- Workload control, pool and release: Land & Gaalman 1996 (`ZNV6S3HF`), pp. 535, 538.
- Pre-shop pool in make-to-order; Kanet's objection: Stevenson et al. 2005 (`KGNSGYS8`), PDF pp. 10, 13 (printed
  pages not verified **[uncertain]**).
- Batch decisions from forecast data on near-future arrivals ("look-ahead strategies"): Van der Zee 2003
  (`CWYKJI6K`), p. 1480. The closest source for a forecast in a batching decision; it concerns the start of a
  batch machine, not a capacity reserve.
- Nesting and scheduling in AM: "few studies simultaneously dealing with both" (Oh et al. 2020, `V72H58FM`, PDF
  p. 2); decisions "traditionally kept separate or loosely integrated" (Pinto et al. 2024, `UWF679PX`, PDF p. 2).
- Pinto et al. 2024 (PDF p. 5) report that Thürer et al. (2021) proposed workload control for the post-processing
  shop of AM. **Not in the library, not read**; likely the closest related work.
- Not found in the library **[uncertain]**: a source for a capacity reserve derived from an arrival forecast; a
  source for the instability of capacity-gated release. Kingsman 2000 (`5ENPAG8F`, input–output control) is in the
  library but was not read.
- Own: the placement of the forecast at the release level, (N1), the toy model (N2), (N3).

## 8. Change log

| Date | Commit | Change |
|---|---|---|
| 2026-11-16 | d81e079 | Created: placement of forecast and reserve, capacity signal (N1), toy model (N2), (N3), sources, scope. |
| 2026-11-17 | c3c7387 | Step A: release rule (N4) with timing and balancing, quota per weekday in the arrival generator. |
| 2026-11-17 | c3c7387 | (N4): overtaking allowed, quota in default orders of 4 telescopes, a large order takes the whole budget when alone at the front (user). |
| 2026-11-19 | 6a204ee | First run on the Fidentis case (notebook `08_s_batches_and_forecast`): with a reserve of one default order a day (above the mill's 0.76) and a 2-day window the norm holds orders for days and does not reduce tardiness; next: a reserve below capacity, a longer window (open point). |
| 2026-11-26 | f46302a | `average_daily_capacity(..., overtime=False)`: capacity without overtime (user). |
| 2026-11-26 | f46302a | The norm uses the capacity without overtime for every planner; CP-SAT and GA may book overtime (user). |
| 2026-11-26 | f46302a | (N6) phantoms in the plan: planner wrapper, truncation, due-date shift, symmetry, hint; objective with phantoms (§4); not a format feature (user decisions). |
| 2026-11-26 | f46302a | (N6) truncation variant "loaded": the cut from one rule plan of work in progress and all phantom days (user, to compare). |
| 2026-11-27 | 2c57ef2 | The GA as inner planner of the phantom wrapper; run modes with the GA (user). |
| 2026-11-28 | 03fd1fa | Promises ([05](05_rescheduling-frozen-part.md) (O8)) are read from the plan with phantoms; `phantom_objective(..., promises)` puts their level right below the real tardiness (user). |
| 2026-11-30 | 55c41e2 | Phantom due date floored at the release (V10); crash of the CP-SAT smoke run with truncation "loaded" at load 95 % (protocol (144)). |
| 2026-11-30 | 55c41e2 | §3 item 5: the hint is the plan of the real orders alone, no phantoms of the last plan (INFEASIBLE hint completion after disturbances, protocol (145)). |
| 2026-12-01 | 896984f | (N7) capacity signal from the plan with phantoms, print gap (start within a shift), window 5 working days, implementation and smoke run (user decisions, protocol (148)). |
| 2026-12-01 | 896984f | (N7) closed as explored, not pursued (user; reasons §6, protocol (150)). |
| 2026-12-08 | f490ffe | Consistency pass (review/math-2026-12-07): status line (norm not in the main experiments), §2 symbol note, telescope defined, $\gamma$ with (N4), $M^{\mathrm{gate}}$ and $M^{\mathrm{prt}}$ defined, (N5) window and phantom-variant notes updated, `cases` line break fixed, §4 with the promise level and the objective branches of `experiment.run_one`, test counts, `job` wording, change-log hashes and order. |
| 2026-12-08 | f490ffe | Symbol and term decisions (user 2026-12-08): $\hat\psi$ → $\psi^{\mathrm{def}}$; interval start $a$ → $t_1$ (N7); 'per batch' of the quota and the starvation test → per package; load unit of (N4) is the size in telescopes in both steps, the minute budget of (N5) converted at $\psi^{\mathrm{def}} / n^{\mathrm{def}}$ minutes per telescope (text followed the code, `control/nesting.py`; reason of the conversion not recorded). The cutoff element $c$ of $\Gamma$ stays, letter open (clash list in [notation.md](notation.md)). Weekday via the day index $\nu$: $Q^{\mathrm{nest}}_w$, $\tilde\mu(w)$, $\tilde\mu(w')$, $\tilde n_w$ → $Q^{\mathrm{nest}}_\nu$, $\tilde\mu(\nu)$, $\tilde\mu(\nu')$, $\tilde n_\nu$, periodic with period 7 (user 2026-12-08). |
| 2026-12-08 | d51d10b | A1 decided (user 2026-12-08): slack before overtime, noted in §4. |
