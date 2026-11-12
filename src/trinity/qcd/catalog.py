"""Versioned services, authorization, and deterministic frozen episode plans."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .contracts import (
    EligibilitySnapshot,
    EpisodeOutcome,
    EpisodePlan,
    ParticipationDistribution,
    QCDValidationError,
    QuantumSignature,
    content_hash,
    immutable_array,
    require_id,
    require_integer,
)
from .geometry import WorldRegistry


@dataclass(frozen=True)
class Operation:
    id: str
    owner_id: str
    version: int
    matrix: np.ndarray
    signature: QuantumSignature
    cost: float = 1.0

    def __post_init__(self) -> None:
        require_id(self.id, "operation id")
        require_id(self.owner_id, "owner id")
        matrix = immutable_array(self.matrix, complex)
        dimension = self.signature.dimension
        if matrix.shape != (dimension, dimension):
            raise QCDValidationError("operation and signature dimensions disagree")
        if np.linalg.norm(matrix.conj().T @ matrix - np.eye(dimension), ord=2) > 1e-10:
            raise QCDValidationError("coherent operation must be unitary")
        require_integer(self.version, "operation version")
        if not np.isfinite(self.cost) or self.cost < 0:
            raise QCDValidationError("invalid operation cost")
        object.__setattr__(self, "matrix", matrix)


@dataclass(frozen=True)
class OperationalReference:
    id: str
    origin_id: str
    owner_id: str
    operation_id: str
    operation_version: int
    region: int
    witness_hash: str
    mediator_id: str | None = None
    route: tuple[str, ...] = ()
    permissions: tuple[str, ...] = ()
    expires_at: float | None = None
    revoked: bool = False

    def __post_init__(self) -> None:
        for value in (self.id, self.origin_id, self.owner_id, self.operation_id, self.witness_hash):
            require_id(value)
        require_integer(self.operation_version, "operation version")
        require_integer(self.region, "region")
        if self.region not in range(8):
            raise QCDValidationError("invalid region")
        if self.expires_at is not None and not np.isfinite(self.expires_at):
            raise QCDValidationError("non-finite permission expiry")
        object.__setattr__(self, "route", tuple(self.route))
        object.__setattr__(self, "permissions", tuple(self.permissions))
        for value in (*self.route, *self.permissions):
            require_id(value)


Reference = OperationalReference


@dataclass(frozen=True)
class OperationCatalog:
    operations: tuple[Operation, ...]
    references: tuple[OperationalReference, ...]
    version: int = 0

    def __post_init__(self) -> None:
        for name in ("operations", "references"):
            object.__setattr__(self, name, tuple(getattr(self, name)))
            ids = [item.id for item in getattr(self, name)]
            if len(ids) != len(set(ids)):
                raise QCDValidationError(f"duplicate {name} IDs")
        require_integer(self.version, "catalog version")

    @property
    def catalog_hash(self) -> str:
        return content_hash(self)

    def operation(self, operation_id: str) -> Operation:
        for operation in self.operations:
            if operation.id == operation_id:
                return operation
        raise QCDValidationError(f"unknown operation {operation_id}")

    def eligibility(
        self,
        registry: WorldRegistry,
        permissions: tuple[str, ...] = (),
        now: float = 0.0,
        coherent: bool = True,
        signature: QuantumSignature | None = None,
    ) -> EligibilitySnapshot:
        if not np.isfinite(now):
            raise QCDValidationError("non-finite episode clock")
        reasons: list[str | None] = []
        granted = set(permissions)
        for ref in self.references:
            reason = None
            try:
                origin = registry.module(ref.origin_id)
                owner = registry.module(ref.owner_id)
                operation = self.operation(ref.operation_id)
                registry.validate_route(ref.origin_id, ref.owner_id, ref.route)
                if ref.witness_hash != registry.snapshot_hash:
                    reason = "stale_geometric_witness"
                elif ref.revoked or not origin.active or not owner.active:
                    reason = "revoked"
                elif any(not registry.module(host).active for host in ref.route):
                    reason = "host_boundary_revoked"
                elif ref.expires_at is not None and now >= ref.expires_at:
                    reason = "expired_permission"
                elif operation.owner_id != ref.owner_id:
                    reason = "owner_mismatch"
                elif operation.version != ref.operation_version:
                    reason = "operation_version_mismatch"
                elif not (
                    set(ref.permissions) | {f"boundary:{host}" for host in ref.route}
                ).issubset(granted):
                    reason = "unauthorized"
                elif coherent and not operation.signature.controlled:
                    reason = "coherent_control_unavailable"
                elif signature is not None and operation.signature != signature:
                    reason = "signature_mismatch"
                elif origin.id != owner.id and origin.world_id == owner.world_id:
                    if ref.mediator_id is None:
                        reason = "regional_mediator_missing"
                    else:
                        mediator = registry.module(ref.mediator_id)
                        if (
                            not mediator.active
                            or mediator.world_id != origin.world_id
                            or not {origin.id, owner.id}.issubset(mediator.parents)
                        ):
                            reason = "invalid_regional_mediator"
            except QCDValidationError as exc:
                reason = str(exc)
            reasons.append(reason)
        return EligibilitySnapshot(
            tuple(ref.id for ref in self.references),
            np.array([reason is None for reason in reasons]),
            self.version,
            registry.snapshot_hash,
            tuple(reasons),
        )


ReferenceCatalog = OperationCatalog


def make_plan(
    catalog: OperationCatalog,
    registry: WorldRegistry,
    distribution: ParticipationDistribution,
    phases: object,
    episode_id: str,
    *,
    permissions: tuple[str, ...] = (),
    now: float = 0.0,
    model_revision: int = 0,
    seed: int = 0,
    data_state: object | None = None,
    recombiner_matrix: object | None = None,
    measurement_effects: object | None = None,
) -> EpisodePlan:
    eligibility = catalog.eligibility(registry, permissions, now)
    if not np.array_equal(eligibility.eligible, distribution.eligible):
        raise QCDValidationError("participation was built for a different eligibility snapshot")
    eligible_ops = [
        catalog.operation(ref.operation_id)
        for ref, allowed in zip(catalog.references, eligibility.eligible, strict=True)
        if allowed
    ]
    signature = eligible_ops[0].signature if eligible_ops else QuantumSignature(1)
    if any(operation.signature != signature for operation in eligible_ops):
        raise QCDValidationError("coherent alternatives need a common explicit signature")
    return EpisodePlan(
        episode_id,
        eligibility,
        distribution,
        np.asarray(phases),
        tuple(ref.operation_version for ref in catalog.references),
        signature,
        catalog.catalog_hash,
        model_revision,
        seed,
        recombiner="custom" if recombiner_matrix is not None else "fourier-fixed-catalog",
        data_state=data_state,
        recombiner_matrix=recombiner_matrix,
        measurement_effects=measurement_effects,
    )


def validate_plan(
    plan: EpisodePlan,
    catalog: OperationCatalog,
    registry: WorldRegistry,
    *,
    permissions: tuple[str, ...] = (),
    now: float = 0.0,
) -> None:
    if (
        plan.catalog_hash != catalog.catalog_hash
        or plan.eligibility.catalog_version != catalog.version
    ):
        raise QCDValidationError("stale catalog plan")
    if plan.eligibility.structure_hash != registry.snapshot_hash:
        raise QCDValidationError("stale structure plan")
    current = catalog.eligibility(registry, permissions, now)
    if current.reference_ids != plan.eligibility.reference_ids:
        raise QCDValidationError("plan reference labels differ from the frozen catalog")
    if plan.operation_versions != tuple(ref.operation_version for ref in catalog.references):
        raise QCDValidationError("plan operation versions differ from the frozen catalog")
    if not np.array_equal(current.eligible, plan.eligibility.eligible):
        raise QCDValidationError("plan authorization expired or changed")
    for ref, allowed in zip(catalog.references, current.eligible, strict=True):
        if allowed and catalog.operation(ref.operation_id).signature != plan.signature:
            raise QCDValidationError("plan signature differs from authorized operations")


def plan_operations(plan: EpisodePlan, catalog: OperationCatalog) -> np.ndarray:
    """Fixed label embedding; unavailable alternatives receive identity, weight zero."""
    if plan.catalog_hash != catalog.catalog_hash:
        raise QCDValidationError("stale catalog plan")
    if plan.distribution.abstain:
        raise QCDValidationError("abstaining plan does not prepare a quantum state")
    return np.stack(
        [
            catalog.operation(ref.operation_id).matrix
            if allowed
            else np.eye(plan.signature.dimension, dtype=complex)
            for ref, allowed in zip(catalog.references, plan.eligibility.eligible, strict=True)
        ]
    )


def execute_plan(
    plan: EpisodePlan,
    catalog: OperationCatalog,
    registry: WorldRegistry,
    *,
    permissions: tuple[str, ...] = (),
    now: float = 0.0,
) -> EpisodeOutcome | None:
    """Validate before preparation; an empty eligible catalog produces abstention.

    The returned exact outcome records an evaluation, not invented physical shots.
    Subsequent revocation must mark an outcome invalid in the supervising runtime;
    this synchronous function cannot rewrite a previously returned state or plan.
    """
    from .quantum import execute, execute_density, measure

    validate_plan(plan, catalog, registry, permissions=permissions, now=now)
    if plan.distribution.abstain:
        return None
    operations = plan_operations(plan, catalog)
    if plan.measurement_effects is None:
        probabilities = execute(
            operations,
            plan.distribution.weights,
            plan.phases,
            plan.data_state,
            plan.recombiner_matrix,
        )
    else:
        state = execute_density(
            operations,
            plan.distribution.weights,
            plan.phases,
            plan.data_state,
            plan.recombiner_matrix,
        )
        probabilities = measure(state, plan.measurement_effects)
    return EpisodeOutcome(plan.episode_id, plan.plan_hash, probabilities)
