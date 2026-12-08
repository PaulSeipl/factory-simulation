"""Day matrix of the realized plans (protocol (146)): one image per block of 5 working days, one row per policy, one
column per day; in a column one lane per machine, worker and "rest" (unattended time of machine-less operations),
time of day downward. Bars labeled "<owner> <operation>"; an operation with unattended time is a light bar with its
worker shares inside (half width), as in simulation.viz.plot_days. Colors: each carrier its own, machine runs grey,
orders by due date.

    uv run python results/smoke-141/plot_days.py [<prefix>]
    uv run python results/smoke-141/plot_days.py <prefix> calls [<policy>]

Mode "calls": one image per complete rescheduling of <policy> (default cpsat-phantoms): the plan the factory got
at the call, 3 working days from the call's day, with the phantoms of that call (hatched; machine-less phantom
operations in the lane "phantom"); the call as a black line, operations ended before it faded. Index of the calls
(trigger, status, phantom operations, levels) in calls.csv next to the images, to pick the telling ones.
"""
import csv
import json
import re
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap, Normalize, to_rgb
from matplotlib.patches import Patch

from simulation.calendar import DAY, day_index, day_start, is_working_day
from simulation.model.compiled import compile_instance
from simulation.model.instance import Instance
from simulation.model.schedule import Schedule
from simulation.viz import BREAK, DAYS, Bar, _calendar_background, _compressed, _windows, assignments_at, shift_bars

HERE = Path(__file__).parent
PREFIX = sys.argv[1] if len(sys.argv) > 1 else "viz"
POLICIES = [p for p in ("rule", "cpsat", "cpsat-phantoms") if (HERE / f"{PREFIX}-{p}-schedule.json").exists()]
CALLS = len(sys.argv) > 2 and sys.argv[2] == "calls"
CALL_POLICY = sys.argv[3] if len(sys.argv) > 3 else "cpsat-phantoms"
OUT = HERE / "fig" / (f"calls-{PREFIX}-{CALL_POLICY}" if CALLS else f"days-{PREFIX}")
OUT.mkdir(parents=True, exist_ok=True)
NIGHT = 30  # minutes the time before and after the working window is squeezed to

inst = Instance.model_validate_json((HERE / f"{PREFIX}-{POLICIES[0]}-instance.json").read_text("utf-8"))
ci = compile_instance(inst)
cal = ci.calendar
plans = {p: Schedule.model_validate_json((HERE / f"{PREFIX}-{p}-schedule.json").read_text("utf-8"))
         for p in POLICIES}
bars = {p: shift_bars(ci, s.assignments, s.breaks)[1] for p, s in plans.items()}
LANES = [*ci.machine_ids, *ci.worker_ids, "rest", *(["phantom"] if CALLS else [])]

due = {o.id: o.due_date for o in inst.orders}
# orders warm (yellow early due date is too light: start at orange), carriers cool, so the two never mix
DUE = LinearSegmentedColormap.from_list("due", plt.get_cmap("YlOrRd")(np.linspace(0.35, 1.0, 64)))
norm = Normalize(min(due.values()) // DAY, max(due.values()) // DAY)
# no greys: runs and breaks are grey
PALETTE = [plt.get_cmap(m)(v) for v in (0.45, 0.7, 0.95) for m in ("Blues", "Greens", "BuPu", "GnBu", "PuBuGn")]
carrier = {c.id: PALETTE[i % len(PALETTE)] for i, c in enumerate(inst.carriers)}


def color(owner: str):
    if owner.startswith("F"):  # phantom
        return "#5b6b8c"
    if owner in carrier:
        return carrier[owner]
    if re.search(r"R\d+$", owner):
        return "0.45"
    return DUE(norm(due[owner] // DAY))


a, b = cal.shift_start, cal.shift_end + cal.max_overtime
f = _compressed([(0, 0.0), (a, NIGHT), (b, NIGHT + b - a), (DAY, 2 * NIGHT + b - a)])
horizon = max(x.end for s in plans.values() for x in s.assignments)
work = [d for d in range(day_index(cal, horizon) + 1) if is_working_day(cal, d)]
x = {n: i for i, n in enumerate(LANES)}


def day_panel(ax, bars, d, title, now=None, labels=True):
    """One day: a lane per machine, worker, rest (and phantom); time of day downward. Phantom bars hatched; with
    `now`, the call as a black line and what ended before it faded."""
    ds = day_start(cal, d)
    fd = lambda t: f(t - ds)  # noqa: E731
    _calendar_background(ax, cal, _windows(cal, ds, ds + DAY), ds, ds + DAY, fd, vertical=True)
    for bar in bars:
        s, e = max(bar.start, ds), min(bar.end, ds + DAY)
        if bar.row not in x or s >= e:
            continue
        ph = bar.owner.startswith("F")
        if bar.kind == "break":
            style = {"color": BREAK}
        elif ph:
            style = {"facecolor": "white", "edgecolor": color(bar.owner), "hatch": "////"}
        else:
            c = color(bar.owner)
            style = ({"facecolor": (*to_rgb(c), 0.2), "edgecolor": c} if bar.kind == "unattended"
                     else {"facecolor": c, "edgecolor": "white", "hatch": "xx" if bar.kind == "overtime" else None})
        ax.bar(x[bar.row] + 0.2 * bar.inner, fd(e) - fd(s), bottom=fd(s), width=0.4 if bar.inner else 0.8,
               linewidth=0.8, zorder=2, alpha=0.3 if now is not None and bar.end <= now and not ph else 1.0, **style)
        if bar.label and fd(e) - fd(s) >= 22:
            ax.text(x[bar.row] - 0.2 * (bar.kind == "unattended"), (fd(s) + fd(e)) / 2, bar.label,
                    rotation=90, ha="center", va="center", fontsize=5.5, zorder=3)
    if now is not None and ds <= now < ds + DAY:
        ax.axhline(fd(now), color="black", linewidth=1.5, zorder=4)
    ax.set_xticks(range(len(LANES)), LANES, rotation=90, fontsize=7)
    ax.set_xlim(-0.5, len(LANES) - 0.5)
    ax.set_ylim(f(DAY), 0)
    ax.set_title(title, fontsize=9)
    ax.grid(axis="y", alpha=0.3)
    if labels:
        ticks = [0, *range(a, b, 60), b, DAY]
        ax.set_yticks([f(m) for m in ticks], [f"{m // 60}:{m % 60:02}" for m in ticks], fontsize=7)


def legend(fig, axes, phantoms=False):
    handles = [Patch(facecolor="0.8", edgecolor="0.3", label="unattended (light, outlined)"),
               Patch(facecolor="0.3", label="worker share (solid)"),
               Patch(facecolor="0.6", hatch="xx", edgecolor="white", label="overtime"),
               Patch(color=BREAK, label="break"), Patch(color="0.45", label="machine run"),
               Patch(facecolor=PALETTE[0], label="carrier: own color each")]
    if phantoms:
        handles.append(Patch(facecolor="white", edgecolor="#5b6b8c", hatch="////", label="phantom"))
    fig.legend(handles=handles, loc="outside lower center", ncol=len(handles), fontsize=9, frameon=False)
    fig.colorbar(plt.cm.ScalarMappable(cmap=DUE, norm=norm), ax=axes, location="bottom", fraction=0.015, shrink=0.4,
                 label="order: due day (index)")


def phantom_bars(ops):
    """Bars of the phantom operations [owner, op, machine, start, end(, workers)] of one call."""
    out = []
    for owner, op, m, s, e, *ws in ops:
        out.append(Bar(m or "phantom", s, e, "unattended" if m else "attended", f"{owner} {op}", op, owner=owner))
        out += [Bar(w, s, e, "attended", f"{owner} {op}", op, owner=owner) for w in (ws[0] if ws else ())]
    return out


if not CALLS:
    for block in range(0, len(work), 5):
        days = work[block:block + 5]
        fig, axes = plt.subplots(len(POLICIES), len(days), figsize=(0.62 * len(LANES) * len(days) + 1.5,
                                                                    9 * len(POLICIES)), sharey=True, squeeze=False,
                                 layout="constrained")
        for r, p in enumerate(POLICIES):
            for j, (ax, d) in enumerate(zip(axes[r], days, strict=False)):
                day_panel(ax, bars[p], d, f"{p}: {DAYS[d % 7]} day {d}", labels=j == 0)
        legend(fig, axes)
        fig.savefig(OUT / f"days_{days[0]:02d}-{days[-1]:02d}.png", dpi=100)
        plt.close(fig)
else:
    def lines(path):
        return [json.loads(v) for v in path.read_text("utf-8").splitlines() if v]

    history = lines(next((HERE / PREFIX).glob(f"*/plans/{CALL_POLICY}-3.jsonl")))
    replans = lines(HERE / f"{PREFIX}-{CALL_POLICY}-replans.jsonl")
    ph_path = HERE / f"{PREFIX}-{CALL_POLICY}-phantoms.jsonl"
    phantoms = {r["t"]: r["ops"] for r in lines(ph_path)} if ph_path.exists() else {}
    with (OUT / "calls.csv").open("w", newline="", encoding="utf-8") as fh:
        out = csv.writer(fh)
        out.writerow(["image", "t", "day", "triggers", "status", "phantom_ops", "levels"])
        for n, call in enumerate(replans):
            t = call["t"]
            real, brk = assignments_at(history, t)
            bs = shift_bars(ci, real, brk)[1] + phantom_bars(phantoms.get(t, []))
            d0 = day_index(cal, t)
            days = [d for d in range(d0, d0 + 10) if is_working_day(cal, d)][:3]
            fig, axes = plt.subplots(1, 3, figsize=(0.62 * len(LANES) * 3 + 1.5, 10), sharey=True, squeeze=False,
                                     layout="constrained")
            info = call.get("planner") or {}
            for j, (ax, d) in enumerate(zip(axes[0], days, strict=True)):
                day_panel(ax, bs, d, f"{DAYS[d % 7]} day {d}", now=t, labels=j == 0)
            name = f"call_{n:03d}_t{t}.png"
            tod = t - day_start(cal, d0)  # time of day: t = 0 is the shift start of day 0, not midnight
            fig.suptitle(f"{CALL_POLICY}, call {n} at t = {t} (day {d0}, {tod // 60}:{tod % 60:02}): "
                         f"{'+'.join(call['triggers'])}, {info.get('status', '-')}, "
                         f"{len(phantoms.get(t, []))} phantom operations", fontsize=11)
            legend(fig, axes, phantoms=True)
            fig.savefig(OUT / name, dpi=90)
            plt.close(fig)
            out.writerow([name, t, d0, "+".join(call["triggers"]), info.get("status", ""),
                          len(phantoms.get(t, [])), " ".join(map(str, info.get("levels", [])))])
print("written:", len(list(OUT.glob("*.png"))), "images in", OUT)  # noqa: T201
