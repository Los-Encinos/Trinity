"""Independent certificates, corrupt snapshots and transactional rejection (H1)."""

from dataclasses import FrozenInstanceError, replace
from math import cos, dist, pi, sin, sqrt

import pytest

from trinity import Geometry, Sphere
from trinity.seed import audit_seed, cartesian_seed, embed_seed, latitude_point
from trinity.structure import (
    Module,
    RegionalBirth,
    StructuralRegistry,
    World,
    containment_margin,
    verify_structure,
)


def registry():
    r = StructuralRegistry(Sphere("root", (0, 0, 0), 4))
    r.add_world("main", "root")
    for name, x in (("a", -0.5), ("b", 0.5)):
        r.add_module(Sphere(name, (x, 0, 0), 1), "main")
    return r


def test_seed_axis_reference_and_whole_ball_envelope():
    for radius in (1.1, 2.2):
        audit = audit_seed(radius)
        assert audit["instances"] == 259
        assert len(audit["groups"]) == 7 and set(audit["groups"].values()) == {37}
        assert audit["distinct_balls"] == audit["reference_distinct_balls"] == 229
        assert audit["multiplicities"] == {1: 220, 4: 8, 7: 1}
        assert audit["center_extent_over_r"] == pytest.approx(3)
        assert audit["ball_extent_over_r"] == pytest.approx(4)
        # Independently enumerate duplicate groups on invariant rotation axes.
        groups = {i.sphere.id: i for i in cartesian_seed(radius)}
        for cluster in audit["coincident_instances"]:
            q, s = groups[cluster[0]].axial
            if len(cluster) == 7:
                assert (q, s) == (0, 0)
            elif s == 0:
                assert len(cluster) == 4 and q != 0
            else:
                assert q + s / 2 == 0 and abs(s) == 2 and len(cluster) == 4
        assert all(d["status"] == "discrepancia documental" for d in audit["discrepancies"])


def test_embed_uses_ball_extent_and_latitude_equations():
    envelope = Sphere("e", (3, -2, 1), 7)
    embedded = embed_seed(envelope)
    assert len(embedded) == 259
    assert min(containment_margin(s, envelope) for s in embedded) == pytest.approx(0.01)
    points = [latitude_point((0, 0, 0), 1, pi / 3, t) for t in (0, pi / 2, pi)]
    assert all(p[1] == pytest.approx(0.5) for p in points)
    assert len({round(p[2], 6) for p in points}) > 1  # parallel to XZ, not XY
    assert all(dist(p, (0, 0, 0)) == pytest.approx(1) for p in points)


def test_pair_context_generation_and_independent_containment():
    r = registry()
    initial = r.state
    h = r.create_pair_child("h", "main", ("a", "b"))
    assert h.sphere.center == (0, 0, 0) and h.sphere.radius == 0.25
    assert h.tier == 1 and h.generation == 1 and h.world_id == "main"
    for parent in initial.modules[1:]:
        assert dist(h.sphere.center, parent.sphere.center) + h.sphere.radius == 0.75
        assert containment_margin(h.sphere, parent.sphere) == 0.25
    r.add_world("inside-a", "a")
    for name, dx in (("a1", -0.25), ("a2", 0.25)):
        r.add_module(Sphere(name, (-0.5 + dx, 0, 0), 0.5), "inside-a")
    assert r.state.module("a1").tier == 2
    assert r.state.module("a1").generation == 0
    assert r.state.module("h").tier == 1
    assert verify_structure(r.state, previous=initial).passed
    with pytest.raises(FrozenInstanceError):
        h.tier = 2
    with pytest.raises(ValueError, match="equal radii"):
        Geometry(tuple(m.sphere for m in r.state.modules))


def test_triple_reference_and_pairwise_overlap_is_insufficient():
    for side, accepted in ((1, True), (1.9, False)):
        r = StructuralRegistry(Sphere("root", (0, 0, 0), 4))
        r.add_world("main", "root")
        rho = side / sqrt(3)
        for k, name in enumerate("abc"):
            r.add_module(
                Sphere(name, (rho * cos(2 * pi * k / 3), rho * sin(2 * pi * k / 3), 0), 1), "main"
            )
        # Circumradius > 1 certifies an empty common intersection for side=1.9.
        assert all(
            dist(r.state.module(a).sphere.center, r.state.module(b).sphere.center) < 2
            for a, b in (("a", "b"), ("b", "c"), ("a", "c"))
        )
        before = r.state
        if accepted:
            child = r.create_child(
                Sphere("h", (0, 0, 0), (1 - 1 / sqrt(3)) / 2), "main", tuple("abc")
            )
            assert child.generation == 1
            assert verify_structure(r.state).passed
        else:
            assert rho > 1
            with pytest.raises(ValueError, match="I3"):
                r.create_child(Sphere("h", (0, 0, 0), 0.01), "main", tuple("abc"))
            assert r.state is before


@pytest.mark.parametrize(
    "fault",
    [
        "center",
        "radius",
        "tier",
        "host",
        "generation",
        "cycle",
        "two_hosts",
        "missing_parent",
        "world_cycle",
    ],
)
def test_independent_verifier_detects_corruption(fault):
    r = registry()
    r.create_pair_child("h", "main", ("a", "b"))
    clean = r.state
    modules, worlds, births = list(clean.modules), list(clean.worlds), list(clean.births)
    child = modules[-1]
    if fault == "center":
        modules[-1] = replace(child, sphere=replace(child.sphere, center=(2, 0, 0)))
    elif fault == "radius":
        modules[-1] = replace(child, sphere=replace(child.sphere, radius=2))
    elif fault == "tier":
        modules[-1] = replace(child, tier=2)
    elif fault == "host":
        modules[-1] = replace(child, world_id="absent")
    elif fault == "generation":
        modules[-1] = replace(child, generation=0)
    elif fault == "cycle":
        births.append(RegionalBirth("a", ("h", "b"), "corruption"))
    elif fault == "two_hosts":
        worlds.append(World("second", "a", ("h",)))
    elif fault == "world_cycle":
        worlds[0] = replace(worlds[0], envelope_id="a")
    else:
        births[0] = replace(births[0], parents=("a", "missing"))
    corrupted = replace(clean, modules=tuple(modules), worlds=tuple(worlds), births=tuple(births))
    assert not verify_structure(corrupted).passed
    assert r.state is clean


def test_history_detects_geometrically_valid_rewrite_and_lost_genealogy():
    r = registry()
    r.create_pair_child("h", "main", ("a", "b"))
    state = r.state
    smaller = replace(state.modules[-1], sphere=replace(state.modules[-1].sphere, radius=0.1))
    altered = replace(state, modules=(*state.modules[:-1], smaller))
    assert verify_structure(altered).passed
    assert not verify_structure(altered, previous=state).passed
    assert not verify_structure(replace(state, births=()), previous=state).passed


@pytest.mark.parametrize(
    "case",
    [
        "duplicate",
        "outside_world",
        "outside_parent",
        "ancestor",
        "cross_world",
        "tangent",
        "unresolved",
    ],
)
def test_atomic_negative_births(case):
    r = registry()
    if case == "ancestor":
        r.create_pair_child("h", "main", ("a", "b"))
    if case == "cross_world":
        r.add_world("inside", "a")
        r.add_module(Sphere("x", (-0.5, 0, 0), 0.25), "inside")
    if case in {"tangent", "unresolved"}:
        distance = 2 if case == "tangent" else 2 - 1e-13
        r.add_module(Sphere("far", (-0.5 + distance, 0, 0), 1), "main")
    before = r.state
    with pytest.raises(ValueError):
        if case == "duplicate":
            r.add_module(Sphere("a", (0, 0, 0), 0.1), "main")
        elif case == "outside_world":
            r.add_module(Sphere("x", (3.9, 0, 0), 0.2), "main")
        elif case == "outside_parent":
            r.create_child(Sphere("x", (1, 0, 0), 0.1), "main", ("a", "b"))
        elif case == "ancestor":
            r.create_child(Sphere("x", (0, 0, 0), 0.1), "main", ("a", "h"))
        elif case == "cross_world":
            r.create_child(Sphere("h", (-0.5, 0, 0), 0.01), "main", ("a", "x"))
        else:
            r.create_pair_child("h", "main", ("a", "far"))
    assert r.state is before


def test_coincident_children_keep_distinct_lineages_and_unequal_radii_supported():
    r = registry()
    for name, y in (("c", -0.5), ("d", 0.5)):
        r.add_module(Sphere(name, (0, y, 0), 1), "main")
    h = r.create_pair_child("h", "main", ("a", "b"))
    j = r.create_pair_child("j", "main", ("c", "d"))
    assert h.sphere.center == j.sphere.center and h.sphere.radius == j.sphere.radius
    assert h.id != j.id and len(r.state.births) == 2
    # G2 uses explicit candidates from peers, never an ancestor-coparent pair.
    r.create_child(Sphere("k", (0, 0, 0), 0.05), "main", ("h", "j"))
    assert r.state.module("k").generation == 2 and r.state.module("k").tier == 1
    assert verify_structure(r.state).passed


@pytest.mark.parametrize(
    "scale,angle,shift", [(1, 0, (0, 0, 0)), (2, pi / 3, (2, -1, 3)), (1e-30, pi / 2, (0, 0, 0))]
)
def test_equivariance_and_scale_relative_tolerance(scale, angle, shift):
    def sphere(name, x, radius):
        return Sphere(
            name,
            (shift[0] + scale * cos(angle) * x, shift[1] + scale * sin(angle) * x, shift[2]),
            scale * radius,
        )

    r = StructuralRegistry(sphere("R", 0, 4))
    r.add_world("W", "R")
    r.add_module(sphere("left", -0.5, 1), "W")
    r.add_module(sphere("right", 0.5, 1), "W")
    h = r.create_pair_child("daughter", "W", ("right", "left"))
    assert h.sphere.radius / scale == pytest.approx(0.25)
    assert all(
        containment_margin(h.sphere, r.state.module(p).sphere) == pytest.approx(0.25)
        for p in ("left", "right")
    )


def test_raw_duplicate_ids_and_missing_envelope_detected():
    r = registry()
    raw = replace(r.state, modules=(*r.state.modules, r.state.modules[1]))
    assert not verify_structure(raw).passed
    raw = replace(r.state, worlds=(World("main", "absent", ("a", "b")),))
    assert not verify_structure(raw).passed
    raw = replace(
        r.state, modules=(*r.state.modules, Module("x", Sphere("x", (0, 0, 0), 1), None, 0))
    )
    assert not verify_structure(raw).passed
