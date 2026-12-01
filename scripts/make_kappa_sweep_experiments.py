"""Writes the weight sweep of the weighted last level of math/06 (O9): experiments/sw-kappa-daily-<load>.json
(user 2026-12-01, via the other session: "Verwende nur 3 Seeds").

    uv run python scripts/make_kappa_sweep_experiments.py

Base: the schöne-Welt configurations sw-daily-load85 / sw-daily-load95 (scripts/make_schoene_welt_experiments.py),
shortened to 3 measured days and 1 runout day, seeds 1 to 3, 10 s per CP-SAT level. Policies: plain CP-SAT (no
phantoms) with the stability rule and triggered CP-SAT reschedulings, once per weight triple
(kappa_O, kappa_S, kappa_C) in {1, 5, 25} x {0, 2} x {0, 1} without kappa_S = kappa_C = 0 (9 variants), plus the
lexicographic CP-SAT objective and the rule as references. Every full call gets the same wall clock (user
2026-12-01): the lexicographic objective has 4 levels at 10 s, the weighted ones 3 levels at 40/3 s each; the
triggered calls have 30 s in both. Rerun this script after changing it; it overwrites the
files."""

import json
from itertools import product
from pathlib import Path

from make_schoene_welt_experiments import config

ROOT = Path(__file__).parents[1]
KAPPAS = [k for k in product((1, 5, 25), (0, 2), (0, 1)) if k[1] or k[2]]
LEVEL_TIME = 10.0  # seconds per level of the lexicographic objective (real T, promises, overtime, cutoff buffer)


def sweep(disturbance: str) -> dict:
    c = config("daily", disturbance)
    cpsat = c["policies"]["cpsat"]
    policies = {"rule": c["policies"]["rule"], "cpsat": cpsat}
    # 3 levels (real T, promises, weighted level) in the time of the 4 lexicographic ones
    policies |= {"cpsat-k{}-{}-{}".format(*k): cpsat | {"kappa": list(k), "time_limit": 4 * LEVEL_TIME / 3}
                 for k in KAPPAS}
    return c | {"name": f"sw-kappa-daily-{disturbance}", "seeds": [1, 2, 3], "time_limit": LEVEL_TIME,
                "days": c["days"] | {"measure": 3, "runout": 1}, "policies": policies}


if __name__ == "__main__":
    for disturbance in ("load85", "load95"):
        c = sweep(disturbance)
        assert len(c["policies"]) == 11
        (ROOT / "experiments" / f"{c['name']}.json").write_text(json.dumps(c, indent=2) + "\n", encoding="utf-8")
        print(c["name"])  # noqa: T201
