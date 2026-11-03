"""Exclusive H1-H5 records, full regression evidence and exact dirty-source archive."""

import asyncio
import csv
import hashlib
import json
import subprocess
import sys
import zipfile
from datetime import UTC, datetime
from pathlib import Path

from .protocol_architecture import PROTOCOL_ID, SOURCES, run_architecture_protocol
from .protocol_record import collect_provenance


def run_regression(root, *, timeout=300):
    commands = [
        [sys.executable, "-m", "pytest", "-q"],
        [sys.executable, "-m", "ruff", "check", "."],
        [sys.executable, "-m", "ruff", "format", "--check", "."],
    ]
    runs = []
    for command in commands:
        try:
            result = subprocess.run(
                command,
                cwd=root,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout,
                check=False,
            )
            runs.append(
                {
                    "command": command,
                    "returncode": result.returncode,
                    "stdout": result.stdout,
                    "stderr": result.stderr,
                }
            )
        except (OSError, subprocess.TimeoutExpired) as error:
            runs.append({"command": command, "returncode": None, "error": str(error)})
    return {"executed": True, "passed": all(r["returncode"] == 0 for r in runs), "runs": runs}


def _json(path, value):
    path.write_text(
        json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8"
    )


def _summary(report, manifest):
    lines = [
        f"# {PROTOCOL_ID}",
        "",
        f"Etapa: {report['stage']}.",
        f"Aceptada: {manifest['accepted']}; regresión: {report['regression']['passed']}.",
        f"Comprobaciones: {len(report['checks'])}; fallidas: {len(report['failed_checks'])}.",
        "",
        "| Hito | Estado de la corrida |",
        "| --- | --- |",
    ]
    lines.extend(f"| {h} | {status} |" for h, status in manifest["milestones"].items())
    lines += [
        "",
        "## Discrepancias documentales",
        "",
        "La auditoría confirma 259 instancias, 229 bolas distintas, centros hasta 3r y",
        "bolas hasta 4r. Los paralelos de las ecuaciones son paralelos a XZ.",
        "La interpretación operativa está fijada por la errata controlada v0.1; las",
        "contradicciones literales de la fuente se conservan y document_conformity",
        "permanece false. La intención visual de los paralelos requiere revisión editorial.",
        "",
    ]
    benchmark = report["runs"].get("H5")
    if benchmark:
        lines += [
            "## Reducción entera",
            "",
            f"Malla canónica: {benchmark['canonical']}.",
            "Tiempos incluyen preparación y cierre. Memoria: asignaciones Python, no RSS.",
            "Cuantiles empíricos; no son intervalos de confianza ni prueban ventaja.",
            "",
            "| N | Modelo | Fallos | Mediana (s) | p05 (s) | p95 (s) | Mensajes |",
            "| ---: | --- | ---: | ---: | ---: | ---: | ---: |",
        ]
        for row in benchmark["distributions"]:
            t = row["seconds"]
            lines.append(
                f"| {row['size']} | {row['model']} | {row['failures']} | "
                f"{t['median']:.6g} | {t['p05']:.6g} | {t['p95']:.6g} | "
                f"{row['messages']['median']:g} |"
            )
    lines += [
        "",
        "## Límites",
        "",
        *[f"- {v}" for v in report["limitations"]],
        "",
        "[Comprobaciones y eventos](report.json) · [Regresión](regression.json) ·",
        "[Fuentes exactas](sources.zip) · [Procedencia y hashes](manifest.json)",
        "",
    ]
    if report["errors"] or manifest["errors"] or report["failed_checks"]:
        lines += [
            "## Fallos",
            "",
            *[f"- {e}" for e in report["errors"] + manifest["errors"]],
            *[f"- {e}" for e in report["failed_checks"]],
            "",
        ]
    return "\n".join(lines)


def execute_architecture_protocol(
    output,
    command,
    *,
    root=None,
    stage="behavior",
    sizes=(16, 64, 256),
    repetitions=30,
    regression=True,
):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    root = Path(root).resolve() if root else Path(__file__).resolve().parents[2]
    manifest = collect_provenance(
        root, command, protocol_id=PROTOCOL_ID, additional_sources=SOURCES
    )
    manifest.update(artifacts_complete=False, artifacts_sha256={}, milestones={})
    # Archive before computation, verify again afterwards. Changes never become a
    # mixed accepted snapshot, and the original source bytes remain recoverable.
    try:
        with zipfile.ZipFile(output / "sources.zip", "w", zipfile.ZIP_DEFLATED) as archive:
            for relative, expected in manifest["hashes_sha256"].items():
                data = (root / relative).read_bytes()
                if hashlib.sha256(data).hexdigest() != expected:
                    raise RuntimeError(f"Source changed before archive: {relative}")
                archive.writestr(relative, data)
    except Exception as error:
        manifest["errors"].append(f"Source archive: {error}")
    evidence = (
        run_regression(root) if regression else {"executed": False, "passed": False, "runs": []}
    )
    try:
        report = asyncio.run(
            run_architecture_protocol(stage=stage, sizes=sizes, repetitions=repetitions)
        )
    except Exception as error:
        report = {
            "stage": stage,
            "passed": False,
            "completed": False,
            "checks": [],
            "failed_checks": [],
            "runs": {},
            "limitations": [],
            "errors": [{"type": type(error).__name__, "message": str(error)}],
        }
    report["regression"] = {k: evidence[k] for k in ("executed", "passed")}
    try:
        _json(output / "report.json", report)
        _json(output / "regression.json", evidence)
        benchmark = report["runs"].get("H5")
        if benchmark:
            rows = [
                {**row, "budget": json.dumps(row["budget"], sort_keys=True)}
                for row in benchmark["rows"]
            ]
            if rows:
                fields = sorted(set().union(*(row.keys() for row in rows)))
                with (output / "benchmark.csv").open("w", encoding="utf-8", newline="") as stream:
                    writer = csv.DictWriter(stream, fieldnames=fields)
                    writer.writeheader()
                    writer.writerows(rows)
        for relative, expected in manifest["hashes_sha256"].items():
            if hashlib.sha256((root / relative).read_bytes()).hexdigest() != expected:
                raise RuntimeError(f"Source changed during run: {relative}")
        manifest["artifacts_complete"] = (output / "sources.zip").is_file()
    except Exception as error:
        manifest["errors"].append(f"Artifact generation: {type(error).__name__}: {error}")
    manifest["accepted"] = (
        report["passed"]
        and evidence["passed"]
        and manifest["complete"]
        and manifest["artifacts_complete"]
        and not manifest["errors"]
    )
    for h in ("H1", "H2", "H3", "H4", "H5"):
        status = "not_requested"
        if h in report["runs"]:
            status = "verified" if manifest["accepted"] else "not_closed"
            if h == "H5" and not report["runs"][h].get("canonical", False):
                status = "custom_run_only"
        manifest["milestones"][h] = status
    manifest["finished_at"] = datetime.now(UTC).isoformat()
    try:
        (output / "summary.md").write_text(_summary(report, manifest), encoding="utf-8")
    except Exception as error:
        manifest["errors"].append(f"Summary export: {error}")
        manifest["accepted"] = False
        manifest["artifacts_complete"] = False
        manifest["milestones"] = {
            h: "not_closed" if s == "verified" else s for h, s in manifest["milestones"].items()
        }
    for path in sorted(output.iterdir()):
        if path.is_file() and path.name != "manifest.json":
            manifest["artifacts_sha256"][path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
    _json(output / "manifest.json", manifest)
    return {
        "passed": manifest["accepted"],
        "output": str(output.resolve()),
        "checks": len(report["checks"]),
        "failed_checks": report["failed_checks"],
        "milestones": manifest["milestones"],
        "errors": report["errors"] + manifest["errors"],
    }
