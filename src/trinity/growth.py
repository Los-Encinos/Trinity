"""Experimental bounded, idempotent growth policy; no learned decisions."""

import asyncio
from dataclasses import dataclass
from math import dist

from ._validation import ATOL, identifiers
from .geometry import Geometry, Sphere
from .recursion import generate_first_generation
from .structure import StructuralRegistry


@dataclass(frozen=True, slots=True)
class GrowthBudget:
    max_modules: int = 1024
    max_tier: int = 100

    def __post_init__(self):
        if any(type(v) is not int or v < 1 for v in (self.max_modules, self.max_tier)):
            raise ValueError("positive integer growth budgets required")


class GrowthManager:
    """Reuse the same intent before checking capacity; hold lock through commit.

    Intent = world, sorted parent set, purpose, resulting local generation.
    Different intents keep their identities even with coincident geometry.
    """

    policy = "reuse-before-create-v0.1"

    def __init__(self, registry: StructuralRegistry, budget=None):
        self.registry = registry
        self.budget = GrowthBudget() if budget is None else budget
        if len(registry.state.modules) > self.budget.max_modules or any(
            m.tier > self.budget.max_tier for m in registry.state.modules
        ):
            raise ValueError("existing structure exceeds growth budget")
        self._lock = asyncio.Lock()
        self._intents = {}
        self._in_use = {}

    async def request(
        self,
        world_id,
        parents,
        *,
        purpose,
        child_id,
        authorizer_id,
        candidate: Sphere | None = None,
        eta=0.5,
    ):
        async with self._lock:
            return self._request(
                world_id,
                parents,
                purpose=purpose,
                child_id=child_id,
                authorizer_id=authorizer_id,
                candidate=candidate,
                eta=eta,
            )

    def request_nowait(
        self,
        world_id,
        parents,
        *,
        purpose,
        child_id,
        authorizer_id,
        candidate: Sphere | None = None,
        eta=0.5,
    ):
        """Non-awaiting transaction used by a serial local actor."""
        if self._lock.locked():
            raise RuntimeError("growth transaction already in progress")
        return self._request(
            world_id,
            parents,
            purpose=purpose,
            child_id=child_id,
            authorizer_id=authorizer_id,
            candidate=candidate,
            eta=eta,
        )

    def _request(
        self,
        world_id,
        parents,
        *,
        purpose,
        child_id,
        authorizer_id,
        candidate: Sphere | None = None,
        eta=0.5,
    ):
        """Atomic on the owning event loop; reject while an async owner holds the lock."""
        if not isinstance(purpose, str) or not purpose.strip():
            raise ValueError("growth purpose required")
        state = self.registry.state
        try:
            world = state.world(world_id)
            parent_ids = tuple(sorted(identifiers(parents, "parents")))
            generation = 1 + max(state.module(p).generation for p in parent_ids)
            tier = state.module(world.envelope_id).tier + 1
        except (StopIteration, ValueError) as error:
            raise ValueError("unknown growth context") from error
        if world.envelope_id != authorizer_id:
            raise PermissionError("growth requires immediate world authorization")
        if tier > self.budget.max_tier or len(state.modules) > self.budget.max_modules:
            raise ValueError("growth budget exhausted")
        key = (world_id, parent_ids, purpose, generation)
        signature = (candidate, eta)
        if key in self._intents:
            stored_signature, module = self._intents[key]
            if signature != stored_signature:
                raise ValueError("same intent with conflicting candidate or eta")
            if self._in_use.get(module.id, key) != key:
                raise ValueError("capacity currently in use by another intent")
            self._in_use[module.id] = key
            return module
        if candidate is None:
            geometry = Geometry(
                tuple(state.module(p).sphere for p in parent_ids), state.length_unit
            )
            attempt = generate_first_generation(geometry, [parent_ids], eta=eta).attempts[0]
            if attempt.child is None:
                raise ValueError(attempt.status)
            expected = attempt.child
            for birth in state.births:
                module = state.module(birth.child_id)
                if (
                    birth.parents == parent_ids
                    and module.world_id == world_id
                    and module.generation == generation
                    and module.id not in self._in_use
                    and dist(module.sphere.center, expected.center) / expected.radius <= ATOL
                    and abs(module.sphere.radius - expected.radius) / expected.radius <= ATOL
                ):
                    self._intents[key] = signature, module
                    self._in_use[module.id] = key
                    return module
        if len(state.modules) >= self.budget.max_modules or tier > self.budget.max_tier:
            raise ValueError("growth budget exhausted")
        if candidate is None:
            module = self.registry.create_pair_child(child_id, world_id, parent_ids, eta=eta)
        else:
            if candidate.id != child_id:
                raise ValueError("candidate identity mismatch")
            module = self.registry.create_child(candidate, world_id, parent_ids)
        self._intents[key] = signature, module
        self._in_use[module.id] = key
        return module

    async def release(self, world_id, parents, *, purpose, authorizer_id):
        """Release capacity, retaining identity, geometry, lineage and intent history."""
        async with self._lock:
            state = self.registry.state
            if state.world(world_id).envelope_id != authorizer_id:
                raise PermissionError("release requires world authorization")
            parents = tuple(sorted(parents))
            generation = 1 + max(state.module(p).generation for p in parents)
            key = (world_id, parents, purpose, generation)
            _, module = self._intents[key]
            if self._in_use.get(module.id) == key:
                del self._in_use[module.id]

    async def deploy_world(self, world_id, envelope_id, spheres, *, authorizer_id):
        """Atomic interior seed deployment, subject to the same global budgets."""
        async with self._lock:
            state = self.registry.state
            envelope = state.module(envelope_id)
            if authorizer_id != envelope_id:
                raise PermissionError("envelope must authorize its own interior world")
            spheres = tuple(spheres)
            if len(state.modules) + len(spheres) > self.budget.max_modules:
                raise ValueError("growth module budget exhausted")
            if envelope.tier + 1 > self.budget.max_tier:
                raise ValueError("growth depth budget exhausted")
            # Build on an isolated registry so failure leaves every original record intact.
            temporary = StructuralRegistry(
                state.module(state.root_id).sphere, length_unit=state.length_unit
            )
            temporary._state = state
            temporary.add_world(world_id, envelope_id)
            for sphere in spheres:
                temporary.add_module(sphere, world_id)
            self.registry._commit(temporary.state)
            return self.registry.state.world(world_id)
