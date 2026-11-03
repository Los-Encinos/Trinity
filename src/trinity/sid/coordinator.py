"""Explicit iterative step ports across worlds, coordinated by their common envelope.

Iterates travel as typed PROGRESS payloads, never accepted variable revisions.
Only the converged coherent group batch can enter publish_batch.
"""

import contextvars
import math
from dataclasses import dataclass
from time import monotonic

from .model import Derivation
from .operators import Operator
from .snapshot import WorkKey
from .types import ValueType, digest

execution_context = contextvars.ContextVar("sid_execution_context", default=None)


@dataclass(frozen=True, slots=True)
class StepPort:
    port_id: str
    world_id: str
    executor_id: str
    authority_id: str
    coordinator_id: str
    operator: Operator
    input_indices: tuple[int, ...]
    output_indices: tuple[int, ...]

    def __post_init__(self):
        object.__setattr__(self, "input_indices", tuple(self.input_indices))
        object.__setattr__(self, "output_indices", tuple(self.output_indices))
        if not self.port_id or not self.output_indices:
            raise ValueError("named iterative step port required")

    @property
    def manifest(self):
        return (
            self.port_id,
            self.world_id,
            self.executor_id,
            self.authority_id,
            self.coordinator_id,
            self.operator.operator_id,
            self.operator.revision,
            self.input_indices,
            self.output_indices,
        )


class CoordinatedJacobi:
    def __init__(self, spec, ports):
        self.spec, self.ports = spec, tuple(ports)
        outputs = tuple(i for p in self.ports for i in p.output_indices)
        if sorted(outputs) != list(range(len(spec.initial))) or len(
            {p.port_id for p in self.ports}
        ) != len(self.ports):
            raise ValueError("step ports must cover each group component exactly once")
        self.evidence = {}

    def operator(self):
        name = "sid-coordinated-jacobi:" + digest(
            (self.spec, tuple(p.manifest for p in self.ports))
        )
        return Operator(
            name,
            1,
            self.contract,
            self.execute,
            self.validate,
            "coordinated-jacobi-residual-and-increment-v1",
        )

    def contract(self, inputs, outputs, parameters):
        if (
            parameters
            or len(outputs) != len(self.spec.initial)
            or any(v.value_type != ValueType.FLOAT64 for v in (*inputs, *outputs))
        ):
            raise ValueError("coordinated Jacobi requires explicit float64 ports")
        definitions = (*outputs, *inputs)
        for port in self.ports:
            if any(type(i) is not int or not 0 <= i < len(definitions) for i in port.input_indices):
                raise ValueError("step port input index out of range")
            port.operator.contract(
                tuple(definitions[i] for i in port.input_indices),
                tuple(outputs[i] for i in port.output_indices),
                (),
            )

    def distance(self, left, right):
        return max(abs(a - b) / s for a, b, s in zip(left, right, self.spec.scales, strict=True))

    async def step(self, engine, run, operation, attempt, state, values, iteration):
        previous, following = (*state, *values), [None] * len(state)
        for port in self.ports:
            reads = tuple(previous[i] for i in port.input_indices)
            await engine.group_transfer(
                run, operation, attempt, port, reads, iteration, outward=True
            )
            lease = None
            try:
                if engine.dispatcher is not None:
                    key = WorkKey(
                        run.compiled.plan.world_id,
                        run.compiled.plan.task_id,
                        run.compiled.fingerprint,
                        run.spec.epoch_id,
                        operation.operation_id + f"/step/{iteration}/{port.port_id}",
                    )
                    lease = await engine.dispatcher.dispatch(
                        key,
                        operation.estimated_cost,
                        run.spec.deadline,
                        lambda: engine._admit_after_compute(run),
                    )
                result = tuple(port.operator.execute(reads, ()))
                if (
                    len(result) != len(port.output_indices)
                    or any(type(v) is not float or not math.isfinite(v) for v in result)
                    or not port.operator.validate(reads, result, ())
                ):
                    raise ValueError("cross-world step port rejected its result")
            finally:
                if lease is not None:
                    lease.release()
            await engine.group_transfer(
                run, operation, attempt, port, result, iteration, outward=False
            )
            for i, value in zip(port.output_indices, result, strict=True):
                following[i] = value
        return tuple(following)

    async def execute(self, values, parameters):
        context = execution_context.get()
        if context is None:
            raise ValueError("coordinated group requires a live SID context")
        engine, run, operation, attempt = context
        engine.open_group_session(run, operation, attempt, self.ports)
        state, started = self.spec.initial, monotonic()
        try:
            for iteration in range(1, self.spec.max_iterations + 1):
                engine._admit_after_compute(run)
                if monotonic() - started >= self.spec.seconds:
                    raise ValueError("coordinated group time budget exhausted")
                following = await self.step(
                    engine, run, operation, attempt, state, values, 2 * iteration
                )
                checked = await self.step(
                    engine, run, operation, attempt, following, values, 2 * iteration + 1
                )
                residual, increment = (
                    self.distance(checked, following),
                    self.distance(following, state),
                )
                if (
                    residual <= self.spec.residual_tolerance
                    and increment <= self.spec.increment_tolerance
                ):
                    self.evidence[digest((values, following))] = (iteration, residual, increment)
                    return following
                state = following
            raise ValueError("coordinated group iteration budget exhausted")
        finally:
            engine.close_group_session(run, operation, attempt)

    def validate(self, values, results, parameters):
        record = self.evidence.get(digest((values, results)))
        return bool(
            record
            and record[1] <= self.spec.residual_tolerance
            and record[2] <= self.spec.increment_tolerance
        )


def coordinated_derivation(group, inputs, outputs):
    operator = group.operator()
    return Derivation(
        group.spec.group_id, operator.operator_id, tuple(inputs), tuple(outputs)
    ), operator
