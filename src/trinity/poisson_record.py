"""Isolated-process Poisson protocol, resource supervision and failure-preserving evidence."""

import argparse
import csv
import json
import os
import platform
import runpy
import subprocess
import sys
import time
import uuid
import zipfile
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

from .architecture_record import run_regression
from .poisson_resources import (
    close_worker_process,
    open_worker_process,
    process_memory,
    terminate_worker_process,
)
from .poisson_runtime import execute_numeric
from .poisson_spec import MODELS, PROTOCOL_ID, NumericArray, NumericBudget, PoissonTask, digest
from .poisson_verify import (
    audit_evidence,
    evaluate_solution,
    make_task,
    reference_problem,
    verify_geometry_contract,
)
from .protocol_record import collect_provenance

SOURCES = (
    "experiments/poisson_v0_3.md",
    "docs/Trinity_Evidencia_v0_2.md",
    "experiments/audit_architecture_v0_2.py",
    "experiments/audit_poisson_v0_3.py",
    "docs/Trinity_Protocolo_Arquitectura_v0_2.md",
    "experiments/architecture_flow_v0_2.md",
    "references/Trinity_Comportamiento_v0_1.md",
    "README.md",
    "docs/RESEARCH_ROADMAP.md",
    "docs/reproducibilidad.md",
    "notebooks/00_environment_check.ipynb",
    "notebooks/01_core_verification.ipynb",
    *(
        f"artifacts/baselines/architecture_v0_2_20261018_run01/{name}"
        for name in (
            "manifest.json",
            "report.json",
            "summary.md",
            "regression.json",
            "benchmark.csv",
            "sources.zip",
            "evidence.zip",
            "audit.json",
        )
    ),
)


def write_json(path, value):
    payload = json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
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


def await_startup_json(path, timeout=10):
    deadline = time.monotonic() + timeout
    while True:
        value = read_startup_json(path)
        if value is not None:
            return value
        if time.monotonic() >= deadline:
            raise TimeoutError("supervisor startup confirmation unavailable")
        time.sleep(0.005)


def load_task(input_dir, model):
    with np.load(input_dir / "problem.npz", allow_pickle=False) as data:
        configuration = json.loads((input_dir / "contract.json").read_text(encoding="utf-8"))
        incidence = configuration["rotated" if model == "T-rotada" else "patches"]
        return PoissonTask(
            "poisson",
            NumericArray.pack(data["data"]),
            tuple(map(int, data["indices"])),
            tuple(map(int, data["indptr"])),
            NumericArray.pack(data["rhs"]),
            tuple((name, tuple(indices)) for name, indices in incidence),
            NumericBudget(**configuration["budget"]),
        )


def export_evidence(path, evidence):
    blobs = evidence["blobs"]
    record = {**evidence, "blobs": {k: {"shape": v.shape} for k, v in blobs.items()}}
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("record.json", json.dumps(record, allow_nan=False))
        for key, packet in blobs.items():
            archive.writestr(f"blobs/{key}.bin", packet.data)


def read_evidence(path):
    with zipfile.ZipFile(path) as archive:
        if archive.testzip() is not None:
            raise ValueError("damaged evidence ZIP")
        record = json.loads(archive.read("record.json"))
        record["blobs"] = {
            k: NumericArray(tuple(v["shape"]), archive.read(f"blobs/{k}.bin"))
            for k, v in record["blobs"].items()
        }
        return record


def worker(input_dir, output, model, profile=False):
    # Windows virtual-environment launchers can be a different PID from this interpreter.
    write_json(
        output / "ready.json",
        {"pid": os.getpid(), "model": model, "token": os.environ.get("TRINITY_SAMPLE_TOKEN")},
    )
    if os.environ.get("TRINITY_SAMPLE_TOKEN"):
        admission = await_startup_json(output / "admitted.json")
        if admission.get("token") != os.environ["TRINITY_SAMPLE_TOKEN"]:
            raise ValueError("supervisor admission token mismatch")
    task = load_task(input_dir, model)
    row, value, evidence = execute_numeric(task, model, python_profile=profile)
    export_start = time.perf_counter()
    np.save(output / "solution.npy", value, allow_pickle=False)
    export_evidence(output / "evidence.zip", evidence)
    row["export_seconds"] = time.perf_counter() - export_start
    row["environment"] = {
        "pid": os.getpid(),
        "python": platform.python_version(),
        "numpy": np.__version__,
        "threads": {
            k: os.environ.get(k)
            for k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS")
        },
    }
    write_json(output / "sample.json", row)
    return 0 if row["passed"] else 1


def isolated_sample(input_dir, output, model, *, profile=False, budget=None):
    budget = NumericBudget() if budget is None else budget
    output.mkdir()
    command = [
        sys.executable,
        "-m",
        "trinity.poisson_record",
        "--worker",
        str(input_dir.resolve()),
        str(output.resolve()),
        model,
    ]
    if profile:
        command.append("--profile")
    token = uuid.uuid4().hex
    env = {
        **os.environ,
        "OPENBLAS_NUM_THREADS": "1",
        "OMP_NUM_THREADS": "1",
        "MKL_NUM_THREADS": "1",
        "BLIS_NUM_THREADS": "1",
        "VECLIB_MAXIMUM_THREADS": "1",
        "TRINITY_SAMPLE_TOKEN": token,
    }
    started = time.perf_counter()
    termination, peak = None, 0
    worker_handle, worker_pid = None, None
    with (
        (output / "stdout.log").open("w", encoding="utf-8") as stdout,
        (output / "stderr.log").open("w", encoding="utf-8") as stderr,
    ):
        process = subprocess.Popen(command, env=env, stdout=stdout, stderr=stderr)
        while process.poll() is None:
            ready = output / "ready.json"
            if worker_pid is None and ready.exists():
                announced = read_startup_json(ready)
                if announced is not None:
                    if announced["token"] != token or announced["model"] != model:
                        termination = "supervisor_identity_mismatch"
                    else:
                        worker_pid = announced["pid"]
                        if os.name == "nt":
                            worker_handle = open_worker_process(worker_pid)
                        write_json(output / "admitted.json", {"token": token, "pid": worker_pid})
            if os.name == "nt":
                if worker_handle is not None:
                    try:
                        memory = process_memory(worker_handle)
                        peak = max(peak, memory["peak_rss_bytes"])
                    except OSError:
                        if process.poll() is None and not (output / "sample.json").exists():
                            termination = "supervisor_memory_unavailable"
                    if peak > budget.max_rss_bytes:
                        termination = "supervisor_memory_budget"
            if time.perf_counter() - started > budget.timeout:
                termination = "supervisor_deadline"
            if termination:
                if os.name == "nt":
                    # Kill the launcher and its interpreter even if admission has not happened.
                    subprocess.run(
                        ["taskkill", "/PID", str(process.pid), "/T", "/F"],
                        capture_output=True,
                        timeout=10,
                        check=False,
                    )
                    if worker_handle is not None:
                        terminate_worker_process(worker_handle)
                else:
                    process.kill()
                process.wait()
                break
            try:
                process.wait(timeout=0.02)
            except subprocess.TimeoutExpired:
                pass
    if worker_handle is not None:
        close_worker_process(worker_handle)
    elapsed = time.perf_counter() - started
    record = output / "sample.json"
    row = (
        json.loads(record.read_text(encoding="utf-8"))
        if record.exists()
        else {"model": model, "passed": False, "error": "worker failed before complete record"}
    )
    row.update(
        process_seconds=elapsed,
        supervisor_peak_rss_bytes=peak,
        supervised_pid=worker_pid,
        worker_returncode=process.returncode,
        command_argv=command,
    )
    if termination or process.returncode:
        row.update(passed=False, error=termination or row.get("error") or "worker failure")
    elif (
        worker_pid is None
        or worker_pid != row["environment"]["pid"]
        or (os.name == "nt" and not peak)
    ):
        row.update(passed=False, error="real worker supervision incomplete")
    write_json(output / "supervisor.json", row)
    return row


def distributions(rows):
    summaries = []
    for model in MODELS:
        selected = [r for r in rows if r["model"] == model and r["sample_kind"] == "measured"]
        if not selected:
            continue
        metrics = {}
        for field in (
            "seconds",
            "process_seconds",
            "peak_rss_bytes",
            "messages",
            "transmitted_bytes",
            "iterations",
            "modules",
        ):
            values = [r[field] for r in selected if field in r and r[field] is not None]
            if values:
                metrics[field] = {
                    "median": float(np.median(values)),
                    "p05": float(np.quantile(values, 0.05)),
                    "p95": float(np.quantile(values, 0.95)),
                    "min": min(values),
                    "max": max(values),
                }
        for field in ("local_solves", "global_nonzero_visits", "local_nonzero_visits"):
            metrics[field] = {
                "median": float(np.median([r.get("work", {}).get(field, 0) for r in selected]))
            }
        summaries.append(
            {
                "model": model,
                "samples": len(selected),
                "failures": sum(not r["passed"] for r in selected),
                "metrics": metrics,
            }
        )
    return summaries


def render_summary(report, accepted):
    lines = [
        f"# {PROTOCOL_ID}",
        "",
        f"Corrida aceptada: {accepted}.",
        f"Etapa: {report['stage']}; muestras medidas: {report['measured_samples']}.",
        f"Regresión: {report['regression']['passed']}.",
        "",
        "| Variante | Fallos | Mediana (s) | Residuo máximo | Memoria pico (MiB) | Mensajes |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for group in report["distributions"]:
        m = group["metrics"]
        residuals = [
            r.get("evaluation", {}).get("residual_relative", 0)
            for r in report["rows"]
            if r["model"] == group["model"] and r["sample_kind"] == "measured"
        ]
        lines.append(
            f"| {group['model']} | {group['failures']} | "
            f"{m.get('seconds', {}).get('median', 0):.6g} | {max(residuals, default=0):.3g} | "
            f"{m.get('peak_rss_bytes', {}).get('median', 0) / 1024**2:.2f} | "
            f"{m.get('messages', {}).get('median', 0):g} |"
        )
    lines += [
        "",
        "## Resultado y límites",
        "",
        report["conclusion"],
        "",
        "Los tiempos de la tabla incluyen validación, geometría, cómputo, certificados,",
        "trazas y cierre. Arranque/importaciones y exportación se registran por separado;",
        "process_seconds incluye el proceso completo. La memoria es el máximo del SO,",
        "no solo asignaciones Python. Los percentiles son empíricos.",
        "",
        "La ejecución es local, serial y determinista, sobre una sola malla con amplio",
        "solapamiento. No acredita escalabilidad, aprendizaje ni propiedades cuánticas.",
        "",
        "[Informe](report.json) · [Procedencia](manifest.json) · [Regresión](regression.json) ·",
        "[Evidencia](evidence.zip) · [Fuentes](sources.zip) · [Mediciones](benchmark.csv)",
        "",
    ]
    return "\n".join(lines)


def execute_poisson_protocol(
    output, command, *, root=None, repetitions=30, stage="all", regression=True
):
    if type(repetitions) is not int or repetitions < 1 or stage not in {"fixed", "all"}:
        raise ValueError("invalid Poisson schedule")
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    protocol_started = time.perf_counter()
    root = Path(root).resolve() if root else Path(__file__).resolve().parents[2]
    manifest = collect_provenance(
        root, command, protocol_id=PROTOCOL_ID, additional_sources=SOURCES
    )
    manifest.update(accepted=False, artifacts_complete=False, artifacts_sha256={})
    with zipfile.ZipFile(output / "sources.zip", "w", zipfile.ZIP_DEFLATED) as archive:
        for name, expected in manifest["hashes_sha256"].items():
            data = (root / name).read_bytes()
            if digest(data) != expected:
                raise RuntimeError(f"source changed before archive: {name}")
            archive.writestr(name, data)
    baseline = runpy.run_path(str(root / "experiments/audit_architecture_v0_2.py"))["audit"](
        root / "artifacts/baselines/architecture_v0_2_20261018_run01"
    )
    write_json(output / "baseline_audit.json", baseline)
    regression_record = (
        run_regression(root) if regression else {"executed": False, "passed": False, "runs": []}
    )
    write_json(output / "regression.json", regression_record)
    start = time.perf_counter()
    matrix, rhs, exact = reference_problem()
    geometry_report = verify_geometry_contract()
    write_json(output / "geometry.json", geometry_report)
    task = make_task(matrix, rhs)
    rotated_task = make_task(matrix, rhs, rotated=True)
    input_dir = output / "input"
    input_dir.mkdir()
    np.savez(
        input_dir / "problem.npz",
        data=matrix.data,
        indices=matrix.indices,
        indptr=matrix.indptr,
        rhs=rhs,
    )
    write_json(
        input_dir / "contract.json",
        {"patches": task.patches, "rotated": rotated_task.patches, "budget": asdict(task.budget)},
    )
    np.save(output / "reference.npy", exact, allow_pickle=False)
    construction_seconds = time.perf_counter() - start
    samples = output / "samples"
    samples.mkdir()
    rows, checks, errors, equality = (
        [],
        [
            {
                "name": "P0-baseline",
                "passed": baseline["passed"],
                "error": None if baseline["passed"] else baseline["errors"],
            }
        ],
        [],
        {},
    )
    external_seconds = 0.0
    fixed_ok = True
    for phase, models in (("fixed", MODELS[:4]), ("activation", MODELS[4:])):
        if phase == "activation" and (stage != "all" or not fixed_ok):
            break
        schedule = [("warmup", -1, model) for model in models]
        for repetition in range(repetitions):
            shift = repetition % len(models)
            schedule.extend(
                ("measured", repetition, model) for model in models[shift:] + models[:shift]
            )
        # One separate tracemalloc pass per variant; excluded from measured distributions.
        schedule.extend(("profile", -2, model) for model in models)
        for kind, repetition, model in schedule:
            identity = f"{model}_{kind}_{repetition if repetition >= 0 else 0:02d}"
            folder = samples / identity
            row = isolated_sample(
                input_dir, folder, model, profile=kind == "profile", budget=task.budget
            )
            row.update(sample_id=identity, sample_kind=kind, repetition=repetition)
            sample_task = rotated_task if model == "T-rotada" else task
            evaluation_start = time.perf_counter()
            try:
                solution = np.load(folder / "solution.npy", allow_pickle=False)
                row["evaluation"] = evaluate_solution(solution, rhs, exact)
                if row["passed"]:
                    if row["problem_sha256"] != sample_task.problem_sha256:
                        raise ValueError("worker input identity changed")
                    if any(v != "1" for v in row["environment"]["threads"].values()):
                        raise ValueError("noncanonical numerical thread configuration")
                    evidence = read_evidence(folder / "evidence.zip")
                    row["evidence_audit"] = audit_evidence(sample_task, row, solution, evidence)
                    if model in {"C-HG", "T-fija"}:
                        key = (kind, repetition)
                        signatures = [r["combined_sha256"] for r in evidence["rounds"]]
                        prior = equality.setdefault(key, signatures)
                        if prior != signatures:
                            raise ValueError("C-HG/T-fija intermediate corrections differ")
                    if not row["evaluation"]["passed"]:
                        raise ValueError("external solution rejected")
                    if row["peak_rss_bytes"] is None:
                        raise ValueError("OS memory metric unavailable")
                    if row["accounting_error_seconds"] > max(0.001, 0.01 * row["seconds"]):
                        raise ValueError("incomplete phase accounting")
            except Exception as error:
                row.update(passed=False, error=f"{type(error).__name__}: {error}")
            external_seconds += time.perf_counter() - evaluation_start
            rows.append(row)
            checks.append({"name": identity, "passed": row["passed"], "error": row["error"]})
            if phase == "fixed" and not row["passed"]:
                fixed_ok = False
            write_json(folder / "evaluation.json", row)
            write_json(
                output / "progress.json",
                {"finished_samples": len(rows), "last_sample": identity, "passed": row["passed"]},
            )
            if len(rows) % 10 == 0:
                print(
                    f"Poisson: {len(rows)} muestras terminadas; última {identity}: {row['passed']}",
                    flush=True,
                )
    groups = distributions(rows)
    by_model = {g["model"]: g["metrics"] for g in groups}
    savings = None
    if "T-selectiva" in by_model and "T-completa" in by_model:
        full, selected = by_model["T-completa"], by_model["T-selectiva"]
        solve_ratio = selected["local_solves"]["median"] / full["local_solves"]["median"]
        visits_ratio = (
            selected["global_nonzero_visits"]["median"] + selected["local_nonzero_visits"]["median"]
        ) / (full["global_nonzero_visits"]["median"] + full["local_nonzero_visits"]["median"])
        time_ratio = selected["seconds"]["median"] / full["seconds"]["median"]
        savings = {
            "local_solve_ratio": solve_ratio,
            "nonzero_visit_ratio": visits_ratio,
            "time_ratio": time_ratio,
            "threshold_met": solve_ratio <= 0.9 and visits_ratio <= 0.9 and time_ratio <= 1.05,
        }
    conclusion = "Comparación incompleta: consultar fallos y límites del informe."
    if savings is not None:
        activations = sum(
            len(r.get("activations", []))
            for r in rows
            if r["model"] == "T-selectiva" and r["sample_kind"] == "measured"
        )
        conclusion = (
            f"Criterio de ahorro selectiva/completa: {savings['threshold_met']}. "
            f"Cocientes de resoluciones locales: {savings['local_solve_ratio']:.4f}, "
            f"visitas a no ceros: {savings['nonzero_visit_ratio']:.4f}, "
            f"tiempo: {savings['time_ratio']:.4f}. "
            f"Solicitudes selectivas registradas: {activations}. "
            "Si no hubo solicitudes, se evaluó una política que conservó la estructura fija; "
            "su capacidad de detectar estancamientos exige otros problemas. "
            "El ahorro frente a activar todo no implica ventaja frente al control CG o hipergrafo."
        )
    measured = [r for r in rows if r["sample_kind"] == "measured"]
    paired_ratios = {}
    by_repeat = {(r["model"], r["repetition"]): r for r in measured}
    for numerator, denominator in (
        ("T-fija", "C-HG"),
        ("T-fija", "C-CG"),
        ("T-rotada", "T-fija"),
        ("T-selectiva", "T-completa"),
    ):
        ratios = [
            by_repeat[(numerator, k)]["seconds"] / by_repeat[(denominator, k)]["seconds"]
            for k in range(repetitions)
            if (numerator, k) in by_repeat
            and (denominator, k) in by_repeat
            and by_repeat[(numerator, k)]["passed"]
            and by_repeat[(denominator, k)]["passed"]
        ]
        if ratios:
            paired_ratios[f"{numerator}/{denominator}"] = {
                "ratios": ratios,
                "median": float(np.median(ratios)),
                "p05": float(np.quantile(ratios, 0.05)),
                "p95": float(np.quantile(ratios, 0.95)),
            }
    canonical_run = stage == "all" and repetitions == 30 and len(measured) == 180
    report = {
        "protocol_id": PROTOCOL_ID,
        "stage": stage,
        "canonical": canonical_run,
        "configuration": {
            "repetitions": repetitions,
            "budget": asdict(task.budget),
            "problem_sha256": task.problem_sha256,
            "input_sha256": {p.name: digest(p.read_bytes()) for p in input_dir.iterdir()},
            "patches": task.patches,
            "rotated_patches": rotated_task.patches,
        },
        "geometry": geometry_report,
        "construction_seconds": construction_seconds,
        "external_audit_seconds": external_seconds,
        "checks": checks,
        "rows": rows,
        "measured_samples": len(measured),
        "distributions": groups,
        "paired_time_ratios": paired_ratios,
        "selective_savings": savings,
        "conclusion": conclusion,
        "errors": errors,
        "regression": {k: regression_record[k] for k in ("executed", "passed")},
        "hardware": {
            "platform": platform.platform(),
            "processor": platform.processor(),
            "logical_cpus": os.cpu_count(),
        },
        "passed": all(c["passed"] for c in checks) and canonical_run,
    }
    export_start = time.perf_counter()
    with (output / "benchmark.csv").open("w", encoding="utf-8", newline="") as stream:
        fields = [
            "sample_id",
            "sample_kind",
            "model",
            "repetition",
            "passed",
            "error",
            "seconds",
            "process_seconds",
            "export_seconds",
            "peak_rss_bytes",
            "rss_increase_bytes",
            "python_peak_bytes",
            "iterations",
            "messages",
            "transmitted_bytes",
            "modules",
            "work",
            "phases_seconds",
            "evaluation",
        ]
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow(
                {
                    k: json.dumps(row[k], sort_keys=True)
                    if isinstance(row.get(k), dict)
                    else row.get(k)
                    for k in fields
                }
            )
    with (output / "history.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(("sample_id", "iteration", "residual_relative", "active_patches"))
        for row in rows:
            for entry in row.get("history", []):
                writer.writerow(
                    (
                        row["sample_id"],
                        entry["iteration"],
                        entry["residual_relative"],
                        json.dumps(entry.get("active_patches", [])),
                    )
                )
    with zipfile.ZipFile(output / "evidence.zip", "w", zipfile.ZIP_DEFLATED) as archive:
        for folder in sorted(samples.iterdir()):
            for path in folder.iterdir():
                archive.write(path, path.relative_to(output).as_posix())
        for path in input_dir.iterdir():
            archive.write(path, path.relative_to(output).as_posix())
        archive.write(output / "reference.npy", "evaluator/reference.npy")
    report["protocol_export_seconds"] = time.perf_counter() - export_start
    report["protocol_elapsed_seconds"] = time.perf_counter() - protocol_started
    for name, expected in manifest["hashes_sha256"].items():
        if digest((root / name).read_bytes()) != expected:
            manifest["errors"].append(f"source changed during execution: {name}")
    accepted = (
        report["passed"]
        and regression_record["passed"]
        and manifest["complete"]
        and not manifest["errors"]
    )
    manifest.update(
        accepted=accepted,
        artifacts_complete=True,
        finished_at=datetime.now(UTC).isoformat(),
        milestones={f"P{i}": "verified" if accepted else "not_closed" for i in range(6)},
    )
    write_json(output / "report.json", report)
    (output / "summary.md").write_text(render_summary(report, accepted), encoding="utf-8")
    manifest["artifacts_sha256"] = {
        p.name: digest(p.read_bytes())
        for p in output.iterdir()
        if p.is_file() and p.name != "manifest.json"
    }
    write_json(output / "manifest.json", manifest)
    return {
        "passed": accepted,
        "output": str(output.resolve()),
        "measured_samples": len(measured),
        "failed_checks": [c["name"] for c in checks if not c["passed"]],
        "errors": errors + manifest["errors"],
        "conclusion": conclusion,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--worker", action="store_true", required=True)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("model", choices=MODELS)
    parser.add_argument("--profile", action="store_true")
    args = parser.parse_args()
    raise SystemExit(worker(args.input, args.output, args.model, args.profile))
