"""Builds and executes notebooks/11_plan_views.ipynb with the kernel runner of notebook 08. Run from the project root:

    uv run python notebooks/build_11_plan_views.py

Views of the rolling plans of notebook 10 (user 2026-11-27): how the plan develops from call to call, where the
phantoms sit and what becomes of them, carriers, capacity reserved ahead. Only loads stored episodes from
notebooks/results/10/ that have a plan history (history.jsonl); computes nothing."""

import json

from build_08_s_batches_and_forecast import HERE, run

OUT = HERE / "11_plan_views.ipynb"

CELLS = [
("md", """# Views of the rolling plans

The proof-of-concept episodes of notebook 10 (schöne Welt, 5 nesting days + 3 run-out, 15 s per level), for which
the plan of every call is stored: **plain** CP-SAT and **phantom-loaded** (phantoms for the next 4 nesting days,
cut at 5 working days, [33](../math/33_order-release-interface.md) (N6)), and the same two with the GA as planner
(`-ga`, [14](../math/14_genetic-algorithm.md); one core, 60 s per call against CP-SAT's 15 s per level on all
threads), each also with the stability rule (`-stable`, [05](../math/05_rescheduling-frozen-part.md) §6: frozen
horizon of one working day with p-batches open, promised shipping cutoffs as an objective level), where computed.
The small multiples show the phantom-loaded runs only. The views:

1. the plan at every call side by side on the machines (small multiples), phantoms hatched;
2. phantom against reality: where the phantom of a day was planned and where its real carriers then went;
3. capacity booked ahead per call and working day, real and phantom;
4. how much the plan moves from one call to the next (nervousness);
5. the promised end of every order over the calls;
6. carriers: how long a carrier lives, and where an order's flow time goes.

Colors: one color per **nesting day** (cohort; sequential, early = dark), the same for the phantoms of that day and
for the real orders, carriers and runs that replace them."""),
("code", """%matplotlib inline
import json
import re
from statistics import mean

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

from phantom_runs import RESULTS, config, final_instance, name
from simulation.calendar import DAY, day_index, day_start, is_working_day
from simulation.control.phantoms import _working_day_end
from simulation.model.compiled import compile_instance
from simulation.model.schedule import Schedule
from simulation.viz import _calendar_background, _hour_ticks, _squeezed, assignments_at

RUNS = {m: cfg for m in (b + st for b in ("plain", "phantom-loaded", "plain-ga", "phantom-loaded-ga")
                         for st in ("", "-stable"))
        if (RESULTS / name(cfg := config(m, 5, 3, 15, 60)) / "history.jsonl").exists()}
inst = final_instance(RUNS["plain"])  # the same orders in both: arrivals and nesting do not depend on the planner
ci = compile_instance(inst)
cal = ci.calendar
nested = {o.id: o.arrival for o in inst.orders}
for c in inst.carriers:
    nested[c.id] = nested[c.parts[0][0]]
for r in inst.runs:
    nested[r.id] = nested[r.carriers[0]]
PH = re.compile(r"F(\\d+)(.*)$")


def cohort(owner):
    \"\"\"Nesting time of an owner (order, carrier, run, or phantom F<t>...).\"\"\"
    m = PH.match(owner)
    return int(m.group(1)) if m else nested[owner]


def load(cfg):
    out = RESULTS / name(cfg)
    lines = lambda f: [json.loads(x) for x in (out / f).read_text("utf-8").splitlines()]  # noqa: E731
    calls = lines("calls.jsonl")
    return {"history": lines("history.jsonl"), "calls": [c["t"] for c in calls],
            "phantoms": {r["t"]: r["ops"] for r in lines("phantoms.jsonl")},
            "realized": Schedule.model_validate_json((out / "schedule.json").read_text("utf-8")).assignments}


runs = {k: load(cfg) for k, cfg in RUNS.items()}
WITH_PHANTOMS = [k for k in runs if k.startswith("phantom")]
MULTIPLES = [k for k in runs if k.startswith("phantom-loaded")]  # the small multiples: one column each
print("runs:", list(runs))
times = sorted({cohort(k) for k in nested} | {cohort(p[0]) for r in runs.values() for ops in r["phantoms"].values()
                                                for p in ops})
CMAP = plt.get_cmap("viridis")
color = {t: CMAP(0.9 * i / max(1, len(times) - 1)) for i, t in enumerate(times)}
MACHINES = list(ci.machine_ids)
horizon = max(a.end for r in runs.values() for a in r["realized"])
WINDOWS, T0, T1, F = _squeezed(cal, 0, horizon, 60)


def plan(run, t):
    \"\"\"Real (owner, op, machine, start, end) of the plan at call t, and the phantoms of that call.\"\"\"
    real = [(a.order_id, a.op_id, a.machine, a.start, a.end) for a in assignments_at(run["history"], t)[0]]
    return real, [tuple(p) for p in run["phantoms"].get(t, [])]


def machine_panel(ax, real, phantoms, t=None, labels=True):
    \"\"\"One lane per machine on the squeezed calendar; real bars solid, phantoms hatched, colored by cohort.\"\"\"
    _calendar_background(ax, cal, WINDOWS, T0, T1, F)
    y = {m: i for i, m in enumerate(MACHINES)}
    for ops, ph in ((real, False), (phantoms, True)):
        for owner, _, m, s, e in ops:
            if m is None:
                continue
            c = color[cohort(owner)]
            done = t is not None and e <= t and not ph
            ax.barh(y[m], F(e) - F(s), left=F(s), height=0.36 if ph else 0.7, zorder=2, linewidth=0.5,
                    **({"facecolor": "none", "edgecolor": c, "hatch": "/////"} if ph
                       else {"color": c, "alpha": 0.35 if done else 1.0}))
    if t is not None:
        ax.axvline(F(t), color="0.1", linewidth=1.2, zorder=3)
        ax.axvline(F(_working_day_end(cal, t, 5)), color="0.1", linestyle=":", linewidth=1.2, zorder=3)
    ax.set_yticks(range(len(MACHINES)), MACHINES, fontsize=7)
    ax.tick_params(labelleft=labels)
    ax.set_ylim(len(MACHINES) - 0.5, -0.5)
    ax.set_xlim(F(T0), F(T1))
    ax.set_xticks([F((a + b) / 2) for a, b in WINDOWS], [str(day_index(cal, a)) for a, _ in WINDOWS], fontsize=7)


def cohort_legend(fig, **kw):
    handles = [Patch(color=color[t], label=f"nested day {t // DAY}") for t in times]
    handles += [Patch(facecolor="none", edgecolor="0.3", hatch="/////", label="phantom"),
                Patch(color="0.5", alpha=0.35, label="finished"), Line2D([], [], color="0.1", label="call (now)"),
                Line2D([], [], color="0.1", linestyle=":", label="window end (cut)")]
    fig.legend(handles=handles, ncol=min(8, len(handles)), fontsize=7, frameon=False, **kw)"""),
("md", """## 1. The plan at every call, side by side

One panel per call (rows) and planner (columns), the whole run on one squeezed calendar (x: day index; nights and
days off squeezed to an hour). Solid bars: the real plan the factory got, faded once finished; hatched thin bars:
the phantoms of that call. Read down a column to see the plan develop; a hatched block of one color is replaced
one call later by solid bars of the same color when its day is nested."""),
("code", """calls = runs["plain"]["calls"]  # the same nesting times in every run
fig, axes = plt.subplots(len(calls), len(MULTIPLES), figsize=(8 * len(MULTIPLES), 1.05 * len(calls) + 1),
                         sharex=True, sharey=True, layout="constrained", squeeze=False)
for i, t in enumerate(calls):
    for j, k in enumerate(MULTIPLES):
        real, ph = plan(runs[k], t)
        machine_panel(axes[i, j], real, ph, t, labels=j == 0)
        axes[i, j].set_title(f"{k}: call t = {t} (day {t // DAY})", fontsize=8, loc="left")
cohort_legend(fig, loc="outside lower center")
plt.show()"""),
("md", """## 2. Phantom against reality

For every nesting day: the start of each carrier and run operation as the **last phantom plan** before the day was
nested planned it (x), against the start of the same operation of the **real** carrier in the plan made at its
nesting (y). Phantom and real carriers are matched by their name within the day (`F<t>C1` and `P<k>C1`, the same
nesting rule) and the operation. On the diagonal the phantom plan was kept; above it the real work starts later than
reserved. Only operations the phantom kept (before its cut) can be compared."""),
("code", """def pairs_of(run):
    pairs = []
    for t in run["calls"]:
        before = [c for c in run["calls"] if c < t and any(cohort(p[0]) == t for p in run["phantoms"][c])]
        if not before:
            continue
        ph = {(PH.match(p[0]).group(2), p[1]): p[3] for p in run["phantoms"][before[-1]] if cohort(p[0]) == t}
        real, _ = plan(run, t)
        for owner, op, m, s, e in real:
            if owner in nested and owner not in {o.id for o in inst.orders} and nested[owner] == t:
                key = (re.sub(r"^P\\d+", "", owner), op)
                if key in ph:
                    pairs.append((t, key, ph[key], s))
    return pairs


fig, axes = plt.subplots(1, len(WITH_PHANTOMS), figsize=(6.5 * len(WITH_PHANTOMS), 6), layout="constrained",
                         squeeze=False)
ticks = [(a + b) // 2 for a, b in WINDOWS]
for ax, k in zip(axes[0], WITH_PHANTOMS, strict=True):
    pairs = pairs_of(runs[k])
    for t, _, x, y in pairs:
        ax.scatter(F(x), F(y), s=14, color=color[t])
    lo, hi = min(F(min(x, y)) for *_, x, y in pairs), max(F(max(x, y)) for *_, x, y in pairs)
    ax.plot([lo, hi], [lo, hi], color="0.5", linewidth=1, linestyle="--")
    ax.set_xticks([F(t) for t in ticks], [str(day_index(cal, t)) for t in ticks], fontsize=7)
    ax.set_yticks([F(t) for t in ticks], [str(day_index(cal, t)) for t in ticks], fontsize=7)
    ax.set_xlabel("start in the last phantom plan (day, squeezed)")
    ax.set_ylabel("start in the real plan at nesting (day, squeezed)")
    ax.set_aspect("equal")
    ax.set_title(k, fontsize=9, loc="left")
    late = [y - x for *_, x, y in pairs]
    print(f"{k}: {len(pairs)} operations; real start minus phantom start: median {sorted(late)[len(late) // 2]} min, "
          f"on time or earlier {sum(d <= 0 for d in late)}")
cohort_legend(fig, loc="outside lower center")
plt.show()"""),
("md", """## 3. Capacity booked ahead

Per call (rows) and working day from the call on (columns): machine minutes the plan books on the two mills, real
on the left, phantom in the middle, their share on the right. The same color scale for real and phantom. The
phantoms reserve the mills days ahead, where the real orders are not known yet."""),
("code", '''def booked(ops, t, days=8, machines=("mill1", "mill2")):
    d0 = day_index(cal, t)
    work = [d for d in range(d0, d0 + 3 * days) if is_working_day(cal, d)][:days]
    out = np.zeros(days)
    for owner, _, m, s, e in ops:
        if m in machines:
            for i, d in enumerate(work):
                a, b = max(s, day_start(cal, d), t), min(e, day_start(cal, d) + DAY)
                out[i] += max(0, b - a)
    return out


books = {k: (np.array([booked(plan(runs[k], t)[0], t) for t in runs[k]["calls"]]),
             np.array([booked(plan(runs[k], t)[1], t) for t in runs[k]["calls"]])) for k in WITH_PHANTOMS}
vmax = max(m.max() for pair in books.values() for m in pair)  # one scale for every heatmap of minutes
fig, axes = plt.subplots(len(books), 3, figsize=(15, 3.4 * len(books)), sharey=True, layout="constrained",
                         squeeze=False)
for row, (k, (real, ph)) in zip(axes, books.items(), strict=True):
    for ax, m, title in ((row[0], real, "real"), (row[1], ph, "phantom")):
        im = ax.imshow(m, aspect="auto", cmap="Blues", vmin=0, vmax=vmax)
        ax.set_title(f"{k}, {title}: mill minutes booked", fontsize=9, loc="left")
    fig.colorbar(im, ax=row[:2], label="mill minutes (2 mills)")
    with np.errstate(invalid="ignore", divide="ignore"):
        share = np.where(real + ph > 0, ph / (real + ph), np.nan)
    im = row[2].imshow(share, aspect="auto", cmap="Oranges", vmin=0, vmax=1)
    row[2].set_title(f"{k}: phantom share", fontsize=9, loc="left")
    fig.colorbar(im, ax=row[2])
    for ax in row:
        ax.set_xticks(range(real.shape[1]), [f"+{i}" for i in range(real.shape[1])])
        ax.set_xlabel("working day from the call")
    row[0].set_yticks(range(len(runs[k]["calls"])), [f"day {t // DAY}" for t in runs[k]["calls"]])
plt.show()'''),
("md", """## 4. Nervousness: how much the plan moves

Per call: of the real operations that were planned before and have not started, how many the new plan moves, and
by how much in total (hours). A planner that keeps its promises moves little; the phantoms should move less, since
they reserve room for the next day's orders. A large total shift is mostly a repair: a call that ended
FEASIBLE with tardy orders (level 1 above 0, notebook 10) is pulled back by the next one (phantom-loaded day 9: O21
and O22 about 3 days earlier)."""),
("code", '''def moves(run):
    rows = []
    for prev, t in zip(run["calls"], run["calls"][1:]):
        a = {(x[0], x[1]): x[3] for x in plan(run, prev)[0]}
        b = {(x[0], x[1]): x[3] for x in plan(run, t)[0]}
        moved = [abs(b[k] - s) for k, s in a.items() if k in b and s >= t and b[k] != s]
        rows.append((t, len(moved), sum(moved) / 60, sum(1 for k, s in a.items() if k in b and s >= t)))
    return rows


fig, axes = plt.subplots(1, 2, figsize=(13, 3.4), layout="constrained")
w = 0.8 / len(runs)
for j, (k, run) in enumerate(runs.items()):
    rows = moves(run)
    x = np.arange(len(rows)) + (j - (len(runs) - 1) / 2) * w
    axes[0].bar(x, [r[1] / max(1, r[3]) for r in rows], w, label=k)
    axes[1].bar(x, [r[2] for r in rows], w, label=k)
for ax, lab in ((axes[0], "share of open operations moved"), (axes[1], "total shift [h]")):
    ax.set_xticks(range(len(rows)), [f"day {r[0] // DAY}" for r in rows])
    ax.set_ylabel(lab)
    ax.legend(fontsize=8)
plt.show()'''),
("md", """## 5. The promised end over the calls

Per order: its planned end at every call from its nesting on, as margin to its due date (hours; above 0 on time).
One line per order, colored by nesting day; one panel per run. Flat lines are stable promises."""),
("code", '''orders = {o.id: o for o in inst.orders}
serves = {}
for o in range(ci.n_ops):
    for k in ci.op_orders[o]:
        serves.setdefault(ci.op_keys[o][0], set()).add(ci.order_ids[k])
fig, axes = plt.subplots(1, len(runs), figsize=(7 * len(runs), 4), sharey=True, layout="constrained", squeeze=False)
for ax, (k, run) in zip(axes[0], runs.items(), strict=True):
    track = {}
    for t in run["calls"]:
        end = {}
        for owner, _, _, s, e in plan(run, t)[0]:
            for oid in serves.get(owner, ()):
                end[oid] = max(end.get(oid, 0), e)
        for oid, e in end.items():
            track.setdefault(oid, []).append((t, (orders[oid].due_date - e) / 60))
    for oid, pts in track.items():
        x, y = zip(*pts, strict=True)
        ax.plot([F(v) for v in x], y, marker="o", ms=2.5, linewidth=1, color=color[nested[oid]], alpha=0.8)
    ax.axhline(0, color="#d03b3b", linewidth=1)
    ax.set_title(k, fontsize=9, loc="left")
    ax.set_xticks([F((a + b) / 2) for a, b in WINDOWS], [str(day_index(cal, a)) for a, _ in WINDOWS], fontsize=7)
    ax.set_xlabel("call (day)")
axes[0, 0].set_ylabel("planned margin to the due date [h]")
cohort_legend(fig, loc="outside lower center")
plt.show()'''),
("md", """## 6. Carriers: life and flow time

Left: how long a carrier lives from its first to its last operation (hours, realized), plates and blanks, per
planner. Right: an order's flow time from nesting to its end, split into before its carriers form, bound to a
carrier (the persistent batch), and after it is separated (median hours over the orders)."""),
("code", '''fig, axes = plt.subplots(1, 2, figsize=(13, 4), layout="constrained")
data, labels = [], []
split = {}
for k, run in runs.items():
    life = {}
    for a in run["realized"]:
        lo, hi = life.get(a.order_id, (a.start, a.end))
        life[a.order_id] = (min(lo, a.start), max(hi, a.end))
    for kind, pat in (("plate", r"C\\d+$"), ("blank", r"B\\d+$")):
        data.append([(e - s) / 60 for c, (s, e) in life.items() if c not in orders and re.search(pat, c)])
        labels.append(f"{k}\\n{kind}")
    parts = []
    for oid in orders:
        carriers = [life[c] for c in serves if c not in orders and oid in serves[c] and c in life
                    and not re.search(r"R\\d+$", c)]
        if not carriers or oid not in life:
            continue
        form, sep, end = min(s for s, _ in carriers), max(e for _, e in carriers), life[oid][1]
        parts.append(((form - nested[oid]) / 60, (sep - form) / 60, max(0, end - sep) / 60))
    split[k] = [float(np.median([p[i] for p in parts])) for i in range(3)]
axes[0].boxplot(data, tick_labels=labels)
axes[0].set_ylabel("carrier life [h]")
left = np.zeros(len(split))
for i, (lab, c) in enumerate(zip(("before the carrier", "bound to carriers", "after separating"),
                                 ("#8a8984", "#2a78d6", "#1baf7a"), strict=True)):
    v = [split[k][i] for k in split]
    axes[1].barh(list(split), v, left=left, color=c, label=lab)
    left += v
axes[1].set_xlabel("median hours of an order's flow time (wall clock, nights included)")
axes[1].legend(fontsize=8, loc="lower right")
plt.show()'''),
]


if __name__ == "__main__":
    nb = {"cells": run(CELLS), "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python",
                                                            "name": "python3"}},
          "nbformat": 4, "nbformat_minor": 5}
    OUT.write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
