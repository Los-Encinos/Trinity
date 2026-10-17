"""Álgebra de las ecuaciones (3)-(4), (7)-(11) y sección 7.2.

Convención: el primer identificador del registro es el factor tensorial izquierdo.
Los soportes generales son algebraicos; no definen reglas geométricas adicionales.
"""

from dataclasses import dataclass
from numbers import Integral

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy.linalg import expm

from ._validation import ATOL, RTOL, finite_real, identifiers

ComplexArray = NDArray[np.complex128]


def _array(value: ArrayLike, name: str) -> ComplexArray:
    result = np.array(value, dtype=np.complex128, copy=True)
    if not np.all(np.isfinite(result)):
        raise ValueError(f"{name} must contain finite values")
    return result


def _qubit_count(dimension: int) -> int:
    if dimension < 1 or dimension & (dimension - 1):
        raise ValueError("dimension must be a power of two")
    return dimension.bit_length() - 1


def validate_state(state: ArrayLike) -> ComplexArray:
    """Return a copy of a normalized ket; never renormalize input."""
    ket = _array(state, "state")
    if ket.ndim != 1 or ket.size < 2:
        raise ValueError("state must be a one-dimensional qubit ket")
    _qubit_count(ket.size)
    with np.errstate(over="ignore", invalid="ignore"):
        norm = np.linalg.norm(ket)
    if not np.isclose(norm, 1, atol=ATOL, rtol=RTOL):
        raise ValueError("state must be normalized")
    return ket


def _square(value: ArrayLike, name: str) -> ComplexArray:
    matrix = _array(value, name)
    if matrix.ndim != 2 or matrix.shape[0] != matrix.shape[1]:
        raise ValueError(f"{name} must be square")
    _qubit_count(matrix.shape[0])
    return matrix


def validate_density(value: ArrayLike) -> ComplexArray:
    """Validate Hermiticity, trace and positivity without changing the density."""
    rho = _square(value, "density")
    if not np.allclose(rho, rho.conj().T, atol=ATOL, rtol=RTOL):
        raise ValueError("density must be Hermitian")
    if not np.isclose(np.trace(rho), 1, atol=ATOL, rtol=RTOL):
        raise ValueError("density must have trace one")
    if np.linalg.eigvalsh(rho).min() < -ATOL:
        raise ValueError("density must be positive semidefinite")
    return rho


@dataclass(frozen=True, slots=True)
class PauliOperation:
    support: tuple[str, ...]
    paulis: str
    angle: float

    def __post_init__(self):
        support = identifiers(self.support, "support")
        if (
            not isinstance(self.paulis, str)
            or len(self.paulis) != len(support)
            or any(p not in "XYZ" for p in self.paulis)
        ):
            raise ValueError("provide one X, Y or Z for each support identifier")
        object.__setattr__(self, "support", support)
        object.__setattr__(self, "angle", finite_real(self.angle, "angle"))

    def generator(self, register: tuple[str, ...]) -> ComplexArray:
        register = identifiers(register, "register")
        if any(s not in register for s in self.support):
            raise ValueError("support contains an unknown register identifier")
        matrices = {
            "I": np.eye(2, dtype=np.complex128),
            "X": np.array([[0, 1], [1, 0]], dtype=np.complex128),
            "Y": np.array([[0, -1j], [1j, 0]], dtype=np.complex128),
            "Z": np.diag([1, -1]).astype(np.complex128),
        }
        labels = dict(zip(self.support, self.paulis, strict=True))
        result = np.ones((1, 1), dtype=np.complex128)
        for identifier in register:
            result = np.kron(result, matrices[labels.get(identifier, "I")])
        return result

    def unitary(self, register: tuple[str, ...]) -> ComplexArray:
        """Compute the exponential, not its Pauli closed-form test oracle."""
        return expm(-1j * self.angle * self.generator(register))


def compose(operators: tuple[ArrayLike, ...], dimension: int) -> ComplexArray:
    """Chronological [A, B] becomes B @ A; an empty sequence is identity."""
    if isinstance(dimension, bool) or not isinstance(dimension, Integral):
        raise ValueError("dimension must be an integer power of two")
    _qubit_count(int(dimension))
    identity = np.eye(dimension, dtype=np.complex128)
    result = identity.copy()
    for value in operators:
        matrix = _square(value, "operator")
        if matrix.shape != identity.shape:
            raise ValueError("operator dimension does not match register")
        if not np.allclose(matrix.conj().T @ matrix, identity, atol=ATOL, rtol=RTOL):
            raise ValueError("operator must be unitary")
        result = matrix @ result
    return result


def evolve(state: ArrayLike, operators: tuple[ArrayLike, ...]) -> ComplexArray:
    ket = validate_state(state)
    return validate_state(compose(operators, ket.size) @ ket)


def density(state: ArrayLike) -> ComplexArray:
    ket = validate_state(state)
    return np.outer(ket, ket.conj())


def partial_trace(value: ArrayLike, keep: tuple[int, ...]) -> ComplexArray:
    """Keep zero-based tensor indices in the requested order; () returns trace."""
    rho = validate_density(value)
    count = _qubit_count(rho.shape[0])
    keep = tuple(keep)
    if any(
        isinstance(i, bool) or not isinstance(i, Integral) or not 0 <= i < count for i in keep
    ) or len(set(keep)) != len(keep):
        raise ValueError("keep must contain unique valid tensor indices")
    traced = tuple(i for i in range(count) if i not in keep)
    order = keep + traced + tuple(i + count for i in keep + traced)
    tensor = rho.reshape((2,) * (2 * count)).transpose(order)
    tensor = tensor.reshape(2 ** len(keep), 2 ** len(traced), 2 ** len(keep), 2 ** len(traced))
    return np.einsum("aibi->ab", tensor)


def entropy(value: ArrayLike) -> float:
    """Von Neumann entropy in bits, with 0 log2(0) = 0.

    Only negative eigenvalues within ATOL are clipped; no renormalization.
    """
    eigenvalues = np.linalg.eigvalsh(validate_density(value))
    eigenvalues[eigenvalues < 0] = 0
    positive = eigenvalues[eigenvalues > 0]
    return float(-np.sum(positive * np.log2(positive)))


def commutator(first: ArrayLike, second: ArrayLike) -> ComplexArray:
    first, second = _square(first, "first operator"), _square(second, "second operator")
    if first.shape != second.shape:
        raise ValueError("commutator operands must have the same dimension")
    return first @ second - second @ first


def expectation(state: ArrayLike, observable: ArrayLike) -> float:
    """Expectation for a ket or density and a Hermitian observable."""
    raw = np.asarray(state)
    rho = density(state) if raw.ndim == 1 else validate_density(state)
    observable = _square(observable, "observable")
    if observable.shape != rho.shape:
        raise ValueError("observable dimension does not match state")
    if not np.allclose(observable, observable.conj().T, atol=ATOL, rtol=RTOL):
        raise ValueError("observable must be Hermitian")
    return float(np.trace(rho @ observable).real)
