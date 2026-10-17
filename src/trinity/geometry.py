"""Definiciones existentes: esferas y ecuaciones (5)-(6) de Trinity v0.1.

Convenciones de implementación: radios exactamente iguales y clasificación sin
redondear distancias hacia las fronteras. No hay detección de intersecciones triples.
"""

from dataclasses import dataclass
from enum import StrEnum
from math import hypot, pi

import numpy as np

from ._validation import finite_real, identifiers


class SurfaceRelation(StrEnum):
    COINCIDENT = "coincident"
    CIRCULAR = "circular"
    TANGENT = "tangent"
    SEPARATE = "separate"


@dataclass(frozen=True, slots=True)
class Sphere:
    id: str
    center: tuple[float, float, float]
    radius: float

    def __post_init__(self):
        identifiers((self.id,), "sphere id")
        center = tuple(finite_real(v, "center coordinate") for v in self.center)
        if len(center) != 3:
            raise ValueError("center must have three coordinates")
        radius = finite_real(self.radius, "radius")
        if radius <= 0:
            raise ValueError("radius must be positive")
        object.__setattr__(self, "center", center)
        object.__setattr__(self, "radius", radius)


@dataclass(frozen=True, slots=True)
class Geometry:
    spheres: tuple[Sphere, ...]
    length_unit: str = "arbitrary"

    def __post_init__(self):
        spheres = tuple(self.spheres)
        if not spheres or any(not isinstance(s, Sphere) for s in spheres):
            raise ValueError("geometry must contain Sphere objects")
        identifiers(tuple(s.id for s in spheres), "sphere ids")
        if any(s.radius != spheres[0].radius for s in spheres):
            raise ValueError("this version requires exactly equal radii")
        if not isinstance(self.length_unit, str) or not self.length_unit.strip():
            raise ValueError("length_unit must be a nonempty label shared by all coordinates/radii")
        object.__setattr__(self, "spheres", spheres)

    @property
    def ids(self) -> tuple[str, ...]:
        """Tensor order, from the leftmost factor to the rightmost."""
        return tuple(s.id for s in self.spheres)


@dataclass(frozen=True, slots=True)
class PairIntersection:
    participants: tuple[str, str]
    distance: float
    relation: SurfaceRelation
    volume: float
    fraction: float


def overlap_fraction(distance: float, radius: float) -> float:
    """Equation (6), including its limits; zero for disjoint balls."""
    d, r = finite_real(distance, "distance"), finite_real(radius, "radius")
    if d < 0 or r <= 0:
        raise ValueError("distance must be nonnegative and radius positive")
    x = d / r
    if x >= 2:
        return 0.0
    return (4 + x) * (2 - x) ** 2 / 16


def overlap_volume(distance: float, radius: float) -> float:
    """Equation (5), computed through a dimensionless fraction for stability."""
    fraction = overlap_fraction(distance, radius)
    if fraction == 0:
        return 0.0
    try:
        volume = (4 * pi / 3) * float(radius) ** 3 * fraction
    except OverflowError as exc:
        raise ValueError("volume is not representable in float64; rescale length units") from exc
    if not np.isfinite(volume) or volume == 0:
        raise ValueError("positive volume is not representable in float64; rescale length units")
    return volume


def intersect_pair(geometry: Geometry, participants: tuple[str, str]) -> PairIntersection:
    """Describe one selected pair without activating it."""
    pair = identifiers(participants, "participants")
    if len(pair) != 2:
        raise ValueError("geometric detection currently supports pairs only")
    by_id = {s.id: s for s in geometry.spheres}
    if any(p not in by_id for p in pair):
        raise ValueError("unknown sphere identifier")
    first, second = (by_id[p] for p in pair)
    distance = hypot(*(a - b for a, b in zip(first.center, second.center, strict=True)))
    finite_real(distance, "computed distance")
    x = distance / first.radius
    if distance == 0:
        relation = SurfaceRelation.COINCIDENT
    elif x < 2:
        relation = SurfaceRelation.CIRCULAR
    elif x == 2:
        relation = SurfaceRelation.TANGENT
    else:
        relation = SurfaceRelation.SEPARATE
    return PairIntersection(
        pair,
        distance,
        relation,
        overlap_volume(distance, first.radius),
        overlap_fraction(distance, first.radius),
    )
