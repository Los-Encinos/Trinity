"""E01-E10 and adversarial asynchronous deliveries, using real local queues."""

import asyncio
from dataclasses import replace

import pytest

from trinity.architecture_cases import interior_fixture, regional_structure
from trinity.runtime import ActorRuntime, Result, TaskContract, TaskStatus
from trinity.world_tasks import WorkPlan, WorldExecutor


def run(coroutine):
    return asyncio.run(asyncio.wait_for(coroutine, timeout=10))


def contract(name="t", participants=("p0", "p1"), expected=2, **kwargs):
    return TaskContract(name, "main", "h", participants, expected, f"c:{name}", **kwargs)


@pytest.mark.parametrize("order", [(0, 1), (1, 0)])
def test_e01_e10_atomic_deduplication_and_delivery_order(order):
    async def scenario():
        async with ActorRuntime(regional_structure(2)) as runtime:
            runtime.open_task(contract(), authorizer_id="root")
            messages = [runtime.message("t", f"p{i}", 1) for i in order]
            outcomes = await asyncio.gather(*(runtime.send(m) for m in messages for _ in range(4)))
            result = await runtime.wait_result("t")
            assert result.value == 2 and result.status == "complete"
            assert outcomes.count("accepted") == 2 and outcomes.count("duplicate") == 6
            assert len(runtime.tasks["t"].contributions) == 2
            assert len(result.dependencies) == 2
            assert TaskStatus.VALIDATING.value in runtime.tasks["t"].history
        assert runtime.live_actors == 0 and runtime._pending == 0

    run(scenario())


def test_e04_unsubscribe_is_selective_and_preserves_structure():
    async def scenario():
        state = regional_structure()
        async with ActorRuntime(state) as runtime:
            runtime.open_task(
                contract(participants=("p0", "p1", "p2"), sufficient_count=2), authorizer_id="root"
            )
            await runtime.send(runtime.message("t", "p0", 100))
            await runtime.send(runtime.message("t", "p0", None, kind="UNSUBSCRIBE"))
            assert "p0" not in runtime.tasks["t"].contributions
            await asyncio.gather(*(runtime.send(runtime.message("t", p, 1)) for p in ("p1", "p2")))
            assert (await runtime.wait_result("t")).value == 2
            assert runtime.structure == state
            assert runtime.tasks["t"].active == {"p1", "p2"}
            assert state.births[0].parents == ("p0", "p1", "p2")

    run(scenario())


def test_e07_permissions_context_revisions_conflicts_and_task_isolation():
    async def scenario():
        async with ActorRuntime(regional_structure()) as runtime:
            with pytest.raises(PermissionError):
                runtime.open_task(contract(), authorizer_id="p0")
            runtime.open_task(contract(revision=2), authorizer_id="root")
            runtime.open_task(contract("other", expected=10), authorizer_id="root")
            msg = runtime.message("t", "p0", 1)
            cases = [
                (replace(msg, sender_id="p2"), "unauthorized"),
                (replace(msg, revision=1), "stale_revision"),
                (replace(msg, world_id="private"), "wrong_context"),
                (replace(msg, correlation_id="other"), "wrong_context"),
                (replace(msg, kind="READ_PRIVATE"), "unsupported_kind"),
                (replace(msg, payload=True), "invalid_payload"),
            ]
            for message, expected in cases:
                assert await runtime.send(message) == expected
            assert not runtime.tasks["t"].contributions
            assert await runtime.send(msg) == "accepted"
            assert await runtime.send(replace(msg, payload=5)) == "message_id_collision"
            conflict = runtime.message("t", "p0", 8)
            assert await runtime.send(conflict) == "conflicting_contribution"
            await runtime.send(runtime.message("other", "p0", 4))
            await runtime.send(runtime.message("other", "p1", 6))
            await runtime.send(runtime.message("t", "p1", 1))
            assert (await runtime.wait_result("t")).value == 2
            assert (await runtime.wait_result("other")).value == 10
            assert runtime.tasks["t"].contributions["p0"] == 1

    run(scenario())


def test_missing_participant_cancellation_pending_budget_and_no_actor_leaks():
    async def scenario():
        existing = asyncio.all_tasks()
        runtime = ActorRuntime(regional_structure(2), max_pending=1)
        async with runtime:
            runtime.open_task(contract(timeout=0.02), authorizer_id="root")
            assert (await runtime.wait_result("t")).status == "failed"
            runtime.open_task(contract("cancel"), authorizer_id="root")
            waiter = asyncio.create_task(runtime.wait_result("cancel"))
            with pytest.raises(PermissionError):
                runtime.cancel("cancel", authorizer_id="p0")
            runtime.cancel("cancel", authorizer_id="root")
            assert (await waiter).status == "cancelled"
            runtime.open_task(contract("budget"), authorizer_id="root")
            sends = [
                asyncio.create_task(runtime.send(runtime.message("budget", f"p{i}", 1)))
                for i in range(2)
            ]
            results = await asyncio.gather(*sends, return_exceptions=True)
            assert any(isinstance(r, ValueError) for r in results)
            assert runtime.peak_pending <= 1
        assert runtime.live_actors == 0
        assert not (asyncio.all_tasks() - existing)

    run(scenario())


def test_e09_operator_exception_fails_locally_and_actor_can_handle_new_task():
    async def scenario():
        def operation(values):
            if 99 in values:
                raise RuntimeError("injected operator failure")
            return sum(values)

        async with ActorRuntime(regional_structure(2), operator=operation) as runtime:
            runtime.open_task(contract(), authorizer_id="root")
            await runtime.send(runtime.message("t", "p0", 99))
            await runtime.send(runtime.message("t", "p1", 1))
            assert (await runtime.wait_result("t")).status == "failed"
            assert any(e["kind"] == "ERROR" and e.get("receiver") == "root" for e in runtime.events)
            runtime.open_task(contract("retry"), authorizer_id="root")
            await asyncio.gather(
                *(runtime.send(runtime.message("retry", p, 1)) for p in ("p0", "p1"))
            )
            assert (await runtime.wait_result("retry")).value == 2
        assert runtime.live_actors == 0

    run(scenario())


def test_e09_invalid_result_is_not_completed_and_correction_uses_new_contract():
    async def scenario():
        async with ActorRuntime(regional_structure(2)) as runtime:
            runtime.open_task(contract(timeout=0.02), authorizer_id="root")
            await runtime.send(runtime.message("t", "p0", 3))
            await runtime.send(runtime.message("t", "p1", 1))
            assert runtime.tasks["t"].status == TaskStatus.RUNNING
            assert (await runtime.wait_result("t")).status == "failed"
            runtime.open_task(contract("review", revision=1), authorizer_id="root")
            await asyncio.gather(
                *(runtime.send(runtime.message("review", p, 1)) for p in ("p0", "p1"))
            )
            assert (await runtime.wait_result("review")).value == 2

    run(scenario())


def test_e03_local_completion_waits_for_regional_cooperation():
    async def scenario():
        structure = regional_structure(2)
        a_finished, b_release = asyncio.Event(), asyncio.Event()

        async def hook(module, value):
            if module == "p0":
                a_finished.set()
            if module == "p1":
                await b_release.wait()

        async with ActorRuntime(structure) as runtime:
            executor = WorldExecutor(runtime, after_local=hook)
            plan = WorkPlan(
                "root",
                2,
                children=(WorkPlan("p0", 1, value=1), WorkPlan("p1", 1, value=1)),
                coordinator_id="h",
            )
            running = asyncio.create_task(executor.execute(plan))
            await a_finished.wait()
            assert not running.done()
            assert not any(e["kind"] == "WORLD_RESULT" for e in executor.events)
            b_release.set()
            assert (await running).value == 2
            assert len([e for e in executor.events if e["kind"] == "WORLD_RESULT"]) == 2
        assert executor.active == 0 and runtime.live_actors == 0

    run(scenario())


def test_e02_sixteen_modules_e08_certified_partial_completion_and_cancellation():
    async def scenario():
        structure = regional_structure(16)
        blocked = asyncio.Event()

        async def hook(module, value):
            if module in {"p12", "p13", "p14", "p15"}:
                await blocked.wait()

        async with ActorRuntime(structure) as runtime:
            executor = WorldExecutor(runtime, after_local=hook)
            plan = WorkPlan(
                "root",
                12,
                children=tuple(WorkPlan(f"p{i}", 1, value=1) for i in range(16)),
                coordinator_id="h",
                sufficient_count=12,
            )
            result = await executor.execute(plan)
            assert result.value == 12 and result.status == "complete"
            assert len(result.dependencies) == 12 and executor.active == 0
            assert len([e for e in runtime.events if e["kind"] == "CANCEL"]) == 4
            assert executor.peak_active >= 2
        assert runtime.live_actors == 0

    run(scenario())


@pytest.mark.parametrize("depth", [2, 100])
def test_e05_deep_delegation_no_skips_and_exact_return(depth):
    async def scenario():
        registry, plan = interior_fixture(depth)
        async with ActorRuntime(registry.state) as runtime:
            executor = WorldExecutor(runtime)
            result = await executor.execute(plan)
            assert result.status == "complete" and result.value == 2
            for event in executor.events:
                if event["kind"] == "WORLD_RESULT":
                    assert event["receiver"] == executor._superior(event["sender"])
            assert not any(
                e["sender"] in {"a", "b", "h"} and e.get("receiver") == "root"
                for e in executor.events
                if depth > 1
            )
            forged = Result("x", "a", 2, "complete", "invented", (), 0)
            with pytest.raises(PermissionError):
                executor.accept_report(forged, "root")
        assert executor.active == 0 and runtime.live_actors == 0

    run(scenario())


def test_cancellation_and_exception_settle_nested_tasks():
    async def scenario():
        registry, plan = interior_fixture(2)
        entered, blocker = asyncio.Event(), asyncio.Event()

        async def blocked(module, value):
            if module == "a":
                entered.set()
                await blocker.wait()

        async with ActorRuntime(registry.state) as runtime:
            executor = WorldExecutor(runtime, blocked)
            task = asyncio.create_task(executor.execute(plan))
            await entered.wait()
            task.cancel()
            with pytest.raises(asyncio.CancelledError):
                await task
            assert executor.active == 0
        assert runtime.live_actors == 0

        async def broken(module, value):
            if module == "a":
                raise RuntimeError("broken local module")

        async with ActorRuntime(registry.state) as runtime:
            executor = WorldExecutor(runtime, broken)
            assert (await executor.execute(plan)).status == "failed"
            assert executor.active == 0
        assert runtime.live_actors == 0

    run(scenario())


def test_partial_certificate_handles_simultaneously_finished_auxiliaries():
    async def scenario():
        async with ActorRuntime(regional_structure(16)) as runtime:
            executor = WorldExecutor(runtime)
            plan = WorkPlan(
                "root",
                12,
                children=tuple(WorkPlan(f"p{i}", 1, value=1) for i in range(16)),
                coordinator_id="h",
                sufficient_count=12,
            )
            result = await executor.execute(plan)
            assert result.status == "complete" and result.value == 12
            assert len(result.dependencies) == 12 and executor.active == 0

    run(scenario())


def test_world_timeout_is_failed_and_no_children_survive():
    async def scenario():
        registry, plan = interior_fixture(2)
        blocker = asyncio.Event()

        async def hook(module, value):
            if module == "a":
                await blocker.wait()

        async with ActorRuntime(registry.state) as runtime:
            executor = WorldExecutor(runtime, hook)
            result = await executor.execute(replace(plan, timeout=0.02))
            assert result.status == "failed" and executor.active == 0
        assert runtime.live_actors == 0

    run(scenario())


def test_result_delivery_is_authorized_and_unsubscribed_participant_gets_cancellation():
    async def scenario():
        async with ActorRuntime(regional_structure()) as runtime:
            runtime.open_task(
                contract(participants=("p0", "p1", "p2"), sufficient_count=2), authorizer_id="root"
            )
            recipient = asyncio.create_task(runtime.receive_result("t", "p1"))
            with pytest.raises(PermissionError):
                await runtime.receive_result("t", "root")
            await runtime.send(runtime.message("t", "p0", None, kind="UNSUBSCRIBE"))
            assert (await runtime.receive_result("t", "p0")).status == "cancelled"
            await asyncio.gather(*(runtime.send(runtime.message("t", p, 1)) for p in ("p1", "p2")))
            delivered = await recipient
            assert delivered.value == 2 and delivered.status == "complete"
            assert delivered == await runtime.receive_result("t", "p2")
        assert runtime.live_actors == 0

    run(scenario())
