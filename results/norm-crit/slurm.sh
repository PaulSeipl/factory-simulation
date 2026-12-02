#!/bin/bash
# Decision runs of the release norm (protocol (151)) on the IfI Abaki partition (see scripts/slurm.md).
#   mkdir -p slurm-logs && sbatch results/norm-crit/slurm.sh
#   DRY=1 SLURM_ARRAY_TASK_ID=0 SLURM_SUBMIT_DIR=$PWD bash results/norm-crit/slurm.sh  # list only
# 20 runs: policies cpsat-phantoms, rule x arms norm3, none x seeds 1-5, 5 measured + 2 run-out days.
# The cluster allocates whole nodes (SelectType select/linear, 2026-12-02: a task asking for 8 CPUs holds all 32), so
# a task runs two lanes at once, each pinned to 8 physical cores of its own (both hardware threads), the CPU threads
# of CP-SAT (ExperimentConfig.workers). Tasks 0 and 1 hold the lanes 0-1 and 2-3; lane l runs the runs l, l+4, l+8, ...
# one after the other (CP-SAT first, so the two lanes of a node start with CP-SAT side by side). Task 2 runs run 0
# (norm3-cpsat-phantoms-1) once more alone on a node, on the cores of lane 0, with the suffix "-solo": it measures
# what the neighbour lane costs CP-SAT (one pair, confounded by CP-SAT's run-to-run spread).
# A run whose row file exists is skipped, so a task cut off by its time limit loses only its current runs: submit
# the script again and it continues (check squeue first: no claim files). The skip ignores the commit: delete
# results/norm-crit/*-row.json before a rerun on a new commit.
#SBATCH --job-name=norm-crit
#SBATCH --partition=Abaki
#SBATCH --qos=abaki
#SBATCH --array=0-2
#SBATCH --exclude=abakus11,abakus12
#SBATCH --cpus-per-task=32
#SBATCH --time=12:00:00
#SBATCH --output=slurm-logs/%A_%a.out
# --time: a lane has at most 3 CP-SAT runs (60-95 min each on the laptop, alone) and 2 rule runs (10-13 min); 12 h
# leaves room for a slower node and the neighbour lane. --cpus-per-task=32, no --hint=nomultithread: the whole node
# with both hardware threads in the job's cpuset, so the taskset masks below are not cut down silently.
# No --mem: Slurm knows no memory of these nodes (it reports 1 MB).
set -euo pipefail
cd "${SLURM_SUBMIT_DIR:?}"  # results/ and the git dirty check are relative to the repository root
export UV_NO_SYNC=1         # .venv was synced once on the login node; the tasks must not sync it at once
runs=()
for policy in cpsat-phantoms rule; do
  for arm in norm3 none; do
    for seed in 1 2 3 4 5; do runs+=("$policy $arm $seed"); done
  done
done
LANES=4
echo "$(hostname): $(grep Cpus_allowed_list /proc/self/status)"

cpus() {  # logical CPUs of the physical cores 8g .. 8g+7 (in the order lscpu numbers the cores) of this node
  local cores
  cores=$(lscpu -p=CPU,CORE | grep -v '^#' | cut -d, -f2 | sort -n -u | sed -n "$((8 * $1 + 1)),$((8 * $1 + 8))p")
  [[ $(echo "$cores" | grep -c .) -eq 8 ]] || { echo "$(hostname): fewer than $((8 * $1 + 8)) cores" >&2; return 1; }
  local list
  list=$(lscpu -p=CPU,CORE | grep -v '^#' | awk -F, -v set=" $(echo $cores) " 'index(set, " " $2 " ") {print $1}' | paste -sd,)
  # taskset only intersects with the cpuset, it fails only on an empty intersection: check the CPUs are all allowed
  [[ -n "${DRY:-}" || $(taskset -c "$list" nproc) -eq $(echo "$list" | tr , ' ' | wc -w) ]] \
    || { echo "$(hostname): the cpuset does not allow CPUs $list" >&2; return 1; }
  echo "$list"
}

run() {  # run <index> <cpu list> [suffix]
  local policy arm seed tag
  read -r policy arm seed <<< "${runs[$1]}"
  tag="$arm-$policy-$seed${3:-}"
  if [[ -f "results/norm-crit/$tag-row.json" ]]; then echo "run $1 done: $tag"; return 0; fi
  echo "run $1: $tag on CPUs $2"
  if [[ -n "${DRY:-}" ]]; then return 0; fi
  RUN_SUFFIX="${3:-}" taskset -c "$2" uv run python results/norm-crit/run.py "$policy" "$arm" 5 2 "$seed" \
    > "results/norm-crit/log-$tag.txt" 2>&1 || { echo "run $1 failed: $tag" >&2; return 1; }
}

lane() {  # lane <l> <core group>: the runs l, l + LANES, ... one after the other
  local set failed=0 i
  set=$(cpus "$2")
  for ((i = $1; i < ${#runs[@]}; i += LANES)); do run "$i" "$set" || failed=1; done
  return "$failed"
}

if [[ "$SLURM_ARRAY_TASK_ID" == 2 ]]; then
  solo=$(cpus 0)  # its own line: a failing substitution inside the arguments of run would not stop the script
  run 0 "$solo" -solo
  exit
fi
a=$((2 * SLURM_ARRAY_TASK_ID))
lane "$a" 0 & first=$!
lane "$((a + 1))" 1 & second=$!
failed=0
wait "$first" || failed=1
wait "$second" || failed=1
exit "$failed"
