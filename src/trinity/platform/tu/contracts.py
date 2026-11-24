"""Immutable interchange; evaluators own private state, not policies."""

from dataclasses import asdict, dataclass
from enum import StrEnum
from typing import Protocol

from trinity.qcd.audit import digest


class Status(StrEnum):
    COMPLETED_VALID = "COMPLETED_VALID"
    COMPLETED_INVALID = "COMPLETED_INVALID"
    TIMEOUT = "TIMEOUT"
    OOM = "OOM"
    RUNTIME_ERROR = "RUNTIME_ERROR"
    UNSUPPORTED = "UNSUPPORTED"
    BLOCKED_BY_IMPLEMENTATION = "BLOCKED_BY_IMPLEMENTATION"
    CANCELLED = "CANCELLED"


@dataclass(frozen=True)
class ExperimentSpec:
    id: str
    primary: tuple[str, ...]
    controls: tuple[str, ...]
    sizes: tuple[int, ...]
    families: tuple[str, ...]
    version: int = 1


@dataclass(frozen=True)
class InstanceBundle:
    experiment_id: str
    instance_id: str
    seed_environment: int
    public: dict
    evaluator: dict
    events: tuple[dict, ...] = ()

    @property
    def sha256(self):
        return digest(asdict(self))


@dataclass(frozen=True)
class Observation:
    tick: int
    revision: int
    ready: tuple[dict, ...]
    resources: tuple[int, ...]
    processors: tuple[tuple[int, int, bool], ...]
    catalog: tuple[dict, ...] = ()

    def __post_init__(self):
        from types import MappingProxyType

        for name in ("ready", "catalog"):
            object.__setattr__(
                self,
                name,
                tuple(
                    MappingProxyType(
                        {k: tuple(v) if isinstance(v, list) else v for k, v in row.items()}
                    )
                    for row in getattr(self, name)
                ),
            )


@dataclass(frozen=True)
class Proposal:
    kind: str
    task: str = ""
    processor: int = 0
    revision: int = 0
    payload: tuple = ()


class DomainGate(Protocol):
    def admit(self, proposal: Proposal) -> str | None: ...


class ExperimentAdapter(Protocol):
    def execute(self, instance: InstanceBundle, configuration: dict) -> dict: ...


@dataclass(frozen=True)
class MetricRecord:
    value: float | int | None
    unit: str
    phase: str
    method: str
    denominator: float | int | None = None
    applicability: str = "MEASURED"
    reason: str = ""

    def __post_init__(self):
        import math

        if self.applicability not in ("MEASURED", "NOT_APPLICABLE", "UNAVAILABLE"):
            raise ValueError("unknown metric applicability")
        if self.applicability == "MEASURED":
            if type(self.value) not in (int, float) or not math.isfinite(self.value):
                raise ValueError("measured metric requires a finite value")
        elif self.value is not None or not self.reason:
            raise ValueError("absent metric requires null and a reason")


@dataclass(frozen=True)
class RunOutcome:
    status: Status
    success: bool
    correct: bool
    metrics: dict
    trace: tuple
    logical: dict

    @property
    def logical_hash(self):
        return digest(self.logical)
