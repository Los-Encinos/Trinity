import asyncio

import pytest

from trinity.sid import DemandState, SidEngine, SidStore
from trinity.sid.cases import energy_case


@pytest.mark.parametrize("budget", ["operations", "events", "event_bytes", "pending", "values"])
def test_budget_exhaustion_closes_without_leaks(budget):
    async def run():
        case = energy_case()
        kwargs = (
            {"max_events": 2}
            if budget == "events"
            else {"max_event_bytes": 8}
            if budget == "event_bytes"
            else {"max_pending": 1}
            if budget == "pending"
            else {}
        )
        store = SidStore(max_records=5) if budget == "values" else SidStore()
        engine = SidEngine(case.registry, store=store, **kwargs)
        async with engine:
            refs = [
                store.source(case.compiled, key, value, authorizer_id="P")
                for key, value in zip(case.keys[:5], (2.0, 3.0, 4.0, 10.0, 0.0), strict=True)
            ]
            eid = engine.open_epoch(
                case.compiled,
                refs,
                outputs=(case.keys[-1],),
                bindings=case.bindings,
                max_operations=0 if budget == "operations" else 100,
            )
            result = await engine.wait(eid)
            assert result.state == DemandState.FAILED, result
            assert "budget" in result.reason.lower()
        assert engine.host.pending == engine.host.live_actors == 0
        assert all(not r.workers for r in engine.runs.values())

    asyncio.run(run())


def test_activation_failure_rolls_back_actors_and_growth():
    async def run():
        case = energy_case(create_h=True)
        before = case.registry.state
        existing_actors = set()

        def fail(module):
            if module == "H":
                existing_actors.update(engine.host.actors)
                raise RuntimeError("activation failure")

        engine = SidEngine(case.registry, activation_validator=fail)
        async with engine:
            refs = [
                engine.store.source(case.compiled, key, value, authorizer_id="P")
                for key, value in zip(case.keys[:5], (2.0, 3.0, 4.0, 10.0, 0.0), strict=True)
            ]
            eid = engine.open_epoch(
                case.compiled, refs, outputs=(case.keys[-1],), bindings=case.bindings
            )
            result = await engine.wait(eid)
            assert result.state == DemandState.FAILED and "activation failure" in result.reason
            assert set(engine.host.actors) == existing_actors
            assert "H" not in engine.host.actors
            assert case.keys[-3] in engine.store.satisfied(eid)
            assert case.keys[-2] in engine.store.satisfied(eid)
            assert not engine.routes.growth._intents and not engine.routes.growth._in_use
            assert case.registry.state == before
        assert engine.host.live_actors == 0

    asyncio.run(run())
