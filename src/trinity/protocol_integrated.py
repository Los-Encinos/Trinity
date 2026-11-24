"""v0.2 integration protocol with replayable fault and transport evidence."""

import asyncio
import random
from dataclasses import asdict, replace

from ._verification import _Checks
from .architecture_cases import interior_fixture, regional_structure
from .engine import TrinityEngine
from .integrated_benchmark import engine_evidence, run_flow_benchmark
from .integrated_cases import cooperative_fixture, cooperative_problem, independent_oracle
from .protocol_architecture import SOURCES as LEGACY_SOURCES
from .protocol_architecture import run_architecture_protocol
from .structure import StructuralRegistry, verify_structure
from .task_spec import (
    PAYLOADS,
    ArithmeticOperators,
    Assignment,
    CertifiedResult,
    Contribution,
    ExecutionBudget,
    Operation,
    TaskSpec,
    Unsubscribe,
)

PROTOCOL_ID = "trinity-architecture-v0.2"
SOURCES = (
    *LEGACY_SOURCES,
    "docs/Trinity_Protocolo_Arquitectura_v0_2.md",
    "docs/Trinity_Matriz_Trazabilidad_v0_2.md",
    "experiments/architecture_flow_v0_2.md",
)


def _simple(name, *, values=(1, 2), operator="sum@1", **kwargs):
    return TaskSpec(name, (Operation("op", operator, values),), "op", "integer", **kwargs)


def _registry(count=2):
    return StructuralRegistry.from_snapshot(regional_structure(count))


def _deliveries(engine, kind=None):
    return [
        e
        for e in engine.events
        if e["kind"] == "DELIVERY" and (kind is None or e["message"]["kind"] == kind)
    ]


def _closed(checks, name, engine):
    checks.equal(name + "/actors", engine.live_actors, 0)
    checks.equal(name + "/pending", engine._pending, 0)
    checks.equal(name + "/reservations", engine.reservations, 0)
    checks.equal(
        name + "/runners",
        all(r.runner.done() and r.timer.done() for r in engine.runs.values()),
        True,
    )


async def _primary():
    checks, records = _Checks(), {}
    for label, kwargs in (
        ("available", {}),
        ("birth", {"preexisting": False}),
        ("mediation", {"impossible": True}),
        ("sixteen", {"principals": 16}),
    ):
        registry = cooperative_fixture(**kwargs)
        before = registry.state
        spec = cooperative_problem(label)
        reference = independent_oracle(spec)
        async with TrinityEngine(registry) as engine:
            engine.submit(spec)
            result = await engine.wait(spec.id)
            checks.equal(label + "/complete", result.status, "completed")
            checks.equal(label + "/value", result.value, reference[spec.output_id])
            checks.equal(
                label + "/all_nodes",
                {i: n.certificate.value for i, n in engine.runs[spec.id].operations.items()},
                reference,
            )
            reports = _deliveries(engine, "WORLD_RESULT")
            checks.equal(
                label + "/one_regional_output",
                sum(e["message"]["payload"]["operation_id"] == "h" for e in reports),
                1,
            )
            checks.equal(
                label + "/no_premature_parent_report",
                any(e["message"]["payload"]["operation_id"] in {"a", "b"} for e in reports),
                False,
            )
            checks.equal(
                label + "/all_delivered",
                all(e["decision"] == "accepted" for e in _deliveries(engine)),
                True,
            )
            checks.equal(
                label + "/geometry",
                verify_structure(engine.structure, previous=before).passed,
                True,
            )
            if label == "birth":
                checks.equal(label + "/three_births", engine.births, 3)
                checks.equal(label + "/version", engine.version, 3)
                engine.submit(cooperative_problem("reuse"))
                checks.equal(label + "/reuse_result", (await engine.wait("reuse")).value, True)
                checks.equal(label + "/reuse_no_birth", engine.births, 3)
            if label == "mediation":
                checks.equal(
                    label + "/route", engine.runs[label].operations["h"].route, "envelope_mediation"
                )
                checks.equal(label + "/no_fictitious_child", engine.structure == before, True)
        _closed(checks, label, engine)
        records[label] = engine_evidence(engine)
    return checks, records


async def _reordered():
    checks, records = _Checks(), {}
    for seed in range(20):
        batches, forwarded, decisions = {}, set(), []

        async def transport(
            message, *, seed=seed, forwarded=forwarded, batches=batches, decisions=decisions
        ):
            if message.kind != "CONTRIBUTION" or message.message_id in forwarded:
                return
            key = message.task_id, message.payload.operation_id
            batch, release = batches.setdefault(key, ([], asyncio.Event()))
            batch.append(message)
            node = engine.runs[message.task_id].operations[message.payload.operation_id]
            if len(batch) == len(node.values):
                random.Random(seed).shuffle(batch)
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

        async with TrinityEngine(
            cooperative_fixture(preexisting=False), delivery_hook=transport
        ) as engine:
            for name in ("one", "two"):
                engine.submit(cooperative_problem(name))
            results = await asyncio.gather(engine.wait("one"), engine.wait("two"))
            checks.equal(
                f"seed{seed}/results",
                [(r.status, r.value) for r in results],
                [("completed", True)] * 2,
            )
            checks.equal(f"seed{seed}/stale", "stale_revision" in decisions, True)
            checks.equal(f"seed{seed}/collision", "message_id_collision" in decisions, True)
            checks.equal(
                f"seed{seed}/duplicate",
                any(e["decision"] == "duplicate" for e in _deliveries(engine)),
                True,
            )
            checks.equal(f"seed{seed}/one_birth_per_region", engine.births, 3)
            checks.equal(
                f"seed{seed}/isolation",
                [engine.runs[name].operations["h"].certificate.task_id for name in ("one", "two")],
                ["one", "two"],
            )
        _closed(checks, f"seed{seed}", engine)
        records[str(seed)] = engine_evidence(engine)
    return checks, records


async def _links():
    checks, records = _Checks(), {}
    async with TrinityEngine(_registry()) as engine:
        relationship = engine.configure_relation("p0", "h", "main", authorizer_id="root")
        for name in ("first", "second"):
            engine.submit(_simple(name))
            checks.equal(name + "/value", (await engine.wait(name)).value, 3)
            checks.equal(
                name + "/persistent",
                asdict(engine.relations[("p0", "h", "main")]),
                asdict(relationship),
            )
        engine.configure_relation("p0", "h", "main", authorizer_id="root", mode="suspended")
        engine.submit(_simple("suspended", timeout=0.03))
        checks.equal("suspended/status", (await engine.wait("suspended")).status, "failed")
        engine.configure_relation(
            "p0", "h", "main", authorizer_id="root", mode="conditional", operators=("sum@1",)
        )
        engine.submit(_simple("condition_ok"))
        checks.equal("condition/allowed", (await engine.wait("condition_ok")).value, 3)
        engine.submit(_simple("condition_no", operator="product@1", timeout=0.03))
        checks.equal("condition/rejected", (await engine.wait("condition_no")).status, "failed")
        engine.configure_relation("p0", "h", "main", authorizer_id="root")
        engine.submit(_simple("reactivated"))
        checks.equal("reactivation/value", (await engine.wait("reactivated")).value, 3)
    _closed(checks, "links", engine)
    records["lifecycle"] = engine_evidence(engine)
    blocked, release = asyncio.Event(), asyncio.Event()

    async def transport(message):
        if message.kind == "CONTRIBUTION" and message.sender_id == "p0":
            blocked.set()
            await release.wait()

    registry = _registry(3)
    before = registry.state
    async with TrinityEngine(registry, delivery_hook=transport) as engine:
        engine.submit(_simple("withdraw", values=(1, 2, 3), timeout=0.05))
        await blocked.wait()
        response = await engine.send(
            engine.message("withdraw", "p0", "h", "main", "UNSUBSCRIBE", Unsubscribe("op"))
        )
        checks.equal("withdraw/accepted", response, "accepted")
        release.set()
        checks.equal(
            "withdraw/does_not_weaken_contract", (await engine.wait("withdraw")).status, "failed"
        )
        checks.equal(
            "withdraw/others_continue",
            engine.runs["withdraw"].operations["op"].contributions,
            {1: 2, 2: 3},
        )
        checks.equal("withdraw/geometry_and_lineage", registry.state == before, True)
    _closed(checks, "withdraw", engine)
    records["withdrawal"] = engine_evidence(engine)
    return checks, records


async def _cancellation():
    checks, records = _Checks(), {}
    for label, kind in (
        ("data", "CONTRIBUTION"),
        ("resource", "RESOURCE_REQUEST"),
        ("absent", "CONTRIBUTION"),
        ("concurrent", "RESOURCE_REQUEST"),
    ):
        blocked = asyncio.Event()

        async def transport(message, *, kind=kind, blocked=blocked):
            if message.kind == kind and message.task_id == "waiting":
                blocked.set()
                await asyncio.Event().wait()

        registry = cooperative_fixture(preexisting=False)
        before = registry.state
        async with TrinityEngine(registry, delivery_hook=transport) as engine:
            engine.submit(cooperative_problem("waiting", timeout=0.04 if label == "absent" else 5))
            if label == "absent":
                # Expiry can precede delivery. No client wait may drive this deadline,
                # and a delivery handshake is unreachable once the runner has expired.
                await engine.runs["waiting"].runner  # no result-wait client drives expiry
                result = await engine.wait("waiting")
                checks.equal(label + "/status", result.status, "failed")
                checks.equal(label + "/deadline", "deadline" in result.validation, True)
                engine.submit(cooperative_problem("retry", revision=1, retry_of="waiting"))
                checks.equal(label + "/retry", (await engine.wait("retry")).value, True)
                checks.equal(label + "/history", engine.progress("waiting")["status"], "failed")
            else:
                await blocked.wait()
                if label == "concurrent":
                    engine.submit(cooperative_problem("continues"))
                    checks.equal(
                        label + "/other_completes", (await engine.wait("continues")).value, True
                    )
                    checks.equal(label + "/one_birth_per_region", engine.births, 3)
                result = await engine.cancel("waiting", authorizer_id="root")
                checks.equal(label + "/status", result.status, "cancelled")
            if label == "resource":
                checks.equal(label + "/no_partial_birth", engine.structure == before, True)
                checks.equal(label + "/version", engine.version, 0)
        _closed(checks, label, engine)
        records[label] = engine_evidence(engine)
    return checks, records


async def _rollback():
    checks, records = _Checks(), {}
    for label in ("budget", "activation"):
        registry = cooperative_fixture(preexisting=False)
        before = registry.state

        def reject(module_id):
            if module_id.startswith("regional-v2:"):
                raise RuntimeError("deliberate activation failure")

        kwargs = (
            {"budget": ExecutionBudget(len(before.modules), 100, 1024)}
            if label == "budget"
            else {
                "activation_validator": reject,
            }
        )
        async with TrinityEngine(registry, **kwargs) as engine:
            engine.submit(cooperative_problem())
            checks.equal(label + "/failed", (await engine.wait("cooperate")).status, "failed")
            checks.equal(label + "/snapshot", registry.state == before, True)
            checks.equal(label + "/version", engine.version, 0)
            checks.equal(label + "/births", engine.births, 0)
            checks.equal(label + "/intents", engine.growth._intents, {})
            checks.equal(
                label + "/mailboxes",
                any(m.startswith("regional-v2:") for m in engine._queues),
                False,
            )
        _closed(checks, label, engine)
        records[label] = engine_evidence(engine)
    async with TrinityEngine(_registry(), budget=ExecutionBudget(max_pending=1)) as engine:
        engine.submit(_simple("saturation"))
        checks.equal(
            "saturation/fails_explicitly", (await engine.wait("saturation")).status, "failed"
        )
        checks.equal("saturation/bounded", engine.peak_pending <= 1, True)
    _closed(checks, "saturation", engine)
    records["saturation"] = engine_evidence(engine)
    return checks, records


async def _faults():
    checks, records = _Checks(), {}

    class Broken(ArithmeticOperators):
        def evaluate(self, operator, values):
            if fault == "exception":
                raise RuntimeError("deliberate operator exception")
            return 999

    for fault in ("certificate", "exception"):
        async with TrinityEngine(_registry(), operators=Broken()) as engine:
            engine.submit(_simple("failed"))
            checks.equal(fault + "/failed", (await engine.wait("failed")).status, "failed")
            checks.equal(
                fault + "/no_certificate", engine.runs["failed"].operations["op"].certificate, None
            )
            engine.operators = ArithmeticOperators()
            engine.submit(_simple("recovered", revision=1))
            checks.equal(fault + "/recovered", (await engine.wait("recovered")).value, 3)
            checks.equal(fault + "/error_message", bool(_deliveries(engine, "ERROR")), True)
        _closed(checks, fault, engine)
        records[fault] = engine_evidence(engine)
    blocked = asyncio.Event()

    async def transport(message):
        if message.kind == "CONTRIBUTION":
            blocked.set()
            await asyncio.Event().wait()

    async with TrinityEngine(_registry(), delivery_hook=transport) as engine:
        engine.submit(_simple("crash"))
        await blocked.wait()
        engine._actors["h"].cancel()
        checks.equal("actor_crash/fails", (await engine.wait("crash")).status, "failed")
    _closed(checks, "actor_crash", engine)
    records["actor_crash"] = engine_evidence(engine)
    return checks, records


async def _forgeries():
    checks, records = _Checks(), {}
    blocked, release, bypass = asyncio.Event(), asyncio.Event(), set()

    async def transport(message):
        if message.kind == "REGIONAL_RESULT" and message.message_id not in bypass:
            blocked.set()
            await release.wait()

    async with TrinityEngine(_registry(), delivery_hook=transport) as engine:
        engine.submit(_simple("forgeries"))
        await blocked.wait()
        node = engine.runs["forgeries"].operations["op"]
        original = engine.message(
            "forgeries",
            "h",
            "p0",
            "main",
            "REGIONAL_RESULT",
            CertifiedResult("op", node.certificate, node.route),
        )
        for label, message, expected in (
            (
                "value",
                replace(
                    original,
                    payload=replace(
                        original.payload, certificate=replace(node.certificate, value=999)
                    ),
                ),
                "invalid_certificate",
            ),
            (
                "other_task",
                replace(
                    original,
                    payload=replace(
                        original.payload, certificate=replace(node.certificate, task_id="other")
                    ),
                ),
                "invalid_certificate",
            ),
            ("revision", replace(original, revision=1), "stale_revision"),
            ("sender", replace(original, sender_id="root"), "unauthorized"),
            ("world", replace(original, world_id="absent"), "wrong_context"),
            ("payload", replace(original, payload=Assignment("op", 0, 1)), "invalid_payload"),
        ):
            bypass.add(message.message_id)
            checks.equal(label + "/detected", await engine.send(message), expected)
            checks.equal(label + "/atomic", len(node.delivered), 0)
        release.set()
        checks.equal("valid/complete", (await engine.wait("forgeries")).value, 3)
        late = engine.message(
            "forgeries", "p0", "h", "main", "CONTRIBUTION", Contribution("op", 0, 1)
        )
        checks.equal("late/rejected", await engine.send(late), "terminal")
    _closed(checks, "forgeries", engine)
    records["attempts"] = engine_evidence(engine)
    return checks, records


async def _depth():
    checks = _Checks()
    registry, _ = interior_fixture(100)
    spec = TaskSpec(
        "deep", (Operation("op", "sum@1", (1, 2), "w100"),), "op", "integer", timeout=30
    )
    async with TrinityEngine(registry) as engine:
        engine.submit(spec)
        checks.equal(
            "deep/value", (await engine.wait("deep")).value, independent_oracle(spec)["op"]
        )
        reports = _deliveries(engine, "LOCAL_RESULT") + _deliveries(engine, "WORLD_RESULT")
        checks.equal("deep/one_hundred_boundaries", len(reports), 100)
        checks.equal(
            "deep/tiers",
            sorted(engine.structure.module(e["message"]["sender_id"]).tier for e in reports),
            list(range(1, 101)),
        )
        checks.equal(
            "deep/no_skipped_envelope",
            all(
                engine.structure.world(e["message"]["world_id"]).envelope_id
                == e["message"]["receiver_id"]
                for e in reports
            ),
            True,
        )

        class Exploding(ArithmeticOperators):
            def evaluate(self, operator, values):
                raise RuntimeError("deliberate deep operator failure")

        engine.operators = Exploding()
        engine.submit(replace(spec, id="deep-failed"))
        checks.equal("deep/failure", (await engine.wait("deep-failed")).status, "failed")
        errors = [
            e for e in _deliveries(engine, "ERROR") if e["message"]["task_id"] == "deep-failed"
        ]
        checks.equal("deep/error_escalation", len(errors), 100)
        checks.equal(
            "deep/error_no_skips",
            all(
                engine.structure.world(e["message"]["world_id"]).envelope_id
                == e["message"]["receiver_id"]
                for e in errors
            ),
            True,
        )
    _closed(checks, "deep", engine)
    return checks, {"deep": engine_evidence(engine)}


SCENARIOS = (
    ("A2-primary", _primary, "C 8.2,9.1-9.5,10.1-10.3"),
    ("A2-order", _reordered, "C 7.5,7.7,11.6; E10"),
    ("A2-relations", _links, "C 6.3,7.6,12.2-12.5; E04"),
    ("A2-cancel", _cancellation, "C 9.3,13.2-13.4; E09"),
    ("A2-rollback", _rollback, "C 11.6-11.7,13.6"),
    ("A2-faults", _faults, "C 10.1,13.2-13.4; E09"),
    ("A2-forgeries", _forgeries, "C 7.5,8.5,10.3; E07"),
    ("A2-depth", _depth, "C 7.2,9.5; E05"),
)


async def run_integrated_protocol(*, stage="behavior", sizes=(16, 64, 256), repetitions=30):
    if stage not in {"behavior", "all"}:
        raise ValueError("unknown integrated stage")
    if (
        type(repetitions) is not int
        or repetitions < 1
        or not sizes
        or len(set(sizes)) != len(sizes)
        or any(type(n) is not int or n < 2 for n in sizes)
    ):
        raise ValueError("unique sizes >=2 and positive repetitions required")
    checks, runs, errors = _Checks(), {}, []
    legacy = await run_architecture_protocol(stage="behavior")
    runs["legacy-H1-H4"] = legacy
    for item in legacy["checks"]:
        checks.items.append({**item, "name": "legacy/" + item["name"], "reference": "H1-H4 v0.1"})
    checks.equal("legacy/passed", legacy["passed"], True)
    for name, scenario, reference in SCENARIOS:
        baseline = asyncio.all_tasks()
        try:
            async with asyncio.timeout(30 if name == "A2-depth" else 5):
                case_checks, records = await scenario()
            runs[name] = records
            checks.items.extend(
                {**item, "name": name + "/" + item["name"], "reference": reference}
                for item in case_checks.items
            )
        except Exception as error:
            errors.append({"scenario": name, "type": type(error).__name__, "message": str(error)})
        leaked = asyncio.all_tasks() - baseline
        checks.equal(name + "/leaked_tasks", len(leaked), 0)
        if leaked:
            for task in leaked:
                task.cancel()
            await asyncio.gather(*leaked, return_exceptions=True)
    accepted_kinds = {
        e["message"]["kind"]
        for name, records in runs.items()
        if name.startswith("A2-")
        for record in records.values()
        for e in record.get("events", [])
        if e["kind"] == "DELIVERY" and e["decision"] == "accepted"
    }
    checks.equal("A2/messages/all_eleven", sorted(accepted_kinds), sorted(PAYLOADS))
    if stage == "all":
        try:
            benchmark = await run_flow_benchmark(sizes=sizes, repetitions=repetitions)
            runs["A2-benchmark"] = benchmark
            for row in benchmark["rows"]:
                checks.equal(
                    f"A2-benchmark/{row['size']}/{row['repetition']}/{row['model']}",
                    row["passed"],
                    True,
                )
            checks.equal("A2-benchmark/same_contracts", benchmark["equal_contracts"], True)
        except Exception as error:
            errors.append(
                {"scenario": "A2-benchmark", "type": type(error).__name__, "message": str(error)}
            )
    errata = [c for c in legacy["checks"] if c["name"].startswith(("H1/seed/", "H1/wireframe/"))]
    failed = [c["name"] for c in checks.items if not c["passed"]]
    for item in checks.items:
        item.setdefault("reference", "C 7.4,13.3-13.6,15; integrated protocol v0.2")
    return {
        "protocol_id": PROTOCOL_ID,
        "stage": stage,
        "configuration": {
            "budget": asdict(ExecutionBudget()),
            "seeds": list(range(20)),
            "ordinary_timeout": 5,
            "deep_timeout": 30,
            "growth_policy": "reuse-before-R1-v0.2",
            "routing_policy": TrinityEngine.policy,
            "validation": "exact-arithmetic-v1",
            "sizes": list(sizes),
            "repetitions": repetitions,
        },
        "checks": checks.items,
        "failed_checks": failed,
        "errors": errors,
        "runs": runs,
        "passed": not failed and not errors,
        "completed": not errors,
        "source_document_conformity": False,
        "errata_conformity": bool(errata) and all(c["passed"] for c in errata),
        "coverage": {
            "agreed_A": "I1-I12, boundary responsibility, immutable geometry "
            "and selective withdrawal",
            "proposed_P": "eleven typed messages, actors, relations and exact task certificates",
            "experimental_D": {
                "OPEN-02": "explicit verified seeds",
                "OPEN-03": "one identity per intent; independent tasks can share "
                "serialized coordinator",
                "OPEN-04": "immediate envelope mediation without fictional genealogy",
                "OPEN-05": "session-only relationship metadata; task data isolated by task id",
                "OPEN-06": "missing compatible coordinator triggers bounded reuse/R1 request",
                "OPEN-07": "serial acceptance, deduplication and active deadlines",
                "OPEN-08": "exact integers and terminal boolean comparison",
                "OPEN-09": "local arithmetic statements; no arbitrary-task certification claim",
            },
            "open_D": [
                "general centroids",
                "learning",
                "R2/QG1",
                "restart recovery",
                "distributed transport",
                "visual renderer and XY/XZ editorial intent",
            ],
        },
        "limitations": [
            "local deterministic arithmetic; no learned decomposition",
            "automatic geometry restricted to R1-compatible pairs",
            "session memory and logical permissions, not process isolation",
            "no quantum transfer, distributed transport or utility advantage claim",
        ],
    }
