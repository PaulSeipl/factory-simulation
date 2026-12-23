"""Writes the main experiments experiments/main2-<scenario>-<disturbance>.json (user 2026-12-02, via the session
"Timo Vision Experimente": "GA mit Phantome, 3 Configs mit 5 Seeds, 10 Tage").

    uv run python scripts/make_main_experiments.py

Base: the schöne-Welt configurations of scripts/make_schoene_welt_experiments.py (daily/load95, peak/load95,
daily/undisturbed, peak/undisturbed, constant/undisturbed; user 2026-12-02), with seeds 101 to 105 and 10 measured days
(warm-up and run-out 5 days each, as there), the peak from measured day 3 and the same wall clock per full call for
every objective, CP-SAT and the GA alike. Policies as there: rule, CP-SAT and the GA, each plain and with phantoms, and
under disturbance CP-SAT with triggered CP-SAT or GA calls (7 policies; 5 undisturbed, where nothing triggers). New
names, so the rows of the sw-* configurations stay.

`OBJECTIVE` is (O11) buffer first (math/06; short test of protocol (171), evaluated in (174), fixed by the user
2026-12-08, protocol (176)). `NORM` is None, release "bind all": the norm failed the criterion of protocol (151)
(protocol (165), user 2026-12-03) and stays an outlook. Rerun this script after changing it; it overwrites the files.

`PREFIX` main2 (user 2026-12-15, via "Timo Vision Experimente"): rework and flipped milling with attended setup 3 and
removal 2; the main-* files stay as job 245340 (tag exp-main-v1) ran them.

main2-rule-<scenario>-<disturbance>.json (user 2026-12-18): the rule baseline alone, its start plan by the rule too
(SPT + ECT) instead of CP-SAT. Files of their own: the configuration hash covers the whole file, so changing the policy
in main2-* would invalidate the finished rows of the other policies.

main2-ga30-<scenario>-load95.json (user 2026-12-19, via "Timo Vision Experimente"): `ga` and `ga-phantoms` with
trigger_time_limit per call after a disturbance, as the CP-SAT policies have it; in main2-* every GA call gets 60 s.

`FROZEN_HORIZON` (user 2026-12-21): the stability rule's frozen horizon of every policy in the files this script
writes, half a shift within the current one and full p-batch runs fixed (math/05 §6). Set here, not in `main_config`,
so the ablation and the o12 sweep, which build on `main_config`, keep the one-day horizon they ran with.

main2-edd-<scenario>-<disturbance>.json (user 2026-12-20): as main2-rule-*, with EDD + ECT instead of SPT + ECT.

main3-*daily-load78.json (user 2026-12-23): daily arrivals, disturbed as load95 but without the raised mean duration, so
against undisturbed only the disturbances change, and against load95 only the mean duration (math/22 §3)."""

import json
from pathlib import Path

from make_schoene_welt_experiments import config

ROOT = Path(__file__).parents[1]
CONFIGS = (("daily", "load95"), ("daily", "undisturbed"), ("peak", "load95"), ("peak", "undisturbed"),
           ("constant", "undisturbed"), ("daily", "load78"))
SEEDS = [101, 102, 103, 104, 105]  # not the seeds 1-5 the tuning used (user 2026-12-03)
MEASURE = 10  # measured days (user)
# the peak on measured days 3 to 7 (0-based), so that the two days after it are measured too (user 2026-12-02)
PEAK_START = 3
# seconds per full call (start plan, nesting/arrival), the same for every objective and for CP-SAT and the GA (user
# 2026-12-02, math/14 2026-11-30 "the same wall clock"): CP-SAT splits it over the objective's levels
# (call_time_limit), the GA takes it per call (time_limit); triggered calls keep trigger_time_limit 30 s for both
CALL_TIME_LIMIT = 60.0  # with call_budget: time a CP-SAT level leaves passes on to the levels below (user 2026-12-03)
# (1), rule of protocol (153): the winner of the kappa sweep, {"kappa": [k_O, k_S, k_C]}, or, if it is not
# clearly ahead of the flow run of (149), {"objective": "flow"}; {} is the lexicographic objective. Every CP-SAT and
# GA policy gets it (CALL_TIME_LIMIT gives every objective the same wall clock per call). Filled 2026-12-08: (O11)
# passed the acceptance rule of protocol (171) on job 244128 (protocol entry of 2026-12-08)
OBJECTIVE: dict = {"objective": "buffer_first"}
# (2), criterion of protocol (151) on job 239007: the norm "3 days + reserve" (an arrivals `norm`) or None, bind all.
# Decided 2026-12-03: None, bind all (protocol (165)). A norm would first need `experiment.measured` to select by
# acceptance, not release (protocol (153))
NORM: dict | None = None
PREFIX = "main2"  # main-*: job 245340 on 2275bd3 (exp-main-v1), removal only; main2-*: setup 3 + removal 2
FROZEN_HORIZON = "half_shift"
# under disturbance, every policy of the files this script writes, the rules included: the tardiness trigger at 0
# (protocol (238), as the ablation), and the GA policies plan the calls after a disturbance in trigger_time_limit as
# the CP-SAT policies do (user 2026-12-02, protocol (232)), so main2-ga30-* is no longer written (2026-12-21)
TARDINESS_TRIGGER = {"max_tardiness_increase": 0}
# the rerun's files get names of their own, so its rows never overwrite or mix with the main2-* rows (user 2026-12-21);
# the rule baselines are main3-rule-* (SPT + ECT) and main3-edd-* (EDD + ECT), each with its own start plan, and the
# `rule` policy is no longer part of main3-* (it started from a CP-SAT plan with another objective, protocol (229))
RERUN_PREFIX = "main3"
OVERTIME_TOLERANCE = 15  # minutes, every policy: the repair keeps planned overtime (user 2026-12-02, protocol (159))


def main_config(scenario: str, disturbance: str) -> dict:
    # load78 is load95 without load_target: mean factor 1, the utilization stays at base_load 0.78
    c = config(scenario, "load95" if disturbance == "load78" else disturbance)
    if disturbance == "load78":
        del c["load_target"]
    policies = {k: p | {"overtime_tolerance": OVERTIME_TOLERANCE} | (OBJECTIVE if p["planner"] != "rule" else {})
                for k, p in c["policies"].items()}
    arrivals = c["arrivals"] | ({"norm": NORM} if NORM is not None else {})
    days = c["days"] | {"measure": MEASURE} | ({"peak_start": PEAK_START} if scenario == "peak" else {})
    return c | {"name": f"{PREFIX}-{scenario}-{disturbance}", "seeds": SEEDS, "days": days, "arrivals": arrivals,
                "time_limit": CALL_TIME_LIMIT, "call_time_limit": CALL_TIME_LIMIT, "call_budget": True,
                "policies": policies}


def rule_config(c: dict) -> dict:
    """The rule policy of the main configuration `c` alone, with the rule's own start plan."""
    return {k: v for k, v in c.items() if k != "trigger_time_limit"} | {
        "name": c["name"].replace(PREFIX, f"{PREFIX}-rule", 1),
        "policies": {"rule": c["policies"]["rule"] | {"start": "rule"}}}


def edd_config(c: dict) -> dict:
    """As `rule_config`, with EDD instead of SPT for the start plan and the planner."""
    r = rule_config(c)
    return r | {"name": c["name"].replace(PREFIX, f"{PREFIX}-edd", 1),
                "policies": {"edd": r["policies"]["rule"] | {"rule": "edd"}}}


def ga30_config(c: dict) -> dict:
    """The plain GA policies of the main configuration `c` with the GA under trigger_time_limit after a disturbance."""
    return c | {"name": c["name"].replace(PREFIX, f"{PREFIX}-ga30", 1),
                "policies": {p: c["policies"][p] | {"triggered": "ga"} for p in ("ga", "ga-phantoms")}}


if __name__ == "__main__":
    for scenario, disturbance in CONFIGS:
        c = main_config(scenario, disturbance)
        disturbed = disturbance != "undisturbed"
        c["policies"] = {k: p | {"frozen_horizon": FROZEN_HORIZON} | (TARDINESS_TRIGGER if disturbed else {})
                         | ({"triggered": "ga"} if disturbed and k in ("ga", "ga-phantoms") else {})
                         for k, p in c["policies"].items()}
        assert len(c["policies"]) == (5 if disturbance == "undisturbed" else 7)
        baselines = rule_config(c), edd_config(c)
        c["policies"] = {k: p for k, p in c["policies"].items() if k != "rule"}
        for x in (c, *baselines):
            x = x | {"name": x["name"].replace(PREFIX, RERUN_PREFIX, 1)}
            (ROOT / "experiments" / f"{x['name']}.json").write_text(json.dumps(x, indent=2) + "\n", encoding="utf-8")
            print(x["name"])  # noqa: T201
