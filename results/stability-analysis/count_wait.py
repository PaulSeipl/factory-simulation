"""Count 1 of protocol (265): resource idle time while the next operation on that resource is ready and only waits
for its planned start (the DES starts an operation at its planned start, not when it becomes ready).

Per realized operation q: ready r_q = max(release, realized ends of its predecessors). A minute x in [r_q, S_q) is
"waiting for the plan" if every resource q needs at its start is idle at x: its machine (a run blocks its machine
from setup to removal, C9) and the workers of its shares that start at S_q, in the regular shift outside 12:00-13:00
(break window, conservative). Per worker: the union of such minutes over the operations it would start (minute grid),
summed over working days with a backlog >= 100 (as in summary.py). Machines: the same per mill.

    uv run python results/stability-analysis/count_wait.py <plans dir> <policy> <seed> ..."""
import statistics as st
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from daily import profile
from load_run import load

from simulation.model.compiled import share_interval

ORIGIN, S0, S1, DAY = 480, 480, 1050, 1440


def in_shift(x):
    d, m = divmod(ORIGIN + x, DAY)
    return d % 7 < 5 and S0 <= m < S1 and not 720 <= m < 780


def counts(plans, name):
    _, ci, _, R = load("ablation-daily-load95", plans, name)
    by_key = {(a["order_id"], a["op_id"]): a for a in R}
    end = max(a["end"] for a in R)
    wbusy = {w: bytearray(end + 1) for w in ci.worker_ids}
    mbusy = {m: bytearray(end + 1) for m in ci.machine_ids}
    group_span = {}
    for g in ci.machine_groups:
        parts = [by_key[ci.op_keys[q]] for q in g]
        for q in g:
            group_span[q] = (parts[0]["start"], parts[-1]["end"])
    for a in R:
        o = ci.op_index[a["order_id"], a["op_id"]]
        if a["machine"]:
            s, e = group_span.get(o, (a["start"], a["end"]))
            mbusy[a["machine"]][s:e] = b"\x01" * (e - s)
        lens = a.get("share_lengths") or [sh.length for sh in ci.shares[o]]
        for sh, n, w in zip(ci.shares[o], lens, a["workers"]):
            if w is not None:
                s, e = share_interval(sh._replace(length=n), a["start"], a["end"])
                wbusy[w][s:e] = b"\x01" * (e - s)
    wwait = {w: bytearray(end + 1) for w in ci.worker_ids}
    mwait = {m: bytearray(end + 1) for m in ci.machine_ids}
    for a in R:
        o = ci.op_index[a["order_id"], a["op_id"]]
        if o in group_span and group_span[o][0] != a["start"]:
            continue  # a later part of a run follows its head (C9)
        r = max([ci.release[o]] + [by_key[ci.op_keys[p]]["end"] for p in ci.predecessors[o]])
        lens = a.get("share_lengths") or [sh.length for sh in ci.shares[o]]
        ws = [w for sh, n, w in zip(ci.shares[o], lens, a["workers"])
              if w is not None and share_interval(sh._replace(length=n), a["start"], a["end"])[0] == a["start"]]
        m = a["machine"]
        for x in range(r, a["start"]):
            if (ws and not in_shift(x)) or any(wbusy[w][x] for w in ws) or (m and mbusy[m][x]):
                continue
            for w in ws:
                wwait[w][x] = 1
            if m:
                mwait[m][x] = 1
    days = {d for d, _, _, bl in profile(plans, name) if bl >= 100}
    def per_day(arr):
        return sum(1 for x, v in enumerate(arr) if v and (ORIGIN + x) // DAY in days) / max(1, len(days)) / 60
    return len(days), {w: per_day(v) for w, v in wwait.items()}, {m: per_day(v) for m, v in mwait.items()}


if __name__ == "__main__":
    plans, pols, seeds = sys.argv[1], sys.argv[2].split(","), sys.argv[3:]
    for p in pols:
        W, M = [], []
        for s in seeds:
            n, w, m = counts(plans, f"{p}-{s}")
            W.append(sum(w.values())); M.append(sum(v for k, v in m.items() if k.startswith("mill")))
            print(f"  {p}-{s} days={n} worker h/day " + " ".join(f"{k}:{v:.2f}" for k, v in w.items())
                  + " | machine h/day " + " ".join(f"{k}:{v:.2f}" for k, v in m.items()), flush=True)
        print(f"{p:14s} worker-hours/day waiting for the plan (sum of workers) = {st.mean(W):.2f} {[round(x, 2) for x in W]}"
              f" | mill-hours/day = {st.mean(M):.2f}", flush=True)
