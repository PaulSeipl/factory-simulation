"""Running example of thesis chapter 4 (seipl27/Running-example-claims.md): instance and figures.

Three orders A, B, C on the case route (data/routes/fidentis.json), each with one secondary part and four primary
parts. Plate P1 holds the secondary parts of A and B, plate P2 that of C; P1 and P2 form print run R1. Blank K1
holds the primary parts of A and B, blank K2 those of C. Durations come from the generator config and are not
shown in the figures (the thesis marks the example as illustrative).

Writes data/instances/running-example.json and two PDFs to ../seipl27/Bilder/
(the route sections are drawn by running_example_sections.py):
- running-example-route.pdf: route of an order, rework drawn as one round, carrier spans shaded;
- running-example-edges.pdf: compiled edges around plate P1, read from operation_graph.

    uv run python diagrams/running_example.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402

from simulation.carrier_generator import CarrierGeneratorParams, generate_carrier_instance  # noqa: E402
from simulation.io.json_loader import read_model, write_model  # noqa: E402
from simulation.model.compiled import compile_instance  # noqa: E402
from simulation.model.instance import Instance, operation_graph  # noqa: E402

ROOT = Path(__file__).parents[1]
INSTANCE = ROOT / "data" / "instances" / "running-example.json"
FIGS = ROOT.parent / "seipl27" / "Bilder"

plt.rcParams.update({"font.family": "serif", "mathtext.fontset": "cm", "font.size": 7.2, "pdf.fonttype": 42})
MM = 1 / 25.4  # figure sizes in mm; every axis uses mm as data units (aspect 1)
WIDTH = 160
INK = "#333333"
# owner of an operation: fill, edge, line style (style is the cue that survives grayscale; colors after Okabe-Ito)
KIND = {"plate": ("#DCEAF6", "#0072B2", "-"), "blank": ("#FBE8CC", "#B35C00", "--"),
        "order": ("#F2F2F2", "#666666", "-")}
KIND_LABEL = {"plate": "operation of a plate", "blank": "operation of a blank",
              "order": "operation of the order or its parts"}


def build_instance() -> Instance:
    params = read_model(ROOT / "data/generator/fidentis.json", CarrierGeneratorParams)
    params = params.model_copy(update={"n_orders": 3, "count_range": (4, 4), "count_lognormal": None,
                                       "release_range": (0, 0), "due_date_tightness": ()})
    d = generate_carrier_instance(params).model_dump(mode="json", exclude_none=True)
    rename = {"O1": "A", "O2": "B", "O3": "C"}
    for o in d["orders"]:
        o["id"] = rename[o["id"]]
    d["name"] = "running-example"
    d["carriers"] = [
        {"id": "P1", "parts": [["A", "c"], ["B", "c"]]},
        {"id": "P2", "parts": [["C", "c"]]},
        {"id": "K1", "parts": [[k, f"n{i}"] for k in "AB" for i in range(1, 5)]},
        {"id": "K2", "parts": [["C", f"n{i}"] for i in range(1, 5)]},
    ]
    d["runs"] = [{"id": "R1", "step": "print", "carriers": ["P1", "P2"]}]
    return Instance.model_validate(d)


def canvas(height):
    fig, ax = plt.subplots(figsize=(WIDTH * MM, height * MM))
    fig.subplots_adjust(0, 0, 1, 1)
    ax.set(xlim=(0, WIDTH), ylim=(0, height), aspect="equal")
    ax.axis("off")
    return fig, ax


def node(ax, x, y, w, h, text, kind, fs=7.2):
    """Box centred at (x, y), w x h mm; returns its edge points for arrows."""
    fill, edge, ls = KIND[kind]
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0,rounding_size=1.2",
                                fc=fill, ec=edge, lw=0.7, ls=ls))
    ax.text(x, y, text, ha="center", va="center", fontsize=fs, color=INK, linespacing=1.15)
    return {"l": (x - w / 2, y), "r": (x + w / 2, y), "t": (x, y + h / 2), "b": (x, y - h / 2)}


def link(ax, p, q, ls="-", color=INK):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=6, lw=0.6, color=color, ls=ls,
                                 shrinkA=0, shrinkB=0.5))


def bracket(ax, x0, x1, y, text, up=True):
    """Span marker: a thin line with end ticks and a label, for the time a carrier keeps its parts."""
    t = 1.2 if up else -1.2
    ax.plot([x0, x0, x1, x1], [y - t, y, y, y - t], color=INK, lw=0.5)
    ax.text((x0 + x1) / 2, y + (0.8 if up else -0.8), text, ha="center", va="bottom" if up else "top",
            fontsize=6.6, style="italic", color=INK)


def legend(ax, x, y, kinds=("plate", "blank", "order")):
    for k in kinds:
        fill, edge, ls = KIND[k]
        ax.add_patch(FancyBboxPatch((x, y - 1.5), 5, 3, boxstyle="round,pad=0,rounding_size=0.6",
                                    fc=fill, ec=edge, lw=0.7, ls=ls))
        ax.text(x + 6.5, y, KIND_LABEL[k], va="center", fontsize=6.6, color=INK)
        x += 9 + 1.15 * len(KIND_LABEL[k])


def route_figure() -> None:
    """Route of one order in two lanes. Consecutive steps with the same owner share a box; the blank's three
    milling steps are one entry (the name of the manual step between them is not cleared); rework one round."""
    fig, ax = canvas(66)
    top, mid, bot = 44, 29, 14
    n = {
        "dps": node(ax, 9, top, 17, 11, "data\npreparation\n(two steps)", "order"),
        "print": node(ax, 29.5, top, 19, 11, "printing\n(print run)", "plate"),
        "post": node(ax, 53, top, 25, 11, "cleaning, oven,\nblasting, milling", "plate"),
        "dpp": node(ax, 9, bot, 17, 11, "data\npreparation", "order"),
        "mill": node(ax, 29.5, bot, 19, 11, "milling,\nseparation", "blank"),
        "polp": node(ax, 53, bot, 25, 11, "polishing", "order"),
        "qm": node(ax, 79, mid, 21, 15, "quality check,\nrework,\nrecheck", "plate"),
        "saw": node(ax, 100, top, 15, 11, "sawing", "plate"),
        "pols": node(ax, 123, top, 27, 11, "support removal,\ngrinding, steaming,\npolishing", "order"),
        "fin": node(ax, 123, bot, 27, 11, "finishing", "order"),
        "end": node(ax, 149.5, mid, 21, 15, "final\ninspection,\ndocumentation,\npacking", "order", fs=6.6),
    }
    for a, b in (("dps", "print"), ("print", "post"), ("dpp", "mill"), ("mill", "polp"), ("saw", "pols")):
        link(ax, n[a]["r"], n[b]["l"])
    link(ax, n["post"]["r"], (68.5, mid + 4))
    link(ax, n["polp"]["r"], (68.5, mid - 4))
    link(ax, (89.5, mid + 4), n["saw"]["l"])
    link(ax, (89.5, mid - 4), n["fin"]["l"])
    link(ax, (65.5, bot - 3), (110.5, bot - 3))  # polished primary parts also wait at finishing
    link(ax, n["pols"]["r"], (139, mid + 4))
    link(ax, n["fin"]["r"], (139, mid - 4))
    for x, t in ((79, "join, then split"), (149.5, "join")):
        ax.text(x, mid + 8.8, t, ha="center", va="bottom", fontsize=6.6, style="italic", color="#666666")
    ax.text(0.5, top + 7.5, "secondary part", fontsize=6.6, style="italic", color="#666666")
    ax.text(0.5, bot - 7.5, "primary parts", fontsize=6.6, style="italic", color="#666666", va="top")
    bracket(ax, 20, 107.5, 57, "the plate keeps its parts from printing to sawing")
    bracket(ax, 20, 39, 4.5, "the blank keeps its parts", up=False)
    legend(ax, 48, 1.8)
    fig.savefig(FIGS / "running-example-route.pdf")
    plt.close(fig)


def edges_figure(graph) -> None:
    """Compiled edges around P1, read from operation_graph and checked before drawing."""
    run = list(graph["R1", "setup"].group)
    clean, qm = ("P1", "clean"), ("P1", "qm")
    assert run == [("R1", "setup"), ("R1", "print"), ("R1", "removal")], run
    assert graph[clean].predecessors == [run[-1]], graph[clean].predecessors
    assert set(graph[qm].predecessors) == {("P1", "mill_carrier/removal"), ("A", "polish_pri"),
                                           ("B", "polish_pri")}, graph[qm].predecessors
    fig, ax = canvas(48)
    ax.text(1, 46, "(a) A run executes the printing of $P_1$", fontsize=7.2, va="top")
    ax.add_patch(FancyBboxPatch((3, 3), 27, 36, boxstyle="round,pad=0,rounding_size=1.5", fc="none", ec=INK,
                                lw=0.6, ls=(0, (3, 2))))
    ax.text(16.5, 41, r"$\mathrm{ex}_{P_1}(\mathrm{printing}) = G_{R_1}$", ha="center", va="center", fontsize=7.6)
    ys = (32, 21, 10)
    for y, label in zip(ys, (r"$(R_1$, setup)", r"$(R_1$, printing)", r"$(R_1$, removal)"), strict=True):
        node(ax, 16.5, y, 22, 7.5, label, "plate")
    for y0, y1 in zip(ys, ys[1:], strict=False):
        link(ax, (16.5, y0 - 3.75), (16.5, y1 + 3.75))
    ax.text(31, 32, r"$= \mathrm{first}$", va="center", fontsize=7.2)
    ax.text(31, 13.2, r"$= \mathrm{last}$", va="center", fontsize=7.2)
    node(ax, 58, 10, 22, 7.5, r"$(P_1$, cleaning)", "plate")
    link(ax, (27.5, 10), (47, 10))
    ax.text(84, 46, "(b) The quality check of $P_1$ waits for both orders on it", fontsize=7.2, va="top")
    srcs = ((32, r"$(P_1$, milling: removal)", "plate"), (21, r"$(A$, polishing primary)", "order"),
            (10, r"$(B$, polishing primary)", "order"))
    for y, label, k in srcs:
        node(ax, 104, y, 33, 7.5, label, k)
        link(ax, (120.5, y), (131.5, 21 + (y - 21) * 0.25))
    node(ax, 145.5, 21, 28, 7.5, r"$(P_1$, quality check)", "plate")
    ax.plot([79, 79], [3, 44], color="#BBBBBB", lw=0.5)
    fig.savefig(FIGS / "running-example-edges.pdf")
    plt.close(fig)


def main() -> None:
    inst = build_instance()
    compile_instance(inst)  # validates the example end to end
    write_model(inst, INSTANCE)
    FIGS.mkdir(exist_ok=True)
    route_figure()
    edges_figure(operation_graph(inst))
    print(f"wrote {INSTANCE} and two figures to {FIGS}")  # noqa: T201


if __name__ == "__main__":
    main()
