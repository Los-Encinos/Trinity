"""Build the complete editorial specimen in a new, isolated destination."""

import argparse
import json
import os
import re
import shutil
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

from trinity.viz.editorial import prepare_resources, rules
from trinity.viz.fonts import font_audit
from trinity.viz.lint import lint_html, lint_publication, render_warnings
from trinity.viz.manifest import write_json


def measure(output, profile):
    """Measure the full Quarto output, including the authorial logo when present."""
    if not shutil.which("pdftotext") or not shutil.which("pdftohtml"):
        return {"measured": False, "reason": "Poppler required"}
    subprocess.run(
        ["pdftotext", "-bbox", str(output / "sample.pdf"), str(output / "layout.xml")],
        check=True,
        capture_output=True,
    )
    root = ET.parse(output / "layout.xml").getroot()
    words = [n for n in root.iter() if n.tag.endswith("word")]
    rhythm = [float(n.attrib["yMin"]) for n in words if n.text == "Ritmo"]
    baseline = [rhythm[i + 1] - rhythm[i] for i in range(len(rhythm) - 1)]
    settings = rules(output)
    if len(rhythm) != 3 or any(abs(gap - settings["baseline_pt"]) > 0.05 for gap in baseline):
        raise ValueError(f"Rendered body baseline is incorrect: {baseline}")
    left = [float(n.attrib["xMin"]) for n in words if n.text == "Ritmo"]
    # The first paragraph after a heading is flush; subsequent paragraphs indent.
    expected_left = settings["margin_side_cm"] * 72 / 2.54
    if any(abs(x - expected_left) > 0.1 for x in left):
        raise ValueError(f"Rendered paragraph margin/indent is incorrect: {left}")
    indents = [float(n.attrib["xMin"]) for n in words if n.text == "Sangría"]
    if (
        len(indents) != 1
        or abs(indents[0] - expected_left - settings["indent_cm"] * 72 / 2.54) > 0.1
    ):
        raise ValueError(f"Rendered body indentation is incorrect: {indents}")
    result = {
        "measured": True,
        "baseline_pt": baseline,
        "paragraph_left_pt": left,
        "indented_paragraph_left_pt": indents,
    }
    gaps, entries = [], 0
    for page in (n for n in root.iter() if n.tag.endswith("page")):
        page_words = [n for n in page.iter() if n.tag.endswith("word")]
        labels = [
            n
            for n in page_words
            if re.fullmatch(r"\[\d+\]", n.text or "")
            and abs(float(n.attrib["xMin"]) - expected_left) < 1
        ]
        entries += len(labels)
        for first, following in zip(labels, labels[1:], strict=False):
            start, end = float(first.attrib["yMin"]), float(following.attrib["yMin"])
            last_line = max(
                float(n.attrib["yMin"])
                for n in page_words
                if start <= float(n.attrib["yMin"]) < end - 0.1
            )
            gaps.append(end - last_line)
    target = settings["bibliography_baseline_pt"] + settings["bibliography_gap_pt"]
    if entries != 12 or not gaps or any(abs(gap - target) > 0.1 for gap in gaps):
        raise ValueError(f"Rendered bibliography spacing is incorrect: {entries} entries, {gaps}")
    result["bibliography_entry_baseline_gap_pt"] = gaps
    if profile == "autoral":
        subprocess.run(
            [
                "pdftohtml",
                "-xml",
                "-zoom",
                "1",
                str(output / "sample.pdf"),
                str(output / "images.xml"),
            ],
            check=True,
            capture_output=True,
        )
        pages = ET.parse(output / "images.xml").getroot().findall("page")
        expected_width = settings["logo_cm"] * 72 / 2.54
        logos = [page.find("image") for page in pages]
        if any(
            logo is None or abs(float(logo.attrib["width"]) - expected_width) > 1 for logo in logos
        ):
            raise ValueError("Authorial logo is missing or incorrectly scaled")
        positions = {(logo.attrib["left"], logo.attrib["top"]) for logo in logos}
        if len(positions) != 1:
            raise ValueError("Logo placement changes between pages")
        result.update(
            {
                "logo_width_pt": expected_width,
                "logo_position": list(positions)[0],
                "pages": len(pages),
            }
        )
    return result


def build(output, profile="base"):
    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=False)
    metadata = {
        "title": "TVS: muestra integral de composición editorial y lectura científica",
        "subtitle": "Portada, continuidad, tablas y expresiones matemáticas",
        "classification": "MUESTRA EDITORIAL",
        "description": "Contenido de prueba sin evidencia científica",
        "short_title": "TVS · Muestra editorial",
        "long_title": True,
        "toc": True,
        "number_sections": False,
        "entrypoint": "sample.qmd",
        "people": [
            {
                "name": "Nombre de muestra",
                "contribution": "Texto ficticio para comprobar la composición de atribuciones.",
            }
        ],
        "details": [{"label": "Finalidad:", "value": "Verificación de composición"}],
        "note": "Esta muestra no representa una publicación científica ni una aprobación humana.",
    }
    resources = prepare_resources(output, metadata, profile=profile)
    audit = font_audit()
    if not audit["profiles"][profile]["ready"]:
        raise ValueError(f"Missing original fonts: {audit['profiles'][profile]['missing']}")
    environment = dict(os.environ)
    environment["TYPST_FONT_PATHS"] = os.pathsep.join(
        sorted({str(Path(font["path"]).parent) for font in audit["files"]})
    )
    shutil.copy2(
        Path(__file__).resolve().parents[1] / "editorial-sample.qmd", output / "sample.qmd"
    )
    lines = [
        '::: {.tvs-continued reference="tbl-larga"}',
        "",
        "| ID | Descripción de prueba | Valor |",
        "|---|---|---:|",
    ]
    lines += [
        f"| {i} | Texto de una fila que conserva su cabecera "
        f"y su relación con la tabla. | {i / 7:.3f} |"
        for i in range(1, 71)
    ]
    lines += ["", ": Tabla extensa de prueba, sin resultados científicos. {#tbl-larga}", "", ":::"]
    (output / "sample-long-table.qmd").write_text("\n".join(lines), encoding="utf-8")
    (output / "sample.bib").write_text(
        "\n".join(
            f"@book{{sample{i}, author={{Autor de muestra}}, "
            f"title={{Entrada bibliográfica de prueba {i}: composición y continuidad}}, "
            "year={2026}, note={"
            + "Texto bibliográfico de prueba para comprobar líneas, separación y continuidad. " * 8
            + "}}"
            for i in range(1, 13)
        ),
        encoding="utf-8",
    )
    report = lint_publication(output)
    write_json(output / "editorial-report.json", report)
    if not report["passed"]:
        raise ValueError(json.dumps(report, ensure_ascii=False))
    for target in ("html", "typst"):
        run = subprocess.run(
            ["quarto", "render", "sample.qmd", "--to", target],
            cwd=output,
            env=environment,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=180,
        )
        (output / f"render-{target}.log").write_text(run.stdout + run.stderr, encoding="utf-8")
        if run.returncode or render_warnings(run.stdout + run.stderr):
            raise RuntimeError(f"Sample render failed: {run.stderr}")
    write_json(
        output / "sample-manifest.json",
        {
            "editorial": resources,
            "editorial_checks_passed": True,
            "human_editorial_approval": "PENDIENTE",
        },
    )
    write_json(output / "layout-report.json", measure(output, profile))
    html = lint_html(output / "sample.html")
    write_json(output / "html-report.json", html)
    if not html["passed"]:
        raise ValueError(f"Rendered HTML has structural errors: {html}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--profile", choices=("base", "autoral"), default="base")
    args = parser.parse_args()
    build(args.output, args.profile)
