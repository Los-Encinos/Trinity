"""Observable SID-01..SID-10 scenarios. References remain outside SidEngine."""

import asyncio
from dataclasses import replace

from .sid import DemandState, SidEngine, SidStore, compile_plan
from .sid.cases import energy_case, energy_reference, recursive_energy
from .sid.routes import BlockedRoute
from .structure import verify_structure

PROTOCOL_ID = "trinity-sid-v0.1"
SOURCES = (
    "references/Trinity_Sistema_Inteligente_Dependencias_v0.1.md",
    "docs/Trinity_Plan_Implementacion_Fisica_SID_v0_1.md",
    "docs/Trinity_Protocolo_SID_v0_1.md",
    "experiments/sid_v0_1.md",
)
PROPOSAL_SHA256 = "f8eefe65e314eedc23eeab20c44632f366756bb7b2bcc3685b256c938a10b5c7"


async def run_sid_protocol(
    *, stage="behavior", sizes=(16, 64, 256), repetitions=30, sample_sink=None
):
    if stage not in {"behavior", "all"}:
        raise ValueError("unknown SID stage")
    checks, evidence, errors = [], {}, []

    def check(name, passed, actual=None):
        checks.append({"name": name, "passed": bool(passed), "actual": actual})

    def closed(name, engine):
        check(
            name,
            engine.host.pending == engine.host.live_actors == 0
            and all(
                r.runner.done() and not r.workers and r.timer.cancelled()
                for r in engine.runs.values()
            )
            and not engine.routes.growth._in_use,
        )

    case = energy_case(create_h=True)
    cyclic = replace(
        case.compiled.plan,
        derivations=(
            *case.compiled.plan.derivations[:2],
            replace(case.compiled.plan.derivations[2], inputs=(case.keys[-1], case.keys[-2])),
        ),
    )
    try:
        compile_plan(cyclic, case.compiled.operators)
        rejected = False
    except ValueError:
        rejected = True
    check("SID-08/instantaneous-cycle-rejected", rejected)
    try:
        compile_plan(
            replace(
                case.compiled.plan,
                derivations=(
                    *case.compiled.plan.derivations,
                    replace(case.compiled.plan.derivations[0], operation_id="duplicate"),
                ),
            ),
            case.compiled.operators,
        )
        rejected = False
    except ValueError:
        rejected = True
    check("SID-02/duplicate-producer-rejected", rejected)
    store = SidStore(index_hash=lambda _: "forced-collision")
    engine = SidEngine(case.registry, store=store)
    duplicate_decisions = []

    async def duplicates(message):
        if (
            message.kind == "REGIONAL_RESULT"
            and message.payload.operation_id == "K"
            and not duplicate_decisions
        ):
            original = next(
                event["message"]
                for event in engine.events
                if event["kind"] == "DELIVERY"
                and event["message"].kind == "LOCAL_RESULT"
                and event["message"].payload.operation_id == "K"
            )
            duplicate = replace(original, message_id="sid-protocol-duplicate")
            duplicate_decisions.append(await engine.host.send(duplicate))
            conflicting = replace(duplicate, payload=replace(duplicate.payload, values=(999.0,)))
            duplicate_decisions.append(await engine.host.send(conflicting))

    engine.delivery_hook = duplicates
    values = [2.0, 3.0, 4.0, 10.0, 0.0]
    manifest = [
        store.source(case.compiled, k, v, authorizer_id="P")
        for k, v in zip(case.keys[:5], values, strict=True)
    ]
    results = []
    async with engine:
        for i, (slot, value) in enumerate(((None, None), (1, 4.0), (0, 3.0), (4, 9.0))):
            if slot is not None:
                values[slot] = value
                manifest[slot] = store.source(
                    case.compiled, case.keys[slot], value, authorizer_id="P"
                )
            eid = engine.open_epoch(
                case.compiled, manifest, outputs=case.keys[-3:], bindings=case.bindings
            )
            result = await engine.wait(eid)
            results.append(result)
            check(
                f"SID-04/e{i + 1}/value",
                result.state == DemandState.COMPLETED
                and tuple(r.value for r in result.records) == energy_reference(*values[:4]),
            )
            check(f"SID-09/e{i + 1}/work", result.executions == (3, 2, 3, 0)[i], result.executions)
        check("SID-09/U-reference-reused", results[0].records[1].ref == results[1].records[1].ref)
        check(
            "SID-04/mass-invalidates-both",
            results[1].records[0].ref != results[2].records[0].ref
            and results[1].records[1].ref != results[2].records[1].ref,
        )
        check("SID-05/regional-birth", case.registry.state.module("H").generation == 1)
        check(
            "SID-03/semantic-duplicate-and-collision",
            duplicate_decisions[0] == "accepted" and "collision" in duplicate_decisions[1],
        )
    closed("SID-10/energy-closed", engine)
    evidence["energy"] = {
        "events": engine.events,
        "records": tuple(store.records.values()),
        "acceptances": tuple(store.acceptances.values()),
        "results": results,
        "structure": case.registry.state,
    }

    recursive_case = energy_case()
    recursive_engine = SidEngine(recursive_case.registry)
    previous = recursive_case.registry.state
    async with recursive_engine:
        inner, outer = await recursive_energy(recursive_engine, recursive_case)
        check(
            "SID-01/local-import-identity",
            any(
                r.origin is not None and r.ref.key != r.origin.key
                for r in recursive_engine.store.records.values()
            ),
        )
        check(
            "SID-06/tier2-energy",
            inner.state == outer.state == DemandState.COMPLETED and outer.records[0].value == 89.0,
        )
        try:
            recursive_engine.routes.path("A-worker", "H")
            blocked = False
        except BlockedRoute:
            blocked = True
        check("SID-06/direct-tier2-rejected", blocked)
        check(
            "SID-07/genealogy-preserved",
            verify_structure(recursive_case.registry.state, previous=previous).passed,
        )
    closed("SID-10/recursive-closed", recursive_engine)
    evidence["recursive"] = {
        "events": recursive_engine.events,
        "records": tuple(recursive_engine.store.records.values()),
        "acceptances": tuple(recursive_engine.store.acceptances.values()),
    }

    # Barrier-controlled cancellation and a late result, with no scheduling sleeps.
    cancel_case = energy_case()
    entered, release = asyncio.Event(), asyncio.Event()
    held = []

    async def barrier(message):
        if message.kind == "LOCAL_RESULT":
            held.append(message)
            entered.set()
            await release.wait()

    cancelled = SidEngine(cancel_case.registry, delivery_hook=barrier)
    async with cancelled:
        refs = tuple(
            cancelled.store.source(cancel_case.compiled, key, value, authorizer_id="P")
            for key, value in zip(cancel_case.keys[:5], (2.0, 3.0, 4.0, 10.0, 0.0), strict=True)
        )
        eid = cancelled.open_epoch(
            cancel_case.compiled,
            refs,
            outputs=(cancel_case.keys[-1],),
            bindings=cancel_case.bindings,
        )
        await entered.wait()
        result = await cancelled.cancel(eid, authorizer_id="P")
        release.set()
        late = await cancelled.send(held[0])
        check(
            "SID-03/late-publication-rejected",
            result.state == DemandState.CANCELLED
            and "inactive epoch" in late
            and len(cancelled.store.records) == 5,
        )
    closed("SID-10/cancel-closed", cancelled)
    evidence["cancel"] = {"events": cancelled.events}

    # Missing regional route expires on its own, even with no wait() client.
    blocked_case = energy_case(create_h=True)
    blocked_engine = SidEngine(blocked_case.registry)
    async with blocked_engine:
        refs = tuple(
            blocked_engine.store.source(blocked_case.compiled, key, value, authorizer_id="P")
            for key, value in zip(blocked_case.keys[:5], (2.0, 3.0, 4.0, 10.0, 0.0), strict=True)
        )
        bindings = (
            *blocked_case.bindings[:2],
            replace(blocked_case.bindings[2], parents=(), candidate=None),
        )
        eid = blocked_engine.open_epoch(
            blocked_case.compiled,
            refs,
            outputs=(blocked_case.keys[-1],),
            bindings=bindings,
            timeout=1.0,
        )
        await blocked_engine.runs[eid].runner
        check(
            "SID-05/blocked-route-deadline",
            blocked_engine.progress(eid)["reason"] == "DEADLINE"
            and any(
                e["kind"] == "WAITING" and "BLOCKED_ROUTE" in e["reason"]
                for e in blocked_engine.events
            ),
        )
    closed("SID-10/blocked-closed", blocked_engine)
    evidence["blocked"] = {"events": blocked_engine.events}
    benchmark = None
    if stage == "all":
        from .sid_benchmark import run_sid_benchmark

        benchmark = await run_sid_benchmark(sizes=sizes, repetitions=repetitions, sink=sample_sink)
        check("P7/equivalent-comparators", benchmark["passed"])
    failed = [c["name"] for c in checks if not c["passed"]]
    return {
        "protocol_id": PROTOCOL_ID,
        "stage": stage,
        "passed": not failed and not errors,
        "checks": checks,
        "failed_checks": failed,
        "errors": errors,
        "evidence": evidence,
        "benchmark": benchmark,
        "limitations": [
            "Single process, finite scalar values, deterministic pure DAG operators.",
            "Local transport only; no durability or learned scheduling.",
            "Python allocation peaks are not RSS; no performance advantage assumed.",
        ],
    }
