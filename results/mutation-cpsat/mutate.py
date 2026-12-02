"""Mutation test of the CP-SAT model (planners/cpsat.py): which constraint can be removed without any test failing?

Each mutant is a copy of `src` with one constraint of math/12 removed or weakened; the CP-SAT tests run against it
(PYTHONPATH puts the copy in front of the installed package). A mutant that no test kills marks a constraint whose
removal the tests do not notice. One CSV row per mutant is appended to results/mutation-cpsat/mutants.csv when it
ends (an abort keeps what was computed).

Usage (from the project root): python results/mutation-cpsat/mutate.py <scratch dir> [core|all] [mutant id ...]
"""

import csv
import os
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).parents[2]
OUT = Path(__file__).parent / "mutants.csv"
CPSAT = Path("simulation") / "planners" / "cpsat.py"
CORE = ["tests/test_cpsat.py", "tests/test_cpsat_workers.py", "tests/test_cpsat_calendar.py",
        "tests/test_s_batch_cpsat.py", "tests/test_competing_removals.py", "tests/test_phantoms.py",
        "tests/test_worker_objective.py", "tests/test_stability.py"]

# (id, constraint of math/12, exact text in cpsat.py, replacement); each text occurs exactly once
MUTANTS = [
    ("C1", "C1 one machine", "    model.add_exactly_one(x for _, _, x in lits)  # C1", "    pass"),
    ("C2", "C2 duration on its machine", "        model.add(b.ends[o] == b.starts[o] + sum(p * x for _, p, x in lits))  # C2",
     "        pass"),
    ("C1'", "C1' fixed duration without machine", "            model.add(b.ends[o] == b.starts[o] + fixed)",
     "            pass"),
    ("C3", "C3 precedence", "                b.model.add(b.starts[o] >= b.ends[q])", "                pass"),
    ("C4C6", "C4 release, C6 not before t", "model.new_int_var(max(ci.release[o], fz.t), b.horizon, f\"S_{o}\")",
     "model.new_int_var(0, b.horizon, f\"S_{o}\")"),
    ("C5", "C5 machine no-overlap", "        b.model.add_no_overlap(intervals)  # C5", "        pass"),
    ("C7m", "C7 frozen operation blocks its machine",
     "        b.per_machine[m].append(model.new_fixed_size_interval_var(f.start, fz.end_of[o] - f.start, f\"frozen_{o}\"))",
     "        pass"),
    ("C8", "C8 one machine per run", "                b.model.add(x == x_first.get(m, 0))", "                pass"),
    ("C9", "C9 run blocks its machine", "            b.per_machine[m].append(blocked)", "            pass"),
    ("C10cap", "C10 p-batch capacity", "            model.add(sum(members[j]) <= capacity * used[j])", "            pass"),
    ("C10start", "C10 p-batch member starts with its slot",
     "                model.add(b.starts[o] == slot_start[j]).only_enforce_if(y_oj)", "                pass"),
    ("C11", "C11 one worker per share", "        model.add(sum(v for _, v in lits) == present)", "        pass"),
    ("C12", "C12 worker no-overlap",
     "        b.model.add_no_overlap(intervals)  # C12 (with the calendar also C13 and the breaks, C14)", "        pass"),
    ("C7w", "C7 started share occupies its worker",
     "                b.per_worker[z := ci.worker_ids.index(w)].append(model.new_fixed_size_interval_var(a, n, f\"fw_{o}\"))",
     "                z = ci.worker_ids.index(w)"),
    ("C7o", "C7^o pending removal gets a worker",
     "            model.add_exactly_one(v for _, v in b.frozen_workers[o])", "            pass"),
    ("C13night", "C13 night and weekend",
     "                per_worker[z].append(model.new_fixed_size_interval_var(a, ds + cal.shift_start - a, f\"off_{z}_{d}\"))",
     "                pass"),
    ("C13ot", "C13 overtime limit per day",
     "                per_worker[z].append(model.new_interval_var(h_end + ot, cal.max_overtime - ot, latest,\n"
     "                                                            f\"after_{z}_{d}\"))", "                pass"),
    ("C14", "C14 break blocks its worker",
     "            per_worker[z].append(model.new_fixed_size_interval_var(b, cal.break_length, f\"brk_{z}_{d}\"))",
     "            pass"),
    ("C7b", "C7^b taken break blocks its worker",
     "                per_worker[z].append(model.new_fixed_size_interval_var(b, cal.break_length, f\"br_{z}_{d}\"))",
     "                pass"),
    ("C6b", "C6^b break not before t", "lo, hi = max(ds + cal.break_earliest, t), ds + cal.break_latest",
     "lo, hi = ds + cal.break_earliest, ds + cal.break_latest"),
    ("C15end", "C15 member ends with its slot",
     "                model.add(ends[o] == e_slot[j]).only_enforce_if(y_oj)  # batch availability", "                pass"),
    ("C15setup", "C15 setup once per s-batch", "t_slot[j] + setup * used[j] + sum(contrib[j])",
     "t_slot[j] + sum(contrib[j])"),
    ("C15cap", "C15 s-batch capacity in units",
     "            model.add(sum(ci.units[o] * y for o, y in member[j]) <= limit * used[j])  # units <= c_s",
     "            pass"),
    # the capacity alone (the rows above also drop the link "no member in an unused slot")
    ("C10cap-only", "C10 p-batch capacity, link kept", "sum(members[j]) <= capacity * used[j]",
     "sum(members[j]) <= 1000 * used[j]"),
    ("C15cap-only", "C15 s-batch capacity, link kept", "<= limit * used[j])  # units <= c_s",
     "<= 10**6 * used[j])  # units <= c_s"),
]
# the frozen horizon (math/05 C7^h) lives in control/stability.py, outside the CP-SAT model: (id, rule, old, new, file)
STABILITY = Path("simulation") / "control" / "stability.py"
MUTANTS += [
    ("H-pbatch", "C7^h p-batch steps stay open", " or ci.batch_capacity[o] > 1\n", "\n", STABILITY),
    ("H-preds", "C7^h every predecessor started or fixed",
     "                    or not all(ci.op_keys[q] in started or ci.op_keys[q] in keep for q in ci.predecessors[o])\n",
     "", STABILITY),
    ("H-sbatch", "C7^h an s-batch only with all its members",
     "        partial = {k for k in keep if (b := by_key[k].batch) is not None and not members[b] <= keep | started}",
     "        partial = set()", STABILITY),
    ("H-prefix", "C7^h per machine only a prefix",
     "            partial |= set(ops[first_free:]) & keep", "            pass", STABILITY),
    ("H-fits", "C7^h only what fits the started part", "                    or not fits(o, a)):",
     "                    ):", STABILITY),
    ("H-until", "C7^h only what starts before the horizon end", " or a.start >= until", "", STABILITY),
    ("H-breaks", "C7^h planned breaks before the horizon end kept",
     "    breaks = tuple(b for b in snapshot.planned_breaks if b.start < until and b not in snapshot.breaks)",
     "    breaks = ()", Path("simulation") / "sim" / "snapshot.py"),
]


def run(mutant, scratch: Path, tests: list[str]) -> list:
    mid, what, old, new, *where = mutant
    dst = scratch / re.sub(r"\W", "_", mid)
    shutil.rmtree(dst, ignore_errors=True)
    shutil.copytree(ROOT / "src", dst / "src")
    path = dst / "src" / (where[0] if where else CPSAT)
    text = path.read_text(encoding="utf-8")
    assert text.count(old) == 1, (mid, text.count(old))
    path.write_text(text.replace(old, new), encoding="utf-8")
    env = os.environ | {"PYTHONPATH": str(dst / "src")}
    t0 = time.perf_counter()
    try:
        p = subprocess.run([sys.executable, "-m", "pytest", "-x", "-q", "--no-header", "-p", "no:cacheprovider",
                            *tests], cwd=ROOT, env=env, capture_output=True, text=True, timeout=1800)
        out = p.stdout
        failed = next((line.split()[1] for line in out.splitlines() if line.startswith("FAILED")), "")
        killed = p.returncode != 0
        summary = out.strip().splitlines()[-1] if out.strip() else p.stderr[-200:]
    except subprocess.TimeoutExpired:
        killed, failed, summary = True, "", "timeout (1800 s)"
    return [mid, what, killed, failed, summary, round(time.perf_counter() - t0)]


def main() -> None:
    scratch, scope, *ids = sys.argv[1:]
    tests = CORE if scope == "core" else sorted(
        str(p.relative_to(ROOT)).replace("\\", "/") for p in (ROOT / "tests").glob("test_*.py")
        if "cpsat" in p.read_text(encoding="utf-8"))
    chosen = [m for m in MUTANTS if not ids or m[0] in ids]
    new = not OUT.exists()
    with ThreadPoolExecutor(3) as pool:
        for row in pool.map(lambda m: run(m, Path(scratch), tests), chosen):
            with OUT.open("a", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                if new:
                    w.writerow(["mutant", "constraint", "killed", "first_failing_test", "summary", "seconds"])
                    new = False
                w.writerow([*row[:4], f"{scope}: {row[4]}", row[5]])
            print(*row[:4], flush=True)


if __name__ == "__main__":
    main()
