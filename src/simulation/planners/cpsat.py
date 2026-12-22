"""CP-SAT model of the base model C1-C5 (math/01_basic-fjsp.md, math/12_cp-sat.md).

One start and one end variable per operation; one optional fixed-size interval per eligible
machine, all sharing the operation's start variable. The objective is a parameter. An optional
hint (e.g. the best dispatching schedule) warm-starts the search; it is not a hard constraint.

From a snapshot (complete rescheduling, math/05_rescheduling-frozen-part.md): frozen operations are
fixed intervals with the times of the snapshot (C7), all others start at t at the earliest (C6).

Runs (math/03_carriers.md): the operations of a run choose the same machine (C8), and instead of their own
intervals one interval from the start of the first to the end of the last operation enters the machine's
no-overlap constraint (C9: the machine is blocked also while the removal waits).

Batches (C10): operations of a batch step are assigned to batch slots; a used slot has a machine and a start,
occupies the machine once and holds at most the capacity; an operation in a slot takes its machine and start.

Workers (math/04_workers.md, no calendar yet): operations without machine have C = S + p (C1'). Per share and
qualified worker an optional interval (prefix at the start, suffix at the end, whole share over the operation),
exactly one worker per share (C11), no overlap per worker (C12). A batch's shares belong to its slot (one set of
workers per run). Frozen: started shares are fixed intervals of their worker; a pending removal ends at the
forced end of C7^o, with a worker free of the frozen part then.
"""

import dataclasses
import threading
import time
from collections import defaultdict
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from functools import partial
from typing import TYPE_CHECKING

from ortools.sat.python import cp_model

from simulation.calendar import day_index, day_start, is_working_day
from simulation.model.compiled import CompiledInstance, Share, batch_key, share_interval
from simulation.model.schedule import Assignment, Break, Plan
from simulation.objectives import MAKESPAN, CalendarVars, Objective, horizon_bound, level_weights, serial_end
from simulation.planners.dispatching import dispatch_plan, ect, edd, repaired_plan
from simulation.planners.repair import forced_removals

if TYPE_CHECKING:
    from simulation.sim.snapshot import FrozenOperation, Snapshot


KEEP_TIME = 60.0  # seconds at most to rebuild a known solution in the solver
STOP_REPEATS = 100  # 10 s of stop_search after a stop: covers building the next level's objective

@dataclass(frozen=True, slots=True)
class CpSatResult:
    # CP-SAT status name: OPTIMAL, FEASIBLE, INFEASIBLE, UNKNOWN, MODEL_INVALID; STOPPED (`stop` was set); KEPT (no
    # level found a solution, the schedule is the completed hint, math/12 §6)
    status: str
    schedule: list[Assignment]  # empty unless a solution was found
    objective: int | None  # objective value of the schedule
    bound: int | None  # best proven lower bound on the objective
    wall_time: float  # seconds
    breaks: tuple[Break, ...] = ()  # with workers and a calendar: one per worker and working day of the horizon
    # the solver's value per level (one entry for a single objective); a level without a solution of its own has the
    # value of the solution it kept
    levels: tuple[int, ...] = ()
    # a level ended unproven before its deterministic limit: the wall clock stopped it, so the result can depend on
    # the machine and its load (math/07 §5); always True for an unproven level without a deterministic limit
    wall_limited: bool = False
    hint_completion: str = ""  # status of the hint completion (math/12 §6); "" without a partial hint
    level_statuses: tuple[str, ...] = ()  # CP-SAT's status per level; UNKNOWN: the level kept the solution before it


def solve(
    ci: CompiledInstance,
    objective: Objective = MAKESPAN,
    time_limit: float = 10.0,
    workers: int = 8,  # solver threads (not the factory's workers, which come from ci)
    seed: int = 0,
    hint: Sequence[Assignment] | None = None,
    snapshot: Snapshot | None = None,
    deterministic_time: float | None = None,  # work-based limit: same result under any machine load (1 worker)
    horizon_cap: int | None = None,  # upper bound of all times; default: the hint's end for makespan (math/12)
    symmetry: Sequence[tuple[int, int]] = (),  # (a, b): S_a <= S_b, to break a symmetry (phantoms, math/33)
    stop: threading.Event | None = None,  # set from another thread: the solve ends early with status STOPPED
    call_budget: bool = False,  # time_limit for the whole call; time a level leaves passes on (math/12 §7c)
    complete_only: bool = False,  # only complete the partial hint (one level's time), no search (math/12 §7d)
) -> CpSatResult:
    if horizon_cap is None and objective is MAKESPAN and hint and not complete_only:
        # the optimal makespan is at most the hint's: a tighter horizon (fewer calendar days, smaller domains). If the
        # hint is not feasible the capped model may be infeasible: then the full horizon
        args = {"objective": objective, "time_limit": time_limit, "workers": workers, "seed": seed, "hint": hint,
                "snapshot": snapshot,
                "deterministic_time": deterministic_time, "symmetry": symmetry, "stop": stop,
                "call_budget": call_budget}
        capped = solve(ci, **args, horizon_cap=max(a.end for a in hint))
        if capped.status in ("OPTIMAL", "FEASIBLE", "KEPT", "STOPPED"):
            return capped
        return solve(ci, **args, horizon_cap=0)
    fz = _frozen_part(ci, snapshot)
    cal = ci.calendar if ci.worker_ids else None  # shifts and breaks bind workers only (machines run at any time)
    horizon = _horizon(ci, fz, cal, horizon_cap)
    b = _Build(cp_model.CpModel(), ci, horizon, [[] for _ in range(ci.n_machines)], [[] for _ in ci.worker_ids])
    # s-batch operations (math/08): their length and machine interval come from their slot (C15)
    s_ops = {o for o in range(ci.n_ops) if ci.s_setup[o] is not None and o not in fz.ops}
    # occupy their machine through the run's span (C9), their p-batch slot (C10) or their s-batch slot (C15)
    in_run = ({o for g in ci.machine_groups for o in g} | {o for o in range(ci.n_ops) if ci.batch_capacity[o] > 1}
              | s_ops)
    # the order of the calls below is the order of the variables and constraints in the model, which steers the search
    _add_operations(b, fz, in_run, s_ops)  # C1, C2, C4, C6, C7
    _add_precedences(b, fz)  # C3
    _add_runs(b)  # C8, C9
    _add_operation_shares(b, fz, s_ops)  # C11 for the operations outside a batch
    _add_p_batch_slots(b, _p_batch_families(ci, fz))  # C10
    _s_batch_slots(b, s_ops)  # C15
    for intervals in b.per_machine:
        b.model.add_no_overlap(intervals)  # C5
    frozen_time = _add_frozen_worker_time(b, fz, cal)  # C7^o
    _add_symmetry(b, fz, symmetry, hint)
    calendar_vars, break_vars = (_calendar(b.model, ci, snapshot, horizon, b.per_worker, frozen_time,
                                           _hinted_worker_time(ci, hint))
                                 if cal is not None else (None, []))
    for intervals in b.per_worker:
        b.model.add_no_overlap(intervals)  # C12 (with the calendar also C13 and the breaks, C14)
    _add_hints(b, fz, hint)
    _hint_s_batch_slots(b, hint)

    if horizon - fz.t > horizon_bound(ci):  # the spreads of the lexicographic weights rely on it (math/06 section 4)
        raise AssertionError(f"horizon {horizon} - t {fz.t} exceeds the bound {horizon_bound(ci)}")
    levels = objective.levels or (objective,)
    if not objective.levels and objective.spread(ci) >= 2**53:  # solver values are doubles: exact only below 2^53
        raise ValueError(f"objective {objective.name}: spread {objective.spread(ci)} too large for exact values")
    # the time limit is per level; with a call budget each level starts from an even share, which _solve_levels raises
    # by the time the levels before it left (the hint completion keeps the even share, outside the budget)
    level_time = time_limit / len(levels) if call_budget else time_limit
    new_solver = partial(_new_solver, level_time, workers, seed, deterministic_time)
    solver = new_solver()
    if stop is not None:
        _start_stop_watcher(solver, stop, 2 * time_limit * len(levels) + 1)
    if complete_only:
        b.model.minimize(levels[0].cpsat(b.model, ci, b.starts, b.ends, horizon, calendar_vars))
        status = solver.status_name(solver.solve(_fixed_to_hint(b.model)))
        if status not in ("OPTIMAL", "FEASIBLE"):
            return CpSatResult(status, [], None, None, solver.wall_time, hint_completion=status)
        schedule, breaks = _extract_schedule(ci, solver, b, fz.ops, fz.removal), _extract_breaks(ci, solver, break_vars)
        return CpSatResult(status, schedule, objective.evaluate(ci, schedule, breaks), None, solver.wall_time, breaks,
                           hint_completion=status)
    # no presolve probing in the level solves (user 2026-12-21): from about 1000 operations it outlasted a level's share,
    # so no level found even the hint (math/12 §6, results/cpsat-presolve/); the hint completion keeps it
    solver.parameters.cp_model_probing_level = 0
    run = _solve_levels(b.model, solver, new_solver, levels,
                        lambda level: level.cpsat(b.model, ci, b.starts, b.ends, horizon, calendar_vars),
                        complete_hint=bool(hint), deterministic_time=deterministic_time, stop=stop,
                        budget=time_limit if call_budget else None)
    if run.stopped:
        return CpSatResult("STOPPED", [], None, None, run.wall, wall_limited=True)
    if run.failed is not None:
        return CpSatResult(run.failed, [], None, None, run.wall, wall_limited=run.wall_limited,
                           hint_completion=run.completed, level_statuses=tuple(run.level_statuses))
    name = "OPTIMAL" if all(s == cp_model.OPTIMAL for s in run.statuses) else "FEASIBLE"
    # `solver` holds the last solution: of the model, or of its fixed clone (same variable indices) if a level failed
    schedule = _extract_schedule(ci, solver, b, fz.ops, fz.removal)
    breaks = _extract_breaks(ci, solver, break_vars)
    value, bound = _value_and_bound(ci, objective, solver, schedule, breaks, run.statuses, run.values, run.bounds)
    if not run.found:  # the solver holds the completed hint, solved without an objective, and has no bound
        name, value, bound = "KEPT", objective.evaluate(ci, schedule, breaks), None
    return CpSatResult(name, schedule, value, bound, run.wall, breaks, tuple(run.values), run.wall_limited,
                       run.completed, tuple(run.level_statuses))


# --- building the model (math/12 sections 1-6), in the order `solve` calls it --------------------------------------

@dataclass(frozen=True, slots=True)
class _Frozen:
    """The snapshot's fixed part in operation indices (empty without a snapshot)."""
    ops: dict[int, FrozenOperation]  # frozen operation -> its entry in the snapshot (C7)
    removal: dict[int, tuple]  # op -> (share, forced start, free workers, booked worker), C7^o
    end_of: dict[int, int]  # frozen op -> its end: realized, expected, or the forced end of its pending removal
    t: int  # the snapshot's time (0 without one)


def _frozen_part(ci: CompiledInstance, snapshot: Snapshot | None) -> _Frozen:
    frozen = {ci.op_index[f.order_id, f.op_id]: f for f in snapshot.frozen} if snapshot else {}
    removal = forced_removals(ci, snapshot) if snapshot else {}
    end_of = {o: f.end for o, f in frozen.items()} | {o: s + ci.shares[o][i].length
                                                     for o, (i, s, *_) in removal.items()}
    return _Frozen(frozen, removal, end_of, snapshot.t if snapshot else 0)


def _horizon(ci: CompiledInstance, fz: _Frozen, cal, horizon_cap: int | None) -> int:
    """Trivial horizon: after the last fixed time point, every free operation in sequence on its slowest machine (with
    a calendar: from the next working morning on, each one's shares inside the shift and outside 12:00-13:00); at most
    `horizon_cap` (0 or None: no cap), at least the last fixed time point."""
    base = max([*ci.release, fz.t, *fz.end_of.values()])
    free_ops = [o for o in ci.topo_order if o not in fz.ops]
    horizon = (serial_end(ci, base, free_ops) if cal is not None
               else base + sum(max([p for _, p in ci.options[o]] or [ci.fixed_duration[o]]) for o in free_ops))
    if horizon_cap:
        horizon = max(min(horizon, horizon_cap), base)
    return horizon


@dataclass(slots=True)
class _Build:
    """The model under construction: what the builders add to, and the variables the output reads."""
    model: cp_model.CpModel
    ci: CompiledInstance
    horizon: int
    per_machine: list[list[cp_model.IntervalVar]]  # the intervals per machine, for C5
    per_worker: list[list[cp_model.IntervalVar]]  # the intervals per worker, for C12
    starts: list[cp_model.IntVar] = field(default_factory=list)
    ends: list[cp_model.IntVar] = field(default_factory=list)
    choice: list[list[tuple[int, cp_model.IntVar]]] = field(default_factory=list)  # per op: (machine, x_{o,m})
    share_lits: dict[int, list[list[tuple[int, cp_model.IntVar]]]] = field(default_factory=dict)  # op -> per share
    slot_of: dict[int, list[tuple[cp_model.IntVar, list]]] = field(default_factory=dict)  # batch op -> [(y_oj, shares)]
    s_slots: dict[int, list[tuple]] = field(default_factory=dict)  # s-batch op -> [(y_oj, shares, slot id)]
    frozen_workers: dict[int, list[tuple[int, cp_model.IntVar]]] = field(default_factory=dict)  # pending removals


def _add_operations(b: _Build, fz: _Frozen, in_run: set[int], s_ops: set[int]) -> None:
    """Start, end and machine choice per operation in index order: frozen ones fixed (C7), free ones C1, C2, C4, C6."""
    frozen_batches: set[tuple] = set()
    for o in range(b.ci.n_ops):
        if (f := fz.ops.get(o)) is not None:
            _add_frozen_operation(b, fz, o, f, in_run, frozen_batches)
        else:
            _add_free_operation(b, fz, o, in_run, s_ops)


def _add_frozen_operation(b: _Build, fz: _Frozen, o: int, f: FrozenOperation, in_run: set[int],
                          frozen_batches: set[tuple]) -> None:
    """C7: fixed machine and times (realized, expected or forced end); a started batch blocks its machine once."""
    model, ci = b.model, b.ci
    b.starts.append(model.new_constant(f.start))
    b.ends.append(model.new_constant(fz.end_of[o]))
    if f.machine is None:
        b.choice.append([])
        return
    m = ci.machine_index[f.machine]
    key = batch_key(ci, o, f)
    if (o not in in_run and key is None) or (key is not None and key not in frozen_batches):
        frozen_batches.add(key)  # a started batch (p- or s-batch) blocks its machine once
        b.per_machine[m].append(model.new_fixed_size_interval_var(f.start, fz.end_of[o] - f.start, f"frozen_{o}"))
    b.choice.append([(m, model.new_constant(1))])


def _add_free_operation(b: _Build, fz: _Frozen, o: int, in_run: set[int], s_ops: set[int]) -> None:
    """S_o, C_o and x_{o,m}: one machine (C1), C = S + p (C2, or C1' without machine); release and t as lower bound
    of S (C4, C6). An operation in a run or a slot gets its machine interval there; an s-batch member its end."""
    model, ci = b.model, b.ci
    b.starts.append(model.new_int_var(max(ci.release[o], fz.t), b.horizon, f"S_{o}"))
    b.ends.append(model.new_int_var(0, b.horizon, f"C_{o}"))
    if (fixed := ci.fixed_duration[o]) is not None:  # C1': no machine, fixed duration
        if o not in s_ops:
            model.add(b.ends[o] == b.starts[o] + fixed)
        b.choice.append([])
        return
    lits = []
    for m, p in ci.options[o]:
        x = model.new_bool_var(f"x_{o}_{m}")
        if o not in in_run:
            b.per_machine[m].append(model.new_optional_fixed_size_interval_var(b.starts[o], p, x, f"a_{o}_{m}"))
        lits.append((m, p, x))
    model.add_exactly_one(x for _, _, x in lits)  # C1
    if o not in s_ops:
        model.add(b.ends[o] == b.starts[o] + sum(p * x for _, p, x in lits))  # C2
    b.choice.append([(m, x) for m, _, x in lits])


def _add_precedences(b: _Build, fz: _Frozen) -> None:
    """C3: an operation starts at the earliest when its predecessors have ended."""
    for o in range(b.ci.n_ops):
        if o not in fz.ops:
            for q in b.ci.predecessors[o]:
                b.model.add(b.starts[o] >= b.ends[q])


def _add_runs(b: _Build) -> None:
    """C8: one machine for a whole run; C9: the machine is blocked from the run's first start to its last end."""
    for g in b.ci.machine_groups:
        x_first = dict(b.choice[g[0]])
        for q in g[1:]:
            for m, x in b.choice[q]:
                b.model.add(x == x_first.get(m, 0))
        span = b.model.new_int_var(0, b.horizon, f"span_{g[0]}")
        for m, x in x_first.items():
            blocked = b.model.new_optional_interval_var(b.starts[g[0]], span, b.ends[g[-1]], x, f"run_{g[0]}_{m}")
            b.per_machine[m].append(blocked)


def _add_shares(b: _Build, name: str, shares: Sequence[Share], start, end,
                present) -> list[list[tuple[int, cp_model.IntVar]]]:
    """C11: worker choice per share of an operation (or a batch slot) in [start, end), one qualified worker per share;
    `present`: 1 or the slot's used literal. Returns per share [(worker, v)]."""
    model = b.model
    out = []
    for i, sh in enumerate(shares):
        lits = []
        if sh.kind == "whole":  # interval terms must be affine: the duration as a variable
            size = model.new_int_var(0, b.horizon, f"len_{name}_{i}")
            model.add(size == end - start)
        for z in sh.workers:
            v = model.new_bool_var(f"v_{name}_{i}_{z}")
            if sh.kind == "prefix":
                iv = model.new_optional_fixed_size_interval_var(start, sh.length, v, f"w_{name}_{i}_{z}")
            elif sh.kind == "suffix":
                iv = model.new_optional_fixed_size_interval_var(end - sh.length, sh.length, v, f"w_{name}_{i}_{z}")
            else:
                iv = model.new_optional_interval_var(start, size, end, v, f"w_{name}_{i}_{z}")
            b.per_worker[z].append(iv)
            lits.append((z, v))
        model.add(sum(v for _, v in lits) == present)
        out.append(lits)
    return out


def _add_operation_shares(b: _Build, fz: _Frozen, s_ops: set[int]) -> None:
    """The shares of every free operation outside a batch (a batch's shares belong to its slot)."""
    ci = b.ci
    for o in range(ci.n_ops):
        if o not in fz.ops and ci.batch_capacity[o] <= 1 and ci.shares[o] and o not in s_ops:
            b.share_lits[o] = _add_shares(b, str(o), ci.shares[o], b.starts[o], b.ends[o], 1)


def _p_batch_families(ci: CompiledInstance, fz: _Frozen) -> dict[tuple, list[int]]:
    """The free operations that may share a p-batch: same step, options, capacity and shares."""
    families: dict[tuple, list[int]] = {}
    for o in range(ci.n_ops):
        if o not in fz.ops and ci.batch_capacity[o] > 1:
            families.setdefault((ci.step[o], ci.options[o], ci.batch_capacity[o], ci.shares[o]), []).append(o)
    return families


def _add_p_batch_slots(b: _Build, families: dict[tuple, list[int]]) -> None:
    """C10: per family one slot per operation; a used slot has a machine and a start, occupies the machine once and
    holds at most the capacity; an operation in a slot takes its machine and start. One share set per slot."""
    model = b.model
    for (_, options, capacity, shares), ops in families.items():
        used, slot_start, slot_machine, members = [], [], [], []
        for j in range(len(ops)):  # at most one slot per operation
            used.append(model.new_bool_var(f"batch_{ops[0]}_{j}"))
            slot_start.append(model.new_int_var(0, b.horizon, f"T_{ops[0]}_{j}"))
            slot_machine.append({m: model.new_bool_var(f"z_{ops[0]}_{j}_{m}") for m, _ in options})
            model.add(sum(slot_machine[j].values()) == used[j])
            for m, p in options:
                b.per_machine[m].append(model.new_optional_fixed_size_interval_var(
                    slot_start[j], p, slot_machine[j][m], f"slot_{ops[0]}_{j}_{m}"))
            members.append([])
            if j:
                model.add(used[j] <= used[j - 1])  # symmetry: slots are used from the front
        slot_shares = [[] for _ in ops]
        for j in range(len(ops) if shares else 0):
            slot_end = model.new_int_var(0, b.horizon, f"E_{ops[0]}_{j}")  # affine end for the suffix interval
            model.add(slot_end == slot_start[j] + sum(p * slot_machine[j][m] for m, p in options))
            slot_shares[j] = _add_shares(b, f"{ops[0]}_{j}", shares, slot_start[j], slot_end, used[j])
        for i, o in enumerate(ops):
            y = [model.new_bool_var(f"y_{o}_{j}") for j in range(i + 1)]  # symmetry: operation i uses a slot <= i
            model.add_exactly_one(y)
            x_of = dict(b.choice[o])
            for j, y_oj in enumerate(y):
                model.add(b.starts[o] == slot_start[j]).only_enforce_if(y_oj)
                for m, z in slot_machine[j].items():
                    model.add(z == x_of.get(m, 0)).only_enforce_if(y_oj)
                members[j].append(y_oj)
            b.slot_of[o] = [(y_oj, slot_shares[j]) for j, y_oj in enumerate(y)]
        for j in range(len(ops)):
            model.add(sum(members[j]) <= capacity * used[j])


def _add_frozen_worker_time(b: _Build, fz: _Frozen, cal) -> list[list[tuple[int, int]]]:
    """C7^o: started shares as fixed intervals of their worker as in the snapshot (a batch once); a pending removal at
    its forced time, with a choice among the workers free then. Returns per worker the fixed time [from, to) (for
    the calendar)."""
    model, ci = b.model, b.ci
    frozen_time: list[list[tuple[int, int]]] = [[] for _ in ci.worker_ids]
    seen: set[tuple] = set()
    for o, f in fz.ops.items():
        if (key := batch_key(ci, o, f)) is not None and key in seen:
            continue
        seen.add(key)
        lengths = f.share_lengths or [sh.length for sh in ci.shares[o]]
        for sh, n, w in zip(ci.shares[o], lengths, f.workers, strict=True):
            if w is not None:
                if sh.kind == "prefix":
                    a = f.start
                elif sh.kind == "suffix":
                    a = f.end - n
                else:
                    a, n = f.start, f.end - f.start
                b.per_worker[z := ci.worker_ids.index(w)].append(model.new_fixed_size_interval_var(a, n, f"fw_{o}"))
                frozen_time[z].append((a, a + n))
        if o in fz.removal:
            i, s, free, booked = fz.removal[o]
            n = ci.shares[o][i].length
            if len(set(map(id, fz.removal.values()))) > 1:  # several runs: each forced time assumes the others' workers
                free = [booked]
            if cal is not None and len(free) > 1 and any(
                    s < day_start(cal, d) + cal.break_latest + cal.break_length
                    and day_start(cal, d) + cal.break_earliest < s + n for d in (day_index(cal, s),)):
                free = free[:1]  # near a break: one worker, so that its forced postponement (C14^f) is known
            if len(free) == 1:
                frozen_time[free[0]].append((s, s + n))
            b.frozen_workers[o] = []
            for z in free:
                v = model.new_bool_var(f"v_removal_{o}_{z}")
                b.per_worker[z].append(model.new_optional_fixed_size_interval_var(s, ci.shares[o][i].length, v,
                                                                                  f"w_removal_{o}_{z}"))
                b.frozen_workers[o].append((z, v))
            model.add_exactly_one(v for _, v in b.frozen_workers[o])
    return frozen_time


def _add_symmetry(b: _Build, fz: _Frozen, symmetry: Sequence[tuple[int, int]],
                  hint: Sequence[Assignment] | None) -> None:
    """S_a <= S_b per pair of free operations (phantoms, math/33). A pair the hint breaks is left out: with it the hint
    completion is INFEASIBLE (2026-11-27, phantoms whose signatures became equal since the last call); a subset of
    the pairs keeps the optimum (math/12 §6)."""
    ci = b.ci
    hinted_start = {ci.op_index[a.order_id, a.op_id]: a.start for a in hint or ()}
    for a, c in symmetry:
        if a not in fz.ops and c not in fz.ops and not hinted_start.get(a, -1) > hinted_start.get(c, b.horizon):
            b.model.add(b.starts[a] <= b.starts[c])


def _hinted_worker_time(ci: CompiledInstance, hint: Sequence[Assignment] | None) -> dict[int, list[tuple[int, int]]]:
    """Worker -> [from, to) of the hint's shares, to hint breaks and overtime too."""
    hinted = defaultdict(list)
    for a in hint or ():
        o = ci.op_index[a.order_id, a.op_id]
        for sh, w in zip(ci.shares[o], a.workers, strict=False):
            hinted[ci.worker_ids.index(w)].append(share_interval(sh, a.start, a.end))
    return hinted


def _add_hints(b: _Build, fz: _Frozen, hint: Sequence[Assignment] | None) -> None:
    """The hint's start, end, machine and workers per free operation (a warm start, not a constraint)."""
    model, ci = b.model, b.ci
    for a in hint or ():
        o = ci.op_index[a.order_id, a.op_id]
        if o in fz.ops:
            continue
        model.add_hint(b.starts[o], a.start)
        model.add_hint(b.ends[o], a.end)
        for m, x in b.choice[o]:
            model.add_hint(x, ci.machine_ids[m] == a.machine)
        for lits, w in zip(b.share_lits.get(o, ()), a.workers, strict=False):
            for z, v in lits:
                model.add_hint(v, ci.worker_ids[z] == w)


def _hint_s_batch_slots(b: _Build, hint: Sequence[Assignment] | None) -> None:
    """The hint's s-batches: per family the batches (an operation without batch id is one of its own) ranked by their
    member with the smallest index, batch r in slot r: slots are used from the front (used_j <= used_{j-1}) and
    every member i uses a slot <= i. (Until 2026-11-26 the slot of that member's position: a gap in the used slots,
    so the hint was infeasible and CP-SAT found no plan from about three days of orders on.)"""
    ci = b.ci

    def batch_of(a: Assignment, o: int) -> tuple:
        return (ci.step[o], ci.shares[o], bool(ci.options[o])), (a.batch if a.batch is not None else ("own", o))
    lead: dict[tuple, int] = {}
    for a in hint or ():
        if (o := ci.op_index[a.order_id, a.op_id]) in b.s_slots:
            key = batch_of(a, o)
            lead[key] = min(lead.get(key, o), o)
    rank = {key: r for fam in {f for f, _ in lead}
            for r, key in enumerate(sorted((k for k in lead if k[0] == fam), key=lead.get))}
    for a in hint or ():
        if (o := ci.op_index[a.order_id, a.op_id]) in b.s_slots:
            j = rank[batch_of(a, o)]
            for i, (y, _, _) in enumerate(b.s_slots[o]):
                b.model.add_hint(y, i == j)


# --- solving -----------------------------------------------------------------------------------------------------


@dataclass(slots=True)
class _Levels:
    """The outcome of solving the levels of an objective."""
    statuses: list[int] = field(default_factory=list)  # per level (FEASIBLE if it kept the solution before it)
    level_statuses: list[str] = field(default_factory=list)  # the solver's own status per level
    values: list[int] = field(default_factory=list)  # the value per level
    bounds: list[int] = field(default_factory=list)
    found: bool = False  # a level found a solution of its own
    wall: float = 0.0
    wall_limited: bool = False  # see CpSatResult
    completed: str = ""  # status of the hint completion; "" without one
    failed: str | None = None  # the status name if the first level found no solution and no hint was completed
    stopped: bool = False  # `stop` was set


def _start_stop_watcher(solver: cp_model.CpSolver, stop: threading.Event, timeout: float) -> None:
    """An engineering hook, not part of the model: the caller no longer wants the plan. `timeout` bounds the
    thread by the longest solve (each level and its presolve-off retry)."""
    def watch():
        if stop.wait(timeout):
            # stop_search is lost while no level is solving (between two levels): repeat it until the next
            # level's solve has seen it; the loop checks `stop` before each level, so one more level at most
            for _ in range(STOP_REPEATS):
                solver.stop_search()
                time.sleep(0.1)
    threading.Thread(target=watch, daemon=True).start()


def _complete_hint(model: cp_model.CpModel, completion: cp_model.CpSolver) -> str:
    """Complete a partial hint: from about five days of orders CP-SAT does not complete a partial hint within the
    limit although it is feasible (2026-11-26); with the hinted variables fixed the rest is found at once, and a
    complete hint gives the first solution directly. An infeasible hint is left as it is. The completion minimizes
    the first level (already the model's objective) over the free variables (2026-11-26: without an objective it
    placed the new orders anywhere, late, and with phantoms the search did not repair that within the limit).
    Returns the completion's status name."""
    fixed = _fixed_to_hint(model)
    completed = completion.status_name(completion.solve(fixed))
    if completed in ("OPTIMAL", "FEASIBLE"):
        _hint_solution(model, len(model.proto.variables), completion, fixed)
    return completed


def _solve_level(model: cp_model.CpModel, solver: cp_model.CpSolver, retry_infeasible: bool) -> tuple[int, float]:
    """Solve; with `retry_infeasible` an INFEASIBLE is solved again without presolve: the previous level's solution
    satisfies this model, so INFEASIBLE is wrong, but OR-Tools 9.15 presolve can reject a bound at exactly the
    optimum (protocol 2026-11-11 (40)). Returns the status and the wall time."""
    status = solver.solve(model)
    wall = solver.wall_time
    if status == cp_model.INFEASIBLE and retry_infeasible:
        solver.parameters.cp_model_presolve = False
        status = solver.solve(model)
        wall += solver.wall_time
        solver.parameters.cp_model_presolve = True
    return status, wall


def _keep_previous_level(model: cp_model.CpModel, solver: cp_model.CpSolver) -> bool:
    """No solution of this level within the limit although the previous level's solution, or before the first level
    the completed hint, is hinted: CP-SAT reports a hint only after presolve, which can outlast the level's time
    (math/12 §6). Keep that solution, by solving the model with every variable fixed to it, so the solver holds it
    for the next level and the output. The level's limits do not hold for this solve (about a second on 1600
    operations): the level may have no time left."""
    fixed = _fixed_to_hint(model)
    fixed.clear_objective()
    limits = solver.parameters.max_time_in_seconds, solver.parameters.max_deterministic_time
    solver.parameters.max_time_in_seconds, solver.parameters.max_deterministic_time = KEEP_TIME, float("inf")
    status = solver.solve(fixed)
    solver.parameters.max_time_in_seconds, solver.parameters.max_deterministic_time = limits
    return status in (cp_model.OPTIMAL, cp_model.FEASIBLE)


def _solve_levels(model: cp_model.CpModel, solver: cp_model.CpSolver, new_solver: Callable[[], cp_model.CpSolver],
                  levels: Sequence[Objective], expression: Callable[[Objective], cp_model.LinearExprT], *,
                  complete_hint: bool, deterministic_time: float | None, stop: threading.Event | None,
                  budget: float | None = None) -> _Levels:
    """A lexicographic objective level by level (math/06 (O3)): minimize level i, keep it at most at its value, hint
    the solution to the next level; no weights, so no large coefficients. Exact if every level is solved to optimum.
    `expression(level)` builds a level's term in the model; before the first level a partial hint is completed.
    A level without a solution of its own keeps the solution before it (the completed hint at the first level), and the
    levels below still run from there (user 2026-12-20): no level gets worse, but the result is not proven optimal.
    With a `budget` (seconds for all levels, math/12 §7c) level i gets the rest of it split evenly over the levels
    i, ..., n-1, so the time a level proven early leaves goes to the levels below it."""
    run = _Levels()
    spent = 0.0  # wall time of the level solves, against the budget (not the hint completion)
    for i, level in enumerate(levels):
        if stop is not None and stop.is_set():
            run.stopped = True
            return run
        expr = expression(level)
        model.minimize(expr)
        if i == 0 and complete_hint and len(model.proto.solution_hint.vars):
            completion = new_solver()
            run.completed = _complete_hint(model, completion)
            run.wall += completion.wall_time
        if budget is not None:
            solver.parameters.max_time_in_seconds = max(0.0, budget - spent) / (len(levels) - i)
        status, wall = _solve_level(model, solver, retry_infeasible=i > 0)
        run.wall += wall
        spent += wall
        if stop is not None and stop.is_set():
            run.stopped = True
            return run
        if status in (cp_model.FEASIBLE, cp_model.UNKNOWN):  # stopped by a limit, not by a proof
            run.wall_limited |= (deterministic_time is None
                                 or solver.response_proto.deterministic_time < deterministic_time)
        run.level_statuses.append(solver.status_name(status))
        if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            run.found = True
            run.bounds.append(round(solver.best_objective_bound))
        elif i == 0 and run.completed not in ("OPTIMAL", "FEASIBLE"):
            run.failed = solver.status_name(status)
            return run
        else:
            kept = _keep_previous_level(model, solver)
            run.wall += solver.wall_time
            spent += solver.wall_time
            if stop is not None and stop.is_set():
                run.stopped = True
                return run
            if not kept:
                raise RuntimeError(f"level {level.name}: the solution before it is lost")
            status = cp_model.FEASIBLE
            run.bounds.append(0)  # levels >= 0
        run.statuses.append(status)
        run.values.append(round(solver.value(expr)))
        if i + 1 < len(levels):
            # only the variables the solution covers: a level without variables is a plain int, `expr <= value` then
            # the Python bool True, and `model.add(True)` adds a constant variable; solver.value of it reads past the
            # end of the response and gave a random hint value (2026-12-01, two runs with one seed differed)
            solved = len(model.proto.variables)
            model.add(expr <= run.values[-1])
            _hint_solution(model, solved, solver, model)
    return run


def _chosen_worker(ci: CompiledInstance, solver: cp_model.CpSolver, lits) -> str:
    return next(ci.worker_ids[z] for z, v in lits if solver.boolean_value(v))


def _s_batch_ids(ci: CompiledInstance, solver: cp_model.CpSolver, s_slots) -> dict[int, str]:
    """Per member of an s-batch of two or more: the key of its member with the smallest index (no started batch has
    it)."""
    by_slot: dict[int, list[int]] = defaultdict(list)
    for o, entries in s_slots.items():
        by_slot[next(slot for y, _, slot in entries if solver.boolean_value(y))].append(o)
    return {o: "/".join(ci.op_keys[min(ops)]) for ops in by_slot.values() if len(ops) > 1 for o in ops}


def _workers_of(ci: CompiledInstance, solver: cp_model.CpSolver, b: _Build, frozen, removal, o: int) -> list[str]:
    """The worker per share of operation o: frozen as in the snapshot (a pending removal as chosen), a batch member
    from its slot, otherwise its own choice."""
    if o in frozen:
        ws = list(frozen[o].workers)
        if o in b.frozen_workers:
            ws[removal[o][0]] = _chosen_worker(ci, solver, b.frozen_workers[o])
        elif o in removal:  # a later member of a frozen batch: the removal of its first member
            first = next(q for q in b.frozen_workers if (frozen[q].machine, frozen[q].start, frozen[q].end)
                         == (frozen[o].machine, frozen[o].start, frozen[o].end))
            ws[removal[o][0]] = _chosen_worker(ci, solver, b.frozen_workers[first])
        return ws
    if o in b.slot_of:
        lits = next(sl for y, sl in b.slot_of[o] if solver.boolean_value(y))
        return [_chosen_worker(ci, solver, share) for share in lits]
    return [_chosen_worker(ci, solver, share) for share in b.share_lits.get(o, ())]


def _extract_schedule(ci: CompiledInstance, solver: cp_model.CpSolver, b: _Build, frozen, removal) -> list[Assignment]:
    s_batch_id = _s_batch_ids(ci, solver, b.s_slots)
    schedule = []
    for o in range(ci.n_ops):
        ws = _workers_of(ci, solver, b, frozen, removal, o)
        m = next((m for m, x in b.choice[o] if solver.boolean_value(x)), None)
        order_id, op_id = ci.op_keys[o]
        # a started share with the snapshot's length where it differs from the planned one (the checker reads it)
        lengths = frozen[o].share_lengths if o in frozen else ()
        if not any(sh.kind != "whole" and n != sh.length for sh, n in zip(ci.shares[o], lengths, strict=False)):
            lengths = ()
        schedule.append(Assignment(
            order_id=order_id, op_id=op_id, machine=None if m is None else ci.machine_ids[m],
            start=solver.value(b.starts[o]), end=solver.value(b.ends[o]), workers=tuple(ws), share_lengths=lengths,
            batch=frozen[o].batch if o in frozen else s_batch_id.get(o),
        ))
    return schedule


def _extract_breaks(ci: CompiledInstance, solver: cp_model.CpSolver, break_vars) -> tuple[Break, ...]:
    """One break per (worker, start); a start is a constant (taken, forced) or a variable."""
    return tuple(sorted((Break(worker=ci.worker_ids[z], start=b if isinstance(b, int) else solver.value(b))
                         for z, b in break_vars),
                        key=lambda b: (b.start, b.worker)))


def _value_and_bound(ci: CompiledInstance, objective: Objective, solver: cp_model.CpSolver, schedule, breaks,
                     statuses, values, bounds) -> tuple[int, int]:
    """The objective value of the plan and a lower bound on the optimum."""
    if not objective.levels:
        return round(solver.objective_value), round(solver.best_objective_bound)
    # lexicographic: the combined value from the plan (exact Python integers, weights of (O3)); lower bound: the
    # optimal levels before the first one not proven, that one's bound, 0 below (levels >= 0)
    value = objective.evaluate(ci, schedule, breaks)
    levels = objective.levels
    k = next((i for i, st in enumerate(statuses) if st != cp_model.OPTIMAL), len(levels) - 1)
    weights = level_weights(ci, levels)
    bound = sum(w * v for w, v in zip(weights[:k], values[:k], strict=True)) + (
        weights[k] * bounds[k] if k < len(bounds) else 0)  # a level without solution: no bound from it
    return value, bound


def _new_solver(time_limit: float, workers: int, seed: int, deterministic_time: float | None) -> cp_model.CpSolver:
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = time_limit
    if deterministic_time is not None:
        solver.parameters.max_deterministic_time = deterministic_time
    solver.parameters.num_workers = workers
    solver.parameters.random_seed = seed
    return solver


def _fixed_to_hint(model: cp_model.CpModel) -> cp_model.CpModel:
    """A copy of `model` without hints, with every hinted variable fixed to its hint value."""
    fixed = model.clone()
    fixed.clear_hints()
    for j, value in zip(model.proto.solution_hint.vars, model.proto.solution_hint.values, strict=True):
        fixed.add(fixed.get_int_var_from_proto_index(j) == value)
    return fixed


def _hint_solution(model: cp_model.CpModel, n: int, solver: cp_model.CpSolver, solved: cp_model.CpModel) -> None:
    """Replace the hints of `model` by the solution `solver` found for `solved` (`model` or a clone of it), for the
    first n variables: only those the solution covers (a variable added after the solve has no value)."""
    model.clear_hints()
    for j in range(n):
        model.add_hint(model.get_int_var_from_proto_index(j), solver.value(solved.get_int_var_from_proto_index(j)))


def _calendar(model, ci: CompiledInstance, snapshot: Snapshot | None, horizon: int, per_worker, frozen_time,
              hinted=None):
    """C13 and C14 per worker (math/04_workers.md, math/12_cp-sat.md section 7b): fixed blocks for night and
    weekend; per working day an overtime variable ot in [0, max overtime] and a block [shift end + ot, shift end +
    max overtime); per working day one break (always present, decision 2a of the phase 4 plan), in the window, from t
    on the snapshot's day, the taken one fixed, or at the earliest clear start after the window if none fits (C14^f).
    Every block starts after the frozen work it would hit (an overrun). `hinted` (worker -> worker time of the
    hint) hints overtime and breaks consistent with the hint: without them a hint of starts alone is not completed
    on instances of a few days (2026-11-26). Returns the terms for the objectives
    (`CalendarVars`: overtime per worker and day, the overtime of earlier days, breaks with their day) and
    [(worker, break start)] for the output; constants are plain ints."""
    cal, t = ci.calendar, snapshot.t if snapshot else 0
    taken = {(ci.worker_ids.index(b.worker), day_index(cal, b.start)): b.start for b in snapshot.breaks} if snapshot \
        else {}
    days = [d for d in range(day_index(cal, t), day_index(cal, horizon) + 2) if is_working_day(cal, d)]
    history = [(z, d, b) for (z, d), b in taken.items() if d < days[0]]  # taken on earlier days, kept (C7^b)
    breaks = [(z, b) for z, _, b in history]
    terms = CalendarVars(breaks=[(d, b) for _, d, b in history])
    past = defaultdict(int)  # (worker, day) -> end of its last frozen share, on the days before the model's
    for z in range(len(ci.worker_ids)):
        fz = frozen_time[z]
        for a, e in fz:
            if (d := day_index(cal, a)) < days[0]:
                past[z, d] = max(past[z, d], e)

        def after_frozen(a: int, b: int, fz=fz) -> int:  # a block [a, b) starts after frozen work running into it
            return max([a, *(e for s, e in fz if s < b and e > a)])

        prev = t
        for d in days:
            ds = day_start(cal, d)
            if (a := after_frozen(prev, ds + cal.shift_start)) < ds + cal.shift_start:  # night, weekend
                per_worker[z].append(model.new_fixed_size_interval_var(a, ds + cal.shift_start - a, f"off_{z}_{d}"))
            h_end, latest = ds + cal.shift_end, ds + cal.shift_end + cal.max_overtime
            lb = max([0, *(e - h_end for s, e in fz if s < latest and e > h_end)])
            if lb <= cal.max_overtime:  # C13: shares of the day end by shift end + ot
                ot = model.new_int_var(lb, cal.max_overtime, f"ot_{z}_{d}")
                if hinted:
                    model.add_hint(ot, min(cal.max_overtime, max([lb, *(e - h_end for s, e in hinted.get(z, ())
                                                                       if ds <= s < latest and e > h_end)])))
                per_worker[z].append(model.new_interval_var(h_end + ot, cal.max_overtime - ot, latest,
                                                            f"after_{z}_{d}"))
                terms.overtime.append(ot)
            else:  # a frozen overrun past shift end + max overtime: its overtime is history
                terms.overtime.append(lb)
            prev = latest
            if (z, d) in taken:
                b = taken[z, d]
                per_worker[z].append(model.new_fixed_size_interval_var(b, cal.break_length, f"br_{z}_{d}"))
                breaks.append((z, b))
                terms.breaks.append((d, b))
                continue
            lo, hi = max(ds + cal.break_earliest, t), ds + cal.break_latest
            first = _clear_start(fz, lo, cal.break_length)
            if first <= hi:  # a break in the window (C14)
                b = model.new_int_var(lo, hi, f"br_{z}_{d}")
                if hinted:
                    h = _clear_start(sorted([*fz, *hinted.get(z, ())]), lo, cal.break_length)
                    model.add_hint(b, h if h <= hi else lo)
            elif t <= hi or any(ds <= s < hi for s, _ in fz):  # owed, but nothing fits: forced postponement (C14^f)
                b = first
            else:
                continue  # the snapshot's day after the window with nothing before it: no break owed
            per_worker[z].append(model.new_fixed_size_interval_var(b, cal.break_length, f"brk_{z}_{d}"))
            breaks.append((z, b))
            terms.breaks.append((d, b))
    past_overtime = sum(max(0, e - day_start(cal, d) - cal.shift_end) for (_, d), e in past.items())
    return dataclasses.replace(terms, past_overtime=past_overtime), breaks


def _clear_start(intervals: Sequence[tuple[int, int]], s: int, n: int) -> int:
    """Earliest s' >= s with [s', s' + n) clear of `intervals`."""
    while (e := next((e for a, e in intervals if a < s + n and s < e), None)) is not None:
        s = e
    return s


def _s_batch_slots(b: _Build, s_ops: set[int]) -> None:
    """s-batch slots per step (math/08 C15, spec section 4 (b)): slot j has used u_j, start T_j, end E_j, a machine
    choice g_{j,m} if its step has machines, and one share set over [T_j, E_j) present with u_j. Operation i of a
    family takes exactly one slot j <= i (symmetry), y_{o,j} => S_o = T_j, C_o = E_j and the slot's machine;
    E_j = T_j + p^su u_j + sum_o c_{o,j} with c_{o,j} = (p_{o,m} - p^su) of o if y_{o,j}, else 0; units <= c_s.
    Sets per operation `b.s_slots` [(y_{o,j}, slot shares, slot id)] and `b.slot_of` [(y_{o,j}, slot shares)]."""
    model, ci, horizon = b.model, b.ci, b.horizon
    starts, ends, choice, per_machine = b.starts, b.ends, b.choice, b.per_machine
    families: dict[tuple, list[int]] = defaultdict(list)  # one step, the same shares, with or without machine
    for o in sorted(s_ops):
        families[ci.step[o], ci.shares[o], bool(ci.options[o])].append(o)
    out: dict[int, list[tuple]] = {}
    slot_id = 0
    for (_, shares, on_machine), ops in families.items():
        setup, cap = ci.s_setup[ops[0]], ci.s_capacity[ops[0]]
        machines = sorted({m for o in ops for m, _ in ci.options[o]})
        net = {o: sum((p - setup) * x for (_, x), (_, p) in zip(choice[o], ci.options[o], strict=True))
               if on_machine else ci.fixed_duration[o] - setup for o in ops}
        used, t_slot, e_slot, g, slot_shares, contrib, member = [], [], [], [], [], [], []
        for j in range(len(ops)):
            name = f"s{ops[0]}_{j}"
            used.append(model.new_bool_var(f"u_{name}"))
            t_slot.append(model.new_int_var(0, horizon, f"T_{name}"))
            e_slot.append(model.new_int_var(0, horizon, f"E_{name}"))
            size = model.new_int_var(0, horizon, f"len_{name}")
            model.add(size == e_slot[j] - t_slot[j])
            g.append({m: model.new_bool_var(f"g_{name}_{m}") for m in machines} if on_machine else {})
            if on_machine:
                model.add(sum(g[j].values()) == used[j])
                for m, gm in g[j].items():  # the batch occupies its machine once (C5)
                    per_machine[m].append(model.new_optional_interval_var(t_slot[j], size, e_slot[j], gm,
                                                                         f"slot_{name}_{m}"))
            slot_shares.append(_add_shares(b, name, shares, t_slot[j], e_slot[j], used[j]) if shares else [])
            contrib.append([])
            member.append([])
            if j:
                model.add(used[j] <= used[j - 1])  # symmetry: slots are used from the front
        for i, o in enumerate(ops):
            y = [model.new_bool_var(f"y_s{o}_{j}") for j in range(i + 1)]  # symmetry: operation i uses a slot <= i
            model.add_exactly_one(y)
            x_of = dict(choice[o])
            for j, y_oj in enumerate(y):
                model.add(starts[o] == t_slot[j]).only_enforce_if(y_oj)
                model.add(ends[o] == e_slot[j]).only_enforce_if(y_oj)  # batch availability
                for m, gm in g[j].items():
                    model.add(gm == x_of.get(m, 0)).only_enforce_if(y_oj)
                c = model.new_int_var(0, horizon, f"c_s{o}_{j}")
                model.add(c == net[o]).only_enforce_if(y_oj)
                model.add(c == 0).only_enforce_if(~y_oj)
                contrib[j].append(c)
                member[j].append((o, y_oj))
            out[o] = [(y_oj, slot_shares[j], slot_id + j) for j, y_oj in enumerate(y)]
        for j in range(len(ops)):
            model.add(e_slot[j] == t_slot[j] + setup * used[j] + sum(contrib[j]))  # setup once (C15)
            model.add(sum(y for _, y in member[j]) >= used[j])  # a used slot holds a member
            limit = cap if cap is not None else sum(ci.units[o] for o in ops)
            model.add(sum(ci.units[o] * y for o, y in member[j]) <= limit * used[j])  # units <= c_s
        slot_id += len(ops)
    b.s_slots = out
    for o, entries in out.items():
        b.slot_of[o] = [(y, shares) for y, shares, _ in entries]


class Stopped(RuntimeError):
    """The planner's `stop` event was set: its caller no longer wants the plan."""


def cpsat_planner(
    time_limit: float = 1.0, workers: int = 1, seed: int = 0,
    objective: Objective = MAKESPAN, deterministic_time: float | None = None,
    symmetry: Callable[[CompiledInstance], Sequence[tuple[int, int]]] | None = None,
    stop: threading.Event | None = None,
    call_budget: bool = False,  # see solve
):
    """Planner for the complete rescheduling: planner(ci, snapshot, current_plan) -> new complete plan.

    "CP-SAT with EDD start" (user 2026-12-20, math/12 §7d): the start plan is the better, by the objective, of the
    current plan (`repaired_plan`, if it is feasible from the snapshot) and the EDD + ECT plan. Operations the current
    plan lacks (new orders, phantoms) are placed by EDD + ECT or by CP-SAT, whichever is better. The start plan is the
    hint, and it is returned unless CP-SAT finds a strictly better plan. One worker by default; runs with the same seed
    are reproducible only with a deterministic_time limit (or at OPTIMAL) and one worker (several need
    interleave_search, which _new_solver does not set), not when a wall-clock limit cuts the search (math/12 §7).
    """

    def planner(ci: CompiledInstance, snapshot: Snapshot, current: Sequence[Assignment]) -> Plan:
        def levels(plan: Plan) -> list[int]:
            return [f.evaluate(ci, plan.assignments, plan.breaks) for f in objective.levels or (objective,)]

        settings = {"snapshot": snapshot, "deterministic_time": deterministic_time, "stop": stop,
                    "symmetry": symmetry(ci) if symmetry else (), "call_budget": call_budget}
        edd_plan = dispatch_plan(ci, edd, ect, snapshot)
        repaired, completion = repaired_plan(ci, snapshot, current) if current else None, None
        if current and len(current) < ci.n_ops:
            completion = solve(ci, objective, time_limit, workers, seed, hint=current, complete_only=True, **settings)
            completed = Plan(completion.schedule, completion.breaks)
            if completion.schedule and (repaired is None or levels(completed) < levels(repaired)):
                repaired = completed
        edd_levels, repaired_levels = levels(edd_plan), None if repaired is None else levels(repaired)
        from_edd = repaired_levels is None or edd_levels < repaired_levels
        start, start_levels = (edd_plan, edd_levels) if from_edd else (repaired, repaired_levels)
        result = solve(ci, objective, time_limit, workers, seed, hint=start.assignments, **settings)
        if result.status == "STOPPED":
            raise Stopped("the solve was stopped")
        found = Plan(result.schedule, result.breaks)
        improved = bool(result.schedule) and levels(found) < start_levels
        # the report of the last call, read by the rescheduling right after it (math/07 §5); KEPT: no level found a
        # solution; FALLBACK: not even the start plan could be completed in the model, `solver_status` says why
        planner.last = {"status": result.status if result.schedule else "FALLBACK",
                        "levels": levels(found) if improved else start_levels, "bound": result.bound,
                        "wall_limited": result.wall_limited, "hint_completion": (completion or result).hint_completion,
                        "start": "edd" if from_edd else "repaired", "start_levels": start_levels,
                        "repaired_levels": repaired_levels, "edd_levels": edd_levels, "improved": improved,
                        "level_statuses": list(result.level_statuses)}
        if not result.schedule:
            planner.last["solver_status"] = result.status
        return found if improved else start

    return planner
