"""Identical spherical predicates, with a scan and a conventional AABB BVH."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from trinity.qcd.geometry import Module, Sphere, World, WorldRegistry

from .models import Point, Provider


def registry(providers: tuple[Provider, ...], revision: int = 0) -> WorldRegistry:
    """Three responsibility worlds; compact/adversarial worlds may overlap."""
    spheres = [Sphere("root", np.zeros(3), 100.0)]
    modules = [Module("root", None, 0)]
    worlds = [World("base", "root")]
    for host in sorted({p.host for p in providers}):
        spheres.append(Sphere(host, np.zeros(3), 40.0))
        modules.append(Module(host, "base", 1))
        worlds.append(World(f"inside:{host}", host))
    for p in providers:
        spheres.append(Sphere(p.id, np.array(p.center), p.radius))
        modules.append(Module(p.id, f"inside:{p.host}", 2, active=p.active))
    return WorldRegistry(tuple(spheres), tuple(modules), tuple(worlds), revision)


def covers(p: Provider, point: Point) -> bool:
    # Match Sphere's normalized containment tolerance for a point query.
    return float(np.linalg.norm(np.asarray(point) - p.center)) <= p.radius * (1 + 1e-12)


class SphereIndex:
    def __init__(self, providers: tuple[Provider, ...]):
        self.providers = providers
        self.checks = 0

    def query(self, point: Point) -> tuple[str, ...]:
        self.checks += len(self.providers)
        return tuple(p.id for p in self.providers if covers(p, point))


@dataclass
class _Node:
    lower: np.ndarray
    upper: np.ndarray
    items: tuple[Provider, ...] = ()
    children: tuple[_Node, ...] = ()


class BVHIndex:
    def __init__(self, providers: tuple[Provider, ...]):
        self.checks = 0
        self.root = self._build(providers) if providers else None

    def _build(self, items: tuple[Provider, ...]) -> _Node:
        lower = np.min([np.array(p.center) - p.radius * (1 + 1e-12) for p in items], axis=0)
        upper = np.max([np.array(p.center) + p.radius * (1 + 1e-12) for p in items], axis=0)
        if len(items) <= 4:
            return _Node(lower, upper, items)
        axis = int(np.argmax(upper - lower))
        ordered = tuple(sorted(items, key=lambda p: (p.center[axis], p.semantic_id)))
        middle = len(items) // 2
        return _Node(
            lower, upper, children=(self._build(ordered[:middle]), self._build(ordered[middle:]))
        )

    def query(self, point: Point) -> tuple[str, ...]:
        result = []
        pending = [self.root] if self.root else []
        value = np.asarray(point)
        while pending:
            node = pending.pop()
            self.checks += 1
            if np.any(value < node.lower) or np.any(value > node.upper):
                continue
            for p in node.items:
                self.checks += 1
                if covers(p, point):
                    result.append(p.id)
            pending.extend(node.children)
        return tuple(sorted(result))
