"""SID+CRC acceptance scenarios. Numerical references never enter the scheduler."""

import os
from dataclasses import replace

from .crc import RegionMapping, RelevanceField, Signal, SignalBatch
from .crc.cases import coupled_case
from .crc.research import research_decisions
from .crc_benchmark import run_crc_benchmark, sample_crc
from .protocol_sid import run_sid_protocol
from .sid import DemandState, ExecutionBinding, SidEngine
from .sid.cases import energy_case
from .sid.snapshot import WorkKey

PROTOCOL_ID = "trinity-sid-crc-v0.2"


async def behavior():
    base = await run_sid_protocol(stage="behavior")
    checks = list(base["checks"])
    evidence = {"sid": base["evidence"]}

    def check(name, passed, actual=None):
        checks.append({"name": name, "passed": bool(passed), "actual": actual})

    for policy in ("sid", "fifo", "adaptive", "crc", "graph"):
        case = energy_case()
        async with SidEngine(case.registry, selection_policy=policy) as engine:
            refs = [
                engine.store.source(case.compiled, k, v, authorizer_id="P")
                for k, v in zip(case.keys[:5], (2.0, 3.0, 4.0, 10.0, 0.0), strict=True)
            ]
            results = []
            for changed, value in ((None, None), (1, 4.0), (0, 3.0)):
                if changed is not None:
                    refs[changed] = engine.store.source(
                        case.compiled, case.keys[changed], value, authorizer_id="P"
                    )
                eid = engine.open_epoch(
                    case.compiled, refs, outputs=(case.keys[-1],), bindings=case.bindings
                )
                result = await engine.wait(eid)
                results.append(
                    (
                        result.records[0].value if result.records else None,
                        result.executions,
                        result.reuses,
                    )
                )
            check(
                "CRC/energy/" + policy,
                results == [(89.0, 3, 0), (96.0, 2, 1), (144.0, 3, 0)],
                results,
            )
            check(
                "CRC/capacity/" + policy,
                engine.dispatcher.peak == 1
                and not engine.dispatcher.active
                and not engine.dispatcher.queue,
            )
            check(
                "CRC/terminal-mass/" + policy,
                all(s.total == 0 for s in engine._crc[2].snapshots.values())
                if engine._crc is not None
                else engine._ordering is not None,
            )
            evidence[policy] = {
                "events": engine.events,
                "records": tuple(engine.store.records.values()),
            }
        check("CRC/closed/" + policy, engine.host.live_actors == engine.host.pending == 0)
    work = WorkKey("W", "T", "plan", "e", "op")
    mapping = RegionMapping(("A", "B"), ((work, (("A", 0.25), ("B", 0.75))),), "g")
    field = RelevanceField()
    snapshot = field.update(SignalBatch("e", 1, (Signal(work, 4.0, 1.0, "synthetic"),)), mapping)
    check(
        "CRC-P03/conservation",
        snapshot.total == 4 and dict(snapshot.masses) == {"A": 1.0, "B": 3.0},
    )
    check("CRC-P07/stale", field.update(SignalBatch("e", 0, ()), mapping) is snapshot)
    for coordinated in (False, True):
        registry, compiled, keys = coupled_case(coordinated=coordinated)
        async with SidEngine(registry, selection_policy="crc") as engine:
            refs = tuple(
                engine.store.source(compiled, k, v, authorizer_id="P")
                for k, v in zip(keys[:2], (6.0, 3.0), strict=True)
            )
            eid = engine.open_epoch(
                compiled, refs, outputs=keys[2:], bindings=(ExecutionBinding("xy", "H", "P", "W"),)
            )
            result = await engine.wait(eid)
            check(
                "SID/groups/" + str(coordinated),
                result.state == DemandState.COMPLETED
                and len(result.records) == 2
                and all(
                    abs(r.value - v) < 1e-10
                    for r, v in zip(result.records, (5.0, 4.0), strict=True)
                ),
            )
            check("SID/groups/atomic/" + str(coordinated), len(engine.store.acceptances) == 1)
            evidence["group-" + str(coordinated)] = {"events": engine.events, "result": result}
    for capacity in (c for c in (1, 2, 4) if c <= (os.cpu_count() or 1)):
        row = await sample_crc(
            family="poisson",
            size=3,
            shape="private-worlds",
            capacity=capacity,
            model="crc",
            repetition=0,
        )
        check("CRC-P05/private-world-cpu/" + str(capacity), row["passed"], row)
    return {"passed": all(c["passed"] for c in checks), "checks": checks, "evidence": evidence}


async def adaptation_behavior():
    from .crc.adaptation import AdaptationController, AdaptationEstimate, AdaptationRequest
    from .crc.mapping import RegionMapper
    from .geometry import Sphere
    from .sid.types import digest

    case = energy_case()
    controller = AdaptationController(validations=("separate-pilot",))
    checks = []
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
        estimate = AdaptationEstimate(
            "H", "capacity", 0, 10.0, 1.0, 1.0, 1.0, "separate-pilot", "capacity"
        )
        request = AdaptationRequest(
            estimate,
            "W",
            ("A", "B"),
            "new-capacity",
            "P",
            Sphere("new-capacity", (0.0, 0.0, 0.0), 0.2),
        )
        checks.append(
            {
                "name": "CRC-P09/two-observations",
                "passed": controller.propose(snapshot, field, (request,)) is None,
            }
        )
        request = replace(request, estimate=replace(estimate, checkpoint=1))
        proposed = controller.propose(snapshot, field, (request,))
        before = case.registry.state

        def fail(_):
            raise RuntimeError("injected activation failure")

        try:
            await controller.apply(
                proposed,
                snapshot=snapshot,
                growth=engine.routes.growth,
                authorizer_id="P",
                activate=fail,
                validate=lambda: engine._admit_after_compute(engine.runs[eid]),
                rollback_activation=lambda: None,
            )
            rolled_back = False
        except RuntimeError:
            rolled_back = case.registry.state == before and not engine.routes.growth._in_use
        checks.append({"name": "CRC-P09/rollback", "passed": rolled_back})
        activated = []
        module = await controller.apply(
            proposed,
            snapshot=snapshot,
            growth=engine.routes.growth,
            authorizer_id="P",
            activate=activated.append,
            validate=lambda: engine._admit_after_compute(engine.runs[eid]),
            rollback_activation=lambda: activated.clear(),
        )
        checks.append({"name": "CRC-P09/explicit-activation", "passed": activated == [module.id]})
        await engine.routes.growth.release(
            "W",
            ("A", "B"),
            purpose="crc:" + digest(("H", "capacity", "capacity")),
            authorizer_id="P",
        )
        result = await engine.wait(eid)
        checks.append({"name": "CRC-P09/result", "passed": result.records[0].value == 89.0})
    return {
        "passed": all(c["passed"] for c in checks),
        "checks": checks,
        "note": "Synthetic validated-cost fixture tests admission, not adaptation profitability. "
        "Native Poisson fixed/full/selective controls remain in the full regression.",
        "events": engine.events,
    }


async def run_crc_protocol(
    *, stage="behavior", sizes=(16, 64, 256), numeric_sizes=(3, 5, 7), repetitions=30, sink=None
):
    if stage not in {"behavior", "benchmark", "adaptation", "all"}:
        raise ValueError("unknown CRC stage")
    semantic = await behavior()
    benchmark = None
    adaptation = None
    if stage in {"benchmark", "all"}:
        benchmark = await run_crc_benchmark(
            sizes=tuple(sizes),
            numeric_sizes=tuple(numeric_sizes),
            repetitions=repetitions,
            sink=sink,
        )
    if stage in {"adaptation", "all"}:
        adaptation = await adaptation_behavior()
    passed = (
        semantic["passed"]
        and (benchmark is None or benchmark["passed"])
        and (adaptation is None or adaptation["passed"])
    )
    return {
        "protocol_id": PROTOCOL_ID,
        "stage": stage,
        "passed": passed,
        "semantic": semantic,
        "benchmark": benchmark,
        "adaptation": adaptation,
        "research": research_decisions(),
        "advantage_observed": None,
        "default_policy_changed": False,
    }
