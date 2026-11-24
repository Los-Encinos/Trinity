"""Compose the actual program coverage in TVS; never launches scientific jobs."""
# ruff: noqa: E402, E501

import argparse
import os
import re
import shutil
import subprocess
import zipfile
from pathlib import Path

for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[key] = "1"

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import yaml
from matplotlib import font_manager

from trinity.platform.tu.gates import checked_file
from trinity.qcd.audit import ROOT, read_json, sha256, utc_now, write_json
from trinity.viz.editorial import prepare_resources, resource_record, write_css
from trinity.viz.fonts import font_audit
from trinity.viz.lint import lint_html, lint_publication, render_warnings

HERE = Path(__file__).resolve().parent


def fonts():
    expected = {
        "CourierPrime-Regular.ttf": "72f793376f8e2841656bf21d77a5de010f2929bd6956a22ee848ad0c7eb978af",
        "CourierPrime-Bold.ttf": "ff1f38786c849d1c41fa8e447960abdb2bd75fdfb0cfcdeb524fad65a5af3638",
        "OFL.txt": "9a755af092b494944c99f471be6fddd19b006a448fefdc4717e4ee0aa09a97b0",
    }
    for name, checksum in expected.items():
        if sha256(HERE / "fonts" / name) != checksum:
            raise ValueError("original Courier Prime resource altered")
    paths = [
        Path(os.environ["LOCALAPPDATA"]) / "Microsoft/Windows/Fonts" / f"Michelangelus-{s}.ttf"
        for s in ("Regular", "Bold", "Italic", "BoldItalic")
    ]
    paths += [HERE / "fonts" / n for n in expected if n.endswith(".ttf")]
    for name in ("texgyreheros-regular.otf", "texgyreheros-bold.otf", "texgyretermes-math.otf"):
        value = subprocess.check_output(["kpsewhich", name], text=True, encoding="utf-8").strip()
        if not value:
            raise ValueError(f"missing original font: {name}")
        paths.append(Path(value))
    report = font_audit(paths)
    if not report["profiles"]["autoral"]["ready"]:
        raise ValueError(report)
    for path in paths:
        font_manager.fontManager.addfont(str(path))
    plt.rcParams.update(
        {
            "font.family": "TeX Gyre Heros",
            "font.size": 9,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "savefig.dpi": 240,
            "axes.prop_cycle": plt.cycler(color=["black", ".3", ".55"]),
            "pdf.fonttype": 42,
        }
    )
    return paths, report


def plot_series(output, table, family, title, xkey, xlabel, primary):
    fig, axes = plt.subplots(1, 2, figsize=(6.1, 3.7))
    lines = []
    for index, ((control, source), rows) in enumerate(table.groupby(["control", "source_hash"])):
        style = dict(
            marker=["o", "s", "^", "D", "v", "P", "X", "+", "*"][index % 9],
            linestyle=["-", "--", ":", "-."][index // 3 % 4],
            markersize=3,
            linewidth=0.8,
            label=f"{control} / {source[:6]}",
        )
        for axis, metric in zip(axes, (primary, "wall_s"), strict=True):
            values = rows[rows.metric == metric].sort_values(xkey)
            if len(values):
                (line,) = axis.plot(values[xkey], values["mean"], **style)
                if axis is axes[1]:
                    lines.append(line)
    axes[0].set_ylabel(
        {
            "makespan": "Makespan (ticks simulados)",
            "utility": "Utilidad ponderada",
            "regret": "Regret medio por episodio",
            "update_s": "Actualización (s)",
            "amortized_query_s": "Coste amortizado (s/consulta)",
            "route_cost": "Coste de ruta",
            "wasted_work": "Trabajo simulado perdido",
            "functional_equivalence_error": "Error de equivalencia",
        }.get(primary, primary)
    )
    axes[1].set_ylabel("Tiempo completo por proceso (s)")
    for axis in axes:
        axis.set_xlabel(xlabel)
        axis.grid(alpha=0.18)
        if xkey == "size":
            axis.set_xscale("log")
            sizes = sorted(table[xkey].unique())
            axis.set_xticks(sizes, labels=[str(int(v)) for v in sizes])
            axis.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
            if len(sizes) == 1:
                axis.set_xlim(sizes[0] * 0.85, sizes[0] * 1.15)
    times = table.loc[table.metric == "wall_s", "mean"].dropna()
    if len(times) and times.min() > 0 and times.max() / times.min() >= 10:
        axes[1].set_yscale("log")
    else:
        axes[1].set_ylim(bottom=0)
    if primary == "functional_equivalence_error":
        axes[0].axhline(1e-10, color="black", linestyle=":", linewidth=0.7)
        axes[0].set_ylim(0, 1.1e-10)
        axes[0].text(0.02, 0.78, "Tolerancia 1e-10", transform=axes[0].transAxes, fontsize=8)
    fig.suptitle(title + " · " + family, fontsize=10)
    if lines:
        fig.legend(handles=lines, loc="lower center", ncol=3, fontsize=7.5, frameon=False)
    fig.tight_layout(rect=(0, 0.20, 1, 0.94))
    name = f"series-{len(list((output / 'figures').glob('*.png'))):03}.png"
    fig.savefig(output / "figures" / name)
    plt.close(fig)
    return name


def spatial_scene(public, destination):
    import pyvista as pv

    modules = public["modules"][:64]
    centers = np.array([m["center"] for m in modules])
    radii = np.array([m["radius"] for m in modules])[:, None]
    lower, upper = (centers - radii).min(axis=0), (centers + radii).max(axis=0)
    bounds = tuple(v for pair in zip(lower, upper, strict=True) for v in pair)
    plot = pv.Plotter(off_screen=True, window_size=(1500, 900))
    plot.set_background("white")
    for module in modules:
        sphere = pv.Sphere(
            radius=module["radius"], center=module["center"], theta_resolution=16, phi_resolution=16
        )
        plot.add_mesh(sphere, color="gray", opacity=0.18, show_edges=True, edge_color="black")
    queries = np.asarray(public["queries"], dtype=float)
    inside = np.all((queries >= lower) & (queries <= upper), axis=1)
    if inside.any():
        plot.add_points(queries[inside], color="black", point_size=7, render_points_as_spheres=True)
    plot.view_isometric()
    plot.reset_camera(bounds=bounds)
    plot.show_bounds(
        bounds=bounds,
        xtitle="x",
        ytitle="y",
        ztitle="z",
        n_xlabels=3,
        n_ylabels=3,
        n_zlabels=3,
        color="black",
        font_size=28,
        bold=False,
        location="outer",
        ticks="outside",
        fmt="%.0f",
        grid="back",
        all_edges=False,
    )
    plot.reset_camera(bounds=bounds)
    plot.camera.zoom(0.8)
    plot.screenshot(str(destination))
    plot.close()
    return {
        "modules_shown": len(modules),
        "modules_total": len(public["modules"]),
        "camera_bounds": bounds,
        "queries_shown": int(inside.sum()),
        "queries_outside_module_bounds": int((~inside).sum()),
        "scope": "Local module bounds; exterior queries omitted from this illustration; all inputs archived",
    }


def geometry(output, definition, state):
    for row in definition["rows"]:
        st = state["rows"][row["id"]]
        if row["config"]["experiment_id"] != "TU-P04-A" or st["status"] != "MAIN_COMPLETE":
            continue
        main = Path(st["main"])
        prepared = read_json(main / "preparation/result.json")
        job = next(j for j in read_json(main / "plan.json")["work"] if not j["warmup"])
        bundle = checked_file(prepared["instances"][job["bundle_id"]])
        write_json(output / "data/geometry-input.json", bundle, exclusive=True)
        view = spatial_scene(bundle["public"], output / "figures/geometry.png")
        write_json(output / "data/geometry-view.json", view, exclusive=True)
        return (
            "![Entrada espacial de una principal efectivamente ejecutada. Se muestran hasta 64 "
            "módulos y las consultas archivadas en unidades del generador. El encuadre sigue el "
            "volumen de los módulos; las consultas exteriores se omiten en esta vista, sin eliminarse "
            "de los datos. Esta ilustración no mide rendimiento. "
            "Fuente: `data/geometry-input.json`, representación PyVista.](figures/geometry.png)"
            '{#fig-geometria width=145mm fig-alt="Esferas y consultas de una instancia espacial archivada."}\n'
        )
    return ""


def build(analysis, output):
    analysis, output = Path(analysis).resolve(), Path(output).resolve()
    output.mkdir(parents=True, exist_ok=False)
    (output / "data").mkdir()
    (output / "figures").mkdir()
    for path in analysis.iterdir():
        if path.is_file() and path.suffix in (".json", ".csv", ".md"):
            shutil.copyfile(path, output / "data" / path.name)
    definition, state = (
        read_json(output / "data" / name)
        for name in ("program-definition.json", "program-state.json")
    )
    coverage = pd.read_csv(output / "data/coverage.csv")
    resources = pd.read_csv(output / "data/resources.csv")
    metrics = pd.read_csv(output / "data/metrics.csv")
    complete = int((coverage.status == "MAIN_COMPLETE").sum())
    pending = int(
        coverage.status.isin(
            ["PILOT_PENDING", "PILOT_RUNNING", "MAIN_READY", "MAIN_RUNNING", "PILOT_COMPLETE"]
        ).sum()
    )
    metadata = {
        "title": "Trinity: campañas principales",
        "subtitle": "Cobertura, escalabilidad y coste del programa TU-0.1",
        "classification": "INFORME DE INVESTIGACIÓN",
        "description": "Programa experimental por condiciones",
        "short_title": "Trinity · Programa TU-0.1",
        "entrypoint": "report.qmd",
        "toc": True,
        "number_sections": True,
        "people": [],
        "details": [
            {"label": "Corte UTC:", "value": utc_now()},
            {
                "label": "Principales completas:",
                "value": f"{complete} de {len(coverage)} condiciones previstas",
            },
            {
                "label": "Estado:",
                "value": "En curso"
                if pending
                else "Cierre del registro con limitaciones explícitas",
            },
            {"label": "Fuentes:", "value": "Snapshots por campaña; revisiones separadas"},
        ],
        "note": "Los estados pendientes no representan pruebas ejecutadas. La aprobación humana científica y editorial se registra aparte.",
    }
    prepare_resources(output, metadata, profile="autoral")
    paths, audit = fonts()
    write_json(output / "font-audit.json", audit, exclusive=True)
    for path in (HERE / "fonts").iterdir():
        shutil.copyfile(path, output / "assets" / path.name)
    write_css(output, output / "styles/composition.css")
    caption = ROOT / "publication/tu/v0.1.0/caption.typ"
    shutil.copyfile(caption, output / "templates/edition-caption.typ")
    with (output / "templates/composition-apply.typ").open("a", encoding="utf-8") as stream:
        stream.write('\n#include "templates/edition-caption.typ"\n')
    if sha256(output / "assets/logo.png") != sha256(
        ROOT / "references/Trinity_Negro_sobre_Blanco.png"
    ):
        raise ValueError("TVS logo changed")
    configuration = yaml.safe_load((output / "_quarto.yml").read_text(encoding="utf-8"))
    configuration["format"]["typst"].update({"toc": False, "fig-pos": "H"})
    configuration["format"]["html"].update({"lightbox": True, "code-copy": False})
    (output / "styles/edition.css").write_text(
        "a, code, .nav-link.active, .quarto-xref, #TOC, #TOC * { color: #050505 !important; }\n"
        "#TOC .active { border-color: #050505 !important; }\n"
        "#TOC { font-family: 'TeX Gyre Heros', Arial, sans-serif; }\n"
        ".quarto-float-caption-prefix { font-weight: 700; }\n",
        encoding="utf-8",
    )
    configuration["format"]["html"]["css"] = ["styles/composition.css", "styles/edition.css"]
    configuration["highlight-style"] = "monochrome"
    (output / "_quarto.yml").write_text(
        yaml.safe_dump(configuration, allow_unicode=True), encoding="utf-8"
    )
    lines = [
        "---",
        'title: "Trinity: campañas principales"',
        "lang: es",
        "---",
        "",
        "```{=typst}",
        "#counter(page).update(1)",
        "```",
        "",
        "# Resumen {.unnumbered}",
        "",
        "::: {.tvs-preliminary}",
        "",
        f"El registro contiene {len(coverage)} condiciones y {complete} principales completas en este corte. "
        f"Permanecen {pending} condiciones pendientes o en ejecución. Las restantes conservan su cierre parcial "
        "o su bloqueo verificable. Esta distinción impide presentar una escala prevista como evaluada. "
        "Las comparaciones siguen siendo exploratorias: treinta instancias no garantizan potencia confirmatoria.",
        "",
        f"El tiempo acumulado del coordinador registrado al corte es {state['elapsed_s'] / 3600:.3f} h. "
        "El presupuesto de 24 h y 16 GiB se aplica por campaña versionada. Las condiciones comparten "
        "controles e instancias dentro de cada comparación; las repeticiones temporales se agregan dentro de la instancia.",
        "",
        ":::",
        "",
        "# Convenciones de lectura {.unnumbered}",
        "",
        "::: {.tvs-preliminary}",
        "",
        "Una principal completa exige cobertura, validez, auditoría y replay. TIMEOUT, OOM y cancelaciones "
        "conservan sus estados. Los valores ausentes no se convierten en cero. La CPU del árbol de procesos "
        "es un acumulado observado y la RSS un pico observado por muestreo; no son máximos físicos certificados.",
        "",
        "Los IC usan 10000 remuestreos sobre instancias independientes. Holm conserva todos los contrastes "
        "primarios declarados por experimento, incluidos los que no tienen datos. Las sensibilidades son exploratorias. "
        "Las curvas no unen fuentes distintas. Un exponente empírico requiere tres escalas homogéneas; no representa Big O.",
        "",
        ":::",
        "",
        "```{=typst}",
        "#pagebreak()",
        "#outline(title: [Contenido], depth: 1)",
        "#pagebreak()",
        "```",
        "",
        "# Cobertura y coste acumulado",
        "",
        "La cobertura se publica antes que las comparaciones de calidad. La figura distingue estados del registro, "
        "no porcentajes de éxito de los problemas. Las ocho principales iniciales se ejecutan desde los snapshots "
        "de sus pilotos; las condiciones ampliadas requieren sus propios pilotos. Una referencia recalibrada "
        "de sensibilidad puede repetir una condición científica con una revisión nueva de fuentes, identificada por separado.",
        "",
    ]
    tab = pd.crosstab(coverage.experiment, coverage.status)
    fig, axis = plt.subplots(figsize=(6.1, 3.8))
    left = [0] * len(tab)
    for index, name in enumerate(tab.columns):
        axis.barh(
            tab.index,
            tab[name],
            left=left,
            color=str(0.1 + 0.75 * index / max(1, len(tab.columns) - 1)),
            edgecolor="black",
            linewidth=0.4,
            label=name,
            hatch=["", "//", "xx", "..", "++", "oo"][index % 6],
        )
        left = [a + b for a, b in zip(left, tab[name], strict=True)]
    axis.set_xlabel("Condiciones previstas (recuento)")
    axis.legend(loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=2, fontsize=8, frameon=False)
    fig.tight_layout(rect=(0, 0.12, 1, 1))
    fig.savefig(output / "figures/coverage.png")
    plt.close(fig)
    tab.to_csv(output / "data/coverage-figure.csv")
    lines += [
        "![Cobertura por experimento y estado al corte. Los segmentos pendientes no constituyen mediciones. "
        'Fuente: `data/coverage-figure.csv`.](figures/coverage.png){#fig-cobertura width=155mm fig-alt="Recuento de condiciones por experimento y estado."}',
        "",
    ]
    if len(resources):
        count = resources.groupby(["stage", "warmup", "status"]).size()
        count.to_csv(output / "data/attempt-counts.csv", header=["attempts"])
        lines += [
            f"Se conservan {len(resources)} intentos en los recursos agregados, incluidos calentamientos "
            "y pilotos de preparación. Los pilotos históricos se distinguen mediante la columna stage. "
            f"La suma observada de CPU de estos intentos, incluidos los pilotos históricos, es {resources.cpu_observed_s.sum(min_count=1):.3f} s; "
            f"el mayor pico observado de RSS entre intentos es {resources.rss_peak_observed_bytes.max() / 1024**3:.3f} GiB. "
            "Estos recuentos de intentos no representan unidades experimentales independientes. "
            "El CSV de recursos conserva también el coste disponible de los intentos fallidos.",
            "",
        ]
    geometry_text = geometry(output, definition, state)
    if geometry_text:
        lines += ["# Dominio espacial observado", "", geometry_text, ""]
    if len(metrics):
        table = metrics.merge(
            coverage.rename(columns={"id": "condition"}),
            on="condition",
            suffixes=("", "_condition"),
        )
        table["mean"] = pd.to_numeric(table["mean"], errors="coerce")
        table["size"] = pd.to_numeric(table["size"], errors="coerce")
        for exp in sorted(table.experiment.unique()):
            lines += [
                f"# Resultados de {exp}",
                "",
                "Las curvas describen medias entre instancias con sus repeticiones completas y válidas. "
                "La calidad se interpreta junto con factibilidad y cobertura en `data/controls.csv`. "
                "Los contrastes pareados y sus IC se conservan en `data/comparisons.json`; "
                "la figura muestra medias descriptivas, sin barras de error inferenciales.",
                "",
            ]
            for (family, phase, dtype), group in table[table.experiment == exp].groupby(
                ["family", "selection_phase", "numeric_type"]
            ):
                original = next(
                    r
                    for r in definition["rows"]
                    if r["config"]["experiment_id"] == exp
                    and r["config"]["training"]["selection_phase"] == phase
                )
                metric = original["design"]["primary_metrics"][0]
                group = group[group.kind == "base"]
                if group.empty:
                    continue
                name = plot_series(
                    output,
                    group,
                    family,
                    f"{exp} · {dtype}" + (" · B" if phase else ""),
                    "size",
                    "Tamaño del problema",
                    metric,
                )
                lines += [
                    f"![Calidad y coste completo en {exp}, familia {family}, {dtype}. "
                    "La leyenda identifica control y prefijo de hash de fuentes. No se unen revisiones distintas. "
                    f"Fuente: `data/metrics.csv` y `data/coverage.csv`.](figures/{name})"
                    '{width=155mm fig-alt="Dos paneles muestran la métrica primaria y el tiempo completo frente al tamaño."}',
                    "",
                ]
        lines += [
            "# Sensibilidades y fracciones realizadas",
            "",
            "Cada factor varía manteniendo sus parámetros de referencia. Las comparaciones entre niveles "
            "se estratifican; no se presupone identidad del grafo. `data/realized.csv` conserva denominadores "
            "y fracciones efectivas. En P04-B la actualización corresponde a enlaces dirigidos restantes, "
            "no al porcentaje de vértices. Las fracciones espaciales se reconstruyen con la regla determinista "
            "del operador y la instancia archivada; en P02 se leen los conjuntos realmente afectados del resultado.",
            "",
        ]
        memberships = [
            {"condition": r["id"], **m}
            for r in definition["rows"]
            for m in r.get("sensitivities", [])
        ]
        if memberships:
            sensitivity = table.merge(pd.DataFrame(memberships), on="condition")
            for (exp, family, factor), group in sensitivity.groupby(
                ["experiment", "family", "factor"]
            ):
                original = next(r for r in definition["rows"] if r["id"] == group.condition.iloc[0])
                name = plot_series(
                    output,
                    group,
                    family,
                    f"{exp} · {factor}",
                    "level",
                    factor,
                    original["design"]["primary_metrics"][0],
                )
                lines += [
                    f"![Sensibilidad exploratoria de {exp} a {factor}, familia {family}. "
                    "Las cifras son medias descriptivas por condición y control. "
                    f"Fuente: CSV métricos y definición congelada.](figures/{name})"
                    '{width=155mm fig-alt="Calidad y tiempo completo frente a un factor de sensibilidad."}',
                    "",
                ]
    fits = read_json(output / "data/scaling.json")
    lines += [
        "# Escalas y límites de interpretación",
        "",
        f"Se obtuvieron {sum(f['exponent'] is not None for f in fits)} ajustes con al menos tres escalas homogéneas. "
        "El archivo `data/scaling.json` conserva rango, residuos logarítmicos, incertidumbre y motivos de ausencia. "
        "No se calcula un exponente juntando familias, modelos, tipos numéricos o revisiones de fuentes.",
        "",
        "B2 mantiene su alcance de admisión instantánea pequeña. El óptimo dinámico global de T07 queda fuera "
        "del programa. Un MILP grande no admitido no se reemplaza por una heurística etiquetada como óptimo. "
        "Los resultados no demuestran ventaja cuántica ni superioridad universal de SID, CRC o la organización regional.",
        "",
        "# Registro de condiciones",
        "",
        "El anexo distingue las principales iniciales de las ampliaciones. Los detalles completos de parámetros, "
        "contrastes, capacidades no admitidas y semillas permanecen en `data/program-definition.json` y los bundles científicos.",
        "",
        '::: {.tvs-continued reference="tbl-registro" keep="false"}',
        "",
        "| ID | Experimento | Tamaño | Familia | Serie / factor | Estado |",
        "|---:|---|---:|---|---|---|",
    ]
    for index, row in enumerate(definition["rows"], 1):
        c, st = row["config"], state["rows"][row["id"]]
        series = "Inicial" if row["imported"] else "Base" if row["kind"] == "base" else "Sens."
        if row["kind"] == "sensitivity":
            aliases = {
                "processors": "P",
                "fan_in": "k",
                "duration_max": "d",
                "failure_fraction": "f",
                "change_fraction": "c",
            }
            labels = []
            for m in row.get("sensitivities", []):
                value = f"{100 * m['level']:g}%" if "fraction" in m["factor"] else str(m["level"])
                labels.append(f"{aliases[m['factor']]}={value}")
            series += " " + "; ".join(labels)
        series += " f64" if c["numeric_type"] == "float64" else ""
        name = c["experiment_id"] + ("-B" if c["training"]["selection_phase"] else "")
        lines.append(
            f"| {index} | {name} | {c['sizes'][0]} | {c['families'][0]} | {series} | {st['status']} |"
        )
    lines += [
        "",
        ": Registro completo al corte. ID indica la posición en la definición congelada. P: procesadores; k: fan-in; d: duración máxima; f: fracción de fallo; c: fracción de actualización. Fuente: definición y estado archivados. {#tbl-registro}",
        "",
        ":::",
        "",
        "## Motivos de cierre parcial o bloqueo",
        "",
    ]
    reasons = [
        (i, state["rows"][r["id"]].get("reason"))
        for i, r in enumerate(definition["rows"], 1)
        if state["rows"][r["id"]].get("reason")
    ]
    lines += (
        [f"Condición {i}: {reason}" + "\n" for i, reason in reasons]
        if reasons
        else [
            "No hay motivos de bloqueo registrados en este corte; esto no acredita ejecución de las condiciones pendientes."
        ]
    )
    lines += [
        "",
        "# Procedencia y reconstrucción",
        "",
        "Los CSV y JSON incluidos son una revisión derivada y congelada del registro. Los bundles científicos "
        "completos se conservan en los directorios de campaña identificados en el estado del programa. "
        "El paquete editorial no los sustituye. El inventario local permite verificar los archivos de esta edición. "
        "La aprobación humana científica y editorial permanece pendiente; la composición y las comprobaciones "
        "automáticas no la conceden.",
        "",
    ]
    (output / "report.qmd").write_text("\n".join(lines), encoding="utf-8")
    lint = lint_publication(output)
    write_json(output / "editorial-report.json", lint, exclusive=True)
    if not lint["passed"]:
        raise ValueError(lint)
    env = dict(os.environ, TYPST_FONT_PATHS=os.pathsep.join(sorted({str(p.parent) for p in paths})))
    for target, extension in (("html", "html"), ("typst", "pdf")):
        result = subprocess.run(
            [
                "quarto",
                "render",
                "report.qmd",
                "--to",
                target,
                "--output",
                f"Trinity_TU_Programa.{extension}",
            ],
            cwd=output,
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=600,
        )
        log = result.stdout + "\n" + result.stderr
        (output / f"render-{target}.log").write_text(log, encoding="utf-8")
        if result.returncode or render_warnings(log):
            raise RuntimeError(log[-10000:])
    html = output / "Trinity_TU_Programa.html"
    html.write_text(
        re.sub(
            r"(<figcaption\b[^>]*>\s*)((?:Figura|Tabla)\s+\d+:)",
            r"\1<strong>\2</strong>",
            html.read_text(encoding="utf-8"),
        ),
        encoding="utf-8",
    )
    write_json(output / "html-report.json", lint_html(html), exclusive=True)
    if not read_json(output / "html-report.json")["passed"]:
        raise ValueError("HTML editorial lint failed")
    files = {p.relative_to(output).as_posix(): sha256(p) for p in output.rglob("*") if p.is_file()}
    write_json(output / "edition-inventory.json", files, exclusive=True)
    with zipfile.ZipFile(output / "sources.zip", "x", zipfile.ZIP_DEFLATED) as archive:
        for name in files:
            if not name.endswith((".pdf", ".html", ".log")):
                archive.write(output / name, name)
        archive.write(HERE / "build.py", "builder/build.py")
        for font in (HERE / "fonts").iterdir():
            archive.write(font, "builder/fonts/" + font.name)
    write_json(
        output / "build_manifest.json",
        {
            "created_utc": utc_now(),
            "profile": "autoral",
            "editorial_revision": "TVS-1.1-editorial-r4",
            "resources": resource_record(output),
            "scientific_campaigns_launched": 0,
            "human_editorial_approval": "PENDIENTE",
            "human_scientific_approval": "PENDIENTE",
            "accepted": False,
            "agent_visual_review": "PENDIENTE",
            "documents": {
                ext: sha256(output / f"Trinity_TU_Programa.{ext}") for ext in ("pdf", "html")
            },
            "sources_zip_sha256": sha256(output / "sources.zip"),
            "source_scope": "Editorial data and resources; original scientific bundles are separately referenced",
        },
        exclusive=True,
    )
    return str(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--analysis", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    print(build(args.analysis, args.output))
