"""Rebuild the compiled instance of one ablation run from its history (protocol (265)): arrivals as in
`experiment.run_one`; without a release norm every accepted order is bound at the nesting time it first appears in
the plan history, so the bound orders are set from the history and `Nesting.instance()` nests them as in the run."""
import json

from simulation import experiment
from simulation.arrival_generator import ArrivalParams
from simulation.control.nesting import Nesting
from simulation.model.compiled import compile_instance


def load(config_name: str, plans: str, name: str):
    config = experiment.load([config_name])[0]
    policy, seed = name.rsplit("-", 1)
    seed = int(seed)
    arrivals = config.arrivals.model_copy(update={"seed": seed})
    days = config.days
    n = days.warmup + days.measure + days.runout
    arrivals = ArrivalParams(**dict(arrivals) | {"rates": {}, "days": days.schedule(seed, config.seeds),
                                                  "window_days": 7 * (n // 5 + 2)})
    nesting = Nesting(arrivals)
    hist = [json.loads(line) for line in open(f"{plans}/{name}.jsonl", encoding="utf-8")]
    first = {}
    for d in hist:
        for a in d["changed"]:
            first.setdefault(a["order_id"], d["t"])
    ids = {o["id"] for o in nesting.data["orders"]}
    nesting.arrival = {k: t for k, t in first.items() if k in ids}
    ci = compile_instance(nesting.instance())
    realized = [json.loads(line) for line in open(f"{plans}/{name}-realized.jsonl", encoding="utf-8")]
    missing = [(a["order_id"], a["op_id"]) for a in realized if (a["order_id"], a["op_id"]) not in ci.op_index]
    assert not missing, f"{name}: {len(missing)} realized operations not in the rebuilt instance, e.g. {missing[:3]}"
    assert len(realized) == ci.n_ops, (len(realized), ci.n_ops)
    return config, ci, hist, realized
