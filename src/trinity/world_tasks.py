"""Concurrent recursive integer tasks with immediate-envelope responsibility.

Each WorkPlan is a declared test contract, not a learned decomposition. Interior
results may be held at a synchronization hook before regional cooperation.
"""

import asyncio
import math
from collections.abc import Awaitable, Callable
from dataclasses import dataclass

from .runtime import ActorRuntime, Result, TaskContract


@dataclass(frozen=True, slots=True)
class WorkPlan:
    module_id: str
    expected: int
    value: int | None = None
    children: tuple["WorkPlan", ...] = ()
    coordinator_id: str | None = None
    sufficient_count: int | None = None
    timeout: float = 5.0


class WorldExecutor:
    """Structured concurrency: cancellation and exceptions settle every child task."""

    def __init__(
        self,
        runtime: ActorRuntime,
        after_local: Callable[[str, int], Awaitable[None]] | None = None,
    ):
        self.runtime = runtime
        self.after_local = after_local
        self.events = []
        self.active = 0
        self.peak_active = 0
        self._issued = {}
        self._used_ids = set()

    async def execute(self, plan: WorkPlan, *, task_id="world-task"):
        if task_id in self._used_ids:
            raise ValueError("execution task id already used")
        self._validate(plan, set())
        self._used_ids.add(task_id)
        try:
            async with asyncio.timeout(plan.timeout):
                result = await self._solve(plan, task_id)
        except (TimeoutError, ExceptionGroup, ValueError, RuntimeError) as error:
            result = Result(task_id, plan.module_id, None, "failed", str(error), (), 0)
            self.events.append(
                {
                    "kind": "ERROR",
                    "sender": plan.module_id,
                    "receiver": self._superior(plan.module_id),
                    "task_id": task_id,
                }
            )
        if plan.module_id == self.runtime.structure.root_id:
            self.events.append(
                {
                    "kind": "FINAL_RESULT",
                    "sender": plan.module_id,
                    "status": result.status,
                    "task_id": task_id,
                }
            )
        return result

    def _superior(self, module_id):
        module = self.runtime.structure.module(module_id)
        return (
            None
            if module.world_id is None
            else self.runtime.structure.world(module.world_id).envelope_id
        )

    def _validate(self, plan, seen):
        if plan.module_id in seen:
            raise ValueError("module repeated in execution plan")
        seen.add(plan.module_id)
        self.runtime.structure.module(plan.module_id)
        if (
            type(plan.expected) is not int
            or isinstance(plan.timeout, bool)
            or not math.isfinite(plan.timeout)
            or plan.timeout <= 0
        ):
            raise ValueError("invalid world contract")
        if plan.children:
            worlds = [w for w in self.runtime.structure.worlds if w.envelope_id == plan.module_id]
            if len(worlds) != 1 or plan.value is not None:
                raise ValueError("interior work needs one world and no leaf value")
            if any(p.module_id not in worlds[0].members for p in plan.children):
                raise ValueError("delegation must use immediate interior members")
            if plan.sufficient_count is not None and not (
                type(plan.sufficient_count) is int
                and 1 <= plan.sufficient_count <= len(plan.children)
            ):
                raise ValueError("invalid sufficiency certificate")
            if plan.coordinator_id is not None:
                # Validate the full regional contract before any child runs.
                coordinator = self.runtime.structure.module(plan.coordinator_id)
                birth = next(
                    (b for b in self.runtime.structure.births if b.child_id == coordinator.id), None
                )
                if (
                    coordinator.world_id != worlds[0].id
                    or birth is None
                    or not {p.module_id for p in plan.children} <= set(birth.parents)
                ):
                    raise ValueError("invalid regional coordinator")
            for child in plan.children:
                self._validate(child, seen)
        elif type(plan.value) is not int or plan.value != plan.expected:
            raise ValueError("leaf needs an exact integer certificate")

    async def _solve(self, plan, task_id):
        self.active += 1
        self.peak_active = max(self.peak_active, self.active)
        try:
            if plan.children:
                result = await self._interior(plan, task_id)
                self.events.append(
                    {
                        "kind": "LOCAL_RESULT",
                        "sender": plan.module_id,
                        "receiver": plan.module_id,
                        "task_id": task_id,
                    }
                )
            else:
                result = Result(
                    task_id,
                    plan.module_id,
                    plan.value,
                    "complete",
                    "exact integer certificate",
                    (),
                    0,
                )
            if self.after_local is not None:
                await self.after_local(plan.module_id, result.value)
            self._issued[(task_id, plan.module_id)] = result
            return result
        except asyncio.CancelledError:
            self.events.append(
                {
                    "kind": "CANCEL",
                    "sender": self._superior(plan.module_id),
                    "receiver": plan.module_id,
                    "task_id": task_id,
                }
            )
            raise
        except Exception:
            self.events.append(
                {
                    "kind": "ERROR",
                    "sender": plan.module_id,
                    "receiver": self._superior(plan.module_id),
                    "task_id": task_id,
                }
            )
            raise
        finally:
            self.active -= 1

    def accept_report(self, result, receiver_id):
        if (
            self._issued.get((result.task_id, result.producer_id)) != result
            or result.status != "complete"
            or self._superior(result.producer_id) != receiver_id
        ):
            raise PermissionError("uncertified report or skipped envelope")
        self.events.append(
            {
                "kind": "WORLD_RESULT",
                "sender": result.producer_id,
                "receiver": receiver_id,
                "task_id": result.task_id,
            }
        )

    async def _interior(self, plan, task_id):
        runtime = self.runtime
        world = next(w for w in runtime.structure.worlds if w.envelope_id == plan.module_id)
        regional_task = f"{task_id}:regional"
        if plan.coordinator_id is not None:
            runtime.open_task(
                TaskContract(
                    regional_task,
                    world.id,
                    plan.coordinator_id,
                    tuple(c.module_id for c in plan.children),
                    plan.expected,
                    regional_task,
                    sufficient_count=plan.sufficient_count,
                    timeout=plan.timeout,
                ),
                authorizer_id=plan.module_id,
            )
        required = plan.sufficient_count or len(plan.children)
        results = []
        pending = set()
        try:
            async with asyncio.TaskGroup() as group:
                pending = {
                    group.create_task(self._solve(child, f"{task_id}/{i}"))
                    for i, child in enumerate(plan.children)
                }
                while pending:
                    done, pending = await asyncio.wait(pending, return_when=asyncio.FIRST_COMPLETED)
                    for future in sorted(done, key=lambda f: f.result().producer_id):
                        result = future.result()
                        if plan.coordinator_id is None:
                            self.accept_report(result, plan.module_id)
                        results.append(result)
                        if plan.coordinator_id is not None:
                            await runtime.send(
                                runtime.message(regional_task, result.producer_id, result.value)
                            )
                        if (
                            len(results) >= required
                            and sum(r.value for r in results) == plan.expected
                        ):
                            break
                    value = sum(r.value for r in results)
                    if len(results) >= required and value == plan.expected:
                        for future in pending:
                            future.cancel()
                        break
                if len(results) < required or sum(r.value for r in results) != plan.expected:
                    raise ValueError("world contract not satisfied")
            if plan.coordinator_id is not None:
                regional = await runtime.wait_result(regional_task)
                if regional.status != "complete":
                    raise ValueError("regional contract failed")
                for result in results:
                    self.accept_report(result, plan.module_id)
            return Result(
                task_id,
                plan.module_id,
                sum(r.value for r in results),
                "complete",
                "exact integer certificate",
                tuple(r.task_id for r in results),
                0,
            )
        finally:
            if plan.coordinator_id is not None:
                runtime.cancel(regional_task, authorizer_id=plan.module_id)
