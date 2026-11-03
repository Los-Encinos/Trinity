"""Immutable CRC data; relevance, confidence and cost have distinct meanings."""

import math
from dataclasses import dataclass

from trinity.sid.snapshot import WorkKey


def nonnegative(value):
    if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
        raise ValueError("finite nonnegative value required")
    return value


@dataclass(frozen=True, slots=True)
class Signal:
    work: WorkKey
    relevance: float
    cost_seconds: float
    origin: str
    quality: str = "declared"
    residual: float | None = None
    gain: float | None = None

    def __post_init__(self):
        nonnegative(self.relevance)
        nonnegative(self.cost_seconds)
        for value in (self.residual, self.gain):
            if value is not None:
                nonnegative(value)


@dataclass(frozen=True, slots=True)
class SignalBatch:
    scope: str
    sequence: int
    signals: tuple[Signal, ...]
    estimator: str = "demand-criticality-v1"

    def __post_init__(self):
        object.__setattr__(self, "signals", tuple(self.signals))
        if not isinstance(self.scope, str) or not self.scope:
            raise ValueError("nonempty observation scope required")
        if type(self.sequence) is not int or self.sequence < 0:
            raise ValueError("nonnegative observation sequence required")
        if len({s.work for s in self.signals}) != len(self.signals):
            raise ValueError("duplicate work observation")
        if any(s.work.epoch_id != self.scope for s in self.signals):
            raise ValueError("observation scope mismatch")


@dataclass(frozen=True, slots=True)
class FieldSnapshot:
    scope: str
    sequence: int
    mapping_version: str
    estimator: str
    signals: tuple[Signal, ...]
    masses: tuple[tuple[str, float], ...]
    expires_at: float = 1e300

    def __post_init__(self):
        object.__setattr__(self, "signals", tuple(self.signals))
        object.__setattr__(self, "masses", tuple(tuple(pair) for pair in self.masses))
        if len({r for r, _ in self.masses}) != len(self.masses):
            raise ValueError("duplicate aggregate region")
        for _, mass in self.masses:
            nonnegative(mass)
        nonnegative(self.expires_at)

    @property
    def total(self):
        return math.fsum(m for _, m in self.masses)
