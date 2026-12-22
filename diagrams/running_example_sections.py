"""Route sections of the running example for thesis chapter 4 (seipl27/Running-example-claims-v2.md).

Each 4.2 subsection zooms on the section of the route it needs, with only the model components introduced so far.
Every section is a small instance with illustrative durations (minutes), planned by CP-SAT for the makespan and
checked by the feasibility checker before it is drawn. Writes data/instances/running-example-sections/*.json and
one Gantt strip per section to ../seipl27/Bilder/:

- running-example-s1-instance.pdf (4.2.1): the instance of s1 as precedence graph, eligible mills and times;
- running-example-s1-base.pdf (4.2.1): milling of the primary parts of A and B on two mills, base problem;
- running-example-s3-carriers.pdf (4.2.3): print run R1 and the mill runs of the blanks K1, K2;
- running-example-s4-workers.pdf (4.2.4): R1 with one worker; the shift ends during the printing;
- running-example-s5-sbatch.pdf (4.2.5): polishing of A and B as one s-batch, singletons for comparison;
- running-example-s6-dynamics.pdf (4.2.6): the plan of s3 at a rescheduling time t during the printing.

Every machine run has a setup and a removal, as in the configuration of the main experiments (main2-*).

    uv run python diagrams/running_example_sections.py
"""

import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402
from matplotlib.textpath import TextPath  # noqa: E402
from running_example import FIGS, INK, KIND, MM, ROOT, WIDTH, canvas, link, node  # noqa: E402

from simulation.check.feasibility import check_schedule  # noqa: E402
from simulation.model.compiled import compile_instance  # noqa: E402
from simulation.model.instance import Instance  # noqa: E402
from simulation.model.schedule import Assignment  # noqa: E402
from simulation.objectives import MAKESPAN, Objective, horizon_bound, lexicographic  # noqa: E402
from simulation.planners.cpsat import solve  # noqa: E402

OUT = ROOT / "data" / "instances" / "running-example-sections"
# Illustrative calendar, deliberately not the case calendar (Calendar defaults are company facts, not cleared).
CAL = {"origin": 420, "shift_start": 420, "shift_end": 960, "break_earliest": 660, "break_latest": 720,
       "break_length": 30, "max_overtime": 0, "cutoff": 720, "working_days": [0, 1, 2, 3, 4]}
NAMES = {"mill1": "milling, side 1", "mill2": "milling, side 2", "print": "printing", "saw": "sawing",
         "separate": "separation", "polish_pri": "polishing", "setup": "setup", "removal": "removal"}


def _parts(primary_times=None):
    """One secondary part and four primary parts; `primary_times`: step -> minutes per part for the run estimate."""
    return [{"id": "c", "type": "secondary"}] + [{"id": f"n{i}", "type": "primary"}
                                                  | ({"times": primary_times} if primary_times else {})
                                                  for i in range(1, 5)]


MILL_PART = 15  # minutes per primary part and milling side: K1 (8 parts) mills 120, K2 (4 parts) 60
EXACT = {"fixed": 0, "share": 1}  # run estimate = sum of the part times (math/03, runs per carrier)
SHORT = {"separate": "sep.", "saw": "saw"}  # two-line labels for short worker boxes
SIDE = {"mill1": "side 1", "mill2": "side 2"}  # short labels for short mill boxes


MILL1, MILL2 = {"M1": 120, "M2": 180}, {"M1": 60, "M2": 90}  # same per step and mill for both orders
ROW = {"P": "printer", "M1": "$m_1$", "M2": "$m_2$"}  # lowercase: $M_o$ is the eligible set in the thesis


def s1_base() -> dict:
    """Base problem: each order mills its own primary parts, side 1 then side 2; both mills eligible for every
    milling, durations differ only between the mills (per step and machine, as assumed in 4.1). One first side
    goes to the slower M2: waiting for M1 would end at 300 instead of 240."""
    return {"schema_version": "0.8", "name": "s1-base", "time_unit": "min", "machines": ["M1", "M2"], "orders": [
        {"id": k, "operations": [
            {"id": "mill1", "step": "mill_blank", "options": MILL1},
            {"id": "mill2", "step": "mill_flipped", "options": MILL2, "predecessors": ["mill1"]}]}
        for k in "AB"]}


def _printing(duration: int, attended: bool) -> dict:
    step = {"options": {"P": duration}, "runs": "given", "setup": 60, "removal": 30}
    return step | ({"setup_attended": True, "removal_attended": True} if attended else {})


def s3_carriers() -> dict:
    ops = [{"id": "print", "step": "print", "scope": "carrier", "role": "form", "carries": "secondary"},
           {"id": "saw", "step": "saw", "scope": "carrier", "role": "separate", "carries": "secondary",
            "predecessors": ["print"]},
           {"id": "mill1", "step": "mill_blank", "scope": "carrier", "role": "form", "carries": "primary"},
           {"id": "mill2", "step": "mill_flipped", "scope": "carrier", "carries": "primary", "predecessors": ["mill1"]},
           {"id": "separate", "step": "separate", "scope": "carrier", "role": "separate", "carries": "primary",
            "predecessors": ["mill2"]}]
    manual = {"options": {}, "duration": 30, "runs": "per_carrier", "worker": {"whole": True}}
    return {"schema_version": "0.8", "name": "s3-carriers", "time_unit": "min", "machines": ["P", "M1", "M2"],
            "workers": ["W"],
            "orders": [{"id": k, "parts": _parts(dict.fromkeys(("mill_blank", "mill_flipped"), MILL_PART)),
                        "operations": ops} for k in "ABC"],
            "carrier_steps": {
                "print": _printing(180, attended=False),  # short, so the mill runs decide the makespan
                "saw": manual, "separate": manual,
                "mill_blank": {"options": {"M1": 120, "M2": 120}, "runs": "per_carrier", "setup": 30, "removal": 30,
                               "estimator": EXACT},
                "mill_flipped": {"options": {"M1": 120, "M2": 120}, "runs": "per_carrier", "setup": 30, "removal": 30,
                                 "estimator": EXACT}},
            "carriers": [{"id": "P1", "parts": [["A", "c"], ["B", "c"]]}, {"id": "P2", "parts": [["C", "c"]]},
                         {"id": "K1", "parts": [[k, f"n{i}"] for k in "AB" for i in range(1, 5)]},
                         {"id": "K2", "parts": [["C", f"n{i}"] for i in range(1, 5)]}],
            "runs": [{"id": "R1", "step": "print", "carriers": ["P1", "P2"]}]}


def s4_workers() -> dict:
    ops = [{"id": "print", "step": "print", "scope": "carrier", "role": "form", "carries": "secondary"},
           {"id": "saw", "step": "saw", "scope": "carrier", "role": "separate", "carries": "secondary",
            "predecessors": ["print"]}]
    return {"schema_version": "0.8", "name": "s4-workers", "time_unit": "min", "machines": ["P"], "workers": ["W"],
            "calendar": CAL,
            "orders": [{"id": k, "parts": [{"id": "c", "type": "secondary"}], "operations": ops} for k in "ABC"],
            "carrier_steps": {"print": _printing(600, attended=True),
                              "saw": {"options": {}, "duration": 30, "runs": "per_carrier",
                                      "worker": {"whole": True}}},
            "carriers": [{"id": "P1", "parts": [["A", "c"], ["B", "c"]]}, {"id": "P2", "parts": [["C", "c"]]}],
            "runs": [{"id": "R1", "step": "print", "carriers": ["P1", "P2"]}]}


def s5_sbatch() -> dict:
    return {"schema_version": "0.8", "name": "s5-sbatch", "time_unit": "min", "machines": [], "workers": ["W"],
            "s_batch_steps": {"polish_pri": {"setup": 15}},
            "orders": [{"id": k, "operations": [{"id": "polish_pri", "step": "polish_pri", "duration": 45,
                                                  "worker": {"whole": True}}]} for k in "AB"]}


def left_shift_runs(ci, schedule, breaks):
    """Ties in the makespan can leave a gap between the setup and the main operation of a run; close it where the
    checker accepts the shifted plan (same makespan, so the plan stays optimal)."""
    out = list(schedule)
    by = {(a.order_id, a.op_id): a for a in out}
    for (owner, op), a in by.items():
        s = by.get((owner, "setup"))
        if s is None or op in ("setup", "removal") or a.start == s.end:
            continue
        moved = a.model_copy(update={"start": s.end, "end": s.end + a.end - a.start})
        trial = [moved if x is a else x for x in out]
        if not check_schedule(ci, trial, breaks=breaks):
            out = trial
    return out


# Many plans share the optimal makespan; the sum of all end times picks one without arbitrary idle time to draw.
COMPACT = lexicographic(MAKESPAN, Objective(
    name="sum_of_ends",
    evaluate=lambda _ci, schedule, _breaks=(): sum(a.end for a in schedule),
    cpsat=lambda _model, _ci, _starts, ends, _horizon, _cal=None: sum(ends),
    spread=lambda ci: ci.n_ops * horizon_bound(ci),
))


def plan(d: dict, objective: Objective = MAKESPAN):
    """Validate, store, plan for the makespan (and `objective`'s lower levels), check; returns compiled instance,
    schedule, breaks, makespan."""
    inst = Instance.model_validate(d)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{d['name']}.json").write_text(json.dumps(d, indent=2) + "\n", encoding="utf-8")
    ci = compile_instance(inst)
    r = solve(ci, objective=objective, time_limit=30, workers=1, seed=0)
    assert r.status == "OPTIMAL", (d["name"], r.status)
    schedule = left_shift_runs(ci, r.schedule, r.breaks)
    violations = check_schedule(ci, schedule, breaks=r.breaks)
    assert not violations, (d["name"], violations)
    cmax = max(a.end for a in schedule)
    if objective is MAKESPAN:
        assert cmax == r.objective, d["name"]
    return ci, schedule, r.breaks, cmax


def kind_of(a: Assignment) -> str:
    owner = a.order_id
    if owner.startswith(("P", "R")):
        return "plate"
    return "blank" if owner.startswith("K") else "order"


def label(a: Assignment, owner_label: bool = True) -> str:
    who = {"R1": "$R_1$", "P1": "$P_1$", "P2": "$P_2$", "K1": "$K_1$", "K2": "$K_2$"}.get(a.order_id, f"${a.order_id}$")
    op = a.op_id.split("/")[-1]
    return f"{who}: {NAMES[op]}" if owner_label else NAMES[op]


class Gantt:
    """Gantt strip in mm units: rows top to bottom, time mapped to [X0, X1]."""

    X0, X1, ROW = 24.0, 153.0, 6.0

    def __init__(self, rows, t1, height_extra=10.0, t0=0):
        self.rows, self.t0, self.t1 = rows, t0, t1
        self.height = len(rows) * self.ROW + height_extra
        self.fig, self.ax = plt.subplots(figsize=(WIDTH * MM, self.height * MM))
        self.fig.subplots_adjust(0, 0, 1, 1)
        self.ax.set(xlim=(0, WIDTH), ylim=(0, self.height), aspect="equal")
        self.ax.axis("off")
        for i, r in enumerate(rows):
            self.ax.text(self.X0 - 1.5, self.y(i), r, ha="right", va="center", fontsize=7.2)

    def x(self, t):
        return self.X0 + (t - self.t0) / (self.t1 - self.t0) * (self.X1 - self.X0)

    def y(self, i):
        return self.height - 2.0 - (i + 0.5) * self.ROW

    def bar(self, row, start, end, text, kind, part="main", fs=6.2, short=""):
        fill, edge, ls = KIND[kind]
        y = self.y(self.rows.index(row))
        gap = 0.2  # mm on each side, so adjacent boxes stay apart
        self.ax.add_patch(Rectangle((self.x(start) + gap, y - 2.3), self.x(end) - self.x(start) - 2 * gap, 4.6,
                                    fc=fill, ec=edge, lw=0.6, ls=ls, hatch=HATCH.get(part)))
        width = self.x(end) - self.x(start) - 1.0
        fits = [t for t in (text, short) if t and _width(t, fs) <= width]  # the long label, else the short one
        if fits:
            two = "\n" in fits[0]
            self.ax.text((self.x(start) + self.x(end)) / 2, y, fits[0], ha="center", va="center",
                         fontsize=fs - 1.0 if two else fs, color=INK, linespacing=0.95)

    def hatch_legend(self, y):
        """Key for the two hatches below the axis."""
        x = self.X0
        for part, name in (("setup", "setup"), ("removal", "removal")):
            self.ax.add_patch(Rectangle((x, y - 1.6), 5.0, 3.2, fc="white", ec=INK, lw=0.5, hatch=HATCH[part]))
            self.ax.text(x + 6.2, y, name, ha="left", va="center", fontsize=6.2, color=INK)
            x += 24

    def shade(self, start, end, text="", row=0, only=None):
        """Grey band over all rows, or only over row `only` (index)."""
        top, bottom = self.height - 2.0, self.height - 2.0 - len(self.rows) * self.ROW
        if only is not None:
            top, bottom = self.y(only) + self.ROW / 2, self.y(only) - self.ROW / 2
        self.ax.add_patch(Rectangle((self.x(start), bottom), self.x(end) - self.x(start), top - bottom,
                                    fc="#E5E5E5", ec="none", zorder=0))
        if text:
            self.ax.text((self.x(start) + self.x(end)) / 2, self.y(row), text, ha="center", va="center",
                         fontsize=6.2, style="italic", color="#666666")

    def axis(self, ticks, fmt):
        y = self.height - 2.0 - len(self.rows) * self.ROW
        self.ax.plot([self.X0, self.X1], [y, y], color=INK, lw=0.5)
        for t in ticks:
            self.ax.plot([self.x(t)] * 2, [y, y - 0.8], color=INK, lw=0.5)
            self.ax.text(self.x(t), y - 1.4, fmt(t), ha="center", va="top", fontsize=6.2)

    def save(self, name):
        self.fig.savefig(FIGS / name)
        plt.close(self.fig)


def _width(text: str, fs: float) -> float:
    """Ink width of a label in mm (mathtext included); the widest line for a two-line label."""
    return max(TextPath((0, 0), t, size=fs).get_extents().width for t in text.split("\n")) * 25.4 / 72


HATCH = {"setup": "/////", "removal": "\\\\\\\\\\"}  # opposite directions, so a removal next to a setup stays apart


def draw_s1() -> int:
    _, sched, _, cmax = plan(s1_base())
    g = Gantt([ROW["M1"], ROW["M2"]], cmax + 30)
    for a in sched:
        g.bar(ROW[a.machine], a.start, a.end, label(a), "order")
    g.axis(range(0, cmax + 31, 60), lambda t: f"{t // 60} h")
    g.save("running-example-s1-base.pdf")
    return cmax


def draw_s1_instance() -> None:
    """Precedence graph of s1: one chain per order, each box with its eligible mills and processing times."""
    d = s1_base()
    fig, ax = canvas(31)
    xs, w, h = (62, 122), 44, 10.5
    for i, order in enumerate(d["orders"]):
        y = 23 - i * 14
        ax.text(14, y, f"order ${order['id']}$", ha="left", va="center", fontsize=7.2, color=INK)
        ends = []
        for x, op in zip(xs, order["operations"], strict=True):
            times = ",  ".join(f"{ROW[m]}: {t}" for m, t in op["options"].items())
            ends.append(node(ax, x, y, w, h, f"{NAMES[op['id']]}\n{times}", "order", fs=6.8))
        assert order["operations"][1]["predecessors"] == [order["operations"][0]["id"]]
        link(ax, ends[0]["r"], ends[1]["l"])
    fig.savefig(FIGS / "running-example-s1-instance.pdf")
    plt.close(fig)


def _draw_runs(g, sched, t_line=None):
    for a in sched:
        row = ROW.get(a.machine, "worker") if a.machine else "worker"
        if row not in g.rows:
            continue
        op = a.op_id.split("/")[-1]
        part = op if op in ("setup", "removal") else "main"
        text = label(a) if part == "main" else ""
        started = t_line is not None and a.start < t_line
        who = label(a).split(":")[0]
        short = f"{who}\n{SHORT[op]}" if op in SHORT else f"{who}: {SIDE[op]}" if op in SIDE else who
        g.bar(row, a.start, a.end, text, kind_of(a), part, short=short if part == "main" else "")
        if started:
            y = g.y(g.rows.index(row))
            g.ax.add_patch(Rectangle((g.x(a.start), y - 2.3), g.x(min(a.end, g.t1)) - g.x(a.start), 4.6, fc="none",
                                     ec=INK, lw=1.1))


def draw_s3():
    ci, sched, _, cmax = plan(s3_carriers(), COMPACT)
    for owner, main in (("R1", "print"), *((k, m) for k in ("K1", "K2") for m in ("mill1", "mill2"))):
        ops = {a.op_id.split("/")[-1] for a in sched
               if a.order_id == owner and (owner == "R1" or a.op_id.startswith(main))}
        assert ops == {"setup", main, "removal"}, (owner, main, ops)  # every run has a setup and a removal
    mills = {a.order_id: a.end - a.start for a in sched if a.op_id == "mill1"}
    assert mills == {"K1": 8 * MILL_PART, "K2": 4 * MILL_PART}  # the run duration follows the parts of the blank
    g = Gantt(["printer", ROW["M1"], ROW["M2"], "worker"], cmax + 30, height_extra=15)
    assert cmax == 390  # optimal makespan, also asserted in tests/test_running_example_sections.py
    _draw_runs(g, sched)
    g.axis(range(0, cmax + 31, 60), lambda t: f"{t // 60} h")
    g.hatch_legend(g.height - 2.0 - len(g.rows) * g.ROW - 9.5)
    g.save("running-example-s3-carriers.pdf")
    return sched, cmax


def draw_s4():
    _, sched, breaks, cmax = plan(s4_workers())
    removal = next(a for a in sched if a.order_id == "R1" and a.op_id == "removal")
    printing = next(a for a in sched if a.order_id == "R1" and a.op_id == "print")
    assert CAL["shift_end"] - CAL["origin"] < printing.end < removal.start == 24 * 60  # waits for the next shift
    g = Gantt(["printer", "worker"], cmax + 240, height_extra=13)
    g.shade(CAL["shift_end"] - CAL["origin"], 24 * 60, "off shift", row=1, only=1)  # machines run at any time
    y = g.y(0)  # printing over, removal not yet done: the run still holds the printer (C7)
    g.ax.plot([g.x(printing.end), g.x(removal.start)], [y, y], color="#0072B2", lw=0.8, ls=(0, (2, 1.5)))
    g.ax.text((g.x(printing.end) + g.x(removal.start)) / 2, y + 1.0, "printer still occupied", ha="center",
              va="bottom", fontsize=6.2, style="italic", color="#666666")
    saws = [a for a in sched if a.op_id == "saw"]
    assert len(saws) == 2
    g.ax.text(g.x(max(a.end for a in saws)) + 1.0, g.y(1), "sawing of $P_1$, $P_2$", ha="left", va="center",
              fontsize=6.2, color=INK)
    for a in sched:
        op = a.op_id.split("/")[-1]
        part = op if op in ("setup", "removal") else "main"
        if a.machine == "P":
            g.bar("printer", a.start, a.end, label(a) if part == "main" else "", "plate", part)
        if a.workers:
            g.bar("worker", a.start, a.end, "", "plate", part)  # the sawing boxes are too short: labeled beside
    for b in breaks:
        if b.start < cmax:
            g.bar("worker", b.start, b.start + CAL["break_length"], "break", "order", fs=5.8)
    g.axis(range(0, cmax + 31, 120), lambda t: f"{(t + CAL['origin']) // 60 % 24}:00")
    midnight = 24 * 60 - CAL["origin"]
    g.ax.text(g.x(midnight), g.height - 2.0 - len(g.rows) * g.ROW - 5.0, "next day", ha="left", va="top",
              fontsize=6.2, style="italic", color="#666666")
    g.ax.plot([g.x(midnight)] * 2, [g.height - 2.0 - len(g.rows) * g.ROW - 4.6, g.height - 2.0 - len(g.rows) * g.ROW],
              color="#666666", lw=0.5, ls=":")
    g.save("running-example-s4-workers.pdf")
    return removal.start


def draw_s5():
    ci, sched, _, cmax = plan(s5_sbatch())
    assert len({a.batch for a in sched}) == 1 and cmax == 15 + 2 * (45 - 15)  # one batch, one setup
    singles = [Assignment(order_id=k, op_id="polish_pri", machine=None, start=i * 45, end=(i + 1) * 45,
                          workers=("W",)) for i, k in enumerate("AB")]
    assert not check_schedule(ci, singles)  # the comparison row is a feasible plan as well
    g = Gantt(["one s-batch", "singletons"], 95)
    g.bar("one s-batch", 0, 15, "", "order", "setup")
    for i, k in enumerate("AB"):
        g.bar("one s-batch", 15 + 30 * i, 15 + 30 * (i + 1), f"${k}$", "order")
        g.bar("singletons", 45 * i, 45 * i + 15, "", "order", "setup")
        g.bar("singletons", 45 * i + 15, 45 * (i + 1), f"${k}$", "order")
    g.axis(range(0, 91, 15), lambda t: f"{t}")
    g.save("running-example-s5-sbatch.pdf")
    return cmax


def draw_s6(sched, cmax, t=125):
    printing = next(a for a in sched if a.order_id == "R1" and a.op_id == "print")
    assert printing.start < t < printing.end  # t falls while R1 is printing, as the thesis says
    assert all(t not in (a.start, a.end) for a in sched)  # t is no boundary, so "started by t" is unambiguous
    g = Gantt(["printer", ROW["M1"], ROW["M2"], "worker"], cmax + 30, height_extra=13)
    g.shade(0, t)
    _draw_runs(g, sched, t_line=t)
    top, bottom = g.height - 2.0, g.height - 2.0 - len(g.rows) * g.ROW
    g.ax.plot([g.x(t)] * 2, [bottom - 4.2, top + 0.5], color="#B35C00", lw=1.0)
    g.ax.text(g.x(t) + 1.0, bottom - 4.6, "$t$: order $D$ arrives", ha="left", va="top", fontsize=6.6,
              color="#B35C00")
    g.axis(range(0, cmax + 31, 60), lambda x: f"{x // 60} h")
    g.save("running-example-s6-dynamics.pdf")


def main() -> None:
    FIGS.mkdir(exist_ok=True)
    draw_s1_instance()
    print("s1 makespan", draw_s1())  # noqa: T201
    sched, cmax = draw_s3()
    print("s3 makespan", cmax)  # noqa: T201
    print("s4 removal starts at", draw_s4())  # noqa: T201
    print("s5 batch length", draw_s5())  # noqa: T201
    draw_s6(sched, cmax)
    print(f"wrote {OUT} and six figures to {FIGS}")  # noqa: T201


if __name__ == "__main__":
    main()
