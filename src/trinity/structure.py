"""Experimental worlds and genealogy, independent of quantum registers.

Snapshots are immutable. All registry writes validate a complete candidate before
committing it. The verifier deliberately accepts raw snapshots for fault injection.
"""

from dataclasses import dataclass, replace
from math import dist

from ._validation import ATOL, identifiers
from .geometry import Geometry, Sphere
from .recursion import generate_first_generation


@dataclass(frozen=True, slots=True)
class Module:
    id: str
    sphere: Sphere
    world_id: str | None
    tier: int
    generation: int = 0


@dataclass(frozen=True, slots=True)
class World:
    id: str
    envelope_id: str
    members: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class RegionalBirth:
    child_id: str
    parents: tuple[str, ...]
    provenance: str


@dataclass(frozen=True, slots=True)
class Structure:
    root_id: str
    modules: tuple[Module, ...]
    worlds: tuple[World, ...] = ()
    births: tuple[RegionalBirth, ...] = ()
    length_unit: str = "L"

    def module(self, module_id):
        return next(m for m in self.modules if m.id == module_id)

    def world(self, world_id):
        return next(w for w in self.worlds if w.id == world_id)


@dataclass(frozen=True, slots=True)
class StructuralCheck:
    invariant: str
    subject: str
    passed: bool
    detail: str
    normalized_margin: float | None = None


@dataclass(frozen=True, slots=True)
class StructureReport:
    checks: tuple[StructuralCheck, ...]

    @property
    def passed(self):
        return all(c.passed for c in self.checks)

    @property
    def failures(self):
        return tuple(c for c in self.checks if not c.passed)


def containment_margin(child: Sphere, parent: Sphere):
    """Dimensionless distance-plus-radius certificate, not surface sampling."""
    return (parent.radius - dist(child.center, parent.center) - child.radius) / parent.radius


def ancestors(births, module_id):
    parents = {b.child_id: b.parents for b in births}
    found, todo = set(), list(parents.get(module_id, ()))
    while todo:
        current = todo.pop()
        if current not in found:
            found.add(current)
            todo.extend(parents.get(current, ()))
    return found


def verify_structure(state: Structure, *, previous: Structure | None = None) -> StructureReport:
    """Independently inspect stored geometry, membership and ancestry; never repair."""
    checks = []

    def check(code, subject, passed, detail, margin=None):
        checks.append(StructuralCheck(code, subject, bool(passed), detail, margin))

    mids = [m.id for m in state.modules]
    wids = [w.id for w in state.worlds]
    check("I1", "modules", len(set(mids)) == len(mids), "unique module identities")
    check("I1", "worlds", len(set(wids)) == len(wids), "unique world identities")
    modules = {m.id: m for m in state.modules}
    worlds = {w.id: w for w in state.worlds}
    check("I6", "root", state.root_id in modules, "root exists")
    check("I7", "units", bool(state.length_unit.strip()), "shared nonempty length unit")
    envelopes = [w.envelope_id for w in state.worlds]
    check("I6", "envelopes", len(set(envelopes)) == len(envelopes), "one world per envelope")
    for world in state.worlds:
        check("I7", world.id, world.envelope_id in modules, "envelope exists")
        check("I6", world.id, len(set(world.members)) == len(world.members), "unique membership")
        for member in world.members:
            check(
                "I6",
                world.id + "/" + member,
                member in modules and modules[member].world_id == world.id,
                "membership agrees with host",
            )
    for m in state.modules:
        check("I1", m.id, bool(m.id.strip()) and m.id == m.sphere.id, "sphere and module identity")
        check(
            "I5",
            m.id,
            type(m.generation) is int and m.generation >= 0,
            "nonnegative local generation",
        )
        if m.id == state.root_id:
            check(
                "I6",
                m.id,
                m.world_id is None and type(m.tier) is int and m.tier == 0,
                "root is Tier 0 without host",
            )
            check("I6", m.id, all(m.id not in w.members for w in state.worlds), "root not a member")
            continue
        hosts = [w for w in state.worlds if m.id in w.members]
        check(
            "I6",
            m.id,
            len(hosts) == 1 and hosts[0].id == m.world_id,
            "exactly one matching primary host",
        )
        if m.world_id not in worlds or worlds[m.world_id].envelope_id not in modules:
            check("I7", m.id, False, "missing host or envelope")
            continue
        envelope = modules[worlds[m.world_id].envelope_id]
        check(
            "I4",
            m.id,
            type(m.tier) is int and m.tier == envelope.tier + 1,
            "Tier derived from envelope",
        )
        margin = containment_margin(m.sphere, envelope.sphere)
        check("I7", m.id, margin >= 0, "whole ball inside envelope", margin)
        seen, cursor = {m.id}, envelope
        while cursor.id != state.root_id:
            if cursor.id in seen or cursor.world_id not in worlds:
                break
            seen.add(cursor.id)
            next_id = worlds[cursor.world_id].envelope_id
            if next_id not in modules:
                break
            cursor = modules[next_id]
        check("I6", m.id, cursor.id == state.root_id, "host chain reaches root without cycle")
    children = [b.child_id for b in state.births]
    check("I8", "births", len(set(children)) == len(children), "one immutable birth per child")
    for birth in state.births:
        ids = birth.parents
        valid = (
            birth.child_id in modules
            and len(ids) >= 2
            and len(set(ids)) == len(ids)
            and all(p in modules for p in ids)
            and bool(birth.provenance.strip())
        )
        check("I4", birth.child_id, valid, "birth has existing distinct parents and provenance")
        if not valid:
            continue
        child = modules[birth.child_id]
        parents = [modules[p] for p in ids]
        check(
            "I4",
            child.id,
            all(p.world_id == child.world_id and p.tier == child.tier for p in parents)
            and child.world_id is not None,
            "regional birth stays in parental world and Tier",
        )
        check(
            "I5",
            child.id,
            child.generation == 1 + max(p.generation for p in parents),
            "regional generation increases independently of Tier",
        )
        check(
            "I8", child.id, child.id not in ancestors(state.births, child.id), "acyclic genealogy"
        )
        check(
            "I8",
            child.id,
            all(not (set(ids) - {p}) & ancestors(state.births, p) for p in ids),
            "no ancestral coparents",
        )
        for parent in parents:
            margin = containment_margin(child.sphere, parent.sphere)
            detail = "contained with resolved positive margin"
            if 0 <= margin <= ATOL:
                detail = "unresolved_near_boundary"
            check("I3", child.id + "/" + parent.id, margin > ATOL, detail, margin)
    born = set(children)
    for m in state.modules:
        if m.id not in born:
            check("I5", m.id, m.generation == 0, "seed generation is zero")
    if previous is not None:
        check("I2", "root", previous.root_id == state.root_id, "root unchanged")
        check("I2", "units", previous.length_unit == state.length_unit, "units unchanged")
        for old in previous.modules:
            check("I2", old.id, modules.get(old.id) == old, "existing module unchanged")
        for old in previous.births:
            check("I8", old.child_id, old in state.births, "historical genealogy retained")
        for old in previous.worlds:
            now = worlds.get(old.id)
            check(
                "I6",
                old.id,
                now is not None
                and now.envelope_id == old.envelope_id
                and set(old.members) <= set(now.members),
                "world ownership and memberships retained",
            )
    return StructureReport(tuple(checks))


class StructuralRegistry:
    """Transactional local structure; use GrowthManager to serialize async requests."""

    def __init__(self, root: Sphere, *, length_unit="L"):
        self._state = Structure(root.id, (Module(root.id, root, None, 0),), length_unit=length_unit)
        self._commit(self._state)

    @property
    def state(self):
        return self._state

    @classmethod
    def from_snapshot(cls, snapshot):
        registry = cls(snapshot.module(snapshot.root_id).sphere, length_unit=snapshot.length_unit)
        registry._commit(snapshot)
        return registry

    def _commit(self, candidate):
        report = verify_structure(candidate, previous=self._state)
        if not report.passed:
            raise ValueError(
                "; ".join(f"{c.invariant}:{c.subject}:{c.detail}" for c in report.failures)
            )
        self._state = candidate

    def add_world(self, world_id, envelope_id):
        identifiers((world_id,), "world")
        identifiers((envelope_id,), "envelope")
        self._commit(replace(self.state, worlds=(*self.state.worlds, World(world_id, envelope_id))))
        return self.state.world(world_id)

    def add_module(self, sphere: Sphere, world_id):
        return self._add(sphere, world_id)

    def _add(self, sphere, world_id, birth=None):
        state = self.state
        try:
            world = state.world(world_id)
            tier = state.module(world.envelope_id).tier + 1
            generation = (
                0 if birth is None else 1 + max(state.module(p).generation for p in birth.parents)
            )
        except StopIteration as error:
            raise ValueError("unknown world, envelope or parent") from error
        module = Module(sphere.id, sphere, world_id, tier, generation)
        worlds = tuple(
            replace(w, members=(*w.members, sphere.id)) if w.id == world_id else w
            for w in state.worlds
        )
        self._commit(
            replace(
                state,
                modules=(*state.modules, module),
                worlds=worlds,
                births=state.births if birth is None else (*state.births, birth),
            )
        )
        return module

    def create_child(self, sphere, world_id, parents, *, provenance="explicit_candidate-v0.1"):
        parents = tuple(sorted(identifiers(parents, "parents")))
        return self._add(sphere, world_id, RegionalBirth(sphere.id, parents, provenance))

    def create_pair_child(self, child_id, world_id, parents, *, eta=0.5):
        """Adapter to unchanged R1; registry adds context and ancestry checks."""
        try:
            geometry = Geometry(
                tuple(self.state.module(p).sphere for p in parents), self.state.length_unit
            )
        except StopIteration as error:
            raise ValueError("unknown parent") from error
        attempt = generate_first_generation(geometry, [parents], eta=eta).attempts[0]
        if attempt.child is None:
            raise ValueError(attempt.status)
        sphere = replace(attempt.child, id=child_id)
        return self.create_child(sphere, world_id, parents, provenance="R1-equal-pair-v0.1")
