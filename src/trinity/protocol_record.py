"""Registro local reproducible del protocolo; conserva fallos y no sobrescribe corridas."""

import hashlib
import json
import subprocess
from datetime import UTC, datetime
from pathlib import Path

from .doctor import collect_report
from .protocol_3q import PROTOCOL_ID, run_protocol_3q


def _git(root, *args):
    process = subprocess.run(
        ["git", "-C", str(root), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=30,
        check=False,
    )
    if process.returncode:
        raise RuntimeError(process.stderr.strip() or f"git {' '.join(args)} failed")
    return process.stdout.rstrip("\r\n")


def collect_provenance(
    root: Path,
    command: list[str],
    *,
    protocol_id: str = PROTOCOL_ID,
    additional_sources: tuple[str, ...] = (),
) -> dict:
    """Record revision plus dirty/untracked sources; HEAD alone is not the run identity."""
    manifest = {
        "protocol_id": protocol_id,
        "recorded_at": datetime.now(UTC).isoformat(),
        "timestamp_timezone": "UTC",
        "command_argv": command,
        "reproduction_command": subprocess.list2cmdline(command),
        "working_directory": str(Path.cwd()),
        "project_root": str(root),
        "doctor": collect_report(),
        "hashes_sha256": {},
        "errors": [],
    }
    try:
        status = _git(root, "status", "--porcelain=v1", "--untracked-files=all")
        manifest["git"] = {
            "revision": _git(root, "rev-parse", "HEAD"),
            "dirty": bool(status),
            "status_porcelain": status,
            "working_diff": _git(root, "diff", "--binary", "--no-ext-diff", "--no-textconv"),
            "staged_diff": _git(
                root, "diff", "--cached", "--binary", "--no-ext-diff", "--no-textconv"
            ),
        }
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as error:
        manifest["errors"].append(f"Git provenance: {error}")
    sources = [
        root / "uv.lock",
        root / "pyproject.toml",
        root / ".python-version",
        root / "references/Trinity_Propuesta_v0_1_1.pdf",
        root / "docs/Trinity_Protocolo_3Q_v0_1.md",
        *(root / path for path in additional_sources),
        *sorted((root / "src/trinity").glob("*.py")),
        *sorted((root / "tests").glob("*.py")),
    ]
    for path in sources:
        try:
            manifest["hashes_sha256"][path.relative_to(root).as_posix()] = hashlib.sha256(
                path.read_bytes()
            ).hexdigest()
        except OSError as error:
            manifest["errors"].append(f"Source hash {path.name}: {error}")
    manifest["complete"] = not manifest["errors"] and manifest["doctor"]["ok"]
    return manifest


def execute_protocol_3q(output: Path, command: list[str], *, root: Path | None = None) -> dict:
    """Create one exclusive output directory containing report, manifest and summary."""
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    root = root.resolve() if root is not None else Path(__file__).resolve().parents[2]
    manifest = collect_provenance(root, command)
    report = run_protocol_3q()
    manifest["finished_at"] = datetime.now(UTC).isoformat()
    manifest["accepted"] = report["passed"] and manifest["complete"]
    report_path = output / "report.json"
    report_path.write_text(
        json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8"
    )
    manifest["report_sha256"] = hashlib.sha256(report_path.read_bytes()).hexdigest()
    (output / "manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8"
    )
    comparison = report.get("comparison", {})
    summary = [
        f"# {PROTOCOL_ID}",
        "",
        f"Estado: {'PASS' if manifest['accepted'] else 'FAIL'}.",
        f"Comprobaciones: {len(report['checks'])}; fallidas: {len(report['failed_checks'])}.",
        f"Verificación numérica: {report['passed']}; procedencia completa: {manifest['complete']}.",
        "",
        "| Cantidad | Valor calculado |",
        "| --- | ---: |",
        *[
            f"| {name} | {format(value, '.16g') if isinstance(value, (int, float)) else value} |"
            for name, value in comparison.items()
        ],
        "",
        "Predicción del protocolo: el tercer cúbit permanece separable en |0>; "
        "esta preparación admite una dinámica efectiva de dos cúbits.",
        "Los parámetros son elecciones de esta verificación; "
        "la utilidad comparativa sigue abierta.",
        "",
        "Detalles, referencias y errores: [report.json](report.json).",
        "Entorno, revisión, cambios, hashes y reproducción: [manifest.json](manifest.json).",
        "",
    ]
    if report["failed_checks"]:
        summary.extend(
            ["Comprobaciones fallidas:", "", *[f"- {name}" for name in report["failed_checks"]], ""]
        )
    for error in report["errors"]:
        summary.extend([f"Error: {error['type']}: {error['message']}", ""])
    for error in manifest["errors"]:
        summary.extend([f"Error de procedencia: {error}", ""])
    (output / "summary.md").write_text("\n".join(summary), encoding="utf-8")
    return {
        "passed": manifest["accepted"],
        "output": str(output.resolve()),
        "checks": len(report["checks"]),
        "failed_checks": report["failed_checks"],
        "comparison": comparison,
    }
