"""Evaluate the decision criterion of protocol (151): norm 3 d + reserve (`norm3`) against bind all (`none`).

    uv run python results/norm-crit/table.py

Reads the rows and instances in this folder, writes table.md. The criterion was fixed before the runs: the norm enters
the main experiments only if, for both policies, (1) acc_tardy_days falls by at least 15 % on the mean over the seeds,
(2) it is lower in at least 4 of 5 seeds, (3) acc_broken_promises does not rise on the mean, and (4) no order accepted
on the measured days waits more than 2 working days in the pool, in every run.
"""
import json
from pathlib import Path
from statistics import mean

from simulation.calendar import day_index, is_working_day
from simulation.io.json_loader import read_model
from simulation.model.compiled import compile_instance
from simulation.model.instance import Instance

HERE = Path(__file__).parent
SEEDS, POLICIES = range(1, 6), ("cpsat-phantoms", "rule")


def row(arm, policy, seed, suffix=""):
    return json.loads((HERE / f"{arm}-{policy}-{seed}{suffix}-row.json").read_text(encoding="utf-8"))


def max_pool_working_days(arm, policy, seed, warmup, measure) -> int:
    """Largest number of working days an order accepted on the measured days waited from acceptance to nesting."""
    inst = read_model(HERE / f"{arm}-{policy}-{seed}-instance.json", Instance)
    cal = compile_instance(inst).calendar
    days = sorted({o.accepted for o in inst.orders})
    window = set(days[warmup:warmup + measure])
    return max((sum(is_working_day(cal, d) for d in range(day_index(cal, o.accepted) + 1, day_index(cal, o.arrival) + 1))
                for o in inst.orders if o.accepted in window), default=0)


import simulation.experiment as ex
cfg = read_model(Path("experiments/sw-daily-load95.json"), ex.ExperimentConfig)
warmup = cfg.days.warmup  # the default when the file leaves it out, as run.py uses it
lines = ["| policy | seed | tardy days none | tardy days norm3 | change | broken promises none / norm3 | "
         "lead time none / norm3 [d] | max pool norm3 [working days] |", "|---|---|---|---|---|---|---|---|"]
verdict = {}
for policy in POLICIES:
    none = [row("none", policy, s) for s in SEEDS]
    norm = [row("norm3", policy, s) for s in SEEDS]
    pools = [max_pool_working_days("norm3", policy, s, warmup, 5) for s in SEEDS]
    for s, a, b, p in zip(SEEDS, none, norm, pools, strict=True):
        ta, tb = a["acc_tardy_days"], b["acc_tardy_days"]
        lines.append(f"| {policy} | {s} | {ta} | {tb} | {(tb - ta) / ta:+.0%} | {a['acc_broken_promises']} / "
                     f"{b['acc_broken_promises']} | {a['acc_lead_time'] / 1440:.2f} / {b['acc_lead_time'] / 1440:.2f} "
                     f"| {p} |")
    ma, mb = mean(r["acc_tardy_days"] for r in none), mean(r["acc_tardy_days"] for r in norm)
    c1 = mb <= 0.85 * ma
    c2 = sum(b["acc_tardy_days"] < a["acc_tardy_days"] for a, b in zip(none, norm, strict=True)) >= 4
    c3 = mean(r["acc_broken_promises"] for r in norm) <= mean(r["acc_broken_promises"] for r in none)
    c4 = max(pools) <= 2
    verdict[policy] = (ma, mb, c1, c2, c3, c4)
    lines.append(f"| **{policy}** | mean | {ma:.1f} | {mb:.1f} | {(mb - ma) / ma:+.0%} | "
                 f"{mean(r['acc_broken_promises'] for r in none):.1f} / {mean(r['acc_broken_promises'] for r in norm):.1f}"
                 f" | {mean(r['acc_lead_time'] for r in none) / 1440:.2f} / "
                 f"{mean(r['acc_lead_time'] for r in norm) / 1440:.2f} | {max(pools)} |")
lines += ["", "| policy | (1) mean -15 % | (2) 4 of 5 seeds | (3) promises not up | (4) pool <= 2 working days |",
          "|---|---|---|---|---|"]
lines += [f"| {p} | {c1} | {c2} | {c3} | {c4} |" for p, (_, _, c1, c2, c3, c4) in verdict.items()]
passed = all(all(v[2:]) for v in verdict.values())
lines.append(f"\n**Norm enters the main experiments: {passed}**")
solo, twin = row("norm3", "cpsat-phantoms", 1, "-solo"), row("norm3", "cpsat-phantoms", 1)
lines += ["", "Solo run against its paired twin (norm3, cpsat-phantoms, seed 1; one pair, CP-SAT's run-to-run spread "
          "included):", "", "| run | host | wall [min] | replans | tardy days | broken promises | lead time [d] |",
          "|---|---|---|---|---|---|---|"]
lines += [f"| {n} | {r['host'].split('.')[0]} | {r['wall_time'] / 60:.0f} | {r['replans']} | {r['acc_tardy_days']} | "
          f"{r['acc_broken_promises']} | {r['acc_lead_time'] / 1440:.2f} |" for n, r in (("paired", twin), ("solo", solo))]
(HERE / "table.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
