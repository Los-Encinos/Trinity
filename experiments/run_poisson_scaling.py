"""Isolated scaling measurements and deterministic replay for the regional v0.4 revision."""

import argparse
import hashlib
import json
import os
import platform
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
from scipy.sparse import csr_matrix, diags

from trinity.poisson_resources import (
    close_worker_process,
    open_worker_process,
    process_memory,
    terminate_worker_process,
)
from trinity.poisson_scaling import MODELS, RegionalPCG, conductivity, stencil

ROOT = Path(__file__).resolve().parents[1]
THREADS = ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS")
CASES = [(n, False) for n in (7, 15, 31, 63)] + [(n, True) for n in (15, 31)] + [(31, "high")]


def write_json(path, value):
    payload = json.dumps(value, indent=2, allow_nan=False) + "\n"
    deadline = time.monotonic() + 10
    while True:
        try:
            path.write_text(payload, encoding="utf-8")
            return
        except PermissionError:
            if time.monotonic() >= deadline:
                raise
            time.sleep(0.005)


def read_startup_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (FileNotFoundError, PermissionError, json.JSONDecodeError):
        return None


def await_startup_json(path):
    deadline = time.monotonic() + 20
    while time.monotonic() < deadline:
        value = read_startup_json(path)
        if value is not None:
            return value
        time.sleep(0.005)
    raise TimeoutError("supervisor admission unavailable")


def case_name(n, contrast):
    return f"n{n}-{'high' if contrast == 'high' else 'contrast' if contrast else 'uniform'}"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def operator(n, contrast):
    if not contrast:
        return sparse_operator(n)
    # Assemble off-diagonal harmonic face conductances; diagonal includes the
    # physical Dirichlet boundary, whose ghost conductivity equals its neighbour.
    base = sparse_operator(n).tocoo()
    coefficients = conductivity(n, contrast).ravel()
    off = base.row != base.col
    row, col = base.row[off], base.col[off]
    weights = 2 * coefficients[row] * coefficients[col] / (coefficients[row] + coefficients[col])
    off_diagonal = csr_matrix((-((n + 1) ** 2) * weights, (row, col)), shape=base.shape)
    boundary_faces = np.zeros((n, n, n))
    for axis in range(3):
        for edge in (0, -1):
            window = [slice(None)] * 3
            window[axis] = edge
            boundary_faces[tuple(window)] += 1
    diagonal = -np.asarray(off_diagonal.sum(axis=1)).ravel()
    diagonal += (n + 1) ** 2 * boundary_faces.ravel() * coefficients
    return (off_diagonal + diags(diagonal)).tocsr()


def inputs(output, cases):
    for n, contrast in cases:
        name = case_name(n, contrast)
        directory = output / name
        directory.mkdir()
        matrix = operator(n, contrast)
        exact = manufactured(n)
        rhs = matrix @ exact
        if np.linalg.norm(stencil(exact, n, contrast) - rhs) > 1e-12 * np.linalg.norm(rhs):
            raise ValueError("independent stencil mismatch")
        np.savez(
            directory / "input.npz",
            data=matrix.data,
            indices=matrix.indices,
            indptr=matrix.indptr,
            rhs=rhs,
        )
        np.save(directory / "reference.npy", exact, allow_pickle=False)
        write_json(directory / "contract.json", {"n": n, "contrast": contrast})


def load(directory):
    contract = json.loads((directory / "contract.json").read_text(encoding="utf-8"))
    n = contract["n"]
    with np.load(directory / "input.npz", allow_pickle=False) as data:
        matrix = csr_matrix((data["data"], data["indices"], data["indptr"]), shape=(n**3, n**3))
        rhs = data["rhs"].copy()
    return contract, matrix, rhs


def execute(directory, model):
    contract, matrix, rhs = load(directory)
    engine = RegionalPCG(matrix, rhs, contract["n"], model, contract["contrast"])
    try:
        return engine.solve()
    finally:
        engine.bus.actors.clear()  # Break callback cycles before the next replay.


def worker(directory, output, model):
    token = os.environ["TRINITY_SCALING_TOKEN"]
    write_json(output / "ready.json", {"pid": os.getpid(), "token": token})
    if await_startup_json(output / "admitted.json")["token"] != token:
        raise ValueError("admission mismatch")
    try:
        value, row = execute(directory, model)
        np.save(output / "solution.npy", value, allow_pickle=False)
    except Exception as error:
        row = {"model": model, "passed": False, "error": f"{type(error).__name__}: {error}"}
    row["pid"] = os.getpid()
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
            np.linalg.norm(stencil(value, contract["n"], contract["contrast"]) - rhs)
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
    names += [
        "experiments/run_poisson_scaling.py",
        "experiments/assess_poisson_scaling.py",
        "experiments/poisson_v0_4_regional.md",
        "tests/test_poisson_scaling.py",
        "pyproject.toml",
        "uv.lock",
    ]
    hashes = {name: sha((ROOT / name).read_bytes()) for name in names}
    with zipfile.ZipFile(output / "sources.zip", "w", zipfile.ZIP_DEFLATED) as archive:
        for name in names:
            archive.write(ROOT / name, name)
    return hashes


def run(output, pilot):
    output = output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    cases = [(31, False), (31, "high"), (63, False)] if pilot else CASES
    manifest = {
        "study": "poisson-scaling-v0.4-regional-v1",
        "pilot": pilot,
        "created_at": datetime.now(UTC).isoformat(),
        "sources_sha256": sources(output),
        "versions": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "scipy": scipy.__version__,
            "platform": platform.platform(),
        },
        "command_argv": [sys.executable, *sys.argv],
        "accepted": False,
    }
    write_json(output / "manifest.json", manifest)
    inputs(output, cases)
    rows = []
    repetitions = [0] if pilot else range(-2, 30)
    for repetition in repetitions:
        for n, contrast in cases:
            case = case_name(n, contrast)
            directory = output / case
            models = list(MODELS)
            offset = (repetition + 2) % len(models)
            models = models[offset:] + models[:offset]
            for model in models:
                sample = directory / f"{model}_{repetition}"
                row = isolated(directory, sample, model)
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
                        "last": [case, model, repetition],
                        "failures": sum(not r["passed"] for r in rows),
                    },
                )
                print(
                    json.dumps(
                        {
                            "case": case,
                            "model": model,
                            "repetition": repetition,
                            "passed": row["passed"],
                            "seconds": row.get("seconds"),
                            "iterations": row.get("iterations"),
                            "activations": row.get("activations"),
                        }
                    ),
                    flush=True,
                )
    stable = all(
        sha((ROOT / name).read_bytes()) == expected
        for name, expected in manifest["sources_sha256"].items()
    )
    report = {
        "pilot": pilot,
        "all_passed": all(r["passed"] for r in rows),
        "sources_stable": stable,
        "rows": rows,
        "validation_status": "pending_external_replay_and_review",
    }
    write_json(output / "report.json", report)
    manifest.update(
        finished_at=datetime.now(UTC).isoformat(),
        sources_stable=stable,
        artifacts_sha256={
            str(p.relative_to(output)).replace("\\", "/"): sha(p.read_bytes())
            for p in output.rglob("*")
            if p.is_file() and p.name != "manifest.json"
        },
    )
    write_json(output / "manifest.json", manifest)
    return report


def replay(output, every=False):
    manifest = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
    for name, expected in manifest["artifacts_sha256"].items():
        if sha((output / name).read_bytes()) != expected:
            raise ValueError(f"artifact mismatch: {name}")
    for name, expected in manifest["sources_sha256"].items():
        if sha((ROOT / name).read_bytes()) != expected:
            raise ValueError(f"source mismatch: {name}")
    report = json.loads((output / "report.json").read_text(encoding="utf-8"))
    checks = []
    cached = {}
    for row in report["rows"]:
        if row["passed"] and (every or row["repetition"] == 0):
            key = row["case"], row["model"]
            if key not in cached:
                cached[key] = execute(output / row["case"], row["model"])
            value, repeated = cached[key]
            recorded = np.load(
                output / row["case"] / f"{row['model']}_{row['repetition']}" / "solution.npy",
                allow_pickle=False,
            )
            passed = np.array_equal(value, recorded) and repeated["ledger"] == row["ledger"]
            checks.append(
                {
                    "case": row["case"],
                    "model": row["model"],
                    "repetition": row["repetition"],
                    "passed": passed,
                }
            )
            if not passed:
                raise ValueError("deterministic certificate replay mismatch")
    result = {
        "artifact_hashes_verified": len(manifest["artifacts_sha256"]),
        "replays": checks,
        "every_sample_validated_against_replay": every,
        "unique_executions_replayed": len(cached),
        "passed": bool(checks) and all(c["passed"] for c in checks),
    }
    # Derived audit stays outside the immutable run.
    target = ROOT / "artifacts" / f"{output.name}_replay.json"
    write_json(target, result)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--worker", nargs=3)
    parser.add_argument("--replay", type=Path)
    parser.add_argument("--every", action="store_true")
    args = parser.parse_args()
    if args.worker:
        raise SystemExit(worker(Path(args.worker[0]), Path(args.worker[1]), args.worker[2]))
    if any(os.environ.get(k) != "1" for k in THREADS):
        raise ValueError("one numeric thread required")
    if args.replay:
        print(json.dumps(replay(args.replay.resolve(), args.every)))
    else:
        if args.output is None:
            parser.error("--output required")
        run(args.output, args.pilot)
