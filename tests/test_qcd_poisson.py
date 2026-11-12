import numpy as np
import pytest

from trinity.qcd.poisson_experiments import (
    ARMS,
    RegionalPreconditioner,
    external_stencil,
    manufactured,
    matrix,
    partition,
    run_job,
    structural_certificate,
)


def test_independent_stencil_and_spd():
    rng = np.random.default_rng(9)
    a = matrix(5)
    v = rng.normal(size=125)
    np.testing.assert_allclose(a @ v, external_stencil(v, 5), atol=1e-12)
    assert np.linalg.eigvalsh(a.toarray()).min() > 0


def test_regions_conserve_and_have_positive_common_witness():
    patches, background, count = partition(7)
    total = np.zeros(343)
    for indices in [*patches, background]:
        total[indices] += 1 / count[indices]
    np.testing.assert_allclose(total, 1, atol=1e-15)
    assert min(structural_certificate()["containment_margins"]) > 0


def test_flat_and_h_have_same_numerical_operator(tmp_path):
    rhs, _ = manufactured(7, "localized")
    results = {}
    for arm in ARMS:
        path = tmp_path / arm
        path.mkdir()
        pre = RegionalPreconditioner(matrix(7), 7, arm, path)
        results[arm] = pre.apply(rhs)
        if arm.startswith("h_"):
            with pytest.raises(ValueError, match="UNAUTHORIZED_ROUTE"):
                pre.send("P0", "P1", np.ones(1), [0])
        pre.close()
    for arm in ("flat_diag", "geometry_diag", "h_diag"):
        np.testing.assert_allclose(results[arm], results["jacobi"], rtol=1e-14)
    np.testing.assert_allclose(results["h_coarse"], results["flat_coarse"], rtol=1e-14)


@pytest.mark.parametrize("arm", ARMS)
def test_p5_accuracy_and_saved_evidence(tmp_path, arm):
    row = run_job(
        {
            "n": 7,
            "family": "localized",
            "arm": arm,
            "repetition": 0,
            "problem_id": "P5",
            "job_id": "test",
        },
        tmp_path,
    )
    assert row["validity_status"] == "pass"
    assert row["quality_primary"] < 1e-10
    assert row["error_relative"] < 1e-8
    assert (tmp_path / "input.npz").exists()


def test_continuous_error_is_not_discrete_solver_error(tmp_path):
    errors = []
    for n in (7, 15, 31):
        row = run_job(
            {"n": n, "family": "continuous", "arm": "jacobi", "repetition": 0}, tmp_path / str(n)
        )
        errors.append(row["error_relative"])
        assert not row["discretization_error_is_solver_error"]
    assert 3.9 < errors[0] / errors[1] < 4.2
    assert 3.9 < errors[1] / errors[2] < 4.2
