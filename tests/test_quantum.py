"""Oráculos analíticos y contraste independiente con QuTiP."""

from dataclasses import replace

import numpy as np
import pytest
import qutip

from trinity import (
    TABLE_DISTANCES,
    ModelCase,
    PairTerm,
    PauliOperation,
    commutator,
    compose,
    density,
    entropy,
    evaluate,
    evolve,
    expectation,
    intersect_pair,
    overlap_fraction,
    partial_trace,
    three_qubit_case,
    two_qubit_case,
)
from trinity._validation import ATOL, ENTROPY_ATOL, RTOL
from trinity.operations import validate_density, validate_state


def assert_consistent(result):
    errors = result.errors
    assert errors.composition_unitarity < ATOL
    assert errors.normalization < ATOL
    for group in [errors.operation_unitarity, errors.hermiticity, errors.trace, errors.positivity]:
        assert all(error < ATOL for error in group.values())


@pytest.mark.parametrize("distance", TABLE_DISTANCES)
def test_two_qubits_equations_5_to_11(distance):
    result = evaluate(two_qubit_case(distance))
    # Expanded polynomial (6), not a call to production overlap code.
    fraction = 1 - 3 * distance / 4 + distance**3 / 16
    theta = np.pi / 4 * fraction
    unitary = np.diag(np.exp(1j * theta * np.array([-1, 1, 1, -1])))
    ket = np.diag(unitary) / 2
    reduced = np.array([[1, np.cos(2 * theta)], [np.cos(2 * theta), 1]]) / 2
    spectrum = np.sort([np.cos(theta) ** 2, np.sin(theta) ** 2])
    expected_entropy = -np.sum(spectrum * np.log2(spectrum))
    assert result.intersections["ZZ12"].fraction == pytest.approx(fraction, abs=ATOL, rel=RTOL)
    assert result.intersections["ZZ12"].volume == pytest.approx(
        4 * np.pi / 3 * fraction, abs=ATOL, rel=RTOL
    )
    assert result.angles["ZZ12"] == pytest.approx(theta, abs=ATOL, rel=RTOL)
    np.testing.assert_allclose(result.operators["ZZ12"], unitary, atol=ATOL, rtol=RTOL)
    np.testing.assert_allclose(result.final_state, ket, atol=ATOL, rtol=RTOL)
    for value in result.reduced_densities.values():
        np.testing.assert_allclose(value, reduced, atol=ATOL, rtol=RTOL)
        np.testing.assert_allclose(np.linalg.eigvalsh(value), spectrum, atol=ATOL, rtol=RTOL)
        assert entropy(value) == pytest.approx(expected_entropy, abs=ENTROPY_ATOL, rel=0)
    reference_ket = (
        qutip.tensor(qutip.basis(2, 0) + qutip.basis(2, 1), qutip.basis(2, 0) + qutip.basis(2, 1))
        / 2
    )
    reference_u = (-1j * theta * qutip.tensor(qutip.sigmaz(), qutip.sigmaz())).expm()
    reference = reference_u * reference_ket
    np.testing.assert_allclose(result.final_state, reference.full().ravel(), atol=ATOL, rtol=RTOL)
    np.testing.assert_allclose(
        result.reduced_densities["q1"], reference.ptrace(0).full(), atol=ATOL, rtol=RTOL
    )
    assert result.entropies["q1"] == pytest.approx(
        qutip.entropy_vn(reference.ptrace(0), base=2), abs=ENTROPY_ATOL, rel=0
    )
    assert_consistent(result)


def test_published_rounded_table_is_only_a_presentation_check():
    published = [0.938963, 0.773341, 0.549042, 0.323620, 0.146281, 0.041938, 0.004074]
    for distance, rounded in zip(TABLE_DISTANCES, published, strict=True):
        assert abs(evaluate(two_qubit_case(distance)).entropies["q1"] - rounded) <= 0.5e-6


@pytest.mark.parametrize("distance,expected_entropy", [(0, 1), (2, 0), (3, 0)])
def test_algebraic_limits_do_not_require_activation(distance, expected_entropy):
    operation = PauliOperation(("q1", "q2"), "ZZ", np.pi / 4 * overlap_fraction(distance, 1))
    state = evolve(np.full(4, 0.5), (operation.unitary(("q1", "q2")),))
    assert entropy(partial_trace(density(state), (0,))) == pytest.approx(
        expected_entropy, abs=ENTROPY_ATOL, rel=0
    )
    with pytest.raises(ValueError, match="circular"):
        two_qubit_case(distance)


def test_zero_coupling_and_computational_basis_control():
    case = two_qubit_case()
    result = evaluate(two_qubit_case(strength=0))
    np.testing.assert_allclose(result.final_state, case.initial_state, atol=ATOL, rtol=RTOL)
    assert result.entropies["q1"] == pytest.approx(0, abs=ENTROPY_ATOL, rel=0)
    zero = np.array([1, 0, 0, 0], dtype=np.complex128)
    result = evaluate(replace(case, initial_state=zero))
    np.testing.assert_allclose(
        result.final_state, np.exp(-1j * 5 * np.pi / 64) * zero, atol=ATOL, rtol=RTOL
    )
    assert result.entropies["q1"] == pytest.approx(0, abs=ENTROPY_ATOL, rel=0)


def test_three_qubits_orders_commutators_and_observable():
    case = three_qubit_case()
    ab, ba = evaluate(case), evaluate(three_qubit_case(("B", "A")))
    theta = 5 * np.pi / 64
    assert all(angle == pytest.approx(theta, abs=ATOL, rel=RTOL) for angle in ab.angles.values())
    assert intersect_pair(case.geometry, ("q1", "q3")).relation == "tangent"
    assert len(ab.operators) == 2
    p, q = ab.generators["A"], ab.generators["B"]
    np.testing.assert_allclose(p @ q, -q @ p, atol=ATOL, rtol=RTOL)
    np.testing.assert_allclose(commutator(p, q), 2 * p @ q, atol=ATOL, rtol=RTOL)
    a, b = ab.operators["A"], ab.operators["B"]
    for unitary, generator in [(a, p), (b, q)]:
        np.testing.assert_allclose(
            unitary,
            np.cos(theta) * np.eye(8) - 1j * np.sin(theta) * generator,
            atol=ATOL,
            rtol=RTOL,
        )
    np.testing.assert_allclose(
        commutator(a, b), -(np.sin(theta) ** 2) * commutator(p, q), atol=ATOL, rtol=RTOL
    )
    np.testing.assert_allclose(ab.total_operator, b @ a, atol=ATOL, rtol=RTOL)
    np.testing.assert_allclose(ba.total_operator, a @ b, atol=ATOL, rtol=RTOL)
    assert ab.observables["XXI"] == pytest.approx(np.sin(2 * theta) ** 2, abs=ATOL, rel=RTOL)
    assert ba.observables["XXI"] == pytest.approx(0, abs=ATOL, rel=RTOL)
    assert np.linalg.norm(ab.final_density - ba.final_density) > 0.1
    # Independent tensor construction and partial traces, including the middle qubit.
    qp = qutip.tensor(qutip.sigmax(), qutip.sigmax(), qutip.qeye(2))
    qq = qutip.tensor(qutip.qeye(2), qutip.sigmaz(), qutip.sigmaz())
    ket = qutip.tensor([qutip.basis(2, 0)] * 3)
    qa, qb = (-1j * theta * qp).expm(), (-1j * theta * qq).expm()
    for result, reference in [(ab, qb * qa * ket), (ba, qa * qb * ket)]:
        np.testing.assert_allclose(
            result.final_state, reference.full().ravel(), atol=ATOL, rtol=RTOL
        )
        for i, name in enumerate(result.register):
            np.testing.assert_allclose(
                result.reduced_densities[name], reference.ptrace(i).full(), atol=ATOL, rtol=RTOL
            )
        assert_consistent(result)


def test_commuting_control_and_repeated_schedule():
    case = three_qubit_case()
    commuting = replace(case, terms=(replace(case.terms[0], paulis="ZZ"), case.terms[1]))
    ab, ba = evaluate(commuting), evaluate(replace(commuting, schedule=("B", "A")))
    np.testing.assert_allclose(commutator(*ab.generators.values()), 0, atol=ATOL, rtol=RTOL)
    np.testing.assert_allclose(commutator(*ab.operators.values()), 0, atol=ATOL, rtol=RTOL)
    np.testing.assert_allclose(ab.total_operator, ba.total_operator, atol=ATOL, rtol=RTOL)
    repeated = evaluate(replace(case, schedule=("A", "B", "A")))
    np.testing.assert_allclose(
        repeated.total_operator,
        repeated.operators["A"] @ repeated.operators["B"] @ repeated.operators["A"],
        atol=ATOL,
        rtol=RTOL,
    )


def test_support_order_and_algebraic_extension():
    register = ("a", "b", "c", "d")
    operation = PauliOperation(("d", "a", "c"), "YZX", -0.23)
    expected = qutip.tensor(qutip.sigmaz(), qutip.qeye(2), qutip.sigmax(), qutip.sigmay()).full()
    np.testing.assert_array_equal(operation.generator(register), expected)
    np.testing.assert_allclose(
        operation.unitary(register),
        np.cos(0.23) * np.eye(16) + 1j * np.sin(0.23) * expected,
        atol=ATOL,
        rtol=RTOL,
    )


def test_partial_trace_mixed_entangled_and_reordered():
    bell = np.array([1, 0, 0, 1]) / np.sqrt(2)
    rho = density(bell)
    np.testing.assert_allclose(partial_trace(rho, (0,)), np.eye(2) / 2, atol=ATOL, rtol=RTOL)
    assert entropy(rho) == pytest.approx(0, abs=ENTROPY_ATOL, rel=0)
    assert entropy(partial_trace(rho, (1,))) == pytest.approx(1, abs=ENTROPY_ATOL, rel=0)
    mixed = np.diag([0.1, 0.2, 0.3, 0.4])
    np.testing.assert_allclose(
        partial_trace(mixed, (0,)), np.diag([0.3, 0.7]), atol=ATOL, rtol=RTOL
    )
    np.testing.assert_allclose(
        partial_trace(mixed, (1, 0)), np.diag([0.1, 0.3, 0.2, 0.4]), atol=ATOL, rtol=RTOL
    )
    np.testing.assert_allclose(partial_trace(mixed, ()), [[1]], atol=ATOL, rtol=RTOL)
    # Non-contiguous retained subsystems, with an independently constructed density.
    ket = qutip.tensor(qutip.basis(2, 1), qutip.basis(2, 0), qutip.basis(2, 0))
    np.testing.assert_allclose(
        partial_trace(ket.proj().full(), (0, 2)), ket.ptrace([0, 2]).full(), atol=ATOL, rtol=RTOL
    )


@pytest.mark.parametrize("state", [[1, 1], [0, 0], [1, 0, 0], [[1], [0]], [np.nan, 0], [np.inf, 0]])
def test_reject_invalid_states(state):
    with pytest.raises(ValueError):
        validate_state(state)


@pytest.mark.parametrize(
    "rho", [np.diag([1.1, -0.1]), np.eye(2), [[1, 1], [0, 0]], [[np.nan, 0], [0, 1]], np.eye(3) / 3]
)
def test_reject_invalid_densities(rho):
    with pytest.raises(ValueError):
        entropy(rho)


def test_entropy_only_clips_tiny_negative_eigenvalues():
    rho = np.diag([1 + ATOL / 4, -ATOL / 4])
    original = rho.copy()
    np.testing.assert_array_equal(validate_density(rho), original)
    assert abs(entropy(rho)) < ENTROPY_ATOL
    np.testing.assert_array_equal(rho, original)


def test_reject_invalid_operations_and_observables():
    for support, paulis, angle in [
        (("a", "a"), "XX", 1),
        (("a",), "I", 1),
        (("a",), "XX", 1),
        (("a",), "X", np.inf),
    ]:
        with pytest.raises(ValueError):
            PauliOperation(support, paulis, angle)
    with pytest.raises(ValueError):
        PauliOperation(("a",), "X", 1).generator(("b",))
    for operators in [(np.ones((2, 2)),), (np.eye(4),)]:
        with pytest.raises(ValueError):
            compose(operators, 2)
    for observable in [np.eye(4), [[0, 1], [0, 0]], [[np.inf, 0], [0, 0]]]:
        with pytest.raises(ValueError):
            expectation([1, 0], observable)
    for keep in [(0, 0), (2,), (-1,), (0.5,)]:
        with pytest.raises(ValueError):
            partial_trace(np.eye(4) / 4, keep)
    with pytest.raises(ValueError):
        commutator(np.eye(2), np.eye(4))


def test_case_validation_empty_schedule_and_input_copy():
    case = three_qubit_case()
    for changes in [
        {"schedule": ("A",)},
        {"schedule": ("A", "B", "unknown")},
        {"initial_state": [1, 0]},
        {"initial_state": np.ones(8)},
        {"terms": (case.terms[0], case.terms[0])},
        {"terms": (replace(case.terms[0], support=("q1", "unknown")), case.terms[1])},
        {"observables": {"bad": np.eye(2)}},
    ]:
        with pytest.raises(ValueError):
            replace(case, **changes)
    with pytest.raises(ValueError):
        PairTerm("triple", ("q1", "q2", "q3"), "ZZZ", 1)
    empty = ModelCase(case.geometry, (), case.initial_state, ())
    np.testing.assert_array_equal(evaluate(empty).final_state, case.initial_state)
    state = case.initial_state.copy()
    observable = np.eye(8)
    copied = replace(case, initial_state=state, observables={"I": observable})
    state[:] = 0
    observable[:] = 0
    assert evaluate(copied).observables["I"] == pytest.approx(1, abs=ATOL, rel=RTOL)
