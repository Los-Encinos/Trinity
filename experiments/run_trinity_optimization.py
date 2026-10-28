"""Paired v0.5/v0.4 and autonomous v0.6 study, supervised fresh processes.

References remain in the supervisor. --pilot never constitutes acceptance.
"""

import argparse
import hashlib
import json
import os
import platform
import statistics
import subprocess
import sys
import time
import uuid
import zipfile
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import scipy
from assess_poisson_scaling import manufactured, sparse_operator
from run_poisson_scaling import (
    await_startup_json,
    load,
    read_startup_json,
    write_json,
)
from scipy.sparse import csr_matrix, diags

from trinity.poisson_optimized import OptimizedRegionalPCG
from trinity.poisson_resources import (
    close_worker_process,
    open_worker_process,
    process_memory,
    terminate_worker_process,
)
from trinity.poisson_scaling import RegionalPCG
from trinity.regional_autonomy import AutonomousRegionalSolver, FlatControl

ROOT = Path(__file__).resolve().parents[1]
THREADS = ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS")
BASE_CASES = [
    (7, "uniform"),
    (15, "uniform"),
    (31, "uniform"),
    (63, "uniform"),
    (15, "low"),
    (31, "low"),
    (31, "high"),
]
ADDITIONAL_CASES = [(31, "shifted-low"), (31, "shifted-high")]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def coefficient(n, variant):
    if variant == "localized-bars":
        indices = np.indices((n, n, n))
        x, y, z = (indices + 1) / (n + 1) - 0.5
        inclusion = (x + 0.25) ** 2 + y**2 + z**2 < 0.25**2
        bars = (indices[1] % 4 < 2) & (indices[2] % 4 < 2)
        return np.where(inclusion & bars, 1e4, 1.0)
    points = (np.indices((n, n, n)) + 1) / (n + 1) - 0.5
    center = np.array([0.1, -0.05, 0.05]) if variant.startswith("shifted") else np.zeros(3)
    distance = np.sum((points - center[:, None, None, None]) ** 2, axis=0)
    contrast = 1e4 if variant.endswith("high") else 1e-4
    return (
        np.where(distance < 0.2**2, contrast, 1.0) if variant != "uniform" else np.ones((n, n, n))
    )


def operator(n, variant):
    base = sparse_operator(n).tocoo()
    conductivity = coefficient(n, variant).ravel()
    off = base.row != base.col
    row, col = base.row[off], base.col[off]
    weight = 2 * conductivity[row] * conductivity[col] / (conductivity[row] + conductivity[col])
    off_diagonal = csr_matrix((-((n + 1) ** 2) * weight, (row, col)), shape=base.shape)
    faces = np.zeros((n, n, n))
    for axis in range(3):
        for edge in (0, -1):
            window = [slice(None)] * 3
            window[axis] = edge
            faces[tuple(window)] += 1
    diagonal = -np.asarray(off_diagonal.sum(axis=1)).ravel()
    diagonal += (n + 1) ** 2 * faces.ravel() * conductivity
    return (off_diagonal + diags(diagonal)).tocsr()


def external_stencil(value, n, variant):
    grid, conductance = value.reshape((n, n, n)), coefficient(n, variant)
    padded, padded_coefficient = np.pad(grid, 1), np.pad(conductance, 1, mode="edge")
    result = np.zeros_like(grid)
    for axis in range(3):
        for offset in (0, 2):
            window = [slice(1, n + 1)] * 3
            window[axis] = slice(offset, offset + n)
            adjacent = padded_coefficient[tuple(window)]
            weight = 2 * conductance * adjacent / (conductance + adjacent)
            result += weight * (grid - padded[tuple(window)])
    return result.ravel() * (n + 1) ** 2


def prepare(output, cases):
    for n, variant in cases:
        directory = output / f"n{n}-{variant}"
        directory.mkdir()
        matrix = operator(n, variant)
        exact = manufactured(n)
        if variant.startswith("shifted") or variant == "localized-bars":
            x, y, z = (np.indices((n, n, n)) + 1) / (n + 1)
            exact = (np.sin(np.pi * x) * np.sin(2 * np.pi * y) * np.sin(3 * np.pi * z)).ravel()
        np.savez(
            directory / "input.npz",
            data=matrix.data,
            indices=matrix.indices,
            indptr=matrix.indptr,
            rhs=matrix @ exact,
        )
        np.save(directory / "reference.npy", exact, allow_pickle=False)
        write_json(
            directory / "contract.json",
            {
                "n": n,
                "variant": variant,
                "contrast": "high" if variant == "high" else variant == "low",
            },
        )


def configurations(stage, cases):
    result = []
    for n, variant in cases:
        case = f"n{n}-{variant}"
        if stage in ("overhead", "all") and (n, variant) in BASE_CASES:
            for policy in ("fixed", "full", "selective"):
                result += [(case, f"B-T-{policy}"), (case, f"O-T-{policy}")]
        if stage in ("autonomy", "all"):
            if n <= 15 and not variant.startswith("shifted"):
                result += [(case, "R-direct-fixed"), (case, "C-direct-fixed")]
            for policy in ("fixed", "full", "selective"):
                result += [(case, f"R-multilevel-{policy}"), (case, f"C-multilevel-{policy}")]
    return result


def execute(directory, model):
    contract, matrix, rhs = load(directory)
    n = contract["n"]
    if model.startswith(("B-", "O-")):
        cls = RegionalPCG if model.startswith("B-") else OptimizedRegionalPCG
        engine = cls(matrix, rhs, n, model[2:], contract["contrast"])
        try:
            return engine.solve()
        finally:
            engine.bus.actors.clear()
    executor, method, policy = model.split("-")
    cls = AutonomousRegionalSolver if executor == "R" else FlatControl
    return cls(matrix, rhs, n, method=method, policy=policy).solve()


def worker(directory, output, model):
    token = os.environ["TRINITY_SCALING_TOKEN"]
    write_json(output / "ready.json", {"pid": os.getpid(), "token": token})
    if await_startup_json(output / "admitted.json")["token"] != token:
        raise ValueError("admission mismatch")
    try:
        value, row = execute(directory, model)
        np.save(output / "solution.npy", value, allow_pickle=False)
    except Exception as error:
        row = {"passed": False, "error": f"{type(error).__name__}: {error}"}
    row.update(model=model, pid=os.getpid())
    write_json(output / "sample.json", row)
    return 0 if row["passed"] else 1


def isolated(directory, output, model):
    output.mkdir()
    token = uuid.uuid4().hex
    command = [
        sys.executable,
        str(Path(__file__).resolve()),
        "--worker",
        str(directory),
        str(output),
        model,
    ]
    environment = {**os.environ, **dict.fromkeys(THREADS, "1"), "TRINITY_SCALING_TOKEN": token}
    start = time.perf_counter()
    handle = None
    peak, pid, termination = 0, None, None
    with (output / "stdout.log").open("w") as stdout, (output / "stderr.log").open("w") as stderr:
        process = subprocess.Popen(command, stdout=stdout, stderr=stderr, env=environment)
        try:
            while process.poll() is None:
                if pid is None:
                    ready = read_startup_json(output / "ready.json")
                    if ready:
                        if ready["token"] != token:
                            raise ValueError("worker identity mismatch")
                        pid = ready["pid"]
                        handle = open_worker_process(pid)
                        write_json(output / "admitted.json", {"token": token})
                if handle:
                    try:
                        peak = max(peak, process_memory(handle)["peak_rss_bytes"])
                    except OSError:
                        if process.poll() is None and not (output / "sample.json").exists():
                            termination = "memory supervision unavailable"
                if peak > 512 * 1024**2:
                    termination = "512 MiB supervisor budget"
                if time.perf_counter() - start > 300:
                    termination = "300 second supervisor deadline"
                if termination:
                    subprocess.run(
                        ["taskkill", "/PID", str(process.pid), "/T", "/F"],
                        capture_output=True,
                        check=False,
                        timeout=10,
                    )
                    if handle:
                        terminate_worker_process(handle)
                    process.wait()
                    break
                try:
                    process.wait(timeout=0.02)
                except subprocess.TimeoutExpired:
                    pass
        finally:
            if handle:
                close_worker_process(handle)
    row = read_startup_json(output / "sample.json") or {
        "passed": False,
        "error": "no worker record",
    }
    peak = max(peak, row.get("peak_rss_bytes") or 0)
    if peak > 512 * 1024**2:
        termination = termination or "512 MiB native process peak"
    row.update(
        model=model,
        process_seconds=time.perf_counter() - start,
        supervised_pid=pid,
        supervisor_peak_rss_bytes=peak,
        worker_returncode=process.returncode,
    )
    if termination or process.returncode or not peak or pid != row.get("pid"):
        row.update(passed=False, error=termination or row.get("error", "supervision failed"))
    if row["passed"]:
        value = np.load(output / "solution.npy", allow_pickle=False)
        exact = np.load(directory / "reference.npy", allow_pickle=False)
        contract, _, rhs = load(directory)
        error = float(np.linalg.norm(value - exact) / np.linalg.norm(exact))
        residual = float(
            np.linalg.norm(external_stencil(value, contract["n"], contract["variant"]) - rhs)
            / np.linalg.norm(rhs)
        )
        row.update(error_relative=error, residual_relative=residual)
        row["passed"] = error <= 1e-8 and residual <= 1e-10
    write_json(output / "supervisor.json", row)
    return row


def sources(output):
    names = [
        str(p.relative_to(ROOT)).replace("\\", "/") for p in (ROOT / "src/trinity").glob("*.py")
    ]
    names += [str(p.relative_to(ROOT)).replace("\\", "/") for p in (ROOT / "tests").glob("*.py")]
    names += [
        "experiments/run_trinity_optimization.py",
        "experiments/run_poisson_scaling.py",
        "experiments/assess_poisson_scaling.py",
        "experiments/summarize_trinity_optimization.py",
        "experiments/trinity_optimization_v0_5_v0_6.md",
        "pyproject.toml",
        "uv.lock",
    ]
    with zipfile.ZipFile(output / "sources.zip", "w", zipfile.ZIP_DEFLATED) as archive:
        for name in names:
            archive.write(ROOT / name, name)
    return {name: sha((ROOT / name).read_bytes()) for name in names}


def run(output, stage, pilot):
    output = output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    cases = BASE_CASES + (ADDITIONAL_CASES if stage != "overhead" else [])
    manifest = {
        "study": "trinity-optimization-v0.5-autonomy-v0.6",
        "stage": stage,
        "pilot": pilot,
        "created_at": datetime.now(UTC).isoformat(),
        "sources_sha256": sources(output),
        "python": platform.python_version(),
        "numpy": np.__version__,
        "scipy": scipy.__version__,
        "platform": platform.platform(),
        "logical_cpus": os.cpu_count(),
        "numeric_threads": {name: os.environ.get(name) for name in THREADS},
        "accepted": False,
        "argv": sys.argv,
    }
    write_json(output / "manifest.json", manifest)
    prepare(output, cases)
    configs = configurations(stage, cases)
    rows = []
    for repetition in [0] if pilot else range(-2, 30):
        # Rotate and reverse configurations; each pair has matching repetition.
        offset = (repetition + 2) % len(configs)
        ordered = configs[offset:] + configs[:offset]
        if repetition % 2:
            ordered = list(reversed(ordered))
        for case, model in ordered:
            sample = output / case / f"{model}_{repetition}"
            row = isolated(output / case, sample, model)
            row.update(
                case=case,
                repetition=repetition,
                sample_kind="warmup"
                if repetition == -2
                else "profile"
                if repetition == -1
                else "measured",
            )
            rows.append(row)
            write_json(
                output / "progress.json",
                {
                    "completed": len(rows),
                    "planned": len(configs) * (1 if pilot else 32),
                    "last": [case, model, repetition],
                    "failures": sum(not r["passed"] for r in rows),
                },
            )
            with (output / "journal.jsonl").open("a", encoding="utf-8") as journal:
                journal.write(json.dumps(row, allow_nan=False) + "\n")
            print(
                json.dumps(
                    {
                        k: row.get(k)
                        for k in ("case", "model", "repetition", "passed", "seconds", "error")
                    }
                ),
                flush=True,
            )
        write_json(output / "rows.json", rows)
    manifest.update(
        finished_at=datetime.now(UTC).isoformat(),
        sources_stable=all(
            sha((ROOT / name).read_bytes()) == value
            for name, value in manifest["sources_sha256"].items()
        ),
        artifacts_sha256={
            str(p.relative_to(output)).replace("\\", "/"): sha(p.read_bytes())
            for p in output.rglob("*")
            if p.is_file() and p.name != "manifest.json"
        },
    )
    write_json(output / "manifest.json", manifest)
    return rows


def audit(output):
    manifest = json.loads((output / "manifest.json").read_text())
    for name, value in manifest["sources_sha256"].items():
        if sha((ROOT / name).read_bytes()) != value:
            raise ValueError(f"source changed: {name}")
    for name, value in manifest["artifacts_sha256"].items():
        if sha((output / name).read_bytes()) != value:
            raise ValueError(f"artifact changed: {name}")
    rows = json.loads((output / "rows.json").read_text())
    checks, groups = [], {}
    cached = {}
    directory = ROOT / "artifacts" / f"{output.name}_replay_{uuid.uuid4().hex[:8]}"
    directory.mkdir(exist_ok=False)
    for row in rows:
        key = row["case"], row["model"]
        groups.setdefault(key, []).append(row)
        if not row["passed"]:
            continue
        if key not in cached:
            # Fresh processes keep replay memory and task lifetimes bounded.
            sample = directory / f"{row['case']}-{row['model']}"
            replayed = isolated(output / row["case"], sample, row["model"])
            cached[key] = replayed, np.load(sample / "solution.npy", allow_pickle=False)
        replayed, value = cached[key]
        recorded = np.load(
            output / row["case"] / f"{row['model']}_{row['repetition']}" / "solution.npy",
            allow_pickle=False,
        )
        passed = (
            replayed["passed"]
            and value.tobytes() == recorded.tobytes()
            and replayed["ledger"] == row["ledger"]
            and replayed["work"] == row["work"]
        )
        checks.append(passed)
        if not passed:
            raise ValueError(f"replay mismatch: {key}")
    pairs = []
    indexed = {(r["case"], r["model"], r["repetition"]): r for r in rows if r["passed"]}
    for case, model in groups:
        if not model.startswith(("O-", "R-")):
            continue
        control = ("B-" + model[2:]) if model.startswith("O-") else ("C-" + model[2:])
        ratios, memories, visits, byte_ratios = [], [], [], []
        equivalent = True
        for repetition in range(30):
            a, b = indexed.get((case, model, repetition)), indexed.get((case, control, repetition))
            if not a or not b:
                continue
            first = np.load(
                output / case / f"{model}_{repetition}" / "solution.npy", allow_pickle=False
            )
            second = np.load(
                output / case / f"{control}_{repetition}" / "solution.npy", allow_pickle=False
            )
            equivalent &= first.tobytes() == second.tobytes() and a["work"] == b["work"]
            if model.startswith("O-"):
                equivalent &= (
                    a["ledger"] == b["ledger"] and a["communication"] == b["communication"]
                )
            ratios.append(a["seconds"] / b["seconds"])
            memories.append(a["supervisor_peak_rss_bytes"] / b["supervisor_peak_rss_bytes"])
            visits.append(a["work"]["weighted_visits"] / max(1, b["work"]["weighted_visits"]))
            ac, bc = a["communication"], b["communication"]
            numerator = ac.get("root_bytes", 0) + ac.get("regional_bytes", 0)
            denominator = bc.get("root_bytes", 0) + bc.get("regional_bytes", 0)
            byte_ratios.append(numerator / denominator if denominator else None)
        if not equivalent:
            raise ValueError(f"paired method mismatch: {case}/{model}")
        pairs.append(
            {
                "case": case,
                "model": model,
                "control": control,
                "samples": len(ratios),
                "equivalent": equivalent,
                "time_ratio_median": statistics.median(ratios) if ratios else None,
                "memory_ratio_median": statistics.median(memories) if memories else None,
                "memory_peak_ratio": (
                    max(
                        r["supervisor_peak_rss_bytes"]
                        for r in groups[(case, model)]
                        if r["sample_kind"] == "measured"
                    )
                    / max(
                        r["supervisor_peak_rss_bytes"]
                        for r in groups[(case, control)]
                        if r["sample_kind"] == "measured"
                    )
                )
                if ratios
                else None,
                "work_ratio_median": statistics.median(visits) if visits else None,
                "total_bytes_ratio_median": statistics.median(
                    [v for v in byte_ratios if v is not None]
                )
                if any(v is not None for v in byte_ratios)
                else None,
                "time_ratio_p05_p95": np.quantile(ratios, [0.05, 0.95]).tolist() if ratios else [],
            }
        )
    expected = len(
        configurations(
            manifest["stage"],
            BASE_CASES + (ADDITIONAL_CASES if manifest["stage"] != "overhead" else []),
        )
    )
    accepted = (
        not manifest["pilot"]
        and manifest["sources_stable"]
        and len(groups) == expected
        and len(rows) == expected * 32
        and all(r["passed"] for r in rows)
        and all(checks)
        and all(sum(r["sample_kind"] == "measured" for r in g) == 30 for g in groups.values())
    )
    result = {
        "accepted": accepted,
        "pilot": manifest["pilot"],
        "attempts": len(rows),
        "failures": sum(not r["passed"] for r in rows),
        "replays_verified": len(checks),
        "unique_replays": len(cached),
        "replay_directory": str(directory.relative_to(ROOT)).replace("\\", "/"),
        "artifact_hashes_verified": len(manifest["artifacts_sha256"]),
        "pairs": pairs,
        "manifest_sha256": sha((output / "manifest.json").read_bytes()),
    }
    target = ROOT / "artifacts" / f"{output.name}_validation.json"
    write_json(target, result)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--stage", choices=("overhead", "autonomy", "all"), default="all")
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--worker", nargs=3)
    parser.add_argument("--audit", type=Path)
    args = parser.parse_args()
    if args.worker:
        raise SystemExit(worker(Path(args.worker[0]), Path(args.worker[1]), args.worker[2]))
    if any(os.environ.get(k) != "1" for k in THREADS):
        raise ValueError("one numerical thread required")
    if args.audit:
        print(json.dumps(audit(args.audit.resolve())))
    elif args.output:
        run(args.output, args.stage, args.pilot)
    else:
        parser.error("--output or --audit required")
