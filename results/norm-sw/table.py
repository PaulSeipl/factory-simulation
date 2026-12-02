"""Table of the norm runs against the runs without a norm (rows of run.py), as Markdown on stdout.

    uv run python results/norm-sw/table.py
"""
import json
from pathlib import Path

OUT = Path(__file__).parent
COLS = [("acc_orders", "orders"), ("acc_tardy", "tardy"), ("acc_tardy_days", "tardy days"),
        ("acc_lead_time", "lead time acc. [d]"), ("acc_broken_promises", "broken promises"),
        ("overtime", "overtime [min]"), ("acc_held_orders", "held"), ("acc_mean_pool_time", "mean pool [d]"),
        ("acc_max_pool_time", "max pool [d]"), ("replans", "replans"), ("wall_time", "wall [min]"),
        ("commit", "commit")]
DAYS = {"acc_lead_time", "acc_mean_pool_time", "acc_max_pool_time"}  # minutes -> calendar days

LABEL = {"none": "bind all", "norm": "norm 2 d + reserve", "norm3": "norm 3 d + reserve", "flow": "bind all, lex(sum C, overtime)"}
print("| policy | release | " + " | ".join(h for _, h in COLS) + " |")
print("|---|---|" + "---|" * len(COLS))
for f in sorted(OUT.glob("*-row.json"), key=lambda p: (json.loads(p.read_text())["policy"], p.name)):
    r = json.loads(f.read_text())
    # held = waited past the first nesting after acceptance (accepted 08:00, nesting 12:00: 240 min is the normal wait);
    # run.py's acc_held_orders counts every order with any pool time
    inst = json.loads((OUT / f.name.replace("-row.json", "-instance.json")).read_text())
    acc = sorted({o["accepted"] for o in inst["orders"]})
    window = set(acc[5:10])  # warm-up 5 days, 5 measured days (run.py defaults)
    r["acc_held_orders"] = sum(o["arrival"] - o["accepted"] > 240 for o in inst["orders"] if o["accepted"] in window)
    cells = [round(r[k] / 1440, 2) if k in DAYS else round(r[k] / 60, 1) if k == "wall_time" else r.get(k)
             for k, _ in COLS]
    print(f"| {r['policy']} | {LABEL[r['arm']]} | "
          + " | ".join(map(str, cells)) + " |")
