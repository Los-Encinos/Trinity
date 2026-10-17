"""Hipótesis propuesta: theta=lambda*g, ecuación (7).

Convención de implementación: una pareja seleccionada se habilita solo si su
intersección es circular. Esta política no resuelve la activación general pendiente.
"""

from dataclasses import dataclass

from ._validation import finite_real
from .geometry import Geometry, PairIntersection, SurfaceRelation, intersect_pair


@dataclass(frozen=True, slots=True)
class PairCoupling:
    intersection: PairIntersection
    strength: float
    angle: float


def couple_pair(geometry: Geometry, participants: tuple[str, str], strength: float) -> PairCoupling:
    """Validate explicit selection and compute its geometric angle."""
    strength = finite_real(strength, "coupling strength")
    intersection = intersect_pair(geometry, participants)
    if intersection.relation != SurfaceRelation.CIRCULAR:
        raise ValueError("selected pair must have a circular surface intersection (0 < d < 2r)")
    angle = finite_real(strength * intersection.fraction, "angle")
    return PairCoupling(intersection, strength, angle)
