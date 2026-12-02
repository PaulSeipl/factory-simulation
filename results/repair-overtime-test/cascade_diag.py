"""Do complete reschedulings come in cascades, and do the cascades follow planned overtime?
Usage: python cascade_diag.py <dir with plans/>"""

import json
import statistics as st
import sys
from collections import Counter
from pathlib import Path

for f in sorted((Path(sys.argv[1]) / "plans").glob("*.jsonl")):
    if f.stem.endswith("realized"):
        continue
    recs = [json.loads(line) for line in f.open()]
    rp = [r for r in recs if r["type"] in ("REPLAN", "START")]
    rows = []  # (overtime of this plan, minutes to the next replan, triggers of the next replan)
    for a, b in zip(rp, rp[1:], strict=False):
        if b["type"] == "REPLAN":
            rows.append((a["metrics"]["overtime"], b["t"] - a["t"], b["triggers"]))
    quick = [r for r in rows if r[1] <= 5]
    with_ot = [r for r in rows if r[0] > 0]
    no_ot = [r for r in rows if r[0] == 0]

    def q(rs):
        return f"{sum(r[1] <= 5 for r in rs)}/{len(rs)}" if rs else "-"

    print(f"{f.stem:18s} replans {len(rows):3d}  next one within 5 min {q(rows):8s}"
          f" | plan with overtime: {q(with_ot):8s} without: {q(no_ot):8s}"
          f" | median planned overtime {st.median(r[0] for r in rows):4.0f}"
          f" | triggers of the quick ones {dict(Counter(t for r in quick for t in r[2]))}")
