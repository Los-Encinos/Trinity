"""Native residual-triggered growth on a localized variable-coefficient PDE."""

import importlib
from pathlib import Path

import numpy as np
import pytest

from trinity.poisson_scaling import stagnated
from trinity.regional_autonomy import AutonomousRegionalSolver, FlatControl


@pytest.fixture
def localized(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "experiments"))
    return importlib.import_module("run_trinity_optimization")


def test_localized_operator_and_independent_boundary_stencil(localized):
    n = 31
    k = localized.coefficient(n, "localized-bars")
    x, y, z = (np.indices(k.shape) + 1) / (n + 1) - 0.5
    support = (x + 0.25) ** 2 + y**2 + z**2 < 0.25**2
    assert set(np.unique(k)) == {1.0, 1e4}
    assert np.all(k[~support] == 1)
    matrix = localized.operator(n, "localized-bars")
    assert (matrix - matrix.T).nnz == 0
    value = np.random.default_rng(13).normal(size=n**3)
    assert value @ (matrix @ value) > 0
    np.testing.assert_allclose(
        matrix @ value,
        localized.external_stencil(value, n, "localized-bars"),
        rtol=2e-14,
        atol=1e-7,
    )


def test_native_localized_growth_and_same_work_controls(localized, tmp_path):
    # No callback injection, detector replacement, altered tolerances or reference
    # passed to a solver. The saved input is shared by all capacity policies.
    localized.prepare(tmp_path, [(31, "localized-bars")])
    directory = tmp_path / "n31-localized-bars"
    _, matrix, rhs = localized.load(directory)
    exact = np.load(directory / "reference.npy", allow_pickle=False)
    results = {}
    for policy in ("fixed", "full", "selective"):
        value, row = AutonomousRegionalSolver(
            matrix, rhs, 31, method="multilevel", policy=policy
        ).solve()
        flat, control = FlatControl(matrix, rhs, 31, method="multilevel", policy=policy).solve()
        assert np.array_equal(value, flat)
        for key in ("work", "regional_history", "activations"):
            assert row[key] == control[key]
        assert np.linalg.norm(value - exact) / np.linalg.norm(exact) <= 1e-8
        assert row["relative_residual"] <= 5e-13
        for activation in row["activations"]:
            if policy == "selective":
                history = row["regional_history"][activation["region"] - 1]
                window = [p for p in history if p[0] <= activation["iteration"]]
                assert activation["iteration"] > 0 and stagnated(window)
        results[policy] = row
    assert not results["fixed"]["activations"]
    assert len(results["full"]["activations"]) == 3
    assert 0 < len(results["selective"]["activations"]) < 3
    fixed, selective = results["fixed"], results["selective"]
    first = min(a["iteration"] for a in selective["activations"])
    for a, b in zip(fixed["regional_history"], selective["regional_history"], strict=True):
        assert [p for p in a if p[0] <= first] == [p for p in b if p[0] <= first]
    assert any(stagnated(h[: i + 1]) for h in fixed["regional_history"] for i in range(3, len(h)))
