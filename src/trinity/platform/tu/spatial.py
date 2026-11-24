"""General point queries and versioned weighted routing experiments."""

import itertools
import math
from dataclasses import asdict, dataclass, replace
from time import perf_counter

import numpy as np

from trinity.p6.spatial import BVHIndex, SphereIndex, covers
from trinity.qcd.audit import digest

from .metrics import Measurements, base_metrics, measured_payload
from .routing import HierarchicalRouter, enumerate_paths, reference_distance, shortest_path


@dataclass(frozen=True)
class SpatialModule:
    id: str
    center: tuple[float, float, float]
    radius: float
    host: str

    @property
    def semantic_id(self):
        return self.id


def reference_cover(modules, point):
    # Scalar norm, independent of the production NumPy predicate and indices.
    return tuple(
        sorted(
            m.id
            for m in modules
            if math.sqrt(
                sum((float(x) - float(y)) ** 2 for x, y in zip(point, m.center, strict=True))
            )
            <= m.radius * (1 + 1e-12)
        )
    )


@dataclass(frozen=True)
class QuerySnapshot:
    revision: int
    source_hash: str
    queries: tuple
    answers: tuple
    hosts: tuple

    def query(self, point, revision):
        if revision != self.revision:
            raise ValueError("stale spatial snapshot")
        key = tuple(point)
        try:
            return self.answers[self.queries.index(key)]
        except ValueError as error:
            raise ValueError("query outside declared compiled set") from error


def compile_queries(modules, queries, revision):
    return QuerySnapshot(
        revision,
        digest([asdict(m) for m in modules]),
        tuple(map(tuple, queries)),
        tuple(tuple(sorted(m.id for m in modules if covers(m, p))) for p in queries),
        tuple((m.id, m.host) for m in modules),
    )


class GridIndex:
    """A general spatial hash whose buckets cover complete sphere AABBs."""

    def __init__(self, modules, cell=2.0):
        self.cell = cell
        self.buckets = {}
        self.checks = 0
        for module in modules:
            bounds = [
                range(
                    math.floor((x - module.radius * (1 + 1e-12)) / cell),
                    math.floor((x + module.radius * (1 + 1e-12)) / cell) + 1,
                )
                for x in module.center
            ]
            for key in itertools.product(*bounds):
                self.buckets.setdefault(key, []).append(module)

    def query(self, point):
        items = self.buckets.get(tuple(math.floor(x / self.cell) for x in point), ())
        self.checks += len(items)
        return tuple(sorted(m.id for m in items if covers(m, point)))


def prepare_coverage(config, size, family, seed):
    rng = np.random.default_rng(seed)
    s = config["simulation"]
    centers = (
        rng.uniform(-10, 10, (size, 3)) if family != "clustered" else rng.normal(0, 2, (size, 3))
    )
    modules = tuple(
        SpatialModule(f"m{i}", tuple(c), float(rng.uniform(0.5, 2)), f"h{i % 4}")
        for i, c in enumerate(centers)
    )
    queries = rng.uniform(-12, 12, (s["queries"], 3))
    # Include centers, exact boundaries, coincidences and empty coverage.
    queries[: min(3, len(queries))] = np.array(
        [
            modules[0].center,
            np.array(modules[0].center) + [modules[0].radius, 0, 0],
            [100.0, 100.0, 100.0],
        ]
    )[: min(3, len(queries))]
    if family == "boundary":
        for i in range(len(queries)):
            module = modules[i % size]
            queries[i] = np.array(module.center) + [module.radius, 0, 0]
    return {"modules": [asdict(module) for module in modules], "queries": queries.tolist()}


def coverage(config, size, family, seed, control, *, instance=None):
    m = Measurements()
    started = perf_counter()
    s = config["simulation"]
    with m.phase("load"):
        public = (
            prepare_coverage(config, size, family, seed) if instance is None else instance.public
        )
        modules = tuple(
            SpatialModule(v["id"], tuple(v["center"]), v["radius"], v["host"])
            for v in public["modules"]
        )
        queries = np.array(public["queries"])
    results = []
    checks = 0
    revision = 0
    for batch in range(3):
        if batch:
            with m.phase("update"):
                count = max(1, int(size * s["change_fraction"]))
                modules = tuple(
                    replace(
                        module,
                        center=tuple(np.array(module.center) + [0.25, 0, 0]),
                        host=f"h{(batch + 1) % 4}",
                    )
                    if i < count
                    else module
                    for i, module in enumerate(modules)
                )
                revision += 1
        with m.phase("setup" if batch == 0 else "index_update"):
            if control == "compiled":
                index = compile_queries(modules, queries, revision)
            else:
                index = {"scan": SphereIndex, "bvh": BVHIndex, "region_map": GridIndex}[control](
                    modules
                )
        answers = []
        # This ratio changes actual query work while charging every build/update.
        for _ in range(s["query_update_ratio"]):
            for point in queries:
                with m.phase("query"):
                    answer = (
                        index.query(tuple(point), revision)
                        if control == "compiled"
                        else index.query(tuple(point))
                    )
                answers.append(tuple(sorted(answer)))
        with m.phase("oracle"):
            expected = [reference_cover(modules, p) for p in queries] * s["query_update_ratio"]
        results.append(
            {
                "revision": revision,
                "source_hash": digest([asdict(v) for v in modules]),
                "hosts": [(v.id, v.host) for v in modules],
                "answers": answers,
                "valid": answers == expected,
            }
        )
        checks += getattr(index, "checks", size * len(queries) if control == "compiled" else 0)
    correct = all(r["valid"] for r in results)
    n = 3 * len(queries) * s["query_update_ratio"]
    m.counts = {"containment_or_index_checks": checks, "queries": n, "index_versions": 3}
    seconds = perf_counter() - started - m.wall.get("oracle", 0.0)
    base_metrics(
        m, correct=correct, success=correct, published=n, violations=0, size=size, seconds=seconds
    )
    m.put(
        "EST-03",
        checks,
        "index/containment checks",
        method="includes compiled preparation; counts raw index predicates",
    )
    m.put(
        "EST-10",
        sum(v for k, v in m.wall.items() if k in ("setup", "update", "index_update", "query")),
        "s",
    )
    return {
        "success": correct,
        "correct": correct,
        "metrics": m.finish(),
        "measurements": measured_payload(m),
        "logical": {"versions": results},
        "trace": [],
        "primary": {"amortized_query_s": seconds / n},
        "dimensions": {"modules": size, "queries": n, "updates": 2},
        "index_scope": "declared finite query set"
        if control == "compiled"
        else "general new point queries",
    }


def prepare_routes(config, size, family, seed):
    rng = np.random.default_rng(seed)
    s = config["simulation"]
    edges = {(i, (i + 1) % size): float(rng.integers(1, 5)) for i in range(size)}
    count = size * (4 if family == "sparse" else min(size, 32))
    for _ in range(count):
        a, b = map(int, rng.integers(0, size, 2))
        if a != b:
            edges[a, b] = float(rng.integers(0, 20))
    queries = [tuple(map(int, rng.integers(0, size, 2))) for _ in range(s["queries"])]
    return {"graph": [(a, b, w) for (a, b), w in sorted(edges.items())], "queries": queries}


def routes(config, size, family, seed, control, *, instance=None):
    m = Measurements()
    started = perf_counter()
    s = config["simulation"]
    with m.phase("setup"):
        public = prepare_routes(config, size, family, seed) if instance is None else instance.public
        edges = {(a, b): w for a, b, w in public["graph"]}
        queries = public["queries"]
    rows = []
    expanded = 0
    for revision in range(3):
        with m.phase("update"):
            if revision and edges:
                for key in sorted(edges)[: max(1, int(len(edges) * s["change_fraction"]))]:
                    edges.pop(key)
            graph = tuple((a, b, w) for (a, b), w in sorted(edges.items()))
            index = HierarchicalRouter(graph) if control == "hierarchical" else None
        for source, destination in queries:
            with m.phase("query"):
                path, cost, visits = (
                    index.query(source, destination)
                    if index
                    else shortest_path(graph, source, destination)
                )
            expanded += visits
            with m.phase("oracle"):
                reference = reference_distance(graph, source, destination)
                if size <= 8 and reference != enumerate_paths(graph, source, destination):
                    raise ValueError("independent routing references disagree")
            rows.append(
                {
                    "revision": revision,
                    "graph_hash": digest(graph),
                    "source": source,
                    "destination": destination,
                    "path": path,
                    "cost": cost,
                    "reference": reference,
                    "valid": cost == reference,
                }
            )
    correct = all(row["valid"] for row in rows)
    costs = [r["cost"] for r in rows if r["cost"] is not None]
    m.counts = {"route_expansions": expanded, "queries": len(rows)}
    seconds = perf_counter() - started - m.wall.get("oracle", 0.0)
    base_metrics(
        m,
        correct=correct,
        success=correct,
        published=len(rows),
        violations=0,
        size=size,
        seconds=seconds,
    )
    m.put("CAL-01", sum(costs) / max(1, len(costs)), "edge weight", denominator=len(costs))
    return {
        "success": correct,
        "correct": correct,
        "metrics": m.finish(),
        "measurements": measured_payload(m),
        "logical": {"queries": rows},
        "trace": [],
        "primary": {
            "route_cost": sum(costs) / len(costs) if costs else None,
            "query_s": m.wall["query"],
        },
        "dimensions": {"nodes": size, "edges": len(edges), "queries": len(rows)},
        "hierarchy_algorithm": (
            "exact cluster-boundary overlay with local shortest-path witnesses; no A*"
        ),
    }
