"""Local v0.2 engine: certified DAGs, actual mailbox effects and transactional growth.

All mutable state belongs to one asyncio event loop. A handler never awaits:
deduplication, state effects and a growth commit are indivisible within the process.
This is not a durable/exactly-once distributed transport.
"""

import asyncio
import hashlib
from dataclasses import asdict, dataclass, field
from math import dist
from time import monotonic, perf_counter

from .growth import GrowthBudget, GrowthManager
from .structure import StructuralRegistry, verify_structure
from .task_spec import (
    PAYLOADS,
    ArithmeticOperators,
    ArithmeticVerifier,
    Assignment,
    Cancel,
    Certificate,
    CertifiedResult,
    Contribution,
    Dependency,
    Error,
    ExecutionBudget,
    MessageV2,
    Operation,
    Progress,
    ResourceRequest,
    TaskResult,
    TaskSpec,
    WorkRequest,
)


@dataclass(frozen=True, slots=True)
class OperationalRelation:
    sender_id: str
    coordinator_id: str
    world_id: str
    mode: str = "point"
    active: bool = True
    operators: tuple[str, ...] = ()


@dataclass(slots=True)
class _OperationState:
    operation: Operation
    world_id: str
    values: tuple = ()
    dependencies: tuple = ()
    participants: tuple = ()
    coordinator: str | None = None
    route: str = ""
    reporter: str | None = None
    status: str = "WAITING"
    assigned: set = field(default_factory=set)
    contributions: dict = field(default_factory=dict)
    withdrawn: set = field(default_factory=set)
    delivered: set = field(default_factory=set)
    boundary_receipts: set = field(default_factory=set)
    certificate: Certificate | None = None
    ready: asyncio.Future | None = None
    opened: bool = False


@dataclass(slots=True)
class _Run:
    spec: TaskSpec
    operations: dict
    future: asyncio.Future
    started: asyncio.Event
    deadline: float
    status: str = "CREATED"
    reason: str = ""
    runner: asyncio.Task | None = None
    timer: asyncio.Task | None = None
    abort_status: str | None = None
    peak_pending: int = 0


class TrinityEngine:
    """Submit input-only TaskSpec contracts; await/wait cancellation is shielded.

    Optional delivery_hook runs BEFORE queue admission, for deterministic transport
    experiments. activation_validator is a synchronous pre-publication check.
    Neither is part of a task's arithmetic operator or validation oracle.
    """

    policy = "local-dag-envelope-mediation-v0.2"

    def __init__(
        self,
        registry: StructuralRegistry,
        *,
        budget=None,
        operators=None,
        verifier=None,
        capabilities=None,
        delivery_hook=None,
        activation_validator=None,
    ):
        budget = ExecutionBudget() if budget is None else budget
        if not verify_structure(registry.state).passed:
            raise ValueError("invalid initial structure")
        if len(registry.state.modules) > budget.max_modules or any(
            m.tier > budget.max_tier for m in registry.state.modules
        ):
            raise ValueError("initial structure exceeds budget")
        worlds = [w for w in registry.state.worlds if w.envelope_id == registry.state.root_id]
        if len(worlds) != 1:
            raise ValueError("one root interior world required")
        self.registry = registry
        self.budget = budget
        self.growth = GrowthManager(registry, GrowthBudget(budget.max_modules, budget.max_tier))
        self.operators = ArithmeticOperators() if operators is None else operators
        self.verifier = ArithmeticVerifier() if verifier is None else verifier
        self.capabilities = dict(capabilities or {})
        self.delivery_hook = delivery_hook
        self.activation_validator = activation_validator
        self.main_world = worlds[0].id
        self.runs = {}
        self.relations = {}
        self.events = []
        self.version = 0
        self.births = 0
        self.reuses = 0
        self.geometry_seconds = 0.0
        self.peak_pending = 0
        self.peak_modules = len(registry.state.modules)
        self._pending = 0
        self._clock = 0
        self._queues = {}
        self._actors = {}
        self._all_actors = set()
        self._seen = {}
        self._leases = {}
        self._closed = False

    @property
    def structure(self):
        return self.registry.state

    @property
    def live_actors(self):
        return sum(not t.done() for t in self._all_actors)

    @property
    def reservations(self):
        return sum(len(v) for v in self._leases.values())

    async def __aenter__(self):
        self._activate(self.structure.root_id)
        return self

    async def __aexit__(self, *_):
        await self.close()

    def _module(self, module_id):
        try:
            return self.structure.module(module_id)
        except StopIteration as error:
            raise ValueError("unknown module") from error

    def _world(self, world_id):
        try:
            return self.structure.world(world_id)
        except StopIteration as error:
            raise ValueError("unknown world") from error

    def _event(self, kind, **fields):
        self._clock += 1
        self.events.append({"sequence": self._clock, "kind": kind, **fields})

    def _activate(self, module_id):
        self._module(module_id)
        if module_id in self._actors:
            if self._actors[module_id].done():
                raise RuntimeError("actor unavailable")
            return
        if self.activation_validator:
            self.activation_validator(module_id)
        queue = asyncio.Queue(maxsize=self.budget.max_pending)
        actor = asyncio.create_task(self._actor(module_id, queue), name=f"trinity-v2:{module_id}")
        self._queues[module_id] = queue
        self._actors[module_id] = actor
        self._all_actors.add(actor)
        actor.add_done_callback(lambda t: self._actor_done(module_id, queue, t))

    def _actor_done(self, module_id, queue, actor):
        if not actor.cancelled():
            actor.exception()  # retrieve a real actor crash, avoiding abandoned exceptions
        while not queue.empty():
            message, acknowledgement = queue.get_nowait()
            self._pending -= 1
            queue.task_done()
            if not acknowledgement.done():
                acknowledgement.set_exception(RuntimeError("actor stopped before delivery"))
            run = self.runs.get(message.task_id)
            if run:
                self._abort(run, "failed", "actor stopped before delivery")
        if not self._closed:
            for run in self.runs.values():
                responsible = {self.structure.root_id}
                for node in run.operations.values():
                    current = self._world(node.world_id).envelope_id
                    while current != self.structure.root_id:
                        responsible.add(current)
                        current = self._world(self._module(current).world_id).envelope_id
                if module_id in responsible or any(
                    n.status != "COMPLETED"
                    and (n.coordinator == module_id or module_id in n.participants)
                    for n in run.operations.values()
                ):
                    self._abort(run, "failed", f"actor stopped: {module_id}")

    def submit(self, spec: TaskSpec):
        if self._closed:
            raise RuntimeError("engine closed")
        if spec.id in self.runs:
            raise ValueError("task id already used; retry with a new id")
        if spec.retry_of is not None:
            previous = self.runs.get(spec.retry_of)
            if (
                previous is None
                or not previous.future.done()
                or previous.status not in {"failed", "cancelled"}
                or spec.revision <= previous.spec.revision
            ):
                raise ValueError("retry requires a failed/cancelled predecessor and newer revision")
        if len(self.structure.modules) > spec.budget.max_modules or any(
            m.tier > spec.budget.max_tier for m in self.structure.modules
        ):
            raise ValueError("task structure budget exhausted")
        nodes = {}
        for operation in spec.operations:
            world = self._world(operation.world_id or self.main_world)
            nodes[operation.id] = _OperationState(operation, world.id)
        output = nodes[spec.output_id].operation.operator
        if (output == "lt@1") != (spec.output_type == "boolean"):
            raise ValueError("output type disagrees with operator")
        for op in spec.operations:
            for item in op.inputs:
                if (
                    isinstance(item, Dependency)
                    and nodes[item.operation_id].operation.operator == "lt@1"
                ):
                    raise ValueError("boolean output cannot be used as an integer operand")
        loop = asyncio.get_running_loop()
        run = _Run(spec, nodes, loop.create_future(), asyncio.Event(), monotonic() + spec.timeout)
        self.runs[spec.id] = run
        self._activate(self.structure.root_id)
        run.runner = asyncio.create_task(self._execute(run), name=f"trinity-v2-task:{spec.id}")
        run.timer = asyncio.create_task(self._deadline(run), name=f"trinity-v2-deadline:{spec.id}")
        return spec.id

    def message(self, task_id, sender_id, receiver_id, world_id, kind, payload, *, message_id=None):
        self._clock += 1
        spec = self.runs[task_id].spec
        return MessageV2(
            message_id or f"v2:{self._clock}",
            task_id,
            world_id,
            sender_id,
            receiver_id,
            kind,
            payload,
            self._clock,
            self._correlation(spec),
            spec.revision,
        )

    def _correlation(self, spec):
        while spec.retry_of is not None:
            spec = self.runs[spec.retry_of].spec
        return spec.id

    async def send(self, message: MessageV2):
        if self._closed:
            raise RuntimeError("engine closed")
        if self.delivery_hook:
            await self.delivery_hook(message)
        run = self.runs.get(message.task_id)
        limit = self.budget.max_pending
        if run:
            limit = min(limit, run.spec.budget.max_pending)
        if self._pending >= limit:
            raise ValueError("pending message budget exhausted")
        actor = self._actors.get(message.receiver_id)
        if actor is None or actor.done():
            raise ValueError("receiver has no live mailbox")
        acknowledgement = asyncio.get_running_loop().create_future()
        self._queues[message.receiver_id].put_nowait((message, acknowledgement))
        self._pending += 1
        self.peak_pending = max(self.peak_pending, self._pending)
        if run:
            run.peak_pending = max(run.peak_pending, self._pending)
        # Cancelling a sender does not retract an admitted message.
        try:
            return await asyncio.shield(acknowledgement)
        except asyncio.CancelledError:
            acknowledgement.add_done_callback(
                lambda f: f.exception() if not f.cancelled() else None
            )
            raise

    async def _emit(self, run, sender, receiver, world, kind, payload):
        self._activate(receiver)
        answer = await self.send(self.message(run.spec.id, sender, receiver, world, kind, payload))
        if kind == "CONTRIBUTION" and answer in {"suspended", "condition_unsatisfied"}:
            # Do not cancel unrelated participants when a link does not participate.
            # The unchanged contract waits for reactivation or its active deadline.
            return
        if answer not in {"accepted", "duplicate"}:
            raise ValueError(f"{kind}: {answer}")

    async def _actor(self, module_id, queue):
        while True:
            message, acknowledgement = await queue.get()
            try:
                try:
                    decision = self._accept(module_id, message)
                except Exception as error:
                    decision = f"rejected: {type(error).__name__}: {error}"
                self._event("DELIVERY", message=asdict(message), decision=decision)
                if not acknowledgement.done():
                    acknowledgement.set_result(decision)
            finally:
                self._pending -= 1
                queue.task_done()

    def _accept(self, receiver, message):
        if not isinstance(message.message_id, str) or not message.message_id.strip():
            return "invalid_message_id"
        old = self._seen.get(message.message_id)
        if old is not None:
            return "duplicate" if old == message else "message_id_collision"
        run = self.runs.get(message.task_id)
        if run is None:
            return "unknown_task"
        if message.revision != run.spec.revision:
            return "stale_revision"
        if message.correlation_id != self._correlation(run.spec) or message.receiver_id != receiver:
            return "wrong_context"
        if message.kind not in PAYLOADS or type(message.payload) is not PAYLOADS[message.kind]:
            return "invalid_payload"
        if type(message.created_at) is not int or message.created_at < 0:
            return "invalid_clock"
        if message.world_id not in {w.id for w in self.structure.worlds}:
            return "wrong_context"
        if run.status in {"completed", "failed", "cancelled"} and message.kind not in {
            "ERROR",
            "CANCEL",
        }:
            return "terminal"
        if monotonic() >= run.deadline and message.kind not in {"ERROR", "CANCEL"}:
            self._abort(run, "failed", "deadline exceeded")
            return "expired"
        node = run.operations.get(getattr(message.payload, "operation_id", ""))
        if not self._permitted(run, node, message):
            return "unauthorized"
        if (
            node is not None
            and node.status == "COMPLETED"
            and message.kind
            in {
                "TASK_ASSIGN",
                "WORK_REQUEST",
                "RESOURCE_REQUEST",
                "CONTRIBUTION",
                "UNSUBSCRIBE",
            }
        ):
            return "operation_terminal"
        decision = self._apply(run, node, message)
        if decision == "accepted":
            self._seen[message.message_id] = message
        return decision

    def _permitted(self, run, node, message):
        p, kind = message.payload, message.kind
        world = self._world(message.world_id)
        sender, receiver = message.sender_id, message.receiver_id
        if kind in {"ERROR", "CANCEL"}:
            if p.fatal:
                return sender == receiver == self.structure.root_id and world.id == self.main_world
            if kind == "CANCEL":
                return sender == world.envelope_id and receiver in world.members
            return sender in world.members and receiver == world.envelope_id
        if node is None:
            return False
        if kind == "TASK_ASSIGN":
            if sender != world.envelope_id or receiver not in world.members:
                return False
            if p.slot == -1:
                cursor = self._world(node.world_id).envelope_id
                while cursor != self.structure.root_id:
                    if cursor == receiver:
                        return True
                    cursor = self._world(self._module(cursor).world_id).envelope_id
                return False
            return (
                world.id == node.world_id
                and type(p.slot) is int
                and 0 <= p.slot < len(node.values)
                and receiver == node.participants[p.slot]
                and type(p.value) is int
                and p.value == node.values[p.slot]
            )
        if kind in {"LOCAL_RESULT", "WORLD_RESULT"}:
            return (
                sender in world.members
                and receiver == world.envelope_id
                and (sender == node.reporter or sender in node.boundary_receipts)
                and node.reporter in node.delivered
            )
        if world.id != node.world_id:
            return False
        if kind == "RESOURCE_REQUEST":
            return sender == node.reporter and receiver == world.envelope_id
        if kind == "WORK_REQUEST":
            return sender == node.reporter and receiver == node.coordinator
        if kind in {"CONTRIBUTION", "UNSUBSCRIBE"}:
            return sender in node.participants and receiver == node.coordinator
        if kind == "REGIONAL_RESULT":
            return sender == node.coordinator and receiver in node.participants
        if kind == "PROGRESS":
            return sender in node.participants and receiver == world.envelope_id
        return False

    def _apply(self, run, node, message):
        p, kind = message.payload, message.kind
        if kind == "TASK_ASSIGN":
            if p.slot >= 0:
                node.assigned.add(p.slot)
            node.status = "ASSIGNED"
        elif kind == "RESOURCE_REQUEST":
            if node.assigned != set(range(len(node.values))):
                return "inputs_not_assigned"
            if node.coordinator is None:
                self._resource(run, node)
        elif kind == "WORK_REQUEST":
            node.opened = True
            node.status = "RUNNING"
            for sender in set(node.participants):
                key = (sender, node.coordinator, node.world_id)
                self.relations.setdefault(key, OperationalRelation(*key))
        elif kind == "CONTRIBUTION":
            if not node.opened or type(p.slot) is not int or p.slot not in node.assigned:
                return "unassigned_contribution"
            if message.sender_id != node.participants[p.slot]:
                return "wrong_slot_owner"
            relation = self.relations[(message.sender_id, node.coordinator, node.world_id)]
            if message.sender_id in node.withdrawn or not relation.active:
                return "suspended"
            if relation.mode == "conditional" and node.operation.operator not in relation.operators:
                return "condition_unsatisfied"
            if type(p.value) is not int or p.value != node.values[p.slot]:
                return "invalid_contribution"
            if p.slot in node.contributions:
                return "already_contributed"
            if node.certificate is not None:
                return "operation_terminal"
            # The operator and certificate are computed before committing the last operand.
            proposed = {**node.contributions, p.slot: p.value}
            certificate = None
            if len(proposed) == len(node.values):
                values = tuple(proposed[i] for i in range(len(node.values)))
                value = self.operators.evaluate(node.operation.operator, values)
                certificate = Certificate(
                    node.operation.id,
                    node.operation.operator,
                    values,
                    node.dependencies,
                    value,
                    run.spec.revision,
                    run.spec.id,
                )
                if not self.verifier.verify(
                    certificate,
                    node.operation,
                    node.values,
                    node.dependencies,
                    run.spec.revision,
                    run.spec.id,
                ):
                    raise ValueError("operator certificate rejected")
            node.contributions = proposed
            node.status = "VALIDATING" if certificate else "WAITING"
            if certificate:
                node.certificate = certificate
                node.ready.set_result(certificate)
        elif kind == "UNSUBSCRIBE":
            if node.certificate is not None:
                return "operation_terminal"
            node.withdrawn.add(message.sender_id)
            node.contributions = {
                i: v
                for i, v in node.contributions.items()
                if node.participants[i] != message.sender_id
            }
        elif kind in {"REGIONAL_RESULT", "LOCAL_RESULT", "WORLD_RESULT"}:
            if (
                p.certificate != node.certificate
                or p.route != node.route
                or not self.verifier.verify(
                    p.certificate,
                    node.operation,
                    node.values,
                    node.dependencies,
                    run.spec.revision,
                    run.spec.id,
                )
            ):
                return "invalid_certificate"
            if kind == "REGIONAL_RESULT":
                if message.receiver_id in node.withdrawn:
                    return "suspended"
                node.delivered.add(message.receiver_id)
            else:
                node.boundary_receipts.add(message.receiver_id)
        elif kind == "PROGRESS":
            self._event(
                "PROGRESS_STATE", task_id=run.spec.id, operation_id=node.operation.id, state=p.state
            )
        elif kind == "ERROR":
            self._event("ERROR_STATE", task_id=run.spec.id, reason=p.reason)
            if p.fatal:
                self._abort(run, "failed", p.reason)
        elif kind == "CANCEL":
            self._event("CANCEL_STATE", task_id=run.spec.id, reason=p.reason)
            if p.fatal:
                self._abort(run, "cancelled", p.reason)
            elif node is not None and node.status != "COMPLETED":
                node.status = "CANCELLED"
        return "accepted"

    def _resource(self, run, node):
        """One non-awaiting growth + activation transaction, including rollback."""
        start = perf_counter()
        state = self.structure
        old_intents, old_in_use = self.growth._intents.copy(), self.growth._in_use.copy()
        old_actors = set(self._actors)
        old_version, old_births, old_reuses = self.version, self.births, self.reuses
        parents = tuple(sorted(set(node.participants)))
        owner = self._world(node.world_id).envelope_id
        try:
            possible = [
                b.child_id
                for b in state.births
                if set(parents) <= set(b.parents)
                and self._module(b.child_id).world_id == node.world_id
            ]
            if possible:
                # An actor serializes its messages, but has isolated state per contract.
                # Prefer idle capacity; a live coordinator may also admit another task.
                coordinator = min(possible, key=lambda m: (len(self._leases.get(m, ())), m))
                route = "regional_reuse"
                self._activate(coordinator)
                self.reuses += 1
            elif len(parents) == 1:
                coordinator, route = owner, "envelope_local"
                self._activate(coordinator)
            else:
                spheres = [self._module(p).sphere for p in parents]
                impossible = any(
                    dist(a.center, b.center) >= a.radius + b.radius
                    for i, a in enumerate(spheres)
                    for b in spheres[i + 1 :]
                )
                if impossible:
                    coordinator, route = owner, "envelope_mediation"
                    self._activate(coordinator)
                else:
                    if len(parents) != 2 or spheres[0].radius != spheres[1].radius:
                        raise ValueError("explicit multi-parent/unequal-radius candidate required")
                    if self._module(parents[0]).tier > run.spec.budget.max_tier:
                        raise ValueError("growth depth budget exhausted")
                    intention = (node.world_id, parents, node.operation.operator)
                    suffix = hashlib.sha256(repr(intention).encode()).hexdigest()[:20]
                    child = self.growth.request_nowait(
                        node.world_id,
                        parents,
                        purpose=node.operation.operator,
                        child_id=f"regional-v2:{suffix}",
                        authorizer_id=owner,
                    )
                    if len(self.structure.modules) > min(
                        run.spec.budget.max_modules, self.budget.max_modules
                    ):
                        raise ValueError("growth module budget exhausted")
                    self._activate(child.id)
                    coordinator = child.id
                    born = len(self.structure.modules) > len(state.modules)
                    route = "regional_birth" if born else "regional_reuse"
                    self.births += born
                    self.reuses += not born
                    self.version += born
            self._leases.setdefault(coordinator, set()).add((run.spec.id, node.operation.id))
            node.coordinator, node.route = coordinator, route
            self.peak_modules = max(self.peak_modules, len(self.structure.modules))
            self._event(
                "RESOURCE_COMMIT",
                task_id=run.spec.id,
                operation_id=node.operation.id,
                coordinator=coordinator,
                route=route,
                structure_version=self.version,
            )
        except Exception:
            self.registry._state = state
            self.growth._intents, self.growth._in_use = old_intents, old_in_use
            self.version, self.births, self.reuses = old_version, old_births, old_reuses
            for module in set(self._actors) - old_actors:
                self._actors.pop(module).cancel()
                self._queues.pop(module)
            raise
        finally:
            self.geometry_seconds += perf_counter() - start

    def configure_relation(
        self,
        sender,
        coordinator,
        world_id,
        *,
        authorizer_id,
        mode="persistent",
        active=True,
        operators=(),
    ):
        world = self._world(world_id)
        if authorizer_id != world.envelope_id:
            raise PermissionError("only immediate envelope configures relationships")
        if sender not in world.members or (
            coordinator not in world.members and coordinator != world.envelope_id
        ):
            raise ValueError("relationship outside its world")
        if mode not in {"point", "persistent", "conditional", "suspended"}:
            raise ValueError("unknown relationship mode")
        if not isinstance(operators, tuple) or any(
            op not in {"sum@1", "product@1", "lt@1"} for op in operators
        ):
            raise ValueError("invalid relationship condition")
        key = sender, coordinator, world_id
        relation = OperationalRelation(*key, mode, bool(active) and mode != "suspended", operators)
        self.relations[key] = relation
        return relation

    def _abort(self, run, status, reason):
        if run.future.done() or run.abort_status is not None:
            return
        run.abort_status, run.reason = status, reason
        if run.started.is_set() and run.runner and not run.runner.done():
            run.runner.cancel()

    async def cancel(self, task_id, *, authorizer_id, reason="authorized cancellation"):
        if authorizer_id != self.structure.root_id:
            raise PermissionError("only task owner can cancel the whole contract")
        run = self.runs[task_id]
        await run.started.wait()
        if not run.future.done():
            try:
                await self._emit(
                    run, authorizer_id, authorizer_id, self.main_world, "CANCEL", Cancel(reason)
                )
            except (ValueError, RuntimeError):
                self._abort(run, "cancelled", reason + "; cancellation delivery failed")
        return await self.wait(task_id)

    async def wait(self, task_id):
        return await asyncio.shield(self.runs[task_id].future)

    def progress(self, task_id):
        run = self.runs[task_id]
        return {
            "status": run.status,
            "reason": run.reason,
            "operations": {i: n.status for i, n in run.operations.items()},
            "structure_version": self.version,
            "reservations": sum(
                (task_id, i) in v for v in self._leases.values() for i in run.operations
            ),
        }

    async def _deadline(self, run):
        try:
            await asyncio.sleep(max(0, run.deadline - monotonic()))
            if not run.future.done():
                root = self.structure.root_id
                await self._emit(
                    run, root, root, self.main_world, "ERROR", Error("deadline exceeded")
                )
        except asyncio.CancelledError:
            pass
        except Exception as error:
            self._event("DEADLINE_DELIVERY_FAILED", task_id=run.spec.id, reason=str(error))
            self._abort(run, "failed", "deadline exceeded; notification could not be delivered")

    def _workers(self, node):
        members = self._world(node.world_id).members
        workers = [
            m
            for m in members
            if self._module(m).generation == 0
            and node.operation.operator in self.capabilities.get(m, ("sum@1", "product@1", "lt@1"))
        ]
        if not workers:
            raise ValueError("no compatible work module")
        return sorted(workers)

    async def _representative(self, run, source, target_world, fallback):
        if source.world_id == target_world:
            return source.reporter
        current = self._world(source.world_id).envelope_id
        while current != self.structure.root_id:
            module = self._module(current)
            if module.world_id == target_world:
                return current
            parent = self._world(module.world_id).envelope_id
            await self._emit(
                run,
                current,
                parent,
                module.world_id,
                "WORLD_RESULT",
                CertifiedResult(source.operation.id, source.certificate, source.route),
            )
            current = parent
        # Downward delegation grants only this task's certified operand, not private state.
        return fallback

    async def _assign(self, run, node, slot, receiver, value):
        world = self._world(node.world_id)
        path = []
        current = world.envelope_id
        while current != self.structure.root_id:
            host = self._world(self._module(current).world_id)
            path.append((host.envelope_id, current, host.id))
            current = host.envelope_id
        for sender, target, scope in reversed(path):
            await self._emit(
                run, sender, target, scope, "TASK_ASSIGN", Assignment(node.operation.id, -1, 0)
            )
        await self._emit(
            run,
            world.envelope_id,
            receiver,
            world.id,
            "TASK_ASSIGN",
            Assignment(node.operation.id, slot, value),
        )

    async def _operation(self, run, node):
        try:
            values, dependencies, participants = [], [], []
            workers = self._workers(node)
            offset = sorted(run.operations).index(node.operation.id) * len(node.operation.inputs)
            for slot, item in enumerate(node.operation.inputs):
                worker = workers[(offset + slot) % len(workers)]
                if isinstance(item, Dependency):
                    source = run.operations[item.operation_id]
                    values.append(source.certificate.value)
                    dependencies.append(source.certificate.digest)
                    worker = await self._representative(run, source, node.world_id, worker)
                else:
                    values.append(item)
                participants.append(worker)
            if any(type(v) is not int for v in values):
                raise ValueError("noninteger dependency")
            node.values, node.dependencies = tuple(values), tuple(dependencies)
            node.participants = tuple(participants)
            node.reporter = participants[0]
            node.ready = asyncio.get_running_loop().create_future()
            for slot, worker in enumerate(participants):
                await self._assign(run, node, slot, worker, values[slot])
            owner = self._world(node.world_id).envelope_id
            await self._emit(
                run,
                node.reporter,
                owner,
                node.world_id,
                "RESOURCE_REQUEST",
                ResourceRequest(node.operation.id),
            )
            await self._emit(
                run,
                node.reporter,
                node.coordinator,
                node.world_id,
                "WORK_REQUEST",
                WorkRequest(node.operation.id),
            )
            async with asyncio.TaskGroup() as group:
                for slot, worker in enumerate(participants):
                    group.create_task(
                        self._emit(
                            run,
                            worker,
                            node.coordinator,
                            node.world_id,
                            "CONTRIBUTION",
                            Contribution(node.operation.id, slot, values[slot]),
                        )
                    )
            certificate = await asyncio.shield(node.ready)
            for worker in sorted(set(participants) - node.withdrawn):
                await self._emit(
                    run,
                    node.coordinator,
                    worker,
                    node.world_id,
                    "REGIONAL_RESULT",
                    CertifiedResult(node.operation.id, certificate, node.route),
                )
            await self._emit(
                run,
                node.reporter,
                owner,
                node.world_id,
                "PROGRESS",
                Progress(node.operation.id, "certified"),
            )
            kind = "WORLD_RESULT" if node.world_id == self.main_world else "LOCAL_RESULT"
            await self._emit(
                run,
                node.reporter,
                owner,
                node.world_id,
                kind,
                CertifiedResult(node.operation.id, certificate, node.route),
            )
            node.status = "COMPLETED"
        finally:
            self._release(run, node)

    def _release(self, run, node):
        leases = self._leases.get(node.coordinator, set())
        leases.discard((run.spec.id, node.operation.id))
        if not leases:
            self._leases.pop(node.coordinator, None)
            self.growth._in_use.pop(node.coordinator, None)
        for key, relation in tuple(self.relations.items()):
            if relation.mode == "point" and key[1] == node.coordinator and not leases:
                del self.relations[key]

    async def _execute(self, run):
        run.started.set()
        run.status = "RUNNING"
        status, reason = "failed", "incomplete execution"
        try:
            if run.abort_status:
                raise asyncio.CancelledError
            completed = set()
            while len(completed) < len(run.operations):
                ready = [
                    n
                    for i, n in run.operations.items()
                    if i not in completed
                    and all(
                        not isinstance(x, Dependency) or x.operation_id in completed
                        for x in n.operation.inputs
                    )
                ]
                if not ready:
                    raise ValueError("unresolved dynamic dependencies")
                async with asyncio.TaskGroup() as group:
                    for node in sorted(ready, key=lambda n: n.operation.id):
                        group.create_task(self._operation(run, node))
                completed.update(n.operation.id for n in ready)
            output = run.operations[run.spec.output_id]
            if output.world_id != self.main_world:
                representative = await self._representative(run, output, self.main_world, None)
                await self._emit(
                    run,
                    representative,
                    self.structure.root_id,
                    self.main_world,
                    "WORLD_RESULT",
                    CertifiedResult(output.operation.id, output.certificate, output.route),
                )
            status, reason = "completed", "exact-arithmetic-v1"
        except asyncio.CancelledError:
            status, reason = run.abort_status or "cancelled", run.reason or "execution cancelled"
        except Exception as error:
            reason = f"{type(error).__name__}: {error}"
            if isinstance(error, ExceptionGroup):
                reason = repr(error)
            try:
                for node in run.operations.values():
                    if node.status != "COMPLETED" and node.reporter:
                        owner = self._world(node.world_id).envelope_id
                        sender, world_id = node.reporter, node.world_id
                        while sender != self.structure.root_id:
                            owner = self._world(world_id).envelope_id
                            await self._emit(
                                run,
                                sender,
                                owner,
                                world_id,
                                "ERROR",
                                Error(reason, node.operation.id, False),
                            )
                            sender, world_id = owner, self._module(owner).world_id
            except Exception:
                pass  # task result preserves the original failure and transport trace
        finally:
            if run.abort_status is not None:
                status, reason = run.abort_status, run.reason
            if run.timer:
                run.timer.cancel()
                await asyncio.gather(run.timer, return_exceptions=True)
            if status != "completed":
                cancelled_edges = set()
                for node in run.operations.values():
                    for worker in sorted(set(node.participants)):
                        try:
                            owner = self._world(node.world_id).envelope_id
                            path = []
                            current = owner
                            while current != self.structure.root_id:
                                host = self._world(self._module(current).world_id)
                                path.append((host.envelope_id, current, host.id))
                                current = host.envelope_id
                            for sender, target, scope in reversed(path):
                                if (sender, target) not in cancelled_edges:
                                    await self._emit(
                                        run,
                                        sender,
                                        target,
                                        scope,
                                        "CANCEL",
                                        Cancel(reason, node.operation.id, False),
                                    )
                                    cancelled_edges.add((sender, target))
                            await self._emit(
                                run,
                                owner,
                                worker,
                                node.world_id,
                                "CANCEL",
                                Cancel(reason, node.operation.id, False),
                            )
                        except (ValueError, RuntimeError):
                            pass
            for node in run.operations.values():
                self._release(run, node)
                if node.status != "COMPLETED":
                    node.status = status.upper()
            run.status, run.reason = status, reason
            certificate = (
                run.operations[run.spec.output_id].certificate if status == "completed" else None
            )
            result = TaskResult(
                run.spec.id,
                self.structure.root_id,
                certificate.value if certificate else None,
                status,
                reason,
                tuple(n.certificate.digest for n in run.operations.values() if n.certificate),
                run.spec.revision,
                certificate,
            )
            self._event("TASK_TERMINAL", result=asdict(result))
            if not run.future.done():
                run.future.set_result(result)

    async def close(self):
        if self._closed:
            return
        for run in self.runs.values():
            if not run.future.done():
                await self.cancel(
                    run.spec.id, authorizer_id=self.structure.root_id, reason="engine shutdown"
                )
        await asyncio.gather(*(r.runner for r in self.runs.values()), return_exceptions=True)
        await asyncio.gather(*(q.join() for q in self._queues.values()))
        self._closed = True
        for actor in self._all_actors:
            actor.cancel()
        await asyncio.gather(*self._all_actors, return_exceptions=True)
