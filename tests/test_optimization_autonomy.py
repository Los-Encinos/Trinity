"""Equivalence, numerical autonomy and geometric/lifecycle regression checks."""

from dataclasses import replace

import numpy as np
import pytest
from scipy.sparse import diags, eye
from scipy.sparse.linalg import gmres

from trinity.poisson_optimized import OptimizedRegionalPCG
from trinity.poisson_scaling import Clock, RegionalPCG
from trinity.poisson_spec import NumericArray, stencil_matrix
from trinity.regional_autonomy import (
    AutonomousRegionalSolver,
    FlatControl,
    WorldBus,
    WorldMessage,
)
from trinity.structure import verify_structure
from trinity.world_solver import ArraySpace, BoundaryState, SolveBudget, WorldSolver, fgmres


@pytest.mark.parametrize(
    "model", ["HG-fixed", "T-fixed", "HG-full", "T-full", "T-selective", "T-final"]
)
def test_optimized_bitwise_outputs_and_audit(model):
    matrix = stencil_matrix()
    rhs = matrix @ (np.sin(np.arange(343) * 0.013) + 1)
    old_value, old = RegionalPCG(matrix, rhs, 7, model).solve()
    value, row = OptimizedRegionalPCG(matrix, rhs, 7, model).solve()
    assert np.array_equal(value, old_value)
    for key in ("ledger", "work", "communication", "history", "activations"):
        assert row[key] == old[key]


def test_cache_snapshot_and_immutable_payload_buffers():
    matrix = stencil_matrix()
    rhs = matrix @ np.ones(343)
    engine = OptimizedRegionalPCG(matrix, rhs, 7, "T-fixed", copy_problem=True)
    key = engine.cache_key
    matrix.data[:] *= 2
    rhs[:] = 42
    value, _ = engine.solve()
    assert np.linalg.norm(value - 1) < 1e-8
    assert engine.cache_key == key
    modified = OptimizedRegionalPCG(matrix, rhs, 7, "T-fixed")
    assert modified.cache_key != key
    digest = engine.state_digest(value, value)
    import hashlib

    assert digest == hashlib.sha256(value.tobytes() + value.tobytes()).hexdigest()


def test_borrowed_problem_rejects_stale_cache_and_preserves_callers_flags():
    matrix, rhs = stencil_matrix(), np.ones(343)
    engine = OptimizedRegionalPCG(matrix, rhs, 7, "T-fixed")
    assert matrix.data.flags.writeable and rhs.flags.writeable
    matrix.data[0] *= 2
    with pytest.raises(ValueError, match="cached contract"):
        engine.solve()


@pytest.mark.parametrize(
    "method,policy",
    [
        ("direct", "fixed"),
        ("multilevel", "fixed"),
        ("multilevel", "full"),
        ("multilevel", "selective"),
    ],
)
def test_autonomous_same_method_control_and_external_solution(method, policy):
    matrix = stencil_matrix()
    exact = np.sin(np.arange(343) * 0.013) + 1
    rhs = matrix @ exact
    engine = AutonomousRegionalSolver(matrix, rhs, 7, method=method, policy=policy)
    value, row = engine.solve()
    control, flat = FlatControl(matrix, rhs, 7, method=method, policy=policy).solve()
    assert np.array_equal(value, control)
    assert row["work"] == flat["work"]
    assert np.linalg.norm(value - exact) / np.linalg.norm(exact) <= 1e-8
    assert row["relative_residual"] <= 1e-10
    assert row["structure_passed"]
    assert not engine.bus.pending
    assert "H>E:WORLD_RESULT" not in row["routes"]
    assert row["routes"]["H>P1:REGIONAL_RESULT"] > 0
    assert row["routes"]["L1>P1:WORLD_RESULT"] > 0
    assert row["routes"]["P1>E:WORLD_RESULT"] > 0


def test_flexible_krylov_variable_preconditioner_and_independent_scipy():
    matrix = stencil_matrix()
    exact = np.random.default_rng(42).normal(size=343)
    rhs = matrix @ exact
    value, row = fgmres(
        ArraySpace(),
        rhs,
        lambda x: matrix @ x,
        lambda x, k: x / matrix.diagonal() * (1 if k % 2 else 0.7),
    )
    independent, info = gmres(matrix, rhs, restart=20, rtol=5e-11)
    assert row["converged"] and info == 0
    assert np.linalg.norm(value - independent) / np.linalg.norm(independent) < 1e-8


def test_local_contract_revision_tamper_cancellation_and_budget():
    matrix = stencil_matrix()
    coords = np.indices((7, 7, 7)).reshape(3, -1).T
    solver = WorldSolver(matrix, coords)
    rhs = np.ones(343)
    boundary = BoundaryState.for_rhs("task", 1, rhs)
    with pytest.raises(ValueError, match="boundary"):
        solver.solve(rhs * 2, boundary)
    result = solver.solve(rhs, boundary)
    assert result.status == "converged" and result.relative_residual <= 1e-11
    with pytest.raises(ValueError, match="obsolete"):
        solver.solve(rhs, boundary)
    solver.cancel("task")
    assert solver.solve(rhs, BoundaryState.for_rhs("task", 2, rhs)).status == "cancelled"
    iterative = WorldSolver(matrix, np.zeros_like(coords), method="multilevel")
    exhausted = iterative.solve(
        np.arange(343.0),
        BoundaryState.for_rhs("other", 1, np.arange(343.0)),
        budget=SolveBudget(max_iterations=1),
    )
    assert exhausted.status == "budget_exhausted"


def test_world_bus_rejects_bypass_task_revision_duplicate_and_tampered_data():
    bus = WorldBus("task", Clock())
    bus.allow("W", "A", "B", "CONTRIBUTION")
    payload = NumericArray.pack([1.0, 2.0])
    message = WorldMessage("task:0", "task", "W", "A", "B", "CONTRIBUTION", payload, 0, "", 0)
    for changed in (
        replace(message, world_id="private"),
        replace(message, task_id="other"),
        replace(message, revision=1),
        replace(message, receiver_id="E"),
    ):
        with pytest.raises(ValueError, match="permission"):
            bus.receive(changed)
    with pytest.raises(ValueError, match="digest"):
        bus.receive(replace(message, payload=NumericArray.pack([3.0, 4.0])))
    assert np.array_equal(bus.receive(message), [1, 2])
    with pytest.raises(ValueError, match="duplicate"):
        bus.receive(message)
    with pytest.raises(ValueError, match="nonfinite"):
        bus.transfer("W", "A", "B", "CONTRIBUTION", [np.nan])
    assert not bus.pending


def test_actual_seed_geometry_reuse_budget_and_atomic_denial():
    matrix = stencil_matrix()
    engine = AutonomousRegionalSolver(matrix, np.ones(343), 7, method="multilevel")
    initial = engine.registry.state
    assert engine.activate(0, 30)
    expanded = engine.registry.state
    assert verify_structure(expanded, previous=initial).passed
    child = expanded.module("L1-H")
    envelope = expanded.module("L1")
    assert child.tier == 3 and child.generation == 1
    assert child.sphere.radius == envelope.sphere.radius / 24
    assert engine.activate(0, 40)
    assert engine.registry.state == expanded
    denied = AutonomousRegionalSolver(matrix, np.ones(343), 7, method="multilevel", max_modules=8)
    assert not denied.activate(0, 30)
    assert denied.registry.state == initial
    assert denied.work["growth_budget_denials"] == 1
    tier_denied = AutonomousRegionalSolver(matrix, np.ones(343), 7, method="multilevel", max_tier=2)
    assert not tier_denied.activate(0, 30)


def test_stagnation_policy_activates_only_after_observations():
    engine = AutonomousRegionalSolver(
        stencil_matrix(), np.ones(343), 7, method="multilevel", policy="selective"
    )
    value = engine.space.vector(np.ones(343))
    for iteration, residual in ((10, 0.95), (20, 0.92)):
        engine.checkpoint(iteration, residual, value)
    assert not engine.activations
    engine.checkpoint(30, 0.9, value)
    assert len(engine.activations) == 3
    assert all(a["iteration"] == 30 for a in engine.activations)


def test_cancellation_outer_budget_and_zero_rhs():
    engine = AutonomousRegionalSolver(stencil_matrix(), np.ones(343), 7)
    engine.cancel()
    with pytest.raises(RuntimeError, match="cancelled"):
        engine.solve()
    assert not engine.bus.pending
    engine = AutonomousRegionalSolver(
        stencil_matrix(), np.ones(343), 7, budget=SolveBudget(max_iterations=1)
    )
    with pytest.raises(RuntimeError, match="iteration budget"):
        engine.solve()
    zero, row = AutonomousRegionalSolver(stencil_matrix(), np.zeros(343), 7).solve()
    assert not zero.any() and row["relative_residual"] == 0


def test_world_rejects_nonfinite_and_nonsymmetric_operator():
    coordinates = np.zeros((3, 3), dtype=int)
    with pytest.raises(ValueError, match="operator"):
        WorldSolver(diags([1, np.nan, 1]), coordinates)
    matrix = eye(3, format="lil")
    matrix[0, 1] = 1
    with pytest.raises(ValueError, match="operator"):
        WorldSolver(matrix, coordinates)


def test_world_result_integrity_and_error_returns_through_envelopes(monkeypatch):
    engine = AutonomousRegionalSolver(stencil_matrix(), np.ones(343), 7)
    solver = engine.solvers[0]
    original = solver.solve

    def corrupt(*args, **kwargs):
        result = original(*args, **kwargs)
        return replace(result, value=NumericArray.pack(result.value.array() + 1))

    monkeypatch.setattr(solver, "solve", corrupt)
    with pytest.raises(ValueError, match="evidence"):
        engine.solve()
    assert engine.bus.routes["L1>P1:ERROR"] == 1
    assert engine.bus.routes["P1>E:ERROR"] == 1
    assert not engine.bus.pending


@pytest.fixture
def study(monkeypatch):
    import importlib.util
    from pathlib import Path

    directory = Path(__file__).resolve().parents[1] / "experiments"
    monkeypatch.syspath_prepend(str(directory))
    spec = importlib.util.spec_from_file_location(
        "optimization_study", directory / "run_trinity_optimization.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize("variant", ["high", "shifted-high"])
def test_conductive_problem_requires_both_residual_and_error(study, variant):
    n = 31
    matrix = study.operator(n, variant)
    x, y, z = (np.indices((n, n, n)) + 1) / (n + 1)
    exact = (np.sin(np.pi * x) * np.sin(2 * np.pi * y) * np.sin(3 * np.pi * z)).ravel()
    rhs = matrix @ exact
    value, row = AutonomousRegionalSolver(matrix, rhs, n, method="multilevel").solve()
    assert np.linalg.norm(value - exact) / np.linalg.norm(exact) <= 1e-8
    assert (
        np.linalg.norm(study.external_stencil(value, n, variant) - rhs) / np.linalg.norm(rhs)
        <= 1e-10
    )
    assert row["relative_residual"] <= 5e-13


def test_large_interior_seed_uses_bounded_coarse_problem(study):
    matrix = study.operator(31, "uniform")
    engine = AutonomousRegionalSolver(
        matrix, np.ones(31**3), 31, method="multilevel", policy="full"
    )
    for seed in engine.seeds.values():
        for solver in seed.solvers:
            assert solver.method == "multilevel"
            assert solver.coarse.shape[0] <= 343
    assert verify_structure(engine.registry.state, previous=engine.initial_structure).passed


def test_interior_failure_reports_through_every_immediate_envelope(monkeypatch):
    engine = AutonomousRegionalSolver(
        stencil_matrix(), np.ones(343), 7, method="multilevel", policy="full"
    )

    def fail(*args, **kwargs):
        raise RuntimeError("injected interior failure")

    monkeypatch.setattr(engine.seeds[0].solvers[0], "solve", fail)
    with pytest.raises(RuntimeError, match="interior failure"):
        engine.solve()
    assert engine.bus.routes["L1-S1>L1:ERROR"] == 1
    assert engine.bus.routes["L1>P1:ERROR"] == 1
    assert engine.bus.routes["P1>E:ERROR"] == 1
    assert not engine.bus.pending
