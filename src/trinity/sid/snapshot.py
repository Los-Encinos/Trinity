"""Read-only execution views. These carry references, never mutable store objects."""

from dataclasses import dataclass

from .model import ValueRef, VariableKey, identifier


@dataclass(frozen=True, slots=True, order=True)
class WorkKey:
    world_id: str
    task_id: str
    plan_digest: str
    epoch_id: str
    operation_id: str

    def __post_init__(self):
        for value in (
            self.world_id,
            self.task_id,
            self.plan_digest,
            self.epoch_id,
            self.operation_id,
        ):
            identifier(value)


@dataclass(frozen=True, slots=True)
class OperationSnapshot:
    key: WorkKey
    inputs: tuple[VariableKey, ...]
    outputs: tuple[VariableKey, ...]
    state: str
    estimated_seconds: float
    region_id: str
    required_outputs: tuple[VariableKey, ...]
    reason: str = ""

    def __post_init__(self):
        for name in ("inputs", "outputs", "required_outputs"):
            object.__setattr__(self, name, tuple(getattr(self, name)))


@dataclass(frozen=True, slots=True)
class ResourceSnapshot:
    capacity: int
    occupied: int
    queued: int

    @property
    def available(self):
        return max(0, self.capacity - self.occupied)


@dataclass(frozen=True, slots=True)
class ExecutionSnapshot:
    epoch_id: str
    plan_digest: str
    state: str
    deadline: float
    sources: tuple[ValueRef, ...]
    satisfied: tuple[ValueRef, ...]
    outputs: tuple[VariableKey, ...]
    operations: tuple[OperationSnapshot, ...]
    resources: ResourceSnapshot
    sequence: int

    def __post_init__(self):
        for name in ("sources", "satisfied", "outputs", "operations"):
            object.__setattr__(self, name, tuple(getattr(self, name)))


@dataclass(frozen=True, slots=True)
class Candidate:
    key: WorkKey
    estimated_seconds: float
    deadline: float
    age: int


@dataclass(frozen=True, slots=True)
class DispatchProposal:
    tasks: tuple[WorkKey, ...]
    reason: str

    def __post_init__(self):
        object.__setattr__(self, "tasks", tuple(self.tasks))
