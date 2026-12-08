"""Writes experiments/sw-kappa-constant-undisturbed.json: the best weightings of the kappa sweep at normal load
(user 2026-12-02: "sw mit default orders jeden Tag und undisturbed. Nicht über das ganze Szenario"; protocol (163)).

    uv run python scripts/make_kappa_normal_experiments.py

Base: sw-constant-undisturbed (every day the default 4 orders of 5 telescopes, no disturbances), shortened like the
sweep to 3 measured days and 1 runout day, seeds 1 to 3, 10 s per CP-SAT level. Policies: the three best weightings
of (162) (kappa_O, kappa_S, kappa_C) = (1, 0, 1), (5, 0, 1), (5, 2, 1), and as references the rule, the
lexicographic CP-SAT objective and the flow objective of math/06 (O10) (user: all three). Every full call gets the same
wall clock as in the sweep (40 s): lexicographic 4 levels at 10 s, weighted 3 at 40/3 s, flow 2 at 20 s. Undisturbed:
no triggers. Rerun this script after changing it; it overwrites the file."""

import json
from pathlib import Path

from make_schoene_welt_experiments import config

ROOT = Path(__file__).parents[1]
KAPPAS = [(1, 0, 1), (5, 0, 1), (5, 2, 1)]
LEVEL_TIME = 10.0  # seconds per level of the lexicographic objective, as in make_kappa_sweep_experiments.py
CALL_TIME = 4 * LEVEL_TIME


def normal() -> dict:
    c = config("constant", "undisturbed")
    cpsat = c["policies"]["cpsat"]
    policies = {"rule": c["policies"]["rule"], "cpsat": cpsat,
                "cpsat-flow": cpsat | {"objective": "flow", "time_limit": CALL_TIME / 2}}
    policies |= {"cpsat-k{}-{}-{}".format(*k): cpsat | {"kappa": list(k), "time_limit": CALL_TIME / 3}
                 for k in KAPPAS}
    return c | {"name": "sw-kappa-constant-undisturbed", "seeds": [1, 2, 3], "time_limit": LEVEL_TIME,
                "days": c["days"] | {"measure": 3, "runout": 1}, "policies": policies}


if __name__ == "__main__":
    c = normal()
    assert len(c["policies"]) == 6
    (ROOT / "experiments" / f"{c['name']}.json").write_text(json.dumps(c, indent=2) + "\n", encoding="utf-8")
    print(c["name"])  # noqa: T201
