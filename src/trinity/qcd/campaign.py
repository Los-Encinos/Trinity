"""Frozen-source, resumable campaign execution with explicit coverage and budgets."""

from __future__ import annotations

import collections
import os
import sys
import traceback
import zipfile
from pathlib import Path

from .audit import (
    ROOT,
    digest,
    inventory_artifacts,
    provenance,
    read_json,
    supervised,
    utc_now,
    verify_artifacts,
    write_json,
)


def default_config():
    return {
        "schema_version": 1,
        "protocol_version": "0.2.0",
        "profile": "full",
        "source_kind": "classical_simulation",
        "master_seed": 20261110,
        "budget_s": 86400,
        "memory_bytes": 16 * 1024**3,
        "phase_budget_s": {"P1": 7200, "P2": 21600, "P3": 7200, "P4": 18000, "P5": 25200},
        "verification_budget_s": 3600,
        "audit_budget_s": 3600,
        "timeout_s": 300,
        "training_timeout_s": 900,
        "p1": {"beta_points": 9, "phase_points": 25, "shots": [128, 1024, 8192]},
        "p2": {"datasets": 10, "initializations": 5, "updates": 500},
        "p3": {"trajectories": 30, "episodes": 256},
        "p4": {"families": 10, "requests": 20, "max_nodes": 10000},
        "p5": {"sizes": [7, 15, 31, 63], "repetitions": 5, "maxiter": 2000},
    }


def load_config(path=None):
    config = default_config() if path is None else read_json(path)
    if config.get("schema_version") != 1:
        raise ValueError("unsupported campaign schema")
    if config["budget_s"] <= 0 or config["memory_bytes"] <= 0:
        raise ValueError("invalid resource budget")
    if config["budget_s"] > 86400 or config["memory_bytes"] > 16 * 1024**3:
        raise ValueError("configuration exceeds the approved 24-hour / 16-GiB budget")
    return config


def job_plan(config):
    from . import learning_experiments, poisson_experiments, systems_experiments

    jobs = [
        *learning_experiments.jobs(config),
        *systems_experiments.jobs(config),
        *poisson_experiments.jobs(config),
    ]
    seen = set()
    for job in jobs:
        identifier = job["job_id"]
        if identifier in seen or not identifier or any(c in identifier for c in "/\\:"):
            raise ValueError(f"invalid or duplicate job identifier: {identifier}")
        seen.add(identifier)
        job.setdefault("block_id", identifier)
        job.setdefault("measurement_role", "measurement")
        job["campaign_config_hash"] = digest(config)
        job["master_seed"] = config["master_seed"]
    return sorted(jobs, key=lambda job: job["problem_id"])


def describe(config):
    jobs = job_plan(config)
    return {
        "config": config,
        "config_hash": digest(config),
        "jobs": jobs,
        "counts": dict(collections.Counter(job["problem_id"] for job in jobs)),
        "note": "A plan is not evidence of execution. Every job receives a coverage status.",
    }


def verify(output, timeout_s=3600, memory_bytes=16 * 1024**3):
    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=False)
    tests = sorted(str(p) for p in (ROOT / "tests").glob("test_qcd_*.py"))
    tests.extend(
        str(ROOT / "tests" / name)
        for name in (
            "test_geometry.py",
            "test_structure.py",
            "test_recursion.py",
            "test_quantum.py",
        )
    )
    command = [
        sys.executable,
        "-m",
        "pytest",
        *tests,
        "-q",
        "-p",
        "no:cacheprovider",
        f"--junitxml={output / 'junit.xml'}",
    ]
    result = supervised(command, output, timeout_s=timeout_s, memory_bytes=memory_bytes)
    certificate = {
        "created_utc": utc_now(),
        "pass": result["exit_code"] == 0,
        "tests": tests,
        "supervisor": result,
        "scope": "QCD conformance/integration and historical mathematical regressions",
    }
    write_json(output / "certificate.json", certificate, exclusive=True)
    return certificate


def extract_sources(archive_path, destination):
    destination = Path(destination).resolve()
    destination.mkdir(parents=True, exist_ok=False)
    with zipfile.ZipFile(archive_path) as archive:
        for member in archive.infolist():
            target = (destination / member.filename).resolve()
            if not target.is_relative_to(destination):
                raise ValueError("source archive escapes its destination")
        archive.extractall(destination)


def worker(job_path, output):
    """Only this function runs inside the frozen-source experiment process."""
    output = Path(output)
    job = read_json(job_path)
    try:
        if job["problem_id"] in {"P1", "P2"}:
            from .learning_experiments import run_job
        elif job["problem_id"] in {"P3", "P4"}:
            from .systems_experiments import run_job
        else:
            from .poisson_experiments import run_job
        scientific = run_job(job, output)
        write_json(output / "scientific.json", scientific, exclusive=True)
        return 0
    except Exception as exc:
        write_json(
            output / "exception.json",
            {"type": type(exc).__name__, "message": str(exc), "traceback": traceback.format_exc()},
            exclusive=True,
        )
        traceback.print_exc()
        return 1


def _flatten_scientific(job, scientific, supervisor):
    rows = scientific.get("variant_rows") or [scientific]
    result = []
    shared = len(rows) > 1
    for item in rows:
        row = {**job, **item}
        row.setdefault("variant_id", job.get("arm", "unspecified"))
        row.setdefault("control_id", None)
        row.setdefault("independent_unit_id", job["job_id"])
        row.setdefault("validity_status", "pass")
        row.setdefault("attempts_total", 1)
        row.setdefault("failures_total", 0)
        row.setdefault("shots_total", None)
        for key in (
            "gate_count",
            "depth",
            "ancillas",
            "messages_total",
            "bytes_logical",
            "cache_hit_rate",
        ):
            row.setdefault(key, None)
        row["job_wall_time_s"] = supervisor["wall_time_s"]
        row["job_peak_rss_bytes"] = supervisor["peak_rss_bytes"]
        row["peak_rss_bytes"] = None if shared else supervisor["peak_rss_bytes"]
        row["resource_scope"] = "shared_paired_job" if shared else "isolated_job"
        row.setdefault("wall_time_s", supervisor["wall_time_s"])
        row["artifact_directory"] = f"raw/{job['job_id']}"
        row["config_hash"] = digest(job)
        row["source_kind"] = "classical_simulation"
        result.append(row)
    return result


def run(config, output, *, resume=False, progress=True):
    output = Path(output).resolve()
    if resume:
        manifest = read_json(output / "manifest.json")
        if digest(config) != manifest["config_hash"]:
            raise ValueError("resume configuration differs from frozen configuration")
        jobs = read_json(output / "plan.json")["jobs"]
        if not read_json(output / "conformity/certificate.json")["pass"]:
            raise ValueError("conformance gate failed")
    else:
        output.mkdir(parents=True, exist_ok=False)
        write_json(output / "config.json", config, exclusive=True)
        plan = describe(config)
        jobs = plan["jobs"]
        write_json(output / "plan.json", plan, exclusive=True)
        certificate = verify(
            output / "conformity", config["verification_budget_s"], config["memory_bytes"]
        )
        provenance(output)
        extract_sources(output / "sources.zip", output / "snapshot")
        manifest = {
            "schema_version": 1,
            "created_utc": utc_now(),
            "config_hash": digest(config),
            "profile": config["profile"],
            "config": config,
            "conformity_pass": certificate["pass"],
            "status": "running",
            "verification_wall_s": certificate["supervisor"]["wall_time_s"],
            "jobs": {job["job_id"]: {"status": "planned"} for job in jobs},
        }
        write_json(output / "manifest.json", manifest)
        if not certificate["pass"]:
            manifest["status"] = "blocked_conformity"
            for value in manifest["jobs"].values():
                value.update(status="not_run", reason="conformity_gate_failed")
            write_json(output / "manifest.json", manifest)
            inventory_artifacts(output)
            return manifest
    spent = collections.defaultdict(float)
    durations = collections.defaultdict(list)
    for job in jobs:
        status = manifest["jobs"][job["job_id"]]
        if "wall_time_s" in status:
            spent[job["problem_id"]] += status["wall_time_s"]
            durations[job["problem_id"]].append(status["wall_time_s"])
    blocks = collections.OrderedDict()
    for job in jobs:
        blocks.setdefault((job["problem_id"], job["block_id"]), []).append(job)
    manifest["runner_pid"] = os.getpid()
    manifest["status"] = "running"
    processed = sum(
        v["status"] in {"completed", "failed", "interrupted"} for v in manifest["jobs"].values()
    )
    for (problem, _), block in blocks.items():
        pending = [
            job
            for job in block
            if manifest["jobs"][job["job_id"]]["status"]
            not in {"completed", "failed", "interrupted"}
        ]
        if not pending:
            continue
        # Pilot timings change only admission, never case order or scientific configuration.
        timeout = config["training_timeout_s"] if problem == "P2" else config["timeout_s"]
        estimate = max(durations[problem][-20:], default=min(timeout, 30)) * 2 * len(pending)
        elapsed = sum(spent.values()) + manifest["verification_wall_s"]
        remaining_global = config["budget_s"] - config["audit_budget_s"] - elapsed
        earlier = [p for p in ("P1", "P2", "P3", "P4", "P5") if p < problem]
        carried = sum(max(0, config["phase_budget_s"][p] - spent[p]) for p in earlier)
        remaining_phase = config["phase_budget_s"][problem] + carried - spent[problem]
        if min(remaining_global, remaining_phase) < estimate:
            for job in pending:
                manifest["jobs"][job["job_id"]] = {
                    "status": "not_run",
                    "reason": "budget_block_admission",
                    "estimated_block_s": estimate,
                }
            write_json(output / "manifest.json", manifest)
            continue
        for job in pending:
            identifier = job["job_id"]
            destination = output / "raw" / identifier
            if destination.exists():
                # Preserve a partial attempt; do not silently replace it with a favorable rerun.
                manifest["jobs"][identifier] = {
                    "status": "interrupted",
                    "reason": "partial_attempt_preserved",
                }
                continue
            destination.mkdir(parents=True)
            write_json(destination / "job.json", job, exclusive=True)
            manifest["jobs"][identifier] = {"status": "running", "started_utc": utc_now()}
            write_json(output / "manifest.json", manifest)
            available = (
                config["budget_s"]
                - config["audit_budget_s"]
                - (sum(spent.values()) + manifest["verification_wall_s"])
            )
            command = [
                sys.executable,
                "-m",
                "trinity.qcd",
                "_worker",
                "--job",
                str(destination / "job.json"),
                "--output",
                str(destination),
            ]
            supervisor = supervised(
                command,
                destination,
                timeout_s=min(timeout, available),
                memory_bytes=config["memory_bytes"],
                cwd=output / "snapshot",
            )
            spent[problem] += supervisor["wall_time_s"]
            durations[problem].append(supervisor["wall_time_s"])
            succeeded = supervisor["exit_code"] == 0 and (destination / "scientific.json").exists()
            if succeeded:
                scientific = read_json(destination / "scientific.json")
                rows = _flatten_scientific(job, scientific, supervisor)
                write_json(destination / "rows.json", rows, exclusive=True)
            status = {
                "status": "completed" if succeeded else "failed",
                "wall_time_s": supervisor["wall_time_s"],
                "finished_utc": utc_now(),
                "reason": supervisor["termination_reason"],
                "exit_code": supervisor["exit_code"],
            }
            manifest["jobs"][identifier] = status
            manifest["spent_s"] = dict(spent)
            write_json(output / "manifest.json", manifest)
            processed += 1
            if progress:
                print(
                    f"[{processed}/{len(jobs)}] {identifier}: {status['status']} "
                    f"({supervisor['wall_time_s']:.2f}s)",
                    flush=True,
                )
    manifest["finished_utc"] = utc_now()
    counts = collections.Counter(item["status"] for item in manifest["jobs"].values())
    manifest["coverage_counts"] = dict(counts)
    manifest["status"] = "complete" if counts.get("completed", 0) == len(jobs) else "partial"
    manifest["spent_s"] = dict(spent)
    write_json(output / "manifest.json", manifest)
    inventory_artifacts(output)
    return manifest


def reproduce(source, output, job_id=None):
    """Replay frozen code on saved deterministic inputs/config; preserve original artifacts."""
    source, output = Path(source).resolve(), Path(output).resolve()
    integrity = verify_artifacts(source)
    if not integrity["pass"]:
        raise ValueError(f"source artifacts failed integrity: {integrity['errors'][:3]}")
    output.mkdir(parents=True, exist_ok=False)
    extract_sources(source / "sources.zip", output / "snapshot")
    plan = read_json(source / "plan.json")
    requested = None if job_id is None else {job_id} if isinstance(job_id, str) else set(job_id)
    selected = [job for job in plan["jobs"] if requested is None or job["job_id"] in requested]
    if requested is not None and requested != {job["job_id"] for job in selected}:
        raise ValueError("unknown job")
    if not selected:
        raise ValueError("unknown job")
    results = []
    for job in selected:
        old = source / "raw" / job["job_id"]
        if not (old / "scientific.json").exists():
            results.append({"job_id": job["job_id"], "status": "not_originally_completed"})
            continue
        target = output / "raw" / job["job_id"]
        target.mkdir(parents=True)
        write_json(target / "job.json", job)
        limits = plan["config"]
        measured = supervised(
            [
                sys.executable,
                "-m",
                "trinity.qcd",
                "_worker",
                "--job",
                str(target / "job.json"),
                "--output",
                str(target),
            ],
            target,
            timeout_s=limits["training_timeout_s"],
            memory_bytes=limits["memory_bytes"],
            cwd=output / "snapshot",
        )
        comparison = {"job_id": job["job_id"], "exit_code": measured["exit_code"]}
        if measured["exit_code"] == 0:
            comparison.update(
                compare_scientific(
                    read_json(old / "scientific.json"), read_json(target / "scientific.json")
                )
            )
        else:
            comparison.update(pass_numeric=False, reason="replay_process_failed")
        results.append(comparison)
    report = {
        "source": str(source),
        "created_utc": utc_now(),
        "results": results,
        "timing_equality_required": False,
        "pass": all(r.get("pass_numeric", False) for r in results),
    }
    write_json(output / "reproduction.json", report)
    inventory_artifacts(output)
    return report


def compare_scientific(left, right):
    """Compare deterministic scientific summaries, excluding measured runtime fields."""
    import numpy as np

    differences = []
    measured_tokens = ("time", "elapsed", "latency", "rss")

    def visit(a, b, path=""):
        if isinstance(a, dict):
            for key in a:
                if (
                    any(token in key for token in measured_tokens)
                    or key.endswith("_s")
                    or key in {"output_dir", "path", "created_utc", "finished_utc"}
                ):
                    continue
                if key not in b:
                    differences.append(path + key)
                else:
                    visit(a[key], b[key], path + key + ".")
        elif isinstance(a, list):
            if not isinstance(b, list) or len(a) != len(b):
                differences.append(path)
            else:
                for i, (aa, bb) in enumerate(zip(a, b, strict=True)):
                    visit(aa, bb, path + str(i) + ".")
        elif isinstance(a, (int, float)) and not isinstance(a, bool):
            if not isinstance(b, (int, float)) or not np.isclose(a, b, rtol=1e-9, atol=1e-10):
                differences.append(path)
        elif a != b:
            differences.append(path)

    visit(left, right)
    return {
        "pass_numeric": not differences,
        "differences": differences,
        "relative_tolerance": 1e-9,
        "absolute_tolerance": 1e-10,
    }
