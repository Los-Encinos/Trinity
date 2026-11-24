"""Compile definitions without actors; reject incomplete and cyclic contracts."""

from dataclasses import dataclass, field
from types import MappingProxyType

from .model import SidPlan
from .operators import OperatorRegistry
from .types import CODEC, digest

COMPILE_ALGORITHM = "sid-kahn-layers-v2"


@dataclass(frozen=True, slots=True)
class CompiledPlan:
    plan: SidPlan
    operators: OperatorRegistry
    order: tuple[str, ...]
    fingerprint: str
    ports: object = None
    _definitions: object = field(init=False, repr=False, compare=False)
    _operations: object = field(init=False, repr=False, compare=False)
    _producers: object = field(init=False, repr=False, compare=False)

    def __post_init__(self):
        object.__setattr__(
            self, "_definitions", MappingProxyType({v.key: v for v in self.plan.variables})
        )
        object.__setattr__(
            self,
            "_operations",
            MappingProxyType({d.operation_id: d for d in self.plan.derivations}),
        )
        object.__setattr__(
            self,
            "_producers",
            MappingProxyType(
                {key: d.operation_id for d in self.plan.derivations for key in d.outputs}
            ),
        )

    @property
    def definitions(self):
        return self._definitions

    @property
    def operations(self):
        return self._operations

    @property
    def producers(self):
        return self._producers

    @property
    def sources(self):
        return tuple(v.key for v in self.plan.variables if v.role != "derived")


def compile_plan(
    plan, operator_registry, port_catalog=None, *, groups=(), guards=(), active_values=None
):
    if guards:
        from .guards import lower_guards

        plan, operator_registry = lower_guards(
            plan, operator_registry, guards, active_values=active_values
        )
    if groups:
        from .groups import lower_groups

        plan, operator_registry = lower_groups(plan, operator_registry, groups)
    definitions = {v.key: v for v in plan.variables}
    operations = {d.operation_id: d for d in plan.derivations}
    if not definitions or len(definitions) != len(plan.variables):
        raise ValueError("empty or duplicate variable definitions")
    if len(operations) != len(plan.derivations):
        raise ValueError("duplicate operation identity")
    if any((key.world_id, key.task_id) != (plan.world_id, plan.task_id) for key in definitions):
        raise ValueError("foreign identity requires a local import binding")
    producers = {}
    for d in plan.derivations:
        if any(key not in definitions for key in (*d.inputs, *d.outputs)):
            raise ValueError("unknown variable reference")
        for key in d.outputs:
            if definitions[key].role != "derived" or key in producers:
                raise ValueError("derived variables need a unique producer")
            producers[key] = d.operation_id
        operator_registry.get(d.operator_id, d.operator_revision).contract(
            tuple(definitions[k] for k in d.inputs),
            tuple(definitions[k] for k in d.outputs),
            d.parameters,
        )
    if any(v.role == "derived" and v.key not in producers for v in plan.variables):
        raise ValueError("derived variable has no producer")
    pending = {
        d.operation_id: {producers[k] for k in d.inputs if k in producers} for d in plan.derivations
    }
    # Preserve the historical lexicographic order *within topological layers*.
    # Adjacencies replace repeated full scans, including on long chains.
    children = {key: [] for key in pending}
    indegrees = {key: len(deps) for key, deps in pending.items()}
    for child, parents in pending.items():
        for parent in parents:
            children[parent].append(child)
    ready = sorted(key for key, degree in indegrees.items() if not degree)
    order = []
    while ready:
        following = []
        order.extend(ready)
        for parent in ready:
            for child in children[parent]:
                indegrees[child] -= 1
                if indegrees[child] == 0:
                    following.append(child)
        ready = sorted(following)
    if len(order) != len(operations):
        raise ValueError("instantaneous dependency cycle")
    if port_catalog is not None:
        port_catalog.validate(plan)
    elif any(v.role == "imported" for v in plan.variables):
        raise ValueError("imports require verified boundary summaries")
    return CompiledPlan(
        plan, operator_registry, tuple(order), digest((CODEC, plan, port_catalog)), port_catalog
    )
