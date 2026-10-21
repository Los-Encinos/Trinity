"""Protocol coverage, failed-stage gating, continuation and reproducible artifacts."""

import csv
import hashlib
import json
import subprocess
import sys
import zipfile
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

from trinity import entanglement_record, protocol_entanglement

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def report():
    return protocol_entanglement.run_entanglement_protocol(stage="symmetric")


def test_complete_symmetric_protocol(report):
    assert report["passed"], report["failed_checks"] or report["errors"]
    assert report["completed"]
    assert report["stages"] == {"fixed": "passed", "symmetric": "passed"}
    assert [p["x"] for p in report["points"]] == [k / 10 for k in range(11, 20)]
    assert len(report["runs"]) == 82
    assert len({c["name"] for c in report["checks"]}) == len(report["checks"])
    for p in report["points"]:
        for order, label in p["runs"].items():
            run = report["runs"][label]
            assert run["passed"] and p["passed"]
            assert run["reference"]["analytic_classification"] == (
                "genuinely_tripartite" if order == "AB" else "biseparable_12_3"
            )
            assert run["diagnostics"]["numerical_gme_status"] == (
                "gme_resolved" if order == "AB" else "unresolved_near_biseparability"
            )
        for transform in ("translation", "rotation", "scale"):
            for order in ("AB", "BA"):
                assert report["runs"][f"{p['comparison']}/{transform}/{order}"]["passed"]
    assert next(p for p in report["points"] if p["x"] == 1.5)["runs"]["AB"] == "baseline/AB"
    assert "symmetric/1.5/AB" not in report["runs"]
    for check in report["checks"]:
        if "/entropy/" in check["name"] or "/evaluation_entropy/" in check["name"]:
            assert check["rtol"] == 0 and check["atol"] == 1e-10
    c = report["comparisons"]["baseline"]["actual"]
    assert c["fidelity"] == pytest.approx(0.999917239670229, abs=1e-12, rel=0)
    assert c["delta_XXZ"] == pytest.approx(0.0181119671022801, abs=1e-12, rel=0)


def test_fixed_stage_and_invalid_stage():
    fixed = protocol_entanglement.run_entanglement_protocol()
    assert fixed["passed"]
    assert len(fixed["runs"]) == 18 and len(fixed["points"]) == 1
    assert fixed["stages"]["symmetric"] == "not_requested"
    with pytest.raises(ValueError, match="stage"):
        protocol_entanglement.run_entanglement_protocol(stage="asymmetric")


@pytest.mark.parametrize("fault", ["sign", "calendar", "geometry"])
def test_corrupt_evolution_blocks_sweep(monkeypatch, fault):
    original = protocol_entanglement.evaluate

    def corrupted(case):
        if fault == "calendar":
            return original(replace(case, schedule=tuple(reversed(case.schedule))))
        if fault == "geometry":
            # Deliberately use another valid geometry, keeping the recorded references fixed.
            from trinity import three_qubit_entanglement_case

            return original(
                replace(case, geometry=three_qubit_entanglement_case(x=1.4, y=1.4).geometry)
            )
        result = original(case)
        return replace(
            result, observables={**result.observables, "XXZ": -result.observables["XXZ"]}
        )

    monkeypatch.setattr(protocol_entanglement, "evaluate", corrupted)
    failed = protocol_entanglement.run_entanglement_protocol(stage="symmetric")
    assert not failed["passed"]
    assert failed["stages"]["symmetric"] == "blocked"
    assert len(failed["points"]) == 1
    expected = {
        "sign": "baseline/AB/observable/XXZ",
        "calendar": "baseline/AB/schedule",
        "geometry": "baseline/AB/angle/A",
    }[fault]
    assert expected in failed["failed_checks"]


@pytest.mark.parametrize("exception", [False, True])
def test_failed_sweep_point_does_not_abort_others(monkeypatch, exception):
    original = protocol_entanglement.evaluate

    def damaged(case):
        x = np.linalg.norm(
            np.array(case.geometry.spheres[0].center) - case.geometry.spheres[1].center
        )
        x /= case.geometry.spheres[0].radius
        if np.isclose(x, 1.3):
            if exception:
                raise RuntimeError("injected point failure")
            result = original(case)
            return replace(result, observables={**result.observables, "XXZ": 0.75})
        return original(case)

    monkeypatch.setattr(protocol_entanglement, "evaluate", damaged)
    failed = protocol_entanglement.run_entanglement_protocol(stage="symmetric")
    assert failed["stages"]["fixed"] == "passed"
    assert not failed["passed"] and len(failed["points"]) == 9
    assert failed["stages"]["symmetric"] == ("incomplete" if exception else "failed")
    assert failed["runs"]["symmetric/1.9/AB"]["passed"]
    run = failed["runs"]["symmetric/1.3/AB"]
    assert "configuration" in run and not run["passed"]
    json.dumps(failed, allow_nan=False)


def test_cli_exports_sources_hashes_table_and_figures(tmp_path):
    output = tmp_path / "run"
    args = [
        sys.executable,
        "-m",
        "trinity",
        "verify-3q-entanglement",
        "--stage",
        "symmetric",
        "--output",
        str(output),
    ]
    run = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, check=False, timeout=90)
    assert run.returncode == 0, run.stdout + run.stderr
    assert json.loads(run.stdout)["passed"]
    manifest = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["accepted"] and manifest["complete"] and manifest["artifacts_complete"]
    assert manifest["command_argv"] == args
    assert manifest["protocol_id"] == "trinity-3q-entanglement-v0.1"
    assert manifest["doctor"]["executable"] == sys.executable
    assert entanglement_record.PROTOCOL_DOCUMENT in manifest["hashes_sha256"]
    for relative, expected in manifest["artifacts_sha256"].items():
        assert hashlib.sha256((output / relative).read_bytes()).hexdigest() == expected
    with zipfile.ZipFile(output / "sources.zip") as archive:
        for relative, expected in manifest["hashes_sha256"].items():
            assert hashlib.sha256(archive.read(relative)).hexdigest() == expected
    with (output / "sweep.csv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == 18 and all(r["passed"] == "True" for r in rows)
    assert sum(r["x"] == "1.5" for r in rows) == 2
    for name in ("partitions", "pairs", "order_comparison"):
        assert (output / f"{name}.png").read_bytes().startswith(b"\x89PNG")
        assert "<svg" in (output / f"{name}.svg").read_text(encoding="utf-8")
    before = (output / "report.json").read_bytes()
    repeat = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, check=False, timeout=30)
    assert repeat.returncode == 2
    assert (output / "report.json").read_bytes() == before


def test_artifact_error_is_recorded_and_prevents_acceptance(tmp_path, monkeypatch, report):
    monkeypatch.setattr(entanglement_record, "run_entanglement_protocol", lambda **_: report)

    def broken(*_):
        raise RuntimeError("deliberate plot error")

    monkeypatch.setattr(entanglement_record, "render_figures", broken)
    output = tmp_path / "broken"
    result = entanglement_record.execute_entanglement_protocol(
        output, [], stage="symmetric", root=ROOT
    )
    assert not result["passed"]
    manifest = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
    assert not manifest["artifacts_complete"]
    assert "deliberate plot error" in manifest["errors"][0]
    assert (output / "report.json").exists() and (output / "sweep.csv").exists()
    assert "FAIL" in (output / "summary.md").read_text(encoding="utf-8")


def test_failed_report_persisted_without_misleading_figures(tmp_path, monkeypatch, report):
    failed = {**report, "passed": False, "failed_checks": ["injected/failure"]}
    monkeypatch.setattr(entanglement_record, "run_entanglement_protocol", lambda **_: failed)
    output = tmp_path / "failed"
    result = entanglement_record.execute_entanglement_protocol(
        output, [], stage="symmetric", root=ROOT
    )
    assert not result["passed"]
    assert not list(output.glob("*.png"))
    assert "injected/failure" in (output / "summary.md").read_text(encoding="utf-8")
