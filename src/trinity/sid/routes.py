"""Strict regional delivery, explicit execution bindings and transactional growth."""

from dataclasses import dataclass

from trinity.geometry import Sphere
from trinity.growth import GrowthManager
from trinity.structure import verify_structure

from .model import identifier


class BlockedRoute(ValueError):
    pass


@dataclass(frozen=True, slots=True)
class ExecutionBinding:
    operation_id: str
    executor_id: str
    authority_id: str
    world_id: str
    parents: tuple[str, ...] = ()
    candidate: object = None

    def __post_init__(self):
        for value in (self.operation_id, self.executor_id, self.authority_id, self.world_id):
            identifier(value)
        object.__setattr__(self, "parents", tuple(self.parents))
        if self.parents and (len(self.parents) < 2 or len(set(self.parents)) != len(self.parents)):
            raise ValueError("distinct regional parents required")
        if self.candidate is not None and not isinstance(self.candidate, Sphere):
            raise ValueError("immutable sphere candidate required")


class Routes:
    policy = "sid-regional-strict-v1"

    def __init__(self, registry, *, growth=None, capabilities=()):
        if not verify_structure(registry.state).passed:
            raise ValueError("invalid structure")
        self.registry = registry
        self.growth = growth if growth is not None else GrowthManager(registry)
        self.capabilities = {module: tuple(ops) for module, ops in capabilities}
        self.suspended = set()

    def suspend(self, sender, receiver):
        self.suspended.add((sender, receiver))

    def resume(self, sender, receiver):
        self.suspended.discard((sender, receiver))

    def prepare(self, compiled, bindings, activate, *, operations=None):
        bindings = tuple(bindings)
        if len({b.operation_id for b in bindings}) != len(bindings) or {
            b.operation_id for b in bindings
        } != set(compiled.operations):
            raise ValueError("one execution binding per operation required")
        state = self.registry.state
        needed = set(compiled.operations) if operations is None else set(operations)
        intents, in_use = dict(self.growth._intents), dict(self.growth._in_use)
        try:
            for b in bindings:
                if b.world_id != compiled.plan.world_id or b.authority_id != compiled.plan.owner_id:
                    raise PermissionError("binding authority or context mismatch")
                if any(
                    compiled.definitions[k].authority_id != b.authority_id
                    for k in compiled.operations[b.operation_id].outputs
                ):
                    raise PermissionError("output publication authority needs explicit delegation")
                if b.operation_id not in needed:
                    continue
                if b.executor_id not in {m.id for m in self.registry.state.modules}:
                    if not b.parents:
                        raise BlockedRoute("BLOCKED_ROUTE: missing executor")
                    self.growth.request_nowait(
                        b.world_id,
                        b.parents,
                        purpose="sid:" + b.operation_id,
                        child_id=b.executor_id,
                        authorizer_id=b.authority_id,
                        candidate=b.candidate,
                    )
                module = self.registry.state.module(b.executor_id)
                if b.parents:
                    birth = next(
                        (
                            birth
                            for birth in self.registry.state.births
                            if birth.child_id == b.executor_id
                        ),
                        None,
                    )
                    if birth is None or birth.parents != tuple(sorted(b.parents)):
                        raise ValueError("binding does not match immutable regional birth")
                    if b.candidate is not None and module.sphere != b.candidate:
                        raise ValueError("binding candidate differs from existing geometry")
                if module.world_id != b.world_id:
                    raise BlockedRoute("BLOCKED_ROUTE: executor outside local world")
                allowed = self.capabilities.get(b.executor_id)
                if (
                    allowed is not None
                    and compiled.operations[b.operation_id].operator_id not in allowed
                ):
                    raise PermissionError("executor capability mismatch")
                activate(b.executor_id)
        except Exception:
            self.registry._state = state
            self.growth._intents, self.growth._in_use = intents, in_use
            raise
        return bindings

    def path(self, sender, receiver, *, boundary=False):
        state = self.registry.state
        try:
            sm, rm = state.module(sender), state.module(receiver)
        except StopIteration as error:
            raise BlockedRoute("BLOCKED_ROUTE: unknown endpoint") from error
        if sender == receiver:
            return ()
        for world in state.worlds:
            if (sender == world.envelope_id and receiver in world.members) or (
                receiver == world.envelope_id and sender in world.members
            ):
                return ((sender, receiver, world.id),)
        if sm.world_id == rm.world_id:
            if any(b.child_id == receiver and sender in b.parents for b in state.births):
                return ((sender, receiver, sm.world_id),)
            raise BlockedRoute("BLOCKED_ROUTE: peers require an authorized regional daughter")
        if not boundary:
            raise BlockedRoute("BLOCKED_ROUTE: cross-world delivery requires an import port")
        # Climb through immediate envelopes. No direct Tier 2 -> outer peer shortcut.
        if sm.world_id is not None:
            envelope = state.world(sm.world_id).envelope_id
            try:
                return (
                    (sender, envelope, sm.world_id),
                    *self.path(envelope, receiver, boundary=True),
                )
            except BlockedRoute:
                pass
        if rm.world_id is not None:
            envelope = state.world(rm.world_id).envelope_id
            if envelope != sender:
                prefix = self.path(sender, envelope, boundary=False)
                return (*prefix, (envelope, receiver, rm.world_id))
        raise BlockedRoute("BLOCKED_ROUTE: no admissible envelope path")

    def admit(self, sender, receiver, world_id):
        if (sender, receiver) in self.suspended:
            raise BlockedRoute("SUSPENDED_RELATION")
        if (sender, receiver, world_id) not in self.path(sender, receiver):
            raise BlockedRoute("BLOCKED_ROUTE: invalid world hop")
