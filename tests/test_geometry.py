"""Verificación de definiciones geométricas, fronteras y activación explícita."""

from dataclasses import replace

import numpy as np
import pytest
from scipy.integrate import quad

from trinity import (
    Geometry,
    Sphere,
    SurfaceRelation,
    couple_pair,
    evaluate,
    intersect_pair,
    overlap_fraction,
    overlap_volume,
    three_qubit_case,
)


@pytest.mark.parametrize(
    "distance,relation,fraction",
    [(0, "coincident", 1), (1, "circular", 5 / 16), (2, "tangent", 0), (3, "separate", 0)],
)
def test_pair_classification_and_volume(distance, relation, fraction):
    geometry = Geometry((Sphere("a", (0, 0, 0), 1), Sphere("b", (distance, 0, 0), 1)))
    result = intersect_pair(geometry, ("a", "b"))
    assert result.relation == relation
    assert result.distance == distance
    assert result.fraction == fraction
    assert result.volume == pytest.approx(fraction * 4 * np.pi / 3, abs=1e-12)
    if result.relation == SurfaceRelation.CIRCULAR:
        assert couple_pair(geometry, ("a", "b"), np.pi / 4).angle == 5 * np.pi / 64
    else:
        with pytest.raises(ValueError, match="circular"):
            couple_pair(geometry, ("a", "b"), np.pi / 4)


@pytest.mark.parametrize("radius,distance_ratio", [(0.3, 0.25), (1, 1), (2.5, 1.75)])
def test_volume_against_independent_disk_integral(radius, distance_ratio):
    distance = radius * distance_ratio
    # Two caps integrated as disks, independent of the production polynomial.
    reference, error = quad(
        lambda x: 2 * np.pi * (radius**2 - x**2),
        distance / 2,
        radius,
        epsabs=1e-12,
        epsrel=1e-12,
    )
    assert error < 1e-10
    assert overlap_volume(distance, radius) == pytest.approx(reference, rel=1e-12, abs=1e-12)


def test_boundaries_are_not_snapped_by_tolerance():
    for distance, expected in [
        (np.nextafter(2.0, 0), SurfaceRelation.CIRCULAR),
        (np.nextafter(2.0, 3), SurfaceRelation.SEPARATE),
    ]:
        geometry = Geometry((Sphere("a", (0, 0, 0), 1), Sphere("b", (distance, 0, 0), 1)))
        assert intersect_pair(geometry, ("a", "b")).relation == expected


@pytest.mark.parametrize("distance,radius", [(-1, 1), (1, 0), (1, -1), (np.nan, 1), (1, np.inf)])
def test_invalid_scalar_geometry(distance, radius):
    with pytest.raises(ValueError):
        overlap_volume(distance, radius)
    with pytest.raises(ValueError):
        overlap_fraction(distance, radius)


@pytest.mark.parametrize(
    "identifier,center,radius",
    [
        ("", (0, 0, 0), 1),
        ("a", (0, 0), 1),
        ("a", (0, np.inf, 0), 1),
        ("a", (0, 0, 0), 0),
        ("a", (0, 0, 0), 1j),
        ("a", (0, 0, 0), True),
    ],
)
def test_invalid_sphere(identifier, center, radius):
    with pytest.raises(ValueError):
        Sphere(identifier, center, radius)


def test_invalid_geometry_and_support():
    a, b = Sphere("a", (0, 0, 0), 1), Sphere("b", (1, 0, 0), 1)
    for spheres in [(), (a, a), (a, replace(b, radius=2))]:
        with pytest.raises(ValueError):
            Geometry(spheres)
    with pytest.raises(ValueError):
        Geometry((a, b), length_unit="")
    geometry = Geometry((a, b))
    for support in [("a", "a"), ("a", "missing"), ("a", "b", "c")]:
        with pytest.raises(ValueError):
            intersect_pair(geometry, support)
    for strength in [np.nan, np.inf, 1j, True]:
        with pytest.raises(ValueError):
            couple_pair(geometry, ("a", "b"), strength)


@pytest.mark.parametrize(
    "scale,rotate,translate", [(1, False, True), (1, True, False), (3.5, True, True)]
)
def test_rigid_motion_and_uniform_scale_preserve_dynamics(scale, rotate, translate):
    case = three_qubit_case()
    original = evaluate(case)
    phi = 0.37
    rotation = np.array([[np.cos(phi), -np.sin(phi), 0], [np.sin(phi), np.cos(phi), 0], [0, 0, 1]])
    rotation = rotation if rotate else np.eye(3)
    shift = np.array([3.1, -2.7, 5]) if translate else np.zeros(3)
    geometry = Geometry(
        tuple(
            Sphere(s.id, scale * (rotation @ s.center) + shift, scale * s.radius)
            for s in case.geometry.spheres
        )
    )
    changed = evaluate(replace(case, geometry=geometry))
    # Only the selected pairs lie away from classification boundaries.
    for name in original.angles:
        assert changed.angles[name] == pytest.approx(original.angles[name], abs=1e-12, rel=1e-12)
        assert changed.intersections[name].volume == pytest.approx(
            original.intersections[name].volume * scale**3, rel=1e-12, abs=1e-12
        )
    np.testing.assert_allclose(changed.final_state, original.final_state, atol=1e-12, rtol=1e-12)
    assert changed.observables["XXI"] == pytest.approx(original.observables["XXI"], abs=1e-12)
