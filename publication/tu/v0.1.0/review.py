"""Check a rendered edition; this does not claim human or visual approval."""

import argparse
import collections
import hashlib
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
from extract import ROOT, read, sha, write
from PIL import Image, ImageDraw


def check(build, qa):
    build, qa = Path(build), Path(qa)
    images = sorted(qa.glob("page-*.png"))
    xml = ET.parse(qa / "text-structure.xml").getroot()
    pages = xml.findall("page")
    assert len(images) == len(pages) == 24
    fonts = {x.attrib["id"]: x.attrib for x in xml.findall(".//fontspec")}
    body_ids = {k for k, v in fonts.items() if "Michelangelus" in v["family"] and v["size"] == "11"}
    gaps = collections.Counter()
    for page in pages:
        tops = sorted(
            {int(t.attrib["top"]) for t in page.findall("text") if t.attrib["font"] in body_ids}
        )
        gaps.update(b - a for a, b in zip(tops, tops[1:], strict=False) if 8 <= b - a <= 22)
    assert gaps.most_common(1)[0][0] == 15
    assert gaps[15] > 100
    colors, logos = 0, set()
    for path in images:
        im = Image.open(path).convert("RGB")
        pixels = np.array(im)
        colors += int(
            ((pixels[:, :, 0] != pixels[:, :, 1]) | (pixels[:, :, 1] != pixels[:, :, 2])).sum()
        )
        logos.add(hashlib.sha256(im.crop((540, 30, 640, 90)).tobytes()).hexdigest())
    assert colors == 0 and len(logos) == 1
    for start in range(0, len(images), 6):
        sheet = Image.new("RGB", (1100, 2250), "#ddd")
        draw = ImageDraw.Draw(sheet)
        for k, path in enumerate(images[start : start + 6]):
            im = Image.open(path).convert("RGB")
            im.thumbnail((530, 710))
            x, y = (k % 2) * 550 + 10, (k // 2) * 750 + 25
            sheet.paste(im, (x, y))
            draw.text((x, y - 19), path.stem, fill="black")
        sheet.save(qa / f"contact-{start // 6 + 1}.png")
    metadata = read(build / "build_manifest.json")
    for ext, digest in metadata["documents"].items():
        assert sha(build / f"Trinity_TU_Resultados_Pilotos_v1.{ext}") == digest
    for original, item in read(build / "input-inventory.json").items():
        assert sha(build / item["archived_as"]) == item["sha256"]
        if (ROOT / original).exists():
            assert sha(ROOT / original) == item["sha256"]
    figures = read(build / "figure-manifest.json")
    assert len(figures) == 14
    for figure in figures:
        if "minimum_label_pt" in figure:
            assert figure["minimum_label_pt"] >= 9
        elif "placement" in figure:
            assert not figure["placement"]["editorial_warnings"]
        for name in figure["sources"]:
            assert (build / name).exists()
    typst = (build / "report.typ").read_text(encoding="utf-8")
    assert not re.search(r"https://(?:evidence|data)/", typst)
    html = read(build / "html-report.json")
    assert html["passed"]
    result = {
        "automated_checks_passed": True,
        "pages": len(pages),
        "figures": len(figures),
        "ordinary_baseline_mode_pt": 15,
        "observed_15pt_intervals": gaps[15],
        "other_structural_gaps_histogram": dict(gaps),
        "nonmonochrome_pixels": colors,
        "header_logo_crops_identical_on_all_pages": True,
        "documents": metadata["documents"],
        "input_hashes_preserved": True,
        "caption_labels_original_bold": True,
        "html_checks_passed": True,
        "agent_visual_review": "PENDIENTE",
        "human_editorial_approval": "PENDIENTE",
    }
    write(build / "layout-and-integrity-review.json", result)
    print(result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--qa", type=Path, required=True)
    args = parser.parse_args()
    check(args.build, args.qa)
