"""Isolated frozen-source campaigns; P1-P5 dispatch and artifacts stay independent."""

from __future__ import annotations

import collections
import os
import sys
import time
import traceback
import zipfile
from dataclasses import asdict
from pathlib import Path

from trinity.qcd.audit import (
    ROOT,
    digest,
    inventory_artifacts,
    read_json,
    sha256,
    source_paths,
    stable_seed,
    supervised,
    utc_now,
    verify_artifacts,
    write_json,
)

from . import ARMS, PROTOCOL_VERSION
from .episode import execute_episode
from .generators import scenarios
from .models import Scenario
from .oracle import solve, verify_witness

PHASES = {
    "conformity": 3600,
    "training": 7200,
    "pilot": 14400,
    "confirmatory": 50400,
    "stress": 3600,
    "audit": 7200,
}


def default_config() -> dict:
    return {
        "schema_version": 1,
        "protocol_version": PROTOCOL_VERSION,
        "profile": "full",
        "master_seed": 20261111,
        "budget_s": 86400,
        "memory_bytes": 16 * 1024**3,
        "phase_budget_s": PHASES.copy(),
        "episode_timeout_s": 300,
        "node_budget": 10000,
        "ttl": 2,
        "time_repeats": 3,
        "warmups": 1,
        "train_seeds": 4,
        "validation_seeds": 2,
        "initializations": 3,
        "training_updates": 500,
        "pilot_seeds": 12,
        "stress_seeds": 2,
        "max_confirmatory_seeds": 600,
        "bootstrap_resamples": 10000,
        "power_simulations": 10000,
        "arms": list(ARMS),
        "modes": ["equal", "observed"],
        "run_stress": True,
        "replay_before_close": True,
    }


def validate_config(config: dict) -> dict:
    if config.get("schema_version") != 1 or config.get("protocol_version") != PROTOCOL_VERSION:
        raise ValueError("unsupported P6 schema/protocol")
    if config["profile"] not in ("full", "smoke"):
        raise ValueError("profile must be full or smoke")
    if set(config["arms"]) != set(ARMS) or config["modes"] != ["equal", "observed"]:
        raise ValueError("all five matched arms and both cost modes are mandatory")
    for key in (
        "budget_s",
        "memory_bytes",
        "episode_timeout_s",
        "node_budget",
        "ttl",
        "time_repeats",
        "train_seeds",
        "validation_seeds",
        "initializations",
        "training_updates",
        "pilot_seeds",
        "stress_seeds",
        "max_confirmatory_seeds",
        "bootstrap_resamples",
        "power_simulations",
    ):
        if (
            isinstance(config[key], bool)
            or not isinstance(config[key], (int, float))
            or config[key] <= 0
        ):
            raise ValueError(f"invalid positive limit {key}")
    if config["budget_s"] > 86400 or config["memory_bytes"] > 16 * 1024**3:
        raise ValueError("P6 exceeds approved 24-hour/16-GiB budget")
    if config["warmups"] != 1 or config["ttl"] != 2:
        raise ValueError("P6 requires one warmup and matched TTL=2")
    if config["profile"] == "full" and (
        config["pilot_seeds"] < 12
        or config["time_repeats"] < 3
        or config["bootstrap_resamples"] < 10000
    ):
        raise ValueError("full protocol minimum matrix/repetitions not met")
    if config["phase_budget_s"] != PHASES:
        raise ValueError("phase reservations must match the approved P6 protocol")
    return config


def load_config(path=None) -> dict:
    return validate_config(read_json(path) if path else default_config())


def describe(config: dict) -> dict:
    return {
        "protocol_version": PROTOCOL_VERSION,
        "profile": config["profile"],
        "pilot_worlds": 6 * config["pilot_seeds"],
        "pilot_scenarios": 36 * config["pilot_seeds"],
        "pilot_isolated_jobs": 360 * config["pilot_seeds"],
        "minimum_confirmatory_worlds": 180,
        "confirmation_conditional_on_pilot": True,
        "config_hash": digest(config),
        "config": config,
    }


def freeze_sources(output: Path, root: Path = ROOT) -> dict:
    import importlib.metadata
    import platform
    import subprocess

    paths = set(source_paths(root))
    # Full regression reads experiment scripts, reference manifests and publication assets.
    # Git enumerates relevant tracked AND untracked inputs without copying caches/results.
    listing = (
        subprocess.run(
            ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
            cwd=root,
            capture_output=True,
            check=True,
        )
        .stdout.decode("utf-8")
        .split("\0")
    )
    allowed = {"src", "tests", "experiments", "references", "publication", "docs", "notebooks"}
    for relative in listing:
        candidate = root / relative
        if relative and relative.split("/")[0] in allowed and candidate.is_file():
            if "__pycache__" not in candidate.parts and candidate.suffix not in (".pyc", ".log"):
                paths.add(candidate)
    if not (root / ".git").exists():
        # Regression may itself run inside a frozen tree; it has no Git metadata.
        for directory in allowed:
            for candidate in (root / directory).rglob("*"):
                if candidate.is_file() and "__pycache__" not in candidate.parts:
                    if candidate.suffix not in (".pyc", ".log"):
                        paths.add(candidate)
    for name in ("README.md", ".python-version", ".gitignore", ".gitattributes"):
        if (root / name).is_file():
            paths.add(root / name)
    baseline = root / "artifacts/baselines"
    if baseline.exists():
        paths.update(p for p in baseline.rglob("*") if p.is_file())
    snapshot = output / "source_snapshot"
    inventory = {}
    with zipfile.ZipFile(output / "sources.zip", "x", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(paths):
            relative = path.relative_to(root).as_posix()
            content = path.read_bytes()
            target = snapshot / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
            archive.writestr(relative, content)
            inventory[relative] = sha256(target)
    git = {}
    for key, args in (
        ("commit", ["rev-parse", "HEAD"]),
        ("status", ["status", "--short"]),
        ("patch", ["diff", "--binary"]),
    ):
        result = subprocess.run(
            ["git", *args],
            cwd=root,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
        git[key] = result.stdout if result.returncode == 0 else None
    (output / "working-tree.patch").write_text(git.pop("patch") or "", encoding="utf-8")
    versions = {}
    for name in ("numpy", "scipy", "pytest", "psutil", "matplotlib"):
        versions[name] = importlib.metadata.version(name)
    record = {
        "created_utc": utc_now(),
        "python": sys.version,
        "executable": sys.executable,
        "platform": platform.platform(),
        "cpu": platform.processor(),
        "logical_cpus": os.cpu_count(),
        "versions": versions,
        "git": git,
        "sources": inventory,
        "source_hash": digest(inventory),
        "archive_sha256": sha256(output / "sources.zip"),
        "numeric_precision": "float64/complex128",
        "source_kind": "classical_simulation",
        "rss_sampling_s": 0.025,
        "concurrent_measured_jobs": 1,
        "numerical_threads": 1,
    }
    write_json(output / "provenance.json", record, exclusive=True)
    (output / "protocol.md").write_bytes((root / "experiments/p6/protocol.md").read_bytes())
    return record


def verify_sources(output: Path) -> bool:
    record = read_json(output / "provenance.json")
    if sha256(output / "sources.zip") != record["archive_sha256"]:
        return False
    return all(
        (output / "source_snapshot" / p).is_file()
        and sha256(output / "source_snapshot" / p) == expected
        for p, expected in record["sources"].items()
    )


def verify(output, *, snapshot=ROOT, memory_bytes=16 * 1024**3, timeout_s=3600) -> dict:
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    command = [
        sys.executable,
        "-m",
        "pytest",
        str(Path(snapshot) / "tests"),
        "-q",
        "-p",
        "no:cacheprovider",
        f"--junitxml={output / 'junit.xml'}",
    ]
    result = supervised(
        command, output, timeout_s=timeout_s, memory_bytes=memory_bytes, cwd=Path(snapshot)
    )
    certificate = {
        "pass": result["exit_code"] == 0,
        "supervisor": result,
        "command": command,
        "scope": "full_repository_regression_including_p6",
    }
    write_json(output / "certificate.json", certificate, exclusive=True)
    return certificate


def worker(job_file, output) -> int:
    job = read_json(job_file)
    output = Path(output)
    try:
        config = job["config"]
        if job["kind"] == "training":
            from .training import train

            train(config, output / "training")
            return 0
        scenario = Scenario.from_dict(job["scenario"])
        models = job["models"]
        rows = []
        hashes = []
        for repeat in range(-config["warmups"], config["time_repeats"]):
            row, events = execute_episode(scenario, job["arm"], models, config, job["mode"])
            row.update(
                job["scientific"],
                run_id=f"{job['job_id']}:r{repeat}",
                warmup=repeat < 0,
                time_repeat=repeat,
            )
            hashes.append(row["logical_hash"])
            name = f"events_{repeat}.jsonl"
            with (output / name).open("x", encoding="utf-8") as stream:
                from trinity.qcd.audit import canonical

                for event in events:
                    stream.write(canonical(event).decode("utf-8") + "\n")
            row["events_artifact"] = name
            rows.append(row)
            if row["incident"]:
                write_json(output / "incident.json", {"reason": row["incident"]}, exclusive=True)
                break
        deterministic = len(set(hashes)) == 1
        write_json(
            output / "result.json", {"rows": rows, "deterministic": deterministic}, exclusive=True
        )
        return 0 if deterministic and not any(r["incident"] for r in rows) else 3
    except Exception as error:
        traceback.print_exc()
        write_json(
            output / "error.json",
            {"type": type(error).__name__, "message": str(error)},
            exclusive=True,
        )
        return 1


def _jobs(config: dict, phase: str, count: int, models: dict, source_hash: str):
    for scenario in scenarios(phase, count, master=config["master_seed"]):
        oracle = solve(scenario)
        if oracle.status == "solvable" and not verify_witness(scenario, oracle):
            raise RuntimeError(f"invalid oracle witness: {scenario.scenario_id}")
        order = list(ARMS)
        offset = stable_seed(scenario.scenario_id) % len(order)
        order = order[offset:] + order[:offset]
        for mode in config["modes"]:
            for arm in order:
                job_id = f"{phase}-{digest([scenario.scenario_id, arm, mode])[:20]}"
                scientific = {
                    "phase": phase,
                    "scenario_id": scenario.scenario_id,
                    "arm_id": arm,
                    "world_seed": scenario.world_seed,
                    "independent_unit_id": scenario.independent_unit_id,
                    "family": scenario.family,
                    "spatial_stratum": scenario.spatial_stratum,
                    "scale": scenario.scale,
                    "horizon": scenario.horizon,
                    "mode": mode,
                    "oracle_status": oracle.status,
                    "source_hash": source_hash,
                    "episode_id": scenario.scenario_id,
                }
                yield {
                    "kind": "episode",
                    "job_id": job_id,
                    "phase": phase,
                    "arm": arm,
                    "mode": mode,
                    "scenario": scenario.to_dict(),
                    "oracle": asdict(oracle),
                    "scientific": scientific,
                    "config": config,
                    "models": models,
                }


def _catalog(output: Path, jobs: list[dict], phase: str) -> None:
    from trinity.qcd.audit import canonical

    for filename, key in (("scenario_catalog", "scenario"), ("oracle_results", "oracle")):
        path = output / f"{filename}_{phase}.jsonl"
        if path.exists():
            continue
        seen = set()
        with path.open("x", encoding="utf-8") as stream:
            for job in jobs:
                identity = job["scientific"]["scenario_id"]
                if identity not in seen:
                    stream.write(canonical(job[key]).decode("utf-8") + "\n")
                    seen.add(identity)


def run(config: dict, output, *, resume=False) -> dict:
    # Episode/training children must not import the statistical stack merely
    # to dispatch a worker. It inflates process startup and measured RSS.
    from .analysis import analyze, power_gate

    output = Path(output).resolve()
    validate_config(config)
    session = time.perf_counter()
    if resume:
        manifest = read_json(output / "manifest.json")
        if digest(config) != manifest["config_hash"] or not verify_sources(output):
            raise ValueError("resume differs from frozen configuration/sources")
        if manifest["status"] in ("complete", "exploratory_complete"):
            return manifest
        if manifest["status"].startswith("blocked"):
            raise ValueError("blocked scientific campaign requires a new version/run")
        import psutil

        pid = manifest.get("runner_pid")
        if pid and pid != os.getpid() and psutil.pid_exists(pid):
            try:
                args = psutil.Process(pid).cmdline()
                if "trinity.p6" in args and any(str(output) == part for part in args):
                    raise ValueError("the campaign supervisor is still running")
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        for job in manifest["jobs"].values():
            if job["status"] == "running":
                job.update(status="interrupted", reason="supervisor_interrupted_no_retry")
        manifest["history"].append(
            {"event": "resume", "at": utc_now(), "previous_status": manifest["status"]}
        )
    else:
        output.mkdir(parents=True, exist_ok=False)
        write_json(output / "config.json", config, exclusive=True)
        provenance = freeze_sources(output)
        manifest = {
            "schema_version": 1,
            "protocol_version": PROTOCOL_VERSION,
            "created_utc": utc_now(),
            "config_hash": digest(config),
            "source_hash": provenance["source_hash"],
            "status": "running",
            "spent_s": 0.0,
            "phases": {},
            "jobs": {},
            "history": [],
        }
        write_json(output / "manifest.json", manifest, exclusive=True)
    base_spent = manifest["spent_s"]

    def checkpoint():
        manifest["spent_s"] = base_spent + time.perf_counter() - session
        manifest["runner_pid"] = os.getpid()
        write_json(output / "manifest.json", manifest)

    def available(phase):
        elapsed = base_spent + time.perf_counter() - session
        reserve = config["phase_budget_s"]["audit"] if phase != "audit" else 0
        global_remaining = config["budget_s"] - reserve - elapsed
        names = list(PHASES)
        admitted = sum(PHASES[p] for p in names[: names.index(phase) + 1])
        return min(global_remaining, admitted - elapsed)

    snapshot = output / "source_snapshot"
    if "conformity" not in manifest["phases"]:
        certificate = verify(
            output / "conformity",
            snapshot=snapshot,
            timeout_s=max(1, available("conformity")),
            memory_bytes=config["memory_bytes"],
        )
        manifest["phases"]["conformity"] = certificate
        checkpoint()
        if not certificate["pass"]:
            manifest["status"] = "blocked_conformity"
            checkpoint()
            inventory_artifacts(output)
            return manifest
    if "training" not in manifest["phases"]:
        directory = output / "training_attempt"
        directory.mkdir(exist_ok=False)
        write_json(directory / "job.json", {"kind": "training", "config": config}, exclusive=True)
        supervisor = supervised(
            [
                sys.executable,
                "-m",
                "trinity.p6",
                "_worker",
                "--job",
                str(directory / "job.json"),
                "--output",
                str(directory),
            ],
            directory,
            timeout_s=max(1, available("training")),
            memory_bytes=config["memory_bytes"],
            cwd=snapshot,
        )
        manifest["phases"]["training"] = supervisor
        checkpoint()
        if supervisor["exit_code"] != 0:
            manifest["status"] = "blocked_training"
            checkpoint()
            inventory_artifacts(output)
            return manifest
    models = read_json(output / "training_attempt/training/models.json")
    for phase in ("pilot", "confirmatory", "stress"):
        if phase in manifest["phases"]:
            continue
        if phase == "confirmatory":
            pilot_rows = []
            for job in manifest["jobs"].values():
                if job["phase"] == "pilot" and job.get("result"):
                    pilot_rows.extend(read_json(output / job["result"])["rows"])
            if (output / "power_gate.json").exists():
                gate = read_json(output / "power_gate.json")
            else:
                gate = power_gate(pilot_rows, config, max(0, available(phase)))
                if manifest["phases"].get("pilot", {}).get("status") != "complete":
                    gate = {"pass": False, "reason": "incomplete_pilot_coverage"}
                if config["profile"] != "full":
                    gate = {"pass": False, "reason": "development_profile_not_confirmatory"}
            manifest["power_gate"] = gate
            if (output / "power_gate.json").exists():
                if read_json(output / "power_gate.json") != gate:
                    raise ValueError("resume would change the frozen power decision")
            else:
                write_json(output / "power_gate.json", gate, exclusive=True)
            if not gate["pass"]:
                manifest["phases"][phase] = {"status": "not_run", **gate}
                checkpoint()
                continue
            count = gate["confirmatory_seeds"]
            freeze = {
                "config_hash": digest(config),
                "source_hash": manifest["source_hash"],
                "models_hash": digest(models),
                "seeds_per_family": count,
                "family_weights": {f"F{i}": 0.2 for i in range(1, 6)},
                "sub_stratum_weight": 1 / 6,
                "delta": 0.05,
                "guard_ratio": 1.25,
                "gate": gate,
                "created_utc": utc_now(),
            }
            if (output / "confirmatory_freeze.json").exists():
                prior = read_json(output / "confirmatory_freeze.json")
                if any(prior[k] != freeze[k] for k in freeze if k != "created_utc"):
                    raise ValueError("confirmatory freeze changed")
            else:
                write_json(output / "confirmatory_freeze.json", freeze, exclusive=True)
        else:
            count = config[f"{phase}_seeds"]
        if phase == "stress" and not config["run_stress"]:
            manifest["phases"][phase] = {"status": "not_run", "reason": "disabled"}
            continue
        plan_file = output / f"plan_{phase}.json"
        if plan_file.exists():
            jobs = read_json(plan_file)["jobs"]
        else:
            jobs = list(_jobs(config, phase, count, models, manifest["source_hash"]))
            write_json(plan_file, {"jobs": jobs}, exclusive=True)
            _catalog(output, jobs, phase)
        for job in jobs:
            manifest["jobs"].setdefault(
                job["job_id"],
                {"phase": phase, "status": "planned", "scientific": job["scientific"]},
            )
        checkpoint()
        durations = []
        for index, job in enumerate(jobs):
            state = manifest["jobs"][job["job_id"]]
            if state["status"] != "planned":
                continue
            # Admission reserves an entire remaining paired block, including process startup.
            estimate = max(durations[-20:], default=1.0) * 1.5 * len(ARMS)
            if available(phase) < estimate:
                state.update(status="not_run", reason="phase_or_global_budget")
                continue
            directory = output / "raw" / job["job_id"] / "attempt_0"
            directory.mkdir(parents=True, exist_ok=False)
            write_json(directory / "job.json", job, exclusive=True)
            state.update(status="running", attempt=0)
            checkpoint()
            supervisor = supervised(
                [
                    sys.executable,
                    "-m",
                    "trinity.p6",
                    "_worker",
                    "--job",
                    str(directory / "job.json"),
                    "--output",
                    str(directory),
                ],
                directory,
                timeout_s=min(
                    max(1, available(phase)),
                    config["episode_timeout_s"] * (config["time_repeats"] + config["warmups"]) + 30,
                ),
                memory_bytes=config["memory_bytes"],
                cwd=snapshot,
            )
            durations.append(supervisor["wall_time_s"])
            result_file = directory / "result.json"
            state.update(
                status="completed" if supervisor["exit_code"] == 0 else "failed",
                supervisor=supervisor,
                reason=supervisor.get("termination_reason"),
            )
            if result_file.exists():
                result = read_json(result_file)
                for row in result["rows"]:
                    row["peak_rss_mib"] = supervisor["peak_rss_bytes"] / 1024**2
                    row["rss_scope"] = "isolated_arm_process_including_warmup"
                    row["rss_sampling_ms"] = 25
                    row["supervisor_s"] = (
                        supervisor["wall_time_s"] if row["time_repeat"] == 0 else 0
                    )
                write_json(directory / "measured.json", result, exclusive=True)
                state["result"] = (directory / "measured.json").relative_to(output).as_posix()
                if not result["deterministic"] or any(r["incident"] for r in result["rows"]):
                    manifest["status"] = "blocked_scientific_incident"
                    checkpoint()
                    analyze(output)
                    inventory_artifacts(output)
                    return manifest
            if supervisor.get("termination_reason") == "memory_limit":
                manifest["status"] = "blocked_resource_limit"
                checkpoint()
                inventory_artifacts(output)
                return manifest
            if index % 20 == 0:
                print(
                    f"P6 {phase}: {index + 1}/{len(jobs)}; elapsed "
                    f"{base_spent + time.perf_counter() - session:.1f}s",
                    flush=True,
                )
            checkpoint()
        manifest["phases"][phase] = {
            "status": "complete"
            if all(manifest["jobs"][j["job_id"]]["status"] == "completed" for j in jobs)
            else "incomplete",
            "counts": dict(
                collections.Counter(manifest["jobs"][j["job_id"]]["status"] for j in jobs)
            ),
        }
        checkpoint()
    manifest["status"] = "auditing"
    checkpoint()
    if config["replay_before_close"] and "reproduction" not in manifest:
        attempt = len(manifest["history"])
        manifest["reproduction"] = reproduce(
            output, output / f"audit/reproduction_{attempt}", budget_s=max(0, available("audit"))
        )
        if not manifest["reproduction"]["pass"]:
            manifest["status"] = "blocked_reproduction"
            checkpoint()
            inventory_artifacts(output)
            return manifest
    all_complete = all(j["status"] == "completed" for j in manifest["jobs"].values())
    manifest["status"] = (
        ("complete" if manifest.get("power_gate", {}).get("pass") else "exploratory_complete")
        if all_complete
        else "incomplete"
    )
    checkpoint()
    from .reporting import report

    materialize_evidence(output, manifest)
    report(output)
    checkpoint()
    inventory_artifacts(output)
    return manifest


def reproduce(run, output, job_id=None, *, budget_s=None) -> dict:
    run, output = Path(run).resolve(), Path(output).resolve()
    output.mkdir(parents=True, exist_ok=False)
    if not verify_sources(run):
        raise ValueError("frozen sources corrupted")
    manifest = read_json(run / "manifest.json")
    config = read_json(run / "config.json")
    selected = []
    for identity, job in manifest["jobs"].items():
        scientific = job["scientific"]
        # Preselected pilot world 0 from each family, across all six nested scenarios/arms/modes.
        if job["status"] == "completed" and (
            identity == job_id
            if job_id
            else scientific["phase"] == "pilot"
            and scientific["independent_unit_id"].endswith(":w0000")
        ):
            selected.append((identity, job))
    if not selected:
        raise ValueError("no completed preselected jobs to replay")
    differences = []
    started = time.perf_counter()
    for identity, job in selected:
        remaining = (
            budget_s - (time.perf_counter() - started) if budget_s is not None else float("inf")
        )
        if remaining < 1:
            differences.append(f"audit_budget_exhausted:{identity}")
            break
        original = run / job["result"]
        frozen_job = read_json(original.parent / "job.json")
        # Temporal repetitions are redundant for deterministic scientific replay.
        frozen_job["config"] = {**config, "time_repeats": 1, "warmups": 1}
        directory = output / identity
        directory.mkdir()
        write_json(directory / "job.json", frozen_job, exclusive=True)
        supervisor = supervised(
            [
                sys.executable,
                "-m",
                "trinity.p6",
                "_worker",
                "--job",
                str(directory / "job.json"),
                "--output",
                str(directory),
            ],
            directory,
            timeout_s=min(config["episode_timeout_s"] * 2 + 30, remaining),
            memory_bytes=config["memory_bytes"],
            cwd=run / "source_snapshot",
        )
        replay = directory / "result.json"
        expected = next(
            r["logical_hash"] for r in read_json(original)["rows"] if r["time_repeat"] == 0
        )
        actual = read_json(replay)["rows"] if replay.exists() else []
        if (
            supervisor["exit_code"]
            or not actual
            or any(r["logical_hash"] != expected for r in actual)
        ):
            differences.append(identity)
    result = {
        "pass": not differences,
        "jobs": len(selected),
        "differences": differences,
        "scope": "preselected_world_0_per_family_all_six_substrata_and_all_arms_and_modes",
    }
    write_json(output / "reproduction.json", result, exclusive=True)
    return result


def materialize_evidence(output: Path, manifest: dict) -> None:
    """Root-level protocol artifacts; raw attempt files remain the authoritative evidence."""
    import json

    from trinity.qcd.audit import canonical

    for prefix in ("scenario_catalog", "oracle_results"):
        with (output / f"{prefix}.jsonl").open("w", encoding="utf-8") as stream:
            for phase in ("pilot", "confirmatory", "stress"):
                source = output / f"{prefix}_{phase}.jsonl"
                if source.exists():
                    stream.write(source.read_text(encoding="utf-8"))
    with (output / "events.jsonl").open("w", encoding="utf-8") as stream:
        for job in manifest["jobs"].values():
            if not job.get("result"):
                continue
            result_path = output / job["result"]
            for row in read_json(result_path)["rows"]:
                for line in (
                    (result_path.parent / row["events_artifact"])
                    .read_text(encoding="utf-8")
                    .splitlines()
                ):
                    stream.write(
                        canonical(
                            {
                                "run_id": row["run_id"],
                                "warmup": row["warmup"],
                                "time_repeat": row["time_repeat"],
                                **json.loads(line),
                            }
                        ).decode("utf-8")
                        + "\n"
                    )


def audit(run) -> dict:
    output = Path(run)
    artifacts = verify_artifacts(output)
    sources = verify_sources(output)
    result = {
        "pass": artifacts["pass"] and sources,
        "artifacts": artifacts,
        "sources_match": sources,
    }
    return result
