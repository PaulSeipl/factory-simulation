# Guide: experiments on the IfI Slurm cluster (Abaki)

Runs every experiment on the Abaki partition with `scripts/slurm-array.sh`. Read the shared rules in
[README.md](README.md) first (same commit everywhere, one machine type per table, check results once).

## What the RBG page says

Source: https://www.rz.ifi.lmu.de/infos/slurm_de.html (read 2026-11-13).

- Abaki access is requested by email to the RBG with a description of the use. The page asks for a supervisor's
  confirmation only for higher priority, not for access itself.
- Partition `Abaki`, QOS `abaki` (`-p Abaki -q abaki`).
- Limits: 15 running and 30 submitted jobs per user. Default run time 1 day, maximum 5 days.
- Abaki jobs are never suspended. Jobs on the student pool machines are paused when someone logs in there, so
  pool machines are not usable for timing tables (and a pause can trip CP-SAT's 30 s wall-clock limit).

## Laptop

Nothing new: Windows' built-in OpenSSH client (`ssh -V` in PowerShell), Git Bash and `uv` are enough. The RBG
login is reached with `ssh <user>@<login host>` (host name from the RBG).

## Setup (once, on the login node)

```bash
df -h ~                                              # no `quota` there; uv's Python, torch and .venv need ~1 GB
curl -LsSf https://astral.sh/uv/install.sh | sh
git clone git@github.com:PaulSeipl/factory-simulation.git ~/simulation
cd ~/simulation && git checkout <hash> && uv sync --frozen   # uv fetches Python 3.14 itself
sinfo -p Abaki -N -o '%N %c %z %m %f'                # node types
scontrol show reservations                           # reservations of other users block nodes
```

`uv` lives in `~/.local/bin`, which a non-interactive `ssh lmu '...'` shell does not have on its PATH; `sbatch`
passes the submitting environment on to the job, so a job submitted from such a shell finds no `uv` either. Start
every such command with `export PATH=$HOME/.local/bin:$PATH` (found 2026-12-07, protocol (171)).

- The clone needs read access to the GitHub repository: a read-only deploy key (repository settings → Deploy
  keys) generated on the login node. That key can only read this one repository.
- If the home quota is too small, set `UV_CACHE_DIR` and `UV_PYTHON_INSTALL_DIR` to a larger directory before
  `uv sync`.
- Nodes (2026-11-27): `abakus11/12` 4 cores (8 threads), `abakus21/22` 16 cores (32 threads). The script runs
  on `abakus21/22` only (one machine type per table). Slurm reports 1 MB memory per node, so jobs ask for no `--mem`.
- A weekly reservation of other users blocks all four nodes from Sunday 06:00 to Tuesday 06:00. A job whose time
  limit overlaps it does not start before Tuesday.
- `slurmstepd: error: Unable to create TMPDIR [/tmp/user/...]` in the log is harmless: Slurm falls back to `/tmp`.

## How the array script works

The cluster allocates whole nodes (`scontrol show config`: `SelectType = select/linear`, found 2026-12-02 by the
session "Kapazitätssignal (N1) aus dem Plan": a task asking for 8 CPUs held all 32 of its node). CP-SAT runs with 8
threads (`ExperimentConfig.workers`, 2026-11-28), so a run takes 8 physical cores and a node of 16 cores holds two
runs. The script therefore submits 2 array tasks, one per node, each with `--cpus-per-task=32`, and each task runs
two lanes at once. A lane is pinned with `taskset -c` to 8 physical cores of its own with both hardware threads (the
CPUs read from `lscpu -p=CPU,CORE`; the script checks that the job's cpuset allows them all). Task t holds the lanes
2t and 2t+1, and lane l runs the indices l, l+4, l+8, … one after the other with `uv run experiment task --index i`.
Before that, it skips every index whose row file exists with the configuration's hash (any host), so a task cut off
by its time limit loses only its current runs: submit the script again and it continues. `--time-min` lets Slurm
shorten a task so it ends before the reservation. The `.venv` is synced once on the login node, and the jobs run
with `UV_NO_SYNC=1`, so the lanes never modify the same `.venv` at once.

Two lanes side by side share the node's memory bandwidth and caches. CP-SAT stops each call at a wall-clock limit, so
its results depend on that throughput: a table never mixes runs of this script with runs alone on a node (every job
before 2026-12-02, e.g. 238047, ran one 8-CPU task per node). A dry run lists each lane's runs without starting them:
`DRY=1 SLURM_ARRAY_TASK_ID=0 SLURM_ARRAY_TASK_COUNT=2 SLURM_SUBMIT_DIR=$PWD bash scripts/slurm-array.sh <names>` (on
the login node; it needs `lscpu`).

## Submitting

```bash
cd ~/simulation && mkdir -p slurm-logs
sbatch scripts/slurm-array.sh                        # or with configuration names, as for `experiment`
squeue -u $USER                                      # what is running or waiting
tail -f slurm-logs/<jobid>_0.out                     # output of task 0
```

After the first hindsight run, set `--mem` from `sacct -j <job> -o JobID,MaxRSS,Elapsed`.

## Collecting

The rows land in `~/simulation/experiments/results/<config>/rows/` on the shared home directory. When `squeue` is
empty, run `uv run experiment merge` on the login node. It lists missing runs by `<policy>-<seed>`; find their
index in `uv run experiment list`. (Not `list --missing`: it counts only rows of the host it runs on, and every
compute node has its own host name.) Rerun them by submitting the
script again: it runs only the missing ones.

Then on the laptop, in Git Bash, into a folder of its own:

```bash
mkdir -p results-abaki
ssh <user>@<login host> 'tar -C ~/simulation -cz experiments/results' | tar -xz -C results-abaki
uv run experiment merge --out results-abaki/experiments/results
```
