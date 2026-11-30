"""Snapshot of the factory at time t: what a planner may see when it replans (math/13_des.md, section 6).

Finished operations are fixed with their realized times (they are in the past). Running operations
are frozen: machine and start are fixed, but only the expected end is given, computed from the
planned processing time, never from the scenario. Operations that have not started are free.
"""

from collections.abc import Sequence
from typing import TYPE_CHECKING

from pydantic import BaseModel, ConfigDict, NonNegativeInt, model_serializer

from simulation.model.compiled import CompiledInstance, s_batch_length
from simulation.model.schedule import Assignment, Break

if TYPE_CHECKING:  # the DES uses snapshots itself, so its module is imported for type checking only
    from simulation.sim.des import SimState


class FrozenOperation(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")
    order_id: str
    op_id: str
    machine: str | None  # None: operation without machine
    start: NonNegativeInt
    end: NonNegativeInt  # realized if finished, expected if running
    running: bool
    # worker per share; None for a share not started yet (the removal of a running oven may still change)
    workers: tuple[str | None, ...] = ()
    # length per share: realized if the share is done (observed), expected if it runs (a running prefix at least
    # until t + 1), planned if not started; empty: the planned lengths (math/04_workers.md)
    share_lengths: tuple[int, ...] = ()
    batch: str | None = None  # s-batch id of the plan (math/08); the members of a started batch keep it

    @model_serializer(mode="wrap")
    def _omit_batch(self, handler):
        data = handler(self)
        if self.batch is None:
            data.pop("batch", None)
        return data


class Snapshot(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")
    instance: str
    t: NonNegativeInt
    frozen: tuple[FrozenOperation, ...]  # finished and running operations; all others are free
    # breaks started at or before t, with their realized starts (math/04_workers.md); planned ones not yet started
    # are not part of them: the planner decides them anew
    breaks: tuple[Break, ...] = ()
    # the breaks of the plan in force not started yet, for information (set by the rescheduling; planners ignore
    # them): the frozen horizon keeps those before its end (math/05 §3, user 2026-11-28)
    planned_breaks: tuple[Break, ...] = ()
    # why the rescheduling runs (the REPLAN triggers, e.g. "arrival", "work_shift"), for information (set by the
    # rescheduling): a planner may spend less time on a triggered call (math/05 §3, user 2026-11-29)
    triggers: frozenset[str] = frozenset()


def snapshot(ci: CompiledInstance, plan: Sequence[Assignment], state: SimState,
             breaks: Sequence[Break] = (), share_len: Sequence[Sequence[int]] = (),
             finished: dict[tuple[str, str], "FrozenOperation"] | None = None) -> Snapshot:
    """`breaks`: the planned breaks of the run, in the order of state.break_start. `share_len`: the realized share
    lengths of the DES, read only for shares that are done (the past). `finished`: the entries of finished operations
    from earlier snapshots of the same run, reused and filled in (a finished operation's entry never changes: its
    times, workers and share lengths are realized, and a new plan must keep it, C7)."""
    machine = {(a.order_id, a.op_id): a.machine for a in plan}
    workers = {(a.order_id, a.op_id): a.workers for a in plan}
    batch = {(a.order_id, a.op_id): a.batch for a in plan}
    leader = {q: batch[0] for batch in state.started_batch.values() for q in batch}
    frozen = []
    for o, (order_id, op_id) in enumerate(ci.op_keys):
        start, end = state.start[o], state.end[o]
        if start is None:
            continue
        if end is not None and finished is not None and (hit := finished.get((order_id, op_id))) is not None:
            frozen.append(hit)
            continue
        m = machine[order_id, op_id]
        first = leader.get(o, o)  # a batch's shares are carried by its first operation
        started = [state.end[o] is not None or (first, i) in state.share_done or (first, i) in state.worker_on
                   for i in range(len(ci.shares[o]))]
        if end is None:
            # expected end from the planned duration; an overrunning operation ends at t + 1 at the earliest, one
            # whose removal (suffix) has not started at t + its planned length, one whose removal started at that
            # start + its planned length
            m_idx = None if m is None else ci.machine_index[m]
            planned = ci.fixed_duration[o] if m is None else dict(ci.options[o])[m_idx]
            if batch[order_id, op_id] is not None and ci.s_setup[o] is not None:  # an s-batch: its whole length
                planned = s_batch_length(ci, next(b for b in state.started_batch.values() if o in b), m_idx)
            rest = next((sh.length for sh, s in zip(ci.shares[o], started, strict=True)
                         if sh.kind == "suffix" and not s), 1)
            end = max(start + planned, state.t + rest)
            if (suffix_start := state.suffix_start.get(first)) is not None:  # a removal started late: its own end
                end = max(end, suffix_start + next(sh.length for sh in ci.shares[o] if sh.kind == "suffix"))
        lengths = []
        for i, sh in enumerate(ci.shares[o]):
            if share_len and (state.end[o] is not None or (first, i) in state.share_done):
                lengths.append(share_len[first][i])  # done: observed
            elif sh.kind == "whole":
                lengths.append(end - start)
            elif sh.kind == "prefix" and (first, i) in state.worker_on:
                lengths.append(max(sh.length, state.t + 1 - start))  # running: expected, overrun seen until t + 1
            else:
                lengths.append(sh.length)  # suffix running or not started: planned
        frozen.append(FrozenOperation(
            order_id=order_id, op_id=op_id, machine=m, start=start, end=end, running=state.end[o] is None,
            workers=tuple(w if done else None for w, done in zip(workers[order_id, op_id], started, strict=True)),
            share_lengths=tuple(lengths) if ci.shares[o] else (), batch=batch[order_id, op_id],
        ))
        if state.end[o] is not None and finished is not None:  # `end` above may be an expected end
            finished[order_id, op_id] = frozen[-1]
    taken = tuple(Break(worker=b.worker, start=s) for b, s in zip(breaks, state.break_start, strict=True)
                  if s is not None)
    return Snapshot(instance=ci.name, t=state.t, frozen=tuple(frozen), breaks=taken)


def with_frozen_horizon(snapshot: Snapshot, current: Sequence[Assignment], until: int,
                        open_ops: frozenset[tuple[str, str]] = frozenset()) -> Snapshot:
    """The snapshot with a frozen horizon (math/05 §6, user 2026-11-28): every operation of the current plan that
    has not started and is planned to start before `until` is fixed with its planned machine, times and workers, as
    if it ran (Shiau, Chen & Fan 2026, Zotero F5VQRD7Z: machine and start time kept); the planner plans the rest
    around them. Operations in `open_ops` stay free (p-batches: further carriers may join a run). The planned breaks
    (`planned_breaks`) starting before `until` are kept too, as if taken. Moved here from the MES bridge (its
    decision 19)."""
    done = {(f.order_id, f.op_id) for f in snapshot.frozen}
    extra = tuple(
        FrozenOperation(order_id=a.order_id, op_id=a.op_id, machine=a.machine, start=a.start, end=a.end, running=True,
                        workers=a.workers, share_lengths=a.share_lengths, batch=a.batch)
        for a in current
        if (key := (a.order_id, a.op_id)) not in done and key not in open_ops and a.start < until
    )
    breaks = tuple(b for b in snapshot.planned_breaks if b.start < until and b not in snapshot.breaks)
    if not extra and not breaks:
        return snapshot
    return snapshot.model_copy(update={"frozen": snapshot.frozen + extra, "breaks": snapshot.breaks + breaks})
