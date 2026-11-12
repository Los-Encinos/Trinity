"""Shared placement and narrative checks; independent of scientific backends."""

import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path


def rules(publication):
    return json.loads((Path(publication) / "editorial.json").read_text(encoding="utf-8"))


def diagram_placement(path, width_mm, height_mm=70, layout="auto", justification="", settings=None):
    """Fit both axes without distortion and report effective SVG label size."""
    svg = ET.parse(path).getroot()
    _, _, w, h = map(float, svg.attrib["viewBox"].split())
    settings = settings or rules(Path(__file__).resolve().parents[3] / "publication/tvs")
    cap_h = min(
        height_mm,
        settings["simple_diagram_height_mm"]
        if layout == "simple"
        else settings["diagram_height_mm"],
    )
    cap_w = min(width_mm, settings["diagram_width_mm"])
    if layout == "complex" and justification.strip():
        cap_h, cap_w = height_mm, width_mm
    width = min(cap_w, cap_h * w / h)
    labels = [
        float(node.attrib["font-size"])
        for node in svg.iter()
        if node.tag.endswith("text") and "font-size" in node.attrib
    ]
    effective = min(labels) * width * 72 / 25.4 / w if labels else None
    warnings = []
    if effective is not None and effective < settings["minimum_label_pt"]:
        warnings.append("Labels below 9 pt: recompose diagram before accepting")
    return {
        "width_mm": width,
        "height_mm": width * h / w,
        "minimum_label_pt": effective,
        "layout": layout,
        "justification": justification,
        "editorial_warnings": warnings,
    }


def narrative_arrows(text):
    """Flag narrative arrows, excluding fenced code, inline math and inline code."""
    findings = []
    fence = None
    display = False
    for line_number, line in enumerate(text.splitlines(), 1):
        match = re.match(r"^\s*(" + chr(96) + r"{3,}|~{3,})", line)
        if match:
            mark = match[1][0]
            fence = None if fence == mark else mark if fence is None else fence
            continue
        if fence:
            continue
        # A display can open and close on the same line. Retain surrounding prose.
        fragments = re.split(r"(?<!\\)\$\$", line)
        visible = []
        for index, fragment in enumerate(fragments):
            if index:
                display = not display
            if not display:
                visible.append(fragment)
        line = "".join(visible)
        prose = re.sub(
            r"\$[^$]*\$|\\\(.*?\\\)|" + chr(96) + r"[^" + chr(96) + r"]*" + chr(96), "", line
        )
        if re.search(r"<[-=]+>|[-=]+>|<[-=]+|[→←↔⇒⇐⇔⟶⟷]", prose):
            findings.append({"line": line_number, "text": line})
    return findings


def write_css(publication, destination):
    values = rules(publication)
    line_height = values["baseline_pt"] / values["body_pt"]
    outer, inner = values["outer_gap_pt"], values["caption_gap_pt"]
    Path(destination).write_text(
        f"body {{ font-size: {values['body_pt']}pt; line-height: {line_height:.8f}; }}\n"
        f".quarto-float {{ margin-block: {outer}pt; display: flow-root; }}\n"
        ".quarto-float figure { margin: 0; }\n"
        f".quarto-float figcaption {{ margin-block: {inner}pt 0; line-height: 1.26316; }}\n"
        f".quarto-float-tbl figcaption {{ margin-block: 0 {inner}pt; }}\n"
        ".quarto-float table { margin-block: 0; }\n"
        ".quarto-float table th, .quarto-float table td "
        "{ text-align: left; vertical-align: top; }\n"
        ".tvs-preliminary { margin-block: 0 12pt; text-align: justify; }\n"
        ".tvs-preliminary p { text-indent: 0; margin-block: 0 6pt; }\n"
        ".tvs-formal { margin-block: 12pt; text-indent: 0; }\n"
        ".tvs-formal p { margin-block: 0; }\n"
        ".tvs-references { font-size: 10.5pt; line-height: 1.28571429; text-align: left; }\n"
        ".tvs-references .csl-entry { margin-bottom: 3pt; break-inside: avoid; }\n"
        ".tvs-references .csl-entry:has(> .csl-left-margin) { display: grid; "
        "grid-template-columns: .5cm minmax(0, 1fr); margin-left: 0; text-indent: 0; }\n"
        ".tvs-references .csl-left-margin { min-width: 0; float: none; text-indent: 0; }\n"
        ".tvs-references .csl-right-inline { margin: 0; padding: 0; "
        "float: none; text-indent: 0; }\n"
        ".cover .tvs-title-group { margin-block: 48pt 30pt; }\n"
        ".cover .tvs-title-group h1 { margin: 0 0 12pt; line-height: 42pt; }\n"
        ".cover .tvs-title-group .subtitle { margin: 0; line-height: 19pt; }\n"
        ".tvs-researchers { margin-block: 0 24pt; font-family: 'Courier Prime', monospace; "
        "font-size: 11pt; line-height: 15pt; }\n"
        ".cover .tvs-researchers p { margin: 0 0 9pt; font-size: 11pt; }\n"
        ".tvs-person { margin-bottom: 9pt; break-inside: avoid; }\n",
        encoding="utf-8",
    )
