"""Protocolo completo, independencia de referencias y rechazo de corridas incorrectas."""

import hashlib
import json
import subprocess
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

from trinity import (
    evaluate,
    protocol_3q,
    protocol_record,
    three_qubit_case,
    three_qubit_protocol_case,
)

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def report():
    return protocol_3q.run_protocol_3q()


def decode(value):
    return np.array(value["real"]) + 1j * np.array(value["imag"])


def test_complete_protocol(report):
    assert report["completed"] and report["passed"], report["failed_checks"] or report["errors"]
    assert not report["errors"]
    assert len(report["runs"]) == 14
    assert {key.split("/")[0] for key in report["runs"]} == {
        "baseline",
        "zero_A",
        "zero_B",
        "commuting",
        "translation",
        "rotation",
        "scale",
    }
    assert len({check["name"] for check in report["checks"]}) == len(report["checks"])
    for check in report["checks"]:
        if "/entropy/" in check["name"] or check["name"] == "comparison/equal_entropies":
            assert check["rtol"] == 0 and check["atol"] == 1e-10
    assert report["comparison"]["delta_X"] == pytest.approx(0.0181119671022801, abs=1e-12, rel=0)
    assert report["comparison"]["fidelity"] == pytest.approx(0.999917614416075, abs=1e-12, rel=0)


@pytest.mark.parametrize("order", ["AB", "BA"])
def test_states_observables_and_third_qubit(report, order):
    result = report["runs"][f"baseline/{order}"]["result"]
    theta = 11 * np.pi / 512
    state = np.zeros(8, dtype=np.complex128)
    state[0] = np.cos(theta) * np.exp(-1j * theta)
    state[6] = -1j * np.sin(theta) * np.exp(1j * theta if order == "AB" else -1j * theta)
    np.testing.assert_allclose(decode(result["final_state"]), state, atol=1e-12, rtol=1e-12)
    assert result["observables"]["YXZ"] == pytest.approx(
        -np.sin(2 * theta) * (np.cos(2 * theta) if order == "AB" else 1), abs=1e-12, rel=1e-12
    )
    rho3 = decode(result["reduced_densities"]["q3"])
    np.testing.assert_allclose(rho3, np.diag([1, 0]), atol=1e-12, rtol=1e-12)
    rho12 = decode(report["runs"][f"baseline/{order}"]["rho12"])
    np.testing.assert_allclose(
        decode(result["final_density"]), np.kron(rho12, rho3), atol=1e-12, rtol=1e-12
    )


def test_original_reference_is_preserved():
    original = evaluate(three_qubit_case())
    new = evaluate(three_qubit_protocol_case())
    assert original.observables["XXI"] == pytest.approx(0.2222148834901989, abs=1e-12, rel=0)
    assert new.observables["XXI"] < original.observables["XXI"]
    assert [s.center for s in three_qubit_case().geometry.spheres] == [
        (0, 0, 0),
        (1, 0, 0),
        (2, 0, 0),
    ]
    assert [s.center for s in three_qubit_protocol_case().geometry.spheres] == [
        (-1.5, 0, 0),
        (0, 0, 0),
        (1.5, 0, 0),
    ]


@pytest.mark.parametrize("order", [("A",), ("A", "B", "A"), ("B", "C")])
def test_protocol_schedule_is_fixed(order):
    with pytest.raises(ValueError, match="schedule"):
        three_qubit_protocol_case(order)


def test_sign_error_is_reported_and_not_hidden(monkeypatch):
    original = protocol_3q.evaluate

    def wrong_sign(case):
        result = original(case)
        return replace(
            result, observables={**result.observables, "YXZ": -result.observables["YXZ"]}
        )

    monkeypatch.setattr(protocol_3q, "evaluate", wrong_sign)
    report = protocol_3q.run_protocol_3q()
    assert report["completed"] and not report["passed"]
    assert "baseline/AB/observable/YXZ" in report["failed_checks"]
    assert "baseline/BA/observable/YXZ" in report["failed_checks"]


def test_incorrect_geometry_does_not_redefine_the_oracle(monkeypatch):
    original = protocol_3q.three_qubit_protocol_case

    def wrong_geometry():
        case = original()
        return replace(case, geometry=three_qubit_case().geometry)

    monkeypatch.setattr(protocol_3q, "three_qubit_protocol_case", wrong_geometry)
    report = protocol_3q.run_protocol_3q()
    assert not report["passed"]
    assert "baseline/AB/angle/A" in report["failed_checks"]
    assert "baseline/AB/relation/q1-q3" in report["failed_checks"]


def test_runtime_failure_preserves_diagnostics(monkeypatch):
    def broken(case):
        raise ValueError("deliberate test failure")

    monkeypatch.setattr(protocol_3q, "evaluate", broken)
    report = protocol_3q.run_protocol_3q()
    assert not report["completed"] and not report["passed"]
    assert report["errors"][0]["message"] == "deliberate test failure"
    json.dumps(report, allow_nan=False)


def test_nonfinite_is_failed_and_serializable():
    checks = protocol_3q._Checks()
    checks.close("nonfinite", np.array([np.nan]), np.array([0]))
    assert not checks.items[0]["passed"]
    assert checks.items[0]["actual"] == ["nan"]
    json.dumps(checks.items, allow_nan=False)
    encoded = protocol_3q.json_value(complex(float("nan"), float("inf")))
    assert encoded == {"real": "nan", "imag": "inf"}
    json.dumps(encoded, allow_nan=False)


def test_cli_writes_provenance_and_refuses_overwrite(tmp_path):
    output = tmp_path / "run"
    args = [sys.executable, "-m", "trinity", "verify-3q", "--output", str(output)]
    process = subprocess.run(
        args, cwd=ROOT, capture_output=True, text=True, check=False, timeout=60
    )
    assert process.returncode == 0, process.stdout + process.stderr
    outcome = json.loads(process.stdout)
    assert outcome["passed"]
    report_path = output / "report.json"
    manifest = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["complete"] and manifest["accepted"]
    assert manifest["command_argv"] == args
    assert manifest["doctor"]["executable"] == sys.executable
    assert len(manifest["git"]["revision"]) == 40
    for relative in [
        "uv.lock",
        "references/Trinity_Propuesta_v0_1_1.pdf",
        "docs/Trinity_Protocolo_3Q_v0_1.md",
    ]:
        assert (
            manifest["hashes_sha256"][relative]
            == hashlib.sha256((ROOT / relative).read_bytes()).hexdigest()
        )
    assert manifest["report_sha256"] == hashlib.sha256(report_path.read_bytes()).hexdigest()
    assert "summary.md" in {p.name for p in output.iterdir()}
    before = report_path.read_bytes()
    repeated = subprocess.run(
        args, cwd=ROOT, capture_output=True, text=True, check=False, timeout=60
    )
    assert repeated.returncode == 2
    assert report_path.read_bytes() == before


def test_failed_run_is_written(tmp_path, monkeypatch, report):
    failed = {**report, "passed": False, "failed_checks": ["injected/failure"]}
    monkeypatch.setattr(protocol_record, "run_protocol_3q", lambda: failed)
    output = tmp_path / "failed"
    outcome = protocol_record.execute_protocol_3q(
        output, [sys.executable, "-m", "trinity"], root=ROOT
    )
    assert not outcome["passed"]
    saved = json.loads((output / "report.json").read_text(encoding="utf-8"))
    assert saved["failed_checks"] == ["injected/failure"]
    assert "FAIL" in (output / "summary.md").read_text(encoding="utf-8")
