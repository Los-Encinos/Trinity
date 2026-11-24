"""Verify a frozen TU results edition without launching scientific work."""

import argparse
import hashlib
import json
import re
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter
from datetime import UTC, datetime
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

import numpy as np
import pandas as pd


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


class HtmlLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.urls, self.images = [], [], []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.append(attrs["id"])
        for name in ("href", "src"):
            if name in attrs:
                self.urls.append(attrs[name])
        if tag == "img":
            self.images.append(attrs)


def verify(edition, pdfxml):
    checks = {}
    manifest = read(edition / "build_manifest.json")
    profiles = read(edition / "data/profiles.json")
    scope = read(edition / "frozen/report-scope.json")
    state = read(edition / "frozen/registry.json")
    checks["scope"] = (
        state["status"] == "CLOSED_BY_SCOPE"
        and len(profiles) == 11
        and {p["condition"] for p in profiles} == set(scope["primary_ids"])
        and sha(edition / "frozen/program.json") == scope["definition_sha256"]
    )
    checks["all_primary_attempts_valid"] = all(
        p["attempts"] == p["valid"] and p["instances"] == 30 and p["repetitions"] == 3
        for p in profiles
    )
    audits = read(edition / "data/audits.json")
    checks["native_audits"] = len(audits) == 11 and all(
        a["pass"] and a["technical_complete"] for a in audits
    )
    checks["replays"] = (
        all(
            read(edition / "frozen" / p["condition"] / "replay/replay.json")["pass"]
            for p in profiles
        )
        and read(edition / "frozen/supplementary/replay/replay.json")["pass"]
    )
    checks["frozen_input_hashes"] = all(
        sha(edition / v["archived_as"]) == v["sha256"]
        for v in read(edition / "input-inventory.json").values()
    )
    checks["document_hashes"] = all(
        sha(edition / f"Trinity_TU_Resultados_Al_Corte_v1.{ext}") == value
        for ext, value in manifest["documents"].items()
    )
    units, summary = (
        pd.read_csv(edition / "data" / name) for name in ("instance-means.csv", "summary.csv")
    )
    compared, differences = 0, []
    for _, row in summary.iterrows():
        metric = row["metric"]
        if metric not in units.columns or pd.isna(row["mean"]):
            continue
        values = units[(units.condition == row["condition"]) & (units.control == row["control"])]
        mean = values[metric].mean()
        compared += 1
        if not np.isclose(mean, row["mean"], rtol=1e-10, atol=1e-10):
            differences.append([row["condition"], row["control"], metric])
    checks["independent_native_means"] = compared > 0 and not differences
    html = HtmlLinks()
    html.feed((edition / "Trinity_TU_Resultados_Al_Corte_v1.html").read_text(encoding="utf-8"))
    broken, external = [], []
    for value in html.urls:
        if value.startswith("data:"):
            continue
        url = urlsplit(value)
        if url.scheme:
            external.append(value)
        elif url.path and not (edition / unquote(url.path)).exists():
            broken.append(value)
        elif not url.path and url.fragment and unquote(url.fragment) not in html.ids:
            broken.append(value)
    checks["html_resources_and_links"] = not broken and not external
    checks["html_unique_ids"] = len(html.ids) == len(set(html.ids))
    checks["html_image_descriptions"] = len(html.images) == 16 and all(
        img.get("alt") for img in html.images
    )
    sources = "\n".join(
        p.read_text(encoding="utf-8")
        for p in [edition / "report.qmd", *(edition / "tables").glob("*.qmd")]
    )
    checks["text_encoding_and_missing_values"] = not re.search(r"\ufffd|Ã|\b(?:NaN|nan)\b", sources)
    checks["editorial_lints"] = all(
        read(edition / name)["passed"] for name in ("editorial-report.json", "html-report.json")
    )
    with zipfile.ZipFile(edition / "sources.zip") as archive:
        checks["archive_integrity"] = archive.testzip() is None
        checks["archived_publisher_sources"] = all(
            hashlib.sha256(
                archive.read("publication/tu/results_20261114_v001/" + Path(name).name)
            ).hexdigest()
            == checksum
            for name, checksum in manifest["publisher_source_hashes"].items()
        )
        checks["archived_closure_source"] = (
            hashlib.sha256(archive.read("experiments/tu/close_scope.py")).hexdigest()
            == read(edition / "frozen/handoff.json")["source_sha256"]
        )
    checks["archive_hash"] = sha(edition / "sources.zip") == manifest["sources_zip_sha256"]
    pages, fonts, overflows = [], set(), []
    if pdfxml:
        pages = ET.parse(pdfxml).getroot().findall("page")
        for page in pages:
            fonts.update(f.attrib["family"] for f in page.findall("fontspec"))
            width, height = float(page.attrib["width"]), float(page.attrib["height"])
            for text in page.findall("text"):
                x, y, w, h = (float(text.attrib[k]) for k in ("left", "top", "width", "height"))
                if min(x, y) < 0 or x + w > width + 1 or y + h > height + 1:
                    overflows.append(page.attrib["number"])
        checks["pdf_text_inside_pages"] = not overflows
        checks["pdf_original_font_families"] = all(
            any(name in f for name in ("Michelangelus", "CourierPrime", "TeXGyre")) for f in fonts
        )
    coverage = pd.read_csv(edition / "data/scope-coverage.csv")
    return {
        "recorded_utc": datetime.now(UTC).isoformat(),
        "passed": all(checks.values()),
        "checks": checks,
        "independent_means_compared": compared,
        "mean_mismatches": differences,
        "scope_counts": dict(Counter(coverage.role)),
        "attempts": sum(p["attempts"] for p in profiles),
        "warmups": sum(p["warmups"] for p in profiles),
        "pdf_pages": len(pages),
        "pdf_fonts": sorted(fonts),
        "pdf_overflow_pages": overflows,
        "html_broken_links": broken,
        "html_external_resources": external,
        "html_browser_review": "BLOCKED_BY_LOCAL_URL_POLICY; static validation only",
        "scientific_campaigns_launched": 0,
        "pdf_sha256": sha(edition / "Trinity_TU_Resultados_Al_Corte_v1.pdf"),
        "html_sha256": sha(edition / "Trinity_TU_Resultados_Al_Corte_v1.html"),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--edition", type=Path, required=True)
    parser.add_argument("--pdfxml", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = verify(args.edition, args.pdfxml)
    with args.output.open("x", encoding="utf-8") as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2, allow_nan=False)
    print(json.dumps({"passed": result["passed"], "checks": result["checks"]}))
    raise SystemExit(0 if result["passed"] else 1)
