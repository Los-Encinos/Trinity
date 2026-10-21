"""Pure three-qubit diagnostics, independent of geometry.

Definitions: partial-transpose negativity and Cayley/CKW three-tangle.
Convention: leftmost qubit first; GME threshold is numerical, not a separability proof.
"""

from dataclasses import dataclass
from itertools import combinations

import numpy as np
from numpy.typing import ArrayLike

from ._validation import ATOL
from .operations import (
    ComplexArray,
    density,
    entropy,
    partial_trace,
    validate_density,
    validate_state,
)


def _three_qubit_ket(state: ArrayLike) -> ComplexArray:
    ket = validate_state(state)
    if ket.size != 8:
        raise ValueError("state must be a pure three-qubit ket of dimension eight")
    return ket


def pair_negativity(rho: ArrayLike) -> float:
    """Sum absolute negative eigenvalues after transposing the second qubit.

    Small negative eigenvalues are retained in the metric; no density is repaired.
    """
    matrix = validate_density(rho)
    if matrix.shape != (4, 4):
        raise ValueError("pair negativity requires a two-qubit density (4 by 4)")
    transposed = matrix.reshape(2, 2, 2, 2).transpose(0, 3, 2, 1).reshape(4, 4)
    values = np.linalg.eigvalsh(transposed)
    return float(-values[values < 0].sum())


def three_tangle(state: ArrayLike) -> float:
    """4 times the modulus of the discriminant of det(M0 + z M1)."""
    a, b = _three_qubit_ket(state).reshape(2, 2, 2)
    d0, d2 = np.linalg.det(a), np.linalg.det(b)
    d1 = a[0, 0] * b[1, 1] + b[0, 0] * a[1, 1]
    d1 -= a[0, 1] * b[1, 0] + b[0, 1] * a[1, 0]
    return float(4 * abs(d1**2 - 4 * d0 * d2))


@dataclass(frozen=True, slots=True)
class ThreeQubitDiagnostics:
    """Raw metrics; unresolved_near_biseparability does not assert separability."""

    reduced_densities: dict[str, ComplexArray]
    pair_densities: dict[str, ComplexArray]
    spectra: dict[str, np.ndarray]
    entropies: dict[str, float]
    q_values: dict[str, float]
    negativities: dict[str, float]
    three_tangle: float
    errors: dict
    numerical_gme_status: str
    gme_threshold: float = ATOL


def diagnose_three_qubit_state(state: ArrayLike) -> ThreeQubitDiagnostics:
    """Diagnose a normalized ket, rejecting mixed matrices and invalid inputs."""
    ket = _three_qubit_ket(state)
    rho = density(ket)
    normalization_error = float(abs(np.linalg.norm(ket) - 1))
    purity_error = float(abs(np.trace(rho @ rho) - 1))
    if normalization_error >= ATOL or purity_error >= ATOL:
        raise ValueError("GME diagnosis requires normalized pure state within strict tolerance")
    singles = {f"q{i + 1}": partial_trace(rho, (i,)) for i in range(3)}
    pairs = {f"q{i + 1}q{j + 1}": partial_trace(rho, (i, j)) for i, j in combinations(range(3), 2)}
    densities = {"full": rho, **singles, **pairs}
    spectra = {key: np.linalg.eigvalsh(value) for key, value in densities.items()}
    determinants = {key: 4 * np.linalg.det(value) for key, value in singles.items()}
    errors = {
        "normalization": normalization_error,
        "purity": purity_error,
        "hermiticity": {k: float(np.linalg.norm(v - v.conj().T)) for k, v in densities.items()},
        "trace": {k: float(abs(np.trace(v) - 1)) for k, v in densities.items()},
        "min_eigenvalue": {k: float(v.min()) for k, v in spectra.items()},
        "q_imaginary": {k: float(abs(v.imag)) for k, v in determinants.items()},
    }
    status = (
        "gme_resolved"
        if all(spectra[key].min() > ATOL for key in singles)
        else "unresolved_near_biseparability"
    )
    return ThreeQubitDiagnostics(
        singles,
        pairs,
        spectra,
        {k: entropy(v) for k, v in {**singles, **pairs}.items()},
        {k: float(v.real) for k, v in determinants.items()},
        {k: pair_negativity(v) for k, v in pairs.items()},
        three_tangle(ket),
        errors,
        status,
    )
