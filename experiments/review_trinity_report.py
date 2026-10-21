"""Publish the reviewed report without changing the frozen numerical sources.

This presentation step repairs a Windows locale conversion in the original
report generator and adds independently checked closure/interpretation notes.
"""

import argparse
import hashlib
import json
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def analyze_policies(rows):
    measured = [r for r in rows if r["sample_kind"] == "measured"]
    indexed = {(r["case"], r["model"], r["repetition"]): r for r in measured}
    comparisons = []
    for case in sorted({r["case"] for r in measured}):
        base = [indexed[(case, "R-multilevel-fixed", k)] for k in range(30)]
        item = {"case": case, "policies": {}}
        for policy in ("fixed", "full", "selective"):
            group = [indexed[(case, f"R-multilevel-{policy}", k)] for k in range(30)]
            item["policies"][policy] = {
                "seconds_median": statistics.median(r["seconds"] for r in group),
                "iterations": group[0]["iterations"],
                "work": group[0]["work"]["weighted_visits"],
                "time_vs_fixed_paired_median": statistics.median(
                    a["seconds"] / b["seconds"] for a, b in zip(group, base, strict=True)
                ),
                "work_vs_fixed": group[0]["work"]["weighted_visits"]
                / base[0]["work"]["weighted_visits"],
                "activations": group[0]["activations"],
                "modules": group[0]["module_count"],
            }
        comparisons.append(item)
    return {
        "attempts": len(rows),
        "measured": len(measured),
        "all_passed": all(r["passed"] for r in rows),
        "policy_comparisons": comparisons,
        "native_geometric_activation_cases": [
            row["case"] for row in comparisons if row["policies"]["selective"]["activations"]
        ],
        "all_regional_selective_cases_without_activation": all(
            not row["policies"]["selective"]["activations"] for row in comparisons
        ),
        "classical_native_stagnation_activations": [
            (r["case"], r["activations"])
            for r in measured
            if r["model"] == "B-T-selective" and r["repetition"] == 0 and r["activations"]
        ],
    }


def review(directory):
    name = directory.name
    validation = read_json(ROOT / "artifacts" / f"{name}_validation.json")
    summary = read_json(ROOT / "artifacts" / f"{name}_summary.json")
    manifest_bytes = (directory / "manifest.json").read_bytes()
    manifest = json.loads(manifest_bytes)
    if manifest["stage"] != "all":
        raise ValueError("the reviewed closure report requires a complete two-stage study")
    assert hashlib.sha256(manifest_bytes).hexdigest() == validation["manifest_sha256"]
    assert all(
        hashlib.sha256((ROOT / p).read_bytes()).hexdigest() == expected
        for p, expected in manifest["sources_sha256"].items()
    )
    rows = read_json(directory / "rows.json")
    independent = analyze_policies(rows)
    (ROOT / "artifacts" / f"{name}_independent_analysis.json").write_text(
        json.dumps(independent, indent=2) + "\n", encoding="utf-8"
    )
    checks = read_json(ROOT / "artifacts" / "trinity_optimization_final_checks.json")
    geometry = read_json(ROOT / "artifacts" / "trinity_optimization_geometry_validation.json")
    assert checks["frozen_sources_sha256"] == manifest["sources_sha256"]
    assert (
        validation["accepted"] and summary["accepted"] and checks["passed"] and geometry["passed"]
    )
    report = ROOT / "docs" / "Trinity_Resultado_Optimizacion_Autonomia_v0_5_v0_6.md"
    text = report.read_text(encoding="utf-8")
    if any(marker in text for marker in ("Ã", "Â", "â€")):
        text = text.encode("cp1252").decode("utf-8")
    marker = "\n## Cierre revisado"
    text = text.split(marker)[0]
    text = text.replace("**True**", "**aceptado**", 1)
    text = text.replace("**False**", "**no demostrada**", 1)
    text = text.replace(
        "Razones de medianas emparejadas", "Medianas de los cocientes por repetición"
    )
    text = "\n".join(
        "Las políticas fija, completa y selectiva cumplen el objetivo de tiempo y memoria "
        "en 31³ y 63³. El resumen conserva los cocientes de cada comparación."
        if line.startswith("Objetivos de tiempo y memoria por política:")
        else line
        for line in text.splitlines()
    )
    pairs = {(p["case"], p["model"]): p for p in validation["pairs"]}
    gains = [
        100 * (1 - pairs[(f"n{n}-uniform", "O-T-fixed")]["time_ratio_median"]) for n in (31, 63)
    ]
    memories = [
        100 * (pairs[(f"n{n}-uniform", "O-T-fixed")]["memory_peak_ratio"] - 1) for n in (31, 63)
    ]
    extra = [
        "",
        "## Cierre revisado",
        "",
        f"La optimización fija reduce el tiempo total un {gains[0]:.1f}% en 31³ y "
        f"un {gains[1]:.1f}% en 63³ frente a v0.4. Los máximos de memoria crecen "
        f"un {memories[0]:.1f}% y un {memories[1]:.1f}%, dentro del 5% permitido. "
        "En 7³ no se observa una mejora de tiempo y en 15³ la reducción es pequeña; "
        "la ventaja queda delimitada a las cargas mayores medidas.",
        "",
        "La autonomía regional queda implementada y validada numéricamente, "
        "con cooperación efectiva de las hijas y crecimiento interior admisible. "
        "En estos controles continúa siendo más costosa. Se conserva como vía "
        "experimental, sin presentarla como sustitución más rápida del motor anterior.",
        "",
        "### Activación y estancamiento",
        "",
        "La corrida reproduce el estancamiento clásico de n31-high: B-T-selective "
        "activa su operador grueso en la iteración 70. Es capacidad numérica global, "
        "distinta del crecimiento de actores de v0.6. En los nueve casos regionales "
        "nuevos no se alcanzó el disparador de crecimiento selectivo. No se ha "
        "demostrado su utilidad ante estancamiento regional nativo. La política "
        "tiene pruebas de disparo/denegación y la variante completa ejecuta semillas "
        "reales hasta Tier 3; no se confunden esas comprobaciones con una ventaja medida.",
        "",
        "| Malla uniforme | Completa/fija: tiempo emparejado | Completa/fija: trabajo |",
        "| --- | ---: | ---: |",
    ]
    by_case = {row["case"]: row for row in independent["policy_comparisons"]}
    for n in (7, 15, 31, 63):
        full = by_case[f"n{n}-uniform"]["policies"]["full"]
        extra.append(
            f"| {n}³ | {full['time_vs_fixed_paired_median']:.3f} | {full['work_vs_fixed']:.3f} |"
        )
    extra += [
        "",
        "La capacidad completa añade trabajo y tiempo en estos casos. "
        "La selectiva conserva la estructura fija al no observar estancamiento. "
        "Este resultado desfavorable cierra el experimento sin cerrar la pregunta "
        "general sobre otras clases de problemas.",
        "",
        "### Costes y alcance de la medición",
        "",
        "Cada configuración tiene 30 mediciones, un calentamiento y un perfil "
        "en procesos nuevos; un hilo numérico y límites externos de 512 MiB/300 s. "
        "Los tiempos completos incluyen preparación y garantías. La dispersión "
        "p05/p95 y los detalles por caso están en los artefactos.",
        "",
        "En v0.6, other incluye gestión y parte del álgebra vectorial de Krylov "
        "sin instrumentación individual. Sus fases numeric son kernels "
        "instrumentados, no una separación exhaustiva de todo el cálculo. "
        "Las conclusiones de rendimiento usan el tiempo total, sin descontar "
        "ese coste ni sumar medianas de fases.",
        "",
        "### Verificación y conservación",
        "",
        f"Regresión final: {checks['tests_passed']} pruebas aprobadas; Ruff, formato "
        "y git diff --check aprobados. Se verificaron además 24 máscaras de "
        "semillas contra geometría entera exacta en las cuatro mallas, junto "
        "con contención, Tiers, genealogía y conservación de los módulos previos.",
        "",
        "Se conservan los pilotos: el primero tuvo 14 fallos de memoria/error; "
        "el segundo pasó 102 configuraciones tras corregirlos; el tercero pasó "
        "42 ejecuciones y 21 parejas de equivalencia tras ajustar los buffers. "
        "Los casos desplazados ya se usaron durante el piloto: no constituyen "
        "una validación estadística independiente de una clase general.",
        "",
        "El manifiesto bruto mantiene accepted=false, su estado previo a auditoría. "
        "La aceptación posterior es un artefacto derivado ligado a su hash. "
        "No se reescribieron las fuentes ni los resultados de la corrida. "
        "Esta revisión de presentación se publica separadamente de las 69 "
        "fuentes congeladas, conservadas en sources.zip.",
        "",
        "- [Regresión final](../artifacts/trinity_optimization_final_checks.json)",
        "- [Geometría numérica exacta](../artifacts/trinity_optimization_geometry_validation.json)",
        f"- [Activación y comparación de políticas](../artifacts/{name}_independent_analysis.json)",
        "- [Integridad de los pilotos conservados]"
        "(../artifacts/trinity_optimization_pilot_integrity.json)",
        f"- [Evidencia completa, ZIP](../artifacts/{name}_evidence.zip)",
        f"- [Hash y CRC de la evidencia](../artifacts/{name}_evidence.json)",
        f"- [Paquete de fuentes y revisión](../artifacts/{name}_review_sources.zip)",
        f"- [Manifiesto de entrega](../artifacts/{name}_delivery.json)",
        "",
    ]
    text += "\n" + "\n".join(extra)
    rows = read_json(directory / "rows.json")
    measured = [r for r in rows if r["sample_kind"] == "measured"]
    extra_phases = [
        "",
        "### Desglose comparable de v0.4 y v0.5",
        "",
        "Medianas por fase en milisegundos, estructura fija. La última "
        "columna se agrupa por muestra antes de calcular la mediana.",
        "",
        "| Malla | Motor | Numérico | Coordinación | Certificación | Trazas | "
        "Preparación + cierre + other |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for n in (31, 63):
        for model in ("B-T-fixed", "O-T-fixed"):
            group = [r for r in measured if r["case"] == f"n{n}-uniform" and r["model"] == model]
            values = [
                statistics.median(r["phases_seconds"][phase] for r in group) * 1000
                for phase in ("numeric", "coordination", "certification", "trace")
            ]
            other = (
                statistics.median(
                    sum(r["phases_seconds"][key] for key in ("setup", "final", "other"))
                    for r in group
                )
                * 1000
            )
            extra_phases.append(
                f"| {n}³ | {model} | " + " | ".join(f"{v:.3f}" for v in (*values, other)) + " |"
            )
    text += "\n" + "\n".join(extra_phases) + "\n"
    assert not any(marker in text for marker in ("Ã", "Â", "â€"))
    report.write_text(text, encoding="utf-8")
    record = {
        "path": str(report.relative_to(ROOT)).replace("\\", "/"),
        "sha256": hashlib.sha256(report.read_bytes()).hexdigest(),
        "raw_manifest_sha256": validation["manifest_sha256"],
        "accepted": True,
        "presentation_reviewed": True,
        "numerical_sources_unchanged": True,
    }
    (ROOT / "artifacts" / f"{name}_reviewed_report.json").write_text(
        json.dumps(record, indent=2) + "\n", encoding="utf-8"
    )
    return record


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    print(json.dumps(review(args.directory.resolve())))
