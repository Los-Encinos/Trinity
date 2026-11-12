"""Immutable interchange records. Future events never enter Observation."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Literal, Protocol

Point = tuple[float, float, float]
Kind = Literal["locate", "authorize", "prepare", "pick", "carry", "release", "wait"]


@dataclass(frozen=True)
class Provider:
    id: str
    semantic_id: int
    kind: Kind
    center: Point
    radius: float
    host: str
    version: int = 0
    active: bool = True
    permission: bool = True
    expires_at: int = 10000
    needs_preparation: bool = False
    preference: int = 0


@dataclass(frozen=True)
class TaskState:
    located: bool = False
    authorized: bool = False
    prepared: bool = False
    holding: bool = False
    transported: bool = False
    delivered: bool = False


@dataclass(frozen=True)
class Event:
    step: int
    boundary: Literal["before_observation", "before_execution"]
    kind: str
    target: int = 0
    value: object = None


@dataclass(frozen=True)
class Scenario:
    scenario_id: str
    world_seed: int
    independent_unit_id: str
    split: str
    template: int
    family: str
    spatial_stratum: str
    scale: int
    horizon: int
    providers: tuple[Provider, ...]
    events: tuple[Event, ...]
    origin: Point = (0.0, 0.0, 0.0)
    destination: Point = (3.0, 0.0, 0.0)
    impossible: bool = False
    no_locality: bool = False

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, value: dict) -> Scenario:
        data = dict(value)
        data["providers"] = tuple(
            Provider(**{**p, "center": tuple(p["center"])}) for p in data["providers"]
        )
        data["events"] = tuple(Event(**e) for e in data["events"])
        for name in ("origin", "destination"):
            data[name] = tuple(data[name])
        return cls(**data)


@dataclass(frozen=True)
class Observation:
    """All arms see the same current authorized public state, never the event schedule."""

    state: TaskState
    providers: tuple[Provider, ...]
    step: int
    revision: int
    context: int
    origin: Point
    destination: Point
    no_locality: bool


@dataclass(frozen=True)
class ActionProposal:
    kind: Kind
    provider_id: str | None
    revision: int
    operation_version: int = 0
    route: tuple[str, ...] = ()


@dataclass(frozen=True)
class StepOutcome:
    executed: bool
    reason: str | None
    state: TaskState


@dataclass(frozen=True)
class OracleResult:
    scenario_id: str
    status: Literal["solvable", "unsolvable", "unknown"]
    witness: tuple[tuple[int, int | None], ...]
    certificate_hash: str
    method: str


@dataclass(frozen=True)
class RunRecord:
    run_id: str
    scenario_id: str
    world_seed: int
    arm_id: str
    success_valid: bool
    failure_reason: str | None


class Policy(Protocol):
    def scores(self, inputs: object) -> object: ...


class SpatialIndex(Protocol):
    def query(self, point: Point) -> tuple[str, ...]: ...
