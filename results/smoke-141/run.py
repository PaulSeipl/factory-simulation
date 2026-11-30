"""Smoke run of protocol (141): the new triggers on sw-daily-load95, seed 3. Writes the row and every decision.

    uv run python results/smoke-141/run.py <policy>
"""
import collections
import json
import sys
from pathlib import Path

import simulation.experiment as ex
from simulation.io.json_loader import read_model

OUT = Path(__file__).parent
policy = sys.argv[1]
captured = {}
_execute = ex.execute


def recording(*a, **k):  # keep the decisions, which run_one does not store
    r = _execute(*a, **k)
    captured["d"] = r.decisions
    return r


ex.execute = recording
cfg = read_model(Path("experiments/sw-daily-load95.json"), ex.ExperimentConfig)
row = ex.run_one(cfg, policy, 3, OUT)
dec = captured["d"]
replans = [d for d in dec if d["type"] == "REPLAN"]
row["replans"] = len(replans)
row["triggers"] = dict(collections.Counter(t for d in replans for t in d["triggers"]))
(OUT / f"{policy}-decisions.jsonl").write_text("\n".join(json.dumps(d, default=str) for d in dec) + "\n")
(OUT / f"{policy}-row.json").write_text(json.dumps(row, default=str, indent=1))
print(json.dumps({k: row[k] for k in ("wall_time", "replans", "triggers", "measured_tardy", "measured_orders",
                                      "measured_tardy_days", "measured_broken_promises", "overtime") if k in row}))
