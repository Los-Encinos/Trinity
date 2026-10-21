"""Independent metric calibrations, reference states, domains and resolution limits."""

from itertools import permutations

import numpy as np
import pytest
import qutip

from trinity import (
    diagnose_three_qubit_state,
    evaluate,
    pair_negativity,
    three_qubit_entanglement_case,
    three_tangle,
)
from trinity._entanglement_reference import analytic_reference, reference_fraction


def ket(entries):
    state = np.zeros(8, dtype=np.complex128)
    for index, amplitude in entries.items():
        state[index] = amplitude
    return state


@pytest.mark.parametrize(
    "state,tau,neg,status",
    [
        (ket({0: 1}), 0, 0, "unresolved_near_biseparability"),
        (ket({0: 1 / np.sqrt(2), 6: 1 / np.sqrt(2)}), 0, 0.5, "unresolved_near_biseparability"),
        (ket({0: 1 / np.sqrt(2), 7: 1 / np.sqrt(2)}), 1, 0, "gme_resolved"),
        (
            ket({1: 1 / np.sqrt(3), 2: 1 / np.sqrt(3), 4: 1 / np.sqrt(3)}),
            0,
            (np.sqrt(5) - 1) / 6,
            "gme_resolved",
        ),
    ],
)
def test_calibration_states(state, tau, neg, status):
    diagnostic = diagnose_three_qubit_state(state)
    assert diagnostic.three_tangle == pytest.approx(tau, abs=1e-12, rel=1e-12)
    assert diagnostic.negativities["q1q2"] == pytest.approx(neg, abs=1e-12, rel=1e-12)
    assert diagnostic.numerical_gme_status == status
    oracle = qutip.Qobj(state, dims=[[2, 2, 2], [1]])
    for pair, indices in [("q1q2", [0, 1]), ("q1q3", [0, 2]), ("q2q3", [1, 2])]:
        transpose = qutip.partial_transpose(oracle.ptrace(indices), [0, 1])
        expected = (np.linalg.svd(transpose.full(), compute_uv=False).sum() - 1) / 2
        assert diagnostic.negativities[pair] == pytest.approx(expected, abs=1e-12, rel=1e-12)
    for i in range(3):
        values = oracle.ptrace(i).eigenenergies()
        values = values[values > 0]
        expected = -sum(values * np.log2(values))
        assert diagnostic.entropies[f"q{i + 1}"] == pytest.approx(expected, abs=1e-10, rel=0)


def test_tangle_under_permutations_local_unitaries_and_global_phase():
    # Explicit preparation, not repair of a calculated state.
    raw = np.array([1, 1j, 2, -1, 0.5j, 1 - 0.5j, -2j, 0.3], dtype=np.complex128)
    state = raw / np.linalg.norm(raw)
    expected = three_tangle(state)
    assert expected > 1e-3
    for order in permutations(range(3)):
        changed = state.reshape(2, 2, 2).transpose(order).ravel()
        assert three_tangle(changed) == pytest.approx(expected, abs=1e-12, rel=1e-12)
    h = np.array([[1, 1], [1, -1]]) / np.sqrt(2)
    phase = np.diag([1, np.exp(0.37j)])
    changed = np.kron(np.kron(h, phase), h) @ state * np.exp(0.29j)
    assert three_tangle(changed) == pytest.approx(expected, abs=1e-12, rel=1e-12)


def test_near_biseparability_does_not_assert_separability():
    epsilon = 1e-14
    state = ket({0: np.sqrt(1 - epsilon), 7: np.sqrt(epsilon)})
    d = diagnose_three_qubit_state(state)
    assert d.numerical_gme_status == "unresolved_near_biseparability"
    assert d.three_tangle > 0
    assert d.spectra["q3"][0] > 0
    assert d.gme_threshold == 1e-12


def test_purity_is_checked_before_gme_classification():
    state = ket({0: 1 / np.sqrt(2), 7: 1 / np.sqrt(2)}) * (1 + 1.5e-12)
    with pytest.raises(ValueError, match="strict tolerance"):
        diagnose_three_qubit_state(state)


@pytest.mark.parametrize(
    "state",
    [np.ones(8), np.eye(8) / 8, ket({0: np.nan}), ket({0: np.inf}), np.array([1, 0]), np.zeros(8)],
)
def test_invalid_kets_rejected(state):
    for function in (diagnose_three_qubit_state, three_tangle):
        with pytest.raises(ValueError):
            function(state)


@pytest.mark.parametrize(
    "rho",
    [np.eye(2) / 2, np.eye(8) / 8, np.eye(4), np.diag([1.1, -0.1, 0, 0]), np.full((4, 4), np.nan)],
)
def test_invalid_pair_densities_rejected(rho):
    with pytest.raises(ValueError):
        pair_negativity(rho)


def test_diagnostics_do_not_modify_inputs():
    state = ket({0: 1 / np.sqrt(2), 7: 1j / np.sqrt(2)})
    before = state.copy()
    diagnose_three_qubit_state(state)
    np.testing.assert_array_equal(state, before)
    rho = np.diag([0.5, 0, 0, 0.5]).astype(complex)
    before = rho.copy()
    pair_negativity(rho)
    np.testing.assert_array_equal(rho, before)


@pytest.mark.parametrize(
    "x,y",
    [
        (0, 1.5),
        (2, 1.5),
        (1.5, 2),
        (1, 1),
        (0.8, 1.1),
        (-1, 1.5),
        (np.nan, 1.5),
        (1.5, np.inf),
        (True, 1.5),
        (1j, 1.5),
    ],
)
def test_geometric_domain(x, y):
    with pytest.raises(ValueError):
        three_qubit_entanglement_case(x=x, y=y)


@pytest.mark.parametrize("schedule", [("A",), ("A", "B", "A"), ("B", "C")])
def test_schedule_is_explicit(schedule):
    with pytest.raises(ValueError):
        three_qubit_entanglement_case(schedule)


@pytest.mark.parametrize("order", ["AB", "BA"])
def test_asymmetric_reference_has_independent_angles(order):
    x, y = 0.8, 1.6
    result = evaluate(three_qubit_entanglement_case(tuple(order), x=x, y=y))
    alpha, beta = np.pi / 4 * reference_fraction(x), np.pi / 4 * reference_fraction(y)
    assert alpha != beta
    ref = analytic_reference(alpha, beta, order)
    np.testing.assert_allclose(result.final_state, ref["state"], atol=1e-12, rtol=1e-12)
    d = diagnose_three_qubit_state(result.final_state)
    for group in ("reduced_densities", "pair_densities", "spectra", "q_values", "negativities"):
        for name, value in ref[group].items():
            np.testing.assert_allclose(getattr(d, group)[name], value, atol=1e-12, rtol=1e-12)
    assert d.three_tangle == pytest.approx(ref["three_tangle"], abs=1e-12, rel=1e-12)
    for name, value in ref["entropies"].items():
        assert d.entropies[name] == pytest.approx(value, abs=1e-10, rel=0)
