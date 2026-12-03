"""Plan views of the short smoke runs (protocol (144)): why CP-SAT with phantoms ends worse than the rule.

    uv run python results/smoke-141/plot_plans.py [<prefix>]

Reads <prefix>-<policy>-{schedule.json, instance.json, replans.jsonl, phantoms.jsonl} and <prefix>/<config>/plans/
written by run.py (default prefix "viz"); writes PNGs to fig/. Views as in notebooks/build_11_plan_views.py:
1. realized plan per resource, both policies; 2. busy minutes per resource and working day; 3. planned margin to the
due date per order over the calls; 4. the CP-SAT plan with its phantoms at every arrival call; 5. realized margin
per order by nesting day.
"""
import json
import re
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

from simulation.calendar import DAY, day_index, day_start, is_working_day
from simulation.control.phantoms import _working_day_end
from simulation.model.compiled import compile_instance
from simulation.model.instance import Instance
from simulation.model.schedule import Schedule
from simulation.viz import _calendar_background, _squeezed, assignments_at

HERE = Path(__file__).parent
PREFIX = sys.argv[1] if len(sys.argv) > 1 else "viz"
POLICIES = ("rule", "cpsat", "cpsat-phantoms")
FIG = HERE / "fig"
FIG.mkdir(exist_ok=True)


def lines(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text("utf-8").splitlines() if x] if p.exists() else []


def load(policy: str) -> dict:
    f = lambda s: HERE / f"{PREFIX}-{policy}-{s}"  # noqa: E731
    history = lines(next((HERE / PREFIX).glob(f"*/plans/{policy}-3.jsonl")))
    replans = lines(f("replans.jsonl"))
    return {"history": history, "replans": replans,
            "arrivals": [d["t"] for d in replans if "arrival" in d["triggers"]],
            "phantoms": {r["t"]: r["ops"] for r in lines(f("phantoms.jsonl"))},
            "realized": Schedule.model_validate_json(f("schedule.json").read_text("utf-8")).assignments,
            "instance": Instance.model_validate_json(f("instance.json").read_text("utf-8"))}


runs = {p: load(p) for p in POLICIES if (HERE / f"{PREFIX}-{p}-schedule.json").exists()}
inst = runs[next(iter(runs))]["instance"]  # the same orders in both: nesting does not depend on the planner
ci = compile_instance(inst)
cal = ci.calendar
orders = {o.id: o for o in inst.orders}
nested = {o.id: o.arrival for o in inst.orders}
for c in inst.carriers:
    nested[c.id] = nested[c.parts[0][0]]
for r in inst.runs:
    nested[r.id] = nested[r.carriers[0]]
PH = re.compile(r"F(\d+)(.*)$")
serves: dict[str, set[str]] = {}
for o in range(ci.n_ops):
    for k in ci.op_orders[o]:
        serves.setdefault(ci.op_keys[o][0], set()).add(ci.order_ids[k])


def cohort(owner: str) -> int:
    m = PH.match(owner)
    return int(m.group(1)) if m else nested[owner]


times = sorted({nested[o] for o in orders} | {cohort(p[0]) for r in runs.values() for ops in r["phantoms"].values()
                                              for p in ops})
CMAP = plt.get_cmap("viridis")
color = {t: CMAP(0.9 * i / max(1, len(times) - 1)) for i, t in enumerate(times)}
WORKERS = sorted({w for r in runs.values() for a in r["realized"] for w in a.workers})
LANES = [*ci.machine_ids, *WORKERS]
horizon = max(a.end for r in runs.values() for a in r["realized"])
WINDOWS, T0, T1, F = _squeezed(cal, 0, horizon, 60)


def lanes_of(owner, op, machine, workers=()):
    return ([machine] if machine else []) + list(workers)


def panel(ax, ops, phantoms=(), t=None, labels=True):
    """One lane per machine and worker on the squeezed calendar; real bars solid, phantoms hatched, by cohort."""
    _calendar_background(ax, cal, WINDOWS, T0, T1, F)
    y = {m: i for i, m in enumerate(LANES)}
    for group, ph in ((ops, False), (phantoms, True)):
        for owner, _, m, s, e, ws in group:
            c = color[cohort(owner)]
            done = t is not None and e <= t and not ph
            for lane in lanes_of(owner, _, m, ws):
                ax.barh(y[lane], F(e) - F(s), left=F(s), height=0.36 if ph else 0.7, zorder=2, linewidth=0.5,
                        **({"facecolor": "none", "edgecolor": c, "hatch": "/////"} if ph
                           else {"color": c, "alpha": 0.35 if done else 1.0}))
    if t is not None:
        ax.axvline(F(t), color="0.1", linewidth=1.2, zorder=3)
        ax.axvline(F(_working_day_end(cal, t, 5)), color="0.1", linestyle=":", linewidth=1.2, zorder=3)
    ax.set_yticks(range(len(LANES)), LANES, fontsize=7)
    ax.tick_params(labelleft=labels)
    ax.set_ylim(len(LANES) - 0.5, -0.5)
    ax.set_xlim(F(T0), F(T1))
    ax.set_xticks([F((a + b) / 2) for a, b in WINDOWS], [str(day_index(cal, a)) for a, _ in WINDOWS], fontsize=7)


def legend(fig, **kw):
    handles = [Patch(color=color[t], label=f"nested day {t // DAY}") for t in times]
    handles += [Patch(facecolor="none", edgecolor="0.3", hatch="/////", label="phantom"),
                Patch(color="0.5", alpha=0.35, label="finished"), Line2D([], [], color="0.1", label="call (now)"),
                Line2D([], [], color="0.1", linestyle=":", label="window end (cut)")]
    fig.legend(handles=handles, ncol=min(9, len(handles)), fontsize=7, frameon=False, **kw)


def realized(run):
    return [(a.order_id, a.op_id, a.machine, a.start, a.end, a.workers) for a in run["realized"]]


def plan(run, t):
    return [(a.order_id, a.op_id, a.machine, a.start, a.end, a.workers) for a in assignments_at(run["history"], t)[0]]


def order_end(ops):
    end = {}
    for owner, _, _, _, e, _ in ops:
        for oid in serves.get(owner, ()):
            end[oid] = max(end.get(oid, 0), e)
    return end


# 1. realized plans
fig, axes = plt.subplots(len(runs), 1, figsize=(22, 2.2 + 0.32 * len(LANES) * len(runs)), sharex=True,
                         layout="constrained", squeeze=False)
for ax, (k, run) in zip(axes[:, 0], runs.items(), strict=True):
    panel(ax, realized(run))
    ax.set_title(f"{k}: realized plan (x: day; nights and days off squeezed to 1 h)", fontsize=9, loc="left")
legend(fig, loc="outside lower center")
fig.savefig(FIG / "1_realized.png", dpi=110)

# 2. busy minutes per lane and working day
work_days = [d for d in range(day_index(cal, horizon) + 1) if is_working_day(cal, d)]


def busy(ops):
    out = np.zeros((len(LANES), len(work_days)))
    for owner, _, m, s, e, ws in ops:
        for lane in lanes_of(owner, _, m, ws):
            for j, d in enumerate(work_days):
                out[LANES.index(lane), j] += max(0, min(e, day_start(cal, d) + DAY) - max(s, day_start(cal, d)))
    return out


fig, axes = plt.subplots(len(LANES), 1, figsize=(14, 1.3 * len(LANES)), sharex=True, layout="constrained")
w = 0.8 / len(runs)
for i, (k, run) in enumerate(runs.items()):
    b = busy(realized(run))
    for row, ax in enumerate(axes):
        ax.bar(np.arange(len(work_days)) + (i - (len(runs) - 1) / 2) * w, b[row] / 60, w, label=k)
for row, ax in enumerate(axes):
    ax.set_ylabel(LANES[row], fontsize=7, rotation=0, ha="right")
    ax.tick_params(labelsize=7)
axes[0].legend(fontsize=7, ncol=len(runs))
axes[-1].set_xticks(range(len(work_days)), [str(d) for d in work_days], fontsize=7)
axes[-1].set_xlabel("working day (index); busy hours realized, unattended runs over the night included")
fig.savefig(FIG / "2_busy.png", dpi=110)

# 3. planned margin to the due date over the calls
fig, axes = plt.subplots(1, len(runs), figsize=(9 * len(runs), 4.5), sharey=True, layout="constrained", squeeze=False)
for ax, (k, run) in zip(axes[0], runs.items(), strict=True):
    track = {}
    for d in run["replans"]:
        for oid, e in order_end(plan(run, d["t"])).items():
            track.setdefault(oid, []).append((d["t"], (orders[oid].due_date - e) / 60))
    for oid, pts in track.items():
        x, y = zip(*pts, strict=True)
        ax.plot([F(v) for v in x], y, marker="o", ms=2, linewidth=0.9, color=color[nested[oid]], alpha=0.8)
    ax.axhline(0, color="#d03b3b", linewidth=1)
    ax.set_title(f"{k}: planned margin to the due date at every complete rescheduling", fontsize=9, loc="left")
    ax.set_xticks([F((a + b) / 2) for a, b in WINDOWS], [str(day_index(cal, a)) for a, _ in WINDOWS], fontsize=7)
    ax.set_xlabel("call (day)")
axes[0, 0].set_ylabel("due date - planned end [h] (above 0: on time)")
legend(fig, loc="outside lower center")
fig.savefig(FIG / "3_margin.png", dpi=110)

# 4. CP-SAT plan with phantoms at every arrival call
if "cpsat-phantoms" in runs and runs["cpsat-phantoms"]["phantoms"]:
    run = runs["cpsat-phantoms"]
    calls = run["arrivals"]
    fig, axes = plt.subplots(len(calls), 1, figsize=(22, (0.3 * len(LANES) + 0.6) * len(calls)), sharex=True,
                             layout="constrained", squeeze=False)
    for ax, t in zip(axes[:, 0], calls, strict=True):
        ph = [(o, op, m, s, e, ()) for o, op, m, s, e in run["phantoms"].get(t, [])]
        panel(ax, plan(run, t), ph, t)
        ax.set_title(f"cpsat-phantoms: plan at arrival call t = {t} (day {t // DAY}), {len(ph)} phantom operations",
                     fontsize=8, loc="left")
    legend(fig, loc="outside lower center")
    fig.savefig(FIG / "4_phantom_plans.png", dpi=90)

# 5. realized margin per order
fig, ax = plt.subplots(figsize=(10, 4), layout="constrained")
for i, (k, run) in enumerate(runs.items()):
    end = order_end(realized(run))
    ids = sorted(end, key=lambda o: (nested[o], o))
    ax.scatter(np.arange(len(ids)) + 0.2 * i, [(orders[o].due_date - end[o]) / 60 for o in ids], s=12, label=k)
ax.axhline(0, color="#d03b3b", linewidth=1)
ax.set_xticks(range(len(ids)), ids, rotation=90, fontsize=6)
ax.set_ylabel("due date - realized end [h]")
ax.legend(fontsize=8)
fig.savefig(FIG / "5_realized_margin.png", dpi=110)
print("figures:", sorted(p.name for p in FIG.glob("*.png")))  # noqa: T201
