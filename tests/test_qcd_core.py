"""Finite formal conformance, with expected values independent of the executor."""

from dataclasses import FrozenInstanceError, replace

import numpy as np
import pytest

from trinity.qcd.catalog import (
    Operation,
    OperationalReference,
    OperationCatalog,
    execute_plan,
    make_plan,
    plan_operations,
    validate_plan,
)
from trinity.qcd.contracts import ParameterUpdate, QCDValidationError, QuantumSignature
from trinity.qcd.geometry import (
    Module,
    Sphere,
    World,
    WorldRegistry,
    certify_containment,
    r1_child,
    region_areas,
    region_index,
    transform_direction,
)
from trinity.qcd.quantum import (
    a1_operations,
    amplitudes,
    apply_instrument,
    circuit_matrix,
    classical_selection,
    control_instrument,
    density_matrix,
    effective_observable,
    execute,
    execute_density,
    execute_state,
    expected_cost_per_success,
    extend_identity,
    fourier,
    lcu_branch,
    marker_probability,
    measure,
    mixture,
    partial_trace,
    participation_gradients,
    povm,
    preparation_matrix,
    sample_shots,
    shared_generator,
    unitary,
    validate_refinement,
)
from trinity.qcd.relevance import (
    allocate_masses,
    angular_masses,
    integrate_hemispheres,
    participation,
    split_alias,
    tangential_gradient,
)


def test_geometry_frame_regions_and_r1_containment():
    rotation = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1]])
    a = Sphere("A", [0, 0, 0], 1, rotation)
    b = Sphere("B", [1, 0, 0], 1)
    child = r1_child(a, b, "H")
    np.testing.assert_allclose(child.center, [0.5, 0, 0], atol=1e-12)
    assert child.radius == 0.25
    assert certify_containment(child, (a, b)) == (0.25, 0.25)
    np.testing.assert_allclose(a.surface_point([1, 0, 0]), [0, 1, 0], atol=1e-12)
    np.testing.assert_allclose(a.direction_to(b), [0, -1, 0], atol=1e-12)
    np.testing.assert_allclose(transform_direction([1, 0, 0], a, b), [0, 1, 0])
    assert region_index([0, -1, 0]) == 0
    assert region_index([-1, 0, 0], 4) == 1
    assert region_index(np.array([-1, -1, -1]) / np.sqrt(3), 8) == 7
    np.testing.assert_allclose(region_areas(8).sum(), 4 * np.pi)


def test_geometry_identity_degeneracies_and_group_witness():
    a = Sphere("a", [0, 0, 0], 1)
    same = Sphere("same", [0, 0, 0], 1)
    with pytest.raises(QCDValidationError, match="semantic"):
        a.direction_to(same)
    np.testing.assert_equal(a.direction_to(same, [1, 0, 0]), [1, 0, 0])
    for b in (same, Sphere("tangent", [2, 0, 0], 1), Sphere("unequal", [1, 0, 0], 2)):
        with pytest.raises(QCDValidationError):
            r1_child(a, b, "child")
    with pytest.raises(QCDValidationError):
        Sphere("bad", [0, 0, 0], 1, np.diag([-1, 1, 1]))
    with pytest.raises(QCDValidationError):
        Sphere("bad", [np.nan, 0, 0], 1)
    with pytest.raises(QCDValidationError):
        Sphere("bad", [0, 0, 0], 0)
    child = Sphere("h", [0.5, 0, 0], 0.25)
    with pytest.raises(QCDValidationError, match="every progenitor"):
        certify_containment(child, (a, Sphere("third", [-1, 0, 0], 1)))


def _registry():
    a, b = Sphere("A", [0, 0, 0], 1), Sphere("B", [1, 0, 0], 1)
    spheres = (
        Sphere("root", [0.5, 0, 0], 2),
        a,
        b,
        r1_child(a, b, "H"),
        Sphere("inner", [0.2, 0, 0], 0.1),
    )
    modules = (
        Module("root", None, 0),
        Module("A", "w0", 1),
        Module("B", "w0", 1),
        Module("H", "w0", 1, generation=1, parents=("A", "B")),
        Module("inner", "wa", 2),
    )
    return WorldRegistry(spheres, modules, (World("w0", "root"), World("wa", "A")))


def test_world_membership_is_explicit_and_routes_cannot_bypass_hosts():
    registry = _registry()
    assert registry.module("H").tier == 1 and registry.module("H").generation == 1
    assert registry.required_route("B", "inner") == ("A",)
    assert registry.required_route("inner", "B") == ("A",)
    assert registry.required_route("A", "B") == ()
    with pytest.raises(QCDValidationError, match="boundary"):
        registry.validate_route("B", "inner", ())
    modules = tuple(replace(m, tier=2) if m.id == "H" else m for m in registry.modules)
    with pytest.raises(QCDValidationError, match="Tier"):
        replace(registry, modules=modules)
    with pytest.raises(QCDValidationError, match="duplicate"):
        replace(registry, spheres=registry.spheres + (registry.spheres[0],))
    with pytest.raises(ValueError):
        registry.spheres[0].center.setflags(write=True)


def _catalog(registry, expires_at=None):
    operation = Operation("op", "B", 1, np.eye(2), QuantumSignature(2))
    ref = OperationalReference(
        "ref",
        "A",
        "B",
        "op",
        1,
        0,
        registry.snapshot_hash,
        mediator_id="H",
        permissions=("invoke",),
        expires_at=expires_at,
    )
    return OperationCatalog((operation,), (ref,), version=3)


def test_catalog_authorization_versions_frozen_plans_and_late_revocation():
    registry = _registry()
    catalog = _catalog(registry, expires_at=5)
    assert not catalog.eligibility(registry).eligible[0]
    allowed = catalog.eligibility(registry, ("invoke",), 0)
    dist = participation([1], allowed.eligible, "C0")
    phases = np.zeros(1)
    plan = make_plan(catalog, registry, dist, phases, "episode", permissions=("invoke",))
    original_hash = plan.plan_hash
    phases[0] = 42
    assert plan.phases[0] == 0 and plan.plan_hash == original_hash
    with pytest.raises(ValueError):
        plan.phases.setflags(write=True)
    with pytest.raises(FrozenInstanceError):
        plan.seed = 8
    validate_plan(plan, catalog, registry, permissions=("invoke",), now=4)
    np.testing.assert_equal(plan_operations(plan, catalog), [np.eye(2)])
    with pytest.raises(QCDValidationError, match="expired"):
        validate_plan(plan, catalog, registry, permissions=("invoke",), now=5)
    revoked = replace(catalog, references=(replace(catalog.references[0], revoked=True),))
    with pytest.raises(QCDValidationError, match="catalog"):
        validate_plan(plan, revoked, registry, permissions=("invoke",))
    assert plan.plan_hash == original_hash  # revocation cannot rewrite a frozen episode.
    changed = replace(catalog, operations=(replace(catalog.operations[0], version=2),))
    assert not changed.eligibility(registry, ("invoke",)).eligible[0]
    bad_route = replace(catalog.references[0], route=("root",))
    assert not replace(catalog, references=(bad_route,)).eligibility(registry).eligible[0]
    ParameterUpdate("b", 1, 3, [1]).validate_base(1, 3)
    with pytest.raises(QCDValidationError, match="stale"):
        ParameterUpdate("b", 1, 3, [1]).validate_base(2, 3)


@pytest.mark.parametrize("profile", ["C0", "C1", "C2", "C3"])
def test_participation_mask_scale_and_empty_support(profile):
    result = participation([1, 1000, 2], [1, 0, 1], profile, prior=[2, 3, 1], epsilon=0.1)
    assert result.weights[1] == 0
    assert abs(result.weights.sum() - 1) <= 1e-12
    assert not result.abstain
    empty = participation([0, 0], [0, 0], profile)
    assert empty.abstain and empty.weights.sum() == 0
    with pytest.raises(ValueError):
        result.weights[0] = 8


def test_participation_fallbacks_numerical_stability_and_rejected_inputs():
    assert participation([0, 0], [1, 1], "C0").fallback == "zero_eligible_mass_uniform"
    assert participation([5, 6], [1, 1], "C2", prior=[0, 0]).fallback
    np.testing.assert_allclose(participation([1e308, 1e308], [1, 1], "C0").weights, [0.5, 0.5])
    np.testing.assert_allclose(participation([1e308, -1e308], [1, 1]).weights, [1, 0])
    np.testing.assert_allclose(
        participation([1, 2], [1, 1], "C0").weights,
        participation([10, 20], [1, 1], "C0").weights,
    )
    np.testing.assert_allclose(
        participation([2, 3], [1, 1]).weights,
        participation([2002, 2003], [1, 1]).weights,
    )
    for scores, eligible, options in (
        ([1, np.nan], [1, 0], {}),
        ([-1, 1], [1, 1], {"profile": "C0"}),
        ([1, 2], [1, 2], {}),
        ([1, 2], [1], {}),
        ([1, 2], [1, 1], {"tau": 0}),
        ([1, 2], [1, 1], {"epsilon": 1}),
        ([1, 2], [1, 1], {"prior": [1, -1]}),
    ):
        with pytest.raises(QCDValidationError):
            participation(scores, eligible, **options)


def test_angular_integration_and_alias_mass_do_not_duplicate_area():
    np.testing.assert_allclose(integrate_hemispheres(lambda u: 1 + u[0]), [3 * np.pi, np.pi])
    masses = angular_masses([1, 2], [2 * np.pi, 2 * np.pi])
    np.testing.assert_allclose(masses, [2 * np.pi, 4 * np.pi])
    allocated = allocate_masses(masses, [[0.3, 0], [0.7, 0], [0, 1]])
    assert abs(allocated.sum() - masses.sum()) < 1e-12
    np.testing.assert_equal(split_alias(10, [0.25, 0.75]), [2.5, 7.5])
    np.testing.assert_equal(tangential_gradient([1, 0, 0], [4, 2, 3]), [0, 2, 3])
    with pytest.raises(QCDValidationError, match="sum"):
        allocate_masses([1], [[1], [1]])


@pytest.mark.parametrize("beta", np.linspace(np.pi / 12, 5 * np.pi / 12, 7))
def test_a1_spectral_oracle_optimum_destruction_and_fixed_labels(beta):
    c, s = np.cos(beta), np.sin(beta)
    gram = np.array([[1, 0, c], [0, 1, s], [c, s, 1]])
    np.testing.assert_allclose(np.linalg.eigvalsh(gram), [0, 1, 2], atol=1e-10)
    weights = [c * c / 2, s * s / 2, 0.5]
    operations = a1_operations(beta)
    result = execute(operations, weights, [0, 0, 0])
    assert result.shape == (3, 2)
    assert abs(result[0].sum() - 2 / 3) <= 1e-10
    assert execute(operations, weights, [0, 0, np.pi])[0].sum() <= 1e-10
    assert abs(execute(operations, [1, 0, 0], [0, 0, 0])[0].sum() - 1 / 3) <= 1e-10
    mixture_probs = execute(operations, weights, [0, 0.7, 2], dephasing=1)
    np.testing.assert_allclose(mixture_probs.sum(axis=1), [1 / 3] * 3, atol=1e-10)


def test_encoded_preparation_padding_and_two_tier_composition():
    operations = a1_operations(np.pi / 4)
    weights, phases = [0.2, 0.3, 0.5], [0, 0.6, -0.8]
    matrix = circuit_matrix(operations, weights, phases, encoded_dimension=8)
    assert np.linalg.norm(matrix.conj().T @ matrix - np.eye(8), 2) <= 1e-10
    np.testing.assert_equal(matrix[6:, 6:], np.eye(2))
    np.testing.assert_equal(matrix[:6, 6:], np.zeros((6, 2)))
    initial = np.zeros(8)
    initial[0] = 1
    np.testing.assert_allclose(
        (matrix @ initial)[:6], execute_state(operations, weights, phases).ravel()
    )
    for fixed in ([1, 0, 0], [0, 1, 0], [0, 0, 1]):
        np.testing.assert_allclose(preparation_matrix(fixed)[:, 0], np.sqrt(fixed), atol=1e-10)
    z, x = np.diag([1, -1]), np.array([[0, 1], [1, 0]])
    composed = x @ z
    np.testing.assert_equal(composed @ [1, 0], [0, 1])
    np.testing.assert_allclose(unitary(composed), composed)
    with pytest.raises(QCDValidationError):
        extend_identity(composed, 1)


def test_partial_trace_phase_blind_data_and_mixed_input():
    ops = a1_operations(0.4)
    weights = [0.2, 0.3, 0.5]
    sigma = np.array([[0.6, 0.1j], [-0.1j, 0.4]])
    expected = mixture(ops, weights, sigma)
    for phases in ([0, 0, 0], [1, 2, -2]):
        output = execute_density(ops, weights, phases, data=sigma)
        np.testing.assert_allclose(partial_trace(output, [3, 2], [1]), expected, atol=1e-10)
        np.testing.assert_allclose(partial_trace(output, [3, 2], []), [[1]], atol=1e-10)
    phases = [0, 0.5, -0.9]
    a = execute_state(ops, weights, phases).ravel()
    np.testing.assert_allclose(execute_density(ops, weights, phases), np.outer(a, a.conj()))


def test_povm_instrument_and_independent_quadratic_observable():
    ops = a1_operations(0.6)
    weights, phases = [0.2, 0.3, 0.5], [0, 0.3, -0.7]
    effect = np.diag([0, 1, 1, 0, 0, 1])
    matrix = effective_observable(ops, [1, 0], fourier(3), effect)
    alpha = amplitudes(weights, phases)
    joint = execute(ops, weights, phases)
    assert abs(np.vdot(alpha, matrix @ alpha).real - joint.ravel()[[1, 2, 5]].sum()) <= 1e-10
    state = execute_density(ops, weights, phases)
    np.testing.assert_allclose(measure(state, [effect, np.eye(6) - effect]).sum(), 1)
    kraus = control_instrument(ops, weights, phases)
    probabilities, poststates = apply_instrument([1, 0], [(k,) for k in kraus])
    np.testing.assert_allclose(probabilities, joint.sum(axis=1), atol=1e-10)
    assert all(abs(np.trace(state) - 1) < 1e-10 for state in poststates)
    zero_probs, zero_states = apply_instrument([1, 0], [([np.zeros((2, 2))]), ([np.eye(2)])])
    assert zero_probs[0] == 0 and zero_states[0] is None
    with pytest.raises(QCDValidationError):
        povm([np.eye(2), np.eye(2)])
    with pytest.raises(QCDValidationError):
        density_matrix([[1, 0], [0, -1]])
    with pytest.raises(QCDValidationError):
        execute([np.eye(2) * 2], [1], [0])
    with pytest.raises(QCDValidationError):
        execute([np.eye(2)], [1], [0], data=[2, 0])


def test_marker_overlap_lcu_and_shared_generator_contracts():
    assert abs(marker_probability(np.pi / 2, 1j / 2) - 0.25) <= 1e-10
    assert marker_probability(0.8, 0) == 0.5
    assert abs(marker_probability(np.pi, 1)) <= 1e-10
    identity, x = a1_operations(0.5)[:2]
    branch, probability, conditional = lcu_branch([identity, x], [1, 1])
    np.testing.assert_allclose(branch, (identity + x) / 2)
    assert abs(probability - 0.5) <= 1e-10
    np.testing.assert_allclose(conditional, [[0.5, 0.5], [0.5, 0.5]])
    _, probability, state = lcu_branch([identity, identity], [1, -1])
    assert probability == 0 and state is None
    assert np.isinf(expected_cost_per_success(1, 0))
    assert expected_cost_per_success(2, 0.5) == 4
    np.testing.assert_allclose(shared_generator([x], [1], np.pi / 2), -1j * x, atol=1e-10)


def test_contextual_memory_phase_compensation_without_claiming_h_advantage():
    beta = 0.7
    weights = [np.cos(beta) ** 2 / 2, np.sin(beta) ** 2 / 2, 0.5]
    rewards = [execute(a1_operations(beta, q), weights, [0, 0, 0])[0].sum() for q in (0, 1)]
    assert abs(np.mean(rewards) - 1 / 3) <= 1e-10
    for q in (0, 1):
        assert (
            abs(execute(a1_operations(beta, q), weights, [0, 0, -np.pi * q])[0].sum() - 2 / 3)
            < 1e-10
        )


def test_refinement_equivalence_and_mass_only_counterexample():
    embed = np.array([[1], [1]]) / np.sqrt(2)
    validate_refinement(embed, [[1]], np.eye(2), [[[1]]], [np.eye(2)])
    old = np.array([[1]])
    fine = embed @ old @ embed.T
    np.testing.assert_allclose(measure(fine, [np.eye(2)]), measure(old, [[[1]]]))
    same = np.array([[[1]], [[1]]], complex)
    assert abs(execute(same, [0.5, 0.5], [0, 0])[0, 0] - 1) < 1e-10
    assert execute(same, [0.5, 0.5], [0, np.pi])[0, 0] < 1e-10
    with pytest.raises(QCDValidationError, match="intertwine"):
        validate_refinement(embed, [[1]], np.diag([1, -1]), [[[1]]], [np.eye(2)])


@pytest.mark.parametrize("epsilon", [0, 0.1, 0.4])
def test_full_logit_phase_gradient_chain_and_gauge_invariances(epsilon):
    scores, phases, prior, tau = (
        np.array([0.2, -0.6, 0.8]),
        np.array([0, 0.3, -0.7]),
        [0.2, 0.5, 0.3],
        0.8,
    )
    beta = 0.6
    c, s = np.cos(beta), np.sin(beta)
    observable = np.array([[1, 0, c], [0, 1, s], [c, s, 1]]) / 3
    base = participation(scores, [1] * 3, tau=tau).weights
    gs, gp = participation_gradients(observable, base, phases, tau, epsilon, prior)

    def reward(score, phase):
        weights = participation(score, [1] * 3, tau=tau, epsilon=epsilon, prior=prior).weights
        alpha = np.sqrt(weights) * np.exp(1j * phase)
        return np.vdot(alpha, observable @ alpha).real

    for step in (1e-4, 1e-5, 1e-6):
        numerical_s, numerical_p = [], []
        for axis in np.eye(3):
            numerical_s.append(
                (reward(scores + step * axis, phases) - reward(scores - step * axis, phases))
                / (2 * step)
            )
            numerical_p.append(
                (reward(scores, phases + step * axis) - reward(scores, phases - step * axis))
                / (2 * step)
            )
        np.testing.assert_allclose(gs, numerical_s, rtol=1e-6, atol=1e-6)
        np.testing.assert_allclose(gp, numerical_p, rtol=1e-6, atol=1e-6)
    assert abs(gs.sum()) <= 1e-10 and abs(gp.sum()) <= 1e-10
    assert abs(reward(scores, phases + 0.2) - reward(scores, phases)) <= 1e-10
    with pytest.raises(QCDValidationError, match="interior"):
        participation_gradients(observable, [1, 0, 0], phases)


def test_sampled_execution_records_all_outcomes_and_observed_action_ids():
    probs = execute(a1_operations(0.5), [0.2, 0.3, 0.5], [0, 0, 0])
    first, replay = sample_shots(probs, 1000, 42), sample_shots(probs, 1000, 42)
    np.testing.assert_equal(first.counts, replay.counts)
    assert first.shots == first.counts.sum() == 1000
    selected = classical_selection(a1_operations(0.5), [0, 1, 0], 20, 42)
    assert selected.counts[1, 1] == 20 and selected.counts.sum() == 20


def test_plan_freezes_data_measurement_and_rejects_serialized_identity_mismatches():
    registry = _registry()
    catalog = _catalog(registry)
    distribution = participation([1], [1], "C0")
    data = np.array([0.0, 1.0])
    effects = np.array([np.diag([1, 0]), np.diag([0, 1])], dtype=float)
    plan = make_plan(
        catalog,
        registry,
        distribution,
        [0],
        "frozen-input",
        permissions=("invoke",),
        data_state=data,
        measurement_effects=effects,
    )
    data[:] = [1, 0]
    effects[:] = 0
    outcome = execute_plan(plan, catalog, registry, permissions=("invoke",))
    np.testing.assert_equal(outcome.probabilities, [0, 1])
    assert outcome.shots is None and outcome.evaluation_count == 1
    bad_labels = replace(plan.eligibility, reference_ids=("foreign",))
    with pytest.raises(QCDValidationError, match="labels"):
        validate_plan(
            replace(plan, eligibility=bad_labels), catalog, registry, permissions=("invoke",)
        )
    with pytest.raises(QCDValidationError, match="versions"):
        validate_plan(
            replace(plan, operation_versions=(2,)), catalog, registry, permissions=("invoke",)
        )


def test_each_cross_world_boundary_requires_its_own_authorization():
    registry = _registry()
    operation = Operation("interior-op", "inner", 1, np.eye(2), QuantumSignature(2))
    reference = OperationalReference(
        "interior-ref",
        "B",
        "inner",
        "interior-op",
        1,
        0,
        registry.snapshot_hash,
        route=("A",),
    )
    catalog = OperationCatalog((operation,), (reference,))
    assert not catalog.eligibility(registry).eligible[0]
    assert catalog.eligibility(registry, ("boundary:A",)).eligible[0]


def test_real_contract_fields_do_not_silently_discard_imaginary_components():
    with pytest.raises(QCDValidationError):
        participation(np.array([1j, 0]), [1, 1])
    with pytest.raises(QCDValidationError):
        amplitudes([1], np.array([1j]))
    with pytest.raises(QCDValidationError):
        Sphere("imaginary", np.array([1j, 0, 0]), 1)


def test_general_catalog_and_mixed_data_against_scalar_kraus_contraction():
    rng = np.random.default_rng(90210)
    operations = np.stack(
        [np.linalg.qr(rng.normal(size=(3, 3)) + 1j * rng.normal(size=(3, 3)))[0] for _ in range(4)]
    )
    weights = rng.dirichlet(np.ones(4))
    phases = rng.uniform(-np.pi, np.pi, 4)
    factor = rng.normal(size=(3, 3)) + 1j * rng.normal(size=(3, 3))
    sigma = factor @ factor.conj().T
    sigma /= np.trace(sigma)
    expected = np.empty((4, 3))
    for output_label in range(4):
        branch = sum(
            np.sqrt(weights[a])
            * np.exp(1j * (phases[a] - 2 * np.pi * a * output_label / 4))
            * operations[a]
            / 2
            for a in range(4)
        )
        for data_label in range(3):
            expected[output_label, data_label] = (
                branch[data_label] @ sigma @ branch[data_label].conj()
            ).real
    np.testing.assert_allclose(execute(operations, weights, phases, sigma), expected, atol=1e-10)
