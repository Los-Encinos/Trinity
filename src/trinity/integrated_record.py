"""Exclusive v0.2 artifacts: full regression, input contracts and replayable traces."""

import asyncio
import csv
import hashlib
import json
import zipfile
from datetime import UTC, datetime
from pathlib import Path

from .architecture_record import run_regression
from .protocol_integrated import PROTOCOL_ID, SCENARIOS, SOURCES, run_integrated_protocol
from .protocol_record import collect_provenance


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
        "| Hito | Estado |",
        "| --- | --- |",
        *[f"| {name} | {state} |" for name, state in manifest["milestones"].items()],
        "",
        "El motor recibió problemas y operandos sin respuestas esperadas. Las referencias",
        "se calcularon fuera del motor; cada operación produjo un certificado independiente.",
        "",
        f"Conformidad con la errata: {report.get('errata_conformity', False)}.",
        "La conformidad literal de las fuentes originales sigue siendo false; se conservan",
        "las discrepancias de 259/229, 3r/4r y XY/XZ. La mediación de la envolvente es una",
        "política experimental explícita; no crea progenitura ficticia.",
        "",
    ]
    benchmark = report["runs"].get("A2-benchmark")
    if benchmark:
        lines += [
            "## Flujos aritméticos",
            "",
            f"Malla canónica: {benchmark['canonical']}; "
            f"contratos iguales: {benchmark['equal_contracts']}.",
            "Tiempos incluyen preparación, validación, trazas y cierre. Memoria Python, no RSS.",
            "Cada arquitectura ejecuta el mismo DAG; los mensajes son admisiones reales en colas.",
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
        *[f"- {item}" for item in report["limitations"]],
        "",
        "El cierre se refiere a esta arquitectura local y sus políticas versionadas.",
        "Permanecen pendientes aprendizaje, centroides generales, R2/QG1, persistencia",
        "tras reinicio, transporte distribuido y fidelidad del renderer visual.",
        "",
        "[Comprobaciones](report.json) · [Regresión](regression.json) ·",
        "[Mensajes, certificados y estados](evidence.zip) · [Fuentes exactas](sources.zip) ·",
        "[Procedencia y hashes](manifest.json)",
        "",
    ]
    if report["failed_checks"] or report["errors"] or manifest["errors"]:
        lines += [
            "## Fallos",
            "",
            *[f"- {v}" for v in report["failed_checks"]],
            *[f"- {v}" for v in report["errors"] + manifest["errors"]],
            "",
        ]
    return "\n".join(lines)


def execute_integrated_protocol(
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
    manifest.update(accepted=False, artifacts_complete=False, artifacts_sha256={}, milestones={})
    try:
        with zipfile.ZipFile(output / "sources.zip", "w", zipfile.ZIP_DEFLATED) as archive:
            for relative, expected in manifest["hashes_sha256"].items():
                data = (root / relative).read_bytes()
                if hashlib.sha256(data).hexdigest() != expected:
                    raise RuntimeError(f"Source changed before archive: {relative}")
                archive.writestr(relative, data)
    except Exception as error:
        manifest["errors"].append(f"Source archive: {type(error).__name__}: {error}")
    evidence = (
        run_regression(root) if regression else {"executed": False, "passed": False, "runs": []}
    )

    async def bounded():
        async with asyncio.timeout(900):
            return await run_integrated_protocol(stage=stage, sizes=sizes, repetitions=repetitions)

    try:
        report = asyncio.run(bounded())
    except Exception as error:
        report = {
            "protocol_id": PROTOCOL_ID,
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
        with zipfile.ZipFile(output / "evidence.zip", "w", zipfile.ZIP_DEFLATED) as archive:
            for scenario, records in report["runs"].items():
                if not scenario.startswith("A2-") or scenario == "A2-benchmark":
                    continue
                for label, record in tuple(records.items()):
                    path = f"{scenario}/{label}.json"
                    archive.writestr(path, json.dumps(record, ensure_ascii=False, allow_nan=False))
                    records[label] = {
                        "evidence": f"evidence.zip::{path}",
                        "messages": sum(e["kind"] == "DELIVERY" for e in record.get("events", [])),
                        **{
                            k: record[k]
                            for k in (
                                "modules",
                                "births",
                                "reuses",
                                "pending",
                                "reservations",
                                "live_actors",
                            )
                            if k in record
                        },
                    }
            benchmark = report["runs"].get("A2-benchmark")
            if benchmark:
                for row in benchmark["rows"]:
                    record = row.pop("evidence", None)
                    if record is not None:
                        path = f"benchmark/{row['size']}/{row['repetition']}/{row['model']}.json"
                        archive.writestr(
                            path, json.dumps(record, ensure_ascii=False, allow_nan=False)
                        )
                        row["evidence"] = f"evidence.zip::{path}"
                fields = sorted(set().union(*(row.keys() for row in benchmark["rows"])))
                with (output / "benchmark.csv").open("w", encoding="utf-8", newline="") as stream:
                    writer = csv.DictWriter(stream, fieldnames=fields)
                    writer.writeheader()
                    for row in benchmark["rows"]:
                        writer.writerow(
                            {**row, "budget": json.dumps(row["budget"], sort_keys=True)}
                        )
        _json(output / "report.json", report)
        _json(output / "regression.json", evidence)
        for relative, expected in manifest["hashes_sha256"].items():
            if hashlib.sha256((root / relative).read_bytes()).hexdigest() != expected:
                raise RuntimeError(f"Source changed during run: {relative}")
        manifest["artifacts_complete"] = (output / "sources.zip").is_file()
    except Exception as error:
        manifest["errors"].append(f"Artifact generation: {type(error).__name__}: {error}")
        # Preserve numeric evidence even if compression or CSV generation failed.
        _json(output / "report.json", report)
        _json(output / "regression.json", evidence)
    canonical = stage != "all" or report["runs"].get("A2-benchmark", {}).get("canonical", False)
    required = {"legacy-H1-H4", *(name for name, _, _ in SCENARIOS)}
    if stage == "all":
        required.add("A2-benchmark")
    manifest["accepted"] = bool(
        report["passed"]
        and report["completed"]
        and required <= report["runs"].keys()
        and evidence["passed"]
        and manifest["complete"]
        and manifest["artifacts_complete"]
        and not manifest["errors"]
        and canonical
    )
    for name in ("legacy-H1-H4", *(item for item, _, _ in SCENARIOS), "A2-benchmark"):
        state = "not_requested"
        if name in report["runs"]:
            state = "verified" if manifest["accepted"] else "not_closed"
            if name == "A2-benchmark" and not canonical:
                state = "custom_run_only"
        manifest["milestones"][name] = state
    manifest["finished_at"] = datetime.now(UTC).isoformat()
    try:
        (output / "summary.md").write_text(_summary(report, manifest), encoding="utf-8")
    except Exception as error:
        manifest["errors"].append(f"Summary export: {error}")
        manifest["accepted"] = manifest["artifacts_complete"] = False
        manifest["milestones"] = {
            name: "not_closed" if state == "verified" else state
            for name, state in manifest["milestones"].items()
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
