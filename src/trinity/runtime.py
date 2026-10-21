"""Local asyncio actors: explicit permissions, task contracts and bounded delivery.

Experimental policy v0.1: integer reductions, serial mailbox acceptance, exact
revision matching, no private-state reads, and no automatic inter-world routing.
"""

import asyncio
import math
from collections.abc import Callable
from dataclasses import dataclass, field, replace
from enum import StrEnum
from time import monotonic

from .structure import Structure, verify_structure


class TaskStatus(StrEnum):
    CREATED = "CREATED"
    ASSIGNED = "ASSIGNED"
    RUNNING = "RUNNING"
    WAITING = "WAITING"
    VALIDATING = "VALIDATING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


TERMINAL = {TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.CANCELLED}


@dataclass(frozen=True, slots=True)
class Message:
    message_id: str
    task_id: str
    world_id: str
    sender_id: str
    receiver_id: str
    kind: str
    payload: int | None
    created_at: int
    correlation_id: str
    revision: int = 0


@dataclass(frozen=True, slots=True)
class Result:
    task_id: str
    producer_id: str
    value: int | None
    status: str
    validation: str
    dependencies: tuple[str, ...]
    revision: int


@dataclass(frozen=True, slots=True)
class TaskContract:
    id: str
    world_id: str
    coordinator_id: str
    participants: tuple[str, ...]
    expected: int
    correlation_id: str
    revision: int = 0
    sufficient_count: int | None = None
    timeout: float = 5.0

    def __post_init__(self):
        values = (
            self.id,
            self.world_id,
            self.coordinator_id,
            self.correlation_id,
            *self.participants,
        )
        if any(not isinstance(v, str) or not v.strip() for v in values):
            raise ValueError("contract identifiers must be nonempty")
        if not self.participants or len(set(self.participants)) != len(self.participants):
            raise ValueError("contract requires unique participants")
        if type(self.expected) is not int or type(self.revision) is not int or self.revision < 0:
            raise ValueError("integer result and nonnegative revision required")
        if self.sufficient_count is not None and (
            type(self.sufficient_count) is not int
            or not 1 <= self.sufficient_count <= len(self.participants)
        ):
            raise ValueError("invalid sufficiency count")
        if isinstance(self.timeout, bool) or not math.isfinite(self.timeout) or self.timeout <= 0:
            raise ValueError("timeout must be finite and positive")


@dataclass(slots=True)
class _Task:
    contract: TaskContract
    deadline: float
    future: asyncio.Future
    status: TaskStatus = TaskStatus.CREATED
    active: set[str] = field(default_factory=set)
    contributions: dict[str, int] = field(default_factory=dict)
    dependencies: dict[str, str] = field(default_factory=dict)
    history: list[str] = field(default_factory=lambda: [TaskStatus.CREATED.value])
    result: Result | None = None
    deliveries: dict[str, asyncio.Future] = field(default_factory=dict)

    def transition(self, status):
        self.status = status
        self.history.append(status.value)


class ActorRuntime:
    """One real asyncio task and bounded queue per participating module.

    Public methods run on the owning event loop. Queued payloads are immutable;
    processing and deduplication contain no await, so their effects are atomic.
    Tests synchronize through send acknowledgements and explicit events.
    """

    def __init__(self, structure: Structure, *, max_pending=1024, operator: Callable = sum):
        if not verify_structure(structure).passed:
            raise ValueError("invalid structure")
        if type(max_pending) is not int or max_pending <= 0:
            raise ValueError("max_pending must be positive")
        self.structure = structure
        self.max_pending = max_pending
        self.operator = operator
        self.tasks = {}
        self.events = []
        self._queues = {}
        self._actors = {}
        self._seen = {}
        self._pending = 0
        self.peak_pending = 0
        self._clock = 0
        self._closed = False

    async def __aenter__(self):
        return self

    async def __aexit__(self, *_):
        await self.close()

    @property
    def live_actors(self):
        return sum(not a.done() for a in self._actors.values())

    def _event(self, kind, **fields):
        self._clock += 1
        self.events.append({"sequence": self._clock, "kind": kind, **fields})

    def open_task(self, contract: TaskContract, *, authorizer_id: str):
        if self._closed:
            raise RuntimeError("runtime closed")
        if contract.id in self.tasks:
            raise ValueError("task already registered; use a new id for retries")
        try:
            world = self.structure.world(contract.world_id)
            coordinator = self.structure.module(contract.coordinator_id)
        except StopIteration as error:
            raise ValueError("unknown world or coordinator") from error
        birth = next((b for b in self.structure.births if b.child_id == coordinator.id), None)
        if (
            world.envelope_id != authorizer_id
            or coordinator.world_id != world.id
            or birth is None
            or not set(contract.participants) <= set(birth.parents)
        ):
            raise PermissionError("explicit world authorization and regional parents required")
        loop = asyncio.get_running_loop()
        task = _Task(contract, monotonic() + contract.timeout, loop.create_future())
        task.deliveries = {p: loop.create_future() for p in contract.participants}
        task.active.update(contract.participants)
        task.transition(TaskStatus.ASSIGNED)
        task.transition(TaskStatus.RUNNING)
        self.tasks[contract.id] = task
        if coordinator.id not in self._actors:
            queue = asyncio.Queue(maxsize=self.max_pending)
            self._queues[coordinator.id] = queue
            self._actors[coordinator.id] = asyncio.create_task(
                self._actor(coordinator.id, queue), name=f"trinity:{coordinator.id}"
            )
        self._event(
            "TASK_ASSIGN", task_id=contract.id, sender=authorizer_id, receiver=coordinator.id
        )

    def message(self, task_id, sender_id, value, *, message_id=None, kind="CONTRIBUTION"):
        c = self.tasks[task_id].contract
        self._clock += 1
        return Message(
            message_id or f"m:{self._clock}",
            task_id,
            c.world_id,
            sender_id,
            c.coordinator_id,
            kind,
            value,
            self._clock,
            c.correlation_id,
            c.revision,
        )

    async def send(self, message: Message):
        if self._closed:
            raise RuntimeError("runtime closed")
        if message.receiver_id not in self._queues:
            raise ValueError("receiver has no active mailbox")
        if self._pending >= self.max_pending:
            raise ValueError("pending message budget exhausted")
        future = asyncio.get_running_loop().create_future()
        self._queues[message.receiver_id].put_nowait((message, future))
        self._pending += 1
        self.peak_pending = max(self.peak_pending, self._pending)
        return await asyncio.shield(future)

    async def _actor(self, actor_id, queue):
        while True:
            message, acknowledgement = await queue.get()
            try:
                accepted = self._accept(actor_id, message)
            except Exception as error:
                self._event(
                    "ERROR",
                    task_id=message.task_id,
                    receiver=actor_id,
                    error=f"{type(error).__name__}: {error}",
                )
                task = self.tasks.get(message.task_id)
                if task is not None and task.status not in TERMINAL:
                    self._finish(task, TaskStatus.FAILED, None, "operator exception")
                accepted = "failed"
            finally:
                self._pending -= 1
                queue.task_done()
            self._event(
                "DELIVERY",
                task_id=message.task_id,
                sender=message.sender_id,
                receiver=actor_id,
                message_id=message.message_id,
                correlation_id=message.correlation_id,
                revision=message.revision,
                decision=accepted,
            )
            if not acknowledgement.done():
                acknowledgement.set_result(accepted)

    def _accept(self, actor_id, message):
        if not isinstance(message.message_id, str) or not message.message_id.strip():
            return "invalid_message_id"
        old = self._seen.get(message.message_id)
        if old is not None:
            return "duplicate" if old == message else "message_id_collision"
        task = self.tasks.get(message.task_id)
        if task is None:
            return "unknown_task"
        c = task.contract
        if (
            message.receiver_id != actor_id
            or actor_id != c.coordinator_id
            or message.world_id != c.world_id
            or message.correlation_id != c.correlation_id
        ):
            return "wrong_context"
        if message.sender_id not in c.participants:
            return "unauthorized"
        if message.revision != c.revision:
            return "stale_revision"
        if message.kind not in {"CONTRIBUTION", "UNSUBSCRIBE"}:
            return "unsupported_kind"
        if task.status in TERMINAL:
            return "terminal"
        if monotonic() >= task.deadline:
            self._finish(task, TaskStatus.FAILED, None, "deadline exceeded")
            return "expired"
        if message.sender_id not in task.active:
            return "suspended"
        if message.kind == "UNSUBSCRIBE":
            # v0.1: remove the sender's pending value; preserve others and history.
            task.active.remove(message.sender_id)
            task.contributions.pop(message.sender_id, None)
            task.dependencies.pop(message.sender_id, None)
            delivery = task.deliveries[message.sender_id]
            if not delivery.done():
                delivery.set_result(
                    Result(
                        c.id,
                        actor_id,
                        None,
                        "cancelled",
                        "participant unsubscribed",
                        (),
                        c.revision,
                    )
                )
            self._seen[message.message_id] = message
            self._event("UNSUBSCRIBE", task_id=c.id, sender=message.sender_id, receiver=actor_id)
            self._evaluate(task)
            return "unsubscribed"
        if type(message.payload) is not int:
            return "invalid_payload"
        if message.sender_id in task.contributions:
            return (
                "already_contributed"
                if task.contributions[message.sender_id] == message.payload
                else "conflicting_contribution"
            )
        # No await between deduplication, contribution insertion and integration.
        self._seen[message.message_id] = message
        task.contributions[message.sender_id] = message.payload
        task.dependencies[message.sender_id] = message.message_id
        self._event(
            "CONTRIBUTION",
            task_id=c.id,
            sender=message.sender_id,
            receiver=actor_id,
            message_id=message.message_id,
            value=message.payload,
            revision=message.revision,
            correlation_id=message.correlation_id,
        )
        self._evaluate(task)
        return "accepted"

    def _evaluate(self, task):
        c = task.contract
        required = c.sufficient_count if c.sufficient_count is not None else len(c.participants)
        if len(task.contributions) < required:
            task.transition(TaskStatus.WAITING)
            return
        task.transition(TaskStatus.VALIDATING)
        value = self.operator(tuple(task.contributions[p] for p in sorted(task.contributions)))
        if type(value) is int and value == c.expected:
            self._finish(task, TaskStatus.COMPLETED, value, "exact integer certificate")
        else:
            task.transition(TaskStatus.RUNNING)
            self._event("VALIDATION_REJECTED", task_id=c.id)

    def _finish(self, task, status, value, reason):
        if task.status in TERMINAL:
            return
        task.transition(status)
        result_status = "complete" if status == TaskStatus.COMPLETED else status.value.lower()
        task.result = Result(
            task.contract.id,
            task.contract.coordinator_id,
            value,
            result_status,
            reason,
            tuple(task.dependencies[p] for p in sorted(task.dependencies)),
            task.contract.revision,
        )
        if not task.future.done():
            task.future.set_result(task.result)
        for participant, delivery in task.deliveries.items():
            if delivery.done():
                continue
            value = task.result
            if status == TaskStatus.COMPLETED and participant not in task.contributions:
                value = replace(
                    value,
                    value=None,
                    status="cancelled",
                    validation="contract certificate sufficient without auxiliary",
                )
            delivery.set_result(value)
        if status == TaskStatus.COMPLETED:
            for participant in sorted(task.active - task.contributions.keys()):
                self._event(
                    "CANCEL",
                    task_id=task.contract.id,
                    receiver=participant,
                    reason="contract certificate sufficient",
                )
        receivers = (
            sorted(task.active & task.contributions.keys())
            if status == TaskStatus.COMPLETED
            else [self.structure.world(task.contract.world_id).envelope_id]
        )
        for receiver in receivers:
            self._event(
                "REGIONAL_RESULT" if status == TaskStatus.COMPLETED else "ERROR",
                task_id=task.contract.id,
                receiver=receiver,
                status=status.value,
                reason=reason,
            )

    def cancel(self, task_id, *, authorizer_id):
        task = self.tasks[task_id]
        if self.structure.world(task.contract.world_id).envelope_id != authorizer_id:
            raise PermissionError("only immediate responsible envelope can cancel")
        self._finish(task, TaskStatus.CANCELLED, None, "authorized cancellation")

    async def wait_result(self, task_id):
        task = self.tasks[task_id]
        try:
            return await asyncio.wait_for(
                asyncio.shield(task.future), max(0, task.deadline - monotonic())
            )
        except TimeoutError:
            self._finish(task, TaskStatus.FAILED, None, "deadline exceeded")
            return task.result

    def authorize_report(self, sender_id, receiver_id, result: Result):
        """Only the envelope boundary may export a completed, validated result."""
        sender = self.structure.module(sender_id)
        if sender.world_id is None:
            raise PermissionError("root has no superior")
        expected = self.structure.world(sender.world_id).envelope_id
        if (
            receiver_id != expected
            or result.producer_id != sender_id
            or result.status != "complete"
        ):
            raise PermissionError("report must use immediate envelope and validated result")
        task = self.tasks.get(result.task_id)
        if task is None or task.result != result:
            raise PermissionError("result must be certified by this runtime")
        self._event("WORLD_RESULT", task_id=result.task_id, sender=sender_id, receiver=receiver_id)

    async def receive_result(self, task_id, participant_id):
        """Deliver only the authorized participant's result or cancellation notice."""
        task = self.tasks[task_id]
        if participant_id not in task.deliveries:
            raise PermissionError("participant has no authorized result delivery")
        try:
            return await asyncio.wait_for(
                asyncio.shield(task.deliveries[participant_id]), max(0, task.deadline - monotonic())
            )
        except TimeoutError:
            self._finish(task, TaskStatus.FAILED, None, "deadline exceeded")
            return task.deliveries[participant_id].result()

    async def close(self):
        if self._closed:
            return
        self._closed = True
        for task in self.tasks.values():
            self._finish(task, TaskStatus.CANCELLED, None, "runtime shutdown")
        # Drain admitted messages before stopping actors, settling sender futures.
        await asyncio.gather(*(q.join() for q in self._queues.values()))
        for actor in self._actors.values():
            actor.cancel()
        await asyncio.gather(*self._actors.values(), return_exceptions=True)
