"""External scope closure: drain the current campaign without admitting another.

No frozen source or scientific attempt is edited. The outer dispatcher alone is
suspended after a replacement resource watcher has acquired the running child.
"""

import argparse
import datetime as dt
import hashlib
import json
import sys
import time
from pathlib import Path

import psutil


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".pending")
    temp.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for attempt in range(9):
        try:
            temp.replace(path)
            return
        except PermissionError:
            if attempt == 8:
                raise
            time.sleep(min(.025 * 2**attempt, .5))


def utc():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def same_process(process, created):
    try:
        return process.is_running() and abs(process.create_time() - created) < .1
    except psutil.NoSuchProcess:
        return False


def select_campaign(state, children):
    active = [(key, value) for key, value in state["rows"].items()
              if value["status"] in ("PILOT_RUNNING", "MAIN_RUNNING")]
    if len(active) != 1:
        raise ValueError("exactly one running campaign required for handoff")
    ident, row = active[0]
    stage = "pilot" if row["status"] == "PILOT_RUNNING" else "main"
    output = Path(row[stage]).resolve()
    roots = []
    ids = {p.pid for p in children}
    for child in children:
        args = child.cmdline()
        if stage == "main":
            command = "run"
        else:
            command = "pilot"
        if (command in args and "--output" in args
                and Path(args[args.index("--output") + 1]).resolve() == output
                and child.ppid() not in ids):
            roots.append(child)
    if len(roots) != 1:
        raise ValueError("campaign child identity is ambiguous")
    return ident, stage, output, roots[0]


def close(program):
    program = Path(program).resolve()
    directory = program / "scope-closure"
    directory.mkdir(exist_ok=False)
    owner = read(program / "coordinator.lock")
    dispatcher = psutil.Process(owner["pid"])
    if not same_process(dispatcher, owner["created"]):
        raise ValueError("dispatcher PID/create time mismatch")
    state = read(program / "registry.json")
    ident, stage, output, child = select_campaign(state, dispatcher.children(recursive=True))
    child_created = child.create_time()
    scope = {"edition": "TU-results-cut-20261114-v001", "cutoff_utc": utc(),
             "primary_ids": [k for k, v in state["rows"].items() if v["status"] == "MAIN_COMPLETE"],
             "supplementary_id": ident, "supplementary_stage": stage,
             "decision": "Finish the active campaign; no further admissions; report eleven closed mains",
             "definition_sha256": hashlib.sha256((program / "program.json").read_bytes()).hexdigest()}
    if len(scope["primary_ids"]) != 11:
        raise ValueError("the authorized report scope must contain eleven closed mains")
    write(directory / "report-scope.json", scope)
    write(directory / "registry-before.json", state)
    observation = {"started_utc": utc(), "dispatcher": owner,
                   "child": {"pid": child.pid, "created": child_created},
                   "campaign": ident, "stage": stage, "state": "WATCHER_READY",
                   "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                   "samples": 0, "rss_peak_observed_bytes": 0, "termination_reason": None,
                   "cpu_method": "observed process-tree CPU increments after handoff; earlier segment unavailable"}
    write(directory / "handoff.json", observation)
    # Establish child access before changing process state.
    child.memory_info()
    if not same_process(dispatcher, owner["created"]) or not same_process(child, child_created):
        raise ValueError("process identity changed before suspension")
    cpu_baseline, cpu_latest = {}, {}
    for member in [child, *child.children(recursive=True)]:
        try:
            t = member.cpu_times(); key = (member.pid, member.create_time())
            cpu_baseline[key] = t.user + t.system
        except psutil.NoSuchProcess:
            pass
    last_save = 0
    dispatcher.suspend()
    suspended = True
    try:
        write(directory / "dispatcher-suspended.json", {"utc": utc(), **owner})
        while same_process(child, child_created):
            try:
                members = [child, *child.children(recursive=True)]
            except psutil.NoSuchProcess:
                break
            rss = dispatcher.memory_info().rss + psutil.Process().memory_info().rss
            for member in members:
                try:
                    rss += member.memory_info().rss
                    c = member.cpu_times(); key = (member.pid, member.create_time())
                    cpu_latest[key] = max(cpu_latest.get(key, 0), c.user + c.system)
                except psutil.NoSuchProcess:
                    pass
            observation["samples"] += 1
            observation["rss_peak_observed_bytes"] = max(observation["rss_peak_observed_bytes"], rss)
            if rss > 16 * 1024**3 or time.time() - child_created >= 86400:
                observation["termination_reason"] = "memory_limit" if rss > 16*1024**3 else "timeout"
                for member in reversed(members):
                    try:
                        member.kill()
                    except psutil.NoSuchProcess:
                        pass
                child.wait(timeout=30)
                break
            if time.monotonic() - last_save >= 10:
                observation["state"] = "DRAINING_CURRENT_CAMPAIGN"
                observation["updated_utc"] = utc()
                write(directory / "handoff.json", observation)
                last_save = time.monotonic()
            time.sleep(.025)
        # No new launches are possible while the dispatcher remains suspended.
        deadline = time.monotonic() + 30
        leftovers = dispatcher.children(recursive=True)
        while leftovers and time.monotonic() < deadline:
            time.sleep(.05)
            leftovers = dispatcher.children(recursive=True)
        if leftovers:
            raise ValueError("campaign descendants still alive; dispatcher retained")
        dispatcher.kill()
        dispatcher.wait(timeout=30)
        suspended = False
        observation.update(state="DISPATCHER_RETIRED", ended_utc=utc(),
            cpu_increment_observed_s=sum(max(0, v-cpu_baseline.get(k, 0)) for k, v in cpu_latest.items()))
        write(directory / "handoff.json", observation)
    except BaseException as error:
        observation.update(state="HANDOFF_ERROR", error=f"{type(error).__name__}: {error}", updated_utc=utc())
        write(directory / "handoff.json", observation)
        if suspended and same_process(dispatcher, owner["created"]) and same_process(child, child_created):
            dispatcher.resume()
        raise

    # The scientific runner has closed. Export only; never start another campaign.
    snapshot = output / "source_snapshot"
    commands = [("audit", ["audit", "--run", str(output)])]
    if not (output / "replay/replay.json").exists():
        commands.append(("replay", ["replay", "--run", str(output), "--output", str(output / "replay-scope-subset")]))
    commands.append(("analyze", ["analyze", "--run", str(output)]))
    from trinity.platform.supervisor import supervised
    for command, args in commands:
        limit = min(8640, 86400 - (time.time() - child_created))
        if limit <= 0:
            raise ValueError("supplementary closure budget exhausted; no new experiments admitted")
        logs = directory / command
        logs.mkdir()
        result = supervised([sys.executable, "-m", "trinity.platform", *args], logs,
                            cwd=snapshot, timeout_s=limit,
                            memory_bytes=16*1024**3-psutil.Process().memory_info().rss)
        if result["exit_code"]:
            raise ValueError(f"supplementary campaign {command} failed; evidence retained")
    state = read(program / "registry.json")
    for key, row in state["rows"].items():
        if key not in scope["primary_ids"]:
            row.update(status="BLOCKED", block_category="scope_decision",
                       reason="NOT_EXECUTED_SCOPE_DECISION: ampliación cerrada por decisión del usuario")
            row.setdefault("history", []).append({"utc": utc(), "status": "BLOCKED", "category": "scope_decision"})
    state.update(status="CLOSED_BY_SCOPE", scope_closed_utc=utc(), report_scope=str(directory / "report-scope.json"))
    write(program / "registry.json", state)
    (program / "coordinator.lock").unlink()
    write(directory / "closure.json", {"state": "CLOSED_BY_SCOPE", "utc": utc(), "primary_count":11,
          "supplementary":str(output), "new_admissions":0,
          "original_definition_preserved":True, "measurement_gap":"Outer observer replaced; segments are not claimed as a continuous trace"})
    print(json.dumps({"closed": str(program), "supplementary":str(output)}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--program", required=True)
    close(parser.parse_args().program)
