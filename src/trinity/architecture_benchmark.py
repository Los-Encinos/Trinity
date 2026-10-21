"""Preregistered integer reduction comparators; report overhead without speed claims."""

import asyncio
import statistics
import tracemalloc
from dataclasses import asdict, dataclass
from time import perf_counter

from .architecture_cases import regional_structure
from .runtime import ActorRuntime, TaskContract

MODELS = ("trinity", "graph", "hierarchy")


@dataclass(slots=True)
class ReductionMeter:
    additions: int = 0
    messages: int = 0
    active: int = 0
    peak_active: int = 0
    pending: int = 0
    peak_pending: int = 0

    def reduce(self, values):
        values = tuple(values)
        if not values:
            raise ValueError("empty reduction")
        total = values[0]
        for value in values[1:]:
            total += value
            self.additions += 1
        return total

    def enter(self):
        self.active += 1
        self.peak_active = max(self.peak_active, self.active)

    def leave(self):
        self.active -= 1

    def sent(self):
        self.messages += 1
        self.pending += 1
        self.peak_pending = max(self.peak_pending, self.pending)


async def _graph(values, meter):
    queue = asyncio.Queue(maxsize=2 * len(values))
    release = asyncio.Event()
    started = asyncio.Event()
    ready = 0

    async def produce(value):
        nonlocal ready
        meter.enter()
        try:
            ready += 1
            if ready == len(values):
                started.set()
            await release.wait()
            meter.sent()
            queue.put_nowait(value)
        finally:
            meter.leave()

    async with asyncio.TaskGroup() as group:
        for value in values:
            group.create_task(produce(value))
        await started.wait()
        release.set()
        received = []
        meter.enter()  # aggregator is an active work module, root is orchestration
        try:
            for _ in values:
                received.append(await queue.get())
                meter.pending -= 1
            return meter.reduce(received)
        finally:
            meter.leave()


async def _hierarchy(values, meter):
    """Leaves produce concurrently; bounded-arity coordinators run in waves.

    Waves keep active work modules <= N+2 without reserving all waiting internal
    nodes. Every actual queue edge is counted, including partial-result edges.
    """
    current = tuple(values)
    first = True
    while len(current) > 1:
        queue = asyncio.Queue(maxsize=2 * len(values))
        release = asyncio.Event()
        started = asyncio.Event()
        ready = 0
        count = len(current)

        async def produce(
            index, value, *, count=count, started=started, release=release, queue=queue
        ):
            nonlocal ready
            meter.enter()
            try:
                ready += 1
                if ready == count:
                    started.set()
                await release.wait()
                meter.sent()
                queue.put_nowait((index, value))
            finally:
                meter.leave()

        async with asyncio.TaskGroup() as group:
            for index, value in enumerate(current):
                group.create_task(produce(index, value))
            await started.wait()
            release.set()
            received = {}
            meter.enter()
            try:
                for _ in current:
                    index, value = await queue.get()
                    received[index] = value
                    meter.pending -= 1
                ordered = tuple(received[i] for i in range(len(current)))
                current = tuple(meter.reduce(ordered[i : i + 4]) for i in range(0, len(ordered), 4))
            finally:
                meter.leave()
        first = False
    assert not first
    return current[0]


async def _trinity(values, meter):
    setup_start = perf_counter()
    structure = regional_structure(len(values))
    async with ActorRuntime(
        structure, max_pending=2 * len(values), operator=meter.reduce
    ) as runtime:
        runtime.open_task(
            TaskContract(
                "reduction",
                "main",
                "h",
                tuple(f"p{i}" for i in range(len(values))),
                len(values) * (len(values) + 1) // 2,
                "reduction",
                timeout=30,
            ),
            authorizer_id="root",
        )
        geometry_seconds = perf_counter() - setup_start
        release, started = asyncio.Event(), asyncio.Event()
        ready = 0

        async def produce(index, value):
            nonlocal ready
            meter.enter()
            try:
                ready += 1
                if ready == len(values):
                    started.set()
                await release.wait()
                meter.messages += 1
                await runtime.send(runtime.message("reduction", f"p{index}", value))
                delivered = await runtime.receive_result("reduction", f"p{index}")
                if delivered.status != "complete":
                    raise RuntimeError("participant did not receive its regional result")
            finally:
                meter.leave()

        async with asyncio.TaskGroup() as group:
            for i, value in enumerate(values):
                group.create_task(produce(i, value))
            await started.wait()
            release.set()
            meter.enter()  # active regional coordinator
            try:
                result = await runtime.wait_result("reduction")
            finally:
                meter.leave()
        # Count actual regional result deliveries and the envelope report.
        meter.messages += sum(e["kind"] == "REGIONAL_RESULT" for e in runtime.events)
        runtime.authorize_report("h", "root", result)
        meter.messages += 1
        meter.peak_pending = runtime.peak_pending
        if result.status != "complete":
            raise RuntimeError(result.validation)
    if runtime.live_actors:
        raise RuntimeError("actors leaked")
    return result.value, geometry_seconds


async def measure_reduction(model, size):
    """One sequential measurement, including setup and cleanup; no global task leaks."""
    if model not in MODELS or type(size) is not int or size < 2:
        raise ValueError("unknown model or invalid size")
    if tracemalloc.is_tracing():
        raise RuntimeError("benchmark requires exclusive tracemalloc ownership")
    meter = ReductionMeter()
    baseline = asyncio.all_tasks()
    tracemalloc.start()
    start = perf_counter()
    row = {
        "model": model,
        "size": size,
        "geometry_seconds": 0.0,
        "passed": False,
        "error": None,
        "expected": size * (size + 1) // 2,
        "budget": {"max_modules": size + 2, "max_tier": 100, "max_pending": 2 * size},
    }
    try:
        async with asyncio.timeout(30):
            values = tuple(range(1, size + 1))
            if model == "trinity":
                value, row["geometry_seconds"] = await _trinity(values, meter)
            else:
                value = await (
                    _graph(values, meter) if model == "graph" else _hierarchy(values, meter)
                )
                meter.messages += 1  # certified root output, same accounting boundary
            row["value"] = value
            row["passed"] = (
                value == row["expected"]
                and meter.additions == size - 1
                and meter.peak_active <= size + 2
                and meter.peak_pending <= 2 * size
                and meter.active == 0
                and meter.pending == 0
            )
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
    row.update(asdict(meter))
    return row


def distributions(rows):
    summaries = []
    for size, model in sorted({(r["size"], r["model"]) for r in rows}):
        group = [r for r in rows if r["size"] == size and r["model"] == model]
        summary = {
            "size": size,
            "model": model,
            "runs": len(group),
            "failures": sum(not r["passed"] for r in group),
        }
        for key in ("seconds", "python_peak_bytes", "geometry_seconds", "messages", "peak_active"):
            values = sorted(r[key] for r in group)

            def percentile(p, values=values):
                position = (len(values) - 1) * p
                index = int(position)
                return values[index] + (values[min(index + 1, len(values) - 1)] - values[index]) * (
                    position - index
                )

            summary[key] = {
                "min": min(values),
                "median": statistics.median(values),
                "max": max(values),
                "p05": percentile(0.05),
                "p95": percentile(0.95),
            }
        summaries.append(summary)
    return summaries


async def run_benchmark(*, sizes=(16, 64, 256), repetitions=30):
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
            order = MODELS[repetition % 3 :] + MODELS[: repetition % 3]
            for model in order:
                row = await measure_reduction(model, size)
                row["repetition"] = repetition
                rows.append(row)
    return {
        "canonical": tuple(sizes) == (16, 64, 256) and repetitions == 30,
        "passed": all(r["passed"] for r in rows),
        "rows": rows,
        "distributions": distributions(rows),
        "sizes": list(sizes),
        "repetitions": repetitions,
        "interpretation": "coordination overhead only; no advantage claim",
    }
