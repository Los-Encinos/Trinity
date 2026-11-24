"""Small deterministic acceptance cases. No scientific campaign is launched here."""

import copy
from dataclasses import asdict

import numpy as np

from trinity.qcd.audit import digest

from .cache import SidCache
from .config import resolve
from .contracts import InstanceBundle, Proposal
from .domain import EventWorld, Task
from .execution import simulate, validate_schedule
from .generators import generate, manual_schedule
from .optimization import solve_schedule
from .routing import enumerate_paths, shortest_path
from .selection import candidate_scores, select, train_models
from .spatial import GridIndex, SpatialModule, compile_queries, reference_cover


def _assert(value, message):
    if not value:
        raise AssertionError(message)


def p01():
    config = resolve({})
    public = manual_schedule()
    bundle = InstanceBundle("TU-P01", "A-E", 1, public, {})
    result = simulate(bundle, "sid_crc", config)
    _assert(
        result["correct"] and result["primary"]["makespan"] == 13,
        "manual schedule must have makespan 13",
    )
    optimal = solve_schedule(tuple(Task.load(t) for t in public["tasks"]), (2,), 2, timeout=10)
    _assert(optimal["optimal"] and abs(optimal["objective"] - 13) < 1e-8, "MILP certificate")
    bad = copy.deepcopy(result["trace"])
    next(r for r in bad if r["kind"] == "dispatch")["end"] += 1
    _assert(not validate_schedule(public, bad)["pass"], "interval corruption not detected")
    _assert(
        not validate_schedule(public, [], require_all=True)["pass"], "omitted tasks not detected"
    )
    return {"pass": True, "makespan": 13, "solver": optimal}


def p02():
    tasks = tuple(
        Task(name, deps, source, 1, 0, (1,), 0)
        for name, deps, source in (
            ("A", (), "x"),
            ("B", ("A",), "y"),
            ("C", (), "z"),
            ("D", ("B", "C"), "y"),
            ("E", ("D",), "x"),
        )
    )
    traces = {}
    for numeric_type in ("integer", "float64"):
        cache = SidCache(tasks, numeric_type=numeric_type)
        sources = {"x": 1, "y": 2, "z": 3}
        if numeric_type == "float64":
            sources = {k: float(v) / 7 for k, v in sources.items()}
        try:
            for epoch in range(3):
                if epoch == 1:
                    sources["z"] += 1
                before = (cache.evaluations, cache.hits)
                cache.epoch(sources)
                for t in tasks:
                    cache.evaluate(t.id, t.deps, sources[t.source], int(epoch == 1))
                if epoch == 1:
                    _assert(
                        cache.evaluations - before[0] == 3 and cache.hits - before[1] == 2,
                        "z update must retain A/B",
                    )
                if epoch == 2:
                    _assert(cache.evaluations == 8, "identical query should reuse all results")
            traces[numeric_type] = {"evaluations": cache.evaluations, "reuses": cache.hits}
        finally:
            cache.close()
    return {"pass": True, "localized_z": traces}


def p03():
    config = resolve(
        {"training": {"train_n": 16, "validation_n": 8, "updates": 2, "initializations": 1}}
    )
    model = train_models(config, "interactive")
    x = np.array([[0.1, 0.2], [-0.8, 0.4], [0.3, -0.7]])
    coherent = candidate_scores(x, model, "qcd")
    scalar = candidate_scores(x, model, "scalar")
    error = float(np.max(abs(coherent - scalar)))
    _assert(error <= 1e-10, "coherent/scalar parity")
    _assert(len(candidate_scores(np.empty((0, 2)), model, "qcd")) == 0, "empty score support")
    _assert(select([], [], [], [], []) is None, "empty action support")
    ids = ["A", "B", "C", "D"]
    probabilities = [0.8, 0.7, 0.55, 0.6]
    rewards = [10, 20, 15, 10]
    cost = [3, 7, 4, 2]
    _assert(
        select(ids, probabilities, rewards, cost, [True] * 4) == 1, "unit oracle must identify B"
    )
    _assert(
        select(ids, [1.0, 100.0, 1.0, 1.0], rewards, cost, [True, False, True, True]) != 1,
        "maximum score granted permission",
    )
    for permutation in ([2, 0, 1], [1, 2, 0]):
        _assert(
            np.max(abs(candidate_scores(x[permutation], model, "qcd") - coherent[permutation]))
            <= 1e-10,
            "catalog permutation changed inference",
        )
    # Relative phases must still interfere; this is not a probabilistic mixture.
    changed = copy.deepcopy(model)
    changed["qcd_parameters"][9] += np.pi / 2
    _assert(
        np.max(abs(candidate_scores(x, changed, "qcd") - coherent)) > 1e-5,
        "QCD phase no longer influences probabilities",
    )
    return {
        "pass": True,
        "max_error": error,
        "model_contract": "tu-context-2-v1",
        "quantum_phase_intervention": True,
    }


def p04():
    from trinity.p6.spatial import BVHIndex, SphereIndex

    modules = (
        SpatialModule("A", (0.0, 0.0, 0.0), 1.0, "h1"),
        SpatialModule("B", (0.0, 0.0, 0.0), 1.0, "h2"),
        SpatialModule("C", (1.0, 0.0, 0.0), 1.0, "h1"),
    )
    points = ((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (2.0, 0.0, 0.0), (3.0, 0.0, 0.0))
    snapshot = compile_queries(modules, points, 0)
    for index in (SphereIndex(modules), BVHIndex(modules), GridIndex(modules)):
        for point in points:
            _assert(
                tuple(sorted(index.query(point)))
                == reference_cover(modules, point)
                == snapshot.query(point, 0),
                "coverage mismatch",
            )
    try:
        snapshot.query(points[0], 1)
    except ValueError:
        pass
    else:
        raise AssertionError("stale coverage accepted")
    graph = ((0, 1, 3.0), (0, 2, 1.0), (2, 1, 1.0))
    path, cost, _ = shortest_path(graph, 0, 1)
    _assert(cost == 2 == enumerate_paths(graph, 0, 1) and path == (0, 2, 1), "weighted route")
    _assert(shortest_path(graph, 1, 0)[1] is None, "disconnected destination")
    try:
        shortest_path(((0, 1, -1.0),), 0, 1)
    except ValueError:
        pass
    else:
        raise AssertionError("negative cost accepted")
    return {"pass": True, "coverage": True, "weighted_routes": True}


def p05():
    public = manual_schedule()
    public["tasks"] = [
        asdict(Task(name, (), "x", 3, 0, (1,), 0, permitted=permission))
        for name, permission in (("A", True), ("B", True), ("X", False))
    ]
    public["capacities"] = [1]
    events = ({"tick": 1, "kind": "revoke", "target": "A"},)
    world = EventWorld(public, events)
    _assert(world.commit(Proposal("request", "A")), "request not admitted")
    _assert(world.admit(Proposal("request", "B")) == "capacity", "resource exhaustion")
    _assert(world.commit(Proposal("release", "A")), "release")
    _assert(world.admit(Proposal("dispatch", "X")) == "permission", "permission bypass")
    _assert(world.commit(Proposal("dispatch", "A")), "dispatch")
    world.now = 1
    world.complete()
    world.apply_events()
    world.now = 3
    world.complete()
    _assert("A" in world.results, "admitted task must survive revocation")
    _assert(
        world.admit(Proposal("dispatch", "A", revision=world.revision)) == "duplicate_work",
        "duplicate publish",
    )
    cancelled = EventWorld(public, ({"tick": 1, "kind": "cancel", "target": "A"},))
    cancelled.commit(Proposal("dispatch", "A"))
    cancelled.now = 1
    cancelled.apply_events()
    cancelled.now = 3
    cancelled.complete()
    _assert("A" not in cancelled.results and cancelled.wasted == 1, "cancel must abort")
    return {
        "pass": True,
        "revocation": "captured admission remains valid; explicit cancellation aborts",
    }


def p06():
    public = manual_schedule()
    public["tasks"] = [asdict(Task("A", (), "x", 4, 0, (1,), 0))]
    public["processors"] = [[0, 0]]
    public["horizon"] = 12
    events = (
        {"tick": 1, "kind": "fail", "target": 0},
        {"tick": 3, "kind": "restore", "target": 0},
        {"tick": 5, "kind": "source", "sources": ["x"]},
    )
    bundle = InstanceBundle("TU-P06", "failure", 1, public, {}, events)
    result = simulate(bundle, "sid", resolve({}))
    _assert(result["correct"], "recovery/replay validation failed")
    _assert(result["logical"]["wasted_work"] == 5, "interrupted and obsolete work accounting")
    _assert(result["logical"]["results"]["A"]["sources"] == (("x", 1),), "stale publication")
    _assert(result["logical"]["recovery"][0]["duration"] == 10, "affected-work recovery latency")
    return {"pass": True, "wasted_work": 5, "recovery": result["logical"]["recovery"]}


def t07():
    small = resolve(
        {
            "simulation": {
                "processors": 4,
                "resources": 8,
                "regions": 4,
                "horizon": 200,
                "change_fraction": 0.1,
            }
        }
    )
    small_bundle = generate("TU-T07", 50, "low", 16, small["simulation"])
    small_result = simulate(small_bundle, "B1", small)
    _assert(small_result["correct"], "T07-S B1 contracts/replay")
    config = resolve(
        {
            "simulation": {
                "processors": 8,
                "resources": 40,
                "regions": 16,
                "horizon": 500,
                "change_fraction": 0.1,
            }
        }
    )
    bundle = generate("TU-T07", 200, "low", 16, config["simulation"])
    _assert(len(bundle.public["tasks"]) == 250, "T07-16 arrivals")
    _assert(
        [e["tick"] for e in bundle.events] == [50, 100, 150, 200, 250, 300, 350, 400],
        "T07-16 agenda",
    )
    result = simulate(bundle, "B1", config)
    _assert(result["correct"], "T07-16 B1 contracts/replay")
    observation = EventWorld(bundle.public, bundle.events).observe()
    _assert(
        not hasattr(observation, "events") and len(observation.catalog) == 200,
        "future agenda/arrival leak",
    )
    return {
        "pass": True,
        "contracts": True,
        "replay": True,
        "B1": True,
        "S_pass": True,
        "S_logical_hash": digest(small_result["logical"]),
        "logical_hash": digest(result["logical"]),
        "events": list(bundle.events),
    }


def validate(value):
    config = resolve(value)
    experiment = config["experiment_id"]
    functions = {
        "TU-P01": p01,
        "TU-P02": p02,
        "TU-P03": p03,
        "TU-P04-A": p04,
        "TU-P04-B": p04,
        "TU-P05": p05,
        "TU-P06": p06,
        "TU-T07": t07,
    }
    result = functions[experiment]()
    return {
        "experiment_id": experiment,
        "scope": "manual deterministic conformance; no pilot/main executed",
        **result,
    }
