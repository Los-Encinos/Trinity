"""Finite, exact quantum reference executor with explicit control and measurement.

Column vectors use C-major order: index = c * data_dimension + d. A recombiner
argument is B; execution applies B-dagger. Numerical validation never normalizes
an invalid state or silently projects an invalid operation onto the unitary group.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np
from scipy.linalg import block_diag, expm

from .contracts import NUMERIC_TOL, QCDValidationError, immutable_array, real_array


def unitary(matrix: object, dimension: int | None = None) -> np.ndarray:
    value = np.asarray(matrix, dtype=complex)
    if value.ndim != 2 or value.shape[0] != value.shape[1] or value.shape[0] == 0:
        raise QCDValidationError("unitary must be a nonempty square matrix")
    if not np.all(np.isfinite(value)) or (
        dimension is not None and value.shape != (dimension,) * 2
    ):
        raise QCDValidationError("invalid unitary shape or non-finite entries")
    if np.linalg.norm(value.conj().T @ value - np.eye(len(value)), ord=2) > NUMERIC_TOL:
        raise QCDValidationError("matrix is not unitary within the finite-profile tolerance")
    return value


def state_vector(value: object, dimension: int | None = None) -> np.ndarray:
    state = np.asarray(value, dtype=complex)
    if state.ndim != 1 or not len(state) or not np.all(np.isfinite(state)):
        raise QCDValidationError("state must be a finite nonempty vector")
    if dimension is not None and state.shape != (dimension,):
        raise QCDValidationError("state dimension mismatch")
    if abs(float(np.vdot(state, state).real) - 1) > NUMERIC_TOL:
        raise QCDValidationError("state is not normalized")
    return state


def density_matrix(value: object, dimension: int | None = None) -> np.ndarray:
    state = np.asarray(value, dtype=complex)
    if state.ndim == 1:
        vector = state_vector(state, dimension)
        return np.outer(vector, vector.conj())
    if state.ndim != 2 or state.shape[0] != state.shape[1] or not len(state):
        raise QCDValidationError("density matrix must be nonempty and square")
    if dimension is not None and state.shape != (dimension, dimension):
        raise QCDValidationError("density dimension mismatch")
    if not np.all(np.isfinite(state)):
        raise QCDValidationError("non-finite density matrix")
    if np.linalg.norm(state - state.conj().T, ord=2) > NUMERIC_TOL:
        raise QCDValidationError("density matrix is not Hermitian")
    if abs(np.trace(state) - 1) > NUMERIC_TOL:
        raise QCDValidationError("density trace differs from one")
    if np.linalg.eigvalsh(state).min() < -NUMERIC_TOL:
        raise QCDValidationError("density matrix is not positive")
    return state


def _weights(value: object) -> np.ndarray:
    weights = real_array(value)
    if weights.ndim != 1 or not len(weights) or not np.all(np.isfinite(weights)):
        raise QCDValidationError("weights must be a finite nonempty vector")
    if np.any(weights < 0) or abs(float(weights.sum()) - 1) > NUMERIC_TOL:
        raise QCDValidationError("weights must be nonnegative and sum to one")
    return weights


def amplitudes(weights: object, phases: object) -> np.ndarray:
    weights = _weights(weights)
    phases = real_array(phases)
    if phases.shape != weights.shape or not np.all(np.isfinite(phases)):
        raise QCDValidationError("one finite phase per catalog label required")
    return np.sqrt(weights) * np.exp(1j * phases)


def fourier(m: int) -> np.ndarray:
    if not isinstance(m, (int, np.integer)) or m < 1:
        raise QCDValidationError("positive integer Fourier dimension required")
    indices = np.arange(m)
    return np.exp(2j * np.pi * np.outer(indices, indices) / m) / np.sqrt(m)


def a1_operations(beta: float, mode: int = 0) -> np.ndarray:
    if not np.isfinite(beta) or mode not in (0, 1):
        raise QCDValidationError("finite beta and binary contextual mode required")
    c, s = np.cos(beta), np.sin(beta)
    return np.array(
        [np.eye(2), [[0, 1], [1, 0]], (-1) ** mode * np.array([[c, -s], [s, c]])],
        dtype=complex,
    )


def _operations(value: object) -> np.ndarray:
    operations = np.asarray(value, dtype=complex)
    if operations.ndim != 3 or not len(operations):
        raise QCDValidationError("operations must have shape (M,d,d), M > 0")
    for operation in operations:
        unitary(operation)
    return operations


def _data(data: object | None, dimension: int) -> np.ndarray:
    if data is None:
        vector = np.zeros(dimension, dtype=complex)
        vector[0] = 1
        return vector
    return np.asarray(data, dtype=complex)


def preparation_matrix(weights: object) -> np.ndarray:
    """Deterministic real Householder preparation, retaining zero-weight labels."""
    weights = _weights(weights)
    target = np.sqrt(weights)
    first = np.zeros(len(weights))
    first[0] = 1
    delta = first - target
    norm = np.linalg.norm(delta)
    if norm == 0:
        return np.eye(len(weights), dtype=complex)
    direction = delta / norm
    matrix = np.eye(len(weights)) - 2 * np.outer(direction, direction)
    unitary(matrix)
    if np.max(np.abs(matrix[:, 0] - target)) > NUMERIC_TOL:
        raise QCDValidationError("preparation does not match supplied probabilities")
    return matrix.astype(complex)


def select_matrix(operations: object) -> np.ndarray:
    return block_diag(*_operations(operations))


def extend_identity(matrix: object, dimension: int | None = None) -> np.ndarray:
    """Embed a logical unitary, extending by identity on explicitly invalid indices."""
    matrix = unitary(matrix)
    size = len(matrix)
    target = 1 << (size - 1).bit_length() if dimension is None else dimension
    if not isinstance(target, (int, np.integer)) or target < size:
        raise QCDValidationError("encoded dimension cannot be smaller than logical dimension")
    return block_diag(matrix, np.eye(target - size)) if target > size else matrix.copy()


def circuit_matrix(
    operations: object,
    weights: object,
    phases: object,
    recombiner: object | None = None,
    encoded_dimension: int | None = None,
) -> np.ndarray:
    operations = _operations(operations)
    m, dimension, _ = operations.shape
    alpha = amplitudes(weights, phases)
    if alpha.shape != (m,):
        raise QCDValidationError("operation/participation dimension mismatch")
    recombiner = fourier(m) if recombiner is None else unitary(recombiner, m)
    preparation = np.diag(np.exp(1j * np.asarray(phases))) @ preparation_matrix(weights)
    matrix = (
        np.kron(recombiner.conj().T, np.eye(dimension))
        @ select_matrix(operations)
        @ np.kron(preparation, np.eye(dimension))
    )
    unitary(matrix)
    return matrix if encoded_dimension is None else extend_identity(matrix, encoded_dimension)


def execute_state(
    operations: object,
    weights: object,
    phases: object,
    data: object | None = None,
    recombiner: object | None = None,
) -> np.ndarray:
    operations = _operations(operations)
    m, dimension, _ = operations.shape
    alpha = amplitudes(weights, phases)
    if alpha.shape != (m,):
        raise QCDValidationError("operation/participation dimension mismatch")
    vector = state_vector(_data(data, dimension), dimension)
    recombiner = fourier(m) if recombiner is None else unitary(recombiner, m)
    branches = alpha[:, None] * np.einsum("aij,j->ai", operations, vector)
    output = recombiner.conj().T @ branches
    state_vector(output.reshape(-1), m * dimension)
    return output


def execute_density(
    operations: object,
    weights: object,
    phases: object,
    data: object | None = None,
    recombiner: object | None = None,
    dephasing: float = 0.0,
) -> np.ndarray:
    """dephasing mixes coherent control with its fully dephased density matrix."""
    operations = _operations(operations)
    m, dimension, _ = operations.shape
    alpha = amplitudes(weights, phases)
    if alpha.shape != (m,):
        raise QCDValidationError("operation/participation dimension mismatch")
    if not np.isfinite(dephasing) or not 0 <= dephasing <= 1:
        raise QCDValidationError("dephasing must be between zero and one")
    sigma = density_matrix(_data(data, dimension), dimension)
    recombiner = fourier(m) if recombiner is None else unitary(recombiner, m)
    control = (1 - dephasing) * np.outer(alpha, alpha.conj())
    control += dephasing * np.diag(np.asarray(weights))
    state = np.kron(control, sigma)
    select = select_matrix(operations)
    transform = np.kron(recombiner.conj().T, np.eye(dimension)) @ select
    output = transform @ state @ transform.conj().T
    density_matrix(output)
    return output


def execute(
    operations: object,
    weights: object,
    phases: object,
    data: object | None = None,
    recombiner: object | None = None,
    dephasing: float = 0.0,
) -> np.ndarray:
    """Return joint computational probabilities shaped (control labels, data basis)."""
    if not np.isfinite(dephasing) or not 0 <= dephasing <= 1:
        raise QCDValidationError("dephasing must be between zero and one")
    if dephasing == 0 and (data is None or np.asarray(data).ndim == 1):
        return np.abs(execute_state(operations, weights, phases, data, recombiner)) ** 2
    operations = _operations(operations)
    output = execute_density(operations, weights, phases, data, recombiner, dephasing)
    return np.diag(output).real.reshape(operations.shape[:2])


def mixture(operations: object, weights: object, data: object | None = None) -> np.ndarray:
    operations = _operations(operations)
    weights = _weights(weights)
    if len(weights) != len(operations):
        raise QCDValidationError("mixture shape mismatch")
    sigma = density_matrix(_data(data, operations.shape[1]), operations.shape[1])
    output = sum(
        weight * operation @ sigma @ operation.conj().T
        for weight, operation in zip(weights, operations, strict=True)
    )
    return density_matrix(output)


def partial_trace(state: object, dimensions: Sequence[int], keep: Sequence[int]) -> np.ndarray:
    dims = tuple(dimensions)
    kept = tuple(keep)
    if not dims or any(not isinstance(d, (int, np.integer)) or d < 1 for d in dims):
        raise QCDValidationError("positive tensor dimensions required")
    if len(set(kept)) != len(kept) or any(i not in range(len(dims)) for i in kept):
        raise QCDValidationError("invalid retained subsystem indices")
    if kept != tuple(sorted(kept)):
        raise QCDValidationError("retained subsystems must preserve declared register order")
    output = density_matrix(state, int(np.prod(dims))).reshape(dims + dims)
    current = list(dims)
    for index in reversed(range(len(dims))):
        if index not in kept:
            output = np.trace(output, axis1=index, axis2=index + len(current))
            current.pop(index)
    size = int(np.prod(current))
    return output.reshape(size, size)


def povm(effects: object, dimension: int | None = None) -> np.ndarray:
    effects = np.asarray(effects, dtype=complex)
    if effects.ndim != 3 or not len(effects) or effects.shape[1] != effects.shape[2]:
        raise QCDValidationError("POVM requires a nonempty family of square effects")
    d = effects.shape[1]
    if d < 1 or (dimension is not None and dimension != d) or not np.all(np.isfinite(effects)):
        raise QCDValidationError("invalid POVM dimension or entries")
    for effect in effects:
        if np.linalg.norm(effect - effect.conj().T, ord=2) > NUMERIC_TOL:
            raise QCDValidationError("POVM effect is not Hermitian")
        if np.linalg.eigvalsh(effect).min() < -NUMERIC_TOL:
            raise QCDValidationError("POVM effect is not positive")
    if np.linalg.norm(effects.sum(axis=0) - np.eye(d), ord=2) > NUMERIC_TOL:
        raise QCDValidationError("POVM does not sum to identity")
    return effects


def measure(state: object, effects: object) -> np.ndarray:
    state = density_matrix(state)
    effects = povm(effects, len(state))
    return np.einsum("yij,ji->y", effects, state).real


def effective_observable(
    operations: object, data: object, recombiner: object, effect: object
) -> np.ndarray:
    """Independent quadratic contraction for an arbitrary Hermitian final observable."""
    operations = _operations(operations)
    m, dimension, _ = operations.shape
    sigma = density_matrix(_data(data, dimension), dimension)
    b = fourier(m) if recombiner is None else unitary(recombiner, m)
    effect = np.asarray(effect, dtype=complex)
    if effect.shape != (m * dimension, m * dimension) or not np.all(np.isfinite(effect)):
        raise QCDValidationError("observable shape or entries invalid")
    if np.linalg.norm(effect - effect.conj().T, ord=2) > NUMERIC_TOL:
        raise QCDValidationError("observable must be Hermitian")
    transform = np.kron(b, np.eye(dimension))
    pulled = (transform @ effect @ transform.conj().T).reshape(m, dimension, m, dimension)
    matrix = np.empty((m, m), dtype=complex)
    for a in range(m):
        for s in range(m):
            matrix[a, s] = np.trace(
                sigma @ operations[a].conj().T @ pulled[a, :, s, :] @ operations[s]
            )
    return matrix


def control_instrument(
    operations: object, weights: object, phases: object, recombiner: object | None = None
) -> tuple[np.ndarray, ...]:
    operations = _operations(operations)
    m, dimension, _ = operations.shape
    alpha = amplitudes(weights, phases)
    if alpha.shape != (m,):
        raise QCDValidationError("instrument participation mismatch")
    b = fourier(m) if recombiner is None else unitary(recombiner, m)
    kraus = tuple(
        np.einsum("a,aij->ij", b[:, label].conj() * alpha, operations) for label in range(m)
    )
    instrument(tuple((operator,) for operator in kraus), dimension)
    return kraus


def instrument(groups: Sequence[Sequence[object]], dimension: int | None = None) -> tuple:
    """Validate a finite CP instrument; output dimensions may differ from input."""
    if not groups or any(not group for group in groups):
        raise QCDValidationError("instrument groups must be nonempty")
    operators = tuple(tuple(np.asarray(k, dtype=complex) for k in group) for group in groups)
    first = operators[0][0]
    if first.ndim != 2 or min(first.shape) < 1:
        raise QCDValidationError("Kraus operators must be nonempty matrices")
    d = first.shape[1]
    if dimension is not None and dimension != d:
        raise QCDValidationError("instrument input signature mismatch")
    total = np.zeros((d, d), dtype=complex)
    for group in operators:
        rows = group[0].shape[0] if group[0].ndim == 2 else 0
        for operator in group:
            if operator.ndim != 2 or operator.shape != (rows, d):
                raise QCDValidationError("incompatible Kraus signatures within outcome")
            if not np.all(np.isfinite(operator)):
                raise QCDValidationError("non-finite Kraus operator")
            total += operator.conj().T @ operator
    if np.linalg.norm(total - np.eye(d), ord=2) > NUMERIC_TOL:
        raise QCDValidationError("instrument is not trace preserving when outcomes are combined")
    return operators


def apply_instrument(
    state: object, groups: Sequence[Sequence[object]]
) -> tuple[np.ndarray, tuple[np.ndarray | None, ...]]:
    state = density_matrix(state)
    groups = instrument(groups, len(state))
    probabilities, conditioned = [], []
    for group in groups:
        branch = sum(operator @ state @ operator.conj().T for operator in group)
        probability = float(np.trace(branch).real)
        if probability < -NUMERIC_TOL:
            raise QCDValidationError("negative instrument probability")
        probabilities.append(probability)
        conditioned.append(branch / probability if probability > 0 else None)
    return np.array(probabilities), tuple(conditioned)


@dataclass(frozen=True)
class ShotSample:
    counts: np.ndarray
    shots: int
    seed: int

    def __post_init__(self) -> None:
        object.__setattr__(self, "counts", immutable_array(self.counts, np.int64))


def sample_shots(probabilities: object, shots: int, seed: int) -> ShotSample:
    values = real_array(probabilities)
    if not isinstance(shots, (int, np.integer)) or shots < 0:
        raise QCDValidationError("shots must be a nonnegative integer")
    if not isinstance(seed, (int, np.integer)) or seed < 0:
        raise QCDValidationError("seed must be a nonnegative integer")
    _weights(values.reshape(-1))
    counts = (
        np.random.default_rng(seed).multinomial(shots, values.reshape(-1)).reshape(values.shape)
    )
    return ShotSample(counts, int(shots), int(seed))


def classical_selection(
    operations: object, weights: object, shots: int, seed: int, data: object | None = None
) -> ShotSample:
    """Observed selected ID and data outcome; no recombination of alternatives."""
    operations = _operations(operations)
    weights = _weights(weights)
    if len(weights) != len(operations):
        raise QCDValidationError("selection shape mismatch")
    sigma = density_matrix(_data(data, operations.shape[1]), operations.shape[1])
    probabilities = np.stack(
        [
            weight * np.diag(op @ sigma @ op.conj().T).real
            for weight, op in zip(weights, operations, strict=True)
        ]
    )
    return sample_shots(probabilities, shots, seed)


def marker_probability(phase: float, overlap: complex) -> float:
    if not np.isfinite(phase) or not np.isfinite(overlap) or abs(overlap) > 1 + NUMERIC_TOL:
        raise QCDValidationError("normalized marker overlap required")
    return float((1 + np.real(np.exp(1j * phase) * overlap)) / 2)


def lcu_branch(operations: object, coefficients: object, data: object | None = None) -> tuple:
    """Return heralded A/L, success probability and conditional state (or None)."""
    operations = _operations(operations)
    coefficients = np.asarray(coefficients, dtype=complex)
    if coefficients.shape != (len(operations),) or not np.all(np.isfinite(coefficients)):
        raise QCDValidationError("one finite LCU coefficient per operation required")
    scale = float(np.abs(coefficients).sum())
    if not np.isfinite(scale) or scale == 0:
        raise QCDValidationError("LCU needs finite positive total coefficient magnitude")
    branch = np.einsum("a,aij->ij", coefficients / scale, operations)
    sigma = density_matrix(_data(data, operations.shape[1]), operations.shape[1])
    outcome = branch @ sigma @ branch.conj().T
    probability = float(np.trace(outcome).real)
    conditioned = outcome / probability if probability > 0 else None
    return branch, probability, conditioned


def expected_cost_per_success(cost_per_attempt: float, success_probability: float) -> float:
    if not np.isfinite(cost_per_attempt) or cost_per_attempt < 0:
        raise QCDValidationError("cost must be finite and nonnegative")
    if not np.isfinite(success_probability) or not 0 <= success_probability <= 1:
        raise QCDValidationError("success probability must lie in [0,1]")
    return np.inf if success_probability == 0 else cost_per_attempt / success_probability


def shared_generator(generators: object, coefficients: object, time: float) -> np.ndarray:
    generators = np.asarray(generators, dtype=complex)
    coefficients = real_array(coefficients)
    if generators.ndim != 3 or not len(generators) or generators.shape[1] != generators.shape[2]:
        raise QCDValidationError("generators must have common square signature")
    if coefficients.shape != (len(generators),) or not np.all(np.isfinite(coefficients)):
        raise QCDValidationError("generator coefficient mismatch")
    if not np.all(np.isfinite(generators)) or not np.isfinite(time):
        raise QCDValidationError("non-finite generator or time")
    for generator in generators:
        if np.linalg.norm(generator - generator.conj().T, ord=2) > NUMERIC_TOL:
            raise QCDValidationError("generator must be Hermitian")
    return unitary(expm(-1j * time * np.einsum("a,aij->ij", coefficients, generators)))


def validate_refinement(
    embedding: object,
    coarse_unitary: object,
    fine_unitary: object,
    coarse_effects: object,
    fine_effects: object,
) -> None:
    coarse = unitary(coarse_unitary)
    fine = unitary(fine_unitary)
    embedding = np.asarray(embedding, dtype=complex)
    if embedding.shape != (len(fine), len(coarse)) or not np.all(np.isfinite(embedding)):
        raise QCDValidationError("refinement embedding signature mismatch")
    if np.linalg.norm(embedding.conj().T @ embedding - np.eye(len(coarse)), 2) > NUMERIC_TOL:
        raise QCDValidationError("refinement map must be isometric")
    if np.linalg.norm(fine @ embedding - embedding @ coarse, 2) > NUMERIC_TOL:
        raise QCDValidationError("refinement does not intertwine dynamics")
    coarse_effects = povm(coarse_effects, len(coarse))
    fine_effects = povm(fine_effects, len(fine))
    if len(coarse_effects) != len(fine_effects):
        raise QCDValidationError("refinement outcome labels mismatch")
    for old, new in zip(coarse_effects, fine_effects, strict=True):
        if np.linalg.norm(old - embedding.conj().T @ new @ embedding, 2) > NUMERIC_TOL:
            raise QCDValidationError("refinement does not transport measurement")


def participation_gradients(
    observable: object,
    base_weights: object,
    phases: object,
    tau: float = 1.0,
    epsilon: float = 0.0,
    prior: object | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    """APR-01 derivative w.r.t. logits and phases, including the exploration chain.

    This differentiates fixed observable/data/operations. Zero-probability
    boundaries are rejected rather than evaluating a singular expression.
    """
    base = _weights(base_weights)
    mu = np.full(len(base), 1 / len(base)) if prior is None else _weights(prior)
    if mu.shape != base.shape or not np.isfinite(tau) or tau <= 0:
        raise QCDValidationError("invalid gradient prior or temperature")
    if not np.isfinite(epsilon) or not 0 <= epsilon < 1:
        raise QCDValidationError("invalid gradient exploration floor")
    weights = (1 - epsilon) * base + epsilon * mu
    if np.any(weights <= 0):
        raise QCDValidationError("analytic gradient formula requires interior probabilities")
    alpha = amplitudes(weights, phases)
    observable = np.asarray(observable, dtype=complex)
    if observable.shape != (len(base), len(base)) or not np.all(np.isfinite(observable)):
        raise QCDValidationError("gradient observable signature mismatch")
    if np.linalg.norm(observable - observable.conj().T, 2) > NUMERIC_TOL:
        raise QCDValidationError("gradient observable must be Hermitian")
    z = alpha.conj() * (observable @ alpha)
    probability_gradient = z.real / weights
    logits_gradient = (
        (1 - epsilon) / tau * base * (probability_gradient - np.dot(base, probability_gradient))
    )
    return logits_gradient, 2 * z.imag
