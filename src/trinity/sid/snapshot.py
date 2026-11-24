"""Read-only execution views. These carry references, never mutable store objects."""

from dataclasses import dataclass

from trinity.scheduling import Candidate, DispatchProposal, ResourceSnapshot, WorkKey

from .model import ValueRef, VariableKey

__all__ = [
    "Candidate",
    "DispatchProposal",
    "ResourceSnapshot",
    "WorkKey",
    "OperationSnapshot",
    "ExecutionSnapshot",
]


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
