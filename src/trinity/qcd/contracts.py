"""Immutable exchange contracts for the finite Trinity-QCD profile.

Arrays are copied into immutable byte buffers, rather than merely setting a flag
on caller-owned storage. The frozen contracts never retain a mutable input view.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, fields, is_dataclass
from numbers import Integral
from typing import Any

import numpy as np

SCHEMA_VERSION = "trinity-qcd-1.0"
NUMERIC_TOL = 1e-10


class QCDValidationError(ValueError):
    """A formal precondition is not satisfied; no silent repair is performed."""


def immutable_array(value: Any, dtype: Any = float) -> np.ndarray:
    if np.dtype(dtype).kind == "f" and np.iscomplexobj(value):
        if np.any(np.asarray(value).imag != 0):
            raise QCDValidationError("complex values are not valid real contract fields")
    array = np.asarray(value, dtype=dtype)
    if not np.all(np.isfinite(array)):
        raise QCDValidationError("non-finite array")
    return np.frombuffer(array.tobytes(), dtype=array.dtype).reshape(array.shape)


def real_array(value: Any) -> np.ndarray:
    if np.iscomplexobj(value) and np.any(np.asarray(value).imag != 0):
        raise QCDValidationError("expected real values, not complex values")
    array = np.asarray(value, dtype=float)
    if not np.all(np.isfinite(array)):
        raise QCDValidationError("non-finite real array")
    return array


def require_id(value: str, label: str = "id") -> None:
    if not isinstance(value, str) or not value.strip():
        raise QCDValidationError(f"{label} must be a nonempty string")


def require_integer(value: int, label: str, minimum: int = 0) -> None:
    if isinstance(value, bool) or not isinstance(value, Integral) or value < minimum:
        raise QCDValidationError(f"{label} must be an integer >= {minimum}")


def canonical_value(value: Any) -> Any:
    """JSON exchange: complex scalars use [real, imaginary], rows stay ordered."""
    if isinstance(value, np.ndarray):
        return canonical_value(value.tolist())
    if is_dataclass(value) and not isinstance(value, type):
        return {field.name: canonical_value(getattr(value, field.name)) for field in fields(value)}
    if isinstance(value, dict):
        return {str(key): canonical_value(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [canonical_value(item) for item in value]
    if isinstance(value, complex):
        return [value.real, value.imag]
    if isinstance(value, np.generic):
        return canonical_value(value.item())
    return value


def content_hash(value: Any) -> str:
    payload = json.dumps(
        canonical_value(value), sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


@dataclass(frozen=True)
class QuantumSignature:
    data_dimension: int
    workspace_dimension: int = 1
    register_order: tuple[str, ...] = ("D", "W")
    controlled: bool = True
    phase_convention: str = "matrix-elements-fixed"
    inverse_available: bool = True

    def __post_init__(self) -> None:
        require_integer(self.data_dimension, "data dimension", 1)
        require_integer(self.workspace_dimension, "workspace dimension", 1)
        object.__setattr__(self, "register_order", tuple(self.register_order))
        if len(set(self.register_order)) != len(self.register_order) or not self.register_order:
            raise QCDValidationError("register names must be unique and nonempty")
        for name in self.register_order:
            require_id(name, "register")
        require_id(self.phase_convention, "phase convention")

    @property
    def dimension(self) -> int:
        return self.data_dimension * self.workspace_dimension


@dataclass(frozen=True)
class CloudState:
    masses: np.ndarray
    logits: np.ndarray
    phases: np.ndarray
    model_revision: int = 0
    unit: str = "relevance"

    def __post_init__(self) -> None:
        for name in ("masses", "logits", "phases"):
            object.__setattr__(self, name, immutable_array(getattr(self, name)))
        if self.masses.ndim != 1 or self.logits.shape != self.masses.shape:
            raise QCDValidationError("cloud arrays must be matching vectors")
        if self.phases.shape != self.masses.shape or np.any(self.masses < 0):
            raise QCDValidationError("invalid masses or phases")
        require_integer(self.model_revision, "model revision")
        require_id(self.unit, "mass unit")


@dataclass(frozen=True)
class EligibilitySnapshot:
    reference_ids: tuple[str, ...]
    eligible: np.ndarray
    catalog_version: int
    structure_hash: str
    reasons: tuple[str | None, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, "reference_ids", tuple(self.reference_ids))
        raw = np.asarray(self.eligible)
        if raw.ndim != 1 or not np.all((raw == 0) | (raw == 1)):
            raise QCDValidationError("eligibility is a binary vector")
        object.__setattr__(self, "eligible", immutable_array(raw, bool))
        if len(self.reference_ids) != len(raw) or len(set(self.reference_ids)) != len(raw):
            raise QCDValidationError("eligibility IDs must match and be unique")
        for ref_id in self.reference_ids:
            require_id(ref_id, "reference id")
        require_integer(self.catalog_version, "catalog version")
        require_id(self.structure_hash, "structure hash")
        reasons = tuple(self.reasons) or (None,) * len(raw)
        if len(reasons) != len(raw):
            raise QCDValidationError("one eligibility reason per reference")
        object.__setattr__(self, "reasons", reasons)


@dataclass(frozen=True)
class ParticipationDistribution:
    weights: np.ndarray
    eligible: np.ndarray
    profile: str
    fallback: str | None = None
    abstain: bool = False

    def __post_init__(self) -> None:
        weights = immutable_array(self.weights)
        raw_eligible = np.asarray(self.eligible)
        if not np.all((raw_eligible == 0) | (raw_eligible == 1)):
            raise QCDValidationError("eligibility must be binary")
        eligible = immutable_array(raw_eligible, bool)
        if self.profile not in ("C0", "C1", "C2", "C3"):
            raise QCDValidationError("invalid participation profile")
        if weights.ndim != 1 or weights.shape != eligible.shape or np.any(weights < 0):
            raise QCDValidationError("invalid participation vectors")
        if np.any(weights[~eligible] != 0):
            raise QCDValidationError("ineligible participation")
        if self.abstain:
            if np.any(eligible) or np.any(weights):
                raise QCDValidationError("abstention requires empty eligible support")
        elif not np.any(eligible) or abs(float(weights.sum()) - 1) > NUMERIC_TOL:
            raise QCDValidationError("participation must sum to one")
        object.__setattr__(self, "weights", weights)
        object.__setattr__(self, "eligible", eligible)


@dataclass(frozen=True)
class EpisodePlan:
    episode_id: str
    eligibility: EligibilitySnapshot
    distribution: ParticipationDistribution
    phases: np.ndarray
    operation_versions: tuple[int, ...]
    signature: QuantumSignature
    catalog_hash: str
    model_revision: int = 0
    seed: int = 0
    recombiner: str = "fourier-fixed-catalog"
    schema_version: str = SCHEMA_VERSION
    data_state: np.ndarray | None = None
    recombiner_matrix: np.ndarray | None = None
    measurement_effects: np.ndarray | None = None

    def __post_init__(self) -> None:
        require_id(self.episode_id, "episode id")
        require_id(self.catalog_hash, "catalog hash")
        object.__setattr__(self, "phases", immutable_array(self.phases))
        object.__setattr__(self, "operation_versions", tuple(self.operation_versions))
        count = len(self.eligibility.reference_ids)
        if self.phases.shape != (count,) or len(self.operation_versions) != count:
            raise QCDValidationError("plan arrays must retain catalog labels")
        if not np.array_equal(self.eligibility.eligible, self.distribution.eligible):
            raise QCDValidationError("plan eligibility and participation disagree")
        for version in self.operation_versions:
            require_integer(version, "operation version")
        require_integer(self.model_revision, "model revision")
        require_integer(self.seed, "seed")
        if self.schema_version != SCHEMA_VERSION:
            raise QCDValidationError("unsupported episode schema")
        require_id(self.recombiner, "recombiner")
        if self.recombiner_matrix is None and self.recombiner != "fourier-fixed-catalog":
            raise QCDValidationError("a custom recombiner requires its explicit matrix")
        # Local import avoids a module cycle while enforcing the same numeric contract.
        from .quantum import density_matrix, povm, unitary

        if self.data_state is not None:
            state = immutable_array(self.data_state, complex)
            density_matrix(state, self.signature.dimension)
            object.__setattr__(self, "data_state", state)
        if self.recombiner_matrix is not None:
            matrix = immutable_array(self.recombiner_matrix, complex)
            unitary(matrix, count)
            object.__setattr__(self, "recombiner_matrix", matrix)
        if self.measurement_effects is not None:
            effects = immutable_array(self.measurement_effects, complex)
            povm(effects, count * self.signature.dimension)
            object.__setattr__(self, "measurement_effects", effects)

    @property
    def plan_hash(self) -> str:
        return content_hash(self)


@dataclass(frozen=True)
class EpisodeOutcome:
    episode_id: str
    plan_hash: str
    probabilities: np.ndarray
    source_kind: str = "exact_simulation"
    evaluation_count: int = 1
    shots: int | None = None
    failures: int = 0
    validity_status: str = "pass"

    def __post_init__(self) -> None:
        require_id(self.episode_id)
        require_id(self.plan_hash)
        probabilities = immutable_array(self.probabilities)
        if np.any(probabilities < -NUMERIC_TOL):
            raise QCDValidationError("negative outcome probability")
        if abs(float(probabilities.sum()) - 1) > NUMERIC_TOL:
            raise QCDValidationError("outcome probabilities do not sum to one")
        require_integer(self.evaluation_count, "evaluation count")
        require_integer(self.failures, "failures")
        if self.shots is not None:
            require_integer(self.shots, "shots")
        if self.validity_status not in ("pass", "fail", "invalid", "abstain"):
            raise QCDValidationError("invalid outcome validity status")
        if self.source_kind not in ("exact_simulation", "shot_simulation", "hardware"):
            raise QCDValidationError("invalid outcome source kind")
        if self.source_kind == "exact_simulation" and self.shots is not None:
            raise QCDValidationError("exact probabilities are not physical or sampled shots")
        object.__setattr__(self, "probabilities", probabilities)


@dataclass(frozen=True)
class RewardBatch:
    batch_id: str
    episode_id: str
    plan_hash: str
    catalog_version: int
    model_revision: int
    reward: float
    attempts: int
    failures: int

    def __post_init__(self) -> None:
        for value in (self.batch_id, self.episode_id, self.plan_hash):
            require_id(value)
        if not np.isfinite(self.reward):
            raise QCDValidationError("non-finite reward")
        for name in ("catalog_version", "model_revision", "attempts", "failures"):
            require_integer(getattr(self, name), name)
        if self.failures > self.attempts:
            raise QCDValidationError("failures exceed attempts")


@dataclass(frozen=True)
class ParameterUpdate:
    batch_id: str
    base_revision: int
    catalog_version: int
    gradient: np.ndarray

    def __post_init__(self) -> None:
        require_id(self.batch_id)
        require_integer(self.base_revision, "base revision")
        require_integer(self.catalog_version, "catalog version")
        gradient = immutable_array(self.gradient)
        if gradient.ndim != 1:
            raise QCDValidationError("gradient must be a vector")
        object.__setattr__(self, "gradient", gradient)

    def validate_base(self, revision: int, catalog_version: int) -> None:
        if self.base_revision != revision or self.catalog_version != catalog_version:
            raise QCDValidationError("stale parameter update")
