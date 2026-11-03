"""Sparse responsibility kernel, normalized per operation instance."""

import math
from dataclasses import dataclass

from trinity.sid.types import digest
from trinity.structure import verify_structure

from .model import nonnegative


@dataclass(frozen=True, slots=True)
class RegionMapping:
    regions: tuple[str, ...]
    assignments: tuple
    geometry_version: str

    def __post_init__(self):
        object.__setattr__(self, "regions", tuple(self.regions))
        rows = tuple((key, tuple(tuple(p) for p in pairs)) for key, pairs in self.assignments)
        object.__setattr__(self, "assignments", rows)
        if (
            any(not isinstance(r, str) or not r for r in self.regions)
            or len(set(self.regions)) != len(self.regions)
            or len({k for k, _ in rows}) != len(rows)
        ):
            raise ValueError("duplicate region or mapped work")
        for _, pairs in rows:
            if not pairs or len({r for r, _ in pairs}) != len(pairs):
                raise ValueError("unique nonempty responsibility row required")
            if any(r not in self.regions or nonnegative(w) < 0 for r, w in pairs):
                raise ValueError("unknown region")
            if not math.isclose(math.fsum(w for _, w in pairs), 1.0, abs_tol=1e-12, rel_tol=0):
                raise ValueError("responsibility must sum to one")

    @property
    def version(self):
        return digest((self.geometry_version, self.regions, self.assignments))


class RegionMapper:
    def compile(self, compiled_plan, geometry_snapshot, *, snapshot, assignments=None):
        if snapshot.plan_digest != compiled_plan.fingerprint:
            raise ValueError("mapping plan mismatch")
        if not verify_structure(geometry_snapshot).passed:
            raise ValueError("invalid geometry snapshot")
        regions = tuple(
            m.id for m in geometry_snapshot.modules if m.world_id == compiled_plan.plan.world_id
        )
        rows = (
            assignments
            if assignments is not None
            else tuple((op.key, ((op.region_id, 1.0),)) for op in snapshot.operations)
        )
        mapping = RegionMapping(regions, tuple(rows), digest(geometry_snapshot))
        if {k for k, _ in mapping.assignments} != {op.key for op in snapshot.operations}:
            raise ValueError("mapping must cover every operation exactly once")
        return mapping


def validate_frontier(logical_work):
    """An aggregation frontier names each delegated logical contribution once."""
    values = tuple(logical_work)
    if len(set(values)) != len(values):
        raise ValueError("delegated work counted on multiple hierarchy levels")
    return values
