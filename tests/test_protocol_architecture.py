"""Protocol reports, fault detection and exclusive records for the actual dirty sources."""

import asyncio
import hashlib
import json
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

import trinity.architecture_record as record
import trinity.protocol_architecture as protocol

ROOT = Path(__file__).resolve().parents[1]


def test_complete_behavior_protocol_covers_scenarios_and_retains_discrepancies():
    report = asyncio.run(protocol.run_architecture_protocol())
    assert report["passed"], (report["failed_checks"], report["errors"])
    assert report["completed"] and not report["document_conformity"]
    assert set(report["runs"]) == {"H1", "H2", "H3", "H4"}
    names = [c["name"] for c in report["checks"]]
    for scenario in ("E01", "E02", "E03", "E04", "E05", "E06", "E07", "E08", "E09", "E10"):
        assert any(scenario in name for name in names)
    assert len(report["checks"]) >= 90
    json.dumps(report, allow_nan=False)


def test_summary_distinguishes_errata_resolution_from_literal_source_conformity():
    report = {
        "stage": "h1",
        "regression": {"passed": True},
        "checks": [],
        "failed_checks": [],
        "runs": {},
        "limitations": [],
        "errors": [],
    }
    manifest = {"accepted": True, "milestones": {"H1": "verified"}, "errors": []}
    summary = record._summary(report, manifest)
    assert "errata controlada v0.1" in summary
    assert "document_conformity" in summary and "permanece false" in summary
    assert "requiere revisión editorial" in summary


def test_custom_all_stage_has_comparison_but_not_canonical_claim():
    report = asyncio.run(protocol.run_architecture_protocol(stage="all", sizes=(3,), repetitions=1))
    assert report["passed"] and not report["runs"]["H5"]["canonical"]
    assert len(report["runs"]["H5"]["rows"]) == 3


def test_corrupted_seed_is_detected_and_other_stages_still_execute(monkeypatch):
    audit = protocol.audit_seed

    def wrong():
        return {**audit(), "distinct_balls": 259, "ball_extent_over_r": 3}

    monkeypatch.setattr(protocol, "audit_seed", wrong)
    report = asyncio.run(protocol.run_architecture_protocol())
    assert not report["passed"]
    assert "H1/seed/unique" in report["failed_checks"]
    assert "H1/seed/ball_extent" in report["failed_checks"]
    assert "H4" in report["runs"]


def test_scenario_exception_is_preserved_and_next_scenario_runs(monkeypatch):
    async def broken():
        raise RuntimeError("injected scenario failure")

    monkeypatch.setattr(protocol, "_cooperation", broken)
    report = asyncio.run(protocol.run_architecture_protocol())
    assert not report["passed"] and not report["completed"]
    assert report["errors"][0]["stage"] == "H2" and "H4" in report["runs"]


def test_record_archives_actual_dirty_sources_and_refuses_overwrite(tmp_path, monkeypatch):
    # Avoid recursive regression within pytest; the production CLI runs the full suite.
    monkeypatch.setattr(
        record, "run_regression", lambda root: {"executed": True, "passed": True, "runs": []}
    )
    output = tmp_path / "run"
    result = record.execute_architecture_protocol(output, ["test"], root=ROOT, stage="h1")
    assert result["passed"] and result["milestones"]["H1"] == "verified"
    assert result["milestones"]["H2"] == "not_requested"
    manifest = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
    assert "status_porcelain" in manifest["git"]
    with zipfile.ZipFile(output / "sources.zip") as archive:
        for source, expected in manifest["hashes_sha256"].items():
            assert hashlib.sha256(archive.read(source)).hexdigest() == expected
        assert "references/Trinity_Comportamiento_v0_1.md" in archive.namelist()
    for artifact, expected in manifest["artifacts_sha256"].items():
        assert hashlib.sha256((output / artifact).read_bytes()).hexdigest() == expected
    original = (output / "manifest.json").read_bytes()
    with pytest.raises(FileExistsError):
        record.execute_architecture_protocol(output, ["again"], root=ROOT, stage="h1")
    assert (output / "manifest.json").read_bytes() == original


def test_skipped_or_failed_regression_cannot_close_milestone(tmp_path, monkeypatch):
    skipped = record.execute_architecture_protocol(
        tmp_path / "skip", ["test"], stage="h1", regression=False
    )
    assert not skipped["passed"] and skipped["milestones"]["H1"] == "not_closed"
    monkeypatch.setattr(
        record,
        "run_regression",
        lambda root: {
            "executed": True,
            "passed": False,
            "runs": [{"returncode": 1, "stdout": "failed"}],
        },
    )
    failed = record.execute_architecture_protocol(tmp_path / "fail", ["test"], stage="h1")
    assert not failed["passed"]
    assert (tmp_path / "fail" / "report.json").exists()


def test_archive_failure_preserves_numeric_report(tmp_path, monkeypatch):
    def broken(*args, **kwargs):
        raise OSError("injected archive failure")

    monkeypatch.setattr(record.zipfile, "ZipFile", broken)
    result = record.execute_architecture_protocol(
        tmp_path / "failed", ["test"], stage="h1", regression=False
    )
    assert not result["passed"] and any("archive" in e.lower() for e in result["errors"])
    assert json.loads((tmp_path / "failed" / "report.json").read_text())["passed"]


def test_source_change_during_execution_is_not_accepted(tmp_path, monkeypatch):
    source = tmp_path / "source.py"
    source.write_text("before", encoding="utf-8")
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    monkeypatch.setattr(
        record,
        "collect_provenance",
        lambda *a, **k: {"hashes_sha256": {"source.py": digest}, "complete": True, "errors": []},
    )
    monkeypatch.setattr(
        record, "run_regression", lambda root: {"executed": True, "passed": True, "runs": []}
    )

    async def mutate(**kwargs):
        source.write_text("after", encoding="utf-8")
        return {
            "stage": "h1",
            "passed": True,
            "completed": True,
            "checks": [],
            "failed_checks": [],
            "errors": [],
            "runs": {"H1": {}},
            "limitations": [],
        }

    monkeypatch.setattr(record, "run_architecture_protocol", mutate)
    result = record.execute_architecture_protocol(tmp_path / "run", ["test"], root=tmp_path)
    assert not result["passed"]
    assert any("Source changed during run" in e for e in result["errors"])
    with zipfile.ZipFile(tmp_path / "run" / "sources.zip") as archive:
        assert archive.read("source.py") == b"before"


def test_cli_development_run_invalid_arguments_and_existing_directory(tmp_path):
    command = [
        sys.executable,
        "-m",
        "trinity",
        "verify-architecture",
        "--stage",
        "h1",
        "--skip-regression",
        "--output",
        str(tmp_path / "run"),
    ]
    run = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=30)
    assert run.returncode == 1, run.stdout + run.stderr
    assert json.loads(run.stdout)["milestones"]["H1"] == "not_closed"
    repeated = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=30)
    assert repeated.returncode == 2
    invalid = subprocess.run(
        command + ["--repetitions", "0"], cwd=ROOT, capture_output=True, text=True, timeout=30
    )
    assert invalid.returncode == 2
