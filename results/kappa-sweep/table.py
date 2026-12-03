"""Table of the kappa sweep (protocol (147), Slurm job 238047): mean over the seeds per policy and load.

    uv run python results/kappa-sweep/table.py [results-abaki/experiments/results]

Reads `<config>/rows/*.json` and `<config>/plans/<policy>-<seed>-realized.jsonl` of `sw-kappa-daily-load85/-load95`,
writes `table.md` next to this file. Without a release norm every order is nested on its acceptance day (max pool
time 240 min in every row, checked below), so `measured_*` (selected by release) equals `acc_*` (by acceptance).
"""
import json
import statistics
import sys
from pathlib import Path

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else "results-abaki/experiments/results")
OUT = Path(__file__).parent / "table.md"
LOADS = {"85": "sw-kappa-daily-load85", "95": "sw-kappa-daily-load95"}
# normal load (protocol (159)): local runs, not part of the decision rule of (153)
NORMAL = ("normal", Path("experiments/results"), "sw-kappa-constant-undisturbed")
SEEDS = (1, 2, 3)
MILLS = {"mill1", "mill2"}
FIRST_DAYS = 3 * 1440  # t = 0 is Monday 08:00 (calendar origin 480); 3 working days, nights included (mills run at night)
COLS = [("measured_tardy_days", "tardy days"), ("measured_tardy", "tardy"), ("overtime", "overtime [min]"),
        ("measured_buffer_shortfall", "buffer shortfall [min]"), ("measured_broken_promises", "broken promises"),
        ("reschedulings", "replans"), ("mill_hours", "mill h, days 1-3"), ("lead_days", "lead time [d]")]


def mill_hours(path: Path) -> float:
    """Busy hours of both mills (setup, main operation and removal) in the first 3 working days."""
    busy = 0
    for line in path.read_text().splitlines():
        a = json.loads(line)
        if a["machine"] in MILLS:
            busy += max(0, min(a["end"], FIRST_DAYS) - max(a["start"], 0))
    return busy / 60


def rows() -> dict[tuple[str, str], list[dict]]:
    out: dict[tuple[str, str], list[dict]] = {}
    for load, root, config in [(load, ROOT, config) for load, config in LOADS.items()] + [NORMAL]:
        for f in sorted((root / config / "rows").glob("*.json")):
            r = json.loads(f.read_text())
            assert r["max_pool_time"] <= 240, f"{f}: an order waited past its nesting day, measured_* != acc_*"
            r["mill_hours"] = mill_hours(root / config / "plans" / f"{r['policy']}-{r['seed']}-realized.jsonl")
            r["lead_days"] = r["measured_lead_time"] / 1440  # from acceptance, calendar days
            out.setdefault((r["policy"], load), []).append(r)
    return out


def fmt(x: float) -> str:
    return f"{x:.0f}" if abs(x) >= 100 else f"{x:.1f}"


def main() -> None:
    data = rows()
    order = lambda p: (p != "rule", p != "cpsat", p)  # noqa: E731
    policies = sorted({p for p, load in data if load in LOADS}, key=order)
    n = sum(len(v) for v in data.values())
    lines = [f"# kappa sweep, Slurm job 238047\n",
             f"{n} of 66 runs. Mean over the seeds present (`n`); per seed in brackets for tardy days. "
             "Orders accepted on the 3 measured days (12 per run).\n\n"
             "- tardy days = `measured_tardy_days`. The rule of (153) names `acc_tardy_days` (by acceptance); the "
             "rows select by release. The sweep has no release norm and every row has max pool time 240 min (nested "
             "at 12:00 on the acceptance day), so both select the same orders. Residual risk: `measured` indexes days "
             "by nesting times, `by_acceptance` by the sorted accept times; backlog orders with an earlier accept "
             "time could shift that index. The window is the same for every policy.\n"
             "- mill h, days 1-3: busy hours of mill1 + mill2 (setup, main operation, removal) in run days 1-3, "
             "Monday 08:00 to Thursday 08:00 (warm-up, as in (146)), not the measured days.\n"
             "- Commit of the runs: "
             + ", ".join(sorted({r['commit'] for v in data.values() for r in v})) + ".\n"]
    for load in [*LOADS, NORMAL[0]]:
        section = policies if load in LOADS else sorted({p for p, x in data if x == load}, key=order)
        if not section:
            continue
        lines += [f"\n## load {load} %\n" if load in LOADS else
                  "\n## normal load (sw-kappa-constant-undisturbed, local runs, protocol (159))\n\n"
                  "Every day the default 4 orders of 5 telescopes, no disturbances, 3 measured + 1 runout day. Run on "
                  "the laptop one at a time: not comparable in wall-clock terms with the Slurm runs above, and not "
                  "part of the decision.\n", "| policy | n | " + " | ".join(h for _, h in COLS) + " | tardy days per seed |",
                  "|---|---|" + "---|" * (len(COLS) + 1)]
        for p in section:
            rs = sorted(data.get((p, load), []), key=lambda r: r["seed"])
            if not rs:
                lines.append(f"| {p} | 0 |" + " |" * (len(COLS) + 1))
                continue
            cells = [fmt(statistics.mean(r[k] for r in rs)) for k, _ in COLS]
            seeds = ", ".join(f"{r['seed']}: {r['measured_tardy_days']}" for r in rs)
            lines.append(f"| {p} | {len(rs)} | " + " | ".join(cells) + f" | {seeds} |")
    lines += ["\n## tardy days over both loads (decision rule of protocol (153))\n",
              "Candidates are the CP-SAT objectives; `rule` (dispatching) is the reference, not a candidate (reading "
              "of (153)). Mean of the two per-load means; only complete policies (6 runs) are ranked against each "
              "other.\n",
              "| policy | runs | mean tardy days | complete |", "|---|---|---|---|"]
    ranking = []
    for p in policies:
        per_load = [[r["measured_tardy_days"] for r in data.get((p, load), [])] for load in LOADS]
        k = sum(map(len, per_load))
        # mean of the per-load means: the plain mean over 6 runs once complete; for an incomplete policy it keeps
        # the missing (mostly load-95) runs from pulling the mean down
        mean = statistics.mean(statistics.mean(x) for x in per_load) if all(per_load) else float("inf")
        ranking.append((k < 2 * len(SEEDS), mean, p, k))
    for _, mean, p, k in sorted(ranking):
        lines.append(f"| {p + ' (reference)' if p == 'rule' else p} | {k} | {fmt(mean)} | {'yes' if k == 2 * len(SEEDS) else 'no'} |")
    lines += ["\n## decision\n", "Criterion of protocol (153), refined after 58 of 66 rows had been seen; see protocol "
              "(158).\n", decide(data)]
    OUT.write_text("\n".join(lines) + "\n")
    print(OUT.read_text())


def decide(data) -> str:
    """Rule of (153) with the refinement fixed at 58/66 rows (parent session, 2026-12-02): the CP-SAT candidate with
    the fewest mean tardy days (ties: lower mean overtime, then fewer mean replans, then smaller kappa_O) is clearly
    ahead of lex(sum C_k, overtime) only if it beats `rule` on the mean AND in at least 5 of the 6 (load, seed)
    pairs; otherwise lex(sum C_k, overtime)."""
    runs = {(p, load): {r["seed"]: r for r in rs} for (p, load), rs in data.items()}
    cands = {p for p, load in data if load in LOADS and p != "rule"}
    if any(len(runs.get((p, load), {})) < len(SEEDS) for p in cands | {"rule"} for load in LOADS):
        return "Not applied: runs missing."

    def mean(p, key):
        return statistics.mean(r[key] for load in LOADS for r in runs[(p, load)].values())

    def kappa_o(p):
        return int(p.split("-")[1][1:]) if p.startswith("cpsat-k") else 0  # lexicographic cpsat: no kappa

    lead = min(cands, key=lambda p: (mean(p, "measured_tardy_days"), mean(p, "overtime"), mean(p, "reschedulings"),
                                     kappa_o(p)))
    pairs = [(load, s) for load in LOADS for s in SEEDS]
    wins = sum(runs[(lead, l)][s]["measured_tardy_days"] < runs[("rule", l)][s]["measured_tardy_days"] for l, s in pairs)
    m_lead, m_rule = mean(lead, "measured_tardy_days"), mean("rule", "measured_tardy_days")
    ahead = m_lead < m_rule and wins >= 5
    return (f"Leader `{lead}`: mean tardy days {m_lead:.2f} against rule {m_rule:.2f}, lower in {wins} of 6 "
            f"(load, seed) pairs. Clearly ahead: {'yes' if ahead else 'no'}. CP-SAT objective of the main "
            f"experiments: {'(O9) with ' + lead if ahead else 'lex(sum C_k, overtime) of (149)'}.")


if __name__ == "__main__":
    main()
