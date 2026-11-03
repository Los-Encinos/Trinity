"""Conservative or explicitly specialized guards; guard reads always enter signatures."""

from dataclasses import dataclass, replace

from .model import Derivation
from .operators import Operator, OperatorRegistry
from .types import ValueType, digest


@dataclass(frozen=True, slots=True)
class GuardSpec:
    operation_id: str
    guard: object
    when_true: Derivation
    when_false: Derivation


def lower_guards(plan, registry, guards, *, active_values=None):
    definitions = {v.key: v for v in plan.variables}
    members = {d.operation_id: d for d in plan.derivations}
    entries = list(registry.entries)
    replacements = {}
    for spec in guards:
        if spec.operation_id in replacements or spec.operation_id not in members:
            raise ValueError("unknown or duplicate guarded operation")
        if spec.guard not in definitions or definitions[spec.guard].value_type != ValueType.BOOLEAN:
            raise ValueError("boolean guard required")
        original = members[spec.operation_id]
        if any(b.outputs != original.outputs for b in (spec.when_true, spec.when_false)):
            raise ValueError("guard branches must publish the same batch")
        for branch in (spec.when_true, spec.when_false):
            registry.get(branch.operator_id, branch.operator_revision).contract(
                tuple(definitions[k] for k in branch.inputs),
                tuple(definitions[k] for k in branch.outputs),
                branch.parameters,
            )
        selected = None if active_values is None else active_values[spec.guard]
        if selected is not None and (
            type(selected) is not bool or definitions[spec.guard].role == "derived"
        ):
            raise ValueError("active guard specialization requires a fixed boolean source")
        branches = (
            (spec.when_true, spec.when_false)
            if selected is None
            else (spec.when_true if selected else spec.when_false,)
        )
        inputs = (spec.guard, *sorted({k for b in branches for k in b.inputs} - {spec.guard}))
        runtime = GuardRuntime(spec, inputs, registry, selected)
        name = "sid-guard:" + digest((spec, selected))
        entries.append(
            Operator(
                name,
                1,
                runtime.contract,
                runtime.execute,
                runtime.validate,
                "explicit-guard-reads-v1",
            )
        )
        replacements[spec.operation_id] = replace(
            original, operator_id=name, inputs=inputs, operator_revision=1, parameters=()
        )
    return replace(
        plan, derivations=tuple(replacements.get(d.operation_id, d) for d in plan.derivations)
    ), OperatorRegistry(entries)


class GuardRuntime:
    def __init__(self, spec, inputs, registry, selected):
        self.spec, self.inputs, self.registry, self.selected = spec, inputs, registry, selected

    def contract(self, inputs, outputs, parameters):
        if (
            parameters
            or tuple(v.key for v in inputs) != self.inputs
            or tuple(v.key for v in outputs) != self.spec.when_true.outputs
        ):
            raise ValueError("guard interface mismatch")

    def branch(self, values):
        guard = values[0]
        if type(guard) is not bool or (self.selected is not None and guard != self.selected):
            raise ValueError("guard changed; compile a new active branch plan")
        branch = self.spec.when_true if guard else self.spec.when_false
        reads = dict(zip(self.inputs, values, strict=True))
        operator = self.registry.get(branch.operator_id, branch.operator_revision)
        return branch, operator, tuple(reads[k] for k in branch.inputs)

    def execute(self, values, parameters):
        branch, operator, reads = self.branch(values)
        return tuple(operator.execute(reads, branch.parameters))

    def validate(self, values, results, parameters):
        branch, operator, reads = self.branch(values)
        return operator.validate(reads, results, branch.parameters)
