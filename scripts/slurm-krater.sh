#!/bin/bash
# main3 runs on the student pool nodes (partition Krater, 7 cores / 14 threads each), one run at a time per node.
# Pool jobs are paused while somebody is logged in at the machine (https://www.rz.ifi.lmu.de/infos/slurm_de.html);
# a pause inside a planner call uses up its wall-clock limit. So a heartbeat runs beside each run: a paused job
# writes no beats, the gap shows the pause, the row is moved to paused/ and the run is repeated
# (at most 3 tries). At most 15 jobs of a user run at once, both Abaki tasks included: at most 13 array tasks here.
# Never submit this from .worktrees/main3: slurm-array.sh would skip rows it finds there, and one table must not mix
# machine types. Use the worktree .worktrees/main3-krater. The script is piped to sbatch, so that worktree stays clean:
#   ssh lmu 'export PATH=$HOME/.local/bin:$PATH; cd ~/simulation/.worktrees/main3-krater && sbatch \
#     --array=0-12 --time=12:00:00 --exclude="krater[01-15]"' < scripts/slurm-krater.sh
# The tasks share one list of runs: each takes the next run nobody has claimed (mkdir is atomic, also on NFS). Runs with
# a row are skipped, so submitting again after a cut continues. RUNS="0 10 60" (sbatch --export=ALL,RUNS=...) runs only
# these indices of `experiment list` in the order of NAMES. Two of these jobs at once only with shared claims: the second
# one gets CLAIMS=<job id of the first>. Other users also compute on these nodes outside Slurm (found 2026-12-22): a node
# with a foreign process takes no further run; the beats show the load, for runs where one starts midway.
# SET=load78 (sbatch --export=ALL,SET=load78) runs the 40 runs of main3-*daily-load78 instead (protocol (339)); RUNS then
# counts within these 40. Copy their three files into the worktree's experiments/ first, 0792dcf does not have them.
#SBATCH --job-name=krater
#SBATCH --partition=Krater
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=14
#SBATCH --no-requeue
#SBATCH --output=slurm-logs/%A_%a.out
set -euo pipefail
cd "${SLURM_SUBMIT_DIR:?}"
[[ $(basename "$PWD") == main3-krater ]] || { echo "wrong worktree: $PWD" >&2; exit 1; }
export UV_NO_SYNC=1
NAMES=(main3-daily-load95 main3-peak-load95 main3-rule-daily-load95 main3-rule-peak-load95 main3-edd-daily-load95
  main3-edd-peak-load95 main3-daily-undisturbed main3-peak-undisturbed main3-constant-undisturbed
  main3-rule-daily-undisturbed main3-rule-peak-undisturbed main3-rule-constant-undisturbed
  main3-edd-daily-undisturbed main3-edd-peak-undisturbed main3-edd-constant-undisturbed)
expected=170
case ${SET:-} in
  "") ;;
  load78) NAMES=(main3-daily-load78 main3-rule-daily-load78 main3-edd-daily-load78) expected=40 ;;
  *) echo "unknown SET: $SET" >&2; exit 1 ;;
esac
MAX_GAP=5  # seconds between two beats (one per second) that count as a pause

cpu=$(lscpu | grep 'Model name' | tr -s ' ')
echo "$(hostname): $cpu, $(nproc) CPUs, load $(cut -d' ' -f1-3 /proc/loadavg)"
[[ $cpu == *5750G* && $(nproc) -eq 14 ]] || { echo "other hardware than the test 257788" >&2; exit 1; }

declare -A row  # run index -> its row file
order=()        # daily load 95, peak load 95, the rest; seed by seed, so a cut leaves whole seeds of every variant
while read -r _ seed i config policy; do
  row[$i]=experiments/results/$config/rows/$policy-$seed.json
  order+=("$i")
done < <(uv run experiment list "${NAMES[@]}" |
  awk '{ print ($2 ~ /daily-load95/ ? 0 : $2 ~ /peak-load95/ ? 1 : 2), $4, $1, $2, $3 }' | sort -n -k1,1 -k2,2 -k3,3)
((${#order[@]} == expected)) || { echo "expected $expected runs, got ${#order[@]}" >&2; exit 1; }
[[ -z "${RUNS:-}" ]] || read -ra order <<<"$RUNS"
claims=claims/${CLAIMS:-$SLURM_ARRAY_JOB_ID}
mkdir -p "$claims" paused

attempt() {  # attempt <run index> <try>: 0 row written without a pause, 1 the run failed, 2 paused
  local i=$1 beats=slurm-logs/beats-$SLURM_ARRAY_JOB_ID-$1-$2.txt beat start=$EPOCHSECONDS code=0 gap load
  # the time and the load: a load well above the 8 solver threads means a stranger's process beside the run
  (while :; do echo "$EPOCHSECONDS $(cut -d' ' -f1 /proc/loadavg)"; sleep 1; done) >"$beats" &
  beat=$!
  uv run experiment task --index "$i" "${NAMES[@]}" >/dev/null || code=$?
  kill "$beat"; wait "$beat" 2>/dev/null || true
  echo "$EPOCHSECONDS 0" >>"$beats"
  read -r gap load < <(awk 'NR > 1 && $1 - p > g { g = $1 - p } { p = $1 } $2 > l { l = $2 } END { print g + 0, l + 0 }' "$beats")
  echo "run $i try $2: exit $code, $((EPOCHSECONDS - start)) s, longest gap $gap s, highest load $load, ${row[$i]}"
  ((code == 0)) || return 1
  ((gap <= MAX_GAP)) || { mv "${row[$i]}" "paused/$i-$SLURM_ARRAY_JOB_ID-$2.json"; return 2; }
}

foreign() {  # CPU use of all other users in percent of one CPU, over 3 s
  top -b -d 3 -n 2 -w 512 | awk -v me="$(id -un)" '/^top -/ { n++ } n == 2 && $1 + 0 > 0 && $2 != me { s += $9 } END { print int(s) }'
}

failed=0 in_a_row=0
for i in "${order[@]}"; do
  [[ ! -f ${row[$i]} && ! -d $claims/$i ]] || continue
  others=$(foreign)
  ((others < 100)) || { echo "other users compute here ($others %): this node stops" >&2; failed=1; break; }
  mkdir "$claims/$i" 2>/dev/null || continue
  for try in 1 2 3; do
    result=0
    attempt "$i" "$try" || result=$?
    ((result == 2)) || break
  done
  if ((result == 0)); then in_a_row=0; continue; fi
  echo "run $i: no valid row" >&2
  failed=1
  ((++in_a_row < 2)) || { echo "two runs in a row without a row: this node stops" >&2; break; }
done
exit "$failed"
