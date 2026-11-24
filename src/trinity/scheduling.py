"""Immutable scheduling contracts, independent of an incremental store."""

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True, slots=True, order=True)
class WorkKey:
    world_id: str
    task_id: str
    plan_digest: str
    epoch_id: str
    operation_id: str

    def __post_init__(self):
        if any(
            not isinstance(v, str) or not v.strip()
            for v in (
                self.world_id,
                self.task_id,
                self.plan_digest,
                self.epoch_id,
                self.operation_id,
            )
        ):
            raise ValueError("nonempty identifier required")


@dataclass(frozen=True, slots=True)
class ResourceSnapshot:
    capacity: int
    occupied: int
    queued: int

    @property
    def available(self):
        return max(0, self.capacity - self.occupied)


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


class WorkPolicy(Protocol):
    def rank(self, candidates, field, resources, *, mapping=None) -> DispatchProposal: ...


class WorkProvider(Protocol):
    def snapshot(self, epoch_id): ...


class ResponsibilityProvider(Protocol):
    def compile(self, compiled_plan, topology, *, snapshot): ...


class ConventionalPolicy:
    """No relevance field or CRC state is allocated for conventional ordering."""

    def __init__(self, mode="sid"):
        if mode not in ("sid", "fifo"):
            raise ValueError("unknown conventional policy")
        self.mode = mode

    def rank(self, candidates, field, resources, *, mapping=None):
        key = (
            (lambda c: (c.age,))
            if self.mode == "fifo"
            else (lambda c: (c.estimated_seconds, c.key))
        )
        return DispatchProposal(tuple(c.key for c in sorted(candidates, key=key)), self.mode)
