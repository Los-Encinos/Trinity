"""Executable integration evidence, adversarial deliveries and resource rollback."""

import asyncio
import random
from dataclasses import asdict, fields, replace

import pytest

from trinity.architecture_cases import interior_fixture, regional_structure
from trinity.engine import TrinityEngine
from trinity.integrated_cases import (
    cooperative_fixture,
    cooperative_problem,
    independent_oracle,
)
from trinity.structure import StructuralRegistry
from trinity.task_spec import (
    ArithmeticOperators,
    Assignment,
    CertifiedResult,
    Contribution,
    Dependency,
    ExecutionBudget,
    Operation,
    TaskSpec,
    Unsubscribe,
)


def simple(task_id="task", *, values=(1, 2), operator="sum@1", **kwargs):
    return TaskSpec(task_id, (Operation("op", operator, values),), "op", "integer", **kwargs)


def registry(count=2):
    return StructuralRegistry.from_snapshot(regional_structure(count))


def deliveries(engine, kind=None):
    return [
        e
        for e in engine.events
        if e["kind"] == "DELIVERY" and (kind is None or e["message"]["kind"] == kind)
    ]


def closed(engine):
    assert engine.live_actors == engine.reservations == engine._pending == 0
    assert all(r.runner.done() and r.timer.done() for r in engine.runs.values())


@pytest.mark.parametrize("preexisting,impossible", [(True, False), (False, False), (True, True)])
def test_input_only_cooperation_real_results_and_growth(preexisting, impossible):
    async def run():
        r = cooperative_fixture(preexisting=preexisting, impossible=impossible)
        before = r.state
        spec = cooperative_problem()
        assert "expected" not in {f.name for f in fields(TaskSpec)}
        expected = independent_oracle(spec)
        async with TrinityEngine(r) as engine:
            engine.submit(spec)
            result = await engine.wait(spec.id)
            assert result.status == "completed" and result.value is expected["out"] is True
            assert {
                i: n.certificate.value for i, n in engine.runs[spec.id].operations.items()
            } == expected
            assert engine.reservations == 0
            assert engine.births == (3 if not preexisting else 0)
            if impossible:
                assert r.state == before
                assert engine.runs[spec.id].operations["h"].route == "envelope_mediation"
            else:
                assert engine.runs[spec.id].operations["h"].coordinator != "root"
            reports = deliveries(engine, "WORLD_RESULT")
            h = [e for e in reports if e["message"]["payload"]["operation_id"] == "h"]
            assert len(h) == 1 and h[0]["message"]["payload"]["certificate"]["value"] == 24
            assert not any(e["message"]["payload"]["operation_id"] in {"a", "b"} for e in reports)
            assert all(e["decision"] == "accepted" for e in deliveries(engine))
            for old in before.modules:
                assert r.state.module(old.id) == old
        closed(engine)

    asyncio.run(run())


def test_reuses_new_capacity_and_preserves_persistent_relationship_between_tasks():
    async def run():
        async with TrinityEngine(cooperative_fixture(preexisting=False)) as engine:
            engine.submit(cooperative_problem("first"))
            assert (await engine.wait("first")).status == "completed"
            h = engine.runs["first"].operations["h"].coordinator
            relation = engine.configure_relation("A", h, "main", authorizer_id="root")
            snapshot = engine.structure
            engine.submit(cooperative_problem("second"))
            assert (await engine.wait("second")).value is True
            assert engine.structure == snapshot and engine.births == 3
            assert engine.relations[("A", h, "main")] == relation
            assert engine.reuses >= 5 and engine.reservations == 0
        closed(engine)

    asyncio.run(run())


@pytest.mark.parametrize("seed", range(20))
def test_twenty_reordered_duplicate_and_stale_delivery_schedules(seed):
    async def run():
        batches, forwarded, decisions = {}, set(), []

        async def transport(message):
            if message.kind != "CONTRIBUTION" or message.message_id in forwarded:
                return
            key = message.task_id, message.payload.operation_id
            batch, release = batches.setdefault(key, ([], asyncio.Event()))
            batch.append(message)
            count = len(
                engine.runs[message.task_id].operations[message.payload.operation_id].values
            )
            if len(batch) == count:
                rng = random.Random(seed)
                rng.shuffle(batch)
                for original in batch:
                    forwarded.add(original.message_id)
                    stale = replace(
                        original,
                        message_id="stale:" + original.message_id,
                        revision=original.revision + 1,
                    )
                    forwarded.add(stale.message_id)
                    decisions.append(await engine.send(stale))
                    decisions.append(await engine.send(original))
                    collision = replace(original, payload=replace(original.payload, value=-999))
                    decisions.append(await engine.send(collision))
                release.set()
            await release.wait()

        async with TrinityEngine(cooperative_fixture(), delivery_hook=transport) as engine:
            for name in ("one", "two"):
                engine.submit(cooperative_problem(name))
            results = await asyncio.gather(engine.wait("one"), engine.wait("two"))
            assert all(r.status == "completed" and r.value is True for r in results)
            assert "stale_revision" in decisions and "message_id_collision" in decisions
            assert "duplicate" in [e["decision"] for e in deliveries(engine)]
            for task in ("one", "two"):
                assert engine.runs[task].operations["h"].certificate.task_id == task
            assert engine.births == 0 and engine.reservations == 0
        closed(engine)

    asyncio.run(run())


def test_selective_unsubscribe_keeps_other_contributions_and_genealogy():
    async def run():
        blocked, release = asyncio.Event(), asyncio.Event()

        async def transport(message):
            if message.kind == "CONTRIBUTION" and message.sender_id == "p0":
                blocked.set()
                await release.wait()

        r = registry(3)
        before = r.state
        async with TrinityEngine(r, delivery_hook=transport) as engine:
            engine.submit(simple(values=(1, 2, 3), timeout=0.15))
            await blocked.wait()
            answer = await engine.send(
                engine.message(
                    "task",
                    "p0",
                    "h",
                    "main",
                    "UNSUBSCRIBE",
                    Unsubscribe("op"),
                )
            )
            assert answer == "accepted"
            release.set()
            # A withdrawal does not silently weaken the original all-operands contract.
            result = await engine.wait("task")
            assert result.status == "failed"
            node = engine.runs["task"].operations["op"]
            assert node.contributions == {1: 2, 2: 3}
            assert node.withdrawn == {"p0"} and r.state == before
        closed(engine)

    asyncio.run(run())


@pytest.mark.parametrize("kind", ["CONTRIBUTION", "RESOURCE_REQUEST"])
def test_cancel_during_data_or_resource_wait_settles_every_reservation(kind):
    async def run():
        blocked = asyncio.Event()

        async def transport(message):
            if message.kind == kind:
                blocked.set()
                await asyncio.Event().wait()

        r = cooperative_fixture(preexisting=False)
        before = r.state
        async with TrinityEngine(r, delivery_hook=transport) as engine:
            engine.submit(cooperative_problem())
            await blocked.wait()
            with pytest.raises(PermissionError):
                await engine.cancel("cooperate", authorizer_id="A")
            result = await engine.cancel("cooperate", authorizer_id="root")
            assert result.status == "cancelled" and engine.reservations == 0
            assert deliveries(engine, "CANCEL")
            if kind == "RESOURCE_REQUEST":
                assert r.state == before and engine.version == 0
        closed(engine)

    asyncio.run(run())


def test_deadline_without_waiting_client_and_explicit_retry_preserve_history():
    async def run():
        blocked = asyncio.Event()

        async def transport(message):
            if message.kind == "CONTRIBUTION" and message.task_id == "first":
                blocked.set()
                await asyncio.Event().wait()

        async with TrinityEngine(registry(), delivery_hook=transport) as engine:
            engine.submit(simple("first", timeout=0.04))
            await blocked.wait()
            await asyncio.wait_for(engine.runs["first"].runner, 1)
            assert engine.progress("first")["status"] == "failed"
            assert "deadline" in (await engine.wait("first")).validation
            with pytest.raises(ValueError):
                engine.submit(simple("first"))
            with pytest.raises(ValueError):
                engine.submit(simple("invalid_retry", retry_of="first"))
            engine.submit(simple("retry", revision=1, retry_of="first"))
            assert (await engine.wait("retry")).value == 3
            assert engine.progress("first")["status"] == "failed"
            assert engine.reservations == 0
        closed(engine)

    asyncio.run(run())


@pytest.mark.parametrize("fault", ["budget", "activation"])
def test_rejected_birth_rolls_back_structure_versions_mailboxes_and_intents(fault):
    async def run():
        r = cooperative_fixture(preexisting=False)
        snapshot = r.state
        initial_count = len(snapshot.modules)

        def reject_new(module):
            if module.startswith("regional-v2:"):
                raise RuntimeError("injected activation failure")

        kwargs = (
            {"activation_validator": reject_new}
            if fault == "activation"
            else {"budget": ExecutionBudget(initial_count, 100, 1024)}
        )
        async with TrinityEngine(r, **kwargs) as engine:
            engine.submit(cooperative_problem())
            result = await engine.wait("cooperate")
            assert result.status == "failed"
            assert (
                r.state == snapshot and engine.version == engine.births == engine.reservations == 0
            )
            assert not engine.growth._intents and not engine.growth._in_use
            assert not any(m.startswith("regional-v2:") for m in engine._queues)
            assert not any(e["kind"] == "RESOURCE_COMMIT" for e in engine.events)
        closed(engine)

    asyncio.run(run())


def test_simultaneous_same_intent_produces_one_birth_per_region():
    async def run():
        async with TrinityEngine(cooperative_fixture(preexisting=False)) as engine:
            for name in ("one", "two"):
                engine.submit(cooperative_problem(name))
            results = await asyncio.gather(engine.wait("one"), engine.wait("two"))
            assert all(r.status == "completed" for r in results)
            assert engine.births == 3
            assert len(engine.structure.births) == 3
            assert engine.reservations == 0
        closed(engine)

    asyncio.run(run())


def test_suspended_conditional_relationship_and_authorized_reactivation():
    async def run():
        async with TrinityEngine(registry()) as engine:
            with pytest.raises(PermissionError):
                engine.configure_relation("p0", "h", "main", authorizer_id="p1")
            engine.configure_relation("p0", "h", "main", authorizer_id="root", mode="suspended")
            engine.submit(simple("suspended", timeout=0.04))
            assert (await engine.wait("suspended")).status == "failed"
            engine.configure_relation(
                "p0", "h", "main", authorizer_id="root", mode="conditional", operators=("sum@1",)
            )
            engine.submit(simple("allowed"))
            assert (await engine.wait("allowed")).value == 3
            engine.submit(simple("blocked", operator="product@1", timeout=0.04))
            assert (await engine.wait("blocked")).status == "failed"
            engine.configure_relation("p0", "h", "main", authorizer_id="root", active=True)
            engine.submit(simple("reactivated"))
            assert (await engine.wait("reactivated")).status == "completed"
        closed(engine)

    asyncio.run(run())


def test_bad_operator_certificate_cannot_complete_and_actor_handles_new_task():
    class Bad(ArithmeticOperators):
        def evaluate(self, operator, values):
            return 999

    async def run():
        async with TrinityEngine(registry(), operators=Bad()) as engine:
            engine.submit(simple("bad"))
            assert (await engine.wait("bad")).status == "failed"
            assert not engine.runs["bad"].operations["op"].certificate
            engine.operators = ArithmeticOperators()
            engine.submit(simple("good"))
            assert (await engine.wait("good")).value == 3
            assert deliveries(engine, "ERROR")
        closed(engine)

    asyncio.run(run())


def test_forged_result_revision_recipient_and_scope_are_rejected_without_effects():
    async def run():
        blocked, release = asyncio.Event(), asyncio.Event()

        async def transport(message):
            if message.kind == "REGIONAL_RESULT" and message.message_id not in forwarded:
                blocked.set()
                await release.wait()

        forwarded = set()
        async with TrinityEngine(registry(), delivery_hook=transport) as engine:
            engine.submit(simple())
            await blocked.wait()
            node = engine.runs["task"].operations["op"]
            cert = node.certificate
            original = engine.message(
                "task",
                "h",
                "p0",
                "main",
                "REGIONAL_RESULT",
                CertifiedResult("op", cert, node.route),
            )
            for changed, answer in (
                (replace(original, revision=1), "stale_revision"),
                (replace(original, sender_id="root"), "unauthorized"),
                (replace(original, world_id="unknown"), "wrong_context"),
                (
                    replace(
                        original,
                        payload=replace(original.payload, certificate=replace(cert, value=999)),
                    ),
                    "invalid_certificate",
                ),
                (
                    replace(
                        original,
                        payload=replace(
                            original.payload, certificate=replace(cert, task_id="other")
                        ),
                    ),
                    "invalid_certificate",
                ),
            ):
                forwarded.add(changed.message_id)
                assert await engine.send(changed) == answer
                assert not node.delivered
            release.set()
            assert (await engine.wait("task")).status == "completed"
            late = engine.message(
                "task", "p0", "h", "main", "CONTRIBUTION", Contribution("op", 0, 1)
            )
            assert await engine.send(late) == "terminal"
        closed(engine)

    asyncio.run(run())


def test_actor_crash_and_pending_budget_failure_leave_no_unsettled_work():
    async def run():
        async with TrinityEngine(registry(), budget=ExecutionBudget(max_pending=1)) as engine:
            engine.submit(simple())
            result = await engine.wait("task")
            assert result.status == "failed" and engine.peak_pending <= 1
        closed(engine)
        blocked = asyncio.Event()

        async def transport(message):
            if message.kind == "CONTRIBUTION":
                blocked.set()
                await asyncio.Event().wait()

        async with TrinityEngine(registry(), delivery_hook=transport) as crashed:
            crashed.submit(simple())
            await blocked.wait()
            crashed._actors["h"].cancel()
            assert (await asyncio.wait_for(crashed.wait("task"), 1)).status == "failed"
        closed(crashed)

    asyncio.run(run())


def test_sixteen_principals_and_every_boundary_to_tier_100():
    async def run():
        async with TrinityEngine(cooperative_fixture(principals=16)) as sixteen:
            sixteen.submit(cooperative_problem())
            assert (await sixteen.wait("cooperate")).value is True
        closed(sixteen)
        r, _ = interior_fixture(100)
        async with TrinityEngine(r) as deep:
            spec = TaskSpec(
                "deep", (Operation("op", "sum@1", (1, 2), "w100"),), "op", "integer", timeout=30
            )
            deep.submit(spec)
            assert (await deep.wait("deep")).value == 3
            reports = deliveries(deep, "WORLD_RESULT") + deliveries(deep, "LOCAL_RESULT")
            assert len(reports) == 100
            assert {deep.structure.module(e["message"]["sender_id"]).tier for e in reports} == set(
                range(1, 101)
            )
            for e in reports:
                m = e["message"]
                assert deep.structure.world(m["world_id"]).envelope_id == m["receiver_id"]
        closed(deep)

    asyncio.run(run())


@pytest.mark.parametrize(
    "operations",
    [
        (Operation("a", "sum@1", (Dependency("a"),)),),
        (Operation("a", "sum@1", (Dependency("b"),)), Operation("b", "sum@1", (Dependency("a"),))),
        (Operation("a", "sum@1", (True,)),),
        (Operation("a", "sum@1", (Dependency("missing"),)),),
    ],
)
def test_invalid_problem_is_rejected_before_execution(operations):
    with pytest.raises(ValueError):
        TaskSpec("bad", operations, "a", "integer")


def test_typed_payload_and_validation_error_do_not_mutate_accepted_state():
    async def run():
        blocked, release = asyncio.Event(), asyncio.Event()

        async def transport(message):
            if message.kind == "CONTRIBUTION" and not message.message_id.startswith("manual"):
                blocked.set()
                await release.wait()

        async with TrinityEngine(registry(), delivery_hook=transport) as engine:
            engine.submit(simple())
            await blocked.wait()
            node = engine.runs["task"].operations["op"]
            before = asdict(node.operation), dict(node.contributions), dict(engine._seen)
            message = engine.message(
                "task",
                "p0",
                "h",
                "main",
                "CONTRIBUTION",
                Assignment("op", 0, 1),
                message_id="manual:wrong",
            )
            assert await engine.send(message) == "invalid_payload"
            assert before == (asdict(node.operation), node.contributions, engine._seen)
            release.set()
            assert (await engine.wait("task")).status == "completed"
        closed(engine)

    asyncio.run(run())


def test_failure_after_provisional_actor_activation_still_rolls_back():
    async def run():
        r = cooperative_fixture(preexisting=False)
        before = r.state
        async with TrinityEngine(r) as engine:
            activate = engine._activate

            def reject_after_start(module_id):
                activate(module_id)
                if module_id.startswith("regional-v2:"):
                    raise RuntimeError("failure after provisional actor creation")

            engine._activate = reject_after_start
            engine.submit(cooperative_problem())
            assert (await engine.wait("cooperate")).status == "failed"
            assert engine.structure == before and not engine.growth._intents
            assert engine.version == engine.reservations == 0
            assert not any(k.startswith("regional-v2:") for k in engine._queues)
        closed(engine)

    asyncio.run(run())


def test_budget_failure_after_local_completion_does_not_fall_back_to_mediation():
    async def run():
        r = cooperative_fixture(preexisting=False)
        for parent in ("A", "B"):
            r.create_pair_child(f"h:{parent}", f"inside:{parent}", (f"{parent}0", f"{parent}1"))
        before = r.state
        async with TrinityEngine(r, budget=ExecutionBudget(len(before.modules))) as engine:
            engine.submit(cooperative_problem())
            assert (await engine.wait("cooperate")).status == "failed"
            nodes = engine.runs["cooperate"].operations
            assert nodes["a"].certificate.value == 3 and nodes["b"].certificate.value == 8
            assert nodes["h"].coordinator is None
            assert engine.structure == before and engine.version == engine.births == 0
        closed(engine)

    asyncio.run(run())


def test_cancelling_waiter_does_not_cancel_task():
    async def run():
        blocked, release, waiting = asyncio.Event(), asyncio.Event(), asyncio.Event()

        async def transport(message):
            if message.kind == "CONTRIBUTION" and message.sender_id == "p0":
                blocked.set()
                await release.wait()

        async with TrinityEngine(registry(), delivery_hook=transport) as engine:
            engine.submit(simple())
            await blocked.wait()

            async def waiter():
                waiting.set()
                return await engine.wait("task")

            client = asyncio.create_task(waiter())
            await waiting.wait()
            client.cancel()
            await asyncio.gather(client, return_exceptions=True)
            assert not engine.runs["task"].future.cancelled()
            release.set()
            assert (await engine.wait("task")).value == 3
        closed(engine)

    asyncio.run(run())


@pytest.mark.parametrize("actor", ["h", "root"])
def test_crash_of_coordinator_or_responsible_envelope_terminates_pending_contract(actor):
    async def run():
        blocked = asyncio.Event()

        async def transport(message):
            if message.kind == "CONTRIBUTION":
                blocked.set()
                await asyncio.Event().wait()

        async with TrinityEngine(registry(), delivery_hook=transport) as engine:
            engine.submit(simple())
            await blocked.wait()
            engine._actors[actor].cancel()
            result = await asyncio.wait_for(engine.wait("task"), 1)
            assert result.status == "failed" and engine.reservations == 0
        closed(engine)

    asyncio.run(run())
