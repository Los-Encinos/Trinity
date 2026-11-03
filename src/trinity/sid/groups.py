"""Declared Jacobi groups lower to one atomic, independently checked SID operation."""

import math
from dataclasses import dataclass, replace
from time import monotonic

from .model import Derivation
from .operators import Operator, OperatorRegistry
from .types import ValueType, digest, validate_value


@dataclass(frozen=True, slots=True)
class GroupSpec:
    group_id: str
    operations: tuple[str, ...]
    initial: tuple[float, ...]
    scales: tuple[float, ...]
    residual_tolerance: float = 1e-10
    increment_tolerance: float = 1e-10
    max_iterations: int = 1000
    seconds: float = 10.0

    def __post_init__(self):
        for name in ("operations", "initial", "scales"):
            object.__setattr__(self, name, tuple(getattr(self, name)))
        if (
            not self.group_id
            or not self.operations
            or len(set(self.operations)) != len(self.operations)
            or len(self.initial) != len(self.scales)
            or not self.initial
            or any(not math.isfinite(x) for x in self.initial)
            or any(not math.isfinite(x) or x <= 0 for x in self.scales)
            or any(
                not math.isfinite(x) or x <= 0
                for x in (self.residual_tolerance, self.increment_tolerance, self.seconds)
            )
            or type(self.max_iterations) is not int
            or self.max_iterations < 1
        ):
            raise ValueError("complete finite Jacobi group contract required")


@dataclass(frozen=True, slots=True)
class GroupEvidence:
    iterations: int
    residual: float
    increment: float


def lower_groups(plan, registry, groups):
    definitions = {v.key: v for v in plan.variables}
    derivations = {d.operation_id: d for d in plan.derivations}
    entries = list(registry.entries)
    replacements, removed = [], set()
    for spec in groups:
        if removed.intersection(spec.operations) or any(
            o not in derivations for o in spec.operations
        ):
            raise ValueError("unknown or overlapping solution group")
        members = tuple(derivations[o] for o in spec.operations)
        outputs = tuple(k for d in members for k in d.outputs)
        if (
            len(outputs) != len(set(outputs))
            or len(outputs) != len(spec.initial)
            or any(k.world_id != plan.world_id or k.task_id != plan.task_id for k in outputs)
        ):
            raise ValueError("group must have unique local outputs and initial values")
        if any(definitions[k].value_type != ValueType.FLOAT64 for k in outputs):
            raise ValueError("Jacobi v1 supports float64 components with declared scales")
        inputs = tuple(sorted({k for d in members for k in d.inputs if k not in outputs}))
        for member in members:
            registry.get(member.operator_id, member.operator_revision).contract(
                tuple(definitions[k] for k in member.inputs),
                tuple(definitions[k] for k in member.outputs),
                member.parameters,
            )
        runtime = JacobiRuntime(spec, members, outputs, inputs, definitions, registry)
        name = "sid-jacobi:" + digest((spec, members))
        entries.append(
            Operator(
                name,
                1,
                runtime.contract,
                runtime.execute,
                runtime.validate,
                "jacobi-residual-and-increment-v1",
            )
        )
        replacements.append(
            Derivation(
                spec.group_id,
                name,
                inputs,
                outputs,
                estimated_cost=sum(d.estimated_cost for d in members),
            )
        )
        removed.update(spec.operations)
    remaining = tuple(d for d in plan.derivations if d.operation_id not in removed)
    if {d.operation_id for d in remaining}.intersection(d.operation_id for d in replacements):
        raise ValueError("solution group identity collision")
    return replace(plan, derivations=(*remaining, *replacements)), OperatorRegistry(entries)


class JacobiRuntime:
    def __init__(self, spec, members, outputs, inputs, definitions, registry):
        self.spec, self.members, self.outputs, self.inputs = spec, members, outputs, inputs
        self.definitions, self.registry = definitions, registry
        self.evidence = {}

    def contract(self, inputs, outputs, parameters):
        if (
            parameters
            or tuple(v.key for v in inputs) != self.inputs
            or tuple(v.key for v in outputs) != self.outputs
        ):
            raise ValueError("group interface mismatch")

    def step(self, state, external):
        previous = {**external, **dict(zip(self.outputs, state, strict=True))}
        result = {}
        for member in self.members:
            operator = self.registry.get(member.operator_id, member.operator_revision)
            reads = tuple(previous[k] for k in member.inputs)
            values = tuple(operator.execute(reads, member.parameters))
            if len(values) != len(member.outputs) or not operator.validate(
                reads, values, member.parameters
            ):
                raise ValueError("group member validation failed")
            for key, value in zip(member.outputs, values, strict=True):
                definition = self.definitions[key]
                validate_value(value, definition.value_type, definition.domain)
                result[key] = value
        return tuple(result[k] for k in self.outputs)

    def distance(self, a, b):
        return max(abs(x - y) / scale for x, y, scale in zip(a, b, self.spec.scales, strict=True))

    def execute(self, values, parameters):
        if len(self.evidence) >= 10000:
            raise ValueError("group evidence budget exhausted")
        external = dict(zip(self.inputs, values, strict=True))
        state, started = self.spec.initial, monotonic()
        for iteration in range(1, self.spec.max_iterations + 1):
            if monotonic() - started >= self.spec.seconds:
                raise ValueError("group time budget exhausted")
            following = self.step(state, external)
            increment = self.distance(following, state)
            residual = self.distance(self.step(following, external), following)
            if (
                residual <= self.spec.residual_tolerance
                and increment <= self.spec.increment_tolerance
            ):
                self.evidence[digest((values, following))] = GroupEvidence(
                    iteration, residual, increment
                )
                return following
            state = following
        raise ValueError("group iteration budget exhausted")

    def validate(self, values, results, parameters):
        evidence = self.evidence.get(digest((values, results)))
        if evidence is None:
            return False
        residual = self.distance(
            self.step(results, dict(zip(self.inputs, values, strict=True))), results
        )
        return (
            residual <= self.spec.residual_tolerance
            and evidence.increment <= self.spec.increment_tolerance
        )


def recurrence(initial, transition, *, stop, max_steps):
    """Explicit temporal revisions: each transition consumes the complete preceding tuple."""
    if type(max_steps) is not int or max_steps < 1:
        raise ValueError("positive recurrence step budget required")
    state, history = tuple(initial), [tuple(initial)]
    for revision in range(1, max_steps + 1):
        if stop(state):
            return tuple(enumerate(history))
        state = tuple(transition(state, revision))
        history.append(state)
    if not stop(state):
        raise ValueError("recurrence step budget exhausted")
    return tuple(enumerate(history))


async def evaluate_recurrence(
    engine,
    compiled,
    bindings,
    *,
    state_key,
    output_key,
    initial,
    fixed_sources,
    stop,
    max_steps,
    timeout=10.0,
):
    """Unroll delayed state through real SID epochs and immutable historical links."""
    if type(max_steps) is not int or max_steps < 1:
        raise ValueError("positive recurrence step budget required")
    if compiled.definitions[state_key].role != "input" or output_key not in compiled.producers:
        raise ValueError("recurrence requires explicit source state and derived next state")
    state, previous, results = initial, None, []
    fixed = tuple(fixed_sources)
    if {ref.key for ref in fixed} != set(compiled.sources) - {state_key}:
        raise ValueError("complete fixed recurrence sources required")
    for _ in range(max_steps):
        if stop(state):
            return tuple(results)
        ref = engine.store.source(
            compiled,
            state_key,
            state,
            authorizer_id=compiled.definitions[state_key].authority_id,
            previous=previous,
        )
        eid = engine.open_epoch(
            compiled, (*fixed, ref), outputs=(output_key,), bindings=bindings, timeout=timeout
        )
        result = await engine.wait(eid)
        if result.state != "COMPLETED":
            raise ValueError("recurrence epoch failed: " + result.reason)
        results.append(result)
        state, previous = result.records[0].value, result.records[0].ref
    if not stop(state):
        raise ValueError("recurrence step budget exhausted")
    return tuple(results)
