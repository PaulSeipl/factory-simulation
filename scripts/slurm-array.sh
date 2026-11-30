#!/bin/bash
# Every experiment run on the IfI Abaki partition (see scripts/slurm.md).
#   mkdir -p slurm-logs && sbatch scripts/slurm-array.sh              # every configuration
#   sbatch scripts/slurm-array.sh sw-constant-undisturbed            # only these (indices refer to this list)
# Four tasks, two per node on abakus21/22 (16 physical cores each), each with the 8 CPU threads of CP-SAT
# (ExperimentConfig.workers). Task t takes the runs t, t+4, t+8, ... one after the other and skips every run whose
# row file exists with the configuration's hash, so a task cut off by its time limit loses only its current run:
# submit the script again and it continues.
#SBATCH --job-name=experiment
#SBATCH --partition=Abaki
#SBATCH --qos=abaki
#SBATCH --array=0-3
#SBATCH --exclude=abakus11,abakus12
#SBATCH --cpus-per-task=8
#SBATCH --hint=nomultithread
#SBATCH --time=5-00:00:00
#SBATCH --time-min=1-00:00:00
#SBATCH --output=slurm-logs/%A_%a.out
# abakus11/12 have 4 cores: one machine type per table (scripts/README.md rule 3). --exclude, not --nodelist: for a
# one-node job --nodelist demands every listed node. No --mem: Slurm knows no memory of these nodes (it reports 1 MB).
# --time-min lets Slurm shorten a task so it ends before the weekly reservation of other users (Sun 06:00 - Tue 06:00).
# shortcut: the runs are split by index, not handed out on demand, so a task with long runs ends last; switch to
# claim files if the tasks finish days apart.
set -euo pipefail
cd "${SLURM_SUBMIT_DIR:?}"  # experiments/ and the git dirty check are relative to the repository root
export UV_NO_SYNC=1         # .venv was synced once on the login node; the tasks must not sync it at once
pending=$(uv run python - "$SLURM_ARRAY_TASK_ID" "$SLURM_ARRAY_TASK_COUNT" "$@" <<'EOF'
import json, sys
from pathlib import Path
from simulation.experiment import load, tasks
task, count = int(sys.argv[1]), int(sys.argv[2])
for i, (c, p, s) in enumerate(tasks(load(sys.argv[3:]))):
    row = Path("experiments/results") / c.name / "rows" / f"{p}-{s}.json"
    if i % count == task and not (row.is_file() and json.loads(row.read_text("utf-8"))["config_hash"] == c.digest()):
        print(i)
EOF
)
echo "task $SLURM_ARRAY_TASK_ID: $(echo "$pending" | grep -c . || true) runs to do"
failed=0
for i in $pending; do
  uv run experiment task --index "$i" "$@" || { echo "run $i failed" >&2; failed=1; }
done
exit "$failed"
