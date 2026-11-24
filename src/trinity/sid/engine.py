"""Single-loop incremental SID with fixed epochs and real mailbox delivery."""

import asyncio
from dataclasses import dataclass, field
from time import monotonic, perf_counter
from uuid import uuid4

from trinity.mailbox import MailboxHost

from .dispatch import Dispatcher
from .messages import SidMessage, SidPayload
from .model import DemandState, EpochSpec, SidResult
from .planner import Planner
from .routes import BlockedRoute, Routes
from .snapshot import ExecutionSnapshot, OperationSnapshot, ResourceSnapshot, WorkKey
from .store import SidStore
from .types import canonical


@dataclass(slots=True)
class _Run:
    compiled: object
    spec: EpochSpec
    bindings: tuple
    future: asyncio.Future
    wake: asyncio.Event = field(default_factory=asyncio.Event)
    state: DemandState = DemandState.RUNNING
    reason: str = ""
    executions: int = 0
    reuses: int = 0
    runner: object = None
    timer: object = None
    workers: set = field(default_factory=set)
    states: dict = field(default_factory=dict)
    reasons: dict = field(default_factory=dict)
    observations: dict = field(default_factory=dict)
    started: float = field(default_factory=perf_counter)
    first_valid_seconds: float | None = None
    planner: object = None
    required: frozenset = frozenset()


class SidEngine:
    policy = "sid-regional-strict-v1"

    def __init__(
        self,
        registry,
        *,
        store=None,
        routes=None,
        max_pending=1024,
        delivery_hook=None,
        activation_validator=None,
        max_events=100000,
        max_event_bytes=64 * 1024 * 1024,
        capacity=None,
        selection_policy=None,
        executor=None,
        reuse_results=True,
        responsibility_provider=None,
        signal_estimator=None,
        work_policy=None,
    ):
        if any(type(v) is not int or v < 1 for v in (max_events, max_event_bytes)):
            raise ValueError("positive event history budgets required")
        self.registry = registry
        self.store = SidStore() if store is None else store
        self.routes = Routes(registry) if routes is None else routes
        self.delivery_hook, self.activation_validator = delivery_hook, activation_validator
        self.runs, self.events, self._seen = {}, [], {}
        self.host = MailboxHost(self._accept, self._delivered, max_pending=max_pending)
        self.closed = False
        self.planning_seconds = 0.0
        self.compute_seconds = self.crc_seconds = 0.0
        self.max_events, self.max_event_bytes = max_events, max_event_bytes
        self.event_bytes = 0
        self.event_budget_exhausted = False
        self._group_sessions, self._group_packets = {}, {}
        if selection_policy not in {None, "sid", "fifo", "adaptive", "crc", "graph"}:
            raise ValueError("unknown selection policy")
        if selection_policy is None and any(
            v is not None for v in (responsibility_provider, signal_estimator, work_policy)
        ):
            raise ValueError("injected planning requires an explicit selection policy")
        self.selection_policy = selection_policy
        self.executor = executor
        self.reuse_results = bool(reuse_results)
        self._owned_executor = False
        self._crc = None
        self._ordering = None
        if selection_policy in {"sid", "fifo"} and work_policy is None:
            from trinity.scheduling import ConventionalPolicy

            self._ordering = ConventionalPolicy(selection_policy)
        elif selection_policy is not None:
            from trinity.crc import CRCPlanner, RegionMapper, RelevanceField, SignalEstimator

            self._crc = (
                responsibility_provider if responsibility_provider is not None else RegionMapper(),
                signal_estimator if signal_estimator is not None else SignalEstimator(),
                RelevanceField(),
                work_policy if work_policy is not None else CRCPlanner(mode=selection_policy),
            )
        self.dispatcher = (
            None
            if capacity is None and selection_policy is None
            else Dispatcher(
                capacity if capacity is not None else 1,
                rank=self._rank if selection_policy is not None else None,
                record=self._event,
                max_pending=max_pending,
            )
        )

    def _work_key(self, run, operation_id):
        return WorkKey(
            run.compiled.plan.world_id,
            run.compiled.plan.task_id,
            run.compiled.fingerprint,
            run.spec.epoch_id,
            operation_id,
        )

    def snapshot(self, epoch_id):
        run = self.runs[epoch_id]
        satisfied = self.store.satisfied(epoch_id)
        required = run.required
        bindings = {b.operation_id: b for b in run.bindings}
        operations = []
        for operation in (run.compiled.operations[k] for k in run.compiled.order):
            state = run.states.get(operation.operation_id, "MISSING_INPUT")
            if all(k in satisfied for k in operation.outputs):
                state = "VALID"
            elif run.state in {DemandState.CANCELLED, DemandState.FAILED}:
                state = str(run.state)
            elif not any(k in required for k in operation.outputs):
                state = "UNREQUIRED"
            elif state not in {"RUNNING", "WAITING_CAPACITY", "BLOCKED_ROUTE"} and all(
                k in satisfied for k in operation.inputs
            ):
                state = "READY"
            operations.append(
                OperationSnapshot(
                    self._work_key(run, operation.operation_id),
                    operation.inputs,
                    operation.outputs,
                    state,
                    operation.estimated_cost,
                    bindings[operation.operation_id].executor_id,
                    tuple(k for k in operation.outputs if k in required),
                    run.reasons.get(
                        operation.operation_id,
                        state if state not in {"VALID", "RUNNING", "READY"} else "",
                    ),
                )
            )
        resources = (
            self.dispatcher.snapshot()
            if self.dispatcher
            else ResourceSnapshot(len(run.compiled.operations), len(run.workers), 0)
        )
        return ExecutionSnapshot(
            epoch_id,
            run.compiled.fingerprint,
            str(run.state),
            run.spec.deadline,
            run.spec.sources,
            tuple(satisfied.values()),
            run.spec.outputs,
            tuple(operations),
            resources,
            len(self.events),
        )

    def _rank(self, candidates, resources):
        started = perf_counter()
        try:
            if self._ordering is not None:
                return self._ordering.rank(candidates, None, resources)
            return self._crc_rank(candidates, resources)
        finally:
            self.crc_seconds += perf_counter() - started

    def _crc_rank(self, candidates, resources):
        from trinity.crc.mapping import RegionMapping
        from trinity.crc.model import FieldSnapshot

        mapper, estimator, field, policy = self._crc
        if self.selection_policy in {"sid", "fifo"}:
            return policy.rank(candidates, None, resources)
        masses, signals, assignments, regions = {}, [], [], set()
        expires_at = 1e300
        for eid in sorted({c.key.epoch_id for c in candidates}):
            run = self.runs[eid]
            snapshot = self.snapshot(eid)
            if self.selection_policy == "adaptive":
                signals.extend(estimator.estimate(snapshot, run.observations.items()).signals)
                continue
            mapping = mapper.compile(run.compiled, self.registry.state, snapshot=snapshot)
            observed = field.update(estimator.estimate(snapshot, run.observations.items()), mapping)
            expires_at = min(expires_at, observed.expires_at)
            signals.extend(observed.signals)
            assignments.extend(mapping.assignments)
            regions.update(mapping.regions)
            for region, mass in observed.masses:
                masses[region] = masses.get(region, 0.0) + mass
        if self.selection_policy == "adaptive":
            masses = {"logical-work": sum(s.relevance for s in signals)}
        combined = FieldSnapshot(
            "engine",
            len(self.events),
            "combined",
            estimator.version,
            tuple(signals),
            tuple(sorted(masses.items())),
            expires_at,
        )
        mapping = RegionMapping(tuple(sorted(regions)), tuple(assignments), "combined")
        return policy.rank(candidates, combined, resources, mapping=mapping)

    def observe(
        self, epoch_id, operation_id, *, authorizer_id, residual=None, residual_scale=1.0, gain=None
    ):
        from trinity.crc.model import nonnegative

        run = self.runs[epoch_id]
        self._admit_after_compute(run)
        binding = next(b for b in run.bindings if b.operation_id == operation_id)
        if authorizer_id not in {binding.authority_id, binding.executor_id}:
            raise PermissionError("observation requires operation authority or executor")
        if not 0 < residual_scale < float("inf"):
            raise ValueError("finite positive residual scale required")
        if residual is not None:
            nonnegative(residual)
        if gain is not None:
            nonnegative(gain)
        work = self._work_key(run, operation_id)
        run.observations[work] = (None if residual is None else residual / residual_scale, gain)
        self._event(
            "OBSERVATION",
            work=work,
            residual=residual,
            residual_scale=residual_scale,
            gain=gain,
            authorizer_id=authorizer_id,
        )

    async def apply_adaptation(
        self, controller, request, *, epoch_id, authorizer_id, activate=None
    ):
        run = self.runs[epoch_id]
        self._admit_after_compute(run)
        actors = tuple(self.host.actors)
        module = await controller.apply(
            request,
            snapshot=self.snapshot(epoch_id),
            growth=self.routes.growth,
            authorizer_id=authorizer_id,
            activate=self._activate if activate is None else activate,
            validate=lambda: self._admit_after_compute(run),
            rollback_activation=lambda: self.host.rollback_activation(actors),
        )
        self._event("ADAPTATION", epoch_id=epoch_id, request=request, module_id=module.id)
        return module

    def _admit(self, run, operation):
        if (
            run.state not in {DemandState.RUNNING, DemandState.WAITING}
            or monotonic() >= run.spec.deadline
        ):
            raise ValueError("inactive epoch or deadline at dispatch")
        satisfied = self.store.satisfied(run.spec.epoch_id)
        if not all(
            k in satisfied
            and self.store.valid_for_epoch(run.spec.epoch_id, self.store.get(satisfied[k]))
            for k in operation.inputs
        ):
            raise ValueError("inputs changed before dispatch")
        if (
            not all(k in satisfied for k in operation.outputs)
            and run.executions >= run.spec.max_operations
        ):
            raise ValueError("BUDGET: operation budget exhausted")

    async def __aenter__(self):
        return self

    async def __aexit__(self, *_):
        await self.close()

    def _event(self, kind, **fields):
        event = {"sequence": len(self.events) + 1, "kind": kind, **fields}
        size = len(canonical(event).encode())
        if (
            self.event_budget_exhausted
            or len(self.events) >= self.max_events
            or self.event_bytes + size > self.max_event_bytes
        ):
            self.event_budget_exhausted = True
            for run in self.runs.values():
                self._stop(run, DemandState.FAILED, "BUDGET: event history exhausted")
            return False
        self.events.append(event)
        self.event_bytes += size
        return True

    def _activate(self, receiver):
        self.registry.state.module(receiver)
        if receiver not in self.host.actors and self.activation_validator:
            self.activation_validator(receiver)
        self.host.activate(receiver)

    def open_epoch(
        self,
        compiled,
        source_manifest,
        *,
        outputs,
        bindings,
        timeout=10.0,
        max_operations=10000,
        epoch_id=None,
    ):
        if self.closed:
            raise RuntimeError("engine closed")
        if not 0 < timeout < float("inf") or type(max_operations) is not int or max_operations < 0:
            raise ValueError("finite positive deadline and nonnegative operation budget required")
        outputs, bindings = tuple(outputs), tuple(bindings)
        if not outputs or len(set(outputs)) != len(outputs):
            raise ValueError("unique demanded outputs required")
        planning_started = perf_counter()
        planner = Planner(compiled)
        required = planner.required(outputs)
        self.planning_seconds += perf_counter() - planning_started
        world = self.registry.state.world(compiled.plan.world_id)
        if world.envelope_id != compiled.plan.owner_id:
            raise PermissionError("plan owner must be the immediate envelope")
        eid = epoch_id or uuid4().hex
        if eid in self.runs:
            raise ValueError("duplicate epoch")
        spec = EpochSpec(
            eid,
            compiled.fingerprint,
            tuple(source_manifest),
            outputs,
            compiled.plan.owner_id,
            monotonic() + timeout,
            max_operations,
        )
        # No actors or growth until the source manifest has passed admission.
        if len({b.operation_id for b in bindings}) != len(bindings) or {
            b.operation_id for b in bindings
        } != set(compiled.operations):
            raise ValueError("complete unique execution bindings required")
        self.store.open_epoch(
            compiled, spec, tuple((b.operation_id, b.executor_id) for b in bindings)
        )
        run = _Run(
            compiled,
            spec,
            bindings,
            asyncio.get_running_loop().create_future(),
            planner=planner,
            required=required,
        )
        self.runs[eid] = run
        run.runner = asyncio.create_task(self._run(run), name=f"sid-epoch:{eid}")
        run.timer = asyncio.get_running_loop().call_later(
            timeout, self._stop, run, DemandState.FAILED, "DEADLINE"
        )
        self._event(
            "EPOCH_OPEN", epoch=spec, plan=compiled.plan, bindings=bindings, ports=compiled.ports
        )
        return eid

    async def wait(self, epoch_id):
        return await asyncio.shield(self.runs[epoch_id].future)

    def progress(self, epoch_id):
        run = self.runs[epoch_id]
        return {
            "state": run.state,
            "reason": run.reason,
            "executions": run.executions,
            "reuses": run.reuses,
            "satisfied": tuple(self.store.satisfied(epoch_id)),
            "operations_remaining": run.spec.max_operations - run.executions,
            "seconds_remaining": max(0, run.spec.deadline - monotonic()),
        }

    def _stop(self, run, state, reason):
        if run.future.done() or run.state in {
            DemandState.CANCELLED,
            DemandState.FAILED,
            DemandState.COMPLETED,
        }:
            return
        self.store.finish(run.spec.epoch_id)  # invalidate attempts before yielding control
        run.state, run.reason = state, reason
        for worker in run.workers:
            worker.cancel()
        run.wake.set()

    async def cancel(self, epoch_id, *, authorizer_id):
        run = self.runs[epoch_id]
        if authorizer_id != run.spec.owner_id:
            raise PermissionError("cancellation requires plan owner")
        self._stop(run, DemandState.CANCELLED, "CANCELLED")
        return await self.wait(epoch_id)

    def suspend(self, sender, receiver, *, authorizer_id):
        if authorizer_id not in {sender, self.registry.state.root_id}:
            raise PermissionError("suspension requires sender or responsible owner")
        self.routes.suspend(sender, receiver)
        self._event("RELATION_SUSPENDED", sender=sender, receiver=receiver)

    def resume(self, sender, receiver, *, authorizer_id):
        if authorizer_id not in {sender, self.registry.state.root_id}:
            raise PermissionError("reactivation requires sender or responsible owner")
        self.routes.resume(sender, receiver)
        for run in self.runs.values():
            run.wake.set()

    def _delivered(self, message, decision):
        self._event("DELIVERY", message=message, decision=decision)

    async def send(self, message):
        if self.delivery_hook:
            await self.delivery_hook(message)
        return await self.host.send(message)

    async def _transport(
        self, run, sender, receiver, kind, payload, *, boundary=False, group_token=None
    ):
        path = self.routes.path(sender, receiver, boundary=boundary)
        if sender == receiver:
            path = ((sender, receiver, run.compiled.plan.world_id),)
        for source, destination, world in path:
            self._activate(destination)
            message = SidMessage(
                uuid4().hex,
                run.spec.epoch_id,
                run.compiled.fingerprint,
                source,
                destination,
                world,
                run.compiled.plan.task_id,
                kind,
                payload,
                schema_revision=2
                if any(type(v) not in (int, float, bool) for v in payload.values)
                else 1,
            )
            if group_token is not None:
                if (source, destination, world) not in self._group_sessions.get(group_token, ()):
                    raise PermissionError("unregistered group boundary hop")
                self._group_packets[message.message_id] = (group_token, canonical(message))
            try:
                decision = await self.send(message)
            finally:
                self._group_packets.pop(message.message_id, None)
            if decision not in {"accepted", "duplicate"}:
                if "SUSPENDED_RELATION" in decision or "BLOCKED_ROUTE" in decision:
                    raise BlockedRoute(decision)
                raise ValueError(decision)

    def _accept(self, receiver, message):
        run = self.runs.get(message.epoch_id)
        if (
            run is None
            or receiver != message.receiver_id
            or message.task_id != run.compiled.plan.task_id
            or message.plan_digest != run.compiled.fingerprint
        ):
            raise ValueError("CONTEXT")
        encoded = canonical(message)
        if message.message_id in self._seen:
            if self._seen[message.message_id] != encoded:
                raise ValueError("message identity collision")
            return "duplicate"
        if (
            run.state not in {DemandState.RUNNING, DemandState.WAITING}
            and message.kind != "LOCAL_RESULT"
        ):
            raise ValueError("inactive epoch")
        if monotonic() >= run.spec.deadline and message.kind != "LOCAL_RESULT":
            raise ValueError("DEADLINE")
        if message.sender_id != receiver:
            self.routes.admit(message.sender_id, receiver, message.world_id)
        elif message.world_id != run.compiled.plan.world_id:
            raise ValueError("CONTEXT: self delivery world")
        payload = message.payload
        operation = run.compiled.operations.get(payload.operation_id)
        binding = next((b for b in run.bindings if b.operation_id == payload.operation_id), None)
        if message.kind == "LOCAL_RESULT":
            if binding is None or receiver != binding.executor_id or message.sender_id != receiver:
                raise PermissionError("PERMISSION: result executor")
            self.store.publish_batch(
                run.spec.epoch_id,
                payload.operation_id,
                payload.attempt_id,
                payload.refs,
                payload.values,
                producer_id=receiver,
                authorizer_id=binding.authority_id,
                message_id=message.message_id,
            )
            if run.first_valid_seconds is None and any(
                k in run.spec.outputs for k in operation.outputs
            ):
                run.first_valid_seconds = perf_counter() - run.started
        elif message.kind == "CANCEL":
            if message.sender_id != run.spec.owner_id:
                raise PermissionError("PERMISSION: cancel")
            self._stop(run, DemandState.CANCELLED, "CANCELLED")
        elif message.kind == "UNSUBSCRIBE":
            self.routes.suspend(message.sender_id, receiver)
        elif message.kind in {"TASK_ASSIGN", "WORK_REQUEST", "CONTRIBUTION"}:
            if binding is None or operation is None:
                raise ValueError("unknown operation")
            if message.kind == "CONTRIBUTION":
                selected = set(self.store.satisfied(run.spec.epoch_id).values())
                required_inputs = set(operation.inputs)
                if not payload.refs or any(
                    ref not in selected or ref.key not in required_inputs for ref in payload.refs
                ):
                    raise ValueError("unselected contribution")
                for ref in payload.refs:
                    record = self.store.get(ref)
                    hops = self.routes.path(record.producer_id, binding.executor_id)
                    if record.producer_id == binding.executor_id:
                        hops = ((record.producer_id, binding.executor_id, binding.world_id),)
                    if record.origin is not None:
                        origin = self.store.get(record.origin)
                        hops = (
                            *hops,
                            *self.routes.path(
                                origin.producer_id, record.producer_id, boundary=True
                            ),
                        )
                    if (message.sender_id, receiver, message.world_id) not in hops:
                        raise PermissionError("PERMISSION: contribution route")
            elif message.sender_id != run.spec.owner_id:
                raise PermissionError("PERMISSION: assignment")
            elif receiver != binding.executor_id:
                raise PermissionError("PERMISSION: assignment receiver")
        elif message.kind in {"REGIONAL_RESULT", "WORLD_RESULT"}:
            if (
                binding is None
                or message.sender_id != binding.executor_id
                or receiver != run.spec.owner_id
            ):
                raise PermissionError("PERMISSION: result reporter")
            if not payload.refs or any(
                self.store.get(ref).epoch_id not in {run.spec.epoch_id, "source"}
                or ref.key not in operation.outputs
                for ref in payload.refs
            ):
                raise ValueError("invalid result report")
        elif message.kind in {"PROGRESS", "RESOURCE_REQUEST", "ERROR"}:
            packet = self._group_packets.get(message.message_id)
            if message.kind == "PROGRESS" and payload.reason.startswith("GROUP_STEP:"):
                if (
                    packet is None
                    or packet[1] != encoded
                    or packet[0] not in self._group_sessions
                    or not self.store.attempt_active(
                        run.spec.epoch_id, payload.operation_id, payload.attempt_id
                    )
                ):
                    raise PermissionError("unregistered or obsolete group step")
            elif message.sender_id not in {
                run.spec.owner_id,
                *(b.executor_id for b in run.bindings),
            }:
                raise PermissionError("PERMISSION: control")
        self._seen[message.message_id] = encoded
        return "accepted"

    async def _operation(self, run, operation, binding):
        lease = None
        try:
            run.reasons.pop(operation.operation_id, None)
            from .coordinator import CoordinatedJacobi

            operator = run.compiled.operators.get(
                operation.operator_id, operation.operator_revision
            )
            coordinated = isinstance(getattr(operator.execute, "__self__", None), CoordinatedJacobi)
            if self.dispatcher is not None and not coordinated:
                run.states[operation.operation_id] = "WAITING_CAPACITY"
                lease = await self.dispatcher.dispatch(
                    self._work_key(run, operation.operation_id),
                    operation.estimated_cost,
                    run.spec.deadline,
                    lambda: self._admit(run, operation),
                )
            if self.dispatcher is not None:
                self._admit(run, operation)
            run.states[operation.operation_id] = "RUNNING"
            await self._perform_operation(run, operation, binding)
        finally:
            if lease is not None:
                lease.release()

    async def _perform_operation(self, run, operation, binding):
        eid = run.spec.epoch_id
        previous_receivers = tuple(self.host.actors)
        try:
            self.routes.prepare(
                run.compiled, run.bindings, self._activate, operations={operation.operation_id}
            )
        except Exception:
            self.host.rollback_activation(previous_receivers)
            raise
        satisfied = self.store.satisfied(eid)
        if all(key in satisfied for key in operation.outputs):
            records = tuple(self.store.get(satisfied[key]) for key in operation.outputs)
            await self._transport(
                run,
                binding.executor_id,
                run.spec.owner_id,
                "REGIONAL_RESULT",
                SidPayload(
                    operation.operation_id,
                    records[0].attempt_id,
                    tuple(record.ref for record in records),
                ),
            )
            return
        inputs = tuple(self.store.satisfied(eid)[k] for k in operation.inputs)
        attempt = self.store.begin_attempt(eid, operation.operation_id)
        self._event(
            "ATTEMPT",
            epoch_id=eid,
            operation_id=operation.operation_id,
            attempt_id=attempt,
            reads=inputs,
        )
        transfers = {}
        for ref in inputs:
            record = self.store.get(ref)
            if record.origin is not None:
                origin = self.store.get(record.origin)
                transfers.setdefault((origin.producer_id, record.producer_id, True), []).append(ref)
            transfers.setdefault((record.producer_id, binding.executor_id, False), []).append(ref)
        for (sender, receiver, boundary), refs in transfers.items():
            await self._transport(
                run,
                sender,
                receiver,
                "CONTRIBUTION",
                SidPayload(operation.operation_id, attempt, tuple(refs)),
                boundary=boundary,
            )
        await self._transport(
            run,
            run.spec.owner_id,
            binding.executor_id,
            "TASK_ASSIGN",
            SidPayload(operation.operation_id, attempt, inputs),
        )
        if run.executions >= run.spec.max_operations:
            raise ValueError("BUDGET: operation budget exhausted")
        run.executions += 1
        operator = run.compiled.operators.get(operation.operator_id, operation.operator_revision)
        started = perf_counter()
        arguments = tuple(self.store.get(r).value for r in inputs)
        from .coordinator import CoordinatedJacobi, execution_context

        if isinstance(getattr(operator.execute, "__self__", None), CoordinatedJacobi):
            token = execution_context.set((self, run, operation, attempt))
            try:
                values = tuple(await operator.execute(arguments, operation.parameters))
            finally:
                execution_context.reset(token)
        else:
            values = (
                tuple(operator.execute(arguments, operation.parameters))
                if self.executor is None
                else await self.executor.execute(operator, arguments, operation.parameters)
            )
        elapsed = perf_counter() - started
        self.compute_seconds += elapsed
        if self._crc:
            self._crc[1].observe_cost((run.compiled.fingerprint, operation.operation_id), elapsed)
            self._event(
                "COST_OBSERVATION",
                work=self._work_key(run, operation.operation_id),
                seconds=elapsed,
                estimator="arithmetic-mean-seconds-v1",
            )
        self._admit_after_compute(run)
        await self._transport(
            run,
            binding.executor_id,
            binding.executor_id,
            "LOCAL_RESULT",
            SidPayload(operation.operation_id, attempt, inputs, values),
        )
        refs = tuple(self.store.satisfied(eid)[key] for key in operation.outputs)
        await self._transport(
            run,
            binding.executor_id,
            run.spec.owner_id,
            "REGIONAL_RESULT",
            SidPayload(operation.operation_id, attempt, refs),
        )

    async def _run(self, run):
        eid = run.spec.epoch_id
        pending = set(run.compiled.operations)
        running = {}
        blocked = {}
        planning_started = perf_counter()
        planner = run.planner
        required = run.required
        self.planning_seconds += perf_counter() - planning_started
        wake_task = None
        try:
            while run.state in {DemandState.RUNNING, DemandState.WAITING}:
                if run.wake.is_set():
                    blocked.clear()
                run.wake.clear()
                satisfied = self.store.satisfied(eid)
                planning_started = perf_counter()
                for operation in planner.ready(required, satisfied, pending - blocked.keys()):
                    already_published = all(key in satisfied for key in operation.outputs)
                    reused = (
                        None
                        if already_published or not self.reuse_results
                        else self.store.reuse_batch(eid, operation.outputs)
                    )
                    if reused is not None:
                        if run.first_valid_seconds is None and any(
                            k in run.spec.outputs for k in operation.outputs
                        ):
                            run.first_valid_seconds = perf_counter() - run.started
                        run.reuses += 1
                        pending.remove(operation.operation_id)
                        self._event(
                            "CACHE_HIT",
                            epoch_id=eid,
                            operation_id=operation.operation_id,
                            refs=tuple(r.ref for r in reused),
                            reason="recursive_manifest_valid",
                        )
                        continue
                    self._event(
                        "REPORT_RETRY" if already_published else "CACHE_MISS",
                        epoch_id=eid,
                        operation_id=operation.operation_id,
                    )
                    binding = next(
                        b for b in run.bindings if b.operation_id == operation.operation_id
                    )
                    worker = asyncio.create_task(self._operation(run, operation, binding))
                    run.workers.add(worker)
                    running[worker] = operation.operation_id
                    pending.remove(operation.operation_id)
                self.planning_seconds += perf_counter() - planning_started
                if (
                    all(key in satisfied for key in run.spec.outputs)
                    and not running
                    and not blocked
                ):
                    if not all(
                        self.store.valid_for_epoch(eid, self.store.get(satisfied[key]))
                        for key in run.spec.outputs
                    ):
                        raise ValueError("invalid demanded output")
                    run.state, run.reason = DemandState.COMPLETED, "ALL_OUTPUTS_VALID"
                    break
                if not running:
                    # Reused a producer; schedule its newly ready consumers immediately.
                    if planner.ready(required, satisfied, pending - blocked.keys()):
                        continue
                    run.state = DemandState.WAITING
                    run.reason = next(iter(blocked.values()), "MISSING_INPUT")
                    await run.wake.wait()
                    continue
                wake_task = asyncio.create_task(run.wake.wait())
                done, _ = await asyncio.wait(
                    (*running, wake_task), return_when=asyncio.FIRST_COMPLETED
                )
                wake_task.cancel()
                await asyncio.gather(wake_task, return_exceptions=True)
                for worker in done - {wake_task}:
                    opid = running.pop(worker)
                    run.workers.discard(worker)
                    try:
                        worker.result()
                    except BlockedRoute as error:
                        run.states[opid] = "BLOCKED_ROUTE"
                        run.reasons[opid] = str(error)
                        pending.add(opid)
                        blocked[opid] = str(error)
                        run.state, run.reason = DemandState.WAITING, str(error)
                        self._event("WAITING", epoch_id=eid, reason=run.reason)
                    except asyncio.CancelledError:
                        if run.state not in {DemandState.CANCELLED, DemandState.FAILED}:
                            raise
        except Exception as error:
            self._stop(run, DemandState.FAILED, f"{type(error).__name__}: {error}")
        finally:
            if wake_task is not None:
                wake_task.cancel()
            for worker in run.workers:
                worker.cancel()
            await asyncio.gather(*run.workers, return_exceptions=True)
            run.workers.clear()
            for binding in run.bindings:
                if binding.parents:
                    matching_intent = any(
                        key[:3]
                        == (
                            binding.world_id,
                            tuple(sorted(binding.parents)),
                            "sid:" + binding.operation_id,
                        )
                        for key in self.routes.growth._intents
                    )
                    if matching_intent:
                        await self.routes.growth.release(
                            binding.world_id,
                            binding.parents,
                            purpose="sid:" + binding.operation_id,
                            authorizer_id=binding.authority_id,
                        )
            run.timer.cancel()
            self.store.finish(eid)
            if self._crc:
                mapper, estimator, field, policy = self._crc
                snap = self.snapshot(eid)
                try:
                    if self.selection_policy in {"crc", "graph"}:
                        mapping = mapper.compile(run.compiled, self.registry.state, snapshot=snap)
                    else:
                        from trinity.crc.mapping import RegionMapping

                        mapping = RegionMapping((), (), "logical-work")
                    # Terminal epochs carry no outstanding relevance.
                    from trinity.crc.model import SignalBatch

                    field.update(SignalBatch(eid, len(self.events) + 1, ()), mapping)
                except ValueError:
                    pass  # Missing future geometry never changes a valid SID result.
            records = tuple(
                self.store.get(self.store.satisfied(eid)[key])
                for key in run.spec.outputs
                if key in self.store.satisfied(eid)
            )
            result = SidResult(eid, run.state, records, run.reason, run.executions, run.reuses)
            if not self._event("EPOCH_TERMINAL", result=result):
                run.state, run.reason = DemandState.FAILED, "BUDGET: event history exhausted"
                result = SidResult(eid, run.state, records, run.reason, run.executions, run.reuses)
            run.future.set_result(result)

    async def close(self):
        if self.closed:
            return
        for run in self.runs.values():
            self._stop(run, DemandState.CANCELLED, "ENGINE_SHUTDOWN")
        await asyncio.gather(*(r.runner for r in self.runs.values()), return_exceptions=True)
        await self.host.close()
        if self.executor is not None and self._owned_executor:
            self.executor.close()
        self.closed = True

    def _admit_after_compute(self, run):
        if (
            run.state not in {DemandState.RUNNING, DemandState.WAITING}
            or monotonic() >= run.spec.deadline
        ):
            raise ValueError("inactive epoch or deadline after compute")

    def open_group_session(self, run, operation, attempt, ports):
        hops = set()
        for port in ports:
            world = self.registry.state.world(port.world_id)
            module = self.registry.state.module(port.executor_id)
            if (
                world.envelope_id != port.authority_id
                or module.world_id != world.id
                or port.coordinator_id != run.spec.owner_id
            ):
                raise PermissionError("step port needs explicit immediate envelope authority")
            hops.update(self.routes.path(port.coordinator_id, port.executor_id, boundary=True))
            hops.update(self.routes.path(port.executor_id, port.coordinator_id, boundary=True))
        self._group_sessions[(run.spec.epoch_id, operation.operation_id, attempt)] = frozenset(hops)

    def close_group_session(self, run, operation, attempt):
        self._group_sessions.pop((run.spec.epoch_id, operation.operation_id, attempt), None)

    async def group_transfer(self, run, operation, attempt, port, values, iteration, *, outward):
        self._admit_after_compute(run)
        source, destination = (
            (port.coordinator_id, port.executor_id)
            if outward
            else (port.executor_id, port.coordinator_id)
        )
        await self._transport(
            run,
            source,
            destination,
            "PROGRESS",
            SidPayload(
                operation.operation_id,
                attempt,
                values=tuple(values),
                reason=f"GROUP_STEP:{port.port_id}:{iteration}",
            ),
            boundary=True,
            group_token=(run.spec.epoch_id, operation.operation_id, attempt),
        )
