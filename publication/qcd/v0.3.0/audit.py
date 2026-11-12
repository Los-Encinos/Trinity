"""Check publication integrity and extracted content; this is not approval."""

import argparse
import json
import re
import subprocess
import zipfile
from pathlib import Path

from freeze_sources import check_archive, sha


def audit(build):
    manifest = json.loads((build / "build_manifest.json").read_text(encoding="utf-8"))
    for name, digest in manifest["outputs"].items():
        if sha(build / name) != digest:
            raise ValueError(f"Output changed: {name}")
    if sha(build / "sources.zip") != manifest["sources_zip_sha256"]:
        raise ValueError("Source archive changed")
    if "editorial" in manifest:
        editorial = manifest["editorial"]
        for name, expected in editorial["resources_sha256"].items():
            path = (build / name).resolve()
            if not path.is_relative_to(build.resolve()) or sha(path) != expected:
                raise ValueError(f"Editorial resource changed: {name}")
        report = build / editorial["report"]
        if sha(report) != editorial["report_sha256"]:
            raise ValueError("Editorial report changed")
        controls = json.loads(report.read_text(encoding="utf-8"))
        if (
            not manifest["editorial_checks_passed"]
            or not controls["passed"]
            or any(f["severity"] == "error" for f in controls["findings"])
        ):
            raise ValueError("Editorial checks failed")
    with zipfile.ZipFile(build / "sources.zip") as archive:
        check_archive(archive)
        if archive.testzip() is not None:
            raise ValueError("Invalid source archive")
        required = {"pyproject.toml", "README.md", "uv.lock", "src/trinity/__init__.py"}
        if not required.issubset(archive.namelist()):
            raise ValueError("Missing reconstruction inputs")
    pdf = build / "Trinity_QCD_Formalizacion_v0.3.0.pdf"
    extracted = subprocess.check_output(
        ["pdftotext", "-layout", str(pdf), "-"], encoding="utf-8", errors="strict"
    )
    for fragment in [r"\(", r"\mathrm", r"\frac", "??"]:
        if fragment in extracted:
            raise ValueError(f"Unrendered or unresolved content: {fragment}")
    for text in [
        "Anexo A.",
        "Anexo B.",
        "Anexo C.",
        "Anexo D.",
        "Anexo E.",
        "Anexo F.",
        "Anexo G.",
        "ND-19",
        "Bibliografía",
    ]:
        if text not in extracted:
            raise ValueError(f"Missing PDF content: {text}")
    font_output = subprocess.check_output(["pdffonts", str(pdf)], text=True)
    for family in ["Michelangelus", "CourierPrime", "TeXGyreHeros", "TeXGyreTermesMath"]:
        if family.lower() not in font_output.lower():
            raise ValueError(f"Missing PDF font: {family}")
    info = subprocess.check_output(["pdfinfo", str(pdf)], text=True, errors="replace")
    pages = int(re.search(r"Pages:\s+(\d+)", info).group(1))
    result = {
        "integrity_passed": True,
        "pages": pages,
        "math_checks": manifest["math_checks"],
        "math_passed": manifest["math_passed"],
        "unrendered_tex": False,
        "fonts_checked": True,
        "visual_inspection": "separate",
        "human_approval": "PENDIENTE",
    }
    (build / "technical_audit.json").write_text(
        json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("build", type=Path)
    print(json.dumps(audit(parser.parse_args().build), ensure_ascii=False))
