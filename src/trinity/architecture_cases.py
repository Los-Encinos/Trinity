"""Small declared fixtures for architectural protocols, not a seed-selection rule."""

from math import cos, pi, sin

from .geometry import Sphere
from .structure import Module, RegionalBirth, StructuralRegistry, Structure, World
from .world_tasks import WorkPlan


def regional_structure(count=3):
    if type(count) is not int or count < 2:
        raise ValueError("at least two participants required")
    names = tuple(f"p{i}" for i in range(count))
    root = Module("root", Sphere("root", (0, 0, 0), 4), None, 0)
    parents = tuple(
        Module(
            name,
            Sphere(name, (0.5 * cos(2 * pi * i / count), 0.5 * sin(2 * pi * i / count), 0), 1),
            "main",
            1,
        )
        for i, name in enumerate(names)
    )
    child = Module("h", Sphere("h", (0, 0, 0), 0.2), "main", 1, 1)
    return Structure(
        "root",
        (root, *parents, child),
        (World("main", "root", (*names, "h")),),
        (RegionalBirth("h", names, "explicit_symmetric_fixture-v0.1"),),
    )


def interior_fixture(depth=2):
    """A bounded chain ending in two cooperating leaves at the requested Tier."""
    if type(depth) is not int or not 1 <= depth <= 100:
        raise ValueError("fixture depth must be 1..100")
    r = StructuralRegistry(Sphere("root", (0, 0, 0), 4))
    envelope, radius = "root", 4
    for tier in range(1, depth):
        r.add_world(f"w{tier}", envelope)
        radius /= 2
        module = f"m{tier}"
        r.add_module(Sphere(module, (0, 0, 0), radius), f"w{tier}")
        envelope = module
    r.add_world(f"w{depth}", envelope)
    for name, sign in (("a", -1), ("b", 1)):
        r.add_module(Sphere(name, (sign * radius / 4, 0, 0), radius / 2), f"w{depth}")
    r.create_pair_child("h", f"w{depth}", ("a", "b"))
    plan = WorkPlan(
        envelope,
        2,
        children=(WorkPlan("a", 1, value=1), WorkPlan("b", 1, value=1)),
        coordinator_id="h",
    )
    for tier in range(depth - 2, -1, -1):
        module = "root" if tier == 0 else f"m{tier}"
        plan = WorkPlan(module, 2, children=(plan,))
    return r, plan
