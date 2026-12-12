"""The showcase of `mes_bridge/DEMO.md`, checked end to end over the MES's HTTP API. Never the dev database.

Runs in the MES backend's environment, from `backend/`:

    uv run python <this file> [--keep]

It creates the demo database `mes_demo_scenario` (`demo_db.py setup`), starts this branch's MES on 127.0.0.1:8091 and
the bridge on 127.0.0.1:8766 (`demo_config.json`: EDD automatically, both variants), then walks the showcase as a user would,
each step through the HTTP API, and checks what the plan shows afterwards:

 1. first plan: both variants served (ONLINE), every open step from the scheduler, one break per worker and day,
    no worker's attended step over their break
 2. an assignment: BOUND follows it within seconds (a pin), FREE keeps its own choice
 3. clearing it: BOUND re-solves
 4. a new break window (planning settings): re-solved, every break inside the new window
 5. a worker starts the first planned step: it shows as started (MES fact), the plan stays consistent
 6. they finish it
 7. the print is started and handed off with a run of 2000 min, far longer than planned: its successors move;
    in both variants every attended step stays inside the day plus overtime (`repair_overtime` may use it)
 8. a printer goes DOWN: nothing is planned on it any more
10. (before 9) a proposal (task 7.3): the planned nesting flow, *Plan selected* for the urgent pipeline order, solved
    in the background with the thorough profile, applied: the order is planned and the bridge continues from it
11. (before 9) that order is nested (task 7.4): the bridge maps the plan onto its real print (no replan), the MES
    lists it under *Plan update pending*
 9. the bridge stops: after the staleness setting (1 min here) the plan falls back to the fill (OFFLINE)

Prints PASS / FAIL per step; exit code 0 when all pass. `--keep` leaves the MES, the bridge and the database
running for a look in the browser (stop with Ctrl+C, then `demo_db.py drop mes_demo_scenario`).
"""

import json
import os
import shutil
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from datetime import UTC, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from sqlalchemy import select

HERE = Path(__file__).resolve().parent
BRIDGE = HERE.parent.parent  # mes_bridge/
DB = "mes_demo_scenario"
os.environ["POSTGRESQL_DB_NAME"] = DB  # before the app's settings load: every lookup below reads the demo database

from app.core.db import SessionLocal  # noqa: E402
from app.models.config.hardware import AmSystem, EEquipmentStatus  # noqa: E402
from app.models.orders.order import ProductionOrder  # noqa: E402
from app.schemas.lookup import OrderPlanningStatusEnum  # noqa: E402
from app.services.order import planning_status_id  # noqa: E402
from scripts.seed_intern_order import Fixtures  # noqa: E402

API = "http://127.0.0.1:8091/api/v1"
TZ = ZoneInfo("Europe/Berlin")
RESULTS: list[tuple[str, bool, str]] = []
STARTED = {"RUNNING", "UNATTENDED"}  # a step with a task (PlanStepStatusEnum)


# ---------------------------------------------------------------- HTTP


class Mes:
    def __init__(self):
        self.token = None

    def call(self, method, path, body=None):
        h = {"Content-Type": "application/json"}
        if self.token:
            h["Authorization"] = f"Bearer {self.token}"
        data = json.dumps(body, default=str).encode() if body is not None else None
        req = urllib.request.Request(API + path, data, h, method=method)
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read() or b"null")
        except urllib.error.HTTPError as e:
            raise RuntimeError(f"{method} {path}: {e.code} {e.read()[:500]!r}") from None

    def login(self, user="admin", password="admin"):
        self.token = self.call("POST", "/auth/login", {"username": user, "password": password})["access_token"]

    def plan(self, variant="BOUND"):
        now = datetime.now(UTC)
        frm, to = (now - timedelta(days=1)).isoformat(), (now + timedelta(days=14)).isoformat()
        q = urllib.parse.urlencode({"from": frm, "to": to, "variant": variant})
        return self.call("GET", f"/planning/plan?{q}")


def wait_for(cond, timeout, what):
    t0 = time.time()
    while time.time() - t0 < timeout:
        out = cond()
        if out:
            return out, time.time() - t0
        time.sleep(1)
    raise TimeoutError(f"{what} not within {timeout} s")


def wait_solved(mes, variant, before, timeout=60):
    p, waited = wait_for(
        lambda: (p := mes.plan(variant))["scheduler_solved_at"] not in (None, before) and p, timeout, f"{variant} solve"
    )
    return p, waited


def wait_woke(state, since, timeout=60):
    """The bridge ran a step (its BOUND anchor was rewritten): it saw the event, whether or not the plan changed."""
    anchor = state / "BOUND" / "anchor.json"
    _, waited = wait_for(lambda: anchor.exists() and anchor.stat().st_mtime > since, timeout, "a bridge step")
    return waited


def mtime(state):
    anchor = state / "BOUND" / "anchor.json"
    return anchor.stat().st_mtime if anchor.exists() else 0


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok), detail))
    print(("PASS " if ok else "FAIL ") + name + (f": {detail}" if detail else ""), flush=True)


# ---------------------------------------------------------------- plan checks


def ts(s):
    return datetime.fromisoformat(s)


def break_clashes(plan):
    """Attended steps of a worker that overlap one of their breaks."""
    out = []
    for b in plan["breaks"]:
        b0, b1 = ts(b["start"]), ts(b["end"])
        for s in plan["steps"]:
            if s["worker_id"] != b["worker_id"]:
                continue
            s0, s1 = ts(s["start"]), ts(s.get("attended_end") or s["end"])
            if s0 < b1 and b0 < s1:
                out.append((s["key"], b["start"]))
    return out


def working_hours(env):
    """The bridge's day from the problem it plans (instance.py `_calendar`): day start, shift end (daily minutes plus
    the break), the end of overtime, the workdays (ISO), all from the scheduler's view."""
    sched = Mes()
    sched.login(os.environ.get("SCHEDULER_USERNAME", "scheduler"), env["MES_SCHEDULER_PASSWORD"])
    inst = sched.call("GET", "/planning/problem")["instance"]
    c = inst["calendar"]
    daily = Counter(w["daily_minutes"] for w in inst["workers"]).most_common(1)[0][0]
    days = Counter(tuple(sorted(w["workdays"])) for w in inst["workers"]).most_common(1)[0][0]
    h, m, _ = map(int, c["day_start"].split(":"))
    start = h * 60 + m
    end = start + daily + c["break_minutes"]
    return start, end, end + c.get("max_overtime_minutes", 0), set(days)


def outside_hours(plan, hours):
    """Attended steps outside their worker's day plus overtime, and how many reach into overtime."""
    start, end, over, days = hours
    bad, in_over = [], 0
    for s in plan["steps"]:
        if not s["worker_id"]:
            continue
        s0, s1 = ts(s["start"]).astimezone(TZ), ts(s.get("attended_end") or s["end"]).astimezone(TZ)
        if s["status"] in STARTED:  # a fact, not planned
            continue
        a = s0.hour * 60 + s0.minute
        b = a + int((s1 - s0).total_seconds() // 60)
        if s0.isoweekday() not in days or a < start or b > over:
            bad.append((s["key"], f"{s0:%a %H:%M}-{s1:%H:%M}"))
        elif b > end:
            in_over += 1
    return bad, in_over


def breaks_in(plan, earliest, latest):
    bad = []
    for b in plan["breaks"]:
        local = ts(b["start"]).astimezone(TZ).time()
        if not earliest <= local <= latest:
            bad.append(b["start"])
    return bad


def step(plan, key):
    return next((s for s in plan["steps"] if s["key"] == key), None)


# ---------------------------------------------------------------- processes


def start_servers(env):
    mes_log = open(HERE / "scenario_mes.log", "w")  # noqa: SIM115
    mes = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8091"],
        env=env, stdout=mes_log, stderr=subprocess.STDOUT,
    )  # fmt: skip
    m = Mes()
    wait_for(lambda: _up(m), 60, "the MES")
    return mes


def start_bridge(env, state):
    log = open(HERE / "scenario_bridge.log", "w")  # noqa: SIM115
    shutil.rmtree(state, ignore_errors=True)  # a fresh start: an old anchor would be resumed
    # the bridge's own interpreter, not `uv run`: on Windows terminating `uv` leaves its child running
    python = BRIDGE / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    return subprocess.Popen(
        [str(python), "-m", "mes_bridge.runner", "--url",
         "http://127.0.0.1:8091", "--port", "8766", "--state-dir", str(state), "--config",
         str(HERE / "demo_config.json")],
        env=env, stdout=log, stderr=subprocess.STDOUT,
    )  # fmt: skip


def _up(m):
    try:
        m.call("GET", "/openapi.json")
        return True
    except Exception:
        return False


def secrets_env():
    from demo_db import secrets_of  # noqa: PLC0415

    env = dict(os.environ)
    for line in secrets_of(DB).read_text(encoding="utf-8").splitlines():
        k, v = line.removeprefix("$env:").split(" = ", 1)
        env[k] = v.strip('"')
    return env


# ---------------------------------------------------------------- the scenario


def scenario(mes, env, bridge_state):
    # 1 first plan
    b, waited = wait_for(lambda: (p := mes.plan("BOUND"))["scheduler"] == "ONLINE" and p, 120, "first BOUND plan")
    f, _ = wait_for(lambda: (p := mes.plan("FREE"))["scheduler"] == "ONLINE" and p, 120, "first FREE plan")
    open_steps = [s for s in b["steps"] if s["status"] not in STARTED]
    check("1 first plan: both variants ONLINE", b["scheduler"] == f["scheduler"] == "ONLINE", f"after {waited:.0f} s")
    srcs = {s["source"] for s in open_steps}
    # orders not arrived yet (the two ready for planning, classic flow) are the MES fill's by design
    arrived = {o for s in open_steps if s["source"] == "SCHEDULER" for o in s["order_ids"]}
    mine = [s for s in open_steps if set(s["order_ids"]) & arrived]
    srcs = {s["source"] for s in mine}
    fill = sorted({(s["task_type"], len(s["order_ids"])) for s in mine if s["source"] != "SCHEDULER"})
    check("1 every open step of an arrived order from the scheduler", srcs == {"SCHEDULER"},
          f"{len(mine)} steps of {len(arrived)} orders, sources {srcs}, not the scheduler's: {fill[:8]}")  # fmt: skip
    workers = {s["worker_id"] for s in b["steps"] if s["worker_id"]}
    days = {ts(x["start"]).astimezone(TZ).date() for x in b["breaks"]}
    per = {(x["worker_id"], ts(x["start"]).astimezone(TZ).date()) for x in b["breaks"]}
    check("1 breaks: at most one per worker and day", len(per) == len(b["breaks"]) and b["breaks"],
          f"{len(b['breaks'])} breaks, {len(workers)} planned workers, {len(days)} days")  # fmt: skip
    check("1 no attended step over its worker's break", not break_clashes(b), str(break_clashes(b)[:3]))
    check("1 FREE: no attended step over a break", not break_clashes(f), str(break_clashes(f)[:3]))

    # 2 an assignment pins BOUND, FREE stays
    s0 = next(s for s in b["steps"] if s["task_type"] == "DATA_PREP_SEC_MILL" and len(s["order_ids"]) == 1)
    order = s0["order_ids"][0]
    target = sorted(workers - {s0["worker_id"]})[0]
    free_before = step(f, s0["key"])["worker_id"]
    mes.call("PUT", f"/order/orders/{order}/assignments",
             {"items": [{"task_type": "DATA_PREP_SEC_MILL", "worker_id": target}]})  # fmt: skip
    b2, waited = wait_solved(mes, "BOUND", b["scheduler_solved_at"], 30)
    check("2 assignment: BOUND re-solved within 30 s", True, f"{waited:.0f} s")
    check("2 BOUND follows the pin", step(b2, s0["key"])["worker_id"] == target)
    f2 = mes.plan("FREE")
    check("2 FREE ignores the pin", step(f2, s0["key"])["worker_id"] == free_before,
          "free plan keeps its own worker, so Team plan can suggest it")  # fmt: skip

    # 3 clearing it
    mes.call("PUT", f"/order/orders/{order}/assignments", {"items": []})
    b3, waited = wait_solved(mes, "BOUND", b2["scheduler_solved_at"], 30)
    check("3 cleared assignment: BOUND re-solved", True, f"{waited:.0f} s")

    # 4 break window
    settings = mes.call("GET", "/planning/settings")
    mes.call("PUT", "/planning/settings", {"day_start": settings["day_start"], "break_earliest": "12:30:00",
                                           "break_latest": "13:30:00", "break_minutes": 45})  # fmt: skip
    b4, waited = wait_solved(mes, "BOUND", b3["scheduler_solved_at"], 60)
    from datetime import time as t  # noqa: PLC0415

    bad = breaks_in(b4, t(12, 30), t(13, 30))
    check(
        "4 break window 12:30-13:30 / 45 min (12:00 outside): re-solved, breaks inside",
        not bad,
        f"{waited:.0f} s, outside {bad[:3]}",
    )
    lens = {(ts(x["end"]) - ts(x["start"])).seconds // 60 for x in b4["breaks"]}
    check("4 breaks last 45 min", lens == {45}, str(lens))
    check("4 no attended step over a break", not break_clashes(b4), str(break_clashes(b4)[:3]))

    # 5 a worker starts the first planned step (as the worker it is planned for)
    first = min((s for s in b4["steps"] if s["task_type"] == "DATA_PREP_SEC_MILL"), key=lambda s: s["start"])
    oid = first["order_ids"][0]
    rw = mes.call("GET", f"/process/ready-work?order_id={oid}")
    pt = next(p for p in rw["proposable"] if p["task_type"] == "DATA_PREP_SEC_MILL")
    task = mes.call("POST", "/process/tasks", {k: pt[k] for k in
                    ("task_type", "subject_type", "subject_id", "order_part_ids", "resulting_status")})  # fmt: skip
    since = mtime(bridge_state)
    mes.call("POST", f"/process/tasks/{task['id']}/start", {"worker_id": first["worker_id"]})
    waited = wait_woke(bridge_state, since)
    time.sleep(3)  # a publication, if any, follows the step
    b5 = mes.plan("BOUND")
    st = step(b5, first["key"])
    check("5 started step woke the bridge", True, f"{waited:.0f} s (started early: the repair moves nothing)")
    started_now = st is not None and abs(ts(st["start"]) - datetime.now(UTC)) < timedelta(minutes=5)
    check("5 started step shows as the MES fact (RUNNING, started now)",
          st is not None and st["status"] == "RUNNING" and st["task_id"] == task["id"] and started_now,
          f"status {st and st['status']}, start {st and st['start']}")  # fmt: skip
    check("5 no attended step over a break", not break_clashes(b5), str(break_clashes(b5)[:3]))

    # 6 they finish it
    parts = pt["order_part_ids"]
    since = mtime(bridge_state)
    mes.call("POST", f"/process/tasks/{task['id']}/complete",
             {"results": [{"order_part_id": p, "outcome": "OK"} for p in parts], "mill_job": {}})  # fmt: skip
    waited = wait_woke(bridge_state, since)
    time.sleep(3)
    b6 = mes.plan("BOUND")
    check("6 finished step left the plan", step(b6, first["key"]) is None, f"{waited:.0f} s")

    # 7 the print overruns
    rw = mes.call("GET", f"/process/ready-work?order_id={oid}")
    am = next(p for p in rw["proposable"] if p["task_type"] == "AM_PREP")
    am_key = next(s["key"] for s in b6["steps"] if s["task_type"] == "AM_PREP" and oid in s["order_ids"])
    succ_before = max(ts(s["end"]) for s in b6["steps"] if oid in s["order_ids"])
    planned_am = step(b6, am_key)
    with SessionLocal() as db:
        plate = Fixtures(db).build_plate.component_id
        db.commit()
    body = {k: am[k] for k in ("task_type", "subject_type", "subject_id", "order_part_ids", "resulting_status")}
    body["job_id"] = am["subject_id"] if am["subject_type"] == "JOB" else None
    if planned_am and planned_am.get("equipment_id"):
        body["equipment_id"] = planned_am["equipment_id"]
    task = mes.call("POST", "/process/tasks", body)
    mes.call(
        "POST", f"/process/tasks/{task['id']}/start", {"worker_id": planned_am["worker_id"] if planned_am else None}
    )
    before = mes.plan("BOUND")["scheduler_solved_at"]
    # one day longer than planned: started now, it ends a day after its planned end
    run = int((ts(planned_am["end"]) - datetime.now(UTC)).total_seconds() // 60) + 1440
    mes.call("POST", f"/process/tasks/{task['id']}/handoff", {
        "results": [{"order_part_id": p, "outcome": "OK"} for p in am["order_part_ids"]],
        "part_plate_assignments": {p: str(plate) for p in am["order_part_ids"]},
        "est_unattended_minutes": run})  # fmt: skip
    b7, waited = wait_solved(mes, "BOUND", before, 60)
    printed = step(b7, am_key)
    print_end = ts(printed["end"]) if printed else datetime.now(UTC) + timedelta(minutes=run)
    after = [s for s in b7["steps"] if oid in s["order_ids"] and s["key"] != am_key
             and s["process_area"] == planned_am["process_area"] and s["status"] not in STARTED]  # fmt: skip
    early = [s["key"] for s in after if ts(s["start"]) < print_end - timedelta(minutes=1)]
    succ_after = max(ts(s["end"]) for s in b7["steps"] if oid in s["order_ids"])
    check("7 overrun print (+1 day): republished, the print ends at the entered run", printed is not None
          and abs(print_end - (datetime.now(UTC) + timedelta(minutes=run))) < timedelta(minutes=5),
          f"{waited:.0f} s, print end {print_end.astimezone(TZ):%a %H:%M}")  # fmt: skip
    check("7 its successors start after the print", not early and after,
          f"{len(after)} successors, order finish {succ_before.astimezone(TZ):%a %H:%M} -> "
          f"{succ_after.astimezone(TZ):%a %H:%M}, too early {early[:3]}")  # fmt: skip
    check("7 no attended step over a break", not break_clashes(b7), str(break_clashes(b7)[:3]))
    # the repair may move a step into overtime (`repair_overtime`), never past it nor out of the day
    hours = working_hours(env)
    for v, plan in (("BOUND", b7), ("FREE", mes.plan("FREE"))):
        bad, in_over = outside_hours(plan, hours)
        check(f"7 {v}: every attended step inside the day plus overtime", not bad,
              f"{in_over} step(s) in overtime, outside: {bad[:3]}")  # fmt: skip

    # 8 a printer down
    with SessionLocal() as db:
        down = db.scalar(select(EEquipmentStatus.id).where(EEquipmentStatus.status == "DOWN"))
        printers = [str(x.id) for x in db.scalars(select(AmSystem))]
    # a job with a started step is bound to its printer (the running print, its plate's powder removal): it stays
    started_jobs = {s["job_id"] for s in b7["steps"] if s["status"] in STARTED and s["job_id"]}
    movable = lambda p: [s for s in p["steps"] if s["job_id"] not in started_jobs and s["status"] not in STARTED]  # noqa: E731
    used = [s["equipment_id"] for s in movable(b7) if s["task_type"] == "AM_PREP" and s["equipment_id"] in printers]
    victim = used[0] if used else printers[-1]
    mes.call("POST", f"/config/equipment/{victim}/status", {"status_id": down, "reason": "demo"})
    b8, waited = wait_solved(mes, "BOUND", b7["scheduler_solved_at"], 60)
    left = [s["key"] for s in movable(b8) if s["equipment_id"] == victim]
    kept = [s["key"] for s in b8["steps"] if s["equipment_id"] == victim and s["job_id"] in started_jobs]
    if left:  # for a look offline: the problem the bridge planned from
        sched = Mes()
        sched.login(os.environ.get("SCHEDULER_USERNAME", "scheduler"), env["MES_SCHEDULER_PASSWORD"])
        (HERE / "scenario_problem.json").write_text(json.dumps(sched.call("GET", "/planning/problem")), "utf-8")
        print("victim", victim, "left", left)
    check("8 printer DOWN: no print that has not started is planned on it", used and not left,
          f"{waited:.0f} s, {len(used)} print(s) moved off; still on it: {left[:3]}; started job kept: {len(kept)}")  # fmt: skip

    b8 = proposal(mes, bridge_state, b8, env)

    # 9 bridge offline
    settings = mes.call("GET", "/planning/settings")
    mes.call("PUT", "/planning/settings", {"day_start": settings["day_start"], "scheduler_stale_minutes": 1})
    return b8


def proposal(mes, bridge_state, b8, env):
    """10 (task 7.3): the planned nesting flow; *Plan selected* for the urgent pipeline order: the thorough solve runs
    in the background, the automatic plan stays without it; applied, the order is planned and the bridge continues
    from the proposal's plan."""
    settings = mes.call("GET", "/planning/settings")
    mes.call("PUT", "/planning/settings", {"day_start": settings["day_start"], "nesting_flow": "PLANNED"})
    with SessionLocal() as db:
        ready = planning_status_id(db, OrderPlanningStatusEnum.READY_FOR_PLANNING)
        urgent = db.scalars(
            select(ProductionOrder).where(
                ProductionOrder.planning_status_id == ready, ProductionOrder.priority == "HIGH"
            )
        ).one()
        oid = str(urgent.id)
    t0 = time.time()
    pid = mes.call("POST", "/planning/proposals", {"order_ids": [oid]})["id"]
    p, waited = wait_for(
        lambda: (p := mes.call("GET", f"/planning/proposals/{pid}"))["status"] in ("READY", "FAILED") and p,
        600,
        "the proposal",
    )
    keys = {s["key"] for s in (p["schedule"] or {}).get("steps", [])}
    mine = {k for k in keys if k.startswith(f"order:{oid}:")}
    check("10 proposal solved in the background", p["status"] == "READY", f"{waited:.0f} s, {p['message'] or ''}")
    check("10 the proposal plans the selected order", f"order:{oid}:DATA_PREP_SECONDARY" in mine, f"{len(mine)} steps")
    current = mes.plan("BOUND")
    served = [s for s in current["steps"] if oid in s["order_ids"] and s["source"] == "SCHEDULER"]
    check("10 not applied yet: the served plan does not have it", not served, f"{len(served)} steps")
    since = time.time()
    mes.call("POST", f"/planning/proposals/{pid}/apply", {})
    with SessionLocal() as db:
        order = db.get(ProductionOrder, urgent.id)
        planned = order.planning_status.planning_status == "PLANNED" and order.estimated_done_date is not None
        done = order.estimated_done_date
    check("10 applied: the order is planned with the proposal's done date", planned, str(done))
    log = HERE / "scenario_bridge.log"
    _, waited = wait_for(
        lambda: "applied, continuing from its plan" in log.read_text(errors="replace"), 60, "take-over"
    )
    wait_woke(bridge_state, since)
    b10 = mes.plan("BOUND")
    steps = {s["key"]: s for s in b10["steps"] if oid in s["order_ids"]}
    sources = {s["source"] for s in steps.values()}
    check("10 the bridge took the proposal over, the order is the scheduler's", sources == {"SCHEDULER"},
          f"{waited:.0f} s, {len(steps)} steps, sources {sources}")  # fmt: skip
    finish = max((ts(s["end"]) for s in p["schedule"]["steps"] if s["key"] in mine), default=None)
    now_finish = max((ts(s["end"]) for s in steps.values()), default=None)
    late = (now_finish - finish).total_seconds() / 60 if finish and now_finish else None
    # the take-over repairs only: a step whose planned start passed meanwhile moves to now, nothing is replanned
    check("10 its finish is the proposal's (later by at most the minutes the solve took)", late is not None and
          0 <= late <= (time.time() - t0) / 60 + 1, f"{late} min later")  # fmt: skip
    decisions = (bridge_state / "BOUND" / "decisions.jsonl").read_text(encoding="utf-8").splitlines()
    after = [json.loads(x) for x in decisions if ts(json.loads(x)["at"]).timestamp() >= since]
    replans = [d["triggers"] for d in after if d["type"] == "REPLAN"]
    check("10 no complete rescheduling replaced it", not replans, str(replans))
    nesting(mes, bridge_state, urgent.id, env)
    return b10


def nesting(mes, bridge_state, order_id, env):
    """11 (task 7.4): the order the proposal planned is nested (DATA_PREP_SECONDARY forms its real print): the bridge
    maps the plan onto it, nothing is replanned, and the MES shows the plan update as pending."""
    from mes_driver import nest  # noqa: PLC0415

    since = time.time()
    with SessionLocal() as db:
        nest(db, Fixtures(db), [order_id], "U001")
    # this process does not post the MES's events (no SCHEDULER_URL here): wake the bridge as the MES would
    req = urllib.request.Request(
        "http://127.0.0.1:8766/events", json.dumps({"type": "ARRIVAL", "ids": [], "at": None}).encode(),
        {"Authorization": f"Bearer {env['MES_EVENTS_TOKEN']}", "Content-Type": "application/json"}, method="POST",
    )  # fmt: skip
    urllib.request.urlopen(req, timeout=10).close()

    def decided():  # a step that was already running when the nesting committed rewrites the anchor too: wait for
        lines = (bridge_state / "BOUND" / "decisions.jsonl").read_text(encoding="utf-8").splitlines()  # a decision
        out = [json.loads(x) for x in lines if ts(json.loads(x)["at"]).timestamp() >= since]
        return [d for d in out if d["type"] in ("MAP", "REPLAN")] and out

    after, waited = wait_for(decided, 90, "the bridge's decision on the nesting")
    types = [d["type"] for d in after]
    time.sleep(2)  # the publication follows the decision
    check("11 nested: the bridge mapped the plan, no complete rescheduling", "MAP" in types and "REPLAN" not in types,
          f"{waited:.0f} s, {types}")  # fmt: skip
    b11 = mes.plan("BOUND")
    mine = [s for s in b11["steps"] if str(order_id) in s["order_ids"]]
    real = [s for s in mine if s["key"].startswith("job:") and s["task_type"] == "AM_PREP"]
    check("11 its print step is the real print's, from the scheduler",
          real and {s["source"] for s in mine} == {"SCHEDULER"}, f"{len(mine)} steps, print {[s['key'] for s in real]}")  # fmt: skip
    pending = mes.call("GET", "/planning/update-pending")
    check("11 the MES shows the plan update as pending",
          [o["order_id"] for o in pending["orders"]] == [str(order_id)], str(pending))  # fmt: skip


def _free(port):
    with socket.socket() as s:
        return s.connect_ex(("127.0.0.1", port)) != 0


def main():
    keep = "--keep" in sys.argv
    busy = [p for p in (8091, 8766) if not _free(p)]
    if busy:
        sys.exit(f"port(s) {busy} in use: stop the old MES / bridge first")
    sys.path.insert(0, str(HERE))
    from demo_db import drop, setup  # noqa: PLC0415

    setup(DB)
    env = secrets_env()
    # the demo has one printer; step 8 (a printer goes down) needs a second one to move the prints to
    subprocess.run([sys.executable, str(HERE / "mes_driver.py"), "second-printer"],
                   env={**env, "POSTGRESQL_DB_NAME": DB, "PYTHONPATH": os.getcwd()}, check=True)  # fmt: skip
    env["POSTGRESQL_DB_NAME"] = DB
    state = HERE / "scenario_state"
    mes_proc = start_servers(env)
    bridge = start_bridge(env, state)
    mes = Mes()
    mes.login()
    try:
        scenario(mes, env, state)
        bridge.terminate()
        bridge.wait(30)
        p, waited = wait_for(lambda: (p := mes.plan("BOUND"))["scheduler"] == "OFFLINE" and p, 150, "OFFLINE")
        check("9 bridge stopped: plan OFFLINE after the staleness setting", True,
              f"{waited:.0f} s, last schedule {p['scheduler_solved_at']}")  # fmt: skip
        srcs = {s["source"] for s in p["steps"]}
        check("9 OFFLINE: the MES fill serves every step", "SCHEDULER" not in srcs, str(srcs))
    except Exception as e:  # noqa: BLE001
        check("scenario aborted", False, f"{type(e).__name__}: {e}")
    finally:
        if keep:
            print("kept running: MES 8091, database", DB, "(bridge stopped in step 9; restart it from DEMO.md)")
            mes_proc.wait()
        bridge.terminate()
        mes_proc.terminate()
        mes_proc.wait(30)
        drop(DB)
    failed = [r for r in RESULTS if not r[1]]
    print(f"\n{len(RESULTS) - len(failed)} / {len(RESULTS)} checks passed")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
