import asyncio
from dataclasses import replace

import pytest

from trinity.crc import RelevanceField, SignalBatch
from trinity.crc.adaptation import AdaptationController, AdaptationEstimate, AdaptationRequest
from trinity.crc.mapping import RegionMapper
from trinity.geometry import Sphere
from trinity.sid import SidEngine
from trinity.sid.cases import energy_case


def test_two_observations_required_and_activation_failure_rolls_back():
    async def run():
        case = energy_case()
        async with SidEngine(case.registry, selection_policy="crc") as engine:
            refs = tuple(
                engine.store.source(case.compiled, k, v, authorizer_id="P")
                for k, v in zip(case.keys[:5], (2.0, 3.0, 4.0, 10.0, 0.0), strict=True)
            )
            eid = engine.open_epoch(
                case.compiled, refs, outputs=(case.keys[-1],), bindings=case.bindings
            )
            snapshot = engine.snapshot(eid)
            mapping = RegionMapper().compile(case.compiled, case.registry.state, snapshot=snapshot)
            field = RelevanceField().update(SignalBatch(eid, 1, ()), mapping)
            controller = AdaptationController(validations=("pilot-separate",))
            estimate = AdaptationEstimate(
                "H", "extra-capacity", 0, 10.0, 1.0, 1.0, 1.0, "pilot-separate", "capacity"
            )
            request = AdaptationRequest(
                estimate, "W", ("A", "B"), "new", "P", Sphere("new", (0.0, 0.0, 0.0), 0.2)
            )
            assert controller.propose(snapshot, field, (request,)) is None
            with pytest.raises(ValueError, match="unvalidated"):
                await controller.apply(
                    request,
                    snapshot=snapshot,
                    growth=engine.routes.growth,
                    authorizer_id="P",
                    activate=lambda _: None,
                    validate=lambda: engine._admit_after_compute(engine.runs[eid]),
                    rollback_activation=lambda: None,
                )
            request = replace(request, estimate=replace(estimate, checkpoint=1))
            assert controller.propose(snapshot, field, (request,)) == request
            before = case.registry.state

            def fail(_):
                raise RuntimeError("activation failure")

            with pytest.raises(RuntimeError, match="activation failure"):
                await controller.apply(
                    request,
                    snapshot=snapshot,
                    growth=engine.routes.growth,
                    authorizer_id="P",
                    activate=fail,
                    validate=lambda: engine._admit_after_compute(engine.runs[eid]),
                    rollback_activation=lambda: None,
                )
            assert case.registry.state == before
            assert not engine.routes.growth._in_use
            module = await controller.apply(
                request,
                snapshot=snapshot,
                growth=engine.routes.growth,
                authorizer_id="P",
                activate=lambda _: None,
                validate=lambda: engine._admit_after_compute(engine.runs[eid]),
                rollback_activation=lambda: None,
            )
            assert module.id == "new"
            with pytest.raises(ValueError, match="obsolete"):
                await controller.apply(
                    request,
                    snapshot=snapshot,
                    growth=engine.routes.growth,
                    authorizer_id="P",
                    activate=lambda _: None,
                    validate=lambda: engine._admit_after_compute(engine.runs[eid]),
                    rollback_activation=lambda: None,
                )
            # Capacity reservation is explicitly owned by the adaptation caller.
            from trinity.sid.types import digest

            await engine.routes.growth.release(
                "W",
                ("A", "B"),
                purpose="crc:" + digest(("H", "extra-capacity", "capacity")),
                authorizer_id="P",
            )
            assert (await engine.wait(eid)).records[0].value == 89.0

    asyncio.run(run())


def test_engine_adaptation_revalidates_epoch_and_rolls_back_partly_activated_actor():
    async def run():
        case = energy_case()
        async with SidEngine(case.registry, selection_policy="crc") as engine:
            refs = tuple(
                engine.store.source(case.compiled, k, v, authorizer_id="P")
                for k, v in zip(case.keys[:5], (2.0, 3.0, 4.0, 10.0, 0.0), strict=True)
            )
            eid = engine.open_epoch(
                case.compiled, refs, outputs=(case.keys[-1],), bindings=case.bindings
            )
            snapshot = engine.snapshot(eid)
            mapping = RegionMapper().compile(case.compiled, case.registry.state, snapshot=snapshot)
            field = RelevanceField().update(SignalBatch(eid, 1, ()), mapping)
            controller = AdaptationController(validations=("pilot",))
            estimate = AdaptationEstimate(
                "H", "capacity", 0, 10.0, 1.0, 1.0, 1.0, "pilot", "capacity"
            )
            request = AdaptationRequest(
                estimate, "W", ("A", "B"), "extra", "P", Sphere("extra", (0.0, 0.0, 0.0), 0.2)
            )
            controller.propose(snapshot, field, (request,))
            request = replace(request, estimate=replace(estimate, checkpoint=1))
            controller.propose(snapshot, field, (request,))
            before = case.registry.state

            def partially_activate(module):
                engine._activate(module)
                raise RuntimeError("partial activation")

            with pytest.raises(RuntimeError, match="partial activation"):
                await engine.apply_adaptation(
                    controller,
                    request,
                    epoch_id=eid,
                    authorizer_id="P",
                    activate=partially_activate,
                )
            assert case.registry.state == before and "extra" not in engine.host.actors
            assert not engine.routes.growth._in_use
            await engine.wait(eid)
            with pytest.raises(ValueError, match="inactive"):
                await engine.apply_adaptation(controller, request, epoch_id=eid, authorizer_id="P")
            assert case.registry.state == before

    asyncio.run(run())
