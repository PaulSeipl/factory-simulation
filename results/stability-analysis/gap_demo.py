"""Hand check (protocol (262)): one machine, a fixed operation of the horizon at [60, 120) (CP-SAT asserts a horizon within the sum of durations), a free one of 60
minutes ready at 0. The model (C7^h) allows the free one at [0, 60); the dispatcher (rule planner, GA decoder) puts
it after the fixed one. (CP-SAT not run here: its EDD start plan comes from the same dispatcher and its horizon assertion
rejects this toy; its model places intervals with NoOverlap, so it may use the gap.)

    uv run python results/stability-analysis/gap_demo.py"""
from simulation.model.compiled import compile_instance
from simulation.model.instance import Instance
from simulation.planners.dispatching import dispatch_plan, edd, ect
from simulation.sim.snapshot import FrozenOperation, Snapshot

inst = Instance.model_validate({"schema_version": "0.8", "name": "gap", "time_unit": "min", "machines": ["M1"],
    "orders": [{"id": "A", "release": 0, "due_date": 2000, "operations": [{"id": "1", "step": "s", "options": {"M1": 60}}]},
               {"id": "B", "release": 0, "due_date": 2000, "operations": [{"id": "1", "step": "s", "options": {"M1": 60}}]}]})
ci = compile_instance(inst)
snap = Snapshot(instance="gap", t=0, frozen=(FrozenOperation(order_id="A", op_id="1", machine="M1", start=60,
                                                              end=120, running=True),))  # as with_frozen_horizon marks it
plan = dispatch_plan(ci, edd, ect, snapshot=snap)
print("dispatcher:", [(a.order_id, a.start, a.end) for a in plan.assignments])
