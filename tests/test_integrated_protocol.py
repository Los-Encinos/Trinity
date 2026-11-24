"""v0.2 protocol, comparison fairness, trace integrity and failure-preserving exports."""

import asyncio
import hashlib
import json
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

import trinity.integrated_benchmark as benchmark
import trinity.integrated_record as record
import trinity.protocol_integrated as protocol
from trinity.task_spec import Certificate

ROOT = Path(__file__).resolve().parents[1]


def test_behavior_protocol_records_all_messages_and_documentary_limits():
    report = asyncio.run(protocol.run_integrated_protocol())
    assert report["passed"], (report["failed_checks"], report["errors"])
    assert report["errata_conformity"] and not report["source_document_conformity"]
    assert "OPEN-04" in report["coverage"]["experimental_D"]
    assert len(report["runs"]["A2-order"]) == 20
    assert report["runs"]["A2-primary"]["birth"]["births"] == 3
    assert report["runs"]["A2-primary"]["mediation"]["births"] == 0
    for check in report["checks"]:
        assert check["passed"]
    json.dumps(report, allow_nan=False)


def test_scenario_exception_is_recorded_and_later_cases_still_run(monkeypatch):
    async def broken():
        raise RuntimeError("injected scenario failure")

    monkeypatch.setattr(
        protocol,
        "SCENARIOS",
        (
            ("A2-broken", broken, "test"),
            ("A2-depth", protocol._depth, "C 9.5"),
        ),
    )
    report = asyncio.run(protocol.run_integrated_protocol())
    assert not report["passed"] and not report["completed"]
    assert report["errors"][0]["scenario"] == "A2-broken"
    assert "A2-depth" in report["runs"]


@pytest.mark.parametrize("model", ["trinity", "graph", "hierarchy"])
def test_comparators_execute_same_input_only_dag_and_certify_all_intermediates(model):
    row = asyncio.run(benchmark.measure_flow(model, 16))
    assert row["passed"], row["error"]
    assert row["all_node_values_correct"] and row["value"] is True
    assert row["operator_calls"] == 10 and row["leaked_tasks"] == 0
    edges = (
        sum(e["kind"] == "DELIVERY" for e in row["evidence"]["events"])
        if model == "trinity"
        else len(row["evidence"]["events"])
    )
    assert row["messages"] == edges
    assert len(row["evidence"]["certificates"]) == 10
    for digest, raw in row["evidence"]["certificates"].items():
        assert Certificate(**raw).digest == digest


def test_custom_grid_equal_contracts_and_failed_measurement_stays_reportable(monkeypatch):
    result = asyncio.run(benchmark.run_flow_benchmark(sizes=(4,), repetitions=1))
    assert result["passed"] and result["equal_contracts"] and not result["canonical"]
    assert len(result["rows"]) == 3
    assert len({r["contract_sha256"] for r in result["rows"]}) == 1

    def broken(*args):
        raise ValueError("injected geometry failure")

    monkeypatch.setattr(benchmark, "regional_structure", broken)
    failed = asyncio.run(benchmark.run_flow_benchmark(sizes=(4,), repetitions=1))
    assert not failed["passed"] and len(failed["rows"]) == 3
    assert failed["rows"][0]["error"].startswith("ValueError")
    assert failed["distributions"]


def test_exclusive_record_archives_sources_traces_certificates_and_regression(
    tmp_path, monkeypatch
):
    monkeypatch.setattr(
        record,
        "run_regression",
        lambda root: {
            "executed": True,
            "passed": True,
            "runs": [],
        },
    )
    output = tmp_path / "run"
    outcome = record.execute_integrated_protocol(output, ["test"], root=ROOT)
    assert outcome["passed"], outcome["errors"]
    manifest = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
    with zipfile.ZipFile(output / "sources.zip") as archive:
        for name, digest in manifest["hashes_sha256"].items():
            assert hashlib.sha256(archive.read(name)).hexdigest() == digest
        assert "docs/Trinity_Protocolo_Arquitectura_v0_2.md" in archive.namelist()
    with zipfile.ZipFile(output / "evidence.zip") as archive:
        birth = json.loads(archive.read("A2-primary/birth.json"))
        assert (
            birth["births"] == 3
            and birth["pending"] == birth["reservations"] == birth["live_actors"] == 0
        )
        assert "expected" not in birth["contracts"]["birth"]
        assert birth["results"]["birth"]["value"] is True
        for digest, raw in birth["certificates"].items():
            assert Certificate(**raw).digest == digest
    for artifact, digest in manifest["artifacts_sha256"].items():
        assert hashlib.sha256((output / artifact).read_bytes()).hexdigest() == digest
    with pytest.raises(FileExistsError):
        record.execute_integrated_protocol(output, ["again"])


def test_cancellation_scenario_accepts_expiry_before_delivery(monkeypatch):
    original = protocol.cooperative_problem
    injected = []

    def expire_before_delivery(*args, **kwargs):
        if kwargs.get("timeout") == 0.04:
            kwargs["timeout"] = 1e-12
            injected.append(True)
        return original(*args, **kwargs)

    monkeypatch.setattr(protocol, "cooperative_problem", expire_before_delivery)
    checks, records = asyncio.run(asyncio.wait_for(protocol._cancellation(), 5))
    assert injected
    assert all(check["passed"] for check in checks.items)
    assert records["absent"]


def test_skipped_regression_and_custom_grid_cannot_close_full_protocol(tmp_path, monkeypatch):
    skipped = record.execute_integrated_protocol(tmp_path / "skip", ["test"], regression=False)
    assert not skipped["passed"] and skipped["milestones"]["A2-primary"] == "not_closed"
    monkeypatch.setattr(
        record,
        "run_regression",
        lambda root: {
            "executed": True,
            "passed": True,
            "runs": [],
        },
    )
    custom = record.execute_integrated_protocol(
        tmp_path / "custom",
        ["test"],
        stage="all",
        sizes=(4,),
        repetitions=1,
    )
    assert not custom["passed"] and custom["milestones"]["A2-benchmark"] == "custom_run_only"
    assert (tmp_path / "custom" / "benchmark.csv").is_file()


def test_failed_archive_preserves_numeric_report_and_does_not_accept(tmp_path, monkeypatch):
    def broken(*args, **kwargs):
        raise OSError("injected archive failure")

    monkeypatch.setattr(record.zipfile, "ZipFile", broken)
    outcome = record.execute_integrated_protocol(tmp_path / "run", ["test"], regression=False)
    assert not outcome["passed"]
    report = json.loads((tmp_path / "run" / "report.json").read_text(encoding="utf-8"))
    assert report["passed"] and outcome["errors"]


def test_source_change_during_run_is_detected(tmp_path, monkeypatch):
    source = tmp_path / "source.py"
    source.write_text("before", encoding="utf-8")
    monkeypatch.setattr(
        record,
        "collect_provenance",
        lambda *a, **k: {
            "complete": True,
            "hashes_sha256": {"source.py": hashlib.sha256(b"before").hexdigest()},
            "errors": [],
        },
    )
    original = record.run_integrated_protocol

    async def mutate(**kwargs):
        report = await original(**kwargs)
        source.write_text("after", encoding="utf-8")
        return report

    monkeypatch.setattr(record, "run_integrated_protocol", mutate)
    outcome = record.execute_integrated_protocol(
        tmp_path / "run", ["test"], root=tmp_path, regression=False
    )
    assert not outcome["passed"]
    assert any("Source changed during run" in e for e in outcome["errors"])
    with zipfile.ZipFile(tmp_path / "run" / "sources.zip") as archive:
        assert archive.read("source.py") == b"before"


def test_cli_records_development_run_refuses_existing_output_and_invalid_grid(tmp_path):
    command = [
        sys.executable,
        "-m",
        "trinity",
        "verify-architecture-v2",
        "--stage",
        "behavior",
        "--skip-regression",
        "--output",
        str(tmp_path / "run"),
    ]
    # Source/evidence archiving is I/O-bound and lies outside scenario deadlines.
    result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=120)
    assert result.returncode == 1, result.stderr
    assert not json.loads(result.stdout)["passed"]
    again = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=30)
    assert again.returncode == 2
    invalid = subprocess.run(
        command + ["--sizes", "2", "2"], cwd=ROOT, capture_output=True, text=True, timeout=30
    )
    assert invalid.returncode == 2


@pytest.mark.parametrize("kwargs", [{"repetitions": 0}, {"sizes": (2, 2)}, {"stage": "h1"}])
def test_invalid_protocol_arguments(kwargs):
    with pytest.raises(ValueError):
        asyncio.run(protocol.run_integrated_protocol(**kwargs))
