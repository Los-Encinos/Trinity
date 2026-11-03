"""Matched CRC experiments; canonical grids are independent of historical SID grids."""

import asyncio
import math
import os
import random
import statistics
from time import perf_counter, process_time

from .poisson_resources import process_memory
from .sid import (
    DemandState,
    Derivation,
    ExecutionBinding,
    SidEngine,
    SidPlan,
    VariableDefinition,
    VariableKey,
    compile_plan,
    default_registry,
)
from .sid.cases import energy_case
from .sid.execution import LocalExecutor
from .sid.operators import OperatorRegistry
from .sid.types import ValueType, canonical
from .sid_benchmark import _plan, _reference

MODELS = ("full", "sid", "fifo", "adaptive", "crc", "graph")
SIZES = (16, 64, 256)
NUMERIC_SIZES = (3, 5, 7)
REPETITIONS = 30
SEED = 2601028


def _numeric_case(n, seed):
    import numpy as np
    from scipy.sparse import diags, eye, kron

    from .crc.numeric import world_solver_operator
    from .poisson_spec import NumericArray
    from .world_solver import WorldSolver

    rng = np.random.default_rng(seed)
    line = diags((-np.ones(n - 1), 2 * np.ones(n), -np.ones(n - 1)), (-1, 0, 1), format="csr")
    identity = eye(n, format="csr")
    plane = kron(identity, line) + kron(line, identity)
    matrix = (kron(identity, plane) + kron(line, eye(n * n, format="csr"))).tocsr()
    coordinates = np.indices((n, n, n)).reshape(3, -1).T
    inputs, outputs, definitions, derivations, operators, bindings, values = (
        [],
        [],
        [],
        [],
        [],
        [],
        [],
    )
    for i in range(6):
        source, target = (
            VariableKey("W", "numeric-bench", f"{prefix}{i}") for prefix in ("b", "x")
        )
        inputs.append(source)
        outputs.append(target)
        definitions.extend(
            (
                VariableDefinition(source, "P", ValueType.FLOAT64_ARRAY),
                VariableDefinition(target, "P", ValueType.FLOAT64_ARRAY, role="derived"),
            )
        )
        operator, _ = world_solver_operator(WorldSolver(matrix, coordinates), task_id=f"patch{i}")
        operators.append(operator)
        derivations.append(Derivation(f"solve{i}", operator.operator_id, (source,), (target,)))
        bindings.append(ExecutionBinding(f"solve{i}", ("A", "B", "H")[i % 3], "P", "W"))
        values.append(NumericArray.pack(matrix @ rng.normal(size=n**3)))
    plan = SidPlan("W", "numeric-bench", 1, "P", tuple(definitions), tuple(derivations))
    return (
        compile_plan(plan, OperatorRegistry(operators)),
        tuple(inputs),
        tuple(outputs),
        tuple(values),
        tuple(bindings),
        matrix,
    )


async def sample_crc(*, family, size, shape, capacity, model, repetition, seed=SEED):
    started, cpu = perf_counter(), process_time()
    engine = executor = None
    row = {
        "family": family,
        "size": size,
        "shape": shape,
        "capacity": capacity,
        "model": model,
        "repetition": repetition,
        "seed": seed,
        "passed": False,
        "error": "",
    }
    try:
        case = energy_case()
        if family == "dag":
            plan, sources, outputs = _plan(size, shape, seed)
            compiled = compile_plan(plan, default_registry())
            rng = random.Random(seed)
            values = tuple(rng.randrange(1, 5) for _ in sources)
            bindings = tuple(ExecutionBinding(op, "H", "P", "W") for op in compiled.order)
            matrix = None
        elif family == "poisson":
            compiled, sources, outputs, values, bindings, matrix = _numeric_case(size, seed)
            executor = LocalExecutor(
                capacity, threaded_operators=tuple(d.operator_id for d in compiled.plan.derivations)
            )
        else:
            raise ValueError("unknown CRC benchmark family")
        engine = SidEngine(
            case.registry,
            capacity=capacity,
            selection_policy="sid" if model == "full" else model,
            executor=executor,
            reuse_results=model != "full",
            max_events=1000000,
            max_event_bytes=512 * 1024 * 1024,
        )
        refs = [
            engine.store.source(compiled, k, v, authorizer_id="P")
            for k, v in zip(sources, values, strict=True)
        ]
        row["preparation_seconds"] = perf_counter() - started
        for epoch in range(2):
            current_values = list(values)
            if epoch:
                for i in range(max(1, len(sources) // 2)):
                    if family == "dag":
                        value = values[i] + 1
                    else:
                        from .poisson_spec import NumericArray

                        value = NumericArray.pack(values[i].array() + 1)
                    current_values[i] = value
                    refs[i] = engine.store.source(compiled, sources[i], value, authorizer_id="P")
            eid = engine.open_epoch(
                compiled, refs, outputs=outputs, bindings=bindings, timeout=60.0
            )
            result = await engine.wait(eid)
            if result.state != DemandState.COMPLETED:
                raise ValueError(result.reason)
            if family == "dag":
                current = tuple(
                    v + (1 if epoch and i < max(1, len(sources) // 2) else 0)
                    for i, v in enumerate(values)
                )
                if tuple(r.value for r in result.records) != _reference(
                    compiled.plan, sources, current
                ):
                    raise ValueError("independent DAG reference mismatch")
            else:
                import numpy as np

                residuals = [
                    float(
                        np.linalg.norm(matrix @ r.value.array() - v.array())
                        / np.linalg.norm(v.array())
                    )
                    for r, v in zip(result.records, current_values, strict=True)
                ]
                if max(residuals) > 1e-10:
                    raise ValueError("independent matrix residual mismatch")
                row["relative_residual"] = max(residuals)
            if epoch:
                row.update(
                    executions=result.executions,
                    reuses=result.reuses,
                    first_valid_seconds=engine.runs[eid].first_valid_seconds,
                    latency_seconds=perf_counter() - engine.runs[eid].started,
                )
        row.update(
            passed=True,
            planning_seconds=engine.planning_seconds,
            crc_seconds=engine.crc_seconds,
            compute_wall_sum_seconds=engine.compute_seconds,
            publication_seconds=engine.store.publication_seconds,
        )
    except Exception as error:
        row["error"] = f"{type(error).__name__}: {error}"
    finally:
        closure = perf_counter()
        if engine:
            await engine.close()
            deliveries = [e["message"] for e in engine.events if e["kind"] == "DELIVERY"]
            row.update(
                messages=len(deliveries),
                message_bytes=sum(len(canonical(m).encode()) for m in deliveries),
                pending_peak=engine.host.peak_pending,
                occupied_peak=engine.dispatcher.peak,
            )
            row["passed"] &= (
                not engine.dispatcher.active
                and not engine.dispatcher.queue
                and engine.host.pending == engine.host.live_actors == 0
            )
        if executor:
            executor.close()
        row["closure_seconds"] = perf_counter() - closure
        row["seconds"], row["cpu_seconds"] = perf_counter() - started, process_time() - cpu
        row["process_memory"] = process_memory()
    return row


async def run_crc_benchmark(
    *, sizes=SIZES, numeric_sizes=NUMERIC_SIZES, repetitions=REPETITIONS, capacities=None, sink=None
):
    available = tuple(c for c in (1, 2, 4) if c <= (os.cpu_count() or 1))
    capacities = available if capacities is None else tuple(capacities)
    if (
        type(repetitions) is not int
        or repetitions < 1
        or not capacities
        or any(type(c) is not int or c < 1 for c in capacities)
        or any(type(n) is not int or n < 2 for n in (*sizes, *numeric_sizes))
    ):
        raise ValueError("invalid CRC benchmark grid")
    canonical_grid = (
        tuple(sizes) == SIZES
        and tuple(numeric_sizes) == NUMERIC_SIZES
        and repetitions == REPETITIONS
        and capacities == available
    )
    cells = [("dag", n, shape, 1) for n in sizes for shape in ("fork", "sparse")]
    cells.extend(("poisson", n, "private-worlds", c) for n in numeric_sizes for c in capacities)
    rows, warmups = [], []
    for family, size, shape, capacity in cells:
        for repetition in range(-1, repetitions):
            offset = (repetition + 1) % len(MODELS)
            for model in MODELS[offset:] + MODELS[:offset]:
                row = await sample_crc(
                    family=family,
                    size=size,
                    shape=shape,
                    capacity=capacity,
                    model=model,
                    repetition=repetition,
                    seed=SEED + size * 1000 + max(repetition, 0),
                )
                (warmups if repetition < 0 else rows).append(row)
                if sink:
                    sink(row)
                await asyncio.sleep(0)
    groups = {}
    for row in rows:
        identity = tuple(row[k] for k in ("family", "size", "shape", "capacity", "model"))
        groups.setdefault(identity, []).append(row)
    distributions = []
    for identity, group in groups.items():
        times = sorted(r["seconds"] for r in group)
        distributions.append(
            dict(zip(("family", "size", "shape", "capacity", "model"), identity, strict=True))
            | {
                "median_seconds": statistics.median(times),
                "p05_seconds": times[math.floor((len(times) - 1) * 0.05)],
                "p95_seconds": times[math.floor((len(times) - 1) * 0.95)],
                "failures": sum(not r["passed"] for r in group),
            }
        )
    return {
        "canonical": canonical_grid,
        "passed": all(r["passed"] for r in (*rows, *warmups)),
        "rows": rows,
        "warmups": warmups,
        "distributions": distributions,
        "advantage_observed": None,
        "default_policy_changed": False,
        "method": "Two epochs, 50% sources revised, matched caches, operators, "
        "validation and quotas. "
        "DAG maps to one regional executor (negative geometry control). "
        "Poisson uses six private solver instances on existing modules. "
        "Wall and CPU are distinct; compute wall sums can overlap. "
        "Memory is OS process lifetime peak, not per-sample incremental peak. "
        "End-to-end includes preparation, reference, evidence byte accounting and closure. "
        "No automatic superiority claim from descriptive quantiles; "
        "independent-session paired analysis is required.",
    }
