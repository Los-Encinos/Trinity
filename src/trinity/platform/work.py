"""Complete DAG execution with common admission, without an incremental SID store."""

import asyncio
import math
from time import monotonic, perf_counter

from trinity.crc.field import RelevanceField
from trinity.crc.policy import CRCPlanner
from trinity.crc.signals import SignalEstimator
from trinity.scheduling import ConventionalPolicy, WorkKey
from trinity.sid.dispatch import Dispatcher
from trinity.sid.snapshot import ExecutionSnapshot, OperationSnapshot
from trinity.sid.types import validate_value

from .topology import LogicalResponsibilities


class FullWorkProvider:
    def __init__(self, *, policy="sid", capacity=1):
        self.policy = (
            ConventionalPolicy(policy) if policy in {"sid", "fifo"} else CRCPlanner(mode=policy)
        )
        self.estimator = SignalEstimator() if policy not in {"sid", "fifo"} else None
        self.field = RelevanceField() if self.estimator is not None else None
        self.mapper = LogicalResponsibilities()
        self.dispatcher = Dispatcher(capacity, rank=self._rank, record=self._record)
        self.events, self.executions = [], 0
        self.counter = 0
        self._busy = False

    def _record(self, kind, **data):
        self.events.append({"kind": kind, **data})

    def snapshot(self, epoch_id):
        if epoch_id != self.epoch_id:
            raise ValueError("unknown full-execution epoch")
        return ExecutionSnapshot(
            epoch_id,
            self.compiled.fingerprint,
            "RUNNING",
            self.deadline,
            (),
            (),
            self.outputs,
            tuple(
                OperationSnapshot(
                    WorkKey(
                        self.compiled.plan.world_id,
                        self.compiled.plan.task_id,
                        self.compiled.fingerprint,
                        epoch_id,
                        op.operation_id,
                    ),
                    op.inputs,
                    op.outputs,
                    "VALID" if all(k in self.values for k in op.outputs) else "READY",
                    op.estimated_cost,
                    self.bindings[op.operation_id].executor_id,
                    tuple(k for k in op.outputs if k in self.required),
                )
                for op in (self.compiled.operations[i] for i in self.compiled.order)
            ),
            self.dispatcher.snapshot(),
            len(self.events),
        )

    def _rank(self, candidates, resources):
        if self.field is None:
            return self.policy.rank(candidates, None, resources)
        snap = self.snapshot(self.epoch_id)
        mapping = self.mapper.compile(self.compiled, None, snapshot=snap)
        field = self.field.update(self.estimator.estimate(snap), mapping)
        return self.policy.rank(candidates, field, resources, mapping=mapping)

    async def execute(self, compiled, values, bindings, outputs, *, routes, timeout=30.0):
        if self._busy:
            raise RuntimeError("full provider already executing a DAG")
        if type(timeout) not in (int, float) or not math.isfinite(timeout) or timeout <= 0:
            raise ValueError("finite positive timeout required")
        self._busy = True
        try:
            return await self._execute(
                compiled, values, bindings, outputs, routes=routes, timeout=timeout
            )
        finally:
            self._busy = False

    async def _execute(self, compiled, values, bindings, outputs, *, routes, timeout):
        if set(values) != set(compiled.sources):
            raise ValueError("complete unique source manifest required")
        self.compiled, self.values = compiled, dict(values)
        self.bindings = {b.operation_id: b for b in bindings}
        self.outputs = tuple(outputs)
        if (
            not self.outputs
            or len(set(self.outputs)) != len(self.outputs)
            or any(k not in compiled.definitions for k in self.outputs)
        ):
            raise ValueError("invalid output demand")
        self.deadline = monotonic() + timeout
        self.counter += 1
        self.epoch_id = f"full-{self.counter}"
        for key, value in self.values.items():
            d = compiled.definitions[key]
            validate_value(value, d.value_type, d.domain)
        self.required = set(self.outputs)
        todo = list(self.outputs)
        pending = set()
        while todo:
            key = todo.pop()
            if key in compiled.producers:
                op = compiled.operations[compiled.producers[key]]
                if op.operation_id not in pending:
                    pending.add(op.operation_id)
                    self.required.update(op.inputs)
                    todo.extend(op.inputs)
        routes.prepare(compiled, bindings, lambda _: None, operations=pending)

        def validate():
            if monotonic() >= self.deadline:
                raise TimeoutError("full DAG deadline")

        async def compute(name):
            operation = compiled.operations[name]
            binding = self.bindings[name]
            key = WorkKey(
                compiled.plan.world_id,
                compiled.plan.task_id,
                compiled.fingerprint,
                self.epoch_id,
                name,
            )
            lease = await self.dispatcher.dispatch(
                key, operation.estimated_cost, self.deadline, validate
            )
            try:
                validate()
                for source in operation.inputs:
                    producer = compiled.producers.get(source)
                    sender = (
                        self.bindings[producer].executor_id if producer else compiled.plan.owner_id
                    )
                    for a, b, world in routes.path(sender, binding.executor_id):
                        routes.admit(a, b, world)
                args = tuple(self.values[k] for k in operation.inputs)
                operator = compiled.operators.get(
                    operation.operator_id, operation.operator_revision
                )
                started = perf_counter()
                results = tuple(operator.execute(args, operation.parameters))
                seconds = perf_counter() - started
                validate()
                if len(results) != len(operation.outputs) or not operator.validate(
                    args, results, operation.parameters
                ):
                    raise ValueError("full DAG result validation failed")
                for key, value in zip(operation.outputs, results, strict=True):
                    definition = compiled.definitions[key]
                    validate_value(value, definition.value_type, definition.domain)
                for a, b, world in routes.path(binding.executor_id, binding.authority_id):
                    routes.admit(a, b, world)
                # Atomic batch publication after every check; no yield in this block.
                self.values.update(zip(operation.outputs, results, strict=True))
                self.executions += 1
                if self.estimator:
                    self.estimator.observe_cost((compiled.fingerprint, name), seconds)
                self._record("PUBLISH", operation=name)
            finally:
                lease.release()

        while pending:
            ready = [
                i
                for i in compiled.order
                if i in pending and all(k in self.values for k in compiled.operations[i].inputs)
            ]
            if not ready:
                raise ValueError("unsatisfied DAG dependencies")
            async with asyncio.TaskGroup() as group:
                for name in ready:
                    group.create_task(compute(name))
            pending.difference_update(ready)
        if self.field:
            self.field.snapshots.pop(self.epoch_id, None)
        return tuple(self.values[k] for k in self.outputs)
