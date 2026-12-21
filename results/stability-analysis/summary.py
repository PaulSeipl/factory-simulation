"""Mean worker busy share and mill hours per day over working days with backlog >= 100 (protocol (262)).

    python results/stability-analysis/summary.py <plans dir> <policy> <seed> ..."""
import sys, statistics as st
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from daily import profile

plans, pols, seeds = sys.argv[1], sys.argv[2].split(","), sys.argv[3:]
for p in pols:
    W, M, N = [], [], []
    for s in seeds:
        rows = [r for r in profile(plans, f"{p}-{s}") if r[3] >= 100]
        W.append(st.mean(st.mean(r[1].values()) for r in rows))
        M.append(st.mean(sum(v for k, v in r[2].items() if k.startswith("mill")) / 2 for r in rows))
        N.append(len(rows))
    print(f"{p:20s} days(backlog>=100)={N} worker_busy={st.mean(W):.2f} {[round(x,2) for x in W]} mill_h/day={st.mean(M):.1f}", flush=True)
