"""Preparatory cost analysis, memory bounds and sparse numerical controls; not v0.4 acceptance."""

import argparse
import csv
import hashlib
import json
import os
import platform
import statistics
import sys
import time
import zipfile
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import scipy
from scipy.sparse import diags, kronsum
from scipy.sparse.linalg import cg

from trinity.poisson_resources import process_memory

SIZES = (7, 15, 31, 63)
ROOT = Path(__file__).resolve().parents[1]
BUDGET_BYTES = 512 * 1024**2


def sha(data):
    return hashlib.sha256(data).hexdigest()


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def historical_costs(baseline):
    manifest_bytes = (baseline / "manifest.json").read_bytes()
    manifest = json.loads(manifest_bytes)
    report_bytes = (baseline / "report.json").read_bytes()
    if not manifest["accepted"] or sha(report_bytes) != manifest["artifacts_sha256"]["report.json"]:
        raise ValueError("baseline not accepted or report hash mismatch")
    report = json.loads(report_bytes)
    models = sorted({row["model"] for row in report["rows"]})
    categories = {
        "numeric_phase": ("compute",),
        "identified_coordination": ("geometry", "transport"),
        "mixed_audit": ("audit",),
        "contract": ("contract",),
        "unassigned": ("other",),
    }
    summaries = []
    for model in models:
        rows = [r for r in report["rows"] if r["model"] == model and r["sample_kind"] == "measured"]
        if len(rows) != 30 or any(not r["passed"] for r in rows):
            raise ValueError("incomplete historical measurement group")
        values = {}
        for category, phases in categories.items():
            sample_values = [sum(r["phases_seconds"][p] for p in phases) for r in rows]
            values[category] = {
                "median_seconds": statistics.median(sample_values),
                "median_percent": statistics.median(
                    v / r["seconds"] * 100 for v, r in zip(sample_values, rows, strict=True)
                ),
            }
        summaries.append(
            {
                "model": model,
                "samples": len(rows),
                "categories": values,
                "median_seconds": statistics.median(r["seconds"] for r in rows),
            }
        )
    paired = []
    rows = {
        (r["model"], r["repetition"]): r for r in report["rows"] if r["sample_kind"] == "measured"
    }
    for k in range(30):
        trinity, graph = rows[("T-fija", k)], rows[("C-HG", k)]
        paired.append(trinity["seconds"] / graph["seconds"])
    return {
        "baseline_manifest_sha256": sha(manifest_bytes),
        "report_sha256": sha(report_bytes),
        "models": summaries,
        "paired_trinity_graph_ratio": statistics.median(paired),
        "pure_certification_seconds": None,
        "pure_recursive_coordination_seconds": None,
        "limits": [
            "compute includes a local residual used to prepare certificates",
            "audit mixes independent verification, traces and shutdown",
            "geometry/transport is not an isolated recursion ablation",
        ],
    }


def memory_bounds(n):
    if n not in SIZES:
        raise ValueError("predeclared sizes required")
    denominator = n + 1
    points = np.indices((n, n, n), dtype=np.int64).reshape(3, -1).T + 1 - denominator // 2
    centers = ((-denominator // 4, 0, 0), (denominator // 4, 0, 0), (0, denominator // 4, 0))
    sizes = [
        int(
            np.count_nonzero(
                np.sum((points - center) ** 2, axis=1) * 10000 <= 3969 * denominator**2
            )
        )
        for center in centers
    ]
    unknowns = n**3
    global_dense = 8 * unknowns**2
    local_matrices = sum(8 * m * m for m in sizes)
    matrices_and_factors = 2 * local_matrices
    return {
        "n": n,
        "unknowns": unknowns,
        "nonzeros": 7 * n**3 - 6 * n**2,
        "patch_sizes": sizes,
        "global_dense_bytes": global_dense,
        "three_local_dense_matrices_bytes": local_matrices,
        "local_matrices_and_factors_lower_bound_bytes": matrices_and_factors,
        "v03_dense_allocation_blocked": max(global_dense, matrices_and_factors) > BUDGET_BYTES,
        "meaning": "allocation lower bounds; excludes process, workspaces, vectors and evidence",
    }


def sparse_operator(n):
    line = diags((-np.ones(n - 1), 2 * np.ones(n), -np.ones(n - 1)), (-1, 0, 1), format="csr")
    return kronsum(kronsum(line, line, format="csr"), line, format="csr") * (n + 1) ** 2


def apply_stencil(value, n):
    grid = np.asarray(value, dtype=np.float64).reshape(n, n, n)
    padded = np.pad(grid, 1)
    result = 6 * grid.copy()
    for axis in range(3):
        for offset in (0, 2):
            window = [slice(1, n + 1)] * 3
            window[axis] = slice(offset, offset + n)
            result -= padded[tuple(window)]
    return result.ravel() * (n + 1) ** 2


def manufactured(n):
    x, y, z = np.indices((n, n, n), dtype=np.float64) / (n + 1) + 1 / (n + 1) - 0.5
    return (
        (1 - 4 * x * x)
        * (1 - 4 * y * y)
        * (1 - 4 * z * z)
        * (1 + x + 2 * y + 3 * z + 0.25 * np.sin(7 * x + 3 * y - z))
    ).ravel()


def evaluate(value, rhs, exact, n):
    residual = float(np.linalg.norm(apply_stencil(value, n) - rhs) / np.linalg.norm(rhs))
    error = float(np.linalg.norm(value - exact) / np.linalg.norm(exact))
    return {
        "passed": residual <= 1e-10 and error <= 1e-8,
        "residual_relative": residual,
        "error_relative": error,
    }


def stalled_history(history):
    streak = 0
    detected = []
    for previous, current in zip(history, history[1:], strict=False):
        ratio = current["residual_relative"] / previous["residual_relative"]
        streak = streak + 1 if current["residual_relative"] > 1e-8 and ratio >= 0.9 else 0
        current["ten_step_ratio"] = ratio
        if streak >= 3:
            detected.append(current["iteration"])
    return detected


def jacobi_diagnostic(rhs, n, steps=300):
    value = np.zeros(n**3)
    history = []
    started = time.perf_counter()
    norm = np.linalg.norm(rhs)
    for iteration in range(steps + 1):
        residual = rhs - apply_stencil(value, n)
        if iteration % 10 == 0:
            history.append(
                {
                    "iteration": iteration,
                    "residual_relative": float(np.linalg.norm(residual) / norm),
                }
            )
        if iteration < steps:
            value += (2 / 3) / (6 * (n + 1) ** 2) * residual
    stalled = stalled_history(history)
    return {
        "n": n,
        "method": "standalone weighted Jacobi, not Trinity",
        "steps": steps,
        "seconds": time.perf_counter() - started,
        "history": history,
        "stagnation_detected": bool(stalled),
        "first_eligible_iteration": stalled[0] if stalled else None,
        "solved": history[-1]["residual_relative"] <= 1e-10,
    }


def run(output, baseline):
    output.mkdir(parents=True, exist_ok=False)
    source_names = (
        "experiments/assess_poisson_scaling.py",
        "experiments/poisson_v0_4.md",
        "src/trinity/poisson_resources.py",
        "pyproject.toml",
        "uv.lock",
        "tests/test_poisson_scaling_preflight.py",
    )
    source_hashes = {name: sha((ROOT / name).read_bytes()) for name in source_names}
    manifest = {
        "study": "poisson-v0.4-preflight-v1",
        "recorded_at": datetime.now(UTC).isoformat(),
        "comparative_v04_accepted": False,
        "sources_sha256": source_hashes,
        "command_argv": [sys.executable, *sys.argv],
        "versions": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "scipy": scipy.__version__,
            "platform": platform.platform(),
        },
        "thread_environment": {
            k: os.environ.get(k)
            for k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS")
        },
    }
    if any(v != "1" for v in manifest["thread_environment"].values()):
        raise ValueError("set OPENBLAS_NUM_THREADS, OMP_NUM_THREADS and MKL_NUM_THREADS to 1")
    costs = historical_costs(baseline)
    write_json(output / "manifest.json", manifest)
    with zipfile.ZipFile(output / "sources.zip", "w", zipfile.ZIP_DEFLATED) as archive:
        for name, expected in source_hashes.items():
            data = (ROOT / name).read_bytes()
            if sha(data) != expected:
                raise RuntimeError(f"source changed: {name}")
            archive.writestr(name, data)
        for name in ("manifest.json", "report.json"):
            archive.write(baseline / name, f"baseline/{name}")
    bounds = [memory_bounds(n) for n in SIZES]
    rows, diagnostics = [], []
    for n in SIZES:
        matrix = sparse_operator(n)
        exact = manufactured(n)
        rhs = matrix @ exact
        np.savez(
            output / f"input_n{n}.npz",
            data=matrix.data,
            indices=matrix.indices,
            indptr=matrix.indptr,
            rhs=rhs,
            reference=exact,
        )
        if np.linalg.norm(rhs - apply_stencil(exact, n)) / np.linalg.norm(rhs) > 1e-12:
            raise ValueError("independent operator mismatch")
        for repetition in range(-1, 3):
            iterations = 0
            started = time.perf_counter()

            def callback(value, started_at=started):
                nonlocal iterations
                iterations += 1
                if time.perf_counter() - started_at > 300:
                    raise TimeoutError("sparse control deadline")

            value, info = cg(
                matrix, rhs, x0=np.zeros(n**3), rtol=1e-10, atol=0, maxiter=2000, callback=callback
            )
            seconds = time.perf_counter() - started
            evaluation = evaluate(value, rhs, exact, n)
            memory = process_memory()
            row = {
                "n": n,
                "unknowns": n**3,
                "sample_kind": "warmup" if repetition < 0 else "measured",
                "repetition": repetition,
                "method": "C-CG-only",
                "seconds": seconds,
                "iterations": iterations,
                "info": info,
                "evaluation": evaluation,
                "csr_bytes": matrix.data.nbytes + matrix.indices.nbytes + matrix.indptr.nbytes,
                "process_lifetime_peak_rss_bytes": memory["peak_rss_bytes"] if memory else None,
                "passed": info == 0
                and evaluation["passed"]
                and memory is not None
                and memory["peak_rss_bytes"] <= BUDGET_BYTES,
            }
            rows.append(row)
            np.save(output / f"cg_n{n}_{repetition}.npy", value, allow_pickle=False)
            write_json(output / "progress.json", {"completed_cg_controls": len(rows), "last_n": n})
        diagnostics.append(jacobi_diagnostic(rhs, n))
        print(
            f"n={n}: sparse controls complete; "
            f"Jacobi stagnation={diagnostics[-1]['stagnation_detected']}",
            flush=True,
        )
    report = {
        "study": manifest["study"],
        "preflight_passed": all(r["passed"] for r in rows),
        "comparative_v04_accepted": False,
        "historical_costs": costs,
        "memory_bounds": bounds,
        "sparse_controls": rows,
        "jacobi_diagnostics": diagnostics,
        "scope": "historical cost accounting and feasibility/qualification; no new Trinity timings",
    }
    write_json(output / "report.json", report)
    with (output / "controls.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(
            stream,
            fieldnames=(
                "n",
                "unknowns",
                "sample_kind",
                "repetition",
                "seconds",
                "iterations",
                "csr_bytes",
                "passed",
            ),
        )
        writer.writeheader()
        writer.writerows({k: row[k] for k in writer.fieldnames} for row in rows)
    for name, expected in source_hashes.items():
        if sha((ROOT / name).read_bytes()) != expected:
            raise RuntimeError(f"source changed: {name}")
    manifest.update(
        finished_at=datetime.now(UTC).isoformat(),
        preflight_passed=report["preflight_passed"],
        baseline_manifest_sha256=costs["baseline_manifest_sha256"],
        artifacts_sha256={
            p.name: sha(p.read_bytes())
            for p in output.iterdir()
            if p.is_file() and p.name != "manifest.json"
        },
    )
    write_json(output / "manifest.json", manifest)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--baseline", type=Path, default=ROOT / "results/poisson_v0_3_run03")
    args = parser.parse_args()
    try:
        result = run(args.output, args.baseline)
    except FileExistsError:
        raise  # Never add files to an already recorded run.
    except Exception as error:
        if args.output.exists():
            write_json(
                args.output / "failure.json",
                {"preflight_passed": False, "error": f"{type(error).__name__}: {error}"},
            )
        raise
    print(
        json.dumps(
            {"preflight_passed": result["preflight_passed"], "comparative_v04_accepted": False}
        )
    )
    raise SystemExit(0 if result["preflight_passed"] else 1)
