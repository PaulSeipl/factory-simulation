"""Worker and machine use in the realized schedules (protocol (262)): idle shift minutes while known work waits.

    python results/stability-analysis/utilization.py <plans dir> <policy>-<seed> ...

Dental calendar (model.instance.Calendar defaults): t=0 Monday 08:00, shift 08:00-17:30, break 60 min, Mon-Fri.
Shares without kinds in the realized file: one share of the full length is whole, else the first is the prefix at
the start and a second the suffix at the end (shortcut: a lone suffix share is counted as prefix; few minutes).
Backlog at x: real operations already in a plan (first seen in the history at or before x) and not started at x."""
import json, sys, bisect, collections

ORIGIN, S0, S1, BR, DAY = 480, 480, 1050, 60, 1440

def shift_minutes(a, b):  # minutes of [a, b) inside the regular shift of Mon-Fri
    tot = 0
    for d in range((ORIGIN + a) // DAY, (ORIGIN + b) // DAY + 1):
        if d % 7 > 4: continue
        s0 = d * DAY - ORIGIN
        tot += max(0, min(b, s0 + S1) - max(a, s0 + S0))
    return tot

def run(plans, name):
    R = [json.loads(l) for l in open(f"{plans}/{name}-realized.jsonl", encoding="utf-8")]
    first = {}
    for l in open(f"{plans}/{name}.jsonl", encoding="utf-8"):
        d = json.loads(l)
        for a in d["changed"]:
            first.setdefault((a["order_id"], a["op_id"]), d["t"])
    busy = collections.defaultdict(list)
    for a in R:
        L = a.get("share_lengths") or []
        for i, (w, n) in enumerate(zip(a["workers"], L)):
            s = a["start"] if (len(L) == 1 or i == 0) else a["end"] - n
            busy[w].append((s, s + n))
    real = [a for a in R if a["order_id"].startswith("O")]
    end = max(a["end"] for a in real)
    # backlog curve: +1 at first seen, -1 at realized start
    ev = sorted([(first.get((a["order_id"], a["op_id"]), a["start"]), 1) for a in real] + [(a["start"], -1) for a in real])
    times, level, lv = [], [], 0
    for t, d in ev:
        lv += d; times.append(t); level.append(lv)
    def backlog(x):
        i = bisect.bisect_right(times, x) - 1
        return level[i] if i >= 0 else 0
    out = {}
    for w, iv in sorted(busy.items()):
        iv.sort()
        cap = shift_minutes(0, end) - BR * sum(1 for d in range((ORIGIN + end) // DAY + 1) if d % 7 < 5)
        b = sum(shift_minutes(s, e) for s, e in iv)
        # idle shift minutes (minute grid) while backlog >= 20 ops
        occ = set()
        for s, e in iv:
            occ.update(range(s, e))
        idle_bl = 0
        for d in range((ORIGIN + end) // DAY + 1):
            if d % 7 > 4: continue
            s0 = d * DAY - ORIGIN
            for x in range(max(0, s0 + S0), min(end, s0 + S1), 5):
                if x not in occ and backlog(x) >= 20: idle_bl += 5
        idle_bl -= 0  # breaks are inside: subtract one break per day with backlog later if needed
        out[w] = (b, cap, idle_bl)
    return end, out

if __name__ == "__main__":
    plans = sys.argv[1]
    for name in sys.argv[2:]:
        end, out = run(plans, name)
        s = " ".join(f"{w}:{b/cap:.2f}/{ib//60}h" for w, (b, cap, ib) in out.items())
        print(f"{name:24s} end_day={end/1440:.1f} use/idle-with-backlog(h, incl. break) {s}", flush=True)
