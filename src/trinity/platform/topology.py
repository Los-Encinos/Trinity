"""Compiled structural witnesses and observable-only spatial updates.

Compilation is charged to setup/update. Snapshots contain no spheres; permissions
and version/expiry checks remain the responsibility of the domain admission gate.
"""

from dataclasses import asdict, dataclass, replace
from time import perf_counter

from trinity.crc.mapping import RegionMapping
from trinity.qcd.audit import digest
from trinity.sid.types import digest as structural_digest


@dataclass(frozen=True)
class TopologySnapshot:
    revision: int
    modules: tuple
    worlds: tuple
    births: tuple
    routes: tuple
    attributes: tuple
    source_hash: str
    route_profile: str = "sid-regional-strict-v1"

    def __post_init__(self):
        for field in ("modules", "worlds", "births", "routes", "attributes"):
            if not isinstance(getattr(self, field), tuple):
                raise ValueError("immutable topology tuples required")
        if type(self.revision) is not int or self.revision < 0 or not self.source_hash:
            raise ValueError("topology revision and provenance required")
        if self.route_profile not in ("sid-regional-strict-v1", "p6-host-v1"):
            raise ValueError("unsupported route profile")
        modules = {row[0]: row for row in self.modules}
        worlds = {row[0]: row for row in self.worlds}
        if len(modules) != len(self.modules) or len(worlds) != len(self.worlds):
            raise ValueError("duplicate topology identity")
        for _name, world, tier, generation in self.modules:
            if world is not None:
                if world not in worlds or worlds[world][1] not in modules:
                    raise ValueError("missing immediate host")
                if tier != modules[worlds[world][1]][2] + 1:
                    raise ValueError("invalid topology Tier")
            elif tier != 0:
                raise ValueError("invalid root Tier")
            if generation < 0:
                raise ValueError("invalid topology generation")
        if self.route_profile == "sid-regional-strict-v1":
            births = dict(self.births)
            for sender, receiver, _boundary, hops in self.routes:
                if sender not in modules or receiver not in modules:
                    raise ValueError("unknown route endpoint")
                cursor = sender
                for a, b, world in hops:
                    if a != cursor or world not in worlds:
                        raise ValueError("discontinuous topology route")
                    _, host, members = worlds[world]
                    envelope = (a == host and b in members) or (b == host and a in members)
                    regional = a in births.get(b, ()) and modules[a][1] == world == modules[b][1]
                    if not (envelope or regional):
                        raise ValueError("undeclared immediate boundary or regional incidence")
                    cursor = b
                if cursor != receiver:
                    raise ValueError("incomplete topology route")

    @property
    def sha256(self):
        return digest(asdict(self))


class LogicalResponsibilities:
    """Explicit one-to-executor K; no geometry construction or inference."""

    def compile(self, compiled_plan, topology, *, snapshot):
        if snapshot.plan_digest != compiled_plan.fingerprint:
            raise ValueError("mapping plan mismatch")
        regions = tuple(sorted({op.region_id for op in snapshot.operations}))
        return RegionMapping(
            regions,
            tuple((op.key, ((op.region_id, 1.0),)) for op in snapshot.operations),
            "declared-executors-v1",
        )


def compile_structure(registry):
    from trinity.sid.routes import BlockedRoute, Routes

    native = Routes(registry)
    state = registry.state
    routes = []
    for source in state.modules:
        for destination in state.modules:
            for boundary in (False, True):
                try:
                    path = native.path(source.id, destination.id, boundary=boundary)
                    routes.append((source.id, destination.id, boundary, path))
                except BlockedRoute:
                    pass
    return TopologySnapshot(
        0,
        tuple((m.id, m.world_id, m.tier, m.generation) for m in state.modules),
        tuple((w.id, w.envelope_id, w.members) for w in state.worlds),
        tuple((b.child_id, b.parents) for b in state.births),
        tuple(routes),
        (),
        structural_digest(state),
    )


def declared_registry(snapshot):
    """Read-only logical facade for fixed SID plans, with no geometric records."""
    from types import SimpleNamespace

    class State:
        modules = tuple(
            SimpleNamespace(id=i, world_id=w, tier=t, generation=g)
            for i, w, t, g in snapshot.modules
        )
        worlds = tuple(
            SimpleNamespace(id=i, envelope_id=e, members=m) for i, e, m in snapshot.worlds
        )
        births = tuple(SimpleNamespace(child_id=i, parents=p) for i, p in snapshot.births)

        def module(self, name):
            return next(m for m in self.modules if m.id == name)

        def world(self, name):
            return next(w for w in self.worlds if w.id == name)

    return SimpleNamespace(state=State(), topology=snapshot)


@dataclass(frozen=True)
class BirthTemplate:
    """A finite, pre-certified structural transition; no runtime geometry search."""

    before_hash: str
    world: str
    parents: tuple[str, ...]
    child: str
    authority: str
    purpose: str
    after: TopologySnapshot


def compile_birth_template(registry, world, parents, child, authority, purpose, candidate):
    from trinity.growth import GrowthManager
    from trinity.structure import StructuralRegistry

    before = compile_structure(registry)
    copy = StructuralRegistry.from_snapshot(registry.state)
    GrowthManager(copy).request_nowait(
        world,
        parents,
        purpose=purpose,
        child_id=child,
        authorizer_id=authority,
        candidate=candidate,
    )
    after = replace(compile_structure(copy), revision=before.revision + 1)
    return BirthTemplate(
        before.sha256, world, tuple(sorted(parents)), child, authority, purpose, after
    )


def declared_routes(registry, snapshot, *, templates=(), max_modules=32, max_tier=3):
    from types import SimpleNamespace

    from trinity.sid.routes import BlockedRoute, Routes

    class DeclaredRoutes(Routes):
        def __init__(self):
            self.registry = registry
            self.suspended, self.capabilities = set(), {}
            self.growth = SimpleNamespace(_intents={}, _in_use={})
            self.paths = {
                (a, b, boundary): tuple(tuple(h) for h in hops)
                for a, b, boundary, hops in snapshot.routes
            }

        def prepare(self, compiled, bindings, activate, *, operations=None):
            state, previous, paths = registry.state, registry.topology, self.paths
            try:
                for binding in bindings:
                    if operations is not None and binding.operation_id not in operations:
                        continue
                    if binding.candidate is not None:
                        raise ValueError("compiled execution requires a certified template")
                    if binding.executor_id not in {m.id for m in registry.state.modules}:
                        template = next(
                            (
                                t
                                for t in templates
                                if (t.world, t.parents, t.child, t.authority, t.purpose)
                                == (
                                    binding.world_id,
                                    tuple(sorted(binding.parents)),
                                    binding.executor_id,
                                    binding.authority_id,
                                    "sid:" + binding.operation_id,
                                )
                            ),
                            None,
                        )
                        if template is None or template.before_hash != registry.topology.sha256:
                            raise ValueError("unsupported or obsolete birth template")
                        if (
                            len(template.after.modules) > max_modules
                            or max(m[2] for m in template.after.modules) > max_tier
                        ):
                            raise ValueError("compiled growth module/Tier budget exhausted")
                        next_registry = declared_registry(template.after)
                        registry.state, registry.topology = next_registry.state, template.after
                        self.paths = {
                            (a, b, flag): tuple(tuple(h) for h in hops)
                            for a, b, flag, hops in template.after.routes
                        }
                return super().prepare(compiled, bindings, activate, operations=operations)
            except BaseException:
                registry.state, registry.topology, self.paths = state, previous, paths
                raise

        def path(self, sender, receiver, *, boundary=False):
            try:
                return self.paths[sender, receiver, boundary]
            except KeyError as error:
                raise BlockedRoute("BLOCKED_ROUTE: undeclared topology route") from error

    return DeclaredRoutes()


class SpatialTopology:
    """P6 provider driven only by current public observations, never future events."""

    def __init__(self, mode, origin, destination):
        self.mode, self.origin, self.destination = mode, origin, destination
        self.snapshot = None
        self.compile_seconds = 0.0
        self.checks = self.updates = 0
        self._providers = ()

    def synchronize(self, providers, revision):
        from trinity.p6.models import Observation, TaskState
        from trinity.p6.oracle import feature_pair
        from trinity.p6.spatial import covers, registry

        if (
            self.snapshot is not None
            and providers == self._providers
            and revision == self.snapshot.revision
        ):
            return self.snapshot
        if self.snapshot is not None and revision <= self.snapshot.revision:
            raise ValueError("obsolete or conflicting topology update")
        started = perf_counter()
        source = registry(providers, revision)  # certifies containment and immediate hosts
        obs = Observation(
            TaskState(), providers, 0, revision, 0, self.origin, self.destination, False
        )
        attributes = tuple(
            (p.id, covers(p, self.origin), covers(p, self.destination), feature_pair(obs, p)[1])
            for p in providers
        )
        self.snapshot = TopologySnapshot(
            revision,
            tuple((m.id, m.world_id, m.tier, 0) for m in source.modules),
            tuple((w.id, w.host_id, ()) for w in source.worlds),
            (),
            tuple((p.id, p.host, p.version) for p in providers),
            attributes,
            digest([(p.id, p.center, p.radius, p.host) for p in providers]),
            "p6-host-v1",
        )
        self._providers = providers
        self._attributes = {p: (a, b, x) for p, a, b, x in attributes}
        self.compile_seconds += perf_counter() - started
        self.updates += 1
        return self.snapshot

    def covers(self, provider, point):
        self.checks += 1
        if self.mode == "spherical":
            from trinity.p6.spatial import covers

            return covers(provider, point)
        row = self._attributes[provider.id]
        if point == self.origin:
            return row[0]
        if point == self.destination:
            return row[1]
        raise ValueError("query outside compiled spatial contract")

    def query(self, point):
        return tuple(p.id for p in self._providers if self.covers(p, point))

    def features(self, observation, provider):
        if self.mode == "spherical":
            from trinity.p6.oracle import feature_pair

            return feature_pair(observation, provider)
        return (
            1.0 if provider.preference == observation.context else -1.0,
            self._attributes[provider.id][2],
        )
