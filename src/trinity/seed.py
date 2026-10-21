"""Audit of the visual v2.0 seed. Instances are not logical module identities."""

from collections import Counter
from dataclasses import dataclass
from math import cos, dist, pi, sin, sqrt

from ._validation import ATOL, finite_real
from .geometry import Sphere


@dataclass(frozen=True, slots=True)
class SeedInstance:
    group: str
    axial: tuple[int, int]
    sphere: Sphere


def cartesian_seed(radius=1.1):
    radius = finite_real(radius, "radius")
    if radius <= 0:
        raise ValueError("radius must be positive")
    instances = []
    groups = [("base", None, 0)] + [
        (f"{axis}{k}", axis, k * pi / 4) for k in range(1, 4) for axis in ("y", "x")
    ]
    for name, axis, angle in groups:
        for q in range(-3, 4):
            for s in range(-3, 4):
                if max(abs(q), abs(s), abs(q + s)) > 3:
                    continue
                x, y = radius * (q + s / 2), sqrt(3) * radius * s / 2
                center = (x, y, 0)
                if axis == "y":
                    center = (cos(angle) * x, y, -sin(angle) * x)
                elif axis == "x":
                    center = (x, cos(angle) * y, sin(angle) * y)
                sphere = Sphere(f"{name}:{q}:{s}", center, radius)
                instances.append(SeedInstance(name, (q, s), sphere))
    return tuple(instances)


def audit_seed(radius=1.1):
    instances = cartesian_seed(radius)
    representatives, clusters = [], []
    for item in instances:
        match = next(
            (
                i
                for i, other in enumerate(representatives)
                if dist(item.sphere.center, other.center) / radius <= ATOL
            ),
            None,
        )
        if match is None:
            representatives.append(item.sphere)
            clusters.append([item.sphere.id])
        else:
            clusters[match].append(item.sphere.id)
    # Independent axial reference: origin in 7 groups, six nonzero x-axis
    # centers in 4 X-rotation groups, two nonzero y-axis centers in 4 Y groups.
    removed = (7 - 1) + 6 * (4 - 1) + 2 * (4 - 1)
    return {
        "instances": len(instances),
        "groups": dict(Counter(i.group for i in instances)),
        "distinct_balls": len(representatives),
        "reference_distinct_balls": 7 * 37 - removed,
        "multiplicities": dict(Counter(len(c) for c in clusters)),
        "coincident_instances": [c for c in clusters if len(c) > 1],
        "center_extent_over_r": max(dist(s.center, (0, 0, 0)) / radius for s in representatives),
        "ball_extent_over_r": max(
            (dist(s.center, (0, 0, 0)) + s.radius) / radius for s in representatives
        ),
        "normalized_tolerance": ATOL,
        "discrepancies": [
            {
                "id": "DOC-SEED-COUNT",
                "status": "discrepancia documental",
                "claim": "259 distinct balls",
                "finding": "259 instances; 229 distinct balls",
            },
            {
                "id": "DOC-ENVELOPE",
                "status": "discrepancia documental",
                "claim": "outer centers <= 2r and whole balls <= 3r",
                "finding": "centers reach 3r; whole balls reach 4r",
            },
            {
                "id": "DOC-PARALLELS",
                "status": "discrepancia documental",
                "claim": "latitude circles parallel to local flower XY",
                "finding": "given equations fix y, so latitude circles are parallel to XZ",
            },
        ],
    }


def embed_seed(envelope: Sphere, *, radius=1.1, margin_fraction=0.01):
    """Scale by measured center-plus-radius extent, leaving explicit slack."""
    margin_fraction = finite_real(margin_fraction, "margin_fraction")
    if not 0 < margin_fraction < 1:
        raise ValueError("margin_fraction must be in (0,1)")
    seed = cartesian_seed(radius)
    extent = max(dist(i.sphere.center, (0, 0, 0)) + i.sphere.radius for i in seed)
    scale = envelope.radius * (1 - margin_fraction) / extent
    return tuple(
        Sphere(
            i.sphere.id,
            tuple(c + scale * x for c, x in zip(envelope.center, i.sphere.center, strict=True)),
            scale * i.sphere.radius,
        )
        for i in seed
    )


def latitude_point(center, radius, phi, theta):
    return (
        center[0] + radius * sin(phi) * cos(theta),
        center[1] + radius * cos(phi),
        center[2] + radius * sin(phi) * sin(theta),
    )
