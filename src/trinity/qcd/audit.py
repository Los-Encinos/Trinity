"""Portable provenance, immutable raw artifacts and measured resource accounting."""

from __future__ import annotations

import hashlib
import importlib.metadata
import json
import math
import os
import platform
import subprocess
import sys
import time
import zipfile
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]


def utc_now():
    return datetime.now(UTC).isoformat()


def json_value(value):
    """Strict JSON: undefined numeric quantities are null, never nonstandard NaN."""
    if isinstance(value, np.ndarray):
        return json_value(value.tolist())
    if isinstance(value, np.generic):
        return json_value(value.item())
    if isinstance(value, complex):
        return [value.real, value.imag]
    if isinstance(value, float) and not math.isfinite(value):
        return None
    if isinstance(value, dict):
        return {str(key): json_value(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [json_value(item) for item in value]
    if isinstance(value, Path):
        return value.as_posix()
    return value


def canonical(value):
    return json.dumps(
        json_value(value),
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def sha256(path):
    hasher = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            hasher.update(block)
    return hasher.hexdigest()


def write_json(path, value, *, exclusive=False):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if exclusive:
        with path.open("x", encoding="utf-8") as stream:
            json.dump(json_value(value), stream, indent=2, ensure_ascii=False, allow_nan=False)
            stream.write("\n")
    else:
        temporary = path.with_suffix(path.suffix + ".tmp")
        temporary.write_text(
            json.dumps(json_value(value), indent=2, ensure_ascii=False, allow_nan=False) + "\n",
            encoding="utf-8",
        )
        # Windows readers and sync/indexing services can briefly deny replacement.
        # Retain atomic replacement and propagate persistent failures.
        for attempt in range(9):
            try:
                temporary.replace(path)
                break
            except PermissionError:
                if attempt == 8:
                    raise
                time.sleep(min(0.025 * 2**attempt, 0.5))


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def stable_seed(*identifiers, master=20261110):
    """Seeds do not depend on job ordering, selected arms or Python hash randomization."""
    return int.from_bytes(hashlib.sha256(canonical([master, *identifiers])).digest()[:8], "little")


def source_paths(root=ROOT):
    paths = set()
    for name in ("src", "tests", "experiments/qcd"):
        base = root / name
        if base.exists():
            for path in base.rglob("*"):
                if path.is_file() and path.suffix in {".py", ".json", ".yaml", ".md", ".yml"}:
                    paths.add(path)
    for name in (
        "pyproject.toml",
        "uv.lock",
        "AGENTS.md",
        "experiments/Trinity_QCD_Plan_Experimental_Exploratorio_v0.1.0.md",
    ):
        if (root / name).is_file():
            paths.add(root / name)
    reference = root / "publication/qcd/v0.3.0"
    if reference.exists():
        paths.update(
            path
            for path in reference.iterdir()
            if path.suffix in {".py", ".json", ".md"} and path.is_file()
        )
    attachment = root / ".codex-attachments/b43428c0-42ac-46c9-8a3c-5f5cbcc7c5cd"
    if attachment.exists():
        paths.update(
            path
            for path in attachment.rglob("*")
            if path.is_file() and path.suffix.lower() in {".pdf", ".md"}
        )
    return sorted(paths)


def source_inventory(root=ROOT):
    return {path.relative_to(root).as_posix(): sha256(path) for path in source_paths(root)}


def provenance(output, root=ROOT):
    output = Path(output)
    inventory = source_inventory(root)
    with zipfile.ZipFile(output / "sources.zip", "x", zipfile.ZIP_DEFLATED) as archive:
        for relative in inventory:
            archive.write(root / relative, relative)
    versions = {}
    for package in ("numpy", "scipy", "qutip", "matplotlib", "pytest", "psutil", "reportlab"):
        try:
            versions[package] = importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError:
            versions[package] = None
    git = {}
    for label, args in (
        ("commit", ["rev-parse", "HEAD"]),
        ("status", ["status", "--short"]),
        ("diff", ["diff", "--binary"]),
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
        git[label] = result.stdout if result.returncode == 0 else None
    (output / "working-tree.patch").write_text(git.pop("diff") or "", encoding="utf-8")
    record = {
        "created_utc": utc_now(),
        "python": sys.version,
        "executable": sys.executable,
        "platform": platform.platform(),
        "processor": platform.processor(),
        "logical_cpus": os.cpu_count(),
        "versions": versions,
        "git": git,
        "sources": inventory,
        "sources_hash": digest(inventory),
        "archive_sha256": sha256(output / "sources.zip"),
        "numeric_precision": "float64/complex128",
        "source_kind": "classical_simulation",
        "thread_environment": {
            key: os.environ.get(key)
            for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS")
        },
    }
    write_json(output / "provenance.json", record, exclusive=True)
    return record


def inventory_artifacts(output):
    output = Path(output)
    excluded = {"artifacts.json", "audit.json"}
    inventory = {
        p.relative_to(output).as_posix(): sha256(p)
        for p in sorted(output.rglob("*"))
        if p.is_file() and p.name not in excluded and p.suffix != ".tmp"
    }
    write_json(output / "artifacts.json", inventory)
    return inventory


def verify_artifacts(output):
    output = Path(output)
    expected = read_json(output / "artifacts.json")
    errors = []
    for relative, expected_hash in expected.items():
        path = (output / relative).resolve()
        if not path.is_relative_to(output.resolve()) or not path.is_file():
            errors.append({"path": relative, "error": "missing_or_outside_root"})
        elif sha256(path) != expected_hash:
            errors.append({"path": relative, "error": "hash_mismatch"})
    return {"checked": len(expected), "errors": errors, "pass": not errors}


def supervised(command, output, *, timeout_s, memory_bytes, cwd=ROOT):
    """Measure a fresh child process and descendants, terminating only that process tree."""
    import psutil

    output = Path(output)
    env = dict(os.environ)
    env.update(
        OMP_NUM_THREADS="1",
        OPENBLAS_NUM_THREADS="1",
        MKL_NUM_THREADS="1",
        NUMEXPR_NUM_THREADS="1",
        PYTHONHASHSEED="0",
        PYTHONUTF8="1",
    )
    source_root = str(Path(cwd) / "src")
    env["PYTHONPATH"] = source_root + os.pathsep + env.get("PYTHONPATH", "")
    started = time.perf_counter()
    peak = 0
    reason = None
    with (
        (output / "stdout.log").open("w", encoding="utf-8") as stdout,
        (output / "stderr.log").open("w", encoding="utf-8") as stderr,
    ):
        child = subprocess.Popen(command, cwd=cwd, env=env, stdout=stdout, stderr=stderr)
        process = psutil.Process(child.pid)
        while child.poll() is None:
            try:
                descendants = process.children(recursive=True)
                rss = sum(p.memory_info().rss for p in [process, *descendants] if p.is_running())
                peak = max(peak, rss)
                if rss > memory_bytes:
                    reason = "memory_limit"
                if time.perf_counter() - started >= timeout_s:
                    reason = "timeout"
                if reason:
                    for item in reversed(descendants):
                        try:
                            item.kill()
                        except psutil.NoSuchProcess:
                            pass
                    process.kill()
                    break
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
            time.sleep(0.025)
        code = child.wait()
    result = {
        "wall_time_s": time.perf_counter() - started,
        "peak_rss_bytes": peak,
        "rss_sampling_period_s": 0.025,
        "exit_code": code,
        "termination_reason": reason,
        "command": command,
        "measurement_scope": "fresh_process_and_descendants_including_startup",
    }
    write_json(output / "supervisor.json", result)
    return result
