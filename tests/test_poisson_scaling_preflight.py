"""Independent identities and rejection gates for the preparatory scaling analysis."""

import runpy
from pathlib import Path

import numpy as np
import pytest

PILOT = runpy.run_path(
    str(Path(__file__).resolve().parents[1] / "experiments/assess_poisson_scaling.py")
)


def test_small_operator_and_reference_agree_with_archived_protocol():
    from trinity.poisson_verify import reference_problem

    matrix, rhs, exact = reference_problem()
    candidate = PILOT["sparse_operator"](7)
    assert (candidate != matrix).nnz == 0
    np.testing.assert_allclose(PILOT["manufactured"](7), exact, atol=1e-14, rtol=1e-14)
    np.testing.assert_allclose(PILOT["apply_stencil"](exact, 7), rhs, atol=1e-12, rtol=1e-12)


@pytest.mark.parametrize("n", (7, 15, 31, 63))
def test_stencil_matches_analytic_dirichlet_eigenmode(n):
    line = np.sin(np.arange(1, n + 1) * np.pi / (n + 1))
    mode = (line[:, None, None] * line[None, :, None] * line[None, None, :]).ravel()
    eigenvalue = 6 * (n + 1) ** 2 * (1 - np.cos(np.pi / (n + 1)))
    np.testing.assert_allclose(
        PILOT["apply_stencil"](mode, n), eigenvalue * mode, atol=2e-11, rtol=2e-11
    )


def test_memory_bounds_do_not_allocate_the_dense_matrix():
    small = PILOT["memory_bounds"](7)
    large = PILOT["memory_bounds"](63)
    assert small["patch_sizes"] == [271] * 3
    assert large["global_dense_bytes"] == 8 * 250047**2
    assert large["v03_dense_allocation_blocked"]
    assert PILOT["memory_bounds"](31)["v03_dense_allocation_blocked"]
    with pytest.raises(ValueError):
        PILOT["memory_bounds"](1000)


def test_stagnation_requires_three_real_consecutive_blocks():
    history = [{"iteration": 10 * k, "residual_relative": 0.98**k} for k in range(5)]
    assert PILOT["stalled_history"](history) == [30, 40]
    assert not PILOT["stalled_history"](
        [{"iteration": 10 * k, "residual_relative": 0.5**k} for k in range(5)]
    )
    assert not PILOT["stalled_history"](
        [{"iteration": 10 * k, "residual_relative": 1e-12} for k in range(5)]
    )
