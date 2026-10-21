"""Trinity section 8 candidate construction, restricted to equal-radius pairs.

Protocol choices: explicitly selected circular pairs, one generation only.
Implementation conventions: canonical lineage IDs and dimensionless resolution.
This module has no quantum dependencies or automatic descendant selection.
"""

import json
from dataclasses import dataclass
from itertools import combinations
from math import dist

from ._validation import ATOL, finite_real, identifiers
from .geometry import Geometry, PairIntersection, Sphere, SurfaceRelation, intersect_pair


@dataclass(frozen=True, slots=True)
class GeometricGeneration:
    """Storage of a generation; radii may differ and the collection may be empty."""

    index: int
    spheres: tuple[Sphere, ...]
    length_unit: str


@dataclass(frozen=True, slots=True)
class ConstructionAttempt:
    parents: tuple[str, str]
    daughter_id: str
    generation: int
    intersection: PairIntersection
    eta: float
    status: str
    centroid: tuple[float, float, float] | None = None
    slack: float | None = None
    radius: float | None = None
    margins: tuple[float, float] | None = None
    normalized_margins: tuple[float, float] | None = None
    child: Sphere | None = None
    centroid_method: str = "analytic_equal_radius_midpoint"


@dataclass(frozen=True, slots=True)
class CoincidenceCheck:
    daughters: tuple[str, str]
    normalized_center_distance: float
    normalized_radius_difference: float
    potential_coincidence: bool


@dataclass(frozen=True, slots=True)
class FirstGenerationResult:
    initial_generation: GeometricGeneration
    first_generation: GeometricGeneration
    selected_pairs: tuple[tuple[str, str], ...]
    eta: float
    attempts: tuple[ConstructionAttempt, ...]
    coincidences: tuple[CoincidenceCheck, ...]
    tolerance: float = ATOL

    @property
    def accumulated(self) -> tuple[Sphere, ...]:
        """Inspection view, deliberately not a Geometry or a quantum register."""
        return self.initial_generation.spheres + self.first_generation.spheres


def generate_first_generation(
    geometry: Geometry, selected_pairs, *, eta: float = 0.5
) -> FirstGenerationResult:
    """Generate one child per numerically resolved, explicitly selected lens.

    Invalid input raises ValueError. Inactive pairs and unresolved candidates are
    recorded without creating a child. Coincident daughters retain every lineage.
    Units and exactly equal parental radii follow Geometry's existing contract.
    """
    if not isinstance(geometry, Geometry):
        raise ValueError("geometry must be a Geometry")
    eta = finite_real(eta, "eta")
    if not 0 < eta < 1:
        raise ValueError("eta must satisfy 0 < eta < 1")
    if isinstance(selected_pairs, (str, bytes)):
        raise ValueError("selected_pairs must be a sequence of pairs")
    try:
        supplied = tuple(selected_pairs)
    except TypeError as error:
        raise ValueError("selected_pairs must be a sequence of pairs") from error
    pairs = []
    by_id = {s.id: s for s in geometry.spheres}
    for supplied_pair in supplied:
        try:
            pair = tuple(sorted(identifiers(supplied_pair, "parents")))
        except TypeError as error:
            raise ValueError("parents must be a pair of identifiers") from error
        if len(pair) != 2:
            raise ValueError("R1 supports exactly two parents per intersection")
        if any(parent not in by_id for parent in pair):
            raise ValueError("unknown parent identifier")
        if pair in pairs:
            raise ValueError("repeated selected pair, including reversed pairs")
        pairs.append(pair)
    pairs = tuple(sorted(pairs))
    attempts, children = [], []
    r = geometry.spheres[0].radius
    for pair in pairs:
        # JSON encoding is injective for pairs, even if IDs contain punctuation.
        daughter_id = "g1:" + json.dumps(pair, ensure_ascii=True, separators=(",", ":"))
        if daughter_id in by_id:
            raise ValueError("generated identifier collides with an initial sphere identifier")
        intersection = intersect_pair(geometry, pair)
        common = dict(
            parents=pair,
            daughter_id=daughter_id,
            generation=1,
            intersection=intersection,
            eta=eta,
        )
        if intersection.relation != SurfaceRelation.CIRCULAR:
            attempts.append(
                ConstructionAttempt(**common, status=f"inactive_{intersection.relation.value}")
            )
            continue
        parents = [by_id[p] for p in pair]
        midpoint = tuple(
            a / 2 + b / 2 for a, b in zip(parents[0].center, parents[1].center, strict=True)
        )
        slack = r - intersection.distance / 2
        radius = eta * slack
        # Measure the stored candidate, not just (1-eta)*slack.
        margins = tuple(r - dist(midpoint, parent.center) - radius for parent in parents)
        normalized = tuple(m / r for m in margins)
        for value in (*midpoint, slack, radius, *margins, *normalized):
            finite_real(value, "computed construction value")
        accepted = radius > 0 and min(normalized) > ATOL
        child = Sphere(daughter_id, midpoint, radius) if accepted else None
        attempts.append(
            ConstructionAttempt(
                **common,
                status="generated" if accepted else "unresolved_near_boundary",
                centroid=midpoint,
                slack=slack,
                radius=radius,
                margins=margins,
                normalized_margins=normalized,
                child=child,
            )
        )
        if child is not None:
            children.append(child)
    coincidences = []
    for first, second in combinations(children, 2):
        dc = finite_real(dist(first.center, second.center) / r, "child distance")
        dr = finite_real(abs(first.radius - second.radius) / r, "child radius difference")
        coincidences.append(
            CoincidenceCheck((first.id, second.id), dc, dr, dc <= ATOL and dr <= ATOL)
        )
    return FirstGenerationResult(
        GeometricGeneration(0, geometry.spheres, geometry.length_unit),
        GeometricGeneration(1, tuple(children), geometry.length_unit),
        pairs,
        eta,
        tuple(attempts),
        tuple(coincidences),
    )
