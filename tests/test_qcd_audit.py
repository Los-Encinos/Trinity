import zipfile
from pathlib import Path

import pytest

from trinity.qcd.audit import inventory_artifacts, stable_seed, verify_artifacts, write_json
from trinity.qcd.campaign import compare_scientific, extract_sources, reproduce
from trinity.qcd.reporting import analyze, interval


def test_atomic_json_survives_transient_windows_lock(tmp_path, monkeypatch):
    target = tmp_path / "manifest.json"
    write_json(target, {"status": "old"})
    original = Path.replace
    attempts = []

    def briefly_locked(path, destination):
        attempts.append(path)
        if len(attempts) < 3:
            assert target.read_text().find("old") >= 0
            raise PermissionError("transient sharing lock")
        return original(path, destination)

    monkeypatch.setattr(Path, "replace", briefly_locked)
    monkeypatch.setattr("trinity.qcd.audit.time.sleep", lambda _: None)
    write_json(target, {"status": "new"})
    assert len(attempts) == 3
    assert '"new"' in target.read_text()


def test_atomic_json_propagates_persistent_lock(tmp_path, monkeypatch):
    def locked(*args):
        raise PermissionError("persistent sharing lock")

    monkeypatch.setattr(Path, "replace", locked)
    monkeypatch.setattr("trinity.qcd.audit.time.sleep", lambda _: None)
    with pytest.raises(PermissionError):
        write_json(tmp_path / "manifest.json", {"status": "new"})


def test_tampering_is_detected(tmp_path):
    write_json(tmp_path / "sample.json", {"probability": 0.5})
    inventory_artifacts(tmp_path)
    assert verify_artifacts(tmp_path)["pass"]
    write_json(tmp_path / "sample.json", {"probability": 0.6})
    assert not verify_artifacts(tmp_path)["pass"]


def test_replay_compares_status_and_secondary_quality_but_not_time():
    left = {"quality_secondary": 0.2, "validity_status": "pass", "wall_time_s": 10}
    assert compare_scientific(left, {**left, "wall_time_s": 20})["pass_numeric"]
    assert not compare_scientific(left, {**left, "quality_secondary": 0.3})["pass_numeric"]
    assert not compare_scientific(left, {**left, "validity_status": "fail"})["pass_numeric"]


def test_archive_cannot_escape_destination(tmp_path):
    with zipfile.ZipFile(tmp_path / "bad.zip", "w") as archive:
        archive.writestr("../escape.py", "bad")
    with pytest.raises(ValueError, match="escapes"):
        extract_sources(tmp_path / "bad.zip", tmp_path / "target")
    assert not (tmp_path / "escape.py").exists()


def test_seed_and_uncertainty_units():
    assert stable_seed("P2", 1) == stable_seed("P2", 1)
    assert stable_seed("P2", 1) != stable_seed("P2", 2)
    assert interval([0.2], 1) == (0.2, None, None)
    mean, lower, upper = interval([1, 2, 3], 1)
    assert lower <= mean == 2 <= upper


def test_analysis_preserves_invalid_warmups_without_biasing_estimate(tmp_path):
    write_json(
        tmp_path / "manifest.json",
        {
            "status": "complete",
            "jobs": {"case": {"status": "completed"}},
        },
    )
    write_json(
        tmp_path / "plan.json",
        {
            "jobs": [{"job_id": "case", "problem_id": "P5"}],
        },
    )
    base = dict(
        problem_id="P5",
        variant_id="solver",
        independent_unit_id="mesh",
        quality_primary=0.25,
        wall_time_s=1,
        validity_status="pass",
    )
    write_json(
        tmp_path / "raw/case/rows.json",
        [
            base,
            {**base, "measurement_role": "warmup", "quality_primary": 99},
            {**base, "measurement_role": "warmup", "validity_status": "fail"},
            {**base, "quality_primary": None},
        ],
    )
    result = analyze(tmp_path)
    assert result["invalid_rows"] == 1
    assert result["raw_rows"] == 4
    assert result["aggregates"][0]["mean"] == 0.25
    assert result["aggregates"][0]["nested_n"] == 1


def test_selected_replay_batches_share_integrity_check_and_exclude_other_jobs(
    tmp_path, monkeypatch
):
    source = tmp_path / "original"
    jobs = [{"job_id": name} for name in ("a", "b", "c")]
    write_json(
        source / "plan.json",
        {
            "jobs": jobs,
            "config": {"training_timeout_s": 10, "memory_bytes": 1000},
        },
    )
    for job in jobs:
        write_json(source / "raw" / job["job_id"] / "scientific.json", {"value": 0.5})
    checks, executed = [], []

    def check(root):
        checks.append(root)
        return {"pass": True}

    def execute(command, output, **kwargs):
        executed.append(output.name)
        write_json(output / "scientific.json", {"value": 0.5})
        return {"exit_code": 0}

    monkeypatch.setattr("trinity.qcd.campaign.verify_artifacts", check)
    monkeypatch.setattr("trinity.qcd.campaign.extract_sources", lambda *args: None)
    monkeypatch.setattr("trinity.qcd.campaign.supervised", execute)
    result = reproduce(source, tmp_path / "replay", ["c", "a"])
    assert result["pass"]
    assert executed == ["a", "c"]
    assert checks == [source]
