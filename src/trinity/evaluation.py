"""Orquestación reproducible; convenciones de implementación de los casos finitos.

Los términos requieren selección explícita. El calendario puede repetir términos,
pero debe mencionar todos los seleccionados. No se infiere orden de la geometría.
"""

from collections.abc import Mapping
from dataclasses import dataclass, field
from types import MappingProxyType

import numpy as np
from numpy.typing import ArrayLike

from ._validation import finite_real, identifiers
from .coupling import PairCoupling, couple_pair
from .geometry import Geometry, PairIntersection
from .operations import (
    ComplexArray,
    PauliOperation,
    compose,
    density,
    entropy,
    expectation,
    partial_trace,
    validate_state,
)


@dataclass(frozen=True, slots=True)
class PairTerm:
    """Named pair, generator and explicit dimensionless coupling strength."""

    name: str
    support: tuple[str, str]
    paulis: str
    strength: float

    def __post_init__(self):
        identifiers((self.name,), "term name")
        operation = PauliOperation(self.support, self.paulis, 0)
        if len(operation.support) != 2:
            raise ValueError("geometric terms currently support pairs only")
        object.__setattr__(self, "support", operation.support)
        object.__setattr__(self, "strength", finite_real(self.strength, "strength"))


@dataclass(frozen=True, slots=True)
class ModelCase:
    geometry: Geometry
    terms: tuple[PairTerm, ...]
    initial_state: ArrayLike
    schedule: tuple[str, ...]
    observables: Mapping[str, ArrayLike] = field(default_factory=dict)

    def __post_init__(self):
        if not isinstance(self.geometry, Geometry):
            raise ValueError("geometry must be a Geometry")
        if len(self.geometry.spheres) not in (2, 3):
            raise ValueError("model evaluation currently supports two or three qubits")
        terms = tuple(self.terms)
        if any(not isinstance(term, PairTerm) for term in terms):
            raise ValueError("terms must contain PairTerm objects")
        if terms:
            identifiers(tuple(term.name for term in terms), "term names")
        schedule = tuple(self.schedule)
        if any(not isinstance(name, str) for name in schedule) or set(schedule) != {
            term.name for term in terms
        }:
            raise ValueError("schedule must refer to every selected term and no unknown terms")
        for term in terms:
            couple_pair(self.geometry, term.support, term.strength)
        state = validate_state(self.initial_state)
        if state.size != 2 ** len(self.geometry.spheres):
            raise ValueError("initial state dimension does not match geometry")
        state.setflags(write=False)
        observables = {}
        for name, value in self.observables.items():
            identifiers((name,), "observable name")
            expectation(state, value)
            matrix = np.array(value, dtype=np.complex128, copy=True)
            matrix.setflags(write=False)
            observables[name] = matrix
        object.__setattr__(self, "terms", terms)
        object.__setattr__(self, "schedule", schedule)
        object.__setattr__(self, "initial_state", state)
        object.__setattr__(self, "observables", MappingProxyType(observables))


@dataclass(frozen=True, slots=True)
class ConsistencyErrors:
    """Frobenius matrix errors and absolute scalar errors; positivity is deficit."""

    operation_unitarity: dict[str, float]
    composition_unitarity: float
    normalization: float
    hermiticity: dict[str, float]
    trace: dict[str, float]
    positivity: dict[str, float]


@dataclass(frozen=True, slots=True)
class EvaluationResult:
    register: tuple[str, ...]
    schedule: tuple[str, ...]
    couplings: dict[str, PairCoupling]
    intersections: dict[str, PairIntersection]
    angles: dict[str, float]
    generators: dict[str, ComplexArray]
    operators: dict[str, ComplexArray]
    total_operator: ComplexArray
    final_state: ComplexArray
    final_density: ComplexArray
    reduced_densities: dict[str, ComplexArray]
    entropies: dict[str, float]
    observables: dict[str, float]
    errors: ConsistencyErrors


def evaluate(case: ModelCase) -> EvaluationResult:
    """Evaluate a complete, validated case without randomness or file writes."""
    register = case.geometry.ids
    couplings = {
        term.name: couple_pair(case.geometry, term.support, term.strength) for term in case.terms
    }
    operations = {
        term.name: PauliOperation(term.support, term.paulis, couplings[term.name].angle)
        for term in case.terms
    }
    generators = {name: op.generator(register) for name, op in operations.items()}
    operators = {name: op.unitary(register) for name, op in operations.items()}
    total = compose(tuple(operators[name] for name in case.schedule), 2 ** len(register))
    final_state = validate_state(total @ case.initial_state)
    rho = density(final_state)
    reduced = {name: partial_trace(rho, (i,)) for i, name in enumerate(register)}
    densities = {"full": rho, **{f"reduced:{key}": value for key, value in reduced.items()}}
    identity = np.eye(total.shape[0])
    errors = ConsistencyErrors(
        operation_unitarity={
            key: float(np.linalg.norm(value.conj().T @ value - identity))
            for key, value in operators.items()
        },
        composition_unitarity=float(np.linalg.norm(total.conj().T @ total - identity)),
        normalization=float(abs(np.linalg.norm(final_state) - 1)),
        hermiticity={key: float(np.linalg.norm(v - v.conj().T)) for key, v in densities.items()},
        trace={key: float(abs(np.trace(v) - 1)) for key, v in densities.items()},
        positivity={
            key: max(0.0, float(-np.linalg.eigvalsh(v).min())) for key, v in densities.items()
        },
    )
    return EvaluationResult(
        register=register,
        schedule=case.schedule,
        couplings=couplings,
        intersections={name: value.intersection for name, value in couplings.items()},
        angles={name: value.angle for name, value in couplings.items()},
        generators=generators,
        operators=operators,
        total_operator=total,
        final_state=final_state,
        final_density=rho,
        reduced_densities=reduced,
        entropies={key: entropy(value) for key, value in reduced.items()},
        observables={name: expectation(rho, value) for name, value in case.observables.items()},
        errors=errors,
    )
