#!/bin/bash
# ablation3-peak-load95 (13 runs of the GA) on the student pool nodes, one run at a time per node. A copy of
# scripts/slurm-krater.sh (main3) with another list of runs; the reasons for the heartbeat, the repeat of paused runs,
# the shared claims and the check for foreign processes are there. Differences: the runs come from
# scripts/run_ablation.py --run (it adds the near-term and promise metrics), and nothing else runs in its worktree.
#   ssh lmu 'export PATH=$HOME/.local/bin:$PATH; cd ~/simulation/.worktrees/ablation3 && mkdir -p slurm-logs && sbatch \
#     --exclude="krater[01-15]" scripts/slurm-ablation3.sh'
# Submit once main3 has all its rows: a dependency on its job would also fire when that job is cut by its time limit.
# Submitting again after a cut continues: runs with a row are skipped. At the end, never run_ablation.py without --run
# (it repeats rows of other hosts), but: uv run experiment merge ablation3-peak-load95 --out results/ablation3
#SBATCH --job-name=ablation3
#SBATCH --partition=Krater
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=14
#SBATCH --array=0-10
#SBATCH --time=08:00:00
#SBATCH --no-requeue
#SBATCH --output=slurm-logs/%A_%a.out
set -euo pipefail
cd "${SLURM_SUBMIT_DIR:?}"
[[ $(basename "$PWD") == ablation3 ]] || { echo "wrong worktree: $PWD" >&2; exit 1; }
export UV_NO_SYNC=1
CONFIG=ablation3-peak-load95 OUT=results/ablation3
MAX_GAP=5  # seconds between two beats (one per second) that count as a pause

cpu=$(lscpu | grep 'Model name' | tr -s ' ')
echo "$(hostname): $cpu, $(nproc) CPUs, load $(cut -d' ' -f1-3 /proc/loadavg)"
[[ $cpu == *5750G* && $(nproc) -eq 14 ]] || { echo "other hardware than main3" >&2; exit 1; }

order=()  # seed by seed, so a cut leaves whole pairs
for seed in 101 102 103 104 105 106; do order+=("no-stability-$seed" "full-$seed"); done
order+=(full-repeat-101)
claims=claims/${CLAIMS:-$SLURM_ARRAY_JOB_ID}
mkdir -p "$claims" paused

attempt() {  # attempt <run> <try>: 0 row written without a pause, 1 the run failed, 2 paused
  local run=$1 beats=slurm-logs/beats-$SLURM_ARRAY_JOB_ID-$1-$2.txt beat start=$EPOCHSECONDS code=0 gap load
  local row=$OUT/$CONFIG/rows/$1.json
  (while :; do echo "$EPOCHSECONDS $(cut -d' ' -f1 /proc/loadavg)"; sleep 1; done) >"$beats" &
  beat=$!
  uv run python scripts/run_ablation.py --config "$CONFIG" --run "$run" --out "$OUT" || code=$?
  kill "$beat"; wait "$beat" 2>/dev/null || true
  echo "$EPOCHSECONDS 0" >>"$beats"
  read -r gap load < <(awk 'NR > 1 && $1 - p > g { g = $1 - p } { p = $1 } $2 > l { l = $2 } END { print g + 0, l + 0 }' "$beats")
  echo "run $run try $2: exit $code, $((EPOCHSECONDS - start)) s, longest gap $gap s, highest load $load"
  ((code == 0)) && [[ -f $row ]] || return 1
  ((gap <= MAX_GAP)) || { mv "$row" "paused/$run-$SLURM_ARRAY_JOB_ID-$2.json" || return 1; return 2; }
}

foreign() {  # CPU use of all other users in percent of one CPU, over 3 s
  top -b -d 3 -n 2 -w 512 | awk -v me="$(id -un)" '/^top -/ { n++ } n == 2 && $1 + 0 > 0 && $2 != me { s += $9 } END { print int(s) }'
}

failed=0
for run in "${order[@]}"; do
  [[ ! -f $OUT/$CONFIG/rows/$run.json && ! -d $claims/$run ]] || continue
  others=$(foreign)
  ((others < 100)) || { echo "other users compute here ($others %): this node stops" >&2; failed=1; break; }
  mkdir "$claims/$run" 2>/dev/null || continue
  for try in 1 2 3; do
    result=0
    attempt "$run" "$try" || result=$?
    ((result == 2)) || break
  done
  ((result == 0)) || { echo "run $run: no valid row, this node stops" >&2; failed=1; break; }
done
exit "$failed"
