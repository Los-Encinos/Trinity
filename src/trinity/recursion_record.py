"""Reproducible records and inspection figures for the first interior generation."""

import hashlib
import json
import zipfile
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

from .protocol_record import collect_provenance
from .protocol_recursion import PROTOCOL_DOCUMENT, PROTOCOL_ID, run_recursion_r1_protocol


def render_recursion_figures(report, output):
    """Equal geometric scales, actual saved spheres, 3D view and exact planar sections.

    Surface meshes are for inspection only; acceptance uses analytic inequalities.
    """
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.patches import Circle

    outputs = []
    u, v = np.meshgrid(np.linspace(0, 2 * np.pi, 65), np.linspace(0, np.pi, 33))
    unit = (np.sin(v) * np.cos(u), np.sin(v) * np.sin(u), np.cos(v))
    parent_color, child_color = "#145DA0", "#B36A00"
    with plt.rc_context(
        {"font.family": "DejaVu Sans", "font.size": 10, "svg.hashsalt": PROTOCOL_ID}
    ):
        for key, name, title in (
            (report["baseline"], "pair_generation", "Dos progenitoras: d/r = 1"),
            (
                report["three_spheres"],
                "three_generation",
                "Tres progenitoras: separaciones adyacentes 1.5 r",
            ),
        ):
            result = report["runs"][key]["result"]
            parents = result["initial_generation"]["spheres"]
            children = result["first_generation"]["spheres"]
            lineage = {a["daughter_id"]: ", ".join(a["parents"]) for a in result["attempts"]}
            all_spheres = parents + children
            low = np.min([np.asarray(s["center"]) - s["radius"] for s in all_spheres], axis=0)
            high = np.max([np.asarray(s["center"]) + s["radius"] for s in all_spheres], axis=0)
            center = (low + high) / 2
            half = max(high - low) / 2 * 1.08
            fig = plt.figure(figsize=(11.6, 5.5))
            fig.subplots_adjust(left=0.04, right=0.98, bottom=0.23, top=0.85, wspace=0.18)
            try:
                ax3 = fig.add_subplot(121, projection="3d")
                ax2 = fig.add_subplot(122)
                fig.suptitle("Trinity R1 · " + title, fontsize=14)
                for generation, spheres, color in (
                    (0, parents, parent_color),
                    (1, children, child_color),
                ):
                    for i, sphere in enumerate(spheres):
                        c, r = np.asarray(sphere["center"]), sphere["radius"]
                        surface = [c[j] + r * unit[j] for j in range(3)]
                        ax3.plot_surface(
                            *surface,
                            color=color,
                            alpha=0.09 if generation == 0 else 0.95,
                            linewidth=0,
                            shade=False,
                        )
                        if generation == 0:
                            ax3.plot_wireframe(
                                *surface,
                                color=color,
                                alpha=0.22,
                                rstride=8,
                                cstride=8,
                                linewidth=0.4,
                            )
                        ax2.add_patch(
                            Circle(
                                c[:2],
                                r,
                                facecolor="none" if generation == 0 else color,
                                edgecolor=color,
                                linewidth=1.3,
                                linestyle="--" if generation == 0 else "-",
                                alpha=0.85,
                            )
                        )
                        label = (
                            sphere["id"]
                            if generation == 0
                            else f"h{i + 1} ({lineage[sphere['id']]})"
                        )
                        ax2.annotate(
                            label,
                            (c[0], c[1] if generation == 0 else c[1] - r),
                            xytext=(0, 14 if generation == 0 else -14),
                            textcoords="offset points",
                            ha="center",
                            color=color,
                        )
                        ax2.plot(
                            c[0], c[1], "+" if generation == 0 else "o", color=color, markersize=4
                        )
                for j, setter in enumerate((ax3.set_xlim, ax3.set_ylim, ax3.set_zlim)):
                    setter(center[j] - half, center[j] + half)
                ax3.set_box_aspect((1, 1, 1))
                ax3.set_proj_type("ortho")
                ax3.view_init(elev=22, azim=-65)
                ax3.set(
                    xlabel="x (L)", ylabel="y (L)", zlabel="z (L)", title="Vista 3D ortográfica"
                )
                ax2.set(
                    xlim=(low[0] - 0.15, high[0] + 0.15),
                    ylim=(-1.2, 1.2),
                    xlabel="x (L)",
                    ylabel="y (L)",
                    title="Corte z = 0; escala geométrica igual",
                )
                ax2.set_aspect("equal", adjustable="box")
                ax2.grid(True, alpha=0.2)
                fig.legend(
                    handles=[
                        Line2D(
                            [], [], color=parent_color, linestyle="--", label="G₀: progenitoras"
                        ),
                        Line2D([], [], color=child_color, linewidth=3, label="G₁: hijas"),
                    ],
                    loc="lower center",
                    bbox_to_anchor=(0.5, 0.10),
                    ncols=2,
                    frameon=False,
                )
                radii = ", ".join(f"{s['radius']:g}" for s in children)
                fig.text(
                    0.5,
                    0.04,
                    f"r = 1 L · η = 1/2 · radios hijos: {radii} L · "
                    "contención verificada por desigualdades",
                    fontsize=9,
                    ha="center",
                )
                for extension in ("png", "svg"):
                    path = Path(output) / f"{name}.{extension}"
                    fig.savefig(
                        path, dpi=180, metadata={"Date": None} if extension == "svg" else None
                    )
                    outputs.append(path.name)
            finally:
                plt.close(fig)
    return outputs


def _summary(report, manifest):
    lines = [
        f"# {PROTOCOL_ID}",
        "",
        f"Estado: {'PASS' if manifest['accepted'] else 'FAIL'}.",
        f"Casos y controles: {len(report['runs'])}; comprobaciones: {len(report['checks'])}; "
        f"fallidas: {len(report['failed_checks'])}.",
        "",
        "| Caso | Progenitoras | Centro hijo (L) | Radio (L) | Margen mínimo (L) |",
        "| --- | --- | --- | ---: | ---: |",
    ]
    for name in ("pair_0.5/base", "pair_1/base", "pair_1.5/base", "pair_1.75/base", "three/base"):
        for attempt in report["runs"].get(name, {}).get("result", {}).get("attempts", []):
            if attempt["child"] is not None:
                lines.append(
                    f"| {name} | {', '.join(attempt['parents'])} | {attempt['centroid']} | "
                    f"{attempt['radius']:.16g} | {min(attempt['margins']):.16g} |"
                )
    lines += [
        "",
        "Las referencias son el centroide por simetría, la holgura r-d/2 y "
        "la contención de la Proposición 8.1. La cuadratura contrasta volumen y primer "
        "momento; sus errores estimados no son cotas rigurosas de contención.",
        "",
    ]
    if manifest["accepted"]:
        lines += [
            "El código reproduce la primera generación candidata y sus márgenes de "
            "contención dentro de las tolerancias. Se verificaron selección, fronteras, "
            "transformaciones, linajes y conservación de hijas coincidentes.",
            "",
        ]
    else:
        lines += [
            "Esta corrida no satisface todos los criterios. Los resultados disponibles "
            "se conservan para diagnosticar los fallos; no se concluye aceptación.",
            "",
        ]
    lines += [
        "Coincidencia, tangencia y separación de progenitoras quedan inactivas por la "
        "política de R1. El control cercano a tangencia queda unresolved_near_boundary. "
        "Las hijas coincidentes conservan sus linajes y no se fusionan.",
        "",
        "La generación es una construcción geométrica. Generaciones sucesivas, "
        "intersecciones múltiples generales, fusión, crecimiento combinatorio y "
        "transferencia cuántica requieren definiciones posteriores. Esta corrida "
        "no establece evolución cuántica ni ventaja computacional.",
        "",
        "[Resultados y errores](report.json) · [Procedencia](manifest.json) · "
        "[Fuentes](sources.zip)",
        "",
    ]
    for name in ("pair_generation", "three_generation"):
        if f"{name}.png" in manifest["artifacts_sha256"]:
            lines += [f"![{name}]({name}.png)", f"[SVG]({name}.svg)", ""]
    lines += [f"- Comprobación fallida: {name}" for name in report["failed_checks"]]
    lines += [f"- Error: {error}" for error in report["errors"] + manifest["errors"]]
    return "\n".join(lines) + "\n"


def execute_recursion_r1_protocol(output: Path, command: list[str], *, root=None):
    """Exclusive output, source snapshot, and recorded numeric/artifact failures."""
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    root = Path(root).resolve() if root is not None else Path(__file__).resolve().parents[2]
    manifest = collect_provenance(
        root, command, protocol_id=PROTOCOL_ID, additional_sources=(PROTOCOL_DOCUMENT,)
    )
    report = run_recursion_r1_protocol()
    manifest.update(artifacts_sha256={}, artifacts_complete=False)
    (output / "report.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8"
    )
    try:
        with zipfile.ZipFile(
            output / "sources.zip", "w", compression=zipfile.ZIP_DEFLATED
        ) as archive:
            for relative, expected in manifest["hashes_sha256"].items():
                data = (root / relative).read_bytes()
                if hashlib.sha256(data).hexdigest() != expected:
                    raise RuntimeError(f"Source changed during run: {relative}")
                archive.writestr(relative, data)
        if report["passed"]:
            render_recursion_figures(report, output)
            manifest["figures_status"] = "generated"
        else:
            manifest["figures_status"] = "skipped_invalid_report"
        manifest["artifacts_complete"] = True
    except Exception as error:
        manifest["errors"].append(f"Artifact generation: {type(error).__name__}: {error}")
        manifest["figures_status"] = "incomplete"
    for path in sorted(output.iterdir()):
        if path.is_file():
            manifest["artifacts_sha256"][path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
    manifest["accepted"] = (
        report["passed"]
        and manifest["complete"]
        and manifest["artifacts_complete"]
        and not manifest["errors"]
    )
    manifest["finished_at"] = datetime.now(UTC).isoformat()
    summary = output / "summary.md"
    summary.write_text(_summary(report, manifest), encoding="utf-8")
    manifest["artifacts_sha256"][summary.name] = hashlib.sha256(summary.read_bytes()).hexdigest()
    (output / "manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8"
    )
    return dict(
        passed=manifest["accepted"],
        output=str(output.resolve()),
        runs=len(report["runs"]),
        checks=len(report["checks"]),
        failed_checks=report["failed_checks"],
        errors=report["errors"] + manifest["errors"],
    )
