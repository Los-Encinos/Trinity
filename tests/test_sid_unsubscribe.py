import asyncio

from trinity.sid import DemandState, SidEngine
from trinity.sid.cases import energy_case


def test_withdrawal_preserves_history_and_other_branch():
    async def run():
        case = energy_case()
        before = case.registry.state
        engine = SidEngine(case.registry)
        blocked = asyncio.Event()

        event = engine._event

        def hook(kind, **fields):
            result = event(kind, **fields)
            if kind == "WAITING" and "SUSPENDED_RELATION" in fields.get("reason", ""):
                blocked.set()
            return result

        engine._event = hook
        async with engine:
            refs = [
                engine.store.source(case.compiled, k, v, authorizer_id="P")
                for k, v in zip(case.keys[:5], (2.0, 3.0, 4.0, 10.0, 0.0), strict=True)
            ]
            engine.suspend("A", "H", authorizer_id="A")
            eid = engine.open_epoch(
                case.compiled, refs, outputs=(case.keys[-1],), bindings=case.bindings
            )
            await blocked.wait()
            assert case.keys[-3] in engine.store.satisfied(eid)
            assert case.keys[-2] in engine.store.satisfied(eid)
            assert case.keys[-1] not in engine.store.satisfied(eid)
            assert ("B", "H") not in engine.routes.suspended
            accepted = tuple(engine.store.records.values())
            engine.resume("A", "H", authorizer_id="A")
            result = await engine.wait(eid)
            assert result.state == DemandState.COMPLETED, result.reason
            assert result.records[0].value == 89.0
            assert all(engine.store.get(r.ref) == r for r in accepted)
            engine.suspend("A", "H", authorizer_id="A")
            assert engine.store.get(result.records[0].ref) == result.records[0]
        assert case.registry.state == before

    asyncio.run(run())
