"""Matched recomputation, conventional incremental DAG and regional SID experiments."""

import asyncio
import math
import random
import statistics
import tracemalloc
from time import monotonic, perf_counter

from .geometry import Sphere
from .sid import (
    DemandState,
    Derivation,
    EpochSpec,
    ExecutionBinding,
    SidEngine,
    SidPlan,
    SidStore,
    ValueType,
    VariableDefinition,
    VariableKey,
    compile_plan,
    default_registry,
)
from .sid.planner import Planner
from .sid.types import canonical
from .structure import StructuralRegistry

SIZES = (16, 64, 256)
SHAPES = ("chain", "fork", "sparse", "dense")
CHANGE_PERCENT = (0, 1, 10, 50, 100)
LOCATIONS = ("local", "distributed")
MODELS = ("full", "incremental", "sid")
REPETITIONS = 30
SEED = 2601023


def _plan(size, shape, seed):
    rng = random.Random(seed)
    sources = tuple(VariableKey("W", "bench", f"s{i}") for i in range(size))
    derived = tuple(VariableKey("W", "bench", f"d{i}") for i in range(size))
    operations = []
    for i in range(size):
        if shape == "chain":
            indices = [i - 1] if i else []
        elif shape == "fork":
            indices = [0] if i else []
        elif shape == "sparse":
            indices = sorted(rng.sample(range(i), min(i, 2)))
        else:
            indices = list(range(i))
        operations.append(
            Derivation(
                f"op{i:04d}", "sum", (sources[i], *(derived[j] for j in indices)), (derived[i],)
            )
        )
    definitions = tuple(
        VariableDefinition(
            key, "P", ValueType.INTEGER, role="derived" if key in derived else "input"
        )
        for key in (*sources, *derived)
    )
    plan = SidPlan("W", "bench", 1, "P", definitions, tuple(operations))
    return plan, sources, derived


def _reference(plan, sources, values):
    result = dict(zip(sources, values, strict=True))
    for operation in plan.derivations:
        result[operation.outputs[0]] = sum(result[k] for k in operation.inputs)
    return tuple(result[d.outputs[0]] for d in plan.derivations)


def _direct_epoch(store, compiled, sources, outputs, eid, *, reuse):
    spec = EpochSpec(
        eid,
        compiled.fingerprint,
        tuple(sources),
        outputs,
        "P",
        monotonic() + 60,
        len(compiled.order),
    )
    bindings = tuple((op, "H") for op in compiled.order)
    store.open_epoch(compiled, spec, bindings)
    executions = reuses = 0
    planning_seconds = 0.0
    started = perf_counter()
    required = Planner(compiled).required(outputs)
    planning_seconds += perf_counter() - started
    for opid in compiled.order:
        operation = compiled.operations[opid]
        if not any(k in required for k in operation.outputs):
            continue
        started = perf_counter()
        cached = store.reuse_batch(eid, operation.outputs) if reuse else None
        planning_seconds += perf_counter() - started
        if cached is not None:
            reuses += 1
            continue
        reads = tuple(store.satisfied(eid)[k] for k in operation.inputs)
        operator = compiled.operators.get(operation.operator_id, operation.operator_revision)
        attempt = store.begin_attempt(eid, opid)
        values = operator.execute(tuple(store.get(r).value for r in reads), operation.parameters)
        store.publish_batch(
            eid,
            opid,
            attempt,
            reads,
            values,
            producer_id="H",
            authorizer_id="P",
            message_id=eid + ":" + opid,
        )
        executions += 1
    values = tuple(store.get(store.satisfied(eid)[k]).value for k in outputs)
    store.finish(eid)
    return values, executions, reuses, planning_seconds


async def _sample(size, shape, percent, location, repetition, model, *, warmup=False):
    seed = SEED + size * 1000 + SHAPES.index(shape) * 100 + repetition
    rng = random.Random(seed)
    count = 0 if percent == 0 else max(1, math.ceil(size * percent / 100))
    changed = (
        tuple(range(count))
        if location == "local"
        else tuple(sorted(rng.sample(range(size), count)))
    )
    initial = tuple(rng.randrange(1, 5) for _ in range(size))
    updated = tuple(value + (1 if i in changed else 0) for i, value in enumerate(initial))
    tracemalloc.start()
    started = perf_counter()
    engine = None
    row = {
        "size": size,
        "shape": shape,
        "change_percent": percent,
        "location": location,
        "effective_percent": 100 * count / size,
        "changed_sources": count,
        "repetition": repetition,
        "seed": seed,
        "model": model,
        "warmup": warmup,
        "passed": False,
        "error": "",
        "executions": 0,
        "reuses": 0,
        "messages": 0,
        "message_bytes": 0,
        "pending_peak": 0,
        "planning_seconds": None,
    }
    try:
        plan, sources, outputs = _plan(size, shape, seed)
        compiled = compile_plan(plan, default_registry())
        store = SidStore(max_records=10 * size, max_bytes=512 * 1024 * 1024)
        if model == "sid":
            registry = StructuralRegistry(Sphere("P", (0.0, 0.0, 0.0), 2.0))
            registry.add_world("W", "P")
            registry.add_module(Sphere("A", (-0.5, 0.0, 0.0), 1.0), "W")
            registry.add_module(Sphere("B", (0.5, 0.0, 0.0), 1.0), "W")
            registry.create_child(Sphere("H", (0.0, 0.0, 0.0), 0.25), "W", ("A", "B"))
            engine = SidEngine(
                registry, store=store, max_events=1000000, max_event_bytes=512 * 1024 * 1024
            )
            bindings = tuple(ExecutionBinding(opid, "H", "P", "W") for opid in compiled.order)
        refs = [
            store.source(compiled, key, value, authorizer_id="P")
            for key, value in zip(sources, initial, strict=True)
        ]
        row["preparation_seconds"] = perf_counter() - started
        planning = 0.0
        for epoch, values in enumerate((initial, updated)):
            if epoch:
                for index in changed:
                    refs[index] = store.source(
                        compiled, sources[index], updated[index], authorizer_id="P"
                    )
            tick = perf_counter()
            if engine:
                eid = engine.open_epoch(
                    compiled,
                    refs,
                    outputs=outputs,
                    bindings=bindings,
                    timeout=60.0,
                    max_operations=size,
                )
                result = await engine.wait(eid)
                actual = tuple(r.value for r in result.records)
                executions, reuses = result.executions, result.reuses
                if result.state != DemandState.COMPLETED:
                    raise ValueError(result.reason)
            else:
                actual, executions, reuses, measured = _direct_epoch(
                    store, compiled, refs, outputs, f"e{epoch}", reuse=model == "incremental"
                )
                planning += measured
            if epoch:
                row["update_seconds"] = perf_counter() - tick
                row["update_executions"], row["update_reuses"] = executions, reuses
            row["executions"] += executions
            row["reuses"] += reuses
            if actual != _reference(plan, sources, values):
                raise ValueError("independent reference mismatch")
        if engine is None:
            row["planning_seconds"] = planning
        else:
            row["planning_seconds"] = engine.planning_seconds
        row["publication_seconds"] = store.publication_seconds
        row["passed"] = True
    except Exception as error:
        row["error"] = f"{type(error).__name__}: {error}"
    finally:
        tick = perf_counter()
        if engine:
            await engine.close()
        row["closure_seconds"] = perf_counter() - tick
        row["seconds"] = perf_counter() - started
        _, row["python_peak_bytes"] = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        if engine:
            deliveries = [e["message"] for e in engine.events if e["kind"] == "DELIVERY"]
            row["messages"] = len(deliveries)
            row["message_bytes"] = sum(len(canonical(m).encode()) for m in deliveries)
            row["pending_peak"] = engine.host.peak_pending
            row["passed"] = row["passed"] and engine.host.pending == engine.host.live_actors == 0
    return row


async def run_sid_benchmark(
    *,
    sizes=SIZES,
    repetitions=REPETITIONS,
    shapes=SHAPES,
    percentages=CHANGE_PERCENT,
    locations=LOCATIONS,
    sink=None,
):
    sizes, shapes, percentages, locations = map(tuple, (sizes, shapes, percentages, locations))
    if (
        type(repetitions) is not int
        or repetitions < 1
        or not sizes
        or len(set(sizes)) != len(sizes)
        or any(type(n) is not int or n < 2 for n in sizes)
        or not shapes
        or any(s not in SHAPES for s in shapes)
        or not percentages
        or any(p not in CHANGE_PERCENT for p in percentages)
        or not locations
        or any(loc not in LOCATIONS for loc in locations)
    ):
        raise ValueError("invalid benchmark grid")
    canonical_grid = (
        sizes == SIZES
        and repetitions == REPETITIONS
        and shapes == SHAPES
        and percentages == CHANGE_PERCENT
        and locations == LOCATIONS
    )
    rows, warmups = [], []
    for size in sizes:
        for shape in shapes:
            for percent in percentages:
                for location in locations:
                    for model in MODELS:
                        sample = await _sample(
                            size, shape, percent, location, -1, model, warmup=True
                        )
                        warmups.append(sample)
                        if sink:
                            sink(sample)
                    for repetition in range(repetitions):
                        for model in MODELS:
                            sample = await _sample(
                                size, shape, percent, location, repetition, model
                            )
                            rows.append(sample)
                            if sink:
                                sink(sample)
                        await asyncio.sleep(0)  # yield to cancellation between matched samples
    groups = {}
    for row in rows:
        key = tuple(row[k] for k in ("size", "shape", "change_percent", "location", "model"))
        groups.setdefault(key, []).append(row)
    distributions = []
    for (size, shape, percent, location, model), samples in groups.items():
        times = sorted(s["seconds"] for s in samples)
        distributions.append(
            {
                "size": size,
                "shape": shape,
                "change_percent": percent,
                "location": location,
                "model": model,
                "failures": sum(not s["passed"] for s in samples),
                "median_seconds": statistics.median(times),
                "p05_seconds": times[int((len(times) - 1) * 0.05)],
                "p95_seconds": times[int((len(times) - 1) * 0.95)],
            }
        )
    return {
        "canonical": canonical_grid,
        "passed": all(r["passed"] for r in (*rows, *warmups)),
        "rows": rows,
        "warmups": warmups,
        "distributions": distributions,
        "method": "Two epochs per sample, identical operators, validation, manifests and demand. "
        "Total includes preparation, independent reference and closure; message-byte "
        "accounting follows timing. Allocation peaks use tracemalloc, not RSS. "
        "SID uses one existing regional executor H; fixed geometry, no network.",
    }
