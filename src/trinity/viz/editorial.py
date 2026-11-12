"""Shared placement and narrative checks; independent of scientific backends."""

import hashlib
import json
import math
import re
import xml.etree.ElementTree as ET
from importlib.resources import files
from pathlib import Path
from string import Template

import yaml

RESOURCE_PACKAGE = "trinity.viz.resources"


def resource_root():
    return files(RESOURCE_PACKAGE).joinpath("editorial")


def rules(publication=None):
    """Read packaged defaults or an explicitly staged rules file; validate before use."""
    source = (
        Path(publication) / "editorial.json"
        if publication
        else resource_root().joinpath("editorial.json")
    )
    values = json.loads(source.read_text(encoding="utf-8"))
    defaults = json.loads(resource_root().joinpath("editorial.json").read_text(encoding="utf-8"))
    if set(values) != set(defaults):
        raise ValueError("Editorial rules have missing or unknown fields")
    for key, value in values.items():
        if isinstance(defaults[key], (float, int)):
            if (
                isinstance(value, bool)
                or not isinstance(value, (float, int))
                or not math.isfinite(value)
                or value <= 0
            ):
                raise ValueError(f"Invalid positive editorial measure: {key}")
        elif not isinstance(value, str) or not value.strip():
            raise ValueError(f"Invalid editorial text: {key}")
    for prefix in ("", "caption_", "table_", "bibliography_"):
        size = "body_pt" if not prefix else prefix + "pt"
        baseline = "baseline_pt" if not prefix else prefix + "baseline_pt"
        if values[baseline] < values[size]:
            raise ValueError(f"Editorial baseline smaller than font size: {baseline}")
    return values


def write_css(publication, destination):
    values = rules(publication)
    values["body_line_height"] = f"{values['baseline_pt'] / values['body_pt']:.8f}"
    for prefix in ("caption", "table", "bibliography"):
        values[prefix + "_line_height"] = values[prefix + "_baseline_pt"] / values[prefix + "_pt"]
    css = Template(
        resource_root().joinpath("styles/composition.css.in").read_text(encoding="utf-8")
    )
    result = css.substitute(values)
    assets = Path(publication) / "assets"
    for style, weight in (("Regular", 400), ("Bold", 700)):
        if (assets / f"CourierPrime-{style}.ttf").exists() and (assets / "OFL.txt").exists():
            result += (
                f"\n@font-face {{ font-family: 'Courier Prime'; font-weight: {weight}; "
                f"src: url('../assets/CourierPrime-{style}.ttf') format('truetype'); }}\n"
            )
    Path(destination).write_text(result, encoding="utf-8")


def prepare_resources(destination, metadata=None, *, profile="base"):
    """Stage package resources. No network access, font installation or repo assumptions."""
    destination = Path(destination)

    def copy_tree(source, target):
        target.mkdir(parents=True, exist_ok=True)
        for entry in source.iterdir():
            if entry.is_dir():
                copy_tree(entry, target / entry.name)
            elif not entry.name.endswith(".in"):
                (target / entry.name).write_bytes(entry.read_bytes())

    copy_tree(resource_root(), destination)
    write_css(destination, destination / "styles/composition.css")
    if metadata is not None:
        validate_metadata(metadata)
        (destination / "publication.json").write_text(
            json.dumps({**metadata, "profile": profile}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        configure_publication(destination, metadata, profile=profile)
    return resource_record(destination)


def resource_record(destination):
    destination = Path(destination)
    paths = [
        p
        for p in destination.rglob("*")
        if p.is_file()
        and (
            p.relative_to(destination).parts[0] in {"templates", "filters", "styles", "assets"}
            or p.name in {"editorial.json", "publication.json"}
        )
    ]
    return {
        "revision": rules()["revision"],
        "resources_sha256": {
            p.relative_to(destination).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(paths)
        },
    }


def configure_publication(destination, metadata, *, profile="base"):
    """Apply format settings from the same measures used by CSS and Typst."""
    config_path = Path(destination) / "_quarto.yml"
    config = yaml.safe_load(config_path.read_text(encoding="utf-8")) if config_path.exists() else {}
    values = rules(destination)
    config.update(
        {
            "project": {"type": "default"},
            "lang": "es",
            "execute": {"enabled": False},
            "filters": ["filters/composition.lua"],
            "number-sections": metadata.get("number_sections", False),
        }
    )
    config.setdefault("csl", "styles/numeric.csl")
    formats = config.setdefault("format", {})
    formats.setdefault("html", {}).update(
        {
            "embed-resources": True,
            "toc": metadata.get("toc", True),
            "toc-depth": 2,
            "css": "styles/composition.css",
            "theme": "default",
        }
    )
    top = values["margin_top_cm"] if profile == "autoral" else values["base_margin_top_cm"]
    formats.setdefault("typst", {}).update(
        {
            "papersize": "us-letter",
            "citeproc": True,
            "fontsize": f"{values['body_pt']}pt",
            "mainfont": values["body_font"] if profile == "autoral" else values["base_font"],
            "margin": {
                "top": f"{top}cm",
                "bottom": f"{values['margin_bottom_cm']}cm",
                "left": f"{values['margin_side_cm']}cm",
                "right": f"{values['margin_side_cm']}cm",
            },
            "include-in-header": "templates/composition-header.typ",
            "include-before-body": "templates/composition-apply.typ",
            "keep-typ": True,
        }
    )
    config_path.write_text(yaml.safe_dump(config, allow_unicode=True), encoding="utf-8")


def validate_metadata(data):
    if (
        not isinstance(data, dict)
        or not isinstance(data.get("title"), str)
        or not data["title"].strip()
    ):
        raise ValueError("Publication metadata requires a title")
    for key in ("subtitle", "classification", "description", "short_title", "note"):
        if key in data and not isinstance(data[key], str):
            raise ValueError(f"Publication {key} must be text")
    for key in ("toc", "number_sections", "long_title", "integrated"):
        if key in data and not isinstance(data[key], bool):
            raise ValueError(f"Publication {key} must be boolean")
    for person in data.get("people", []):
        if not isinstance(person, dict) or any(
            not isinstance(person.get(k), str) or not person[k].strip()
            for k in ("name", "contribution")
        ):
            raise ValueError("Every researcher needs an individual name and contribution")
    for item in data.get("details", []):
        if not isinstance(item, dict) or any(
            not isinstance(item.get(k), str) for k in ("label", "value")
        ):
            raise ValueError("Publication details require label and value text")


def diagram_placement(path, width_mm, height_mm=70, layout="auto", justification="", settings=None):
    """Fit both axes without distortion and report effective SVG label size."""
    svg = ET.parse(path).getroot()
    _, _, w, h = map(float, svg.attrib["viewBox"].split())
    settings = settings or rules()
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
