"""Writes the local sweep of math/06 (O12) experiments/o12-sweep-daily-load95.json (user 2026-12-08, via the session
"Timo Vision Experimente": "einen zusätzlichen Test lokal laufen lassen, der overtime und tardiness in einer
gewichteten Summe als Objective optimiert, mit einem kleinem Sweep, wobei auf jeden Fall schon mal ein berechnetes
Gewicht verwendet werden soll"; protocol (179)).

    uv run python scripts/make_o12_sweep_experiments.py
    uv run experiment run o12-sweep-daily-load95 --out results/o12-sweep --processes 1

Base: main-daily-load95 of scripts/make_main_experiments.py (60 s per full call with call_budget, 30 s per triggered
call, overtime tolerance 15, stability rule, triggered CP-SAT), shortened like the (O11) short test to 1 run-out day,
with 5 measured days (user) and the tuning seeds 1 and 2: a weight sweep is tuning, so not the evaluation seeds
101-105 of the main runs. Policies, all without phantoms: CP-SAT with (O12) at theta_O = 1/360 (computed: one missed
shipping day per day of full overtime of all workers, 1/theta_O = |W| * max_overtime of the base calendar), x 1/2 and
x 2, and as references the rule and CP-SAT with (O11). Rerun this script after changing it; it overwrites the file."""

import json
from fractions import Fraction
from pathlib import Path

from make_main_experiments import main_config
from make_schoene_welt_experiments import BASE

ROOT = Path(__file__).parents[1]
# the computed weight: workers of the base instance times the daily overtime cap of its calendar (user 2026-12-08)
THETA = Fraction(1, len(BASE["workers"]) * BASE["calendar"]["max_overtime"])
THETAS = {"half": THETA / 2, "computed": THETA, "double": THETA * 2}  # 1/720, 1/360, 1/180 for Fidentis


def sweep() -> dict:
    c = main_config("daily", "load95")
    cpsat = c["policies"]["cpsat"]  # buffer_first (O11), stable, triggered CP-SAT
    assert cpsat["objective"] == "buffer_first" and "phantoms" not in cpsat
    policies = {"rule": c["policies"]["rule"], "cpsat-o11": cpsat}
    for name, theta in THETAS.items():
        # a string: json cannot write a Fraction; PolicyConfig reads "1/360" back as Fraction(1, 360)
        policies[f"cpsat-o12-{name}"] = cpsat | {"objective": "tardiness_overtime", "theta_o": str(theta)}
    return c | {"name": "o12-sweep-daily-load95", "seeds": [1, 2],
                "days": c["days"] | {"measure": 5, "runout": 1}, "policies": policies}


if __name__ == "__main__":
    c = sweep()
    (ROOT / "experiments" / f"{c['name']}.json").write_text(json.dumps(c, indent=2) + "\n", encoding="utf-8")
    print(c["name"], {k: p.get("theta_o") for k, p in c["policies"].items()})  # noqa: T201
