"""Certified finite geometry and explicit world membership (GEO/ORG contracts)."""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from .contracts import (
    QCDValidationError,
    content_hash,
    immutable_array,
    require_id,
    require_integer,
)

GEOMETRY_TOL = 1e-12


@dataclass(frozen=True)
class Sphere:
    id: str
    center: np.ndarray
    radius: float
    frame: np.ndarray = field(default_factory=lambda: np.eye(3))

    def __post_init__(self) -> None:
        require_id(self.id, "sphere id")
        center = immutable_array(self.center)
        frame = immutable_array(self.frame)
        if center.shape != (3,) or frame.shape != (3, 3):
            raise QCDValidationError("sphere requires center in R3 and a 3x3 frame")
        if not np.isfinite(self.radius) or self.radius <= 0:
            raise QCDValidationError("sphere radius must be positive and finite")
        if np.linalg.norm(frame.T @ frame - np.eye(3), ord=2) > GEOMETRY_TOL:
            raise QCDValidationError("frame must be orthogonal")
        if abs(np.linalg.det(frame) - 1) > GEOMETRY_TOL:
            raise QCDValidationError("frame must preserve orientation")
        object.__setattr__(self, "center", center)
        object.__setattr__(self, "frame", frame)

    def surface_point(self, direction: object) -> np.ndarray:
        return self.center + self.radius * (self.frame @ unit_direction(direction))

    def direction_to(self, other: Sphere, semantic_anchor: object | None = None) -> np.ndarray:
        delta = other.center - self.center
        distance = np.linalg.norm(delta)
        if distance == 0:
            if semantic_anchor is None:
                raise QCDValidationError("coincident centers need a declared semantic anchor")
            return unit_direction(semantic_anchor)
        return self.frame.T @ delta / distance

    def containment_margin(self, child: Sphere) -> float:
        """Length units; containment tests normalize this quantity by parent radius."""
        return float(self.radius - np.linalg.norm(child.center - self.center) - child.radius)

    def contains(self, child: Sphere, tolerance: float = GEOMETRY_TOL) -> bool:
        if not np.isfinite(tolerance) or tolerance < 0:
            raise QCDValidationError("invalid geometric tolerance")
        return self.containment_margin(child) / self.radius >= -tolerance


def unit_direction(value: object) -> np.ndarray:
    vector = immutable_array(value)
    if vector.shape != (3,) or abs(np.linalg.norm(vector) - 1) > GEOMETRY_TOL:
        raise QCDValidationError("direction must be a unit 3-vector")
    return vector


def region_index(direction: object, regions: int = 2) -> int:
    """Equal angular sign partitions; each boundary belongs to its positive side."""
    vector = unit_direction(direction)
    if regions not in (2, 4, 8):
        raise QCDValidationError("finite profile supports 2, 4, or 8 equal-area regions")
    axes = {2: 1, 4: 2, 8: 3}[regions]
    return sum(int(vector[axis] < 0) << axis for axis in range(axes))


def region_areas(regions: int = 2) -> np.ndarray:
    if regions not in (2, 4, 8):
        raise QCDValidationError("unsupported angular partition")
    return np.full(regions, 4 * np.pi / regions)


def transform_direction(direction: object, source: Sphere, target: Sphere) -> np.ndarray:
    return target.frame.T @ source.frame @ unit_direction(direction)


def r1_child(first: Sphere, second: Sphere, child_id: str, eta: float = 0.5) -> Sphere:
    """R1 construction for equal radii only; never enlarge a degenerate lens."""
    if first.id == second.id:
        raise QCDValidationError("R1 needs distinct progenitor identities")
    if first.radius != second.radius:
        raise QCDValidationError("R1 profile only specifies equal radii")
    if not np.isfinite(eta) or not 0 < eta < 1:
        raise QCDValidationError("R1 requires 0 < eta < 1")
    distance = float(np.linalg.norm(first.center - second.center))
    if not 0 < distance < 2 * first.radius:
        raise QCDValidationError("R1 needs a positive, non-tangent lens")
    delta = first.radius - distance / 2
    radius = eta * delta
    if radius <= 0 or (1 - eta) * delta / first.radius <= GEOMETRY_TOL:
        raise QCDValidationError("R1 containment margin is not certifiable")
    child = Sphere(child_id, first.center / 2 + second.center / 2, radius)
    if not first.contains(child, 0) or not second.contains(child, 0):
        raise QCDValidationError("R1 roundoff failed strict containment")
    return child


def certify_containment(child: Sphere, parents: tuple[Sphere, ...]) -> tuple[float, ...]:
    if not parents or len({parent.id for parent in parents}) != len(parents):
        raise QCDValidationError("nonempty, unique progenitors required")
    margins = tuple(parent.containment_margin(child) / parent.radius for parent in parents)
    if min(margins) < -GEOMETRY_TOL:
        raise QCDValidationError("child is not contained in every progenitor")
    return margins


@dataclass(frozen=True)
class World:
    id: str
    host_id: str

    def __post_init__(self) -> None:
        require_id(self.id, "world id")
        require_id(self.host_id, "host id")


@dataclass(frozen=True)
class Module:
    id: str
    world_id: str | None
    tier: int
    generation: int = 0
    parents: tuple[str, ...] = ()
    active: bool = True

    def __post_init__(self) -> None:
        require_id(self.id, "module id")
        if self.world_id is not None:
            require_id(self.world_id, "world id")
        require_integer(self.tier, "Tier")
        require_integer(self.generation, "generation")
        object.__setattr__(self, "parents", tuple(self.parents))
        if len(set(self.parents)) != len(self.parents) or self.id in self.parents:
            raise QCDValidationError("invalid progenitor identities")


@dataclass(frozen=True)
class WorldRegistry:
    spheres: tuple[Sphere, ...]
    modules: tuple[Module, ...]
    worlds: tuple[World, ...]
    version: int = 0

    def __post_init__(self) -> None:
        for name in ("spheres", "modules", "worlds"):
            object.__setattr__(self, name, tuple(getattr(self, name)))
            identities = [item.id for item in getattr(self, name)]
            if len(identities) != len(set(identities)):
                raise QCDValidationError(f"duplicate {name} identities")
        require_integer(self.version, "registry version")
        spheres = {sphere.id: sphere for sphere in self.spheres}
        modules = {module.id: module for module in self.modules}
        worlds = {world.id: world for world in self.worlds}
        if set(spheres) != set(modules):
            raise QCDValidationError("each module requires its own identified sphere")
        roots = [module for module in self.modules if module.world_id is None]
        if len(roots) != 1 or roots[0].tier != 0:
            raise QCDValidationError("registry requires one explicit Tier-0 responsibility root")
        hosts = [world.host_id for world in self.worlds]
        if len(hosts) != len(set(hosts)) or any(host not in modules for host in hosts):
            raise QCDValidationError("each world requires a distinct registered host")
        for module in self.modules:
            if module.world_id is not None:
                if module.world_id not in worlds:
                    raise QCDValidationError("unknown membership world")
                host = modules[worlds[module.world_id].host_id]
                if module.tier != host.tier + 1:
                    raise QCDValidationError("membership must increase contextual Tier by one")
                if not spheres[host.id].contains(spheres[module.id]):
                    raise QCDValidationError("member outside its declared host")
            if module.parents:
                if any(parent not in modules for parent in module.parents):
                    raise QCDValidationError("unknown progenitor")
                parents = [modules[parent] for parent in module.parents]
                if any(
                    parent.world_id != module.world_id or parent.tier != module.tier
                    for parent in parents
                ):
                    raise QCDValidationError("regional progenitors must share world and Tier")
                if module.generation != 1 + max(parent.generation for parent in parents):
                    raise QCDValidationError("regional generation must follow its progenitors")
                certify_containment(spheres[module.id], tuple(spheres[p.id] for p in parents))

    @property
    def snapshot_hash(self) -> str:
        return content_hash(self)

    def module(self, module_id: str) -> Module:
        for module in self.modules:
            if module.id == module_id:
                return module
        raise QCDValidationError(f"unknown module {module_id}")

    def sphere(self, module_id: str) -> Sphere:
        for sphere in self.spheres:
            if sphere.id == module_id:
                return sphere
        raise QCDValidationError(f"unknown sphere {module_id}")

    def _world_chain(self, module_id: str) -> list[tuple[str, str]]:
        module = self.module(module_id)
        worlds = {world.id: world for world in self.worlds}
        chain: list[tuple[str, str]] = []
        while module.world_id is not None:
            world = worlds[module.world_id]
            chain.append((world.id, world.host_id))
            module = self.module(world.host_id)
        return chain

    def required_route(self, source: str, target: str) -> tuple[str, ...]:
        """Immediate hosts crossed when travelling up, then down, the world tree."""
        left, right = self._world_chain(source), self._world_chain(target)
        while left and right and left[-1][0] == right[-1][0]:
            left.pop()
            right.pop()
        return tuple(host for _, host in left) + tuple(host for _, host in reversed(right))

    def validate_route(self, source: str, target: str, route: tuple[str, ...]) -> None:
        if tuple(route) != self.required_route(source, target):
            raise QCDValidationError("route bypasses or invents an immediate host boundary")


GeometrySnapshot = WorldRegistry
