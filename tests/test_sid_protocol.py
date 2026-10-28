import asyncio
import hashlib
import json
import zipfile

import pytest

from trinity.protocol_sid import PROPOSAL_SHA256, run_sid_protocol
from trinity.sid_benchmark import run_sid_benchmark
from trinity.sid_record import execute_sid_protocol


def test_semantic_protocol_closes_and_records_recursive_routes():
    report = asyncio.run(run_sid_protocol())
    assert report["passed"], report["failed_checks"]
    records = report["evidence"]["recursive"]["records"]
    imported = [r for r in records if r.origin is not None]
    assert len(imported) == 3
    messages = [
        e["message"] for e in report["evidence"]["recursive"]["events"] if e["kind"] == "DELIVERY"
    ]
    assert any(m.sender_id == "A-worker" and m.receiver_id == "A" for m in messages)
    assert any(m.sender_id == "A" and m.receiver_id == "H" for m in messages)
    assert not any(m.sender_id == "A-worker" and m.receiver_id == "H" for m in messages)


def test_reduced_benchmark_has_matched_counts_and_is_not_canonical():
    report = asyncio.run(
        run_sid_benchmark(
            sizes=(4,), repetitions=1, shapes=("fork",), percentages=(0, 50), locations=("local",)
        )
    )
    assert report["passed"], [r["error"] for r in report["rows"]]
    assert not report["canonical"]
    rows = report["rows"]
    assert len(rows) == 6 and len(report["warmups"]) == 6
    zero = {row["model"]: row for row in rows if row["change_percent"] == 0}
    assert zero["full"]["update_executions"] == 4
    assert zero["incremental"]["update_executions"] == zero["sid"]["update_executions"] == 0
    assert zero["incremental"]["update_reuses"] == zero["sid"]["update_reuses"] == 4
    assert zero["sid"]["messages"] > 0 and zero["full"]["messages"] == 0
    assert all(r["python_peak_bytes"] > 0 for r in rows)


def test_development_record_archives_exact_sources_and_artifacts(tmp_path):
    output = tmp_path / "sid"
    result = execute_sid_protocol(output, ["test-sid"], regression=False)
    assert not result["passed"]
    report = json.loads((output / "report.json").read_text(encoding="utf-8"))
    assert report["passed"]
    manifest = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["artifacts_complete"] and not manifest["accepted"]
    for name, sha in manifest["artifacts_sha256"].items():
        assert hashlib.sha256((output / name).read_bytes()).hexdigest() == sha
    with zipfile.ZipFile(output / "sources.zip") as archive:
        assert (
            hashlib.sha256(
                archive.read("references/Trinity_Sistema_Inteligente_Dependencias_v0.1.md")
            ).hexdigest()
            == PROPOSAL_SHA256
        )
        assert "src/trinity/sid/engine.py" in archive.namelist()
    with zipfile.ZipFile(output / "evidence.zip") as archive:
        assert {"energy.json", "recursive.json", "cancel.json", "blocked.json"} == set(
            archive.namelist()
        )
    with pytest.raises(FileExistsError):
        execute_sid_protocol(output, ["test-sid"], regression=False)
