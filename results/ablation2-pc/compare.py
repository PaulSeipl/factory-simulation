"""Paired comparison of the ablation runs (protocol (246)): arm minus `full` per seed, mean, all values, and the
two-sided exact sign-flip p; `full-repeat` minus `full` (seed 101) shows the noise of one repeat.

    uv run python results/ablation2-pc/compare.py > results/ablation2-pc/compare.log"""
import json
import sys
from itertools import product
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "stability-analysis"))
from load_run import load  # noqa: E402

from simulation.arrival_generator import nesting_times  # noqa: E402
from simulation.control.stability import order_ends  # noqa: E402
from simulation.model.schedule import Assignment  # noqa: E402

NAME = "ablation2-daily-load95"
SEEDS, ARMS = range(101, 107), ("no-triggers", "no-stability")
METRICS = ("measured_tardy_days", "measured_tardy", "measured_buffer_shortfall", "near_term_changed", "near_term_share",
           "promise_tardy", "promise_tardy_days", "promise_days_after_due", "reschedulings", "planner_time", "overtime",
           "measured_lead_time")

rows = {}
for f in (HERE / NAME / "rows").glob("*.json"):
    r = json.loads(f.read_text(encoding="utf-8"))
    rows[r["policy"], r["seed"]] = r
assert len(rows) == 19 and len({(r["config_hash"], r["commit"], r["host"]) for r in rows.values()}) == 1
for s in SEEDS:  # the same orders in every arm
    assert len({(r["orders"], r["operations"], r["measured_orders"]) for (_, x), r in rows.items() if x == s}) == 1, s


def p_value(d):
    """Exact sign-flip test on the mean: share of the 2^n sign patterns with a mean at least as far from 0."""
    seen = abs(sum(d)) - 1e-9
    return sum(abs(sum(x * y for x, y in zip(d, signs))) >= seen for signs in product((1, -1), repeat=len(d))) / 2 ** len(d)


def fmt(v):
    return " ".join(f"{x:9.4g}" if isinstance(x, float) and abs(x) < 10 else f"{x:9.0f}" for x in v)


for m in METRICS:
    full = [rows["full", s][m] for s in SEEDS]
    print(f"\n{m}\n  {'full':20}{fmt(full)}   mean {sum(full) / 6:.4g}")
    for arm in ARMS:
        v = [rows[arm, s][m] for s in SEEDS]
        d = [x - y for x, y in zip(v, full, strict=True)]
        print(f"  {arm:20}{fmt(v)}   mean {sum(v) / 6:.4g}")
        print(f"  {'  minus full':20}{fmt(d)}   mean {sum(d) / 6:+.4g}   p {p_value(d):.3f}")
    print(f"  {'full-repeat - full':20}{fmt([rows['full-repeat', 101][m] - full[0]])}")

print("\nmeasured orders; of these finished after the last arrival (nesting time)")
for arm in ("full", *ARMS):
    out = []
    for s in SEEDS:
        config, ci, _, realized = load(NAME, str(HERE / NAME / "plans"), f"{arm}-{s}")
        days = config.days
        times = nesting_times(config.arrivals, 10**7)
        lo, hi = times[days.warmup], times[days.warmup + days.measure - 1]
        last = times[days.warmup + days.measure + days.runout - 1]
        ends = order_ends(ci, [Assignment.model_validate(a) for a in realized])
        measured = [k for k, a in zip(ci.order_ids, ci.arrival, strict=True) if lo <= a <= hi]
        assert len(measured) == rows[arm, s]["measured_orders"], (arm, s, len(measured))
        out.append(f"{sum(ends[k] > last for k in measured)}/{len(measured)}")
    print(f"  {arm:20}", *out)
