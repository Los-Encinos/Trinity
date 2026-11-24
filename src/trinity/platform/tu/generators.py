"""Reserved seed addresses and frozen, finite workload definitions."""

import random
from dataclasses import asdict

from trinity.qcd.audit import digest, stable_seed

from .contracts import InstanceBundle
from .domain import Task


def generate(experiment, size, family, seed, simulation):
    rng = random.Random(seed)
    s = simulation
    regions = s["regions"]
    resources = s["resources"]
    processors = s["processors"]
    tasks = []
    source_count = (
        min(size, max(100, min(1000, size // 4)))
        if experiment in ("TU-P02", "TU-T07")
        else min(32, max(1, size // 4))
    )
    sources = {f"s{i}": rng.randrange(1, 10) for i in range(source_count)}
    count = size + (max(1, size // 4) if experiment == "TU-T07" else 0)
    for i in range(count):
        name = f"t{i:06}"
        if experiment == "TU-P05":
            deps = ()
        else:
            lo = max(0, i - 16) if family == "layered" else 0
            choices = range(lo, i)
            if family == "fork" and i > 0:
                choices = [max(0, (i - 1) // 4)]
            deps = tuple(
                f"t{j:06}" for j in sorted(rng.sample(choices, min(len(choices), s["fan_in"])))
            )
        demand = [0] * resources
        demand[i % resources] = 1
        if family == "high" and resources > 1:
            demand[(i + 1) % resources] = 1
        release = 0
        if experiment == "TU-P05":
            release = int(i * (1 if family == "high" else 3 if family == "medium" else 8))
        if i >= size:
            release = s["horizon"] * 2 // 5
        duration = rng.randint(1, s["duration_max"])
        tasks.append(
            Task(
                name,
                deps,
                list(sources)[i % len(sources)],
                duration,
                release,
                tuple(demand),
                i % regions,
                float(rng.randint(1, 10)) * (2 if i >= size else 1),
                release + duration * rng.randint(1, 5),
                rng.random() > 0.1 if experiment == "TU-P05" else True,
            )
        )
    graph = []
    # A directed ring ensures reachability. Extra links have explicit permissions.
    for i in range(regions):
        graph.extend(((i, (i + 1) % regions, 1.0), ((i + 1) % regions, i, 1.0)))
    for _ in range(regions * 2):
        a, b = rng.sample(range(regions), 2) if regions > 1 else (0, 0)
        graph.append((a, b, float(rng.randint(1, 10))))
    graph = tuple(
        (a, b, min(w for x, y, w in graph if (x, y) == (a, b)))
        for a, b in sorted({(a, b) for a, b, _ in graph})
    )
    events = []
    h = s["horizon"]
    changed = sorted(
        rng.sample(sorted(sources), max(1, round(len(sources) * s["change_fraction"])))
    )
    if experiment in ("TU-P06", "TU-T07"):
        points = [max(1, h * k // 10) for k in (1, 2, 3, 4, 5, 6, 7, 8)]
        failed = rng.randrange(processors)
        events = [
            {"tick": points[0], "kind": "fail", "target": failed},
            {"tick": points[1], "kind": "source", "sources": changed},
            {
                "tick": points[5] if family != "mild" else points[2],
                "kind": "restore",
                "target": failed,
            },
        ]
        if experiment == "TU-P06":
            failures = round(processors * s["failure_fraction"])
            if not failures:
                events = [e for e in events if e["kind"] == "source"]
            for p in range(1, failures):
                events.extend(
                    (
                        {"tick": points[0], "kind": "fail", "target": (failed + p) % processors},
                        {
                            "tick": points[5] if family != "mild" else points[2],
                            "kind": "restore",
                            "target": (failed + p) % processors,
                        },
                    )
                )
        else:
            events.extend(
                (
                    {"tick": points[2], "kind": "remove_edge", "edge": [0, 1, 1.0]},
                    {"tick": points[3], "kind": "arrive"},
                    {"tick": points[4], "kind": "revoke", "target": tasks[-1].id},
                    {"tick": points[6], "kind": "restore_edge", "edge": [0, 1, 2.0]},
                    {"tick": points[7], "kind": "source", "sources": changed},
                )
            )
    public = {
        "tasks": [asdict(t) for t in tasks],
        "sources": sources,
        "processors": [[p, p % regions] for p in range(processors)],
        "capacities": [s["capacity"]] * resources,
        "graph": graph,
        "horizon": h,
        "levels": s["levels"],
        "growth_enabled": s["recursion"],
        "messages": [
            {
                "id": "message:" + t.id,
                "source": t.region,
                "destination": (t.region + 1) % regions,
                "permitted": True,
                "bytes": 64,
            }
            for t in tasks
        ]
        if experiment == "TU-T07"
        else [],
        "grants": {t.id: [i for i, d in enumerate(t.demand) if d and t.permitted] for t in tasks},
        "incompatibilities": [(tasks[i].id, tasks[i + 1].id) for i in range(0, len(tasks) - 1, 7)]
        if experiment == "TU-P05"
        else [],
    }
    identity = f"{experiment}:{family}:n{size}:{seed}"
    return InstanceBundle(
        experiment,
        identity,
        seed,
        public,
        {"generator": "tu-generator-v1"},
        tuple(sorted(events, key=lambda e: e["tick"])),
    )


def seed_for(config, size, family, index, split):
    return stable_seed(config["experiment_id"], size, family, index, split, master=config["seed"])


def manual_schedule():
    tasks = [
        Task(name, deps, "x", d, 0, (1,), 0)
        for name, deps, d in (
            ("A", (), 3),
            ("B", ("A",), 5),
            ("C", ("A",), 2),
            ("D", ("B", "C"), 4),
            ("E", ("D",), 1),
        )
    ]
    return {
        "tasks": [asdict(t) for t in tasks],
        "sources": {"x": 1},
        "capacities": [2],
        "processors": [[0, 0], [1, 0]],
        "graph": [],
        "horizon": 30,
        "levels": 2,
    }


def public_hash(bundle):
    return digest(bundle.public)
