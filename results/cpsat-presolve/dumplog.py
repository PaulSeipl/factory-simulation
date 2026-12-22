"""Full CP-SAT log of the planner's solves on one call, one variant (measure.VARIANTS), to see the presolve steps.
Usage: python dumplog.py VARIANT BUDGET CALL.pkl OUT.log"""
import sys
import time

variant, budget, call, out = sys.argv[1:5]
sys.argv = [sys.argv[0], "-", variant, budget]  # measure.py's loop then has no call to run
import measure  # noqa: E402

lines = []
real = measure.on_log
measure.on_log = lambda line: (lines.append(f"{time.perf_counter():.2f} [{measure.label[0]}] {line}"), real(line))
from pathlib import Path  # noqa: E402
row = measure.run(Path(call), variant)
Path(out).write_text("\n".join(lines) + "\n" + str(row) + "\n", encoding="utf-8")
print(row)
