"""Serial, evidence-gated TU program. Original campaigns are never rewritten."""

import copy
import csv
import os
import shutil
import sys
import time
from contextlib import contextmanager
from pathlib import Path

import psutil

from trinity.platform.campaign import verify_sources
from trinity.platform.supervisor import supervised
from trinity.qcd.audit import read_json, sha256, utc_now, write_json

from .analysis import holm
from .campaign import _freeze, audit
from .config import SPECS, condition_hash, resolve
from .program_analysis import realization, scaling
from .registry import describe

INITIAL = ["TU-P03", "TU-P03-B", "TU-P04-A", "TU-P04-B", "TU-P05", "TU-P02", "TU-P06", "TU-T07"]


def transition(state, status, **values):
    if state.get("status") != status:
        state.setdefault("history", []).append({"status": status, "utc": utc_now()})
    state.update(status=status, **values)


def persist(path, value):
    """Reuse identical preparatory evidence after interruption; never rewrite it."""
    if path.exists():
        if read_json(path) != value:
            raise ValueError(f"immutable preparation differs: {path}")
    else:
        write_json(path, value, exclusive=True)


def status(program):
    program = Path(program)
    state = read_json(program / "registry.json")
    if sha256(program / "program.json") != state["definition_sha256"]:
        raise ValueError("program definition altered")
    for row in state["rows"].values():
        stage = "main" if row["status"] == "MAIN_RUNNING" else "pilot"
        path = Path(row[stage]) / "manifest.json" if row.get(stage) else None
        if path and path.exists():
            manifest = read_json(path)
            counts = {}
            for attempt in manifest["attempts"].values():
                key = attempt["status"]
                counts[key] = counts.get(key, 0) + 1
            row["live"] = {"stage": stage, "attempts": counts, "elapsed_s": manifest["elapsed_s"]}
    return state


def design(c):
    primary = list(SPECS[c["experiment_id"]].primary)
    if c["experiment_id"] == "TU-P03" and not c["training"]["selection_phase"]:
        primary = ["functional_equivalence_error"]
    return {
        "protocol_version": "TU-0.1",
        "experiment_id": c["experiment_id"],
        "generator_version": "tu-generator-v1",
        "condition_hash": condition_hash(c),
        "resolved_conditions": {
            k: c[k]
            for k in (
                "sizes",
                "families",
                "controls",
                "simulation",
                "training",
                "numeric_type",
                "evidence",
            )
        },
        "primary_metrics": primary,
        "seed_master": c["seed"],
        "seed_scheme": "tu-seed-v1: experiment, size, family, instance, split",
        "validation": (
            {"absolute_tolerance": 1e-12, "relative_tolerance": 1e-12}
            if c["experiment_id"] == "TU-P02" and c["numeric_type"] == "float64"
            else {"absolute_tolerance": 1e-10}
            if c["experiment_id"] == "TU-P03"
            else {"contract": "native domain validator"}
        ),
        "optimization_direction": {
            m: "maximize" if m in ("utility", "success") else "minimize" for m in primary
        },
        "contrasts": [
            {"baseline": c["controls"][0], "variant": x, "metric": m, "primary": True}
            for x in c["controls"][1:]
            for m in primary
        ],
    }


def matrix(templates, launches):
    rows, seen = [], {}

    def add(config, kind="base", label=None, imported=None, sensitivity=None):
        c = resolve(config)
        condition = condition_hash(c)
        # Prepared mains retain their source revision. A new sensitivity reference
        # must share the new engine with its other levels, even at an old condition.
        key = (condition, imported["source_hash"] if imported else "program-engine")
        if kind == "base" and any(k[0] == condition for k in seen):
            return
        if key in seen:
            if sensitivity:
                seen[key]["sensitivities"].append(sensitivity)
            return
        suffix = "-recalibrated" if any(k[0] == condition for k in seen) else ""
        ident = (
            f"{label or c['experiment_id']}-{c['sizes'][0]}-{c['families'][0]}-"
            f"{condition[:10]}{suffix}"
        )
        prereg = read_json(c["preregister"]["path"]) if imported else design(c)
        if kind == "sensitivity":
            for contrast in prereg["contrasts"]:
                contrast["primary"] = False
        rows.append(
            {
                "id": ident,
                "kind": kind,
                "config": c,
                "design": prereg,
                "imported": imported,
                "sensitivities": [sensitivity] if sensitivity else [],
                "capabilities": describe(c)["conditions"],
            }
        )
        seen[key] = rows[-1]

    for label in INITIAL:
        launch = next(x for x in launches if x["label"] == label)
        c = read_json(launch["config"])
        add(c, label=label, imported=launch)
    for exp, spec in SPECS.items():
        for size in spec.sizes:
            for family in spec.families:
                for numeric in ["integer", "float64"] if exp == "TU-P02" else ["integer"]:
                    for selection in [False, True] if exp == "TU-P03" else [False]:
                        c = copy.deepcopy(templates[exp])
                        c.update(
                            phase="pilot",
                            instances=5,
                            repetitions=3,
                            seed=templates[exp]["seed"],
                            sizes=[size],
                            families=[family],
                            numeric_type=numeric,
                            preregister=None,
                            pilot_evidence=None,
                            gates=None,
                        )
                        c["training"]["selection_phase"] = selection
                        add(c)
    for exp, parameters in {
        "TU-P01": {"processors": [1, 2, 4, 8], "fan_in": [1, 2, 4], "duration_max": [5, 20]},
        "TU-P02": {"change_fraction": [0.01, 0.05, 0.15, 0.30]},
        "TU-P04-A": {"change_fraction": [0.01, 0.05, 0.20]},
        "TU-P04-B": {"change_fraction": [0.01, 0.05, 0.20]},
        "TU-P06": {"failure_fraction": [0, 0.05, 0.15, 0.30], "change_fraction": [0.01, 0.10]},
    }.items():
        for family in SPECS[exp].families:
            for parameter, values in parameters.items():
                if exp == "TU-P01" and family == "fork" and parameter == "fan_in":
                    continue
                for value in values:
                    c = copy.deepcopy(templates[exp])
                    c.update(
                        phase="pilot",
                        instances=5,
                        repetitions=3,
                        seed=templates[exp]["seed"],
                        sizes=[256 if exp.startswith("TU-P04") else 1000],
                        families=[family],
                        preregister=None,
                        pilot_evidence=None,
                        gates=None,
                    )
                    if exp == "TU-P06":
                        c["simulation"].update(
                            processors=20,
                            resources=20,
                            capacity=1,
                            failure_fraction=0.15,
                            change_fraction=0.10,
                        )
                    c["simulation"][parameter] = value
                    add(c, "sensitivity", sensitivity={"factor": parameter, "level": value})
    return rows


def initialize(output, launch_index):
    started = time.perf_counter()
    output = Path(output).resolve()
    launches = read_json(launch_index)
    templates = {}
    for launch in launches:
        c = read_json(launch["config"])
        templates.setdefault(c["experiment_id"], c)
    templates["TU-P01"] = read_json(Path(launch_index).parent / "tu-p01-pilot.json")
    rows = matrix(templates, launches)
    output.mkdir(parents=True, exist_ok=False)
    for row in rows:
        write_json(output / "designs" / (row["id"] + ".json"), row["design"], exclusive=True)
    engine = output / "engine"
    engine.mkdir()
    provenance = _freeze(engine)
    for row in rows:
        c = row["config"]
        row["source_hash"] = (
            row["imported"]["source_hash"] if row["imported"] else provenance["source_hash"]
        )
        smaller = [
            r
            for r in rows
            if r["kind"] == "base"
            and all(r["config"][k] == c[k] for k in ("experiment_id", "families", "numeric_type"))
            and r["config"]["training"]["selection_phase"] == c["training"]["selection_phase"]
            and r["config"]["sizes"][0] < c["sizes"][0]
        ]
        row["requires_previous_main"] = (
            max(smaller, key=lambda r: r["config"]["sizes"][0])["id"]
            if smaller and not row["imported"]
            else None
        )
        row["requires_own_pilot"] = not bool(row["imported"])
    definition = {
        "version": 1,
        "created_utc": utc_now(),
        "rows": rows,
        "engine_source_hash": provenance["source_hash"],
        "engine_archive_sha256": sha256(engine / "sources.zip"),
        "launch_index": {"path": str(Path(launch_index).resolve()), "sha256": sha256(launch_index)},
        "limits": {"campaign_s": 86400, "memory_bytes": 16 * 1024**3, "serial": True},
        "multiplicity": (
            "Holm per experiment across all declared primary contrasts; "
            "missing contrasts retained; sensitivities exploratory"
        ),
    }
    write_json(output / "program.json", definition, exclusive=True)
    state = {
        "definition_sha256": sha256(output / "program.json"),
        "created_utc": utc_now(),
        "elapsed_s": time.perf_counter() - started,
        "rows": {
            r["id"]: {
                "status": "MAIN_READY" if r["imported"] else "PILOT_PENDING",
                "history": [
                    {"status": "MAIN_READY" if r["imported"] else "PILOT_PENDING", "utc": utc_now()}
                ],
            }
            for r in rows
        },
    }
    write_json(output / "registry.json", state, exclusive=True)
    return {
        "program": str(output),
        "conditions": len(rows),
        "initial_main_attempts": sum(
            describe(r["config"])["isolated_jobs_including_warmups"] for r in rows if r["imported"]
        ),
    }


@contextmanager
def lock(output):
    path = output / "coordinator.lock"
    if path.exists():
        old = read_json(path)
        if (
            psutil.pid_exists(old["pid"])
            and abs(psutil.Process(old["pid"]).create_time() - old["created"]) < 0.1
        ):
            raise ValueError("another coordinator owns this program")
        path.unlink()
    write_json(
        path, {"pid": os.getpid(), "created": psutil.Process().create_time()}, exclusive=True
    )
    try:
        yield
    finally:
        path.unlink(missing_ok=True)


def _call(snapshot, args, log, timeout_s=None):
    return _process(
        snapshot,
        [sys.executable, "-m", "trinity.platform", *args],
        log,
        timeout_s=timeout_s or (86400 if args[0] in {"run", "pilot"} else 8640),
    )


def _process(snapshot, command, log, *, timeout_s):
    directory = log.with_suffix(".process")
    directory.mkdir(parents=True, exist_ok=False)
    result = supervised(
        command,
        directory,
        timeout_s=timeout_s,
        memory_bytes=16 * 1024**3 - psutil.Process().memory_info().rss,
        cwd=snapshot,
    )
    log.write_text(
        (directory / "stdout.log").read_text(encoding="utf-8")
        + "\n"
        + (directory / "stderr.log").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    return result["exit_code"]


def preflight(config, snapshot, output, config_path):
    # Hashed gate checks and capability resolution execute in the actual engine.
    if (output / "preflight.process").exists():
        output = output / ("recovery-" + str(time.time_ns()))
    rc = _call(snapshot, ["plan", "--config", str(config_path)], output / "preflight.log")
    if rc:
        raise ValueError("frozen plan rejected; see preflight.log")
    projection = 0
    if config["pilot_evidence"]:
        evidence = read_json(config["pilot_evidence"]["path"])
        projection = evidence["projected_main_operating_s"]
    # Reserve raw traces plus a quadratic accounting sensitivity, derived from pilot bundle size.
    estimate = 2 * 1024**3
    if config["pilot_evidence"]:
        pilot = Path(config["pilot_evidence"]["path"]).parent
        estimate += 12 * sum(p.stat().st_size for p in pilot.rglob("*") if p.is_file())
    free = shutil.disk_usage(output).free
    report = {
        "pass": free >= estimate,
        "free_bytes": free,
        "required_bytes": estimate,
        "projected_operating_s": projection,
        "config_sha256": sha256(config_path),
    }
    write_json(output / "storage-preflight.json", report, exclusive=True)
    if not report["pass"]:
        raise ValueError("insufficient storage reserve")


def _proof(program, row, states, definitions):
    c = copy.deepcopy(row["config"])
    gates = {}
    exp, size, family = c["experiment_id"], c["sizes"][0], c["families"][0]
    candidates = [
        r
        for r in definitions
        if r["kind"] == "base"
        and r["config"]["experiment_id"] == exp
        and r["config"]["families"] == [family]
        and r["config"]["numeric_type"] == c["numeric_type"]
        and r["config"]["training"]["selection_phase"] == c["training"]["selection_phase"]
    ]
    smaller = [r for r in candidates if r["config"]["sizes"][0] < size]
    if smaller:
        prev = max(smaller, key=lambda r: r["config"]["sizes"][0])
        st = states[prev["id"]]
        if st["status"] != "MAIN_COMPLETE":
            raise ValueError("previous scale did not close a complete main")
        pilot = Path(st["pilot"])
        if not audit(pilot)["pass"]:
            raise ValueError("corrupt predecessor evidence")
        e = read_json(pilot / "pilot-evidence.json")
        factor = (size / prev["config"]["sizes"][0]) ** 2
        projected = e["projected_main_operating_s"] * factor
        xl = size >= 100000 or exp == "TU-T07" and size >= 10000 or exp == "TU-P03" and size >= 128
        if xl and (projected > 0.9 * 86400 or e["peak_rss_bytes"] * factor > 16 * 1024**3):
            raise ValueError("conservative measured scale projection exceeds budget")
        proof = {
            "pass": True,
            "approved_max_size": size,
            "projected_operating_s": projected,
            "basis": str(pilot),
            "basis_sha256": sha256(pilot / "pilot-evidence.json"),
            "method": "quadratic extrapolation; feasibility only, not measured complexity",
        }
        target = program / "proofs" / (row["id"] + "-scale.json")
        persist(target, proof)
        gates["scale"] = {"path": str(target), "sha256": sha256(target)}
    if exp == "TU-P03" and c["training"]["selection_phase"]:
        a = next(
            r
            for r in definitions
            if r["kind"] == "base"
            and r["config"]["experiment_id"] == exp
            and r["config"]["sizes"] == [size]
            and r["config"]["families"] == [family]
            and not r["config"]["training"]["selection_phase"]
        )
        st = states[a["id"]]
        if st["status"] != "MAIN_COMPLETE":
            raise ValueError("P03-A not complete")
        path = Path(st["main"]) / "conformity/result.json"
        gates["P03-A"] = {"path": str(path), "sha256": sha256(path)}
    if exp == "TU-T07" and size >= 200:
        for name in [
            "TU-P01",
            "TU-P02",
            "TU-P03",
            "TU-P04-A",
            "TU-P04-B",
            "TU-P05",
            "TU-P06",
            "TU-T07",
        ]:
            choices = [
                s
                for r in definitions
                if r["config"]["experiment_id"] == name
                and r["config"]["sizes"][0] == min(SPECS[name].sizes)
                for s in [states[r["id"]]]
                if s.get("pilot")
            ]
            chosen = next(
                (
                    s
                    for s in reversed(choices)
                    if audit(s["pilot"])["pass"]
                    and read_json(Path(s["pilot"]) / "manifest.json")["conformity"]["pass"]
                ),
                None,
            )
            if chosen is None:
                raise ValueError(f"missing verified domain: {name}")
            p = Path(chosen["pilot"])
            if name == "TU-T07" and chosen["status"] != "MAIN_COMPLETE":
                raise ValueError("T07-S main incomplete")
            proof = {"pass": True, "source": str(p), "manifest_sha256": sha256(p / "manifest.json")}
            if name == "TU-T07":
                main = Path(chosen["main"])
                if not audit(main)["pass"]:
                    raise ValueError("T07-S main audit failed")
                mm = read_json(main / "manifest.json")
                b1 = [j for j in read_json(main / "plan.json")["work"] if j["control"] == "B1"]
                b1_valid = bool(b1) and all(
                    mm["attempts"].get(j["id"], {}).get("status") == "COMPLETED_VALID" for j in b1
                )
                replay_pass = read_json(main / "replay/replay.json")["pass"]
                if not (b1_valid and replay_pass and mm["technical_complete"]):
                    raise ValueError("T07-S missing B1/replay coverage")
                proof.update(
                    contracts=read_json(p / "manifest.json")["conformity"]["pass"],
                    replay=replay_pass,
                    B1=b1_valid,
                    S_pass=mm["technical_complete"],
                    main_manifest_sha256=sha256(main / "manifest.json"),
                )
            target = program / "proofs" / (row["id"] + "-" + name + ".json")
            persist(target, proof)
            gates["T07-S" if name == "TU-T07" else name] = {
                "path": str(target),
                "sha256": sha256(target),
            }
    c["gates"] = gates or None
    return c


def _initial_dependencies(row, states, definitions):
    label = row["imported"]["label"]
    required = ["TU-P03"] if label == "TU-P03-B" else INITIAL[:-1] if label == "TU-T07" else []
    for name in required:
        previous = next(r for r in definitions if r["imported"] and r["imported"]["label"] == name)
        state = states[previous["id"]]
        if state["status"] != "MAIN_COMPLETE" or not audit(state["main"])["pass"]:
            raise ValueError(f"initial prerequisite not complete and verified: {name}")


def footprint(state, work):
    """Account for incomplete stages too, without rewriting any scientific attempt."""
    state["storage_bytes"] = sum(p.stat().st_size for p in work.rglob("*") if p.is_file())
    stages = {}
    for stage in ("pilot", "main"):
        root = work / stage
        if (root / "manifest.json").exists():
            m = read_json(root / "manifest.json")
            counts = {}
            for attempt in m["attempts"].values():
                name = attempt["status"]
                counts[name] = counts.get(name, 0) + 1
            stages[stage] = {
                "elapsed_s": m["elapsed_s"],
                "status": m.get("status"),
                "attempt_statuses": counts,
            }
    state["stages"] = stages
    state["operational_incidents"] = [
        {
            "process": str(p.parent.relative_to(work)),
            "status": "OOM" if r["termination_reason"] == "memory_limit" else "TIMEOUT",
            "wall_s": r["wall_time_s"],
        }
        for p in work.glob("**/*.process/supervisor.json")
        for r in [read_json(p)]
        if r["termination_reason"] in ("memory_limit", "timeout")
    ]


def verify_engine(program, definition):
    if definition.get("engine_source_hash"):
        root = program / "engine"
        if (
            read_json(root / "provenance.json")["source_hash"] != definition["engine_source_hash"]
            or sha256(root / "sources.zip") != definition["engine_archive_sha256"]
            or not verify_sources(root)
        ):
            raise ValueError("program engine sources altered")


def execute(program):
    program = Path(program).resolve()
    with lock(program):
        definition = read_json(program / "program.json")
        state = read_json(program / "registry.json")
        if sha256(program / "program.json") != state["definition_sha256"]:
            raise ValueError("program definition altered")
        verify_engine(program, definition)
        started = time.perf_counter()
        started_cpu = time.process_time()
        previous = state["elapsed_s"]
        previous_cpu = state.get("coordinator_cpu_observed_s", 0)
        state["status"] = "RUNNING"

        def save():
            state["elapsed_s"] = previous + time.perf_counter() - started
            state["coordinator_cpu_observed_s"] = previous_cpu + time.process_time() - started_cpu
            state["coordinator_rss_peak_observed_bytes"] = max(
                state.get("coordinator_rss_peak_observed_bytes", 0),
                psutil.Process().memory_info().rss,
            )
            state["updated_utc"] = utc_now()
            write_json(program / "registry.json", state)

        for row in definition["rows"]:
            st = state["rows"][row["id"]]
            if st["status"] in {
                "MAIN_COMPLETE",
                "MAIN_PARTIAL",
                "PILOT_INCOMPLETE",
                "BLOCKED",
                "UNSUPPORTED",
            }:
                continue
            work = program / "campaigns" / row["id"]
            row_started = time.perf_counter()
            prior_elapsed = st.get("elapsed_s", 0)
            try:
                verify_engine(program, definition)
                if read_json(program / "designs" / (row["id"] + ".json")) != row["design"]:
                    raise ValueError("preregistered program design altered")
                work.mkdir(parents=True, exist_ok=True)
                if row["imported"]:
                    _initial_dependencies(row, state["rows"], definition["rows"])
                    imported = row["imported"]
                    path = Path(imported["config"])
                    if sha256(path) != imported["config_sha256"]:
                        raise ValueError("imported configuration altered")
                    c = read_json(path)
                    snapshot = Path(imported["source_snapshot"])
                    st["pilot"] = str(Path(c["pilot_evidence"]["path"]).parent)
                    if not audit(st["pilot"])["pass"]:
                        raise ValueError("imported pilot failed audit")
                else:
                    snapshot = program / "engine/source_snapshot"
                    if not st.get("pilot"):
                        c = _proof(program, row, state["rows"], definition["rows"])
                        path = work / "pilot-config.json"
                        persist(path, c)
                        preflight(c, snapshot, work, path)
                        transition(st, "PILOT_RUNNING", pilot=str(work / "pilot"))
                        save()
                        _call(
                            snapshot,
                            ["pilot", "--config", str(path), "--output", st["pilot"]],
                            work / "pilot.log",
                        )
                    elif st["status"] == "PILOT_RUNNING":
                        pilot_path = Path(st["pilot"])
                        pilot_config = work / "pilot-config.json"
                        args = ["pilot", "--config", str(pilot_config), "--output", str(pilot_path)]
                        if pilot_path.exists():
                            args.append("--resume")
                        if not (
                            (pilot_path / "manifest.json").exists()
                            and read_json(pilot_path / "manifest.json")["technical_complete"]
                        ):
                            _call(
                                snapshot,
                                args,
                                work / ("pilot-recovery-" + str(time.time_ns()) + ".log"),
                            )
                    if not audit(st["pilot"])["pass"]:
                        raise ValueError("pilot failed audit")
                    pm = read_json(Path(st["pilot"]) / "manifest.json")
                    closed = _close_campaign(snapshot, Path(st["pilot"]), work)
                    if not pm["technical_complete"]:
                        transition(
                            st, "PILOT_INCOMPLETE", reason="incomplete pilot; failures retained"
                        )
                        save()
                        continue
                    if not closed:
                        raise ValueError("pilot closure incomplete")
                    if st["status"].startswith("PILOT"):
                        transition(st, "PILOT_COMPLETE")
                        save()
                    c = read_json(Path(st["pilot"]) / "config.json")
                    c.update(phase="main", instances=30, repetitions=3)
                    prereg = program / "designs" / (row["id"] + ".json")
                    evidence = Path(st["pilot"]) / "pilot-evidence.json"
                    c["preregister"] = {"path": str(prereg), "sha256": sha256(prereg)}
                    c["pilot_evidence"] = {"path": str(evidence), "sha256": sha256(evidence)}
                    path = work / "main-config.json"
                    if not path.exists():
                        write_json(path, c, exclusive=True)
                if read_json(path) != c:
                    raise ValueError("saved configuration differs from resolved condition")
                output = work / "main"
                if not (work / "preflight-main.log").exists():
                    checkdir = work / "main-preflight"
                    checkdir.mkdir(exist_ok=True)
                    preflight(c, snapshot, checkdir, path)
                    write_json(work / "preflight-main.log", {"pass": True}, exclusive=True)
                transition(st, "MAIN_RUNNING", main=str(output))
                save()
                args = ["run", "--config", str(path), "--output", str(output)]
                if output.exists():
                    saved = read_json(output / "config.json")
                    if saved != c:
                        raise ValueError("resume config changed")
                    args.append("--resume")
                if not (
                    (output / "manifest.json").exists()
                    and read_json(output / "manifest.json")["technical_complete"]
                ):
                    _call(snapshot, args, work / ("main-" + str(time.time_ns()) + ".log"))
                audit_report = audit(output)
                write_json(work / "final-audit.json", audit_report)
                if not audit_report["pass"]:
                    raise ValueError("main failed audit")
                manifest = read_json(output / "manifest.json")
                transition(
                    st,
                    "MAIN_COMPLETE" if manifest["technical_complete"] else "MAIN_PARTIAL",
                    attempts=len(manifest["attempts"]),
                    audit=True,
                )
                st["closure_complete"] = _close_campaign(snapshot, output, work)
                if not st["closure_complete"]:
                    transition(
                        st, "MAIN_PARTIAL", reason="audit/replay/analysis closure incomplete"
                    )
                st["source_hash"] = read_json(output / "provenance.json")["source_hash"]
                st["campaign_elapsed_s"] = manifest["elapsed_s"]
            except KeyboardInterrupt:
                state["status"] = "INTERRUPTED"
                save()
                raise
            except Exception as error:
                transition(st, "BLOCKED", reason=f"{type(error).__name__}: {error}")
            finally:
                st["elapsed_s"] = prior_elapsed + time.perf_counter() - row_started
                try:
                    footprint(st, work)
                except Exception as error:
                    st["accounting_error"] = f"{type(error).__name__}: {error}"
                save()
            try:
                analyze(program)
            except Exception as error:
                state.setdefault("reporting_incidents", []).append(
                    {"condition": row["id"], "error": f"{type(error).__name__}: {error}"}
                )
                save()
        state["status"] = "CLOSED"
        save()
        try:
            result = analyze(program)
        except Exception as error:
            result = {
                "registry": str(program / "registry.json"),
                "analysis_error": f"{type(error).__name__}: {error}",
            }
            state["status"] = "CLOSED_REPORTING_BLOCKED"
        try:
            if result.get("analysis"):
                result["publication"] = report(program, result["analysis"])
        except Exception as error:
            result["publication_error"] = f"{type(error).__name__}: {error}"
            state["status"] = "CLOSED_REPORTING_BLOCKED"
        save()
        write_json(program / ("outcome-" + str(time.time_ns()) + ".json"), result, exclusive=True)
        return result


def report(program, analysis=None):
    program = Path(program).resolve()
    if analysis is None:
        analysis = analyze(program)["analysis"]
    output = Path(analysis) / "publication"
    snapshot = program / "engine/source_snapshot"
    rc = _process(
        snapshot,
        [
            sys.executable,
            str(snapshot / "publication/tu/program_v0.1.0/build.py"),
            "--analysis",
            str(analysis),
            "--output",
            str(output),
        ],
        Path(analysis) / "publication.log",
        timeout_s=8640,
    )
    if rc:
        raise ValueError("TVS publication failed; see publication.process/stderr.log")
    return str(output)


def _close_campaign(snapshot, output, work):
    manifest = read_json(output / "manifest.json")
    started = time.monotonic()
    remaining = 86400 - manifest["elapsed_s"] - 60

    def allowance():
        return max(0, remaining - (time.monotonic() - started))

    if (
        not (output / "replay/replay.json").exists()
        and not (output / "replay-valid-subset").exists()
        and any(a["status"] == "COMPLETED_VALID" for a in manifest["attempts"].values())
    ):
        if allowance() <= 0:
            return False
        if _call(
            snapshot,
            ["replay", "--run", str(output), "--output", str(output / "replay-valid-subset")],
            work / (output.name + "-partial-replay.log"),
            timeout_s=allowance(),
        ):
            return False
    if not (output / "analysis").exists():
        if allowance() <= 0:
            return False
        if _call(
            snapshot,
            ["analyze", "--run", str(output)],
            work / (output.name + "-analysis.log"),
            timeout_s=allowance(),
        ):
            return False
    replay_reports = [
        p
        for p in (output / "replay/replay.json", output / "replay-valid-subset/replay.json")
        if p.exists()
    ]
    return (
        bool(replay_reports)
        and all(read_json(p)["pass"] for p in replay_reports)
        and bool(list((output / "analysis").glob("*/analysis.json")))
    )


def analyze(program):
    program = Path(program)
    definition, state = read_json(program / "program.json"), read_json(program / "registry.json")
    if sha256(program / "program.json") != state["definition_sha256"]:
        raise ValueError("program definition altered")
    (
        summaries,
        contrasts,
        resources,
        metrics,
        controls,
        observations,
        realized,
        processes,
        inputs,
    ) = (
        [],
        [],
        [],
        [],
        [],
        [],
        [],
        [],
        {},
    )
    for path in (program / "program.json", program / "registry.json"):
        inputs[str(path)] = sha256(path)
    for row in definition["rows"]:
        st = state["rows"][row["id"]]
        summaries.append(
            {
                "id": row["id"],
                "experiment": row["config"]["experiment_id"],
                "size": row["config"]["sizes"][0],
                "family": row["config"]["families"][0],
                "kind": row["kind"],
                "numeric_type": row["config"]["numeric_type"],
                "selection_phase": row["config"]["training"]["selection_phase"],
                "source_hash": st.get(
                    "source_hash",
                    row.get(
                        "source_hash", row["imported"]["source_hash"] if row["imported"] else ""
                    ),
                ),
                "campaign_elapsed_s": st.get("campaign_elapsed_s"),
                "condition_elapsed_s": st.get("elapsed_s"),
                "storage_bytes": st.get("storage_bytes"),
                "accounting_error": st.get("accounting_error", ""),
                "status": st["status"],
                "reason": st.get("reason", ""),
            }
        )
        found = []
        for path in (program / "campaigns" / row["id"]).glob("**/*.process/supervisor.json"):
            record = read_json(path)
            processes.append(
                {
                    "condition": row["id"],
                    "process": str(path.parent.relative_to(program)),
                    "wall_s": record["wall_time_s"],
                    "cpu_observed_s": record["observed_cpu_s"],
                    "rss_peak_observed_bytes": record["peak_rss_bytes"],
                    "termination_reason": record["termination_reason"],
                    "exit_code": record["exit_code"],
                }
            )
        for stage in ("pilot", "main"):
            if not st.get(stage):
                continue
            root = Path(st[stage])
            if not (root / "manifest.json").exists():
                continue
            inputs[str(root / "manifest.json")] = sha256(root / "manifest.json")
            manifest = read_json(root / "manifest.json")
            jobs = {j["id"]: j for j in read_json(root / "plan.json")["work"]}
            described = set()
            for key, attempt in manifest["attempts"].items():
                job = jobs[key]
                supervisor = attempt.get("supervisor", {})
                resources.append(
                    {
                        "condition": row["id"],
                        "stage": stage,
                        "job": key,
                        "control": job["control"],
                        "instance": job["instance"],
                        "warmup": job["warmup"],
                        "repeat": job["repeat"],
                        "status": attempt["status"],
                        "wall_s": supervisor.get("wall_time_s"),
                        "cpu_observed_s": supervisor.get("observed_cpu_s"),
                        "rss_peak_observed_bytes": supervisor.get("peak_rss_bytes"),
                        "sampling_period_s": supervisor.get("rss_sampling_period_s"),
                        "sampling_gap_max_s": supervisor.get("max_sampling_gap_s"),
                    }
                )
                if (
                    not job["warmup"]
                    and job["repeat"] == 0
                    and job["instance"] not in described
                    and attempt["status"] == "COMPLETED_VALID"
                ):
                    bundle_path = root / "preparation/instances" / (job["bundle_id"] + ".json")
                    if bundle_path.exists():
                        result = (
                            read_json(root / "raw" / key / "result.json")
                            if row["config"]["experiment_id"] == "TU-P02"
                            else None
                        )
                        realized.extend(
                            {
                                "condition": row["id"],
                                "stage": stage,
                                "instance": job["instance"],
                                **item,
                            }
                            for item in realization(row["config"], read_json(bundle_path), result)
                        )
                        described.add(job["instance"])
        if st.get("main"):
            reports = sorted((Path(st["main"]) / "analysis").glob("*/analysis.json"))
            if reports:
                source = reports[-1]
                inputs[str(source)] = sha256(source)
                result = read_json(source)
                found = result["comparisons"]
                for item in result.get("coverage", []):
                    controls.append({"condition": row["id"], **item})
                path = source.parent / "curves.csv"
                if path.exists():
                    inputs[str(path)] = sha256(path)
                    with path.open(encoding="utf-8", newline="") as stream:
                        metrics.extend(
                            {"condition": row["id"], **item} for item in csv.DictReader(stream)
                        )
                path = source.parent / "attempts.csv"
                if path.exists():
                    inputs[str(path)] = sha256(path)
                    with path.open(encoding="utf-8", newline="") as stream:
                        observations.extend(
                            {"condition": row["id"], **item} for item in csv.DictReader(stream)
                        )
        for contrast in row["design"]["contrasts"]:
            match = next(
                (
                    c
                    for c in found
                    if all(c.get(k) == contrast[k] for k in ("baseline", "variant", "metric"))
                ),
                {},
            )
            contrasts.append(
                {
                    "id": row["id"],
                    "experiment": row["config"]["experiment_id"],
                    "kind": row["kind"],
                    **contrast,
                    "p_sign_flip": match.get("p_sign_flip"),
                    "n": match.get("n", 0),
                    "estimate": match.get("estimate"),
                    "ci95": match.get("ci95"),
                    "time_ratio": match.get("time_ratio"),
                }
            )
    for exp in SPECS:
        group = [
            c for c in contrasts if c["experiment"] == exp and c["kind"] == "base" and c["primary"]
        ]
        for c, p in zip(group, holm([c["p_sign_flip"] for c in group]), strict=True):
            c["program_p_holm"] = p
    revision = program / "analysis" / f"revision-{time.time_ns()}"
    revision.mkdir(parents=True)
    write_json(revision / "program-definition.json", definition, exclusive=True)
    write_json(revision / "program-state.json", state, exclusive=True)
    write_json(revision / "comparisons.json", contrasts, exclusive=True)
    write_json(
        revision / "scaling.json",
        scaling(observations, definition["rows"], state["rows"]),
        exclusive=True,
    )
    write_json(revision / "input-inventory.json", inputs, exclusive=True)
    for name, data in (
        ("coverage", summaries),
        ("resources", resources),
        ("metrics", metrics),
        ("controls", controls),
        ("observations", observations),
        ("realized", realized),
        ("processes", processes),
    ):
        fields = sorted({key for item in data for key in item})
        with (revision / (name + ".csv")).open("x", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=fields or ["condition"])
            writer.writeheader()
            writer.writerows(data)
    lines = [
        "# TU — cobertura del programa",
        "",
        f"Tiempo acumulado del coordinador: {state['elapsed_s'] / 3600:.3f} h.",
        "",
        "| Condición | Estado | Motivo |",
        "|---|---|---|",
    ]
    lines += [f"| {r['id']} | {r['status']} | {r['reason']} |" for r in summaries]
    (revision / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {
        "registry": str(program / "registry.json"),
        "analysis": str(revision),
        "conditions": len(summaries),
    }
