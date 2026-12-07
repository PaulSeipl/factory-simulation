"""Writes the short test of math/06 (O11) before the main experiments: experiments/o11-constant-undisturbed.json and
experiments/o11-daily-load95.json (user 2026-12-03, via the session "Timo Vision Experimente"; protocol (171)).

    uv run python scripts/make_o11_test_experiments.py

Base: the main configurations of scripts/make_main_experiments.py (call budget 60 s per full call with call_budget,
30 s per triggered call, overtime tolerance 15), shortened like the kappa sweep to 3 measured days and 1 run-out day,
seeds 1 to 3. Normal load: constant days, undisturbed (as sw-kappa-constant-undisturbed); load 95: daily variants
(as sw-kappa-daily-load95). Policies: the rule, CP-SAT with the lexicographic objective and CP-SAT with (O11), all
without phantoms, the same budget for all. GA smoke test (user 2026-12-03, via the same session: the GA has not run
in a long time): o11-ga-<scenario>-<disturbance> with `ga`, `ga-phantoms` and under disturbance `cpsat-ga`, all with
(O11), seed 1 only; it checks that the runs finish, not how good they are. Rerun this script after changing it; it
overwrites the files."""

import json
from pathlib import Path

from make_main_experiments import main_config

ROOT = Path(__file__).parents[1]


def short(scenario: str, disturbance: str) -> dict:
    c = main_config(scenario, disturbance)
    cpsat = c["policies"]["cpsat"]
    policies = {"rule": c["policies"]["rule"], "cpsat": cpsat, "cpsat-o11": cpsat | {"objective": "buffer_first"}}
    return c | {"name": f"o11-{scenario}-{disturbance}", "seeds": [1, 2, 3],
                "days": c["days"] | {"measure": 3, "runout": 1}, "policies": policies}


def ga_smoke(scenario: str, disturbance: str) -> dict:
    c = main_config(scenario, disturbance)
    names = ["ga", "ga-phantoms"] + (["cpsat-ga"] if "cpsat-ga" in c["policies"] else [])
    policies = {k: c["policies"][k] | {"objective": "buffer_first"} for k in names}
    return c | {"name": f"o11-ga-{scenario}-{disturbance}", "seeds": [1],
                "days": c["days"] | {"measure": 3, "runout": 1}, "policies": policies}


if __name__ == "__main__":
    for scenario, disturbance in (("constant", "undisturbed"), ("daily", "load95")):
        main = short(scenario, disturbance)
        assert "objective" not in main["policies"]["cpsat"], "OBJECTIVE of make_main_experiments.py must be {} here"
        for c in (main, ga_smoke(scenario, disturbance)):
            (ROOT / "experiments" / f"{c['name']}.json").write_text(json.dumps(c, indent=2) + "\n", encoding="utf-8")
            print(c["name"])  # noqa: T201
