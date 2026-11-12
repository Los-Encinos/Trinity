"""Build an immutable QCD publication with TVS resources, without changing engines."""

import argparse
import csv
import importlib.metadata
import json
import os
import platform
import re
import shutil
import subprocess
import urllib.request
import zipfile
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd
from freeze_sources import HERE, ROOT, check, sha
from verify import run

from trinity.viz.editorial import (
    diagram_placement,
    prepare_resources,
    resource_record,
    rules,
    write_css,
)
from trinity.viz.fonts import font_audit
from trinity.viz.lint import lint_html, lint_publication, render_warnings


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def fonts():
    cache = ROOT / "tmp/qcd030-fonts"
    cache.mkdir(parents=True, exist_ok=True)
    source = "https://raw.githubusercontent.com/google/fonts/main/ofl/courierprime/"
    expected = {
        "CourierPrime-Regular.ttf": (
            "72f793376f8e2841656bf21d77a5de010f2929bd6956a22ee848ad0c7eb978af"
        ),
        "CourierPrime-Bold.ttf": "ff1f38786c849d1c41fa8e447960abdb2bd75fdfb0cfcdeb524fad65a5af3638",
        "OFL.txt": "9a755af092b494944c99f471be6fddd19b006a448fefdc4717e4ee0aa09a97b0",
    }
    for name, expected_sha in expected.items():
        path = cache / name
        if not path.exists():
            with urllib.request.urlopen(source + name, timeout=60) as response:
                path.write_bytes(response.read())
        if sha(path) != expected_sha:
            raise ValueError(f"Font download changed: {name}")
    user_fonts = Path(os.environ["LOCALAPPDATA"]) / "Microsoft/Windows/Fonts"
    directories = [cache, user_fonts]
    tex_files = ["texgyreheros-regular.otf", "texgyreheros-bold.otf", "texgyretermes-math.otf"]
    for filename in tex_files:
        match = subprocess.check_output(["kpsewhich", filename], text=True).strip()
        if not match:
            raise RuntimeError(f"Required original font unavailable: {filename}")
        directories.append(Path(match).parent)
    required = [
        user_fonts / ("Michelangelus-" + style + ".ttf")
        for style in ["Regular", "Bold", "Italic", "BoldItalic"]
    ]
    required += [cache / "CourierPrime-Regular.ttf", cache / "CourierPrime-Bold.ttf"]
    required += [
        directory / filename
        for directory, filename in zip(directories[-3:], tex_files, strict=True)
    ]
    if not all(path.is_file() for path in required):
        raise RuntimeError("Missing original authorial font")
    audit = font_audit(required)
    if not audit["profiles"]["autoral"]["ready"]:
        raise RuntimeError(
            f"Missing original authorial styles: {audit['profiles']['autoral']['missing']}"
        )
    return directories, [
        {"name": p.name, "sha256": sha(p), "redistributed": p.parent == cache} for p in required
    ]


def diagrams(destination):
    executable = os.environ.get("TRINITY_DOT") or shutil.which("dot")
    if not executable:
        executable = str(
            Path(os.environ.get("ProgramFiles", "C:/Program Files")) / "Graphviz/bin/dot.exe"
        )
    common = (
        'graph [rankdir=TB,bgcolor="white",fontname="DejaVu Serif",nodesep=0.3,ranksep=0.35];'
        'node [shape=box,fontname="DejaVu Serif",fontsize=12,color="black",margin="0.15,0.10"];'
        'edge [color="black",fontname="DejaVu Serif",fontsize=12];'
    )
    graphs = {
        "architecture": (
            '\ng[label="Geometría\\ny mundos",group=L];'
            ' h[label="H: cooperación\\nautorizada",group=R];'
            '\nr[label="Referencias\\ntipadas",group=L];'
            ' p[label="Relevancia y\\nparticipación",group=R];'
            '\nw[label="Ventana coherente\\nSELECT y\\nrecombinación",group=L];'
            '\no[label="Medir y\\nevaluar",group=R];'
            ' m[label="Memoria y\\nparámetros",group=R];'
            "\n{rank=same;"
            "g;"
            "h;"
            "}{rank=same;"
            "r;"
            "p;"
            "}{rank=same;"
            "w;"
            "o;"
            "}\ng->r->w[style=invis,weight=100];"
            " h->p->o[style=invis,weight=100];"
            "\ng->h;"
            "h->r[constraint=false];"
            "r->p;"
            "p->w[constraint=false];"
            "w->o;"
            "o->m;"
            '\nm->p[constraint=false,style=dashed,label="episodio\\nsiguiente"];'
        ),
        "clocks": (
            '\nz[label="Z(l): contexto\\ny parámetros",group=L];'
            '\np[label="Plan\\ncongelado",group=M];'
            '\nc[label="t: preparar,\\nevolucionar\\ny medir",group=R];'
            '\ne[label="Resultado y\\nevaluación",group=R];'
            '\nu[label="l+1: memoria\\ny parámetros",group=L];'
            "\n{rank=same;"
            "z;"
            "p;"
            "c;"
            "}{rank=same;"
            "u;"
            "e;"
            "}\nz->p->c;"
            "c->e;"
            "e->u;"
            "\nz->u[style=invis,weight=100];"
            '\nu->z[constraint=false,style=dashed,label="siguiente\\nepisodio"];'
        ),
        "tiers": (
            '\nsubgraph cluster0 {label="w0 · Tier 1";'
            'A[label="A: anfitrión\\nde wA"];'
            'B[label="B"];'
            '\nH[label="H: hija\\nregional"];'
            "{rank=same;"
            "A;"
            "B;"
            "H;"
            "} A->H[dir=both];"
            "B->H[dir=both];"
            '}\nsubgraph cluster1 {label="wA · Tier 2";'
            'a[label="a: Z"];'
            'b[label="b: X"];'
            "{rank=same;"
            "a;"
            "b;"
            "}a->b;"
            '}\nA->a[label="frontera\\nautorizada",dir=both];'
        ),
    }
    for name, content in graphs.items():
        if name == "clocks":
            content = (
                'z[label="Z(l): contexto\\ny parámetros",pos="0,100!"];'
                'p[label="Plan\\ncongelado",pos="130,100!"];'
                'c[label="t: preparar,\\nevolucionar\\ny medir",pos="260,100!"];'
                'e[label="Resultado y\\nevaluación",pos="260,0!"];'
                'u[label="l+1: memoria\\ny parámetros\\nepisodio siguiente",pos="0,0!"];'
                "z->p->c;c->e->u;u->z[style=dashed];"
            )
        dot = destination / f"{name}.dot"
        dot.write_text("digraph QCD {" + common + content + "}", encoding="utf-8")
        for extension in ["svg", "pdf", "png"]:
            command = [
                executable,
                f"-T{extension}",
                str(dot),
                "-o",
                str(destination / f"{name}.{extension}"),
            ]
            if name == "clocks":
                command[1:1] = ["-Kneato", "-n2"]
            if extension == "png":
                command += ["-Gdpi=300"]
            subprocess.run(command, check=True, capture_output=True)
    return subprocess.check_output([executable, "-V"], stderr=subprocess.STDOUT, text=True).strip()


def charts(destination):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.style.use(ROOT / "src/trinity/viz/resources/trinity.mplstyle")
    plt.rcParams.update(
        {
            "font.size": 10,
            "axes.labelsize": 10,
            "xtick.labelsize": 9,
            "ytick.labelsize": 9,
            "legend.fontsize": 9,
            "axes.titlesize": 11,
        }
    )
    phase = np.linspace(0, 2 * np.pi, 401)
    data = pd.DataFrame(
        {
            "phase_rad": phase,
            "eta_1": (1 + np.cos(phase)) / 2,
            "eta_0": phase * 0 + 0.5,
            "eta_i_half": (1 - 0.5 * np.sin(phase)) / 2,
        }
    )
    data.to_csv(destination / "interference.csv", index=False, float_format="%.17g")
    fig, ax = plt.subplots(figsize=(5.5, 3.2))
    for column, label, style in [
        ("eta_1", "η = 1", "-"),
        ("eta_0", "η = 0", "--"),
        ("eta_i_half", "η = i/2", ":"),
    ]:
        ax.plot(phase, data[column], style, color="black", label=label)
    ax.set(xlabel="Fase relativa φ (rad)", ylabel="Probabilidad P(0)", ylim=(-0.03, 1.03))
    ax.set_xticks([0, np.pi / 2, np.pi, 3 * np.pi / 2, 2 * np.pi], ["0", "π/2", "π", "3π/2", "2π"])
    ax.legend(loc="lower left")
    fig.tight_layout()
    for extension in ["svg", "pdf", "png"]:
        fig.savefig(destination / f"interference.{extension}", dpi=300)
    plt.close(fig)
    beta = np.linspace(np.pi / 12, 5 * np.pi / 12, 241)
    df = pd.DataFrame(
        {
            "beta_rad": beta,
            "pi0": np.cos(beta) ** 2 / 2,
            "pi1": np.sin(beta) ** 2 / 2,
            "pi2": beta * 0 + 0.5,
            "three": beta * 0 + 2 / 3,
            "pair_bound": (1 + np.maximum(np.cos(beta), np.sin(beta))) / 3,
            "fixed_population": beta * 0 + 1 / 3 + 1 / np.pi,
        }
    )
    df.to_csv(destination / "optimum.csv", index=False, float_format="%.17g")
    fig, axes = plt.subplots(1, 2, figsize=(6.1, 3.0))
    for col, label, style in [("pi0", "π₀*", "-"), ("pi1", "π₁*", "--"), ("pi2", "π₂*", ":")]:
        axes[0].plot(beta, df[col], style, color="black", label=label)
    for col, label, style in [
        ("three", "Tres", "-"),
        ("pair_bound", "Hasta dos", "--"),
        ("fixed_population", "Fija poblacional", ":"),
    ]:
        axes[1].plot(beta, df[col], style, color="black", label=label)
    for ax in axes:
        ax.set(xlabel="β (rad)")
        ax.legend(loc="lower left", fontsize=8)
    axes[0].set(ylabel="Peso óptimo")
    axes[1].set(ylabel="Probabilidad de salida cero", ylim=(0.48, 0.70))
    fig.tight_layout()
    for extension in ["svg", "pdf", "png"]:
        fig.savefig(destination / f"optimum.{extension}", dpi=300)
    plt.close(fig)


def geometry(destination, instance):
    import pyvista as pv

    plotter = pv.Plotter(off_screen=True, window_size=(1800, 1250))
    plotter.set_background("white")
    chosen = instance["geometry"][1:4]
    for module in chosen:
        sphere = pv.Sphere(
            radius=module["radius"], center=module["center"], theta_resolution=80, phi_resolution=80
        )
        is_child = bool(module["parents"])
        plotter.add_mesh(
            sphere,
            color="black",
            opacity=1 if is_child else 0.12,
            smooth_shading=False,
            lighting=False,
        )
        equator = pv.Circle(radius=module["radius"], resolution=200)
        equator.translate(module["center"], inplace=True)
        plotter.add_mesh(equator.extract_all_edges(), color="black", line_width=2)
    for label, position in [("A", (-0.5, 0, 1.1)), ("B", (1.5, 0, 1.1)), ("H", (0.5, 0, 0.45))]:
        plotter.add_point_labels(
            np.array([position]),
            [label],
            font_size=40,
            text_color="black",
            shape=None,
            show_points=False,
            always_visible=True,
        )
    camera = [(3.5, -5, 2.5), (0.5, 0, 0), (0, 0, 1)]
    plotter.camera_position = camera
    plotter.enable_parallel_projection()
    plotter.camera.parallel_scale = 1.45
    plotter.screenshot(destination / "geometry.png", transparent_background=False)
    plotter.close()
    write_json(
        destination / "geometry.json",
        {
            "source": "examples.json",
            "unit": "L",
            "camera": camera,
            "parallel_scale": 1.45,
            "window": [1800, 1250],
            "nature": "proposed analytic geometry, not hardware",
        },
    )


def tables(destination, inventory):
    decisions = json.loads((HERE / "decisions.json").read_text(encoding="utf-8"))
    claims = json.loads((HERE / "claims.json").read_text(encoding="utf-8"))
    # Pandas supplies the archival tables; Markdown is kept simple for both renderers.
    pd.DataFrame(claims).to_csv(destination / "claims.csv", index=False, quoting=csv.QUOTE_ALL)
    pd.DataFrame(decisions).to_csv(
        destination / "decisions.csv", index=False, quoting=csv.QUOTE_ALL
    )
    lines = [
        '::: {.tvs-continued reference="tbl-nd"}',
        "",
        "| ND | Resolución documental propuesta | Validación pendiente |",
        "|-------|-------------------------|-------------------------|",
    ]
    for d in decisions:
        lines.append(f"| {d['id']} | {d['title']}. {d['decision']} | {d['open']} |")
    lines += [
        "",
        ": Agenda consolidada. Estado: PROPUESTA; evidencia empírica PENDIENTE. "
        "Fuente: decisions.json. {#tbl-nd}",
        "",
        ":::",
    ]
    (destination / "nd-table.qmd").write_text("\n".join(lines), encoding="utf-8")
    definitions = json.loads((HERE / "definitions.json").read_text(encoding="utf-8"))
    lines = [
        '::: {.tvs-continued reference="tbl-formales" keep="true"}',
        "",
        "| ID formal | Fuente y sección | Decisión / afirmación |",
        "|---|---|---|",
    ]
    for item in definitions:
        lines.append(f"| {item['id']} | {item['sources']} | {item['decision']} / {item['claim']} |")
    lines += [
        "",
        ": Procedencia de cada definición y proposición identificada. "
        "Fuente: definitions.json. {#tbl-formales}",
        "",
        ":::",
    ]
    (destination / "formal-table.qmd").write_text("\n".join(lines), encoding="utf-8")
    lines = [
        '::: {.tvs-continued reference="tbl-fuentes"}',
        "",
        "| Clave | Archivo de fuente congelado |",
        "|--------|--------------------------------|",
    ]
    for item in inventory["sources"]:
        # Paths are broken at separators for page layout; the JSON preserves exact bytes.
        display = Path(item["path"]).name.replace("_", "_\u200b")
        lines.append(f"| {item['id']} | {display} |")
    lines += [
        "",
        ": Corpus de procedencia; hashes completos en source_inventory.json. {#tbl-fuentes}",
        "",
        ":::",
    ]
    (destination / "source-table.qmd").write_text("\n".join(lines), encoding="utf-8")


def _build(output):
    inventory = check()
    input_hashes = {p.name: sha(p) for p in HERE.iterdir() if p.is_file()}
    output = output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    stage = output / "publication"
    stage.mkdir()
    for file in HERE.iterdir():
        if file.is_file():
            shutil.copy2(file, stage / file.name)
    shutil.copytree(HERE / "editorial-history", stage / "editorial-history")
    metadata = json.loads((HERE / "publication.json").read_text(encoding="utf-8"))
    metadata["people"] = json.loads((HERE / "researchers.json").read_text(encoding="utf-8"))[
        "people"
    ]
    editorial = prepare_resources(stage, metadata, profile="autoral")
    editorial["resources_sha256"] = {
        "publication/" + name: value for name, value in editorial["resources_sha256"].items()
    }
    shutil.copy2(stage / "styles/tvs.scss", stage / "tvs-base.scss")
    shutil.copy2(stage / "styles/composition.css", stage / "composition.css")
    master = stage / "formalizacion.qmd"
    content = master.read_text(encoding="utf-8")
    # Replace only the historical, duplicated cover in the staged edition.
    content = content.replace("#cover()\n", "").replace("#show: tvs-compose\n", "")
    content = re.sub(
        r"```\{=html\}\s*<header class=\"cover\">.*?</header>\s*```",
        "",
        content,
        count=1,
        flags=re.S,
    )
    content = re.sub(
        r'#set page\(numbering: "([i1])", footer:.*?\n',
        lambda m: (
            '#set page(numbering: "' + m[1] + '", footer: tvs-folio(pattern: "' + m[1] + '"))\n'
        ),
        content,
    )
    master.write_text(content, encoding="utf-8")
    figures, generated, evidence = [stage / name for name in ["figures", "generated", "evidence"]]
    for directory in [figures, generated, evidence]:
        directory.mkdir()
    report = run(evidence)
    shutil.copy2(evidence / "reference_vectors.json", generated / "reference_vectors.json")
    tables(generated, inventory)
    dot_version = diagrams(figures)
    layout = {}
    for name in ["architecture", "clocks", "tiers"]:
        layout[name] = diagram_placement(
            figures / f"{name}.svg",
            140,
            55 if name == "clocks" else 75 if name == "architecture" else 70,
            "simple" if name == "clocks" else "complex" if name == "architecture" else "auto",
            "Siete componentes y cuatro etapas; altura 75 mm para rótulos legibles."
            if name == "architecture"
            else "",
            settings=rules(stage),
        )
    write_json(figures / "placement.json", layout)
    if any(value["editorial_warnings"] for value in layout.values()):
        raise ValueError("Recompose diagrams: effective labels below editorial target")
    chapters = {
        "architecture": stage / "formalizacion.qmd",
        "clocks": stage / "sections-07-13.qmd",
        "tiers": stage / "sections-07-13.qmd",
    }
    for name, path in chapters.items():
        content = path.read_text(encoding="utf-8")
        pattern = r"(figures/" + name + r"\.svg\)\{[^\n]*?width=)[0-9]+%"
        content = re.sub(
            pattern,
            lambda m, name=name: m[1] + str(round(layout[name]["width_mm"], 2)) + "mm",
            content,
        )
        path.write_text(content, encoding="utf-8")
    charts(figures)
    instance = json.loads((HERE / "examples.json").read_text(encoding="utf-8"))
    geometry(figures, instance)
    editorial_report = lint_publication(stage)
    write_json(stage / "editorial-report.json", editorial_report)
    editorial.update(
        {
            "report": "publication/editorial-report.json",
            "report_sha256": sha(stage / "editorial-report.json"),
        }
    )
    if not editorial_report["passed"]:
        raise ValueError("Editorial AST checks failed; see publication/editorial-report.json")
    font_paths, font_manifest = fonts()
    for name in ["CourierPrime-Regular.ttf", "CourierPrime-Bold.ttf", "OFL.txt"]:
        shutil.copy2(font_paths[0] / name, stage / "assets" / name)
    write_css(stage, stage / "styles/composition.css")
    editorial["resources_sha256"] = {
        "publication/" + name: value
        for name, value in resource_record(stage)["resources_sha256"].items()
    }
    environment = dict(os.environ)
    environment["TYPST_FONT_PATHS"] = os.pathsep.join(map(str, font_paths))
    logs = {}
    for format_name, extension in [("html", "html"), ("typst", "pdf")]:
        command = [
            "quarto",
            "render",
            "formalizacion.qmd",
            "--to",
            format_name,
            "--output",
            f"Trinity_QCD_Formalizacion_v0.3.0.{extension}",
        ]
        result = subprocess.run(
            command,
            cwd=stage,
            env=environment,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        logs[format_name] = result.stdout + "\n" + result.stderr
        (output / f"render-{format_name}.log").write_text(logs[format_name], encoding="utf-8")
        if result.returncode or render_warnings(logs[format_name]):
            raise RuntimeError(f"Quarto {format_name} failed: {logs[format_name][-7000:]}")
        if "Could not convert TeX math" in logs[format_name]:
            raise RuntimeError("TeX fallback is not an acceptable publication")
        shutil.copy2(stage / f"Trinity_QCD_Formalizacion_v0.3.0.{extension}", output)
    editorial_report["html"] = lint_html(stage / "Trinity_QCD_Formalizacion_v0.3.0.html")
    editorial_report["passed"] = editorial_report["passed"] and editorial_report["html"]["passed"]
    write_json(stage / "editorial-report.json", editorial_report)
    editorial["report_sha256"] = sha(stage / "editorial-report.json")
    if not editorial_report["passed"]:
        raise ValueError("Rendered HTML structural checks failed; see editorial report")
    check()
    if any(sha(HERE / name) != expected for name, expected in input_hashes.items()):
        raise ValueError("Edition input changed during build")
    manifest = {
        "schema_version": 1,
        "edition": "0.3.0-propuesta",
        "editorial_revision": rules()["revision"],
        "editorial": editorial,
        "editorial_checks_passed": editorial_report["passed"],
        "diagram_placement": layout,
        "built_at": datetime.now(UTC).isoformat(),
        "python": platform.python_version(),
        "platform": platform.platform(),
        "quarto": subprocess.check_output(["quarto", "--version"], text=True).strip(),
        "typst": subprocess.check_output(
            ["quarto", "typst", "--version"], text=True, stderr=subprocess.STDOUT
        ).strip(),
        "graphviz": dot_version,
        "packages": {
            name: importlib.metadata.version(name)
            for name in ["numpy", "scipy", "matplotlib", "pandas", "pyvista", "jsonschema"]
        },
        "fonts": font_manifest,
        "edition_sources": {p.name: sha(stage / p.name) for p in HERE.iterdir() if p.is_file()},
        "edition_inputs": input_hashes,
        "source_inventory_sha256": sha(HERE / "source_inventory.json"),
        "math_checks": report["count"],
        "math_passed": report["passed"],
        "empirical_training": False,
        "human_scientific_approval": "PENDIENTE",
        "human_editorial_approval": "PENDIENTE",
        "assisted_visual_review": "PENDIENTE",
        "outputs": {p.name: sha(p) for p in output.glob("Trinity_QCD*")},
    }
    write_json(output / "build_manifest.json", manifest)
    with zipfile.ZipFile(output / "sources.zip", "w", zipfile.ZIP_DEFLATED) as archive:
        for file in stage.rglob("*"):
            if (
                file.is_file()
                and "__pycache__" not in file.parts
                and file.suffix not in {".html", ".pdf"}
            ):
                archive.write(file, "publication/qcd/v0.3.0/" + file.relative_to(stage).as_posix())
        for item in inventory["sources"]:
            archive.write(ROOT / item["path"], item["path"])
        archive.write(ROOT / "pyproject.toml", "pyproject.toml")
        archive.write(ROOT / "README.md", "README.md")
        archive.write(ROOT / "src/trinity/__init__.py", "src/trinity/__init__.py")
        for file in (ROOT / "src/trinity").rglob("*"):
            if (
                file.is_file()
                and "__pycache__" not in file.parts
                and file != ROOT / "src/trinity/__init__.py"
            ):
                name = file.relative_to(ROOT).as_posix()
                if name not in archive.namelist():
                    archive.write(file, name)
        for name in ("uv.lock", ".python-version"):
            if name not in archive.namelist():
                archive.write(ROOT / name, name)
    manifest["sources_zip_sha256"] = sha(output / "sources.zip")
    write_json(output / "build_manifest.json", manifest)
    print(f"Built {output}; {report['count']} finite checks, no training; human approval pending")


def build(output):
    output = Path(output).resolve()
    protected = [ROOT / "src", ROOT / "publication", ROOT / "references", ROOT / "docs"]
    if output.exists():
        raise FileExistsError(f"Destination must be new: {output}")
    if any(output == p or output.is_relative_to(p) or p.is_relative_to(output) for p in protected):
        raise ValueError("Output overlaps source material")
    try:
        _build(output)
    except Exception as error:
        output.mkdir(parents=True, exist_ok=True)
        write_json(
            output / "build_manifest.json",
            {
                "schema_version": 1,
                "edition": "0.3.0-propuesta",
                "accepted": False,
                "render_passed": False,
                "editorial_checks_passed": False,
                "human_scientific_approval": "PENDIENTE",
                "human_editorial_approval": "PENDIENTE",
                "errors": [f"{type(error).__name__}: {error}"],
            },
        )
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    build(parser.parse_args().output)
