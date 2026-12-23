# Computing environment of the experiments

Read on 2026-12-23. For the thesis: section 6.2 (hardware, operating system, Python version). "Not recorded" means that no
value was measured; do not fill it from memory.

## Main study (`main3-*`, 168 of 170 runs so far)

| | Value | Source |
|---|---|---|
| Nodes | Krater pool of the IfI, LMU; 17 different nodes, one run at a time per node | column `host` of the rows |
| CPU | AMD Ryzen 7 PRO 5750G with Radeon Graphics | `lscpu` at the start of every job, checked by `scripts/slurm-krater.sh` |
| Cores | 7 cores, 14 threads visible per node | `scontrol show node`, `nproc` in every job |
| Clock speed | not recorded | |
| RAM | total not recorded (Slurm holds a placeholder); about 117 GB free on krater19 | `scontrol show node krater19` |
| Operating system | Ubuntu, Linux 6.8.0-163-generic, glibc 2.39 | `scontrol`, Python |
| Slurm | 23.11.4 | `scontrol` |
| Threads used | 8: CP-SAT threads (`num_workers`) or BRKGA processes (joblib) | `workers` in `experiments/main3-*.json` |
| Python | 3.14.10 (Clang 23.1.3), managed by uv 0.13.10 | `uv run python -VV` |
| Code | commit `0792dcf` | column `commit` of the rows |
| Packages | `uv.lock` of that commit, md5 `d6c47ea1480679a17a3bae13ac8f0d06`; environment installed 2026-12-22 15:10, before the first run | `md5sum`, `stat` |

Limits per planner call (wall clock): 60 s at an arrival, 30 s after a trigger; deterministic limit of CP-SAT 300.
The other solver parameters are set in `src/simulation/planners/cpsat.py` and `ga.py` at that commit.

Outside use: other users computed on some nodes during the runs, see protocol (331), `results-krater/foreign-load.log`
and `results-krater/draft/README.md`.

## Packages that influence the results

| Package | Version | Used for |
|---|---|---|
| ortools | 9.15.6755 | CP-SAT |
| numpy | 2.5.4 | arrays |
| joblib | 1.6.0 (cloudpickle 3.1.3) | parallel processes of the BRKGA |
| pydantic | 2.14.1 (pydantic-core 2.50.1) | reading and checking files, not the search |

## Ablation (`ablation2-daily-load95`, 19 runs)

| | Value | Source |
|---|---|---|
| Computer | home PC, host `cachyos-p` | column `host` of the rows |
| CPU | Intel Core i7-6700K, 4 cores, 8 threads | `scripts/home-pc.md` |
| Clock speed | limited to at most 3.5 GHz | told by the user, 2026-12-23 |
| Operating system | CachyOS (Linux), kernel 7.3.4-1-cachyos on 2026-12-23 (after the runs) | `scripts/home-pc.md`, `uname -r` |
| Threads used | 8, so two per physical core | configuration |
| Code | commit `0792dcf`, so the same `uv.lock` as above | column `commit` |
| Python | 3.14.10 | told by the user, 2026-12-23 |
| Installed packages | ortools 9.15.6755, numpy 2.5.4, joblib 1.6.0, as on the cluster | `uv pip freeze`, run by the user on 2026-12-23 in a checkout at `999477e`, not at the commit of the runs |

The two computers differ, and the planners stop by wall clock: compare ablation runs only with each other, never with
`main3`.

## All packages installed on the cluster (`uv pip freeze`)

```
absl-py==2.5.1
annotated-types==0.8.0
asttokens==3.0.2
cloudpickle==3.1.3
comm==0.2.3
contourpy==1.4.0
cycler==0.12.1
debugpy==1.8.22
execnet==2.1.2
executing==2.3.0
fonttools==4.67.0
immutabledict==4.3.1
iniconfig==2.3.1
ipykernel==7.4.0
ipython==9.17.1
ipython-pygments-lexers==1.1.1
jedi==0.20.1
joblib==1.6.0
jupyter-client==8.10.0
jupyter-core==5.9.1
kiwisolver==1.5.1
matplotlib==3.11.2
matplotlib-inline==0.2.2
nest-asyncio2==1.7.4
numpy==2.5.4
ortools==9.15.6755
packaging==26.3
pandas==3.0.6
parso==0.8.7
pexpect==4.9.0
pillow==13.0.0
platformdirs==4.13.5
pluggy==1.7.0
prompt-toolkit==3.0.53
protobuf==6.33.6
psutil==7.2.2
ptyprocess==0.7.0
pure-eval==0.2.4
pydantic==2.14.1
pydantic-core==2.50.1
pygments==2.21.0
pyparsing==3.3.3
pytest==9.1.1
pytest-xdist==3.8.0
python-dateutil==2.9.0.post0
pyzmq==27.2.0
six==1.17.0
stack-data==0.6.3
tornado==6.5.10
traitlets==5.16.1
typing-extensions==4.16.0
typing-inspection==0.4.4
wcwidth==0.9.2
```
