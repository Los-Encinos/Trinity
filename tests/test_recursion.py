"""Independent mathematical examples, input contracts and lineage behavior."""

from dataclasses import FrozenInstanceError
from math import pi

import numpy as np
import pytest

from trinity import Geometry, Sphere, generate_first_generation
from trinity.protocol_recursion import lens_quadrature


def pair(d=1.0, r=1.0):
    return Geometry((Sphere("a", (0, 0, 0), r), Sphere("b", (d * r, 0, 0), r)), "L")


@pytest.mark.parametrize(
    "d,volume,slack",
    [
        (0.5, 27 * pi / 32, 0.75),
        (1, 5 * pi / 12, 0.5),
        (1.5, 11 * pi / 96, 0.25),
        (1.75, 23 * pi / 768, 0.125),
    ],
)
def test_closed_references_and_whole_ball_containment(d, volume, slack):
    geometry = pair(d)
    result = generate_first_generation(geometry, [("a", "b")])
    a = result.attempts[0]
    assert a.status == "generated"
    np.testing.assert_allclose(a.centroid, [d / 2, 0, 0], atol=1e-12, rtol=1e-12)
    assert a.intersection.volume == pytest.approx(volume, abs=1e-12, rel=1e-12)
    assert a.slack == slack
    assert a.radius == slack / 2
    for parent in geometry.spheres:
        farthest_distance = (
            np.linalg.norm(np.asarray(a.child.center) - parent.center) + a.child.radius
        )
        assert parent.radius - farthest_distance == pytest.approx(slack / 2, abs=1e-12)
    assert result.accumulated == geometry.spheres + result.first_generation.spheres
    with pytest.raises(ValueError, match="equal radii"):
        Geometry(result.accumulated)
    with pytest.raises(FrozenInstanceError):
        result.eta = 0.7


def test_three_spheres_and_explicit_selection():
    geometry = Geometry(
        tuple(Sphere(f"q{i + 1}", (x, 0, 0), 1) for i, x in enumerate((-1.5, 0, 1.5))), "L"
    )
    result = generate_first_generation(geometry, [("q1", "q2"), ("q2", "q3")])
    np.testing.assert_allclose(
        [s.center for s in result.first_generation.spheres],
        [[-0.75, 0, 0], [0.75, 0, 0]],
        atol=1e-12,
        rtol=1e-12,
    )
    assert [s.radius for s in result.first_generation.spheres] == [0.125, 0.125]
    assert result.coincidences[0].normalized_center_distance == 1.5
    assert not result.coincidences[0].potential_coincidence
    empty = generate_first_generation(geometry, [])
    assert not empty.attempts and not empty.first_generation.spheres
    only = generate_first_generation(geometry, [("q1", "q2")])
    assert len(only.first_generation.spheres) == 1
    reverse = generate_first_generation(
        Geometry(tuple(reversed(geometry.spheres)), "L"), [("q3", "q2"), ("q2", "q1")]
    )
    assert reverse.first_generation == result.first_generation
    assert reverse.attempts == result.attempts


@pytest.mark.parametrize(
    "d,status",
    [
        (0, "inactive_coincident"),
        (2, "inactive_tangent"),
        (3, "inactive_separate"),
        (2 - 1e-13, "unresolved_near_boundary"),
    ],
)
def test_inactive_and_unresolved(d, status):
    result = generate_first_generation(pair(d), [("a", "b")])
    assert result.attempts[0].status == status
    assert result.attempts[0].child is None
    assert result.first_generation.spheres == ()
    if d == 0:
        assert result.attempts[0].intersection.volume == pytest.approx(4 * pi / 3)
    if d == 2 - 1e-13:
        assert 0 < result.attempts[0].radius < 1e-12


@pytest.mark.parametrize("eta", [0, 1, -0.1, 1.1, float("nan"), float("inf"), True, 1j, "0.5"])
def test_invalid_eta(eta):
    with pytest.raises(ValueError):
        generate_first_generation(pair(), [("a", "b")], eta=eta)


@pytest.mark.parametrize(
    "selected",
    [
        None,
        "ab",
        [None],
        [("a",)],
        [("a", "b", "c")],
        [("a", "a")],
        [("a", "unknown")],
        [("a", "b"), ("b", "a")],
    ],
)
def test_invalid_selection(selected):
    with pytest.raises(ValueError):
        generate_first_generation(pair(), selected)


def test_invalid_geometry_and_nonfinite_inputs():
    with pytest.raises(ValueError):
        generate_first_generation([], [])
    with pytest.raises(ValueError):
        Sphere("a", (float("nan"), 0, 0), 1)
    with pytest.raises(ValueError):
        Geometry((Sphere("a", (0, 0, 0), 1), Sphere("b", (1, 0, 0), 2)))
    colliding = 'g1:["a","b"]'
    with pytest.raises(ValueError, match="collides"):
        generate_first_generation(
            Geometry(pair().spheres + (Sphere(colliding, (4, 0, 0), 1),)), [("a", "b")]
        )


@pytest.mark.parametrize("eta", [0.25, 0.75, np.nextafter(1.0, 0.0)])
def test_eta_contract_and_resolution(eta):
    a = generate_first_generation(pair(), [("a", "b")], eta=eta).attempts[0]
    assert a.radius == eta * 0.5
    assert min(a.margins) == pytest.approx((1 - eta) * 0.5, abs=1e-15)
    assert (a.child is not None) == ((1 - eta) * 0.5 > 1e-12)


@pytest.mark.parametrize("shift,expected", [(0.0, True), (5e-13, True), (2e-12, False)])
def test_coincidences_preserve_all_lineages(shift, expected):
    points = [(-0.5, 0, 0), (0.5, 0, 0), (0, -0.5, shift), (0, 0.5, shift)]
    for scale in (1.0, 2.0):
        geometry = Geometry(
            tuple(
                Sphere(name, tuple(scale * np.array(p)), scale)
                for name, p in zip("abcd", points, strict=True)
            )
        )
        result = generate_first_generation(geometry, [("a", "b"), ("c", "d")])
        assert len(result.first_generation.spheres) == 2
        assert result.attempts[0].parents != result.attempts[1].parents
        assert result.coincidences[0].potential_coincidence == expected
        assert len(set(s.id for s in result.first_generation.spheres)) == 2


@pytest.mark.parametrize("transform", ["translation", "rotation", "scale"])
def test_geometric_equivariance(transform):
    source = pair(1.5)
    angle = np.pi / 3
    rotation = (
        np.array([[np.cos(angle), -np.sin(angle), 0], [np.sin(angle), np.cos(angle), 0], [0, 0, 1]])
        if transform == "rotation"
        else np.eye(3)
    )
    offset = np.array([2.0, -1.0, 3.0]) if transform == "translation" else np.zeros(3)
    scale = 2.0 if transform == "scale" else 1.0
    changed = Geometry(
        tuple(
            Sphere(p.id, tuple(scale * rotation @ p.center + offset), scale * p.radius)
            for p in source.spheres
        ),
        "L",
    )
    a = generate_first_generation(source, [("a", "b")]).attempts[0]
    b = generate_first_generation(changed, [("b", "a")]).attempts[0]
    np.testing.assert_allclose(
        b.centroid, scale * rotation @ a.centroid + offset, atol=1e-12, rtol=1e-12
    )
    np.testing.assert_allclose(b.margins, np.array(a.margins) * scale, atol=1e-12, rtol=1e-12)
    assert b.radius == pytest.approx(a.radius * scale, abs=1e-12, rel=1e-12)
    assert b.intersection.volume == pytest.approx(
        a.intersection.volume * scale**3, abs=1e-12, rel=1e-12
    )
    assert b.daughter_id == a.daughter_id


@pytest.mark.parametrize("d", [0.0, 0.5, 1.0, 1.5, 1.75])
def test_quadrature_independent_volume_and_moment(d):
    q = lens_quadrature(d)
    assert q["volume_over_r3"] == pytest.approx(
        pi * (16 - 12 * d + d**3) / 12, abs=1e-12, rel=1e-12
    )
    assert abs(q["axial_centroid_over_r"]) < 1e-12
    assert q["messages"] == []
    assert q["estimated_volume_error"] >= 0
    assert q["estimated_centroid_error"] >= 0
    assert len(q["parts"]) == 4
