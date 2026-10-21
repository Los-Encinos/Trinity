"""Review a completed measurement and its replay; write a derived closure, never edit raw runs."""

import argparse
import csv
import hashlib
import json
import zipfile
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

from trinity.poisson_scaling import regions

ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def distribution(values):
    return {
        "median": float(np.median(values)),
        "p05": float(np.quantile(values, 0.05)),
        "p95": float(np.quantile(values, 0.95)),
        "min": float(min(values)),
        "max": float(max(values)),
    }


def summarize(directory):
    manifest, report = read(directory / "manifest.json"), read(directory / "report.json")
    audit_path = ROOT / "artifacts" / f"{directory.name}_replay.json"
    replay = read(audit_path)
    if manifest["pilot"] or len(report["rows"]) != 1344:
        raise ValueError("confirmatory design requires 7 cases, 6 models, 32 attempts")
    if not (report["all_passed"] and report["sources_stable"] and replay["passed"]):
        raise ValueError("failed correctness/source/replay requirement")
    if not replay["every_sample_validated_against_replay"] or len(replay["replays"]) != 1344:
        raise ValueError("incomplete replay coverage")
    for name, expected in manifest["artifacts_sha256"].items():
        if sha(directory / name) != expected:
            raise ValueError(f"artifact hash: {name}")
    for name, expected in manifest["sources_sha256"].items():
        if sha(ROOT / name) != expected:
            raise ValueError(f"current source hash: {name}")
    measured = [r for r in report["rows"] if r["sample_kind"] == "measured"]
    geometries = {n: regions(n) for n in {r["n"] for r in report["rows"]}}
    for row in report["rows"]:
        if (
            row["supervised_pid"] != row["pid"]
            or row["worker_returncode"] != 0
            or not 0 < row["supervisor_peak_rss_bytes"] <= 512 * 1024**2
            or row["process_seconds"] > 300
        ):
            raise ValueError("process supervision/budget validation failed")
        if any(v < 0 for v in row["phases_seconds"].values()):
            raise ValueError("negative phase duration")
        if abs(sum(row["phases_seconds"].values()) - row["seconds"]) > 1e-9:
            raise ValueError("wall-time accounting mismatch")
        if row["residual_relative"] > 1e-10 or row["error_relative"] > 1e-8:
            raise ValueError("external tolerance failure")
        iterations = row["iterations"]
        recursive = row["model"].startswith("T-")
        counts, work = row["communication"], row["work"]
        if counts["root_messages"] != 6 * iterations:
            raise ValueError("root message count inconsistent with protocol")
        if counts["regional_messages"] != (9 if recursive else 3) * iterations:
            raise ValueError("regional message count inconsistent with protocol")
        patches, background, _ = geometries[row["n"]]
        if work["regional_point_updates"] != iterations * (
            sum(map(len, patches)) + len(background)
        ):
            raise ValueError("regional work inconsistent with geometry")
        certified = row["model"] != "T-final"
        if work.get("regional_certificates", 0) != (3 * iterations if certified else 0):
            raise ValueError("certificate counter inconsistent with execution")
        solves = iterations - row["activations"][0]["iteration"] if row["activations"] else 0
        if work.get("coarse_solves", 0) != solves:
            raise ValueError("coarse capacity work inconsistent with activation")
        if work.get("coarse_triangular_nonzero_visits", 0) != solves * work.get(
            "coarse_factor_nonzeros", 0
        ):
            raise ValueError("triangular work inconsistent with coarse solves")
    groups = {}
    for row in measured:
        groups.setdefault((row["case"], row["model"]), []).append(row)
    summaries = []
    for (case, model), rows in sorted(groups.items()):
        if len(rows) != 30 or sorted(r["repetition"] for r in rows) != list(range(30)):
            raise ValueError("missing/replaced repetition")
        if any(r["work"] != rows[0]["work"] for r in rows):
            raise ValueError("nondeterministic work")
        summary = {
            "case": case,
            "model": model,
            "samples": len(rows),
            "seconds": distribution([r["seconds"] for r in rows]),
            "process_seconds": distribution([r["process_seconds"] for r in rows]),
            "peak_rss_bytes": distribution([r["supervisor_peak_rss_bytes"] for r in rows]),
            "phases_seconds": {
                phase: distribution([r["phases_seconds"][phase] for r in rows])
                for phase in rows[0]["phases_seconds"]
            },
            "auxiliary_phases_seconds": distribution(
                [
                    sum(r["phases_seconds"][phase] for phase in ("setup", "final", "other"))
                    for r in rows
                ]
            ),
            "work": rows[0]["work"],
            "communication": rows[0]["communication"],
            "iterations": rows[0]["iterations"],
            "activations": rows[0]["activations"],
            "eligible_iterations": rows[0]["eligible_iterations"],
            "maximum_error": max(r["error_relative"] for r in rows),
            "maximum_residual": max(r["residual_relative"] for r in rows),
        }
        summaries.append(summary)
        patches, background, count = geometries[rows[0]["n"]]
        summary["geometry"] = {
            "patch_sizes": [len(p) for p in patches],
            "background_points": len(background),
            "overlap_points": int(np.count_nonzero(count > 1)),
        }
        summary["native_stagnation_observed"] = bool(rows[0]["eligible_iterations"])
    lookup = {(r["case"], r["model"], r["repetition"]): r for r in measured}
    pairs = []
    for case in sorted({r["case"] for r in measured}):
        for numerator, denominator in (
            ("T-fixed", "HG-fixed"),
            ("T-full", "HG-full"),
            ("T-selective", "T-fixed"),
            ("T-selective", "T-full"),
            ("T-full", "T-fixed"),
            ("T-final", "T-fixed"),
        ):
            nr = [lookup[(case, numerator, k)] for k in range(30)]
            dr = [lookup[(case, denominator, k)] for k in range(30)]
            pair = {
                "case": case,
                "numerator": numerator,
                "denominator": denominator,
                "seconds_ratio": distribution(
                    [a["seconds"] / b["seconds"] for a, b in zip(nr, dr, strict=True)]
                ),
                "memory_ratio": distribution(
                    [
                        a["supervisor_peak_rss_bytes"] / b["supervisor_peak_rss_bytes"]
                        for a, b in zip(nr, dr, strict=True)
                    ]
                ),
                "weighted_visits_ratio": nr[0]["work"]["weighted_visits"]
                / dr[0]["work"]["weighted_visits"],
                "logical_bytes_ratio": sum(
                    nr[0]["communication"].get(k, 0) for k in ("root_bytes", "regional_bytes")
                )
                / sum(dr[0]["communication"].get(k, 0) for k in ("root_bytes", "regional_bytes")),
            }
            pair["recursion_utility_passed"] = (
                numerator in ("T-fixed", "T-full")
                and denominator.startswith("HG-")
                and pair["seconds_ratio"]["median"] <= 0.9
                and pair["memory_ratio"]["median"] <= 1.05
                and (pair["weighted_visits_ratio"] < 1 or pair["logical_bytes_ratio"] < 1)
            )
            if denominator.startswith("HG-"):
                if any(
                    a["iterations"] != b["iterations"] or a["work"] != b["work"]
                    for a, b in zip(nr, dr, strict=True)
                ):
                    raise ValueError("unequal HG/T numerical work")
                for k in range(-2, 30):
                    if sha(directory / case / f"{numerator}_{k}" / "solution.npy") != sha(
                        directory / case / f"{denominator}_{k}" / "solution.npy"
                    ):
                        raise ValueError("HG/T final result not bitwise equal")
            pairs.append(pair)
    output = ROOT / "artifacts/poisson_v0_4_regional_validation"
    check_path = ROOT / "artifacts/poisson_v0_4_checks.json"
    hardware_path = ROOT / "artifacts/poisson_v0_4_hardware.json"
    exploration_path = ROOT / "artifacts/poisson_v0_4_stagnation_reconstructed.json"
    if not read(exploration_path)["reproduces_original"]:
        raise ValueError("exploratory eligibility search not reconstructed")
    checks = read(check_path)
    if not checks["whole_suite"].get("post_measurement") or checks["whole_suite"]["passed"] < 326:
        raise ValueError("final complete regression not recorded")
    for name, expected in checks["final_targeted_sources_sha256"].items():
        if sha(ROOT / name) != expected:
            raise ValueError("targeted test evidence does not match final sources")
    qualified = {(p["case"], p["numerator"]) for p in pairs if p["recursion_utility_passed"]}
    advantage = any(
        (f"n{a}-uniform", model) in qualified and (f"n{b}-uniform", model) in qualified
        for a, b in zip((7, 15, 31), (15, 31, 63), strict=True)
        for model in ("T-fixed", "T-full")
    )
    result = {
        "validation_status": "complete_with_scope_limits",
        "accepted": True,
        "raw_manifest_sha256": sha(directory / "manifest.json"),
        "replay_sha256": sha(audit_path),
        "analysis_source_sha256": sha(Path(__file__)),
        "checks_sha256": sha(check_path),
        "regression_tests_passed": checks["whole_suite"]["passed"],
        "hardware": read(hardware_path),
        "exploration_reconstruction_sha256": sha(exploration_path),
        "recorded_at": datetime.now(UTC).isoformat(),
        "attempts": len(report["rows"]),
        "measured": len(measured),
        "failures": 0,
        "unique_executions_replayed": replay["unique_executions_replayed"],
        "summaries": summaries,
        "paired_comparisons": pairs,
        "recursion_advantage_demonstrated": advantage,
        "limits": [
            "serial local scheduling, not parallel network scaling",
            "7 fixed cases; repeated timings are not new independent PDEs",
            "conductive inclusion selected exploratorily for native stagnation",
            "global coarse capacity is numerical, not geometric actor growth",
            "weighted visits proxy excludes triangular factor work and verification",
            "raw run was pending audit; this derived record supplies closure",
            "raw native_stagnation flag describes the final window; "
            "eligibility list preserves all episodes",
        ],
    }
    output.mkdir(parents=True, exist_ok=False)
    # Durable copy outside ignored results/, including all sample outputs and inputs.
    evidence_path = output / "evidence.zip"
    with zipfile.ZipFile(evidence_path, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.write(directory / "manifest.json", "manifest.json")
        for name in manifest["artifacts_sha256"]:
            archive.write(directory / name, name)
    with zipfile.ZipFile(evidence_path) as archive:
        if archive.testzip() is not None:
            raise ValueError("preserved evidence ZIP damaged")
    result["preserved_evidence_sha256"] = sha(evidence_path)
    result["preserved_evidence_bytes"] = evidence_path.stat().st_size
    for source, name in (
        (Path(__file__), "analysis.py"),
        (audit_path, "replay.json"),
        (check_path, "checks.json"),
        (hardware_path, "hardware.json"),
        (exploration_path, "exploration-replay.json"),
        (ROOT / "experiments/replay_stagnation_exploration.py", "exploration-replay.py"),
        (ROOT / "artifacts/poisson_v0_4_stagnation_exploration.json", "exploration-original.json"),
    ):
        (output / name).write_bytes(source.read_bytes())
    write(output / "validation.json", result)
    with (output / "summary.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(
            [
                "case",
                "model",
                "median_seconds",
                "p05_seconds",
                "p95_seconds",
                "iterations",
                "peak_MiB",
                "weighted_visits",
            ]
        )
        writer.writerows(
            [
                r["case"],
                r["model"],
                r["seconds"]["median"],
                r["seconds"]["p05"],
                r["seconds"]["p95"],
                r["iterations"],
                r["peak_rss_bytes"]["median"] / 1024**2,
                r["work"]["weighted_visits"],
            ]
            for r in summaries
        )
    generate_note(directory, output, result)
    print(
        json.dumps(
            {
                "accepted": True,
                "attempts": len(report["rows"]),
                "failures": 0,
                "recursion_advantage_demonstrated": result["recursion_advantage_demonstrated"],
            }
        )
    )


def generate_note(directory, output, result):
    summaries = {(r["case"], r["model"]): r for r in result["summaries"]}
    pairs = {(r["case"], r["numerator"], r["denominator"]): r for r in result["paired_comparisons"]}
    lines = [
        "# Trinity v0.4: costes y escalabilidad regional",
        "",
        "Estado: comparación validada dentro de este protocolo. La aceptación no exige ventaja.",
        "",
        "Se ejecutaron 1.344 intentos: 1.260 mediciones, 42 calentamientos y 42 "
        "perfiles en procesos",
        "nuevos, con un hilo y límites 512 MiB/300 s. No hubo fallos. Las fuentes permanecieron",
        "estables y el replay reconstruyó 42 ejecuciones deterministas y verificó salida y ledger",
        "de los 1.344 intentos. Las parejas HG/T tienen resultados binariamente "
        "iguales y trabajo idéntico.",
        "",
        "## Resultado principal",
        "",
        "La organización recursiva no demuestra ventaja en estos casos. El "
        "beneficio de una corrección",
        "gruesa pertenece al método numérico compartido con el hipergrafo. Estos "
        "resultados no permiten",
        "concluir que no exista otra clase donde la recursión compense su coste.",
        "La ablación mantiene el mismo trabajo numérico en ambos motores: mide el coste",
        "de organizarlo. No incorpora una política geométrica que suprima operaciones o",
        "reducciones globales respecto del control plano; esa hipótesis más amplia sigue abierta.",
        "",
        "## Refinamiento uniforme",
        "",
        "Medianas del solver completo en segundos; factores, coordinación y garantías incluidas.",
        "El arranque/exportación está en process_seconds del artefacto y se conserva por separado.",
        "",
        "| Malla | HG fija | T fija | HG completa | T completa | T/HG fija, mediana emparejada |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for n in (7, 15, 31, 63):
        case = f"n{n}-uniform"
        values = [
            summaries[(case, model)]["seconds"]["median"]
            for model in ("HG-fixed", "T-fixed", "HG-full", "T-full")
        ]
        ratio = pairs[(case, "T-fixed", "HG-fixed")]["seconds_ratio"]["median"]
        lines.append(f"| {n}³ | " + " | ".join(f"{v:.6f}" for v in values) + f" | {ratio:.3f} |")
    lines += [
        "",
        "No se ajusta una ley asintótica con cuatro tamaños. Es escalado serial del algoritmo y",
        "sus colas locales; los bytes lógicos no son tráfico medido de una red distribuida.",
        "",
        "## Separación de costes",
        "",
        "Medianas por fase de T fija, en milisegundos. Son fases exclusivas: no se obtiene la",
        "mediana total sumando medianas. Setup, trazas, validación final y other se "
        "conservan aparte.",
        "",
        "| Malla | Numérico | Coordinación | Certificación | Trazas | Otros + setup + final |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for n in (7, 15, 31, 63):
        entry = summaries[(f"n{n}-uniform", "T-fixed")]
        phases = entry["phases_seconds"]
        values = [
            phases[key]["median"] * 1000
            for key in ("numeric", "coordination", "certification", "trace")
        ]
        values.append(entry["auxiliary_phases_seconds"]["median"] * 1000)
        lines.append(f"| {n}³ | " + " | ".join(f"{v:.3f}" for v in values) + " |")
    lines += [
        "",
        "La columna residual agrupa setup, final y other por muestra antes de calcular la mediana;",
        "sus distribuciones individuales están en validation.json. T-final mide una",
        "ablación real de certificación durante ejecución: no se estima restando tiempos.",
        "",
        "La v0.3 tenía auditoría y cálculo mezclados. Su desglose histórico se conserva en",
        "el preflight; esta revisión cambia kernels y buffers, por lo que sus tiempos no se",
        "presentan como una aceleración directa de v0.3.",
        "",
        "## Estancamiento y capacidad",
        "",
    ]
    for case in ("n15-contrast", "n31-contrast", "n31-high"):
        fixed, selective, full = [
            summaries[(case, model)] for model in ("T-fixed", "T-selective", "T-full")
        ]
        ratio = pairs[(case, "T-selective", "T-fixed")]["seconds_ratio"]["median"]
        lines.append(
            f"- {case}: fija {fixed['iterations']} iteraciones; "
            f"selectiva {selective['iterations']}; "
            f"completa {full['iterations']}. Activaciones selectivas: {selective['activations']}. "
            f"Cociente temporal selectiva/fija emparejado: {ratio:.3f}."
        )
    lines += [
        "",
        "La inclusión conductora fue elegida tras una exploración explícita de tres "
        "heterogeneidades",
        "para habilitar estancamiento nativo. Las 30 repeticiones confirman costes "
        "de ese problema;",
        "no son validación independiente de una clase general. La capacidad es un operador grueso",
        "global, no crecimiento de actores geométricos. Se informa separadamente si reduce tiempo,",
        "iteraciones, visitas ponderadas o comunicación; esos criterios no son intercambiables.",
        "",
        "## Límites y siguiente decisión",
        "",
        "El precondicionador regional diagonal es deliberadamente barato. Esta revisión valida",
        "mensajería recursiva, activación de capacidad y corrección numérica a las "
        "escalas indicadas;",
        "no extrapola su resultado a Schwarz exacto, profundidad creciente ni ejecución paralela.",
        "Las visitas ponderadas excluyen relleno/solve triangular, que se registra en contadores",
        "propios. No se presentan como FLOPs. La certificación final permanece siempre activa.",
        "",
        "El criterio de utilidad exige mejora >=10% y memoria <=1.05 del control equivalente",
        "en dos tamaños consecutivos, además de menor trabajo o comunicación total. No se cumple.",
        "Antes de aumentar profundidad conviene buscar una tarea que reduzca realmente operaciones",
        "o reducciones globales mediante cooperación regional, y compararla con "
        "igual capacidad plana.",
        "",
        "## Evidencia reproducible",
        "",
        "- [Contrato regional](../experiments/poisson_v0_4_regional.md)",
        "- [Costes históricos y viabilidad](../results/poisson_v0_4_preflight_run01/report.json)",
        "- [Pruebas y controles](../artifacts/poisson_v0_4_checks.json)",
        "- [Equipo y alcance local](../artifacts/poisson_v0_4_hardware.json)",
        f"- [Manifiesto de medición](../results/{directory.name}/manifest.json)",
        f"- [Informe bruto](../results/{directory.name}/report.json)",
        "- [Cierre y "
        "distribuciones](../artifacts/poisson_v0_4_regional_validation/validation.json)",
        "- [Resumen CSV](../artifacts/poisson_v0_4_regional_validation/summary.csv)",
        "- [Evidencia completa "
        "conservada](../artifacts/poisson_v0_4_regional_validation/evidence.zip)",
        f"- [Replay de todos los intentos](../artifacts/{directory.name}_replay.json)",
        "- [Exploración de estancamiento](../artifacts/poisson_v0_4_stagnation_exploration.json)",
        "",
        "El manifiesto bruto se conserva con su estado previo a auditoría; el cierre derivado",
        "enlaza su hash y suministra la aceptación posterior, sin reescribir las mediciones.",
        "",
    ]
    (ROOT / "docs/Trinity_Resultado_Escalabilidad_v0_4.md").write_text(
        "\n".join(lines), encoding="utf-8"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    summarize(parser.parse_args().run.resolve())
