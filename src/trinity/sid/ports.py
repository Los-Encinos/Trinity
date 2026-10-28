"""Versioned export contracts and independently named local imports."""

from dataclasses import dataclass

from .model import VariableKey
from .types import UnitSpec, ValueType, canonical


@dataclass(frozen=True, slots=True)
class ExportPort:
    port_id: str
    key: VariableKey
    authority_id: str
    revision: int
    value_type: ValueType
    unit: UnitSpec
    allowed_worlds: tuple[str, ...]

    def __post_init__(self):
        object.__setattr__(self, "allowed_worlds", tuple(self.allowed_worlds))
        if (
            not self.port_id
            or not self.authority_id
            or type(self.revision) is not int
            or self.revision < 1
        ):
            raise ValueError("invalid export identity or revision")


@dataclass(frozen=True, slots=True)
class ImportBinding:
    local_key: VariableKey
    export_port_id: str
    export_revision: int
    transformation_id: str = "identity"
    transformation_revision: int = 1
    representative_id: str = ""


@dataclass(frozen=True, slots=True)
class PortCatalog:
    exports: tuple[ExportPort, ...] = ()
    imports: tuple[ImportBinding, ...] = ()
    # Boundary owner supplies the complete potential dependency summary, including leaves.
    summaries: tuple[tuple[VariableKey, tuple[VariableKey, ...]], ...] = ()

    def __post_init__(self):
        object.__setattr__(self, "exports", tuple(self.exports))
        object.__setattr__(self, "imports", tuple(self.imports))
        object.__setattr__(self, "summaries", tuple((k, tuple(deps)) for k, deps in self.summaries))
        if (
            len({p.port_id for p in self.exports}) != len(self.exports)
            or len({b.local_key for b in self.imports}) != len(self.imports)
            or len({k for k, _ in self.summaries}) != len(self.summaries)
        ):
            raise ValueError("duplicate boundary identity")

    def binding(self, key):
        return next(b for b in self.imports if b.local_key == key)

    def export(self, binding):
        try:
            port = next(p for p in self.exports if p.port_id == binding.export_port_id)
        except StopIteration as error:
            raise ValueError("unknown export port") from error
        if (
            port.revision != binding.export_revision
            or binding.local_key.world_id not in port.allowed_worlds
            or (binding.transformation_id, binding.transformation_revision) != ("identity", 1)
        ):
            raise ValueError("export permission, revision or transformation mismatch")
        return port

    def validate(self, plan):
        definitions = {v.key: v for v in plan.variables}
        imported = {k for k, v in definitions.items() if v.role == "imported"}
        bindings = {b.local_key: b for b in self.imports if b.local_key in definitions}
        if set(bindings) != imported:
            raise ValueError("every import needs exactly one local binding")
        graph = dict(self.summaries)
        for key in definitions:
            if definitions[key].role != "imported":
                graph[key] = ()
        for d in plan.derivations:
            for key in d.outputs:
                graph[key] = d.inputs
        for key, binding in bindings.items():
            port = self.export(binding)
            if (definitions[key].value_type, definitions[key].unit) != (port.value_type, port.unit):
                raise ValueError("import contract mismatch")
            graph[key] = (port.key,)
        if any(dep not in graph for deps in graph.values() for dep in deps):
            raise ValueError("unverifiable external dependency; complete boundary summary required")
        pending = {key: set(deps) for key, deps in graph.items()}
        while pending:
            ready = {key for key, deps in pending.items() if not deps}
            if not ready:
                raise ValueError("cross-context dependency cycle")
            pending = {key: deps - ready for key, deps in pending.items() if key not in ready}

    def validate_origin(self, compiled, key, origin, value):
        port = self.export(self.binding(key))
        if (
            origin.ref.key != port.key
            or origin.authority_id != port.authority_id
            or not origin.validation.passed
            or canonical(value) != canonical(origin.value)
        ):
            raise ValueError("import origin or exported value mismatch")
        summaries = dict(self.summaries)
        actual_dependencies = {ref.key for ref in origin.inputs}
        if origin.origin is not None:
            actual_dependencies.add(origin.origin.key)
        if set(summaries.get(port.key, ())) != actual_dependencies:
            raise ValueError("export dependency summary does not match accepted origin")
        reachable, todo = set(), [port.key]
        while todo:
            current = todo.pop()
            if current not in reachable:
                reachable.add(current)
                todo.extend(summaries.get(current, ()))
        if any(ref.key not in reachable for ref in origin.source_refs):
            raise ValueError("export provenance exceeds verified boundary summary")
