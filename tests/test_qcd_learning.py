"""Independent numerical checks for learning, frozen evaluation and data splits."""

import inspect

import numpy as np
import pytest

from trinity.qcd.learning_experiments import classification_metrics, jobs, make_dataset
from trinity.qcd.training import (
    ModelSpec,
    evaluate_model,
    fit_model,
    initial_parameters,
    loss_gradient,
    mlp_predict,
    participation_and_jacobian,
    stable_seed,
)


@pytest.mark.parametrize("policy", ["C0", "C1", "C2", "C3"])
@pytest.mark.parametrize("executor", ["coherent", "mixture", "flat", "scalar"])
@pytest.mark.parametrize("objective", ["utility", "classification"])
def test_analytic_gradients_match_central_differences(policy, executor, objective):
    x = np.array([0.2, 0.5, 0.9, 1.2])
    y = np.array([0, 1, 0, 1])
    theta = initial_parameters(749, "random")
    spec = ModelSpec(policy=policy, executor=executor, tau=0.7, epsilon=0.03)
    _, analytic = loss_gradient(theta, x, y, spec, objective=objective)
    numeric = np.zeros_like(theta)
    for k in range(len(theta)):
        delta = np.eye(12)[k] * 1e-6
        plus = loss_gradient(theta + delta, x, y, spec, objective=objective)[0]
        minus = loss_gradient(theta - delta, x, y, spec, objective=objective)[0]
        numeric[k] = (plus - minus) / 2e-6
    np.testing.assert_allclose(analytic, numeric, rtol=2e-5, atol=2e-9)


def test_flat_and_scalar_are_equivalent_to_batch_select():
    theta = initial_parameters(21, "random")
    x = np.linspace(0, np.pi / 2, 23)
    reference = evaluate_model(theta, x, ModelSpec())
    for executor in ("flat", "scalar"):
        np.testing.assert_allclose(
            evaluate_model(theta, x, ModelSpec(executor=executor)), reference, atol=1e-14
        )


def test_discarded_control_mixture_has_zero_phase_gradient():
    theta = initial_parameters(13, "random")
    x = np.array([0.3, 0.8])
    prediction, grad = evaluate_model(
        theta, x, ModelSpec(executor="mixture"), objective="utility", jacobian=True
    )
    np.testing.assert_allclose(prediction, 1 / 3, atol=1e-14)
    np.testing.assert_allclose(grad, 0, atol=1e-14)


def test_data_generation_reproduces_actual_values_and_ood_ranges():
    first, seeds = make_dataset("P2", "beta", 4)
    second, other_seeds = make_dataset("P2", "beta", 4)
    assert seeds == other_seeds and len(set(seeds.values())) == 4
    for name in first:
        np.testing.assert_array_equal(first[name], second[name])
    x = first["ood_x"]
    assert np.all(
        ((x >= np.pi / 24) & (x < np.pi / 12)) | ((x > 5 * np.pi / 12) & (x <= 11 * np.pi / 24))
    )
    assert first["train_x"].shape == (32,)
    assert first["validation_x"].shape == (16,)
    assert first["test_x"].shape == (128,)
    assert stable_seed("a", 1) != stable_seed("a", 2)


def test_fit_never_accepts_test_data_and_frozen_evaluation_cannot_update():
    assert "test" not in " ".join(inspect.signature(fit_model).parameters)
    data, _ = make_dataset("P2", "beta", 0)
    spec = ModelSpec()
    fit = fit_model(
        data["train_x"],
        data["train_y"],
        data["validation_x"],
        data["validation_y"],
        spec,
        seed=18,
        updates=20,
    )
    before = fit["parameters"].copy()
    evaluate_model(before, data["test_x"], spec)
    evaluate_model(before, data["ood_x"], spec)
    np.testing.assert_array_equal(before, fit["parameters"])
    assert fit["selected_step"] in (0, 10, 20)
    assert fit["parameter_steps"].shape == fit["gradient_steps"].shape == (21, 12)
    checkpoints = [r for r in fit["trace"] if r["validation_loss"] is not None]
    selected = min(checkpoints, key=lambda r: r["validation_loss"])
    assert selected["step"] == fit["selected_step"]


def test_fixed_arms_keep_parameters_and_classical_mlp_gradient():
    data, _ = make_dataset("P2", "xor", 0)
    fit = fit_model(
        data["train_x"],
        data["train_y"],
        data["validation_x"],
        data["validation_y"],
        ModelSpec(family="xor", learning="fixed"),
        seed=4,
        updates=12,
    )
    np.testing.assert_array_equal(fit["parameter_steps"][0], fit["final_parameters"])
    theta = np.random.default_rng(9).normal(0, 0.1, 13)
    x = data["train_x"][:3]
    _, jac = mlp_predict(theta, x, jacobian=True)
    for k in range(13):
        delta = np.eye(13)[k] * 1e-6
        numeric = (mlp_predict(theta + delta, x) - mlp_predict(theta - delta, x)) / 2e-6
        np.testing.assert_allclose(jac[:, k], numeric, atol=1e-9)


def test_metrics_and_jobs_retain_independent_units_and_full_defaults():
    metrics = classification_metrics(np.array([0.2, 0.7]), np.array([0, 1]))
    assert metrics["brier"] == pytest.approx(0.065)
    assert metrics["balanced_accuracy"] == 1
    full = jobs()
    assert len({j["job_id"] for j in full}) == len(full)
    training = [child for j in full if j["kind"] == "batch" for child in j["children"]]
    assert {j["dataset"] for j in training} == set(range(10))
    assert {j["initialization"] for j in training} == set(range(5))
    assert all(j["updates"] == 500 for j in training)
    assert {j["family"] for j in training if j["problem_id"] == "P2"} == {"beta", "xor"}


def test_nested_campaign_configuration_and_scan_ranges():
    configured = jobs(
        {
            "master_seed": 917,
            "p1": {"beta_points": 3, "phase_points": 5, "shots": [128]},
            "p2": {"datasets": 2, "initializations": 1, "updates": 10},
        }
    )
    scans = [j for j in configured if j["kind"] == "scan"]
    assert len(scans) == 3
    assert scans[0]["beta"] == pytest.approx(np.pi / 12)
    assert scans[-1]["beta"] == pytest.approx(5 * np.pi / 12)
    assert all(j["shots"] == [128] and j["phase_points"] == 5 for j in scans)
    assert all(j["master_seed"] == 917 for j in configured)
    learned = [child for j in configured if j["kind"] == "batch" for child in j["children"]]
    assert len(learned) == 94
    assert all(j["updates"] == 10 and j["initialization"] == 0 for j in learned)
    data1, _ = make_dataset("P2", "beta", 0, master_seed=1)
    data2, _ = make_dataset("P2", "beta", 0, master_seed=2)
    assert not np.array_equal(data1["train_x"], data2["train_x"])


@pytest.mark.parametrize("policy", ["C0", "C1", "C2", "C3"])
def test_batch_participation_agrees_with_formal_core(policy):
    from trinity.qcd.relevance import participation

    raw = np.array([[0.2, -0.5, 0.7, -0.2]])
    spec = ModelSpec(policy=policy, epsilon=0.03, tau=0.7)
    weights, _ = participation_and_jacobian(raw, spec)
    scores = np.array([0, raw[0, 0], raw[0, 1]])
    prior = np.array([0.25, 0.25, 0.5])
    if policy == "C0":
        scores = np.logaddexp(0, scores + np.log(np.expm1(prior)))
    reference = participation(
        scores, [True] * 3, profile=policy, epsilon=0.03, tau=0.7, prior=prior
    )
    np.testing.assert_allclose(weights[0], reference.weights, atol=1e-14)


def test_batch_readout_matches_independent_core_all_families():
    from trinity.qcd.learning_experiments import validate_core

    for family in ("beta", "xor"):
        data, _ = make_dataset("P2", family, 0)
        for executor in ("coherent", "mixture", "flat", "scalar", "selection"):
            error = validate_core(
                initial_parameters(24, "random"),
                data["validation_x"],
                ModelSpec(family=family, executor=executor),
                "classification",
            )
            assert error < 1e-12
