"""TU campaigns: frozen shared instances, isolated attempts and immutable evidence."""

import sys
import time
import traceback
from dataclasses import asdict
from pathlib import Path

from trinity.platform.campaign import verify_sources
from trinity.platform.supervisor import supervised
from trinity.qcd.audit import (
    ROOT,
    digest,
    inventory_artifacts,
    read_json,
    sha256,
    utc_now,
    verify_artifacts,
    write_json,
)

from .config import condition_hash, resolve
from .contracts import InstanceBundle, MetricRecord, Status
from .gates import check, checked_file
from .generators import seed_for
from .registry import ADAPTERS, capability, describe


def plan(value):
    config = resolve(value)
    result = describe(config)
    result["gates"] = check(config)
    return result


def validate(value, output=None):
    from .validation import validate as acceptance

    config = resolve(value)
    check(config)
    if output is None:
        return acceptance(config)
    directory = Path(output).resolve()
    directory.mkdir(parents=True, exist_ok=False)
    write_json(directory / "config.json", config, exclusive=True)
    _freeze(directory)
    attempt, result = _launch(
        directory / "conformity",
        {"kind": "validate", "config": config},
        directory / "source_snapshot",
        config["physical"],
        config["physical"]["job_timeout_s"],
    )
    report = {
        **result,
        "pass": bool(result.get("pass")) and attempt["status"] == Status.COMPLETED_VALID,
        "supervisor": attempt["supervisor"],
        "source_hash": read_json(directory / "provenance.json")["source_hash"],
    }
    write_json(directory / "conformance.json", report, exclusive=True)
    inventory_artifacts(directory)
    return report


def jobs_for(config):
    jobs = []
    for size in config["sizes"]:
        for family in config["families"]:
            for instance in range(config["instances"]):
                for repeat in range(-1, config["repetitions"]):
                    controls = config["controls"]
                    offset = (instance + repeat + 1) % len(controls)
                    for control in controls[offset:] + controls[:offset]:
                        status, _ = capability(config, size, control)
                        if status:
                            continue
                        seed = seed_for(
                            config,
                            size,
                            family,
                            instance,
                            "warmup" if repeat < 0 else config["phase"],
                        )
                        address = digest([size, family, instance, repeat < 0])[:24]
                        row = {
                            "experiment_id": config["experiment_id"],
                            "size": size,
                            "family": family,
                            "instance": instance,
                            "repeat": repeat,
                            "warmup": repeat < 0,
                            "seed": seed,
                            "bundle_id": address,
                            "control": control,
                        }
                        row["id"] = digest(row)[:24]
                        jobs.append(row)
    return jobs


def prepare_worker(config, output):
    from .selection import train_models

    adapter = ADAPTERS[config["experiment_id"]]
    models = {}
    bundles = {}
    start = time.perf_counter()
    needs_model = config["experiment_id"] == "TU-P03" or bool(
        set(config["controls"]) & {"C3", "C4", "C6"}
    )
    frozen_models = (
        read_json(output.parent / "pilot_evidence.json").get("models", {})
        if config["phase"] == "main"
        else {}
    )
    if needs_model:
        for family in config["families"]:
            model = (
                checked_file(
                    {
                        **frozen_models[family],
                        "path": str(output.parent / "frozen_models" / f"{family}.json"),
                    }
                )
                if config["phase"] == "main"
                else train_models(
                    config, family if config["experiment_id"] == "TU-P03" else "interactive"
                )
            )
            path = output / "models" / f"{family}.json"
            write_json(path, model, exclusive=True)
            models[family] = {"path": str(path), "sha256": sha256(path)}
    for row in jobs_for(config):
        key = row["bundle_id"]
        if key in bundles:
            continue
        bundle = adapter.generate(row["size"], row["family"], row["seed"], config)
        path = output / "instances" / f"{key}.json"
        write_json(path, asdict(bundle), exclusive=True)
        bundles[key] = {"path": str(path), "sha256": sha256(path), "logical_hash": bundle.sha256}
    return {"models": models, "instances": bundles, "elapsed_s": time.perf_counter() - start}


def worker(job_path, output):
    started_cpu = time.process_time()
    job = read_json(job_path)
    output = Path(output)
    try:
        if job.get("kind") == "prepare":
            result = prepare_worker(job["config"], output)
        elif job.get("kind") == "validate":
            from .validation import validate

            result = validate(job["config"])
        else:
            bundle = InstanceBundle(**checked_file(job["bundle"]))
            model = checked_file(job["model"]) if job.get("model") else None
            result = ADAPTERS[job["config"]["experiment_id"]].execute(
                bundle,
                job["config"],
                control=job["control"],
                size=job["size"],
                family=job["family"],
                model=model,
            )
            result["worker_cpu_s"] = time.process_time() - started_cpu
        write_json(output / "result.json", result, exclusive=True)
        return 0
    except BaseException as error:
        write_json(
            output / "result.json",
            {
                "status": Status.RUNTIME_ERROR,
                "error": type(error).__name__,
                "message": str(error),
                "traceback": traceback.format_exc(),
            },
            exclusive=True,
        )
        return 1


def _launch(directory, job, snapshot, limits, timeout):
    import psutil

    directory.mkdir(parents=True, exist_ok=False)
    write_json(directory / "job.json", job, exclusive=True)
    coordinator_rss = psutil.Process().memory_info().rss
    observation = supervised(
        [
            sys.executable,
            "-m",
            "trinity.platform",
            "_tu_worker",
            "--job",
            str(directory / "job.json"),
            "--output",
            str(directory),
        ],
        directory,
        timeout_s=timeout,
        memory_bytes=max(1, limits["memory_bytes"] - coordinator_rss),
        cwd=snapshot,
    )
    observation["coordinator_rss_reserved_bytes"] = coordinator_rss
    observation["campaign_memory_bytes"] = limits["memory_bytes"]
    write_json(directory / "supervisor.json", observation)
    path = directory / "result.json"
    result = read_json(path) if path.exists() else {}
    reason = observation["termination_reason"]
    status = (
        Status.TIMEOUT
        if reason == "timeout"
        else Status.OOM
        if reason == "memory_limit"
        else Status.CANCELLED
        if reason
        else result.get(
            "status", Status.RUNTIME_ERROR if observation["exit_code"] else Status.COMPLETED_VALID
        )
    )
    return {"status": status, "supervisor": observation, "finished_utc": utc_now()}, result


def _freeze(output):
    from trinity.p6.campaign import freeze_sources

    provenance = freeze_sources(output)
    for name in ("protocol.md", "source.json", "metrics.json"):
        (output / name).write_bytes((ROOT / "experiments/tu" / name).read_bytes())
    provenance["tu_protocol_sha256"] = sha256(output / "protocol.md")
    write_json(output / "provenance.json", provenance)
    return provenance


def run(value, output, *, resume=False):
    import psutil

    output = Path(output).resolve()
    started = time.perf_counter()
    started_cpu = time.process_time()
    if resume:
        saved = read_json(output / "config.json")
        if value is not None and resolve(value) != saved:
            raise ValueError("incompatible TU resume configuration")
        config = resolve(saved)
        if not verify_sources(output) or not verify_artifacts(output)["pass"]:
            raise ValueError("resume sources/artifacts differ")
        manifest = read_json(output / "manifest.json")
        if manifest["technical_complete"]:
            raise ValueError("completed campaign cannot resume")
        for attempt in manifest["attempts"].values():
            if attempt["status"] == "RUNNING":
                attempt["status"] = Status.CANCELLED
    else:
        config = resolve(value)
        description = plan(config)
        if not jobs_for(config):
            raise ValueError("no supported TU conditions; inspect plan capability reasons")
        output.mkdir(parents=True, exist_ok=False)
        write_json(output / "config.json", config, exclusive=True)
        write_json(output / "requested-config.json", value, exclusive=True)
        provenance = _freeze(output)
        # Retain gate evidence; workers never re-open mutable external evidence.
        write_json(output / "gates.json", check(config), exclusive=True)
        for name in ("preregister", "pilot_evidence"):
            if config[name]:
                evidence = checked_file(config[name])
                if name == "pilot_evidence" and config["phase"] == "main":
                    # Models are inputs to this run, not dependencies on the old run's location.
                    evidence = dict(evidence, models=dict(evidence.get("models", {})))
                    for family, reference in evidence["models"].items():
                        local = output / "frozen_models" / f"{family}.json"
                        write_json(local, checked_file(reference), exclusive=True)
                        evidence["models"][family] = {"path": str(local), "sha256": sha256(local)}
                write_json(output / f"{name}.json", evidence, exclusive=True)
        if (
            config["phase"] == "main"
            and checked_file(config["pilot_evidence"]).get("source_hash")
            != provenance["source_hash"]
        ):
            write_json(
                output / "blocked.json",
                {
                    "status": "BLOCKED_BY_IMPLEMENTATION",
                    "reason": (
                        "sources differ from the pilot; repeat calibration for this source revision"
                    ),
                },
                exclusive=True,
            )
            inventory_artifacts(output)
            raise ValueError("main frozen sources differ from pilot")
        write_json(output / "plan.json", {**description, "work": jobs_for(config)}, exclusive=True)
        manifest = {
            "protocol": "TU-0.1",
            "phase": config["phase"],
            "experiment_id": config["experiment_id"],
            "started_utc": utc_now(),
            "elapsed_s": 0.0,
            "status": "RUNNING",
            "attempts": {},
            "preparation": None,
            "conformity": None,
            "technical_complete": False,
            "evidence_strength": "validation_only"
            if config["phase"] == "validate"
            else "exploratory",
            "confirmation": False,
            "advantage_observed": None,
        }
    previous = manifest["elapsed_s"]
    previous_cpu = manifest.get("coordinator_cpu_s", 0.0)
    limits = config["physical"]
    snapshot = output / "source_snapshot"

    def remaining(audit=False):
        return (
            limits["budget_s"] * (1.0 if audit else 0.9)
            - previous
            - (time.perf_counter() - started)
        )

    def record():
        manifest["elapsed_s"] = previous + time.perf_counter() - started
        manifest["coordinator_cpu_s"] = previous_cpu + time.process_time() - started_cpu
        manifest["coordinator_peak_rss_observed_bytes"] = max(
            manifest.get("coordinator_peak_rss_observed_bytes", 0),
            psutil.Process().memory_info().rss,
        )
        write_json(output / "manifest.json", manifest)
        inventory_artifacts(output)

    record()
    try:
        if manifest["conformity"] is None:
            if remaining() <= 0:
                return manifest
            directory = output / "conformity"
            if directory.exists():
                manifest["status"] = "BLOCKED_CONFORMITY_INTERRUPTED"
                return manifest
            attempt, result = _launch(
                directory,
                {"kind": "validate", "config": config},
                snapshot,
                limits,
                min(limits["job_timeout_s"], remaining()),
            )
            manifest["conformity"] = {**attempt, "pass": result.get("pass", False)}
            record()
        if not manifest["conformity"]["pass"]:
            manifest["status"] = "BLOCKED_CONFORMITY"
            return manifest
        if manifest["preparation"] is None:
            if remaining() <= 0:
                return manifest
            directory = output / "preparation"
            if directory.exists():
                manifest["status"] = "BLOCKED_PREPARATION_INTERRUPTED"
                return manifest
            attempt, result = _launch(
                directory,
                {"kind": "prepare", "config": config},
                snapshot,
                limits,
                min(limits["job_timeout_s"], remaining()),
            )
            manifest["preparation"] = {**attempt, "pass": "instances" in result}
            record()
        if not manifest["preparation"]["pass"]:
            manifest["status"] = "BLOCKED_PREPARATION"
            return manifest
        prepared = read_json(output / "preparation/result.json")
        for row in read_json(output / "plan.json")["work"]:
            if row["id"] in manifest["attempts"]:
                continue
            if remaining() <= 0:
                break
            job = {
                **row,
                "config": config,
                "bundle": prepared["instances"][row["bundle_id"]],
                "model": prepared["models"].get(row["family"]),
            }
            job = _bind_local_inputs(job, output)
            directory = output / "raw" / row["id"]
            manifest["attempts"][row["id"]] = {"status": "RUNNING", "started_utc": utc_now()}
            record()
            attempt, result = _launch(
                directory, job, snapshot, limits, min(limits["job_timeout_s"], remaining())
            )
            manifest["attempts"][row["id"]].update(attempt)
            record()
        expected = len(read_json(output / "plan.json")["work"])
        coverage = len(manifest["attempts"]) == expected
        valid = all(a["status"] == Status.COMPLETED_VALID for a in manifest["attempts"].values())
        manifest.update(
            status="COMPLETED" if coverage else "BUDGET_EXHAUSTED",
            coverage_complete=coverage,
            correctness_complete=coverage and valid,
        )
        record()
        if coverage and valid:
            reproduction = replay(
                output,
                output / "replay",
                deadline=time.perf_counter() + max(0, remaining(audit=True)),
            )
            manifest["replay_pass"] = reproduction["pass"]
            manifest["technical_complete"] = reproduction["pass"] and bool(expected)
        if config["phase"] == "pilot":
            _pilot_summary(output, config, manifest)
    except BaseException:
        manifest["status"] = "INTERRUPTED"
        raise
    finally:
        record()
        check_result = audit(output)
        write_json(output / "audit.json", check_result)
        if not check_result["pass"]:
            manifest["technical_complete"] = False
            manifest["status"] = "AUDIT_FAILED"
            record()
    return manifest


def _pilot_summary(output, config, manifest):
    by_cell = {}
    rss = 0
    for row in read_json(output / "plan.json")["work"]:
        attempt = manifest["attempts"].get(row["id"], {})
        if attempt.get("status") != Status.COMPLETED_VALID:
            continue
        wall = attempt["supervisor"]["wall_time_s"]
        key = (row["size"], row["family"], row["control"])
        by_cell.setdefault(key, []).append(wall)
        rss = max(rss, attempt["supervisor"]["peak_rss_bytes"])
    # Conservative observed maximum, not an extrapolation from smaller instances.
    projected = sum(
        max(times) * 30 * (1 + max(3, config["repetitions"])) for times in by_cell.values()
    )
    shared = (
        manifest["conformity"]["supervisor"]["wall_time_s"]
        + manifest["preparation"]["supervisor"]["wall_time_s"]
    )
    job_wall = sum(
        a["supervisor"]["wall_time_s"] for a in manifest["attempts"].values() if "supervisor" in a
    )
    overhead = max(0.0, manifest["elapsed_s"] - job_wall - shared) / max(
        1, len(manifest["attempts"])
    )
    projected += (
        overhead * len(by_cell) * 30 * (1 + max(3, config["repetitions"]))
        + shared * 30 / config["instances"]
    )
    rss = max(
        rss,
        manifest.get("coordinator_peak_rss_observed_bytes", 0),
        manifest["preparation"]["supervisor"]["peak_rss_bytes"],
        manifest["conformity"]["supervisor"]["peak_rss_bytes"],
    )
    write_json(
        output / "pilot-evidence.json",
        {
            "phase": "pilot",
            "condition_hash": condition_hash(config),
            "complete": manifest["technical_complete"],
            "independent_instances": config["instances"],
            "projected_main_operating_s": projected,
            "peak_rss_bytes": rss,
            "method": (
                "observed maximum per measured condition, "
                "30 instances, warmup + 3 repeats; no extrapolation"
            ),
            "source_hash": read_json(output / "provenance.json")["source_hash"],
            "models": read_json(output / "preparation/result.json")["models"],
            "projection_main_instances": 30,
            "projection_main_repetitions": max(3, config["repetitions"]),
        },
        exclusive=True,
    )


def audit(output):
    output = Path(output)
    errors = []
    integrity = verify_artifacts(output)
    sources = verify_sources(output)
    provenance = read_json(output / "provenance.json")
    if sha256(output / "protocol.md") != provenance["tu_protocol_sha256"]:
        errors.append("protocol mismatch")
    manifest = read_json(output / "manifest.json")
    jobs = {r["id"]: r for r in read_json(output / "plan.json")["work"]}
    for key, attempt in manifest["attempts"].items():
        if key not in jobs:
            errors.append(f"unknown attempt {key}")
            continue
        if attempt["status"] in (Status.COMPLETED_VALID, Status.COMPLETED_INVALID):
            path = output / "raw" / key
            result = read_json(path / "result.json")
            if result.get("status") != attempt["status"]:
                errors.append(f"status mismatch {key}")
            if result.get("logical_hash") != digest(result.get("logical")):
                errors.append(f"logical mismatch {key}")
            if attempt["status"] == Status.COMPLETED_VALID and not result.get("correct"):
                errors.append(f"incorrect completed attempt {key}")
            if set(result.get("metrics", {})) != set(read_json(output / "metrics.json")):
                errors.append(f"incomplete metric catalog {key}")
            for metric in result.get("metrics", {}).values():
                try:
                    MetricRecord(**metric)
                except (ValueError, TypeError):
                    errors.append(f"invalid metric {key}")
    if manifest["technical_complete"] and (
        len(manifest["attempts"]) != len(jobs) or not manifest.get("replay_pass")
    ):
        errors.append("completion without coverage/replay")
    return {
        "pass": sources and integrity["pass"] and not errors,
        "sources_pass": sources,
        "integrity": integrity,
        "errors": errors,
        "coverage": {
            "planned": len(jobs),
            "attempted": len(manifest["attempts"]),
            "completed_valid": sum(
                a["status"] == Status.COMPLETED_VALID for a in manifest["attempts"].values()
            ),
        },
        "technical_complete": manifest["technical_complete"],
        "confirmation": False,
    }


def replay(source, output, *, deadline=None):
    source = Path(source).resolve()
    output = Path(output).resolve()
    if not audit(source)["pass"]:
        raise ValueError("cannot replay corrupt TU evidence")
    output.mkdir(parents=True, exist_ok=False)
    manifest = read_json(source / "manifest.json")
    config = read_json(source / "config.json")
    rows = []
    replayed = set()
    for row in read_json(source / "plan.json")["work"]:
        if (
            row["warmup"]
            or row["repeat"] != 0
            or manifest["attempts"].get(row["id"], {}).get("status") != Status.COMPLETED_VALID
        ):
            continue
        condition = (row["size"], row["family"], row["control"])
        if config["evidence"]["replay"] == "one_per_condition" and condition in replayed:
            continue
        replayed.add(condition)
        if deadline is not None and time.perf_counter() >= deadline:
            rows.append({"job": row["id"], "pass": False, "reason": "audit_budget"})
            break
        directory = output / row["id"]
        job = _bind_local_inputs(read_json(source / "raw" / row["id"] / "job.json"), source)
        observation, result = _launch(
            directory,
            job,
            source / "source_snapshot",
            config["physical"],
            min(config["physical"]["job_timeout_s"], deadline - time.perf_counter())
            if deadline
            else config["physical"]["job_timeout_s"],
        )
        expected = read_json(source / "raw" / row["id"] / "result.json")
        rows.append(
            {
                "job": row["id"],
                "pass": observation["status"] == Status.COMPLETED_VALID
                and result.get("logical_hash") == expected["logical_hash"],
            }
        )
    report = {
        "pass": bool(rows) and all(r["pass"] for r in rows),
        "rows": rows,
        "scope": config["evidence"]["replay"]
        + "; first measured repetition; independent of UUID/wall time",
    }
    write_json(output / "replay.json", report, exclusive=True)
    if output.is_relative_to(source):
        inventory_artifacts(source)
    return report


def analyze(output):
    from .analysis import analyze as implementation

    return implementation(output)


def _bind_local_inputs(job, root):
    """Relocate input addresses without changing scientific IDs, hashes or raw jobs."""
    job = dict(job)
    job["bundle"] = {
        **job["bundle"],
        "path": str(Path(root) / "preparation/instances" / f"{job['bundle_id']}.json"),
    }
    if job.get("model"):
        job["model"] = {
            **job["model"],
            "path": str(Path(root) / "preparation/models" / f"{job['family']}.json"),
        }
    return job
