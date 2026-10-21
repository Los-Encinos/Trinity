"""Numerical and scheduling invariants of the sparse regional revision."""

import importlib.util
from pathlib import Path

import numpy as np
import pytest
from scipy.sparse.linalg import cg

from trinity.poisson_scaling import (
    Bus,
    Clock,
    Packet,
    RegionalPCG,
    prolongation,
    regions,
    stagnated,
    stencil,
)
from trinity.poisson_spec import stencil_matrix


@pytest.mark.parametrize("n", [7, 15, 31, 63])
def test_prolongation_nested_and_partition(n):
    p = prolongation(n)
    assert p.shape == (n**3, 343)
    assert np.max(np.diff(p.indptr)) <= 8
    assert np.all(p.data > 0)
    patches, background, count = regions(n)
    total = np.zeros(n**3)
    for indices in patches:
        total[indices] += 1 / count[indices]
    total[background] = 1
    assert np.allclose(total, 1)
    if n == 7:
        assert np.array_equal(p.toarray(), np.eye(343))


@pytest.mark.parametrize("n", [7, 15, 31, 63])
def test_actor_identities_and_geometric_work_scope(n):
    from scipy.sparse import eye

    engine = RegionalPCG(eye(n**3, format="csr"), np.ones(n**3), n, "T-fixed")
    assert set(engine.bus.actors) == {m.id for m in engine.registry.state.modules}
    points = np.indices((n, n, n)).reshape(3, -1).T / (n + 1) + 1 / (n + 1) - 0.5
    for i, indices in enumerate(engine.patches):
        sphere = engine.registry.state.module(f"L{i + 1}").sphere
        distance_squared = np.sum(
            (points[indices] - np.array(sphere.center, dtype=float)) ** 2, axis=1
        )
        assert np.max(distance_squared) <= float(sphere.radius) ** 2 + 1e-15


def test_recursive_flat_equivalence_and_galerkin():
    matrix = stencil_matrix()
    exact = np.sin(np.arange(343) * 0.013) + 1
    rhs = matrix @ exact
    for mode in ("fixed", "full"):
        flat = RegionalPCG(matrix, rhs, 7, f"HG-{mode}")
        recursive = RegionalPCG(matrix, rhs, 7, f"T-{mode}")
        a, ra = flat.solve()
        b, rb = recursive.solve()
        assert np.array_equal(a, b)
        assert ra["iterations"] == rb["iterations"]
        assert np.linalg.norm(a - exact) / np.linalg.norm(exact) < 1e-8
        assert ra["work"] == rb["work"]
        assert ra["communication"]["regional_messages"] < rb["communication"]["regional_messages"]
    coarse = RegionalPCG(matrix, rhs, 7, "T-full")
    vector = np.sin(np.arange(343))
    assert np.allclose(coarse.coarse_matrix @ vector, matrix @ vector)
    assert float(vector @ (coarse.coarse_matrix @ vector)) > 0


def test_stagnation_observed_before_activation():
    assert not stagnated([(0, 1), (10, 0.95), (20, 0.92)])
    assert stagnated([(0, 1), (10, 0.95), (20, 0.92), (30, 0.9)])
    assert not stagnated([(0, 1e-9), (10, 1e-9), (20, 1e-9), (30, 1e-9)])
    assert not stagnated([(0, 1), (10, 0.8), (20, 0.6), (30, 0.4)])


def test_permissions_and_immutable_bus():
    bus = Bus(Clock(), True, True)
    with pytest.raises(ValueError, match="permission"):
        bus.send("A", "B", "WORK", 0, np.ones(2))
    bus.allow("A", "B", "WORK")
    observed = []
    bus.actors["B"] = lambda kind, region, value: observed.append(value.array())
    value = np.ones(2)
    bus.send("A", "B", "WORK", 0, value)
    value[:] = 42
    bus.drain()
    assert np.array_equal(observed[0], [1, 1])
    assert not observed[0].flags.writeable
    assert bus.chain != bytes(32)
    with pytest.raises(ValueError, match="digest"):
        bus.send("A", "B", "WORK", 0, Packet(np.ones(2).tobytes(), bytes(32)))
    with pytest.raises(ValueError, match="nonfinite"):
        bus.send("A", "B", "WORK", 0, np.array([np.nan]))


def test_constant_operator_external_and_direct_control():
    matrix = stencil_matrix()
    rng = np.random.default_rng(41)
    value = rng.normal(size=343)
    assert np.allclose(stencil(value, 7), matrix @ value)
    exact = rng.normal(size=343)
    rhs = matrix @ exact
    solution, row = RegionalPCG(matrix, rhs, 7, "T-fixed").solve()
    conventional, info = cg(matrix, rhs, rtol=1e-11, atol=0)
    assert info == 0
    assert np.allclose(solution, conventional, atol=1e-8)
    assert row["passed"]


def test_variable_operator_and_coarse_spd():
    import sys

    directory = Path(__file__).resolve().parents[1] / "experiments"
    sys.path.insert(0, str(directory))
    try:
        spec = importlib.util.spec_from_file_location(
            "scaling_runner", directory / "run_poisson_scaling.py"
        )
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        matrix = module.operator(15, True)
    finally:
        sys.path.remove(str(directory))
    vector = np.random.default_rng(11).normal(size=15**3)
    assert np.allclose(matrix @ vector, stencil(vector, 15, True))
    assert (matrix - matrix.T).nnz == 0
    assert vector @ (matrix @ vector) > 0
    solver = RegionalPCG(matrix, matrix @ vector, 15, "T-full", True)
    coarse = np.random.default_rng(21).normal(size=343)
    prolonged = solver.prolong @ coarse
    assert np.isclose(coarse @ (solver.coarse_matrix @ coarse), prolonged @ (matrix @ prolonged))


def test_native_stagnation_activates_useful_capacity():
    import sys

    directory = Path(__file__).resolve().parents[1] / "experiments"
    sys.path.insert(0, str(directory))
    try:
        spec = importlib.util.spec_from_file_location(
            "scaling_native", directory / "run_poisson_scaling.py"
        )
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        matrix = module.operator(31, "high")
        exact = module.manufactured(31)
    finally:
        sys.path.remove(str(directory))
    rhs = matrix @ exact
    value, fixed = RegionalPCG(matrix, rhs, 31, "T-fixed", "high").solve()
    adaptive, selective = RegionalPCG(matrix, rhs, 31, "T-selective", "high").solve()
    assert 70 in fixed["eligible_iterations"]
    assert selective["activations"] == [{"iteration": 70, "coarse_unknowns": 343}]
    assert selective["work"]["coarse_solves"] > 0
    assert selective["iterations"] < fixed["iterations"]
    assert np.linalg.norm(value - exact) / np.linalg.norm(exact) <= 1e-8
    assert np.linalg.norm(adaptive - exact) / np.linalg.norm(exact) <= 1e-8
