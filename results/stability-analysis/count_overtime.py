"""Count 2 of protocol (265): realized overtime per working day (worker share minutes after 17:30) against the
tardiness the plan shows at the first complete rescheduling of that day (`metrics.tardy_days`, `total_tardiness` of
the REPLAN record). Per arm: the first day the plan shows tardy days, the first day with >= 60 min overtime, and the
mean overtime on the days around the first planned tardiness.

    uv run python results/stability-analysis/count_overtime.py <plans dir> <policy> <seed> ..."""
import collections
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from load_run import load

from simulation.model.compiled import share_interval

ORIGIN, S1, DAY = 480, 1050, 1440


def series(plans, name):
    _, ci, hist, R = load("ablation-daily-load95", plans, name)
    ot = collections.Counter()
    for a in R:
        o = ci.op_index[a["order_id"], a["op_id"]]
        lens = a.get("share_lengths") or [sh.length for sh in ci.shares[o]]
        for sh, n, w in zip(ci.shares[o], lens, a["workers"]):
            if w is None:
                continue
            s, e = share_interval(sh._replace(length=n), a["start"], a["end"])
            d = (ORIGIN + s) // DAY
            ot[d] += max(0, e - max(s, d * DAY - ORIGIN + S1))
    planned = {}
    for h in hist:
        if h["type"] == "REPLAN":
            planned.setdefault((ORIGIN + h["t"]) // DAY, h["metrics"]["tardy_days"])
    return ot, planned


if __name__ == "__main__":
    plans, pols, seeds = sys.argv[1], sys.argv[2].split(","), sys.argv[3:]
    for p in pols:
        for s in seeds:
            ot, pl = series(plans, f"{p}-{s}")
            days = sorted(d for d in set(ot) | set(pl) if d % 7 < 5)
            first_t = next((d for d in days if pl.get(d, 0) > 0), None)
            first_o = next((d for d in days if ot[d] >= 60), None)
            line = " ".join(f"{d}:{pl.get(d, '-')}/{ot[d]}" for d in days if d <= 30)
            print(f"{p}-{s}: first planned tardy day={first_t} first day ot>=60={first_o} total ot={sum(ot.values())}"
                  f"\n   day:planned tardy days/overtime min  {line}", flush=True)
