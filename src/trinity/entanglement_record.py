"""Reproducible local records and static scientific figures for the new protocol."""

import csv
import hashlib
import json
import traceback
import zipfile
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

from ._entanglement_reference import analytic_reference, comparison_reference, reference_fraction
from .protocol_entanglement import PROTOCOL_ID, run_entanglement_protocol
from .protocol_record import collect_provenance

PROTOCOL_DOCUMENT = "docs/Trinity_Protocolo_3Q_Entanglement_v0_1.md"


def sweep_rows(report):
    """One row per requested point/order, including failed or incomplete points."""
    rows = []
    for point in report["points"]:
        comparison = report["comparisons"].get(point["comparison"], {}).get("actual", {})
        for order, label in point["runs"].items():
            run = report["runs"].get(label, {})
            result, diag = run.get("result", {}), run.get("diagnostics", {})
            row = {
                "protocol_id": PROTOCOL_ID,
                "run": label,
                "x": point["x"],
                "y": point["y"],
                "order": order,
                "length_unit": "L",
                "volume_unit": "L^3",
                "angle_unit": "rad",
                "entropy_unit": "bit",
                "passed": point["passed"] and run.get("passed", False),
                "completed": run.get("completed", False),
                "analytic_classification": run.get("reference", {}).get(
                    "analytic_classification", ""
                ),
                "numerical_gme_status": diag.get("numerical_gme_status", ""),
            }
            for term in ("A", "B"):
                intersection = result.get("intersections", {}).get(term, {})
                row.update(
                    {
                        f"distance_{term}": intersection.get("distance"),
                        f"volume_{term}": intersection.get("volume"),
                        f"fraction_{term}": intersection.get("fraction"),
                        f"angle_{term}": result.get("angles", {}).get(term),
                    }
                )
            for group, prefix, keys in (
                ("entropies", "S", ("q1", "q2", "q3", "q1q2", "q1q3", "q2q3")),
                ("q_values", "Q", ("q1", "q2", "q3")),
                ("negativities", "N", ("q1q2", "q1q3", "q2q3")),
            ):
                for key in keys:
                    row[f"{prefix}_{key}"] = diag.get(group, {}).get(key)
            row["three_tangle"] = diag.get("three_tangle")
            for name in ("XXZ", "YXI", "XXI", "YXZ"):
                row[name] = result.get("observables", {}).get(name)
            for name in ("fidelity", "delta_XXZ", "density_distance_squared"):
                row[name] = comparison.get(name)
            row["one_minus_fidelity"] = 1 - comparison["fidelity"] if comparison else None
            errors = diag.get("errors", {})
            row["normalization_error"] = errors.get("normalization")
            row["purity_error"] = errors.get("purity")
            row["unitarity_error"] = result.get("errors", {}).get("composition_unitarity")
            for group in ("hermiticity", "trace"):
                row[f"max_{group}_error"] = max(errors.get(group, {}).values(), default=None)
            row["min_density_eigenvalue"] = min(
                errors.get("min_eigenvalue", {}).values(), default=None
            )
            differences = [
                c["max_abs_error"]
                for c in report["checks"]
                if c["name"].startswith(label + "/") and c.get("max_abs_error") is not None
            ]
            row["max_reference_error"] = max(differences, default=None)
            rows.append(row)
    return rows


def render_figures(report, output):
    """Analytic curves and actual calculated points; no stochastic error bars."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    rows = sweep_rows(report)
    x = np.array([p["x"] for p in report["points"]])
    dense = np.linspace(x.min(), x.max(), 201) if len(x) > 1 else x
    colors = {"AB": "#145DA0", "BA": "#B36A00"}
    markers = {"AB": "o", "BA": "s"}
    references = {
        order: [
            analytic_reference(
                np.pi / 4 * reference_fraction(t), np.pi / 4 * reference_fraction(t), order
            )
            for t in dense
        ]
        for order in colors
    }
    outputs = []
    with plt.rc_context(
        {
            "font.family": "DejaVu Sans",
            "font.size": 10,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.edgecolor": "#444444",
            "text.color": "#222222",
            "axes.labelcolor": "#222222",
            "svg.hashsalt": PROTOCOL_ID,
        }
    ):

        def panels(title):
            fig, axes = plt.subplots(1, 2, figsize=(11, 4.6), layout="constrained")
            fig.suptitle(title, fontsize=13)
            for ax in axes:
                ax.set_xlabel(r"Separación normalizada $x=y=d/r$")
                ax.grid(True, color="#dddddd", linewidth=0.6, alpha=0.7)
                ax.set_axisbelow(True)
                ax.set_xticks(x)
            return fig, axes

        def series(ax, order, values, column):
            calculated = [r[column] for r in rows if r["order"] == order]
            ax.plot(
                dense,
                values,
                color=colors[order],
                linestyle="-" if order == "AB" else "--",
                linewidth=1.6,
                label=f"{order}: analítica",
            )
            ax.plot(
                x,
                calculated,
                linestyle="none",
                marker=markers[order],
                markersize=5,
                markerfacecolor="white",
                markeredgecolor=colors[order],
                label=f"{order}: cálculo matricial",
            )

        def save(fig, name):
            fig.supxlabel(r"Trinity 3Q · $|00+\rangle$ · λA = λB = π/4 · sin muestreo", fontsize=9)
            try:
                for extension in ("png", "svg"):
                    path = output / f"{name}.{extension}"
                    metadata = {"Date": None} if extension == "svg" else None
                    fig.savefig(path, dpi=180, metadata=metadata)
                    outputs.append(path.name)
            finally:
                plt.close(fig)

        fig, axes = panels("Entrelazamiento entre particiones y 3-tangle")
        for order in colors:
            series(axes[0], order, [r["entropies"]["q3"] for r in references[order]], "S_q3")
            series(axes[1], order, [r["three_tangle"] for r in references[order]], "three_tangle")
        for ax, label, threshold in zip(
            axes, ("S₃ (bits)", "3-tangle (adimensional)"), (1e-10, 1e-12), strict=True
        ):
            ax.set_ylabel(label)
            ax.set_yscale("symlog", linthresh=threshold)
            ax.set_title(f"Escala symlog; región lineal ±{threshold:g}", fontsize=10)
            ax.legend(fontsize=8)
        save(fig, "partitions")

        fig, axes = panels("Entrelazamiento de las parejas reducidas")
        for order in colors:
            series(axes[0], order, [r["negativities"]["q1q2"] for r in references[order]], "N_q1q2")
            for key, marker in (("q1q3", "o"), ("q2q3", "s")):
                axes[1].plot(
                    x,
                    [r[f"N_{key}"] for r in rows if r["order"] == order],
                    linestyle="none",
                    marker=marker,
                    markersize=5,
                    markerfacecolor="white" if order == "AB" else colors[order],
                    markeredgecolor=colors[order],
                    label=f"{key}, {order}: cálculo",
                )
        axes[1].plot(
            dense, np.zeros_like(dense), "--", color="#333333", label="Referencia analítica: 0"
        )
        axes[0].set_ylabel("Negatividad N₁₂ (adimensional)")
        axes[1].set_ylabel("Negatividad N₁₃ y N₂₃ (adimensional)")
        axes[1].set_ylim(-1e-12, 1e-12)
        axes[1].set_title("Vista a escala de tolerancia numérica", fontsize=10)
        for ax in axes:
            ax.legend(fontsize=8)
        save(fig, "pairs")

        fig, axes = panels("Diferencia entre los órdenes AB y BA")
        comparison = [
            comparison_reference(
                np.pi / 4 * reference_fraction(t), np.pi / 4 * reference_fraction(t)
            )
            for t in dense
        ]
        for ax, key, label in zip(
            axes,
            ("delta_XXZ", "fidelity"),
            ("ΔXXZ = ⟨XXZ⟩AB − ⟨XXZ⟩BA", "1 − F (adimensional)"),
            strict=True,
        ):
            theory = np.array([r[key] for r in comparison])
            actual = np.array([r[key] for r in rows if r["order"] == "AB"])
            if key == "fidelity":
                theory, actual = 1 - theory, 1 - actual
                ax.set_yscale("log")
            ax.plot(dense, theory, color=colors["AB"], label="Referencia analítica", linewidth=1.6)
            ax.plot(
                x,
                actual,
                "o",
                markerfacecolor="white",
                markeredgecolor=colors["AB"],
                label="Cálculo matricial",
                markersize=5,
            )
            ax.set_ylabel(label)
            ax.legend(fontsize=8)
        save(fig, "order_comparison")
    return outputs


def _summary(report, manifest):
    lines = [
        f"# {PROTOCOL_ID}",
        "",
        f"Estado: {'PASS' if manifest['accepted'] else 'FAIL'}.",
        f"Etapa solicitada: {report['requested_stage']}; estados: {report['stages']}.",
        f"Evaluaciones: {len(report['runs'])}; comprobaciones: {len(report['checks'])}; "
        f"fallidas: {len(report['failed_checks'])}.",
        "",
        "| x=y | Orden | S₃ (bits) | 3-tangle | Clasificación analítica | Diagnóstico numérico |",
        "| ---: | --- | ---: | ---: | --- | --- |",
    ]
    for row in sweep_rows(report):
        s3 = row["S_q3"]
        tau = row["three_tangle"]
        lines.append(
            f"| {row['x']:g} | {row['order']} | "
            f"{format(s3, '.12g') if isinstance(s3, (int, float)) else 'sin resultado'} | "
            f"{format(tau, '.12g') if isinstance(tau, (int, float)) else 'sin resultado'} | "
            f"{row['analytic_classification']} | {row['numerical_gme_status']} |"
        )
    comparison = report["comparisons"].get("baseline", {}).get("actual", {})
    lines += [
        "",
        "Caso fijo x=y=1.5:",
        "",
        *[
            f"- {k}: {format(v, '.16g') if isinstance(v, (int, float)) else v}"
            for k, v in comparison.items()
        ],
        "",
    ]
    if manifest["accepted"]:
        lines += [
            "Las predicciones analíticas y los cálculos matriciales concuerdan dentro de las "
            "tolerancias registradas. AB presenta entrelazamiento genuinamente tripartito "
            "en los puntos evaluados; BA satisface la factorización 12|3.",
            "Las reducciones 13 y 23 son separables por su descomposición analítica; "
            "sus negatividades numéricas concuerdan con cero.",
            "",
        ]
    else:
        lines += [
            "Esta corrida no satisface todos los criterios de aceptación. "
            "Las predicciones analíticas no sustituyen las comprobaciones fallidas.",
            "",
        ]
    lines += [
        "La geometría selecciona los ángulos de un circuito convencional. El control con "
        "ángulos iguales verifica esa equivalencia. Estos resultados no establecen un "
        "mecanismo físico geométrico, una interacción fundamental de tres cuerpos "
        "ni ventaja computacional.",
        "",
        "Un diagnóstico unresolved_near_biseparability expresa resolución numérica "
        "insuficiente para certificar GME; no demuestra separabilidad. Las conclusiones de "
        "separabilidad aquí proceden de factorizaciones o mezclas separables analíticas.",
        "",
        "Se verificó una familia pura, ideal y determinista. El barrido asimétrico, "
        "ruido, generaciones y comparación de utilidad permanecen pendientes.",
        "",
        "[Resultados y errores](report.json) · [Procedencia](manifest.json) · "
        "[Tabla](sweep.csv) · [Fuentes de la corrida](sources.zip)",
        "",
    ]
    for name in ("partitions", "pairs", "order_comparison"):
        if f"{name}.png" in manifest.get("artifacts_sha256", {}):
            lines += [f"![{name}]({name}.png)", f"[Versión vectorial]({name}.svg)", ""]
    if report["failed_checks"]:
        lines += ["Comprobaciones fallidas:", "", *[f"- {s}" for s in report["failed_checks"]], ""]
    for error in report["errors"]:
        lines += [f"Error en {error['run']}: {error['type']}: {error['message']}", ""]
    for error in manifest["errors"]:
        lines += [f"Error de registro: {error}", ""]
    return "\n".join(lines)


def execute_entanglement_protocol(output: Path, command: list[str], *, stage="fixed", root=None):
    """Exclusive output; numeric, provenance and artifact failures all prevent acceptance."""
    if stage not in ("fixed", "symmetric"):
        raise ValueError("stage must be fixed or symmetric")
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    root = Path(root).resolve() if root is not None else Path(__file__).resolve().parents[2]
    manifest = collect_provenance(
        root, command, protocol_id=PROTOCOL_ID, additional_sources=(PROTOCOL_DOCUMENT,)
    )
    report = run_entanglement_protocol(stage=stage)
    manifest["artifacts_sha256"] = {}
    manifest["artifacts_complete"] = False
    report_path = output / "report.json"
    report_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    artifacts = ["report.json"]
    try:
        rows = sweep_rows(report)
        with (output / "sweep.csv").open("w", encoding="utf-8", newline="") as stream:
            if rows:
                writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
                writer.writeheader()
                writer.writerows(rows)
        artifacts.append("sweep.csv")
        with zipfile.ZipFile(
            output / "sources.zip", "w", compression=zipfile.ZIP_DEFLATED
        ) as archive:
            for relative, expected_hash in manifest["hashes_sha256"].items():
                data = (root / relative).read_bytes()
                if hashlib.sha256(data).hexdigest() != expected_hash:
                    raise RuntimeError(f"Source changed during run: {relative}")
                archive.writestr(relative, data)
        artifacts.append("sources.zip")
        if report["passed"]:
            artifacts.extend(render_figures(report, output))
            manifest["figures_status"] = "generated"
        else:
            manifest["figures_status"] = "skipped_invalid_report"
        manifest["artifacts_complete"] = True
    except Exception as error:
        manifest["errors"].append(f"Artifact generation: {type(error).__name__}: {error}")
        manifest["artifact_traceback"] = traceback.format_exc()
    for name in artifacts:
        manifest["artifacts_sha256"][name] = hashlib.sha256(
            (output / name).read_bytes()
        ).hexdigest()
    manifest["accepted"] = (
        report["passed"] and manifest["complete"] and manifest["artifacts_complete"]
    )
    manifest["finished_at"] = datetime.now(UTC).isoformat()
    summary = output / "summary.md"
    summary.write_text(_summary(report, manifest), encoding="utf-8")
    manifest["artifacts_sha256"]["summary.md"] = hashlib.sha256(summary.read_bytes()).hexdigest()
    (output / "manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8"
    )
    return {
        "passed": manifest["accepted"],
        "output": str(output.resolve()),
        "stages": report["stages"],
        "runs": len(report["runs"]),
        "checks": len(report["checks"]),
        "failed_checks": report["failed_checks"],
        "errors": report["errors"] + manifest["errors"],
        "comparison": report["comparisons"].get("baseline", {}).get("actual", {}),
    }
