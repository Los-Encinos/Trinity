"""Hash-pinned scientific inputs and independently verifiable visual archives."""

import hashlib
import json
import zipfile

from .models import contained

PROTOCOLS = {
    "trinity-3q-entanglement-v0.1": "entanglement",
    "trinity-recursion-r1-v0.1": "recursion",
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path, data):
    path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8"
    )


def read_source(root, ref):
    path = contained(root, ref.manifest)
    if digest(path) != ref.sha256:
        raise ValueError(f"Manifest hash mismatch: {ref.manifest}")
    manifest = json.loads(path.read_text(encoding="utf-8"))
    if ref.protocol not in PROTOCOLS or manifest.get("protocol_id") != ref.protocol:
        raise ValueError("Unknown or mismatched scientific protocol")
    if not all(manifest.get(k) is True for k in ("accepted", "complete", "artifacts_complete")):
        raise ValueError("Scientific source is not accepted/complete")
    hashes = manifest.get("artifacts_sha256", {})
    if not {"report.json", "sources.zip"} <= hashes.keys():
        raise ValueError("Incomplete artifact hashes")
    for name, expected in hashes.items():
        if digest(contained(path.parent, name)) != expected:
            raise ValueError(f"Artifact hash mismatch: {name}")
    report = json.loads((path.parent / "report.json").read_text(encoding="utf-8"))
    if report.get("protocol_id") != ref.protocol or report.get("passed") is not True:
        raise ValueError("Report protocol/status mismatch")
    with zipfile.ZipFile(path.parent / "sources.zip") as archive:
        for name, expected in manifest["hashes_sha256"].items():
            if hashlib.sha256(archive.read(name)).hexdigest() != expected:
                raise ValueError(f"Archived scientific source mismatch: {name}")
    return report, manifest, path


def validate(build):
    data = json.loads((build / "build_manifest.json").read_text(encoding="utf-8"))
    errors = list(data.get("errors", []))
    required = {"sources.zip", "figure_manifest.csv", "atlas.qmd", "atlas.html", "atlas.pdf"}
    if not required <= data.get("artifacts_sha256", {}).keys():
        errors.append("Missing required artifact hashes")
    for name, expected in data.get("artifacts_sha256", {}).items():
        try:
            if digest(contained(build, name)) != expected:
                errors.append(f"Hash mismatch: {name}")
        except (OSError, ValueError) as error:
            errors.append(str(error))
    if not data.get("artifacts_complete") or not data.get("render_passed"):
        errors.append("Build is incomplete")
    editorial_warnings = []
    if "editorial" in data:
        try:
            editorial = data["editorial"]
            for name, expected in editorial["resources_sha256"].items():
                if digest(contained(build, name)) != expected:
                    errors.append(f"Editorial resource mismatch: {name}")
            report_path = contained(build, editorial["report"])
            if digest(report_path) != editorial["report_sha256"]:
                errors.append("Editorial report hash mismatch")
            report = json.loads(report_path.read_text(encoding="utf-8"))
            editorial_warnings = [
                f["message"] for f in report["findings"] if f["severity"] == "warning"
            ]
            if (
                not data.get("editorial_checks_passed")
                or not report["passed"]
                or any(f["severity"] == "error" for f in report["findings"])
            ):
                errors.append("Editorial checks did not pass")
        except (OSError, ValueError, KeyError, TypeError) as error:
            errors.append(f"Editorial validation: {error}")
    if data.get("editorial_reviewed"):
        review = data.get("editorial_review", {})
        for ext in ("pdf", "html"):
            if review.get(f"{ext}_sha256") != data.get("artifacts_sha256", {}).get(f"atlas.{ext}"):
                errors.append("Editorial review does not match artifact hashes")
        if editorial_warnings and review.get("acknowledged_warnings") != editorial_warnings:
            errors.append("Editorial warnings must be acknowledged in the review")
    if data.get("accepted") and "editorial" in data:
        if (
            not data.get("editorial_reviewed")
            or data.get("demo")
            or not data.get("scientific_source_valid")
        ):
            errors.append("Acceptance requires scientific validity and an explicit human review")
    try:
        with zipfile.ZipFile(build / "sources.zip") as archive:
            for name, expected in data["sources_sha256"].items():
                if hashlib.sha256(archive.read(name)).hexdigest() != expected:
                    errors.append(f"Archive hash mismatch: {name}")
    except (OSError, KeyError, zipfile.BadZipFile) as error:
        errors.append(str(error))
    return {
        "valid": not errors,
        "accepted": bool(data.get("accepted")) and not errors,
        "editorial_reviewed": data.get("editorial_reviewed", False),
        "errors": errors,
        "editorial_warnings": editorial_warnings,
    }


def record_review(build, review_path):
    """Import an explicit human review bound to the actual rendered edition."""
    result = validate(build)
    if not result["valid"]:
        raise ValueError("Technical validation must pass before editorial review")
    review = json.loads(review_path.read_text(encoding="utf-8"))
    required = {"reviewer", "reviewed_at", "notes", "pdf_sha256", "html_sha256", "approved"}
    if (
        not required <= set(review)
        or set(review) - required - {"acknowledged_warnings"}
        or review["approved"] is not True
    ):
        raise ValueError("Explicit approved review with all fields required")
    if not all(isinstance(review[k], str) and review[k].strip() for k in required - {"approved"}):
        raise ValueError("Reviewer, date and notes cannot be empty")
    from datetime import datetime

    if datetime.fromisoformat(review["reviewed_at"]).tzinfo is None:
        raise ValueError("Review timestamp must include timezone")
    for ext in ("pdf", "html"):
        if review[f"{ext}_sha256"] != digest(build / f"atlas.{ext}"):
            raise ValueError("Review does not match this rendered edition")
    if (
        result["editorial_warnings"]
        and review.get("acknowledged_warnings") != result["editorial_warnings"]
    ):
        raise ValueError("Review must acknowledge each editorial warning")
    data = json.loads((build / "build_manifest.json").read_text(encoding="utf-8"))
    data["editorial_reviewed"] = True
    data["editorial_review"] = review
    families = {f["family"] for f in data["figures"]}
    data["accepted"] = bool(
        data["scientific_source_valid"]
        and not data["demo"]
        and {"entanglement", "recursion", "section_2d", "diagram"} <= families
        and ("editorial" not in data or data.get("profile") == "autoral")
    )
    write_json(build / "build_manifest.json", data)
    result = validate(build)
    write_json(build / "validation.json", result)
    return result
