import asyncio
from dataclasses import replace

from trinity.sid import DemandState, SidEngine
from trinity.sid.cases import energy_case


def test_world_sender_receiver_and_revision_checks_do_not_accept_forged_payloads():
    async def run():
        case = energy_case()
        engine = SidEngine(case.registry)
        decisions = []

        async def inspect(message):
            if message.kind == "LOCAL_RESULT" and message.payload.operation_id == "K":
                changes = (
                    {"message_id": "wrong-world", "world_id": "other"},
                    {"message_id": "wrong-plan", "plan_digest": "other"},
                    {"message_id": "wrong-sender", "sender_id": "B"},
                    {
                        "message_id": "wrong-attempt",
                        "payload": replace(message.payload, attempt_id="old"),
                    },
                )
                for change in changes:
                    decisions.append(await engine.host.send(replace(message, **change)))
                assert len(engine.store.records) == 5 or case.keys[
                    -3
                ] not in engine.store.satisfied(message.epoch_id)

        engine.delivery_hook = inspect
        async with engine:
            refs = [
                engine.store.source(case.compiled, key, value, authorizer_id="P")
                for key, value in zip(case.keys[:5], (2.0, 3.0, 4.0, 10.0, 0.0), strict=True)
            ]
            eid = engine.open_epoch(
                case.compiled, refs, outputs=(case.keys[-1],), bindings=case.bindings
            )
            result = await engine.wait(eid)
            assert result.state == DemandState.COMPLETED
            assert all(decision.startswith("rejected:") for decision in decisions)
            assert len(decisions) == 4
            assert len(engine.store.acceptances) == 3

    asyncio.run(run())
