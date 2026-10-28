import asyncio
from dataclasses import replace

import pytest

from trinity.sid import DemandState, SidEngine
from trinity.sid.cases import energy_case, energy_reference


async def energy_epochs(*, collision=False, create_h=False):
    from trinity.sid import SidStore

    case = energy_case(create_h=create_h)
    store = SidStore(index_hash=(lambda _: "collision")) if collision else SidStore()
    engine = SidEngine(case.registry, store=store)
    values = [2.0, 3.0, 4.0, 10.0, 0.0]
    manifest = [
        store.source(case.compiled, key, val, authorizer_id="P")
        for key, val in zip(case.keys[:5], values, strict=True)
    ]
    results = []
    async with engine:
        for i, (slot, value) in enumerate(((None, None), (1, 4.0), (0, 3.0), (4, 7.0))):
            if slot is not None:
                values[slot] = value
                manifest[slot] = store.source(
                    case.compiled, case.keys[slot], value, authorizer_id="P"
                )
            eid = engine.open_epoch(
                case.compiled, manifest, outputs=case.keys[-3:], bindings=case.bindings
            )
            result = await engine.wait(eid)
            assert result.state == DemandState.COMPLETED, result.reason
            assert tuple(r.value for r in result.records) == energy_reference(*values[:4])
            assert result.executions == (3, 2, 3, 0)[i]
            assert result.reuses == (0, 1, 0, 3)[i]
            results.append(result)
        assert results[0].records[1].ref == results[1].records[1].ref
        assert results[2].records == results[3].records
        assert results[2].records[1].ref != results[1].records[1].ref
    assert engine.host.live_actors == engine.host.pending == 0
    assert all(
        not r.workers and r.runner.done() and r.timer.cancelled() for r in engine.runs.values()
    )
    return case, engine, results


def test_incremental_energy_and_collision_candidates():
    asyncio.run(energy_epochs(collision=True))


def test_transactional_growth_energy():
    case, engine, _ = asyncio.run(energy_epochs(create_h=True))
    assert case.registry.state.module("H").generation == 1
    assert len(case.registry.state.births) == 1
    deliveries = [e["message"] for e in engine.events if e["kind"] == "DELIVERY"]
    assert any(m.sender_id == "A" and m.receiver_id == "H" for m in deliveries)
    assert any(m.sender_id == "B" and m.receiver_id == "H" for m in deliveries)
    assert any(m.sender_id == "H" and m.receiver_id == "P" for m in deliveries)


def test_cancel_and_late_delivery_with_barriers():
    async def run():
        case = energy_case()
        entered, release = asyncio.Event(), asyncio.Event()
        held = []

        async def hook(message):
            if message.kind == "LOCAL_RESULT":
                held.append(message)
                entered.set()
                await release.wait()

        engine = SidEngine(case.registry, delivery_hook=hook)
        async with engine:
            refs = [
                engine.store.source(case.compiled, k, v, authorizer_id="P")
                for k, v in zip(case.keys[:5], (2.0, 3.0, 4.0, 10.0, 0.0), strict=True)
            ]
            eid = engine.open_epoch(
                case.compiled, refs, outputs=(case.keys[-1],), bindings=case.bindings
            )
            await entered.wait()
            result = await engine.cancel(eid, authorizer_id="P")
            assert result.state == DemandState.CANCELLED
            release.set()
            assert "inactive epoch" in await engine.send(held[0])
            assert len(engine.store.records) == 5

    asyncio.run(run())


def test_duplicate_new_id_and_message_collision():
    async def run():
        case = energy_case()
        engine = SidEngine(case.registry)
        seen = []

        async def hook(message):
            if message.kind == "REGIONAL_RESULT" and message.payload.operation_id == "K":
                original = next(
                    e["message"]
                    for e in engine.events
                    if e["kind"] == "DELIVERY"
                    and e["message"].kind == "LOCAL_RESULT"
                    and e["message"].payload.operation_id == "K"
                )
                duplicate = replace(original, message_id="new-semantic-id")
                seen.append(await engine.host.send(duplicate))
                seen.append(
                    await engine.host.send(
                        replace(duplicate, payload=replace(duplicate.payload, values=(999.0,)))
                    )
                )

        engine.delivery_hook = hook
        async with engine:
            refs = [
                engine.store.source(case.compiled, k, v, authorizer_id="P")
                for k, v in zip(case.keys[:5], (2.0, 3.0, 4.0, 10.0, 0.0), strict=True)
            ]
            eid = engine.open_epoch(
                case.compiled, refs, outputs=(case.keys[-1],), bindings=case.bindings
            )
            result = await engine.wait(eid)
            assert result.state == DemandState.COMPLETED
            assert len(engine.store.acceptances) == 3
            assert seen[0] == "accepted"
            assert "collision" in seen[1]
            original = next(
                event["message"]
                for event in engine.events
                if event["kind"] == "DELIVERY" and event["message"].kind == "LOCAL_RESULT"
            )
            count = len(engine.store.records)
            assert (
                await engine.send(replace(original, message_id="after-close-duplicate"))
                == "accepted"
            )
            assert len(engine.store.records) == count

    asyncio.run(run())


@pytest.mark.parametrize("mode", ["slow", "suspended"])
def test_ready_consumer_does_not_wait_for_independent_slow_operator(mode):
    from trinity.sid import (
        Derivation,
        ExecutionBinding,
        VariableDefinition,
        VariableKey,
        compile_plan,
    )
    from trinity.sid.operators import ENERGY

    async def run():
        case = energy_case()
        fast = VariableKey("W", "energy", "fast")
        plan = replace(
            case.compiled.plan,
            variables=(
                *case.compiled.plan.variables,
                VariableDefinition(fast, "P", unit=ENERGY, role="derived"),
            ),
            derivations=(
                *case.compiled.plan.derivations,
                Derivation("fast", "sum-energy", (case.keys[-3], case.keys[-3]), (fast,)),
            ),
        )
        compiled = compile_plan(plan, case.compiled.operators)
        release, fast_published = asyncio.Event(), asyncio.Event()

        async def hook(message):
            if (
                mode == "slow"
                and message.kind == "LOCAL_RESULT"
                and message.payload.operation_id == "U"
            ):
                await release.wait()
            if message.kind == "REGIONAL_RESULT" and message.payload.operation_id == "fast":
                fast_published.set()

        engine = SidEngine(case.registry, delivery_hook=hook)
        async with engine:
            if mode == "suspended":
                engine.suspend("B", "P", authorizer_id="B")
            refs = [
                engine.store.source(compiled, key, value, authorizer_id="P")
                for key, value in zip(case.keys[:5], (2.0, 3.0, 4.0, 10.0, 0.0), strict=True)
            ]
            eid = engine.open_epoch(
                compiled,
                refs,
                outputs=(fast, case.keys[-2]),
                bindings=(*case.bindings, ExecutionBinding("fast", "A", "P", "W")),
            )
            try:
                await asyncio.wait_for(fast_published.wait(), 2)
                assert (case.keys[-2] in engine.store.satisfied(eid)) == (mode == "suspended")
                assert not engine.runs[eid].future.done()
            finally:
                release.set()
                if mode == "suspended":
                    engine.resume("B", "P", authorizer_id="B")
            result = await engine.wait(eid)
            assert result.state == DemandState.COMPLETED
            assert tuple(r.value for r in result.records) == (18.0, 80.0)
            assert result.executions == 3 and result.reuses == 0

    asyncio.run(run())


def test_unused_missing_route_does_not_block_subgraph_and_new_demand_runs():
    async def run():
        case = energy_case(create_h=True)
        engine = SidEngine(case.registry)
        async with engine:
            refs = [
                engine.store.source(case.compiled, key, value, authorizer_id="P")
                for key, value in zip(case.keys[:5], (2.0, 3.0, 4.0, 10.0, 0.0), strict=True)
            ]
            eid = engine.open_epoch(
                case.compiled, refs, outputs=(case.keys[-3],), bindings=case.bindings
            )
            first = await engine.wait(eid)
            assert first.executions == 1 and first.state == DemandState.COMPLETED
            assert all(module.id != "H" for module in case.registry.state.modules)
            next_id = engine.open_epoch(
                case.compiled, refs, outputs=(case.keys[-1],), bindings=case.bindings
            )
            result = await engine.wait(next_id)
            assert result.executions == 2 and result.reuses == 1
            assert result.records[0].value == 89.0

    asyncio.run(run())
