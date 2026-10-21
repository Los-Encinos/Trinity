"""Generate an inspectable technical readout from the immutable paired study."""

import argparse
import csv
import json
import statistics
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def number(value):
    return f"{value:.3f}" if value is not None else "sin muestra"


def summarize(directory):
    validation_path = ROOT / "artifacts" / f"{directory.name}_validation.json"
    validation = json.loads(validation_path.read_text())
    rows = json.loads((directory / "rows.json").read_text())
    measured = [r for r in rows if r["sample_kind"] == "measured" and r["passed"]]
    groups = {}
    for row in measured:
        groups.setdefault((row["case"], row["model"]), []).append(row)
    summaries = []
    for (case, model), samples in groups.items():
        summary = {"case": case, "model": model, "samples": len(samples)}
        for key in (
            "seconds",
            "process_seconds",
            "supervisor_peak_rss_bytes",
            "error_relative",
            "residual_relative",
            "iterations",
        ):
            values = [r[key] for r in samples]
            summary[f"{key}_median"] = statistics.median(values)
            summary[f"{key}_max"] = max(values)
        summary["time_p05_p95"] = np.quantile(
            [r["seconds"] for r in samples], [0.05, 0.95]
        ).tolist()
        summary["activations_per_run"] = [r["activations"] for r in samples]
        summary["phases_seconds_median"] = {
            key: statistics.median(r["phases_seconds"][key] for r in samples)
            for key in samples[0]["phases_seconds"]
        }
        summary["work"] = samples[0]["work"]
        summary["communication"] = samples[0]["communication"]
        summaries.append(summary)
    by_pair = {(p["case"], p["model"]): p for p in validation["pairs"]}
    overhead_goals = []
    for policy in ("fixed", "full", "selective"):
        checks = [by_pair.get((f"n{n}-uniform", f"O-T-{policy}")) for n in (31, 63)]
        overhead_goals.append(
            {
                "policy": policy,
                "target_met": all(
                    p
                    and p["samples"] == 30
                    and p["time_ratio_median"] <= 0.9
                    and p["memory_peak_ratio"] <= 1.05
                    for p in checks
                ),
            }
        )
    advantage = []
    for policy in ("fixed", "full", "selective"):
        for sizes in ((7, 15), (15, 31), (31, 63)):
            checks = [by_pair.get((f"n{n}-uniform", f"R-multilevel-{policy}")) for n in sizes]
            passed = all(
                p
                and p["samples"] == 30
                and p["time_ratio_median"] <= 0.9
                and p["memory_peak_ratio"] <= 1.05
                and (
                    p["work_ratio_median"] < 1
                    or (
                        p["total_bytes_ratio_median"] is not None
                        and p["total_bytes_ratio_median"] < 1
                    )
                )
                for p in checks
            )
            advantage.append({"policy": policy, "sizes": sizes, "target_met": passed})
    result = {
        "accepted": validation["accepted"],
        "attempts": validation["attempts"],
        "measured": len(measured),
        "summaries": summaries,
        "overhead_targets": overhead_goals,
        "architectural_advantage": advantage,
        "error_relative_max": max((r["error_relative"] for r in measured), default=None),
        "residual_relative_max": max((r["residual_relative"] for r in measured), default=None),
        "process_peak_rss_max": max((r["supervisor_peak_rss_bytes"] for r in rows), default=None),
        "limitations": [
            "Serial local transport; logical bytes are not network measurements.",
            "FlatControl ablates transport with identical numerical work.",
            "Dispersion quantiles are not confidence intervals.",
            "No advantage is inferred from activation alone.",
        ],
    }
    target = ROOT / "artifacts" / f"{directory.name}_summary.json"
    target.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    with target.with_suffix(".csv").open("w", newline="", encoding="utf-8") as handle:
        keys = [
            "case",
            "model",
            "samples",
            "seconds_median",
            "seconds_max",
            "supervisor_peak_rss_bytes_max",
            "iterations_median",
            "error_relative_max",
            "residual_relative_max",
        ]
        writer = csv.DictWriter(handle, fieldnames=keys, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(summaries)
    lines = [
        "# Trinity v0.5â€“v0.6: optimizaciÃ³n y autonomÃ­a regional",
        "",
        f"Estado de aceptaciÃ³n del protocolo: **{validation['accepted']}**. "
        "La aceptaciÃ³n no exige ventaja de rendimiento.",
        "",
        f"{len(rows)} intentos, {len(measured)} mediciones exitosas; "
        f"{validation['failures']} fallos. Replay de {validation['unique_replays']} "
        f"configuraciones contra {validation['replays_verified']} resultados; "
        f"{validation['artifact_hashes_verified']} hashes de artefactos verificados.",
        "",
        "## Equivalencia y coste de v0.5",
        "",
        "Razones de medianas emparejadas v0.5/v0.4 para estructura fija. "
        "Memoria: cociente entre mÃ¡ximos del proceso observados en cada grupo.",
        "",
        "| Malla | Tiempo relativo | Memoria relativa | Muestras |",
        "| --- | ---: | ---: | ---: |",
    ]
    for n in (7, 15, 31, 63):
        p = by_pair.get((f"n{n}-uniform", "O-T-fixed"))
        if p:
            lines.append(
                f"| {n}Â³ | {number(p['time_ratio_median'])} | "
                f"{number(p['memory_peak_ratio'])} | {p['samples']} |"
            )
    lines += [
        "",
        f"Objetivos de tiempo y memoria por polÃ­tica: `{overhead_goals}`.",
        "",
        "La soluciÃ³n, el contenido lÃ³gico de los mensajes, el trabajo y el ledger "
        "de v0.5 se contrastan con el motor v0.4 conservado. Las optimizaciones "
        "son optativas: no sustituyen automÃ¡ticamente el motor anterior.",
        "",
        "## AutonomÃ­a y control numÃ©ricamente equivalente",
        "",
        "La hija regional suma correcciones, las devuelve a sus progenitoras y "
        "cada mundo responde ante su envolvente inmediata. FGMRES conserva los "
        "vectores particionados. Las semillas interiores ejecutan trabajo local "
        "real y tienen geometrÃ­a, genealogÃ­a y Tiers verificados.",
        "",
        "| Malla uniforme | MÃ©todo | PolÃ­tica | Trinity/control: tiempo |",
        "| --- | --- | --- | ---: |",
    ]
    for p in validation["pairs"]:
        if p["model"].startswith("R-") and p["case"].endswith("uniform"):
            _, method, policy = p["model"].split("-")
            lines.append(
                f"| {p['case']} | {method} | {policy} | {number(p['time_ratio_median'])} |"
            )
    lines += [
        "",
        "Ventaja arquitectÃ³nica segÃºn el umbral predeclarado: **"
        + str(any(a["target_met"] for a in advantage))
        + "**.",
        "",
        "El control plano ejecuta exactamente el mismo trabajo numÃ©rico y omite "
        "el transporte. Esta ablaciÃ³n identifica su coste; por sÃ­ sola no demuestra "
        "la inexistencia de otra clase de problemas favorable a la recursiÃ³n. "
        "La comunicaciÃ³n del control sin transporte es cero por definiciÃ³n; "
        "su razÃ³n de bytes se deja indefinida, sin atribuirle una red fÃ­sica.",
        "",
        "## PrecisiÃ³n, activaciÃ³n y lÃ­mites",
        "",
        f"Error relativo mÃ¡ximo: {result['error_relative_max']:.3e}; "
        f"residuo externo mÃ¡ximo: {result['residual_relative_max']:.3e}; "
        f"mÃ¡ximo de RSS observado: {result['process_peak_rss_max'] / 1024**2:.3f} MiB.",
        "",
        "La tolerancia global es 1e-10 y la del error 1e-8. El contrato local "
        "multinivel usa residuo relativo <=0.5; el directo <=1e-11. La selecciÃ³n "
        "depende de tres ventanas regionales de estancamiento. Las activaciones "
        "y comparaciones fija/completa/selectiva estÃ¡n en el resumen JSON; "
        "no se toma el nÃºmero de actores como beneficio.",
        "",
        "No se infiere complejidad asintÃ³tica con cuatro mallas ni equivalencia "
        "con ejecuciÃ³n distribuida. Los cambios de mÃ©todo numÃ©rico se separan "
        "de las optimizaciones de v0.5. No se acreditan propiedades cuÃ¡nticas.",
        "",
        "## ReproducciÃ³n y evidencia",
        "",
        "- [Contrato congelado](../experiments/trinity_optimization_v0_5_v0_6.md)",
        f"- [Manifiesto original](../results/{directory.name}/manifest.json)",
        f"- [AceptaciÃ³n derivada](../artifacts/{directory.name}_validation.json)",
        f"- [Resumen completo](../artifacts/{directory.name}_summary.json)",
        f"- [Tabla CSV](../artifacts/{directory.name}_summary.csv)",
        f"- [Fuentes conservadas](../results/{directory.name}/sources.zip)",
        "",
    ]
    report = ROOT / "docs" / "Trinity_Resultado_Optimizacion_Autonomia_v0_5_v0_6.md"
    report.write_text("\n".join(lines), encoding="utf-8")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    result = summarize(args.directory.resolve())
    print(json.dumps({k: v for k, v in result.items() if k != "summaries"}, indent=2))
