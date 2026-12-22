"""Markdown tables from triggered.csv and arrivals.csv: per call and variant the outcome (K = KEPT, start plan
returned; F = a level found a solution), the change of the returned plan against the start plan per level (0 = same),
and the mean presolve wall time per level. Usage: python summary.py > summary.md"""
import ast

import pandas as pd

for name in ("triggered", "arrivals"):
    d = pd.read_csv(f"{name}.csv")
    print(f"\n### {name} ({d.budget.iloc[0]:.0f} s)\n")
    variants = list(dict.fromkeys(d.variant))
    print("| call | ops | " + " | ".join(variants) + " |")
    print("|---|---|" + "---|" * len(variants))
    for call, g in d.groupby("call", sort=False):
        cells = []
        for v in variants:
            r = g[g.variant == v]
            if r.empty:
                cells.append("")
                continue
            r = r.iloc[0]
            delta = [b - a for a, b in zip(ast.literal_eval(r.start_levels), ast.literal_eval(r.levels))]
            pre = sum(map(float, r.presolve_s_levels.split())) / 5
            flag = "K" if r.status == "KEPT" else ("!" if r.alarm else "F")
            cells.append(f"{flag} {' '.join(map(str, delta))} ({pre:.1f} s)")
        print(f"| {call} | {g.ops.iloc[0]} | " + " | ".join(cells) + " |")
