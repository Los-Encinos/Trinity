"""Incremental DAG experiment with a separate node-by-node recomputation oracle."""

import random
from time import perf_counter

from .cache import ConventionalCache, SidCache
from .domain import Task, validate_instance
from .metrics import Measurements, base_metrics, measured_payload
from .policies import crc_order


def reference(tasks, sources, *, numeric_type="integer"):
    """No SID plans, cache signatures or compiler code are used here."""
    values = {}
    remaining = {t.id: t for t in tasks}
    waiting = {t.id: len(t.deps) for t in tasks}
    children = {t.id: [] for t in tasks}
    for task in tasks:
        for parent in task.deps:
            children[parent].append(task.id)
    queue = [t.id for t in reversed(tasks) if not t.deps]
    while queue:
        task = remaining.pop(queue.pop())
        accumulator = sources[task.source]
        for parent in task.deps:
            accumulator += values[parent]
        values[task.id] = (
            accumulator % 1009 if numeric_type == "integer" else accumulator / (len(task.deps) + 1)
        )
        for child in children[task.id]:
            waiting[child] -= 1
            if waiting[child] == 0:
                queue.append(child)
    if remaining:
        raise ValueError("cyclic reference DAG")
    return values


def evaluate(
    bundle, control, simulation, *, numeric_type="integer", max_history_bytes=256 * 1024**2
):
    m = Measurements()
    start = perf_counter()
    with m.phase("setup"):
        tasks = tuple(Task.load(t) for t in bundle.public["tasks"])
        order = validate_instance(tasks, bundle.public["capacities"], bundle.public["processors"])
        by_id = {t.id: t for t in tasks}
        waiting = {t.id: len(t.deps) for t in tasks}
        children = {t.id: [] for t in tasks}
        for task in tasks:
            for parent in task.deps:
                children[parent].append(task.id)
        ready = sorted(t.id for t in tasks if not t.deps)
        layers = []
        while ready:
            layers.append(ready)
            following = []
            for parent in ready:
                for child in children[parent]:
                    waiting[child] -= 1
                    if waiting[child] == 0:
                        following.append(child)
            ready = sorted(following)
        sources = dict(bundle.public["sources"])
        if numeric_type == "float64":
            sources = {k: v / 7.0 for k, v in sources.items()}
        cache = (
            SidCache(
                tasks,
                reuse=control != "sid_no_reuse",
                numeric_type=numeric_type,
                max_bytes=max_history_bytes,
            )
            if control.startswith("sid")
            else ConventionalCache(control, numeric_type=numeric_type)
        )
        versions = {s: 0 for s in sources}
        rng = random.Random(bundle.seed_environment)
    epochs = []
    correct = True
    previous = {}
    all_orders = []
    # Independent updates remain nested within one experimental instance.
    updates = simulation.get("updates", 20)
    try:
        for index in range(updates + 1):
            with m.phase("update"):
                changed = []
                if index:
                    changed = rng.sample(
                        sorted(sources), max(1, round(len(sources) * simulation["change_fraction"]))
                    )
                    for key in changed:
                        sources[key] += 1
                        versions[key] += 1
                affected = set()
                for key in order:
                    t = by_id[key]
                    if t.source in changed or set(t.deps) & affected:
                        affected.add(key)
                before = (cache.evaluations, cache.hits)
                cache.epoch(sources)
                values = {}
                scheduled = []
                for layer in layers:
                    ready = [by_id[k] for k in layer]
                    if control == "sid_crc":
                        from dataclasses import asdict

                        ids = crc_order([asdict(t) for t in ready], epoch=index)
                        ready = [by_id[k] for k in ids]
                    for task in ready:
                        values[task.id] = cache.evaluate(
                            task.id, task.deps, sources[task.source], versions[task.source]
                        )
                        scheduled.append(task.id)
                executed = cache.evaluations - before[0]
                hits = cache.hits - before[1]
            with m.phase("oracle"):
                expected = reference(tasks, sources, numeric_type=numeric_type)
                if numeric_type == "integer":
                    correct = correct and values == expected
                else:
                    import math

                    correct = correct and all(
                        math.isclose(values[k], expected[k], rel_tol=1e-12, abs_tol=1e-12)
                        for k in values
                    )
            epochs.append(
                {
                    "index": index,
                    "changed_sources": changed,
                    "affected": sorted(affected),
                    "executed": executed,
                    "reused": hits,
                    "additional_invalidations": max(0, executed - len(affected)) if index else 0,
                    "values": values,
                    "changed_values": [k for k in order if previous.get(k) != values[k]],
                }
            )
            all_orders.append(scheduled)
            previous = values
    finally:
        if hasattr(cache, "close"):
            cache.close()
    m.counts = {
        "evaluations": cache.evaluations,
        "reuses": cache.hits,
        "oracle_evaluations": len(tasks) * len(epochs),
    }
    seconds = perf_counter() - start - m.wall.get("oracle", 0.0)
    base_metrics(
        m,
        correct=correct,
        success=correct,
        published=len(tasks) * len(epochs),
        violations=0,
        size=len(tasks),
        seconds=seconds,
    )
    m.put(
        "EST-07",
        100 * cache.hits / max(1, cache.hits + cache.misses),
        "%",
        denominator=cache.hits + cache.misses,
    )
    m.put("CAL-04", 0 if correct else 1, "mismatched DAG result sets")
    return {
        "success": correct,
        "correct": correct,
        "metrics": m.finish(),
        "measurements": measured_payload(m),
        "logical": {"epochs": epochs, "orders": all_orders},
        "trace": [],
        "primary": {"update_s": m.wall["update"], "evaluations": cache.evaluations},
        "dimensions": {
            "nodes": len(tasks),
            "edges": sum(len(t.deps) for t in tasks),
            "updates": updates,
            "sid_history_budget_bytes": max_history_bytes if control.startswith("sid") else None,
        },
    }
