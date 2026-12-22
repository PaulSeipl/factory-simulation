"""Tables for README.md from run1/calls.csv and run1/solves.csv. Usage: python summary.py RUNDIR"""
import sys
from pathlib import Path

import pandas as pd

run = Path(sys.argv[1])
calls, solves = pd.read_csv(run / "calls.csv"), pd.read_csv(run / "solves.csv")
pd.set_option("display.width", 250, "display.max_columns", 40, "display.max_colwidth", 60)

# 1. wall per dtime unit, per phase: presolve (sum of the step columns) and the rest (search, model loading)
s = solves[solves.wall.notna() & solves.dtime.notna()].copy()
s["workers"] = s["mode"].str.extract(r"w=(\d+)").astype(int)
s["il"] = s["mode"].str.contains(",il")
# presolve wall: from the solve's start to the "Presolved" line (the step columns miss the time between steps)
s["pre_s"] = s.pre_marker_s
s["search_s"], s["search_d"] = s.wall - s.pre_s, s.dtime - s.pre_d
g = s[s.label == "L"].groupby(["ops", "workers", "il"])
phase = pd.DataFrame({
    "solves": g.size(),
    "presolve s": g.pre_s.sum(), "presolve d": g.pre_d.sum(),
    "probe s": g.probe_s.sum(), "probe d": g.probe_d.sum(),
    "search s": g.search_s.sum(), "search d": g.search_d.sum()})
phase["presolve s/d"] = phase["presolve s"] / phase["presolve d"]
phase["probe s/d"] = phase["probe s"] / phase["probe d"].where(phase["probe d"] > 0)
phase["search s/d"] = phase["search s"] / phase["search d"].where(phase["search d"] > 0)
print("## wall seconds per dtime unit in the level solves\n")
print(phase.round(2).to_string())

# 2. per call and mode: wall, dtime, result, reproducibility (same plan digest in every repetition)
c = calls.copy()
g = c.groupby(["call", "ops", "mode"], sort=False)
table = pd.DataFrame({
    "reps": g.size(),
    "same plan": g.plan.nunique() == 1,
    "wall s": g.s.apply(lambda x: " / ".join(f"{v:.0f}" for v in x)),
    "dtime": g.dtime.apply(lambda x: " / ".join(f"{v:.2f}" for v in x)),
    "status": g.status.apply(lambda x: " / ".join(x)),
    "levels": g.levels.apply(lambda x: " / ".join(x)),
    "others CPU s": g.others_cpu_s.apply(lambda x: " / ".join(f"{v:.0f}" for v in x)),
    "violations": g.violations.sum()})
print("\n## per call and mode\n")
print(table.to_string())
