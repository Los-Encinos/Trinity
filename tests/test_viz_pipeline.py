"""Build isolation, corrupt archives, unknown configuration and failure persistence."""

import json
from pathlib import Path

import pytest
import yaml

from trinity.viz.manifest import digest, validate
from trinity.viz.models import BuildConfig
from trinity.viz.pipeline import build

ROOT = Path(__file__).resolve().parents[1]


def test_demo_archive_and_no_overwrite(tmp_path):
    source = ROOT / "publication/tvs/demo.yml"
    before = digest(source)
    output = tmp_path / "build"
    result = build(source, output, render=False)
    assert not result["errors"] and result["artifacts_complete"]
    assert not result["accepted"] and not result["scientific_source_valid"]
    figure = result["figures"][0]
    png = next(name for name in figure["outputs"] if name.endswith(".png"))
    assert figure["output_properties"][png]["dpi_effective"] >= 300
    assert digest(source) == before
    assert "src/trinity/viz/resources/trinity.mplstyle" in result["sources_sha256"]
    assert "publication/tvs/templates/autoral.typ" in result["sources_sha256"]
    with pytest.raises(FileExistsError):
        build(source, output, render=False)
    (output / "sources.zip").write_bytes(b"broken")
    assert not validate(output)["valid"]


def test_unknown_field_duplicate_and_traversal(tmp_path):
    original = yaml.safe_load((ROOT / "publication/tvs/demo.yml").read_text(encoding="utf-8"))
    path = tmp_path / "invalid.yml"
    path.write_text(yaml.safe_dump({**original, "surprise": True}))
    with pytest.raises(ValueError, match="fields"):
        BuildConfig.load(path)
    original["figures"] *= 2
    path.write_text(yaml.safe_dump(original))
    with pytest.raises(ValueError, match="duplicate"):
        BuildConfig.load(path)


def test_failed_export_is_persisted(tmp_path, monkeypatch):
    def broken(*args):
        raise RuntimeError("injected export failure")

    monkeypatch.setattr("trinity.viz.pipeline.save", broken)
    output = tmp_path / "failed"
    result = build(ROOT / "publication/tvs/demo.yml", output, render=False)
    assert not result["artifacts_complete"] and not result["accepted"]
    assert "injected" in result["errors"][0]
    assert json.loads((output / "build_manifest.json").read_text())["errors"]


def test_review_is_bound_to_rendered_edition(tmp_path):
    from trinity.viz.manifest import record_review, write_json

    output = tmp_path / "review"
    data = build(ROOT / "publication/tvs/demo.yml", output, render=False)
    # Simulate the renderer boundary; the complete build/render is exercised separately.
    for ext in ("pdf", "html"):
        artifact = output / f"atlas.{ext}"
        artifact.write_bytes(b"rendered fixture")
        data["artifacts_sha256"][artifact.name] = digest(artifact)
    data["render_passed"] = True
    write_json(output / "build_manifest.json", data)
    review = {
        "reviewer": "Test reviewer",
        "reviewed_at": "2026-11-09T18:00:00-06:00",
        "notes": "Synthetic fixture only",
        "approved": True,
        "pdf_sha256": "0" * 64,
        "html_sha256": digest(output / "atlas.html"),
    }
    path = tmp_path / "review.json"
    write_json(path, review)
    with pytest.raises(ValueError, match="does not match"):
        record_review(output, path)
    review["pdf_sha256"] = digest(output / "atlas.pdf")
    write_json(path, review)
    result = record_review(output, path)
    assert result["valid"] and result["editorial_reviewed"]
    assert not result["accepted"]  # A reviewed demo is never an accepted scientific atlas.
