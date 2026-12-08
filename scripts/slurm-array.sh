#!/bin/bash
# Every experiment run on the IfI Abaki partition (see scripts/slurm.md).
#   mkdir -p slurm-logs && sbatch scripts/slurm-array.sh              # every configuration
#   sbatch scripts/slurm-array.sh sw-constant-undisturbed            # only these (indices refer to this list)
#   DRY=1 SLURM_ARRAY_TASK_ID=0 SLURM_ARRAY_TASK_COUNT=2 SLURM_SUBMIT_DIR=$PWD bash scripts/slurm-array.sh ...  # list only
# The cluster allocates whole nodes (SelectType select/linear, 2026-12-02: a task asking for 8 CPUs held all 32), so
# each of the two tasks holds one node of abakus21/22 (16 physical cores) and runs two lanes at once, each pinned to
# 8 physical cores of its own (both hardware threads), the CPU threads of CP-SAT (ExperimentConfig.workers). Task t
# holds the lanes 2t and 2t+1; lane l takes the runs l, l+4, l+8, ... one after the other and skips every run whose
# row file exists with the configuration's hash, so a task cut off by its time limit loses only its current runs:
# submit the script again and it continues. Two lanes side by side share the node's memory bandwidth and caches:
# CP-SAT's wall-clock limit per call makes a run's result depend on that, so a table never mixes runs of this script
# with runs alone on a node (before 2026-12-02, e.g. job 238047).
#SBATCH --job-name=experiment
#SBATCH --partition=Abaki
#SBATCH --qos=abaki
#SBATCH --array=0-1
#SBATCH --exclude=abakus11,abakus12
#SBATCH --cpus-per-task=32
#SBATCH --time=5-00:00:00
#SBATCH --time-min=1-00:00:00
#SBATCH --output=slurm-logs/%A_%a.out
# abakus11/12 have 4 cores: one machine type per table (scripts/README.md rule 3). --exclude, not --nodelist: for a
# one-node job --nodelist demands every listed node. No --mem: Slurm knows no memory of these nodes (it reports 1 MB).
# --cpus-per-task=32, no --hint=nomultithread: the whole node with both hardware threads in the job's cpuset, so the
# taskset masks below are not cut down silently.
# --time-min lets Slurm shorten a task so it ends before the weekly reservation of other users (Sun 06:00 - Tue 06:00).
# shortcut: the runs are split by index, not handed out on demand, so a lane with long runs ends last; switch to
# claim files if the lanes finish days apart.
set -euo pipefail
cd "${SLURM_SUBMIT_DIR:?}"  # experiments/ and the git dirty check are relative to the repository root
export UV_NO_SYNC=1         # .venv was synced once on the login node; the tasks must not sync it at once
LANES=$((2 * SLURM_ARRAY_TASK_COUNT))
echo "$(hostname): $(grep Cpus_allowed_list /proc/self/status)"

cpus() {  # logical CPUs of the physical cores 8g .. 8g+7 (in the order lscpu numbers the cores) of this node
  local cores list
  cores=$(lscpu -p=CPU,CORE | grep -v '^#' | cut -d, -f2 | sort -n -u | sed -n "$((8 * $1 + 1)),$((8 * $1 + 8))p")
  [[ $(echo "$cores" | grep -c .) -eq 8 ]] || { echo "$(hostname): fewer than $((8 * $1 + 8)) cores" >&2; return 1; }
  list=$(lscpu -p=CPU,CORE | grep -v '^#' | awk -F, -v set=" $(echo $cores) " 'index(set, " " $2 " ") {print $1}' | paste -sd,)
  # taskset only intersects with the cpuset, it fails only on an empty intersection: check the CPUs are all allowed
  [[ -n "${DRY:-}" || $(taskset -c "$list" nproc) -eq $(echo "$list" | tr , ' ' | wc -w) ]] \
    || { echo "$(hostname): the cpuset does not allow CPUs $list" >&2; return 1; }
  echo "$list"
}

pending() {  # pending <lane> <configuration names...>: the indices of the lane without a row of the current hash
  uv run python - "$@" <<'EOF'
import json, sys
from pathlib import Path
from simulation.experiment import load, tasks
lane, lanes = int(sys.argv[1]), int(sys.argv[2])
for i, (c, p, s) in enumerate(tasks(load(sys.argv[3:]))):
    row = Path("experiments/results") / c.name / "rows" / f"{p}-{s}.json"
    if i % lanes == lane and not (row.is_file() and json.loads(row.read_text("utf-8"))["config_hash"] == c.digest()):
        print(i)
EOF
}

lane() {  # lane <l> <core group> <configuration names...>
  local l=$1 g=$2 set todo failed=0 i
  shift 2
  set=$(cpus "$g")
  todo=$(pending "$l" "$LANES" "$@")
  echo "lane $l on CPUs $set: $(echo "$todo" | grep -c . || true) runs to do"
  for i in $todo; do
    if [[ -n "${DRY:-}" ]]; then echo "lane $l: run $i"; continue; fi
    taskset -c "$set" uv run experiment task --index "$i" "$@" || { echo "lane $l: run $i failed" >&2; failed=1; }
  done
  return "$failed"
}

a=$((2 * SLURM_ARRAY_TASK_ID))
lane "$a" 0 "$@" & first=$!
lane "$((a + 1))" 1 "$@" & second=$!
failed=0
wait "$first" || failed=1
wait "$second" || failed=1
exit "$failed"
