"""Builds and executes notebooks/10_phantoms.ipynb with the kernel runner of notebook 08. Run from the project root:

    uv run python notebooks/build_10_phantoms.py

The episodes come from notebooks/phantom_runs.py and are stored in notebooks/results/10/. The proof of concept
(one week) is computed here if missing (about 10 minutes); the full run (four weeks) only loaded, since it takes
hours: start it with `uv run python notebooks/phantom_runs.py <mode> 20 5 15 60`."""

import json

from build_08_s_batches_and_forecast import HERE, run

OUT = HERE / "10_phantoms.ipynb"

CELLS = [
("md", """# Phantom orders in the rolling CP-SAT plan

The schöne Welt ([21](../math/21_instance-generator.md) §6): every working day 4 orders of 5 telescopes, nested at
12:00, due at the 5th cutoff after acceptance; 3 workers, 2 mills, 1 printer; no disturbances; every accepted order
is bound at the next nesting. CP-SAT replans completely at every nesting time (the rolling window: the started part
is frozen, [12](../math/12_cp-sat.md)).

Two planners:

- **plain**: CP-SAT, lexicographic (total tardiness, overtime, cutoff buffer of 60 minutes).
- **phantom**: the same CP-SAT with the orders forecast for the next 4 nesting days as phantoms
  ([33](../math/33_order-release-interface.md) (N6)): own plates and print run, no s-batch operations, cut at 5
  working days after the call, the rest as an earlier due date; objective (real tardiness, phantom tardiness,
  overtime, cutoff buffer of the real orders). The forecast equals the real arrivals here: **perfect foresight**, an
  upper bound of what a forecast can bring.
- **phantom-loaded**: the same, but the cut is read from one rule plan per call of the work in progress and all
  phantom days (a phantom waits behind the real orders and the earlier phantoms) instead of each phantom day alone in
  an empty shop (user 2026-11-26, to compare).

If CP-SAT finds no plan within its limit, the rule plan (SPT + ECT) from the snapshot is used (status FALLBACK).

A measurement window of nesting days, then a run-out with arrivals going on; metrics only for the orders nested in
the window. Proof of concept: 5 + 3 days; full run: 20 + 5 days; 15 s per level (and as much again for the hint
completion). Results are stored in
`notebooks/results/10/` call by call."""),
("code", """%matplotlib inline
import csv
import json
from pathlib import Path

import matplotlib.pyplot as plt

from phantom_runs import RESULTS, config, episode, name

POC = [config(mode, 5, 3, 15, 60) for mode in ("plain", "phantom", "phantom-loaded")]
POC_GA = [config(mode, 5, 3, 15, 60) for mode in ("plain-ga", "phantom-ga", "phantom-loaded-ga")]  # GA, 60 s per call
POC_STABLE = [config(mode + "-stable", 5, 3, 15, 60)
              for mode in ("plain", "phantom-loaded", "plain-ga", "phantom-loaded-ga")]
# the full runs computed so far: the buffer raised (user 2026-11-27), the phantoms with more time per level
FULL = [config("plain", 20, 5, 15, b) for b in (60, 480, 1380)] + [
    config(mode, 20, 5, sec, b) for mode in ("phantom", "phantom-loaded")
    for sec, b in ((15, 60), (30, 480), (30, 1380))]
COLORS = {"plain": "#2a78d6", "phantom": "#eb6834", "phantom-loaded": "#1baf7a"}
COLORS |= {f"{k}-ga": c for k, c in COLORS.items()}  # GA runs: the same color, dashed
COLORS |= {f"{k}-stable": c for k, c in COLORS.items()}  # with the stability rule: the same color
STYLE = {60: ":", 480: "--", 1380: "-"}  # line style per buffer


def label(cfg):
    return f"{cfg['mode']} b{cfg['buffer']} {cfg['sec']:g}s"
DAY = 1440


def load(cfg, compute=True):
    out = RESULTS / name(cfg)
    if not (out / "summary.json").exists():
        if not compute:
            return None
        episode(cfg)
    calls = [json.loads(line) for line in (out / "calls.jsonl").read_text("utf-8").splitlines()]
    with open(out / "orders.csv", encoding="utf-8") as f:
        orders = list(csv.DictReader(f))
    return {"summary": json.loads((out / "summary.json").read_text("utf-8")), "calls": calls, "orders": orders}


def report(runs):
    print(f"{'planner':26} {'measured':>8} {'tardy':>5} {'days late':>9} {'overtime':>8} {'margin p10':>10} "
          f"{'median':>6} {'<buffer':>7} {'calls':>5} {'fallback':>8} {'max s':>5} {'run s':>6}")
    for cfg, r in runs:
        m = [o for o in r["orders"] if o["measured"] == "1"]
        margin = sorted(int(o["margin"]) for o in m)
        calls = r["calls"]
        print(f"{label(cfg):26} {len(m):8} {sum(int(o['days_late']) > 0 for o in m):5} "
              f"{sum(int(o['days_late']) for o in m):9} {r['summary']['metrics']['overtime']:8} "
              f"{margin[len(margin) // 10]:10} {margin[len(margin) // 2]:6} {sum(x < cfg['buffer'] for x in margin):7} "
              f"{len(calls):5} {sum(c['status'] == 'FALLBACK' for c in calls):8} {max(c['seconds'] for c in calls):5} "
              f"{r['summary']['seconds']:6}  violations {r['summary']['violations']}")


def plot_wip(runs, title):
    fig, ax = plt.subplots(figsize=(9, 3.2))
    for cfg, r in runs:
        t, w = zip(*r["summary"]["mill_wip"], strict=True)
        ax.plot([x / DAY for x in t], w, ms=3, label=label(cfg), color=COLORS[cfg["mode"]],
                ls="--" if "-ga" in cfg["mode"] else STYLE.get(cfg["buffer"], "-"),
                marker="s" if cfg["mode"].endswith("-stable") else "o")
    ax.set_xlabel("day (nesting time)")
    ax.set_ylabel("mill minutes to do")
    ax.set_title(title)
    ax.legend()
    plt.show()


poc = [(cfg, load(cfg)) for cfg in POC]"""),
("md", """## 1. Proof of concept: one week

Per planner: orders nested in the window, of them tardy and the missed cutoffs in total; overtime minutes of the
whole run; margin = minutes from the end to the shipping cutoff (10th percentile and median; `<buffer` counts the
orders closer than the 60-minute buffer); planner calls, of them fallbacks, the longest call and the whole run in
seconds; violations of the realized schedule (checker)."""),
("code", """report(poc)
plot_wip(poc, "Mill work still to do at each nesting time (proof of concept)")"""),
("md", """Seconds per planner call and the phantom operations in each model (0 for plain)."""),
("code", """fig, ax = plt.subplots(figsize=(9, 3))
for cfg, r in poc:
    ax.plot([c["t"] / DAY for c in r["calls"]], [c["seconds"] for c in r["calls"]], marker="o", label=cfg["mode"],
            color=COLORS[cfg["mode"]])
ax.set_xlabel("day")
ax.set_ylabel("seconds per call")
ax.legend()
plt.show()
for cfg, r in poc:
    print(cfg["mode"], [c["phantom_ops"] for c in r["calls"]], [c["status"] for c in r["calls"]])"""),
("md", """### The same week with the GA

The BRKGA of [14](../math/14_genetic-algorithm.md) as planner, with and without phantoms, the same objectives (user
2026-11-27). One core and 60 s per call, against CP-SAT's 15 s per level (at most 60 s without the hint completion)
on all threads. Loaded only if computed: `uv run python notebooks/phantom_runs.py plain-ga 5 3 15 60` (and
`phantom-ga`, `phantom-loaded-ga`)."""),
("code", """poc_ga = [(cfg, r) for cfg in POC_GA if (r := load(cfg, compute=False)) is not None]
if poc_ga:
    report(poc + poc_ga)
    plot_wip(poc + poc_ga, "Mill work still to do at each nesting time: CP-SAT (solid) and GA (dashed)")
else:
    print("not computed yet")"""),
("md", """### The same week with the stability rule

[05](../math/05_rescheduling-frozen-part.md) §6 (user 2026-11-28), the same for every planner: a frozen horizon of
one working day (what the current plan starts before the same time next working day keeps machine, times and
workers; p-batches and what follows them stay open; an s-batch only whole) and promises (the first plan holding an
order promises the cutoff it ends before; missing it is a level below the real tardiness). Per call: operations the
horizon fixed and orders ending after their promise."""),
("code", """poc_stable = [(cfg, r) for cfg in POC_STABLE if (r := load(cfg, compute=False)) is not None]
if poc_stable:
    report(poc + poc_ga + poc_stable)
    for cfg, r in poc_stable:
        print(f"{cfg['mode']:26} frozen {[c['frozen'] for c in r['calls']]}  broken {[c['broken'] for c in r['calls']]}")
else:
    print("not computed yet")"""),
("md", """## 2. Full run: four weeks

Loaded only if computed (it takes hours); start with `uv run python notebooks/phantom_runs.py plain 20 5 15 60` and
`... phantom 20 5 15 60` and `... phantom-loaded 20 5 15 60`, then rebuild the notebook."""),
("code", """full = [(cfg, r) for cfg in FULL if (r := load(cfg, compute=False)) is not None]  # those computed so far
if full:
    report(full)
    plot_wip(full, "Mill work still to do at each nesting time (four weeks)")
else:
    print("not computed yet")"""),
("md", """## 3. Persistent batches and the rolling window

The proof-of-concept run of **phantom-loaded**, with the plan the factory got at every call (`history.jsonl`,
user 2026-11-27). First the realized schedule: one row per print run and carrier (plate `C`, blank `B`), a light
band from its first to its last operation; then one row per order, its own operations dark and, hatched in the
carrier's color, the time its parts are bound to a run or carrier: the persistent batch dependency from the forming
operation to the separating one ([03](../math/03_carriers.md)). Nights and days off are squeezed to an hour."""),
("code", """from phantom_runs import final_instance
from simulation.check.feasibility import check_schedule
from simulation.control.phantoms import _working_day_end
from simulation.model.compiled import compile_instance
from simulation.model.schedule import Schedule
from simulation.viz import assignments_at, plot_carrier_flow, plot_days

SHOW = POC[2]  # phantom-loaded, one week
out = RESULTS / name(SHOW)
ci_show = compile_instance(final_instance(SHOW))
realized = Schedule.model_validate_json((out / "schedule.json").read_text("utf-8"))
history = [json.loads(line) for line in (out / "history.jsonl").read_text("utf-8").splitlines()]
phantoms = {r["t"]: r["ops"] for r in map(json.loads, (out / "phantoms.jsonl").read_text("utf-8").splitlines())}
print("violations of the realized schedule:", len(check_schedule(ci_show, realized.assignments,
                                                                 breaks=realized.breaks)))
plot_carrier_flow(ci_show, realized.assignments, title="Realized schedule: runs, carriers and the orders bound to them")
plt.show()"""),
("md", """### The plan at every call

At every nesting time CP-SAT replans (solid line: now). Shown is the plan the factory got then, from one day before
the call to the end of the window the phantoms are cut at (dotted line, 5 working days, (N6)); operations finished
by then grey, the phantoms of this call faint below the real orders. A phantom is planned only up to its cut, so its
rows end early; it is replaced by the real order at its nesting."""),
("code", """cal = ci_show.calendar
for t in sorted(phantoms):
    plan, _ = assignments_at(history, t)
    end = _working_day_end(cal, t, SHOW["window"])
    plot_carrier_flow(ci_show, plan, t0=max(0, t - DAY), t1=end + 240, now=t, window_end=end, phantoms=phantoms[t],
                      title=f"Plan at the call t = {t} (day {t // DAY})")
    plt.show()"""),
("md", """### Calendar view of the window

The same plans as a calendar: one column per working day of the window, time of day downward, one lane per machine and
worker; attended, unattended and overtime as in notebook 08. Phantoms are not shown here: their instance exists only
inside the planner call. For two calls, to keep the notebook short."""),
("code", """for t in sorted(phantoms)[1:3]:
    plan, breaks = assignments_at(history, t)
    plot_days(ci_show, [a for a in plan if a.end > t], breaks, days=5, start=t, working_days_only=True,
              title=f"Plan at t = {t}: the next 5 working days")
    plt.show()"""),
]


if __name__ == "__main__":
    nb = {"cells": run(CELLS), "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python",
                                                            "name": "python3"}},
          "nbformat": 4, "nbformat_minor": 5}
    OUT.write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
