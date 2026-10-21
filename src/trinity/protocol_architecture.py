"""Source-backed H1-H5 protocol. Documentary discrepancies remain discrepancies."""

import asyncio
from dataclasses import asdict, replace
from math import cos, dist, pi, sin, sqrt

from ._verification import _Checks
from .architecture_benchmark import run_benchmark
from .architecture_cases import interior_fixture, regional_structure
from .geometry import Sphere
from .growth import GrowthBudget, GrowthManager
from .runtime import ActorRuntime, TaskContract
from .seed import audit_seed, embed_seed, latitude_point
from .structure import StructuralRegistry, verify_structure
from .world_tasks import WorkPlan, WorldExecutor

PROTOCOL_ID = "trinity-architecture-v0.1"
PROTOCOL_DOCUMENT = "docs/Trinity_Protocolo_Arquitectura_v0_1.md"
SOURCES = (
    PROTOCOL_DOCUMENT,
    "docs/Trinity_Matriz_Trazabilidad_v0_1.md",
    "docs/Trinity_Plan_Resolucion_Discrepancias_v0_1.md",
    "experiments/architecture_reduction_v0_1.md",
    "references/Esferas_Cartesianas_v2_0.md",
    "references/Trinity_Comportamiento_v0_1.md",
    "README.md",
    "docs/RESEARCH_ROADMAP.md",
    "docs/reproducibilidad.md",
    "docs/Trinity_Protocolo_Recursividad_R1_v0_1.md",
    "docs/Trinity_Protocolo_3Q_Entanglement_v0_1.md",
)


def _structural_protocol(checks):
    audit = audit_seed()
    checks.equal("H1/seed/instances", audit["instances"], 259)
    checks.equal("H1/seed/unique", audit["distinct_balls"], audit["reference_distinct_balls"])
    checks.equal("H1/seed/multiplicities", audit["multiplicities"], {1: 220, 4: 8, 7: 1})
    checks.equal("H1/seed/groups", sorted(audit["groups"].values()), [37] * 7)
    checks.close("H1/seed/center_extent", audit["center_extent_over_r"], 3)
    checks.close("H1/seed/ball_extent", audit["ball_extent_over_r"], 4)
    envelope = Sphere("container", (2, -1, 3), 7)
    embedded = embed_seed(envelope)
    checks.equal(
        "H1/seed/embedding",
        all(dist(s.center, envelope.center) + s.radius <= envelope.radius for s in embedded),
        True,
    )
    points = [latitude_point((0, 0, 0), 1, pi / 3, t) for t in (0, pi / 2)]
    checks.close("H1/wireframe/fixed_y", [p[1] for p in points], [0.5, 0.5])
    checks.equal("H1/wireframe/varying_z", points[0][2] != points[1][2], True)
    snapshots = {}
    for scale, angle, offset in (
        (1, 0, (0, 0, 0)),
        (2, pi / 3, (2, -1, 3)),
        (1e-30, pi / 2, (0, 0, 0)),
    ):

        def sphere(name, x, radius, *, offset=offset, scale=scale, angle=angle):
            return Sphere(
                name,
                (offset[0] + scale * cos(angle) * x, offset[1] + scale * sin(angle) * x, offset[2]),
                scale * radius,
            )

        r = StructuralRegistry(sphere("root", 0, 4))
        r.add_world("main", "root")
        r.add_module(sphere("a", -0.5, 1), "main")
        r.add_module(sphere("b", 0.5, 1), "main")
        initial = r.state
        child = r.create_pair_child("h", "main", ("b", "a"))
        prefix = f"H1/pair/{scale}/"
        checks.close(prefix + "radius", child.sphere.radius / scale, 0.25)
        for parent in ("a", "b"):
            checks.close(
                prefix + parent + "/margin",
                (
                    r.state.module(parent).sphere.radius
                    - dist(child.sphere.center, r.state.module(parent).sphere.center)
                    - child.sphere.radius
                )
                / scale,
                0.25,
            )
        checks.equal(
            prefix + "invariants", verify_structure(r.state, previous=initial).passed, True
        )
        snapshots[str(scale)] = asdict(r.state)
        clean = r.state
        corruptions = {
            "center": replace(child, sphere=replace(child.sphere, center=(4 * scale, 0, 0))),
            "radius": replace(child, sphere=replace(child.sphere, radius=2 * scale)),
            "tier": replace(child, tier=2),
            "host": replace(child, world_id="absent"),
            "generation": replace(child, generation=0),
        }
        for name, corrupt in corruptions.items():
            raw = replace(clean, modules=(*clean.modules[:-1], corrupt))
            checks.equal(prefix + "detect_" + name, verify_structure(raw).passed, False)
        missing_birth = replace(clean, births=())
        checks.equal(
            prefix + "detect_genealogy",
            verify_structure(missing_birth, previous=clean).passed,
            False,
        )
        for name, candidate, parents in (
            ("outside", Sphere("bad", (3 * scale, 0, 0), scale), ("a", "b")),
            ("ancestor", replace(child.sphere, id="bad"), ("a", "h")),
        ):
            try:
                r.create_child(candidate, "main", parents)
                rejected = False
            except ValueError:
                rejected = True
            checks.equal(prefix + name + "/rejected", rejected, True)
            checks.equal(prefix + name + "/atomic", r.state == clean, True)
    # A fully symmetric triple is a known candidate, not a general centroid solver.
    for side in (1, 1.9):
        r = StructuralRegistry(Sphere("root", (0, 0, 0), 4))
        r.add_world("main", "root")
        rho = side / sqrt(3)
        for i in range(3):
            r.add_module(
                Sphere(str(i), (rho * cos(2 * pi * i / 3), rho * sin(2 * pi * i / 3), 0), 1), "main"
            )
        before = r.state
        try:
            r.create_child(Sphere("h", (0, 0, 0), (1 - 1 / sqrt(3)) / 2), "main", ("0", "1", "2"))
            accepted = True
        except ValueError:
            accepted = False
        checks.equal(f"H1/triple/{side}/accepted", accepted, side == 1)
        if not accepted:
            checks.equal(f"H1/triple/{side}/atomic", r.state == before, True)
    return {"seed_audit": audit, "snapshots": snapshots, "document_conformity": False}


async def _cooperation():
    checks = _Checks()
    records = {}
    async with ActorRuntime(regional_structure()) as runtime:

        def open_task(name, expected=2, participants=("p0", "p1"), **kwargs):
            runtime.open_task(
                TaskContract(name, "main", "h", participants, expected, name, **kwargs),
                authorizer_id="root",
            )

        open_task("E01")
        messages = [runtime.message("E01", p, 1) for p in ("p1", "p0")]
        outcomes = await asyncio.gather(*(runtime.send(m) for m in messages for _ in range(2)))
        result = await runtime.wait_result("E01")
        checks.equal("H2/E01/value", result.value, 2)
        for participant in ("p0", "p1"):
            delivered = await runtime.receive_result("E01", participant)
            checks.equal("H2/E01/delivered/" + participant, delivered.value, 2)
        checks.equal("H2/E10/duplicates", outcomes.count("duplicate"), 2)
        open_task("E04", participants=("p0", "p1", "p2"), sufficient_count=2)
        await runtime.send(runtime.message("E04", "p0", None, kind="UNSUBSCRIBE"))
        await asyncio.gather(*(runtime.send(runtime.message("E04", p, 1)) for p in ("p1", "p2")))
        checks.equal("H2/E04/value", (await runtime.wait_result("E04")).value, 2)
        checks.equal("H2/E04/genealogy", runtime.structure.births[0].parents, ("p0", "p1", "p2"))
        open_task("E07", revision=2)
        message = runtime.message("E07", "p0", 1)
        checks.equal(
            "H2/E07/private",
            await runtime.send(replace(message, kind="READ_PRIVATE")),
            "unsupported_kind",
        )
        checks.equal(
            "H2/E07/authorization",
            await runtime.send(replace(message, sender_id="p2")),
            "unauthorized",
        )
        checks.equal(
            "H2/revision", await runtime.send(replace(message, revision=1)), "stale_revision"
        )
        checks.equal(
            "H2/context",
            await runtime.send(replace(message, correlation_id="E01")),
            "wrong_context",
        )
        runtime.cancel("E07", authorizer_id="root")
        open_task("missing", timeout=0.02)
        checks.equal("H2/missing/fails", (await runtime.wait_result("missing")).status, "failed")
        open_task("cancel")
        runtime.cancel("cancel", authorizer_id="root")
        checks.equal("H2/cancel/status", (await runtime.wait_result("cancel")).status, "cancelled")
        records["events"] = list(runtime.events)
        records["tasks"] = {
            name: {
                "history": task.history,
                "contract": asdict(task.contract),
                "contributions": dict(task.contributions),
                "active": sorted(task.active),
                "result": asdict(task.result) if task.result else None,
            }
            for name, task in runtime.tasks.items()
        }
    checks.equal("H2/cleanup", runtime.live_actors, 0)
    return checks, records


async def _worlds():
    checks, records = _Checks(), {}
    for depth in (2, 100):
        registry, plan = interior_fixture(depth)
        async with ActorRuntime(registry.state) as runtime:
            executor = WorldExecutor(runtime)
            result = await executor.execute(plan)
            checks.equal(f"H3/E05/{depth}/value", result.value, 2)
            checks.equal(f"H3/E05/{depth}/complete", result.status, "complete")
            checks.equal(
                f"H3/E05/{depth}/route",
                all(
                    e["receiver"] == executor._superior(e["sender"])
                    for e in executor.events
                    if e["kind"] == "WORLD_RESULT"
                ),
                True,
            )
            records[f"depth{depth}"] = {
                "result": asdict(result),
                "events": executor.events,
                "peak_active": executor.peak_active,
            }
        checks.equal(f"H3/E05/{depth}/cleanup", (executor.active, runtime.live_actors), (0, 0))
    # Sixteen principal modules, selectively deploying only p0's interior world.
    registry = StructuralRegistry.from_snapshot(regional_structure(16))
    registry.add_world("inside-p0", "p0")
    center = registry.state.module("p0").sphere.center
    for name in ("i0", "i1"):
        registry.add_module(Sphere(name, center, 0.2), "inside-p0")
    children = (
        WorkPlan("p0", 2, children=(WorkPlan("i0", 1, value=1), WorkPlan("i1", 1, value=1))),
        *(WorkPlan(f"p{i}", 1, value=1) for i in range(1, 16)),
    )
    async with ActorRuntime(registry.state) as runtime:
        executor = WorldExecutor(runtime)
        result = await executor.execute(WorkPlan("root", 17, children=children, coordinator_id="h"))
        checks.equal("H3/E02/value", result.value, 17)
        checks.equal("H3/E02/complete", result.status, "complete")
        records["E02"] = {"events": executor.events, "result": asdict(result)}
    # E03: hold B after A finishes; no WORLD_RESULT may escape early.
    ready, release = asyncio.Event(), asyncio.Event()

    async def hold_b(module, value):
        if module == "p0":
            ready.set()
        if module == "p1":
            await release.wait()

    async with ActorRuntime(regional_structure(2)) as runtime:
        executor = WorldExecutor(runtime, hold_b)
        plan = WorkPlan(
            "root",
            2,
            children=(WorkPlan("p0", 1, value=1), WorkPlan("p1", 1, value=1)),
            coordinator_id="h",
        )
        running = asyncio.create_task(executor.execute(plan))
        try:
            await ready.wait()
            checks.equal("H3/E03/not_closed", running.done(), False)
            checks.equal(
                "H3/E03/no_early_report",
                any(e["kind"] == "WORLD_RESULT" for e in executor.events),
                False,
            )
        finally:
            release.set()
            result = await running
        checks.equal("H3/E03/value", result.value, 2)
    blocked = asyncio.Event()

    async def auxiliaries(module, value):
        if module in {"p12", "p13", "p14", "p15"}:
            await blocked.wait()

    async with ActorRuntime(regional_structure(16)) as runtime:
        executor = WorldExecutor(runtime, auxiliaries)
        plan = WorkPlan(
            "root",
            12,
            children=tuple(WorkPlan(f"p{i}", 1, value=1) for i in range(16)),
            coordinator_id="h",
            sufficient_count=12,
        )
        result = await executor.execute(plan)
        checks.equal("H3/E08/value", result.value, 12)
        checks.equal(
            "H3/E08/cancel_auxiliaries", sum(e["kind"] == "CANCEL" for e in runtime.events), 4
        )
        checks.equal("H3/E08/settled", executor.active, 0)
        records["E08"] = {"events": executor.events, "result": asdict(result)}
    async with ActorRuntime(regional_structure(2)) as runtime:
        for name, value, expected_status in (
            ("E09-conflict", 9, "failed"),
            ("E09-review", 1, "complete"),
        ):
            runtime.open_task(
                TaskContract(name, "main", "h", ("p0", "p1"), 2, name, timeout=0.02),
                authorizer_id="root",
            )
            await runtime.send(runtime.message(name, "p0", value))
            await runtime.send(runtime.message(name, "p1", 1))
            result = await runtime.wait_result(name)
            checks.equal(f"H3/{name}/status", result.status, expected_status)
    return checks, records


async def _growth():
    checks = _Checks()
    r, _ = interior_fixture(1)
    # R1 child already exists and is idle: reuse it before considering new capacity.
    manager = GrowthManager(r, GrowthBudget(max_modules=len(r.state.modules)))
    before = r.state
    modules = await asyncio.gather(
        *(
            manager.request(
                "w1", ("a", "b"), purpose="shared", child_id=f"request{i}", authorizer_id="root"
            )
            for i in range(16)
        )
    )
    checks.equal("H4/simultaneous/one_identity", len({m.id for m in modules}), 1)
    checks.equal("H4/reuse/no_birth", r.state == before, True)
    try:
        await manager.request(
            "w1", ("a", "b"), purpose="another", child_id="extra", authorizer_id="root"
        )
        exhausted = False
    except ValueError:
        exhausted = True
    checks.equal("H4/budget/reject", exhausted, True)
    checks.equal("H4/budget/atomic", r.state == before, True)
    await manager.release("w1", ("a", "b"), purpose="shared", authorizer_id="root")
    reused = await manager.request(
        "w1", ("a", "b"), purpose="next-task", child_id="unused", authorizer_id="root"
    )
    checks.equal("H4/released/reused", reused.id, modules[0].id)
    checks.equal("H4/invariants", verify_structure(r.state).passed, True)
    # E06: tangency gives no positive-radius daughter; no state mutation.
    r = StructuralRegistry(Sphere("root", (0, 0, 0), 4))
    r.add_world("main", "root")
    for name, x in (("a", -1), ("b", 1)):
        r.add_module(Sphere(name, (x, 0, 0), 1), "main")
    before = r.state
    try:
        r.create_pair_child("h", "main", ("a", "b"))
        rejected = False
    except ValueError:
        rejected = True
    checks.equal("H1/E06/reject", rejected, True)
    checks.equal("H1/E06/atomic", r.state == before, True)
    return checks, {"policy": manager.policy, "budget": asdict(manager.budget)}


async def run_architecture_protocol(*, stage="behavior", sizes=(16, 64, 256), repetitions=30):
    if stage not in {"h1", "behavior", "all"}:
        raise ValueError("unknown architecture stage")
    checks, runs, errors = _Checks(), {}, []
    try:
        runs["H1"] = _structural_protocol(checks)
    except Exception as error:
        errors.append({"stage": "H1", "type": type(error).__name__, "message": str(error)})
    if stage != "h1":
        for name, scenario in (("H2", _cooperation), ("H3", _worlds), ("H4", _growth)):
            baseline = asyncio.all_tasks()
            try:
                outcome, records = await asyncio.wait_for(scenario(), timeout=15)
                checks.items.extend(outcome.items)
                runs[name] = records
            except Exception as error:
                errors.append({"stage": name, "type": type(error).__name__, "message": str(error)})
            leaked = asyncio.all_tasks() - baseline
            checks.equal(name + "/leaked_tasks", len(leaked), 0)
            if leaked:
                for task in leaked:
                    task.cancel()
                await asyncio.gather(*leaked, return_exceptions=True)
    if stage == "all":
        try:
            runs["H5"] = await run_benchmark(sizes=sizes, repetitions=repetitions)
            for row in runs["H5"]["rows"]:
                checks.equal(
                    f"H5/{row['size']}/{row['repetition']}/{row['model']}", row["passed"], True
                )
        except Exception as error:
            errors.append({"stage": "H5", "type": type(error).__name__, "message": str(error)})
    failed = [c["name"] for c in checks.items if not c["passed"]]
    return {
        "protocol_id": PROTOCOL_ID,
        "stage": stage,
        "checks": checks.items,
        "failed_checks": failed,
        "errors": errors,
        "runs": runs,
        "passed": not failed and not errors,
        "completed": not errors,
        "document_conformity": False,
        "limitations": [
            "experimental deterministic integer operators",
            "explicit triple candidates",
            "source contradictions are preserved; the prototype interpretation is fixed "
            "by the controlled errata",
            "no quantum transfer or learning",
        ],
    }
