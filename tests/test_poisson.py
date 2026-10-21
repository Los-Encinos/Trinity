"""Numerical oracles, protocol boundaries, real actor work and evidence forgery detection."""

import copy
from dataclasses import replace

import numpy as np
import pytest

from trinity.poisson_runtime import (
    NumericBus,
    NumericMessage,
    NumericPayload,
    PhaseClock,
    PoissonEngine,
    execute_numeric,
)
from trinity.poisson_spec import NumericArray, NumericBudget, patch_indices
from trinity.poisson_verify import (
    NumericCertificate,
    audit_evidence,
    evaluate_solution,
    make_task,
    reference_problem,
    verify_correction,
)


@pytest.fixture(scope="module")
def problem():
    return reference_problem()


def test_independent_oracle_geometry_and_immutable_inputs(problem):
    matrix, rhs, exact = problem
    task = make_task(matrix, rhs)
    assert evaluate_solution(exact, rhs, exact)["passed"]
    assert not evaluate_solution(exact + 0.001, rhs, exact)["passed"]
    assert not evaluate_solution(np.full(343, np.nan), rhs, exact)["passed"]
    with pytest.raises(ValueError):
        task.rhs.array().setflags(write=True)
    assert "expected" not in task.__dataclass_fields__
    changed = matrix.copy()
    changed.data[0] *= 2
    with pytest.raises(ValueError, match="operator"):
        make_task(changed, rhs)
    for rotated in (False, True):
        patches = dict(patch_indices(rotated))
        assert len(set.union(*(set(patches[f"S{i}"]) for i in range(1, 4)))) == 343
        assert all(set(patches[f"T{i}"]) < set(patches[f"S{i}"]) for i in range(1, 4))


@pytest.fixture(scope="module")
def executions(problem):
    matrix, rhs, exact = problem
    results = {}
    for model in ("C-CG", "C-HG", "T-fija", "T-rotada", "T-completa", "T-selectiva"):
        task = make_task(matrix, rhs, rotated=model == "T-rotada")
        row, value, evidence = execute_numeric(task, model)
        assert row["passed"], row["error"]
        assert evaluate_solution(value, rhs, exact)["passed"]
        audit_evidence(task, row, value, evidence)
        results[model] = task, row, value, evidence
    return results


def test_equal_methods_replay_all_operations_and_use_real_interior_work(executions):
    graph = executions["C-HG"]
    trinity = executions["T-fija"]
    np.testing.assert_array_equal(graph[2], trinity[2])
    assert graph[3]["rounds"] == trinity[3]["rounds"]
    assert trinity[1]["modules"] == 8
    assert all(trinity[1]["actor_work"][f"L{i}"] > 1 for i in range(1, 4))
    full = executions["T-completa"]
    assert full[1]["modules"] == 11
    assert all(full[1]["actor_work"][f"Q{i}"] > 1 for i in range(1, 4))
    assert len(full[1]["activations"]) == 3
    selected = executions["T-selectiva"]
    assert selected[1]["work"]["local_solves"] < full[1]["work"]["local_solves"]
    for _, row, _, _ in executions.values():
        assert row["pending"] == row["live_actors"] == 0
        assert abs(sum(row["phases_seconds"].values()) - row["seconds"]) <= 1e-9


def test_replay_rejects_altered_wires_certificates_and_final_value(executions):
    task, row, value, evidence = executions["T-fija"]
    changed = {**evidence, "events": copy.deepcopy(evidence["events"])}
    changed["events"][0]["wire_bytes"] += 1
    with pytest.raises(ValueError, match="wire"):
        audit_evidence(task, row, value, changed)
    changed = {**evidence, "certificates": copy.deepcopy(evidence["certificates"])}
    next(iter(changed["certificates"].values()))["revision"] += 1
    with pytest.raises(ValueError, match="certificate hash"):
        audit_evidence(task, row, value, changed)
    with pytest.raises(ValueError, match="replay"):
        audit_evidence(task, row, value + 0.001, evidence)
    cert = NumericCertificate(**next(iter(evidence["certificates"].values())))
    rhs = evidence["blobs"][cert.input_sha256]
    correction = evidence["blobs"][cert.output_sha256]
    with pytest.raises(ValueError, match="mismatch"):
        verify_correction(
            replace(cert, task_id="forged"), task, cert.patch_id, cert.revision, rhs, correction
        )
    fake = NumericArray.pack(correction.array() + 1)
    with pytest.raises(ValueError, match="numerical certificate"):
        verify_correction(
            replace(cert, output_sha256=fake.sha256), task, cert.patch_id, cert.revision, rhs, fake
        )


def test_bounded_mailbox_revisions_deduplication_and_permissions(problem):
    task = make_task(*problem[:2], budget=NumericBudget(max_pending=1))
    bus = NumericBus(task, PhaseClock())
    received = []
    bus.actor("A", received.append)
    bus.allow("E", "A", "W", "TASK_ASSIGN")
    msg = NumericMessage(
        "m1",
        task.id,
        0,
        "W",
        "E",
        "A",
        "TASK_ASSIGN",
        NumericPayload("S1", NumericArray.pack([1.0])),
    )
    assert bus.admit(msg)
    assert not bus.admit(msg)
    with pytest.raises(ValueError, match="collision"):
        bus.admit(replace(msg, payload=NumericPayload("S1", NumericArray.pack([2.0]))))
    with pytest.raises(ValueError, match="task_or_revision"):
        bus.admit(replace(msg, message_id="stale", revision=1))
    with pytest.raises(ValueError, match="permission"):
        bus.admit(replace(msg, message_id="bad", sender_id="intruder"))
    with pytest.raises(ValueError, match="queue_budget"):
        bus.admit(replace(msg, message_id="new"))
    bus.drain()
    bus.close()
    assert len(received) == 1 and bus.pending == 0


def test_budget_exhaustion_preserves_failure_and_closes_actors(problem):
    task = make_task(*problem[:2], budget=NumericBudget(max_iterations=1))
    row, _, evidence = execute_numeric(task, "T-fija")
    assert not row["passed"] and "iteration budget" in row["error"]
    assert row["live_actors"] == row["pending"] == 0
    assert row["work"]["local_solves"] == 3 and evidence["certificates"]
    assert evidence["events"][-1]["kind"] == "CANCEL"


def test_stagnation_requests_are_local_and_budget_rejection_keeps_coverage(problem):
    task = make_task(*problem[:2])
    engine = PoissonEngine(task, "T-selectiva", PhaseClock())
    engine.setup()
    engine.activate_stalled([0.01, 0.02, 0.03], [0.1, 0.2, 0.3], 10)
    assert not engine.activations
    engine.activate_stalled([0.1, 0.2, 0.3], [0.1, 0.2, 0.3], 20)
    assert engine.active == ["S1", "S2", "S3", "T1", "T2", "T3"]
    assert all(engine.actor_work[f"Q{i}"] == 1 for i in range(1, 4))  # local factorization
    kinds = [event["header"]["kind"] for event in engine.bus.events]
    assert kinds.count("RESOURCE_REQUEST") == kinds.count("RESOURCE_DECISION") == 3
    engine.bus.close()
    constrained = make_task(*problem[:2], budget=NumericBudget(max_modules=8))
    row, value, _ = execute_numeric(constrained, "T-completa")
    assert row["passed"] and row["modules"] == 8
    assert len(row["activations"]) == 3 and not any(a["accepted"] for a in row["activations"])
    assert evaluate_solution(value, problem[1], problem[2])["passed"]


def test_external_record_is_custom_and_never_accepted_without_regression(tmp_path):
    from trinity.poisson_record import execute_poisson_protocol

    output = tmp_path / "poisson"
    result = execute_poisson_protocol(
        output, ["test"], repetitions=1, stage="fixed", regression=False
    )
    assert not result["passed"] and result["measured_samples"] == 4
    assert not result["failed_checks"], result
    assert (output / "sources.zip").exists() and (output / "evidence.zip").exists()
    import json

    report = json.loads((output / "report.json").read_text(encoding="utf-8"))
    for row in report["rows"]:
        assert row["supervised_pid"] == row["environment"]["pid"]
        assert row["supervisor_peak_rss_bytes"] >= row["memory_before"]["working_set_bytes"] * 0.8
    with pytest.raises(FileExistsError):
        execute_poisson_protocol(output, ["test"], repetitions=1, regression=False)


def test_supervisor_kills_launcher_tree_before_admission(tmp_path):
    from trinity.poisson_record import isolated_sample

    # No valid input is needed: the outer deadline must stop even import/startup work.
    row = isolated_sample(
        tmp_path, tmp_path / "deadline", "C-CG", budget=NumericBudget(timeout=0.001)
    )
    assert not row["passed"] and row["error"] == "supervisor_deadline"


def test_supervisor_memory_budget_targets_real_interpreter(tmp_path, problem):
    import json
    from dataclasses import asdict

    from trinity.poisson_record import isolated_sample

    task = make_task(*problem[:2])
    np.savez(
        tmp_path / "problem.npz",
        data=task.data.array(),
        indices=task.indices,
        indptr=task.indptr,
        rhs=task.rhs.array(),
    )
    (tmp_path / "contract.json").write_text(
        json.dumps(
            {"patches": task.patches, "rotated": patch_indices(True), "budget": asdict(task.budget)}
        )
    )
    row = isolated_sample(
        tmp_path, tmp_path / "memory", "T-fija", budget=NumericBudget(max_rss_bytes=1)
    )
    assert not row["passed"] and row["error"] == "supervisor_memory_budget"
    assert row["supervised_pid"] and row["supervisor_peak_rss_bytes"] > 1


def test_startup_confirmation_retries_transient_file_locks(monkeypatch, tmp_path):
    from pathlib import Path

    from trinity.poisson_record import await_startup_json

    attempts = []

    def temporarily_locked(self, **kwargs):
        attempts.append(self)
        if len(attempts) <= 2:
            raise PermissionError("transient sharing violation")
        return '{"token":"verified"}'

    monkeypatch.setattr(Path, "read_text", temporarily_locked)
    assert await_startup_json(tmp_path / "admission", timeout=1)["token"] == "verified"
    assert len(attempts) == 3
