#!/bin/bash
# Decision runs of the release norm (protocol (151)) on the IfI Abaki partition (see scripts/slurm.md).
#   mkdir -p slurm-logs && sbatch results/norm-crit/slurm.sh
#   DRY=1 SLURM_ARRAY_TASK_ID=0 SLURM_ARRAY_TASK_COUNT=4 SLURM_SUBMIT_DIR=$PWD bash results/norm-crit/slurm.sh  # list only
# 20 runs: policies cpsat-phantoms, rule x arms norm3, none x seeds 1-5, 5 measured + 2 run-out days. Four tasks, two
# per node on abakus21/22, each with the 8 CPU threads of CP-SAT. Task t takes the runs t, t+4, t+8, ... one after the
# other (the CP-SAT runs come first, so each task gets 2-3 of them) and skips every run whose row file exists, so a
# task cut off by its time limit loses only its current run: submit the script again and it continues (check squeue
# first: no claim files). The skip ignores the commit: delete results/norm-crit/*-row.json before a rerun on a new commit.
#SBATCH --job-name=norm-crit
#SBATCH --partition=Abaki
#SBATCH --qos=abaki
#SBATCH --array=0-3
#SBATCH --exclude=abakus11,abakus12
#SBATCH --cpus-per-task=8
#SBATCH --hint=nomultithread
#SBATCH --time=12:00:00
#SBATCH --output=slurm-logs/%A_%a.out
# --time: a task has at most 3 CP-SAT runs (60-95 min each on the laptop) and 3 rule runs (10-13 min); 12 h leaves
# room for a slower node. No --mem: Slurm knows no memory of these nodes (it reports 1 MB).
set -euo pipefail
cd "${SLURM_SUBMIT_DIR:?}"  # results/ and the git dirty check are relative to the repository root
export UV_NO_SYNC=1         # .venv was synced once on the login node; the tasks must not sync it at once
runs=()
for policy in cpsat-phantoms rule; do
  for arm in norm3 none; do
    for seed in 1 2 3 4 5; do runs+=("$policy $arm $seed"); done
  done
done
failed=0
for ((i = SLURM_ARRAY_TASK_ID; i < ${#runs[@]}; i += SLURM_ARRAY_TASK_COUNT)); do
  read -r policy arm seed <<< "${runs[$i]}"
  if [[ -f "results/norm-crit/$arm-$policy-$seed-row.json" ]]; then echo "run $i done: $arm-$policy-$seed"; continue; fi
  echo "run $i: $arm-$policy-$seed"
  if [[ -n "${DRY:-}" ]]; then continue; fi
  uv run python results/norm-crit/run.py "$policy" "$arm" 5 2 "$seed" \
    > "results/norm-crit/log-$arm-$policy-$seed.txt" 2>&1 || { echo "run $i failed" >&2; failed=1; }
done
exit "$failed"
