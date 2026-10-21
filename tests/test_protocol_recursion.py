"""Protocol fault injection and actual CLI artifacts, isolated in temporary dirs."""

import hashlib
import json
import subprocess
import sys
import zipfile
from dataclasses import replace
from pathlib import Path

import pytest

import trinity.protocol_recursion as protocol
import trinity.recursion_record as record

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def report():
    return protocol.run_recursion_r1_protocol()


def test_complete_protocol(report):
    assert report["passed"], (report["failed_checks"], report["errors"])
    assert report["completed"] and len(report["runs"]) == 28
    assert len(report["checks"]) > 1000
    assert report["baseline"] == "pair_1/base"
    assert report["runs"]["three/base"]["child_surface_gap"] == 1.25
    assert (
        report["runs"]["near_boundary"]["result"]["attempts"][0]["status"]
        == "unresolved_near_boundary"
    )
    json.dumps(report, allow_nan=False)


@pytest.mark.parametrize("fault", ["center", "radius", "selection"])
def test_verifier_detects_corrupted_construction(monkeypatch, fault):
    generate = protocol.generate_first_generation

    def corrupted(geometry, pairs, *, eta):
        if fault == "selection" and len(pairs) == 2:
            return generate(geometry, pairs[:1], eta=eta)
        result = generate(geometry, pairs, eta=eta)
        if fault == "selection" or not result.first_generation.spheres:
            return result
        attempt = result.attempts[0]
        child = attempt.child
        if fault == "center":
            child = replace(child, center=(child.center[0] + 0.01, *child.center[1:]))
        else:
            child = replace(child, radius=child.radius * 1.1)
        attempt = replace(attempt, child=child, centroid=child.center, radius=child.radius)
        return replace(
            result,
            first_generation=replace(
                result.first_generation, spheres=(child, *result.first_generation.spheres[1:])
            ),
            attempts=(attempt, *result.attempts[1:]),
        )

    monkeypatch.setattr(protocol, "generate_first_generation", corrupted)
    r = protocol.run_recursion_r1_protocol()
    assert not r["passed"]
    suffix = {
        "center": "/stored_center",
        "radius": "/stored_radius",
        "selection": "/selected_pairs",
    }[fault]
    assert any(name.endswith(suffix) for name in r["failed_checks"])


def test_exception_retains_inputs_and_other_results(monkeypatch):
    generate = protocol.generate_first_generation

    def broken(geometry, pairs, **kwargs):
        if len(geometry.spheres) == 2 and geometry.spheres[1].center == (0.5, 0.0, 0.0):
            raise ArithmeticError("injected failure")
        return generate(geometry, pairs, **kwargs)

    monkeypatch.setattr(protocol, "generate_first_generation", broken)
    r = protocol.run_recursion_r1_protocol()
    assert not r["passed"] and not r["completed"]
    assert r["runs"]["pair_0.5/base"]["geometry"]
    assert r["runs"]["three/base"]["passed"]
    assert r["errors"][0]["type"] == "ArithmeticError"


def test_quadrature_warning_prevents_acceptance(monkeypatch):
    integrate = protocol.quad

    def warning(*args, **kwargs):
        return (*integrate(*args, **kwargs), "injected convergence warning")

    monkeypatch.setattr(protocol, "quad", warning)
    r = protocol.run_recursion_r1_protocol()
    assert not r["passed"]
    assert any(name.endswith("quadrature_convergence") for name in r["failed_checks"])
    assert r["runs"]["pair_1/base"]["quadrature"]["q1:q2"]["messages"]


def test_cli_artifacts_hashes_and_no_overwrite(tmp_path):
    output = tmp_path / "run"
    command = [sys.executable, "-m", "trinity", "verify-recursion-r1", "--output", str(output)]
    process = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=90)
    assert process.returncode == 0, process.stdout + process.stderr
    outcome = json.loads(process.stdout)
    assert outcome["passed"] and outcome["runs"] == 28
    manifest = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["accepted"] and manifest["artifacts_complete"] and manifest["complete"]
    for filename, expected in manifest["artifacts_sha256"].items():
        assert hashlib.sha256((output / filename).read_bytes()).hexdigest() == expected
    with zipfile.ZipFile(output / "sources.zip") as archive:
        for filename, expected in manifest["hashes_sha256"].items():
            assert hashlib.sha256(archive.read(filename)).hexdigest() == expected
    for name in ("pair_generation", "three_generation"):
        assert (output / f"{name}.png").read_bytes().startswith(b"\x89PNG")
        assert "<svg" in (output / f"{name}.svg").read_text(encoding="utf-8")
    before = (output / "manifest.json").read_bytes()
    again = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=30)
    assert again.returncode == 2
    assert (output / "manifest.json").read_bytes() == before


def test_failed_export_retains_numeric_report(tmp_path, monkeypatch, report):
    monkeypatch.setattr(record, "run_recursion_r1_protocol", lambda: report)

    def fail(*_):
        raise RuntimeError("injected figure failure")

    monkeypatch.setattr(record, "render_recursion_figures", fail)
    result = record.execute_recursion_r1_protocol(tmp_path / "failed", ["test"], root=ROOT)
    assert not result["passed"]
    assert (tmp_path / "failed" / "report.json").exists()
    manifest = json.loads((tmp_path / "failed" / "manifest.json").read_text(encoding="utf-8"))
    assert not manifest["artifacts_complete"]
    assert "injected figure failure" in manifest["errors"][-1]
