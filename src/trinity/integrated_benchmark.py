"""Input-only arithmetic DAG comparison with identical operators and verification.

Graph uses a central worker; hierarchy has four manager/worker branches. Every
counted edge is a real queue admission. Times include construction and cleanup;
Python memory includes in-process evidence collection, not operating-system RSS.
"""

import asyncio
import hashlib
import json
import tracemalloc
from dataclasses import asdict
from time import perf_counter

from .architecture_benchmark import distributions
from .architecture_cases import regional_structure
from .engine import TrinityEngine
from .integrated_cases import arithmetic_flow, independent_oracle
from .structure import StructuralRegistry
from .task_spec import (
    ArithmeticOperators,
    ArithmeticVerifier,
    Certificate,
    Dependency,
    ExecutionBudget,
)

MODELS = ("trinity", "graph", "hierarchy")


def engine_evidence(engine):
    """Intern immutable certificates once instead of repeating them in every result."""
    certificates = {
        n.certificate.digest: asdict(n.certificate)
        for run in engine.runs.values()
        for n in run.operations.values()
        if n.certificate
    }
    events = []
    for event in engine.events:
        copy = dict(event)
        if event["kind"] == "DELIVERY":
            message = dict(event["message"])
            payload = dict(message["payload"])
            if "certificate" in payload:
                certificate = Certificate(**payload.pop("certificate"))
                payload["certificate_ref"] = certificate.digest
            message["payload"] = payload
            copy["message"] = message
        events.append(copy)
    return {
        "events": events,
        "certificates": certificates,
        "tasks": {i: engine.progress(i) for i in engine.runs},
        "relations": [asdict(r) for r in engine.relations.values()],
        "structure": asdict(engine.structure),
        "contracts": {i: asdict(r.spec) for i, r in engine.runs.items()},
        "results": {
            i: asdict(r.future.result()) for i, r in engine.runs.items() if r.future.done()
        },
        "structure_version": engine.version,
        "modules": len(engine.structure.modules),
        "births": engine.births,
        "reuses": engine.reuses,
        "pending": engine._pending,
        "reservations": engine.reservations,
        "live_actors": engine.live_actors,
    }


class _Operators(ArithmeticOperators):
    def __init__(self):
        self.calls = 0

    def evaluate(self, operator, values):
        self.calls += 1
        return super().evaluate(operator, values)


class _Conventional:
    def __init__(self, model, operators, budget):
        self.model, self.operators, self.budget = model, operators, budget
        self.branches = 1 if model == "graph" else 4
        self.pending = self.peak_pending = self.messages = 0
        self.events, self.actors, self.certificates = [], [], {}
        self.verifier = ArithmeticVerifier()

    def put(self, queue, value, kind):
        if self.pending >= self.budget.max_pending:
            raise ValueError("pending budget exhausted")
        queue.put_nowait(value)
        self.messages += 1
        self.pending += 1
        self.peak_pending = max(self.peak_pending, self.pending)
        self.events.append({"sequence": self.messages, "kind": kind, "operation_id": value[0].id})

    async def get(self, queue):
        value = await queue.get()
        self.pending -= 1
        queue.task_done()
        return value

    async def worker(self, inbound, outbound):
        while True:
            operation, values, dependencies, revision, task_id = await self.get(inbound)
            value = self.operators.evaluate(operation.operator, values)
            certificate = Certificate(
                operation.id, operation.operator, values, dependencies, value, revision, task_id
            )
            if not self.verifier.verify(
                certificate, operation, values, dependencies, revision, task_id
            ):
                raise ValueError("independent certificate check failed")
            self.certificates[certificate.digest] = asdict(certificate)
            self.put(outbound, (operation, certificate), "RESULT")

    async def manager(self, inbound, work, replies, root):
        while True:
            request = await self.get(inbound)
            self.put(work, request, "FORWARD_ASSIGN")
            response = await self.get(replies)
            self.put(root, response, "FORWARD_RESULT")

    async def execute(self, spec):
        root = asyncio.Queue(maxsize=self.budget.max_pending)
        inputs = []
        for _ in range(self.branches):
            assignment = asyncio.Queue(maxsize=self.budget.max_pending)
            inputs.append(assignment)
            if self.model == "graph":
                self.actors.append(asyncio.create_task(self.worker(assignment, root)))
            else:
                work = asyncio.Queue(maxsize=self.budget.max_pending)
                replies = asyncio.Queue(maxsize=self.budget.max_pending)
                self.actors.append(asyncio.create_task(self.worker(work, replies)))
                self.actors.append(
                    asyncio.create_task(self.manager(assignment, work, replies, root))
                )
        results = {}
        try:
            while len(results) < len(spec.operations):
                ready = [
                    op
                    for op in spec.operations
                    if op.id not in results
                    and all(
                        not isinstance(x, Dependency) or x.operation_id in results
                        for x in op.inputs
                    )
                ]
                for index, operation in enumerate(ready):
                    values = tuple(
                        results[x.operation_id].value if isinstance(x, Dependency) else x
                        for x in operation.inputs
                    )
                    dependencies = tuple(
                        results[x.operation_id].digest
                        for x in operation.inputs
                        if isinstance(x, Dependency)
                    )
                    self.put(
                        inputs[index % len(inputs)],
                        (operation, values, dependencies, spec.revision, spec.id),
                        "TASK_ASSIGN",
                    )
                for _ in ready:
                    operation, certificate = await self.get(root)
                    results[operation.id] = certificate
            return results[spec.output_id].value
        finally:
            for actor in self.actors:
                actor.cancel()
            await asyncio.gather(*self.actors, return_exceptions=True)


async def measure_flow(model, size):
    if model not in MODELS:
        raise ValueError("unknown comparison model")
    if tracemalloc.is_tracing():
        raise RuntimeError("benchmark requires exclusive tracemalloc ownership")
    spec = arithmetic_flow(size, timeout=30)
    reference = independent_oracle(spec)  # never passed to the tested executors
    budget = ExecutionBudget()
    operators = _Operators()
    baseline = asyncio.all_tasks()
    row = {
        "model": model,
        "size": size,
        "budget": asdict(budget),
        "passed": False,
        "error": None,
        "geometry_seconds": 0.0,
        "births": 0,
        "reuses": 0,
        "messages": 0,
        "peak_pending": 0,
        "peak_active": 0,
        "modules": 0,
        "contract_sha256": hashlib.sha256(
            json.dumps(asdict(spec), sort_keys=True).encode()
        ).hexdigest(),
    }
    tracemalloc.start()
    start = perf_counter()
    try:
        async with asyncio.timeout(30):
            if model == "trinity":
                geometry = perf_counter()
                registry = StructuralRegistry.from_snapshot(regional_structure(size))
                row["geometry_seconds"] = perf_counter() - geometry
                async with TrinityEngine(registry, budget=budget, operators=operators) as engine:
                    engine.submit(spec)
                    result = await engine.wait(spec.id)
                    value = result.value
                    if result.status != "completed":
                        raise RuntimeError(result.validation)
                evidence = engine_evidence(engine)
                row.update(
                    messages=sum(e["kind"] == "DELIVERY" for e in engine.events),
                    peak_pending=engine.peak_pending,
                    peak_active=len(engine._actors),
                    modules=engine.peak_modules,
                    births=engine.births,
                    reuses=engine.reuses,
                )
                row["geometry_seconds"] += engine.geometry_seconds
                settled = engine.reservations == engine._pending == engine.live_actors == 0
            else:
                executor = _Conventional(model, operators, budget)
                value = await executor.execute(spec)
                row.update(
                    messages=executor.messages,
                    peak_pending=executor.peak_pending,
                    peak_active=1 + len(executor.actors),
                    modules=1 + len(executor.actors),
                )
                settled = executor.pending == 0 and all(t.done() for t in executor.actors)
                evidence = {
                    "events": executor.events,
                    "certificates": executor.certificates,
                    "pending": executor.pending,
                    "live_actors": 0,
                }
            row["value"] = value
            row["operator_calls"] = operators.calls
            node_values = {c["operation_id"]: c["value"] for c in evidence["certificates"].values()}
            row["all_node_values_correct"] = node_values == reference
            row["passed"] = (
                type(value) is type(reference[spec.output_id])
                and value == reference[spec.output_id]
                and settled
                and operators.calls == len(spec.operations)
                and row["peak_pending"] <= budget.max_pending
                and row["modules"] <= budget.max_modules
                and row["all_node_values_correct"]
            )
            row["evidence"] = evidence
    except Exception as error:
        row["error"] = f"{type(error).__name__}: {error}"
    finally:
        row["seconds"] = perf_counter() - start
        _, row["python_peak_bytes"] = tracemalloc.get_traced_memory()
        tracemalloc.stop()
    leaked = asyncio.all_tasks() - baseline
    row["leaked_tasks"] = len(leaked)
    if leaked:
        for task in leaked:
            task.cancel()
        await asyncio.gather(*leaked, return_exceptions=True)
        row["passed"] = False
    return row


async def run_flow_benchmark(*, sizes=(16, 64, 256), repetitions=30):
    if (
        type(repetitions) is not int
        or repetitions < 1
        or not sizes
        or len(set(sizes)) != len(sizes)
        or any(type(n) is not int or n < 2 for n in sizes)
    ):
        raise ValueError("unique sizes >=2 and positive repetitions required")
    rows = []
    for size in sizes:
        for repetition in range(repetitions):
            for model in MODELS[repetition % 3 :] + MODELS[: repetition % 3]:
                row = await measure_flow(model, size)
                row["repetition"] = repetition
                rows.append(row)
    summaries = distributions(rows)
    for summary in summaries:
        group = [r for r in rows if r["size"] == summary["size"] and r["model"] == summary["model"]]
        for key in ("modules", "births", "reuses", "operator_calls", "peak_pending"):
            values = sorted(r.get(key, 0) for r in group)
            summary[key] = {"min": min(values), "max": max(values)}
    equal_contracts = all(
        len({r["contract_sha256"] for r in rows if r["size"] == size}) == 1 for size in sizes
    )
    return {
        "canonical": tuple(sizes) == (16, 64, 256) and repetitions == 30,
        "passed": all(r["passed"] for r in rows) and equal_contracts,
        "equal_contracts": equal_contracts,
        "rows": rows,
        "distributions": summaries,
        "sizes": list(sizes),
        "repetitions": repetitions,
        "accounting": "actual queue admissions; setup, validation, trace and cleanup included",
    }
