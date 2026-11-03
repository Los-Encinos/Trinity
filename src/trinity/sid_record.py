"""Exclusive reproducible SID runs, source snapshots and independently hashed evidence."""

import asyncio
import csv
import hashlib
import json
import zipfile
from datetime import UTC, datetime
from pathlib import Path

from .architecture_record import run_regression
from .protocol_record import collect_provenance
from .protocol_sid import PROPOSAL_SHA256, PROTOCOL_ID, SOURCES, run_sid_protocol
from .sid.types import canonical


def _json(path, value):
    path.write_text(
        json.dumps(json.loads(canonical(value)), indent=2, ensure_ascii=False, allow_nan=False)
        + "\n",
        encoding="utf-8",
    )


def execute_sid_protocol(
    output,
    command,
    *,
    root=None,
    stage="behavior",
    sizes=(16, 64, 256),
    repetitions=30,
    regression=True,
):
    if stage not in {"behavior", "all"} or repetitions < 1:
        raise ValueError("invalid SID stage or repetitions")
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    root = Path(root).resolve() if root else Path(__file__).resolve().parents[2]
    additional = (
        *SOURCES,
        *(p.relative_to(root).as_posix() for p in sorted((root / "src/trinity/sid").glob("*.py"))),
    )
    manifest = collect_provenance(
        root, command, protocol_id=PROTOCOL_ID, additional_sources=additional
    )
    manifest.update(artifacts_complete=False, artifacts_sha256={}, accepted=False)
    proposal = SOURCES[0]
    if manifest["hashes_sha256"].get(proposal) != PROPOSAL_SHA256:
        manifest["errors"].append("SID proposal SHA-256 does not match the specified source")
    try:
        with zipfile.ZipFile(output / "sources.zip", "w", zipfile.ZIP_DEFLATED) as archive:
            for relative, expected in manifest["hashes_sha256"].items():
                data = (root / relative).read_bytes()
                if hashlib.sha256(data).hexdigest() != expected:
                    raise ValueError("source changed before archive: " + relative)
                archive.writestr(relative, data)
    except Exception as error:
        manifest["errors"].append(f"Source archive: {type(error).__name__}: {error}")
    regression_report = (
        run_regression(root, timeout=900)
        if regression
        else {"executed": False, "passed": False, "runs": []}
    )
    try:
        with (output / "progress.jsonl").open("w", encoding="utf-8") as progress:

            def sink(sample):
                progress.write(canonical(sample) + "\n")
                progress.flush()

            report = asyncio.run(
                run_sid_protocol(
                    stage=stage, sizes=sizes, repetitions=repetitions, sample_sink=sink
                )
            )
    except Exception as error:
        report = {
            "protocol_id": PROTOCOL_ID,
            "stage": stage,
            "passed": False,
            "checks": [],
            "failed_checks": [],
            "errors": [f"{type(error).__name__}: {error}"],
            "evidence": {},
            "benchmark": None,
        }
    report["regression"] = {key: regression_report[key] for key in ("executed", "passed")}
    try:
        with zipfile.ZipFile(output / "evidence.zip", "w", zipfile.ZIP_DEFLATED) as archive:
            for name, evidence in report["evidence"].items():
                archive.writestr(name + ".json", canonical(evidence))
        report["evidence"] = ["evidence.zip::" + name + ".json" for name in report["evidence"]]
        benchmark = report["benchmark"]
        if benchmark is not None:
            fields = sorted(set().union(*(row.keys() for row in benchmark["rows"])))
            with (output / "benchmark.csv").open("w", encoding="utf-8", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=fields)
                writer.writeheader()
                writer.writerows(benchmark["rows"])
        for relative, expected in manifest["hashes_sha256"].items():
            if hashlib.sha256((root / relative).read_bytes()).hexdigest() != expected:
                raise ValueError("source changed during run: " + relative)
        with zipfile.ZipFile(output / "sources.zip") as archive:
            if archive.testzip() is not None:
                raise ValueError("damaged source archive")
            for relative, expected in manifest["hashes_sha256"].items():
                if hashlib.sha256(archive.read(relative)).hexdigest() != expected:
                    raise ValueError("archived source mismatch: " + relative)
        with zipfile.ZipFile(output / "evidence.zip") as archive:
            if archive.testzip() is not None or not archive.namelist():
                raise ValueError("empty or damaged evidence archive")
        manifest["artifacts_complete"] = True
    except Exception as error:
        manifest["errors"].append(f"Evidence: {type(error).__name__}: {error}")
    canonical_grid = stage == "behavior" or bool((report.get("benchmark") or {}).get("canonical"))
    manifest["accepted"] = bool(
        report["passed"]
        and regression_report["passed"]
        and manifest["complete"]
        and not manifest["errors"]
        and manifest["artifacts_complete"]
        and canonical_grid
    )
    manifest["milestones"] = {
        "P6": "verified" if manifest["accepted"] else "not_closed",
        "P7": (
            "verified"
            if manifest["accepted"] and stage == "all"
            else "not_closed"
            if stage == "all"
            else "not_requested"
        ),
    }
    manifest["finished_at"] = datetime.now(UTC).isoformat()
    _json(output / "report.json", report)
    _json(output / "regression.json", regression_report)
    lines = [
        f"# {PROTOCOL_ID}",
        "",
        f"Etapa: {stage}. Aceptada: {manifest['accepted']}.",
        f"Comprobaciones: {len(report['checks'])}; fallidas: {len(report['failed_checks'])}.",
        f"Regresión completa aprobada: {regression_report['passed']}.",
        "",
        "El perfil usa escalares finitos, un proceso y transporte local; no acredita ventaja.",
        "Una malla reducida o sin regresión no cierra el protocolo canónico.",
        "",
        "[Informe](report.json) · [Regresión](regression.json) · [Manifest](manifest.json)",
        "[Fuentes](sources.zip) · [Evidencias](evidence.zip)",
        "",
    ]
    if report.get("benchmark"):
        lines.extend(
            (
                f"Malla canónica: {canonical_grid}.",
                "",
                "| N | Grafo | Cambio % | Localidad | Modelo | Fallos | Mediana s | p05 | p95 |",
                "| ---: | --- | ---: | --- | --- | ---: | ---: | ---: | ---: |",
            )
        )
        for row in report["benchmark"]["distributions"]:
            lines.append(
                f"| {row['size']} | {row['shape']} | {row['change_percent']} | "
                f"{row['location']} | {row['model']} | {row['failures']} | "
                f"{row['median_seconds']:.6g} | "
                f"{row['p05_seconds']:.6g} | {row['p95_seconds']:.6g} |"
            )
    lines.extend(
        [
            f"- {error}"
            for error in (*report["errors"], *manifest["errors"], *report["failed_checks"])
        ]
    )
    (output / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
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
