import asyncio
from dataclasses import replace

import pytest

from trinity.growth import GrowthBudget, GrowthManager
from trinity.sid import DemandState, Routes, SidEngine
from trinity.sid.cases import energy_case
from trinity.sid.routes import BlockedRoute


def test_strict_peers_geometry_and_envelopes():
    case = energy_case()
    before = case.registry.state
    routes = Routes(case.registry)
    assert routes.path("A", "H") == (("A", "H", "W"),)
    assert routes.path("H", "P") == (("H", "P", "W"),)
    with pytest.raises(BlockedRoute, match="regional daughter"):
        routes.path("A", "B")
    assert case.registry.state == before


def test_growth_activation_failure_rolls_back_structure_and_intents():
    case = energy_case(create_h=True)
    routes = Routes(case.registry)
    before = case.registry.state

    def activate(module):
        if module == "H":
            raise RuntimeError("injected activation failure")

    with pytest.raises(RuntimeError, match="injected"):
        routes.prepare(case.compiled, case.bindings, activate)
    assert case.registry.state == before
    assert routes.growth._intents == routes.growth._in_use == {}


def test_missing_route_waits_until_independent_deadline():
    async def run():
        case = energy_case(create_h=True)
        bindings = (*case.bindings[:2], replace(case.bindings[2], parents=(), candidate=None))
        engine = SidEngine(case.registry)
        async with engine:
            refs = [
                engine.store.source(case.compiled, k, v, authorizer_id="P")
                for k, v in zip(case.keys[:5], (2.0, 3.0, 4.0, 10.0, 0.0), strict=True)
            ]
            eid = engine.open_epoch(
                case.compiled, refs, outputs=(case.keys[-1],), bindings=bindings, timeout=1.0
            )
            # The epoch timer owns expiry, even without a waiting client.
            await engine.runs[eid].runner
            assert engine.progress(eid)["reason"] == "DEADLINE"
            assert (await engine.wait(eid)).state == DemandState.FAILED
            assert any(
                e["kind"] == "WAITING" and "BLOCKED_ROUTE" in e["reason"] for e in engine.events
            )
        assert engine.host.pending == engine.host.live_actors == 0

    asyncio.run(run())


def test_growth_budget_and_existing_capacity():
    case = energy_case(create_h=True)
    growth = GrowthManager(case.registry, GrowthBudget(max_modules=3))
    routes = Routes(case.registry, growth=growth)
    before = case.registry.state
    with pytest.raises(ValueError, match="budget"):
        routes.prepare(case.compiled, case.bindings, lambda _: None)
    assert case.registry.state == before
