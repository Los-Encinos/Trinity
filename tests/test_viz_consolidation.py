"""Shared resources, assembled-document diagnostics and editorial acceptance boundaries."""

import json
import shutil
from pathlib import Path

import pytest

from trinity.viz.editorial import prepare_resources, rules, validate_metadata
from trinity.viz.lint import assemble, lint_html, lint_publication, render_warnings
from trinity.viz.manifest import digest, record_review, validate, write_json
from trinity.viz.pipeline import build

ROOT = Path(__file__).resolve().parents[1]


def test_renderer_font_substitution_warnings_are_not_silenced():
    assert (
        len(
            render_warnings(
                "[typst]: Compiling...warning: unknown font family\nWARNING: missing reference"
            )
        )
        == 2
    )
    assert not render_warnings("Output created: sample.pdf")


def test_resources_work_outside_repository(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    record = prepare_resources(tmp_path / "edition", {"title": "Independent edition"})
    assert record["revision"] == rules()["revision"]
    for name, expected in record["resources_sha256"].items():
        assert digest(tmp_path / "edition" / name) == expected
    assert "templates/identity.typ" in record["resources_sha256"]
    assert "filters/composition.lua" in record["resources_sha256"]
    assert "1.36363636" in (tmp_path / "edition/styles/composition.css").read_text()


@pytest.mark.parametrize(
    "change", [{"body_pt": -1}, {"baseline_pt": 10}, {"body_pt": True}, {"extra": 5}]
)
def test_invalid_rules_are_rejected(tmp_path, change):
    (tmp_path / "editorial.json").write_text(json.dumps({**rules(), **change}))
    with pytest.raises(ValueError):
        rules(tmp_path)


def test_attribution_requires_individual_contributions():
    with pytest.raises(ValueError, match="contribution"):
        validate_metadata({"title": "Title", "people": [{"name": "Name"}]})


def test_includes_cannot_cycle_or_escape(tmp_path):
    source = tmp_path / "main.qmd"
    source.write_text("{{< include main.qmd >}}")
    with pytest.raises(ValueError, match="cyclic"):
        assemble(source)
    source.write_text("{{< include ../outside.qmd >}}")
    with pytest.raises(ValueError, match="Escaping"):
        assemble(source)


@pytest.mark.skipif(not shutil.which("quarto"), reason="Pandoc required")
def test_ast_lint_checks_includes_and_excludes_technical_notation(tmp_path):
    prepare_resources(tmp_path, {"title": "Test", "entrypoint": "main.qmd"})
    (tmp_path / "main.qmd").write_text(
        "```dot\nA -> B\n```\n\n$A \\to B$\n\n`A -> B`\n\n{{< include part.qmd >}}\n"
    )
    part = tmp_path / "part.qmd"
    part.write_text(
        "Text -> relation.\n\nSee @tbl-missing.\n\n![](x.png)\n\n"
        '::: {.tvs-continued keep="yes"}\nText.\n:::\n'
    )
    report = lint_publication(tmp_path)
    assert not report["passed"]
    assert {f["rule"] for f in report["findings"]} == {
        "narrative-arrows",
        "unresolved-reference",
        "image-alt",
        "component-reference",
        "component-keep",
    }
    assert sum(f["rule"] == "narrative-arrows" for f in report["findings"]) == 1
    assert report["assembled_sources"] == ["main.qmd", "part.qmd"]
    assert all(f["location"]["ast"] and f["correction"] for f in report["findings"])
    part.write_text("# Existing table {#tbl-existing}\n\nSee @tbl-existing.\n")
    assert lint_publication(tmp_path)["passed"]


def test_original_font_audit_reports_missing_styles():
    from matplotlib.font_manager import FontProperties, findfont

    from trinity.viz.fonts import font_audit

    audit = font_audit([findfont(FontProperties(family="DejaVu Serif", weight="normal"))])
    assert audit["profiles"]["base"]["ready"]
    assert not audit["profiles"]["autoral"]["ready"]
    assert "Bold" in audit["missing"]["Michelangelus"]
    assert audit["logo_valid"]


def test_rendered_html_requires_semantics_and_resolved_anchors(tmp_path):
    html = tmp_path / "sample.html"
    html.write_text(
        '<meta name="viewport" content="width=device-width"><main>'
        '<a href="#missing">Read</a><img src="figure.png"></main>'
    )
    result = lint_html(html)
    assert not result["passed"] and result["unresolved_anchors"] == ["missing"]
    assert result["images_without_alt"] == ["figure.png"]
    html.write_text(
        '<meta name="viewport" content="width=device-width"><main id="target">'
        '<a href="#target">Read</a><img src="figure.png" alt="Description"></main>'
    )
    assert lint_html(html)["passed"]


@pytest.mark.skipif(not shutil.which("quarto"), reason="Pandoc required")
def test_resources_and_report_are_bound_to_review(tmp_path):
    output = tmp_path / "edition"
    data = build(ROOT / "publication/tvs/demo.yml", output, render=False)
    assert not data["errors"]
    for extension in ("pdf", "html"):
        path = output / f"atlas.{extension}"
        path.write_bytes(b"renderer boundary fixture")
        data["artifacts_sha256"][path.name] = digest(path)
    data["render_passed"] = True
    write_json(output / "build_manifest.json", data)
    assert validate(output)["valid"]
    resource = output / "templates/identity.typ"
    original = resource.read_bytes()
    resource.write_bytes(b"changed identity")
    assert not validate(output)["valid"]
    resource.write_bytes(original)
    report = json.loads((output / "editorial-report.json").read_text())
    report["findings"].append(
        {"rule": "diagram-label", "severity": "warning", "message": "Recompose labels"}
    )
    write_json(output / "editorial-report.json", report)
    report_hash = digest(output / "editorial-report.json")
    data["editorial"]["report_sha256"] = report_hash
    data["artifacts_sha256"]["editorial-report.json"] = report_hash
    write_json(output / "build_manifest.json", data)
    review = {
        "reviewer": "Test reviewer",
        "reviewed_at": "2026-11-10T12:00:00-06:00",
        "notes": "Fixture only",
        "approved": True,
        "pdf_sha256": digest(output / "atlas.pdf"),
        "html_sha256": digest(output / "atlas.html"),
    }
    record = tmp_path / "review.json"
    write_json(record, review)
    with pytest.raises(ValueError, match="acknowledge"):
        record_review(output, record)
    review["acknowledged_warnings"] = ["Recompose labels"]
    write_json(record, review)
    result = record_review(output, record)
    assert result["editorial_reviewed"] and not result["accepted"]
    report["passed"] = False
    write_json(output / "editorial-report.json", report)
    assert not validate(output)["valid"]


def test_historical_manifest_remains_readable(tmp_path):
    import zipfile

    names = ["figure_manifest.csv", "atlas.qmd", "atlas.html", "atlas.pdf"]
    for name in names:
        (tmp_path / name).write_bytes(b"historical")
    with zipfile.ZipFile(tmp_path / "sources.zip", "w"):
        pass
    data = {
        "accepted": False,
        "artifacts_complete": True,
        "render_passed": True,
        "sources_sha256": {},
        "artifacts_sha256": {n: digest(tmp_path / n) for n in [*names, "sources.zip"]},
    }
    write_json(tmp_path / "build_manifest.json", data)
    assert validate(tmp_path)["valid"]


def test_qcd_migration_keeps_scientific_pins_and_history():
    import hashlib
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "qcd_frozen_sources", ROOT / "publication/qcd/v0.3.0/freeze_sources.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    def sha(data):
        return hashlib.sha256(data).hexdigest()

    snapshot = "editorial-history/r3/guide.md"
    corpus = {
        "guide.md": b"new layout",
        "science.json": b"scientific input",
        "publication/qcd/v0.3.0/" + snapshot: b"old layout",
    }
    inventory = {
        "sources": [
            {"id": "OPS", "path": "guide.md", "sha256": sha(b"old layout")},
            {"id": "F", "path": "science.json", "sha256": sha(b"scientific input")},
        ]
    }
    migration = [
        {
            "id": "OPS",
            "path": "guide.md",
            "previous": sha(b"old layout"),
            "current": sha(b"new layout"),
            "snapshot": snapshot,
            "reason": "Editorial migration",
        }
    ]
    assert module.verify_inventory(inventory, migration, corpus.__getitem__) == inventory
    corpus["science.json"] = b"changed scientific input"
    with pytest.raises(ValueError, match="Source changed: F"):
        module.verify_inventory(inventory, migration, corpus.__getitem__)
    with pytest.raises(ValueError, match="Only explicitly"):
        module.verify_inventory(inventory, [{**migration[0], "id": "F"}], corpus.__getitem__)
    corpus["publication/qcd/v0.3.0/" + snapshot] = b"changed history"
    with pytest.raises(ValueError, match="Invalid editorial migration"):
        module.verify_inventory(inventory, migration, corpus.__getitem__)


@pytest.mark.skipif(not shutil.which("quarto"), reason="Pandoc required")
def test_lint_cli_exit_codes(tmp_path, monkeypatch, capsys):
    from trinity.viz.__main__ import main

    source = tmp_path / "sample.qmd"
    monkeypatch.setattr("sys.argv", ["trinity.viz", "lint", "--publication", str(source)])
    source.write_text("A -> B")
    assert main() == 1
    assert not json.loads(capsys.readouterr().out)["passed"]
    source.write_text("A describes B.")
    assert main() == 0
    capsys.readouterr()
    source.unlink()
    assert main() == 2
