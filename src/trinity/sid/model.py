"""Definitions, epoch manifests and historical records; no mutable nested collections."""

from dataclasses import dataclass
from enum import StrEnum

from .types import Domain, UnitSpec, ValueType, canonical


def identifier(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("nonempty identifier required")


@dataclass(frozen=True, slots=True, order=True)
class VariableKey:
    world_id: str
    task_id: str
    variable_id: str

    def __post_init__(self):
        for value in (self.world_id, self.task_id, self.variable_id):
            identifier(value)


@dataclass(frozen=True, slots=True)
class VariableDefinition:
    key: VariableKey
    authority_id: str
    value_type: ValueType = ValueType.FLOAT64
    unit: UnitSpec = UnitSpec()
    domain: Domain = Domain()
    role: str = "input"

    def __post_init__(self):
        identifier(self.authority_id)
        if (
            not isinstance(self.key, VariableKey)
            or not isinstance(self.unit, UnitSpec)
            or not isinstance(self.domain, Domain)
        ):
            raise ValueError("immutable variable key, unit and domain required")
        object.__setattr__(self, "value_type", ValueType(self.value_type))
        if self.role not in {"input", "derived", "imported"}:
            raise ValueError("unsupported variable role")


@dataclass(frozen=True, slots=True)
class Derivation:
    operation_id: str
    operator_id: str
    inputs: tuple[VariableKey, ...]
    outputs: tuple[VariableKey, ...]
    operator_revision: int = 1
    parameters: tuple[tuple[str, int | float | bool | str], ...] = ()
    estimated_cost: float = 1.0

    def __post_init__(self):
        identifier(self.operation_id)
        identifier(self.operator_id)
        object.__setattr__(self, "inputs", tuple(self.inputs))
        object.__setattr__(self, "outputs", tuple(self.outputs))
        parameters = tuple(sorted(tuple(p) for p in self.parameters))
        if any(type(v) not in (int, float, bool, str) for _, v in parameters):
            raise ValueError("scalar operator parameters required")
        if len({k for k, _ in parameters}) != len(parameters):
            raise ValueError("duplicate operator parameters")
        canonical(parameters)
        object.__setattr__(self, "parameters", parameters)
        if (
            type(self.operator_revision) is not int
            or self.operator_revision < 1
            or not self.outputs
            or len(set(self.outputs)) != len(self.outputs)
            or not 0 <= self.estimated_cost < float("inf")
        ):
            raise ValueError("invalid derivation")


@dataclass(frozen=True, slots=True)
class SidPlan:
    world_id: str
    task_id: str
    revision: int
    owner_id: str
    variables: tuple[VariableDefinition, ...]
    derivations: tuple[Derivation, ...]

    def __post_init__(self):
        for value in (self.world_id, self.task_id, self.owner_id):
            identifier(value)
        if type(self.revision) is not int or self.revision < 1:
            raise ValueError("positive plan revision required")
        object.__setattr__(self, "variables", tuple(self.variables))
        object.__setattr__(self, "derivations", tuple(self.derivations))


@dataclass(frozen=True, slots=True, order=True)
class ValueRef:
    value_id: str
    key: VariableKey
    revision: int

    def __post_init__(self):
        identifier(self.value_id)
        if type(self.revision) is not int or self.revision < 1:
            raise ValueError("positive variable revision required")


@dataclass(frozen=True, slots=True)
class ValidationRecord:
    validator_id: str
    passed: bool
    statement: str


@dataclass(frozen=True, slots=True)
class ValueRecord:
    ref: ValueRef
    value: int | float | bool
    authority_id: str
    producer_id: str
    plan_digest: str
    epoch_id: str
    operation_id: str
    attempt_id: str
    inputs: tuple[ValueRef, ...]
    source_refs: tuple[ValueRef, ...]
    signature: str
    validation: ValidationRecord
    origin: ValueRef | None = None

    def __post_init__(self):
        object.__setattr__(self, "inputs", tuple(self.inputs))
        object.__setattr__(self, "source_refs", tuple(self.source_refs))


@dataclass(frozen=True, slots=True)
class TemporalValueRecord(ValueRecord):
    """A new state source with a retained historical origin, not an instantaneous read."""

    previous: ValueRef | None = None


@dataclass(frozen=True, slots=True)
class EpochSpec:
    epoch_id: str
    plan_digest: str
    sources: tuple[ValueRef, ...]
    outputs: tuple[VariableKey, ...]
    owner_id: str
    deadline: float
    max_operations: int = 10000

    def __post_init__(self):
        for value in (self.epoch_id, self.plan_digest, self.owner_id):
            identifier(value)
        if (
            type(self.max_operations) is not int
            or self.max_operations < 0
            or type(self.deadline) not in (int, float)
            or not 0 < self.deadline < float("inf")
        ):
            raise ValueError("finite deadline and nonnegative integer operation budget required")
        object.__setattr__(self, "sources", tuple(self.sources))
        object.__setattr__(self, "outputs", tuple(self.outputs))


class DemandState(StrEnum):
    WAITING = "WAITING"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"
    FAILED = "FAILED"


@dataclass(frozen=True, slots=True)
class SidResult:
    epoch_id: str
    state: DemandState
    records: tuple[ValueRecord, ...]
    reason: str
    executions: int
    reuses: int
