"""Exploratory localized Poisson regression; identical kernels and flat controls.

Run with one BLAS/OpenMP thread. Results include fresh-process deterministic
replays, numerical arrays, full traces, source snapshots and artifact hashes.
"""

import argparse
import hashlib
import json
import os
import platform
import statistics
import sys
import zipfile
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import run_trinity_optimization as study
import scipy

from trinity.poisson_scaling import stagnated

CASE = "n31-localized-bars"
POLICIES = ("fixed", "full", "selective")
ROOT = Path(__file__).resolve().parents[1]


def write(path, value):
    study.write_json(path, value)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def eligibility(history):
    """Retain the actual four observations supporting every detector event."""
    return [
        {"iteration": history[i][0], "window": history[i - 3 : i + 1]}
        for i in range(3, len(history))
        if stagnated(history[: i + 1])
    ]


def check_records(output, rows):
    """Recheck every attempt, external stencil, native trigger and paired work."""
    if not rows or not all(row["passed"] for row in rows):
        raise ValueError("failed attempts retained; localized study incomplete")
    directory = output / CASE
    contract, matrix, rhs = study.load(directory)
    reference = np.load(directory / "reference.npy", allow_pickle=False)
    n = contract["n"]
    regenerated = study.operator(n, "localized-bars")
    if (
        (matrix != regenerated).nnz
        or not np.array_equal(rhs, matrix @ reference)
        or contract["variant"] != "localized-bars"
    ):
        raise ValueError("input contract mismatch")
    baseline = {}
    indexed = {(r["model"], r["repetition"]): r for r in rows}
    for row in rows:
        model = row["model"]
        value = np.load(directory / row["sample"] / "solution.npy", allow_pickle=False)
        error = np.linalg.norm(value - reference) / np.linalg.norm(reference)
        residual = np.linalg.norm(study.external_stencil(value, n, "localized-bars") - rhs)
        residual /= np.linalg.norm(rhs)
        if not np.isfinite(value).all() or error > 1e-8 or residual > 1e-10:
            raise ValueError("independent numerical verification failed")
        evidence = [eligibility(h) for h in row["regional_history"]]
        if model.endswith("selective"):
            if not 0 < len(row["activations"]) < 3:
                raise ValueError("native selective subset growth missing")
            for activation in row["activations"]:
                events = evidence[activation["region"] - 1]
                if activation["iteration"] <= 0 or not any(
                    e["iteration"] == activation["iteration"] for e in events
                ):
                    raise ValueError("growth lacks native residual evidence")
        if model.endswith("fixed") and not any(evidence):
            raise ValueError("fixed trajectory did not reproduce native stagnation")
        signature = (
            value.tobytes(),
            row["work"],
            row["regional_history"],
            row["activations"],
            row["ledger"],
            row["communication"],
            row["routes"],
        )
        if model in baseline and baseline[model] != signature:
            raise ValueError("fresh process replay mismatch")
        baseline[model] = signature
        if model.startswith("R-"):
            control = indexed[("C-" + model[2:], row["repetition"])]
            flat = np.load(directory / control["sample"] / "solution.npy", allow_pickle=False)
            if not np.array_equal(value, flat) or any(
                row[k] != control[k] for k in ("work", "regional_history", "activations")
            ):
                raise ValueError("same-method flat control mismatch")
    # The pre-growth selective trajectory must equal the fixed trajectory.
    fixed = baseline["R-multilevel-fixed"][2]
    selective = baseline["R-multilevel-selective"]
    first = min(a["iteration"] for a in selective[3])
    for left, right in zip(fixed, selective[2], strict=True):
        if [p for p in left if p[0] <= first] != [p for p in right if p[0] <= first]:
            raise ValueError("selective observations changed before growth")
    return {
        "attempts_verified": len(rows),
        "flat_equivalence": True,
        "native_subset_growth": True,
        "deterministic_replays": True,
    }


def summary(rows):
    result = []
    for policy in POLICIES:
        samples = [
            r
            for r in rows
            if r["model"] == f"R-multilevel-{policy}" and r["sample_kind"] == "measured"
        ]
        row = samples[0]
        result.append(
            {
                "policy": policy,
                "samples": len(samples),
                "iterations": row["iterations"],
                "activations": row["activations"],
                "modules": row["module_count"],
                "weighted_visits": row["work"]["weighted_visits"],
                "seconds_median": statistics.median(r["seconds"] for r in samples),
                "seconds_range": [
                    min(r["seconds"] for r in samples),
                    max(r["seconds"] for r in samples),
                ],
                "max_error": max(r["error_relative"] for r in samples),
                "max_residual": max(r["residual_relative"] for r in samples),
                "peak_rss_bytes": max(r["supervisor_peak_rss_bytes"] for r in samples),
                "native_eligibility": [eligibility(h) for h in row["regional_history"]],
            }
        )
    return result


def run(output, repetitions):
    if repetitions < 1:
        raise ValueError("positive repetition count required")
    if any(os.environ.get(k) != "1" for k in study.THREADS):
        raise ValueError("one numerical thread required")
    output.mkdir(parents=True, exist_ok=False)
    paths = list((ROOT / "src/trinity").glob("*.py"))
    paths += [
        Path(__file__).resolve(),
        ROOT / "pyproject.toml",
        ROOT / "uv.lock",
        ROOT / "tests/test_poisson_localized.py",
        ROOT / "experiments/poisson_localized.md",
    ]
    paths += [
        ROOT / "experiments" / name
        for name in (
            "run_trinity_optimization.py",
            "run_poisson_scaling.py",
            "assess_poisson_scaling.py",
        )
    ]
    sources = {p.relative_to(ROOT).as_posix(): sha(p) for p in paths}
    with zipfile.ZipFile(output / "sources.zip", "w", zipfile.ZIP_DEFLATED) as archive:
        for p in paths:
            archive.write(p, p.relative_to(ROOT).as_posix())
    manifest = {
        "study": "localized-bars-v1",
        "exploratory": True,
        "created_at": datetime.now(UTC).isoformat(),
        "sources_sha256": sources,
        "python": platform.python_version(),
        "numpy": np.__version__,
        "scipy": scipy.__version__,
        "platform": platform.platform(),
        "numeric_threads": {k: os.environ[k] for k in study.THREADS},
        "repetitions": repetitions,
        "argv": sys.argv,
        "common_contract": {
            "n": 31,
            "method": "multilevel",
            "initial_value": 0,
            "outer_tolerance": 5e-13,
            "local_tolerance": 0.5,
            "external_residual_tolerance": 1e-10,
            "error_tolerance": 1e-8,
            "max_iterations": 2000,
            "seconds": 300,
            "rss_bytes": 512 * 1024**2,
            "max_modules": 32,
            "max_tier": 3,
            "restart": 20,
        },
    }
    write(output / "manifest.json", manifest)
    study.prepare(output, [(31, "localized-bars")])
    configs = [f"{execution}-multilevel-{p}" for p in POLICIES for execution in ("R", "C")]
    rows = []
    # One warmup, rotated measured pairs, then an explicit fresh-process replay.
    for repetition in range(-1, repetitions + 1):
        offset = (repetition + 1) % len(configs)
        ordered = configs[offset:] + configs[:offset]
        if repetition % 2:
            ordered = ordered[::-1]
        for model in ordered:
            sample = f"{model}_{repetition}"
            row = study.isolated(output / CASE, output / CASE / sample, model)
            row.update(
                sample=sample,
                repetition=repetition,
                sample_kind="warmup"
                if repetition == -1
                else "replay"
                if repetition == repetitions
                else "measured",
            )
            rows.append(row)
            write(output / "rows.json", rows)
            print(
                json.dumps(
                    {
                        k: row.get(k)
                        for k in ("model", "repetition", "passed", "iterations", "error")
                    }
                ),
                flush=True,
            )
    verified = check_records(output, rows)
    write(output / "summary.json", {"verification": verified, "policies": summary(rows)})
    manifest["sources_stable"] = all(sha(ROOT / name) == h for name, h in sources.items())
    if not manifest["sources_stable"]:
        raise ValueError("sources changed during experiment")
    manifest["artifacts_sha256"] = {
        p.relative_to(output).as_posix(): sha(p)
        for p in output.rglob("*")
        if p.is_file() and p.name != "manifest.json"
    }
    write(output / "manifest.json", manifest)


def verify(output):
    manifest = json.loads((output / "manifest.json").read_text())
    for name, digest in manifest["artifacts_sha256"].items():
        if sha(output / name) != digest:
            raise ValueError(f"artifact changed: {name}")
    with zipfile.ZipFile(output / "sources.zip") as archive:
        for name, digest in manifest["sources_sha256"].items():
            if hashlib.sha256(archive.read(name)).hexdigest() != digest:
                raise ValueError(f"source snapshot changed: {name}")
    rows = json.loads((output / "rows.json").read_text())
    expected = {
        (f"{e}-multilevel-{p}", r)
        for p in POLICIES
        for e in ("R", "C")
        for r in range(-1, manifest["repetitions"] + 1)
    }
    if len(rows) != len(expected) or {(r["model"], r["repetition"]) for r in rows} != expected:
        raise ValueError("missing or duplicate attempts")
    result = check_records(output, rows)
    if summary(rows) != json.loads((output / "summary.json").read_text())["policies"]:
        raise ValueError("summary mismatch")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--verify", type=Path)
    parser.add_argument("--repetitions", type=int, default=3)
    args = parser.parse_args()
    if args.verify:
        print(json.dumps(verify(args.verify.resolve())))
    elif args.output:
        run(args.output.resolve(), args.repetitions)
    else:
        parser.error("--output or --verify required")
