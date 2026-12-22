"""Running example of thesis chapter 4 (diagrams/running_example.py): the stored instance loads, compiles, and
has the compiled edges the thesis figure shows (seipl27/Bilder/running-example-edges.pdf)."""

from pathlib import Path

from simulation.io.json_loader import read_model
from simulation.model.compiled import compile_instance
from simulation.model.instance import Instance, operation_graph

PATH = Path(__file__).parents[1] / "data" / "instances" / "running-example.json"


def test_running_example_carriers_and_edges() -> None:
    inst = read_model(PATH, Instance)
    compile_instance(inst)
    assert {c.id: sorted({k for k, _ in c.parts}) for c in inst.carriers} == {
        "P1": ["A", "B"], "P2": ["C"], "K1": ["A", "B"], "K2": ["C"]}
    assert [(r.id, r.step, list(r.carriers)) for r in inst.runs] == [("R1", "print", ["P1", "P2"])]
    g = operation_graph(inst)
    run = list(g["R1", "setup"].group)
    assert run == [("R1", "setup"), ("R1", "print"), ("R1", "removal")]  # ex_P1(print) = G_R1, first and last
    assert g["P1", "clean"].predecessors == [("R1", "removal")]
    # the check of P1 waits for its own milling run and for the polished primary parts of both orders on it
    assert set(g["P1", "qm"].predecessors) == {("P1", "mill_carrier/removal"), ("A", "polish_pri"),
                                               ("B", "polish_pri")}
