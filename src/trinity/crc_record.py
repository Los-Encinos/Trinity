"""Exclusive, hashed SID+CRC runs. Development evidence never closes canonical gates."""

import asyncio
import csv
import hashlib
import json
import os
import subprocess
import sys
import zipfile
from datetime import UTC, datetime
from pathlib import Path

from .architecture_record import run_regression
from .protocol_crc import PROTOCOL_ID, run_crc_protocol
from .protocol_record import collect_provenance
from .sid.types import canonical

CRC_PROPOSAL = (
    "references/Trinity_Campo_de_Relevancia_Computacional_"
    "Propuesta_y_Definiciones_Pendientes_v0.1.md"
)
PROPOSALS = {
    "references/Trinity_Sistema_Inteligente_Dependencias_v0.1.md": (
        "f8eefe65e314eedc23eeab20c44632f366756bb7b2bcc3685b256c938a10b5c7"
    ),
    CRC_PROPOSAL: "e6ed9dca464b7f9f42ee17d3c6628762f60f2779fa08fe95bf059763481ce781",
}


def _json(path, value):
    path.write_text(
        json.dumps(json.loads(canonical(value)), indent=2, ensure_ascii=False, allow_nan=False)
        + "\n",
        encoding="utf-8",
    )


def native_adaptation(root, output, repetitions):
    """Reuse the native localized PDE and flat controls, including independent replays."""
    command = [
        sys.executable,
        str(root / "experiments/run_poisson_localized.py"),
        "--output",
        str(output / "native-adaptation"),
        "--repetitions",
        str(repetitions),
    ]
    environment = dict(os.environ)
    for name in (
        "OMP_NUM_THREADS",
        "OPENBLAS_NUM_THREADS",
        "MKL_NUM_THREADS",
        "NUMEXPR_NUM_THREADS",
    ):
        environment[name] = "1"
    with (output / "native-adaptation.log").open("w", encoding="utf-8") as log:
        process = subprocess.run(
            command,
            cwd=root,
            env=environment,
            stdout=log,
            stderr=subprocess.STDOUT,
            timeout=6 * (repetitions + 2) * 300 + 60,
            check=False,
        )
        verification = subprocess.run(
            [
                sys.executable,
                str(root / "experiments/run_poisson_localized.py"),
                "--verify",
                str(output / "native-adaptation"),
            ],
            cwd=root,
            env=environment,
            capture_output=True,
            text=True,
            timeout=300,
            check=False,
        )
    return {
        "passed": process.returncode == verification.returncode == 0,
        "canonical": repetitions == 30 and process.returncode == verification.returncode == 0,
        "repetitions": repetitions,
        "command": command,
        "verification": verification.stdout,
        "errors": verification.stderr,
        "note": "Existing residual-driven policies, separate from the synthetic "
        "CRC cost-admission fixture. "
        "This comparison does not calibrate or establish profitability of a CRC cost predictor.",
    }


def execute_crc_protocol(
    output,
    command,
    *,
    root=None,
    stage="behavior",
    sizes=(16, 64, 256),
    numeric_sizes=(3, 5, 7),
    repetitions=30,
    regression=True,
    native=True,
):
    if (
        stage not in {"behavior", "benchmark", "adaptation", "all"}
        or type(repetitions) is not int
        or repetitions < 1
        or not sizes
        or not numeric_sizes
        or len(set(sizes)) != len(sizes)
        or len(set(numeric_sizes)) != len(numeric_sizes)
        or any(type(n) is not int or n < 2 for n in (*sizes, *numeric_sizes))
    ):
        raise ValueError("invalid CRC stage or experimental grid")
    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=False)
    root = Path(root).resolve() if root else Path(__file__).resolve().parents[2]
    additional = (
        tuple(PROPOSALS)
        + (
            "docs/Trinity_SID_CRC_v0_2.md",
            "experiments/crc_v0_2.md",
            "experiments/run_poisson_localized.py",
            "experiments/run_trinity_optimization.py",
            "experiments/run_poisson_scaling.py",
            "experiments/assess_poisson_scaling.py",
            "experiments/poisson_localized.md",
            "experiments/run_sid_crc_program.py",
        )
        + tuple(
            p.relative_to(root).as_posix()
            for directory in ("sid", "crc")
            for p in sorted((root / "src/trinity" / directory).glob("*.py"))
        )
    )
    manifest = collect_provenance(
        root, command, protocol_id=PROTOCOL_ID, additional_sources=additional
    )
    manifest.update(
        accepted=False,
        artifacts_complete=False,
        artifacts_sha256={},
        numeric_threads={
            k: os.environ.get(k)
            for k in (
                "OMP_NUM_THREADS",
                "OPENBLAS_NUM_THREADS",
                "MKL_NUM_THREADS",
                "NUMEXPR_NUM_THREADS",
            )
        },
    )
    for source, expected in PROPOSALS.items():
        if manifest["hashes_sha256"].get(source) != expected:
            manifest["errors"].append("proposal identity mismatch: " + source)
    _json(output / "manifest.json", manifest)
    try:
        with zipfile.ZipFile(output / "sources.zip", "w", zipfile.ZIP_DEFLATED) as archive:
            for relative, expected in manifest["hashes_sha256"].items():
                data = (root / relative).read_bytes()
                if hashlib.sha256(data).hexdigest() != expected:
                    raise ValueError("source changed before archive: " + relative)
                archive.writestr(relative, data)
    except Exception as error:
        manifest["errors"].append(f"Source archive: {type(error).__name__}: {error}")
    with (output / "progress.jsonl").open("w", encoding="utf-8") as progress:

        def sink(row):
            progress.write(canonical(row) + "\n")
            progress.flush()

        try:
            report = asyncio.run(
                run_crc_protocol(
                    stage=stage,
                    sizes=sizes,
                    numeric_sizes=numeric_sizes,
                    repetitions=repetitions,
                    sink=sink,
                )
            )
        except Exception as error:
            report = {
                "protocol_id": PROTOCOL_ID,
                "stage": stage,
                "passed": False,
                "errors": [f"{type(error).__name__}: {error}"],
                "benchmark": None,
            }
    if stage in {"adaptation", "all"} and native:
        try:
            report["native_adaptation"] = native_adaptation(root, output, repetitions)
            report["passed"] &= report["native_adaptation"]["passed"]
        except Exception as error:
            report["native_adaptation"] = {"passed": False, "canonical": False, "error": str(error)}
            report["passed"] = False
    regression_report = (
        run_regression(root, timeout=900)
        if regression
        else {"executed": False, "passed": False, "runs": []}
    )
    try:
        with zipfile.ZipFile(output / "evidence.zip", "w", zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("execution.json", canonical(report))
        with zipfile.ZipFile(output / "evidence.zip") as archive:
            if (
                archive.testzip() is not None
                or json.loads(archive.read("execution.json"))["passed"] != report["passed"]
            ):
                raise ValueError("damaged execution evidence")
        with zipfile.ZipFile(output / "sources.zip") as archive:
            for relative, expected in manifest["hashes_sha256"].items():
                if hashlib.sha256((root / relative).read_bytes()).hexdigest() != expected:
                    raise ValueError("source changed during run: " + relative)
                if hashlib.sha256(archive.read(relative)).hexdigest() != expected:
                    raise ValueError("archived source mismatch: " + relative)
        benchmark = report.get("benchmark")
        rows = benchmark["rows"] if benchmark else []
        with (output / "benchmark.csv").open("w", encoding="utf-8", newline="") as stream:
            fields = sorted(set().union(*(r.keys() for r in rows))) if rows else ["model", "passed"]
            writer = csv.DictWriter(stream, fieldnames=fields)
            writer.writeheader()
            for row in rows:
                writer.writerow(
                    {
                        k: canonical(v) if isinstance(v, (dict, list, tuple)) else v
                        for k, v in row.items()
                    }
                )
        manifest["artifacts_complete"] = True
    except Exception as error:
        manifest["errors"].append(f"Evidence: {type(error).__name__}: {error}")
    benchmark = report.get("benchmark")
    benchmark_complete = stage not in {"benchmark", "all"} or bool(
        benchmark and benchmark["canonical"]
    )
    native_complete = stage not in {"adaptation", "all"} or bool(
        report.get("native_adaptation", {}).get("canonical")
    )
    manifest["correctness_passed"] = report["passed"]
    manifest["evaluation_complete"] = benchmark_complete and native_complete
    manifest["advantage_observed"] = None
    manifest["default_policy_changed"] = False
    manifest["accepted"] = bool(
        report["passed"]
        and regression_report["passed"]
        and manifest["complete"]
        and manifest["artifacts_complete"]
        and not manifest["errors"]
        and manifest["evaluation_complete"]
    )
    manifest["finished_at"] = datetime.now(UTC).isoformat()
    _json(output / "report.json", report)
    _json(output / "regression.json", regression_report)
    (output / "summary.md").write_text(
        f"# {PROTOCOL_ID}\n\nEtapa: {stage}. Aceptada: {manifest['accepted']}.\n\n"
        f"Corrección: {report['passed']}; evaluación completa: {manifest['evaluation_complete']}; "
        f"regresión: {regression_report['passed']}.\n\n"
        "Ventaja no establecida; política SID predeterminada conservada. "
        "Una corrida reducida o sin regresión no cierra el protocolo canónico.\n\n"
        "[Informe](report.json) · [Manifest](manifest.json) · [Regresión](regression.json) · "
        "[Comparaciones](benchmark.csv) · [Fuentes](sources.zip) · [Evidencia](evidence.zip)\n\n"
        + "\n".join("- " + e for e in manifest["errors"])
        + "\n",
        encoding="utf-8",
    )
    for path in sorted(output.rglob("*")):
        if path.is_file() and path != output / "manifest.json":
            manifest["artifacts_sha256"][path.relative_to(output).as_posix()] = hashlib.sha256(
                path.read_bytes()
            ).hexdigest()
    _json(output / "manifest.json", manifest)
    return {
        "passed": manifest["accepted"],
        "output": str(output),
        "correctness_passed": report["passed"],
        "evaluation_complete": manifest["evaluation_complete"],
        "errors": manifest["errors"],
    }
