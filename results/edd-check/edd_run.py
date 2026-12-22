"""Exploration: the rule baseline of main2-rule-* with EDD instead of SPT (start plan and planner), one seed.

    uv run python edd_run.py <config> <seed> <out>"""
import sys
from pathlib import Path

from simulation import experiment
from simulation.planners.dispatching import edd

experiment.spt = edd  # run_one takes the rule from this module's name, for the start plan and the planner
config = experiment.load([sys.argv[1]])[0]
print(experiment.run_task(config, "rule", int(sys.argv[2]), Path(sys.argv[3])))
