"""TU acceptance, domain failures, native adapters and reproducibility gates."""

import copy
import random
from dataclasses import asdict, replace
from pathlib import Path

import pytest

from trinity.platform.tu import validation
from trinity.platform.tu.analysis import holm, paired_interval
from trinity.platform.tu.cache import SidCache
from trinity.platform.tu.campaign import analyze, audit, jobs_for, plan, replay, run
from trinity.platform.tu.config import condition_hash, resolve
from trinity.platform.tu.contracts import InstanceBundle, MetricRecord, Proposal, Status
from trinity.platform.tu.domain import EventWorld, Task, route_cost, validate_trace
from trinity.platform.tu.execution import simulate, validate_schedule
from trinity.platform.tu.gates import check
from trinity.platform.tu.generators import generate, manual_schedule, seed_for
from trinity.platform.tu.organization import SphericalResponsibilities
from trinity.platform.tu.policies import crc_order
from trinity.platform.tu.registry import ADAPTERS
from trinity.platform.tu.routing import HierarchicalRouter, reference_distance
from trinity.platform.tu.selection import train_models
from trinity.qcd.audit import digest, read_json, sha256, write_json


@pytest.mark.parametrize(
    "function",
    [
        validation.p01,
        validation.p02,
        validation.p03,
        validation.p04,
        validation.p05,
        validation.p06,
        validation.t07,
    ],
)
def test_manual_acceptance(function):
    assert function()["pass"]


@pytest.mark.parametrize("status", ["TIMEOUT", "UNSUPPORTED", "OOM"])
def test_adapter_preserves_non_success_without_correct_field(monkeypatch, status):
    import trinity.platform.tu.execution as execution

    monkeypatch.setattr(
        execution, "simulate", lambda *a, **kw: {"status": status, "reason": "solver limit"}
    )
    config = resolve({})
    bundle = InstanceBundle("TU-P01", "limited", 1, manual_schedule(), {})
    result = ADAPTERS["TU-P01"].execute(bundle, config, control="milp", size=5, family="layered")
    assert result == {"status": status, "reason": "solver limit"}


CASES = [
    ("TU-P01", ["fifo", "critical", "successors", "sid", "sid_crc", "milp"], "layered"),
    ("TU-P02", ["full", "dirty", "memo", "sid", "sid_crc", "sid_no_reuse"], "reconvergent"),
    ("TU-P03", ["qcd", "scalar", "linear", "heuristic", "softmax"], "interactive"),
    ("TU-P04-A", ["scan", "bvh", "compiled", "region_map"], "boundary"),
    ("TU-P04-B", ["dijkstra", "hierarchical"], "dense"),
    ("TU-P05", ["fifo", "edf", "weighted", "sid_crc", "milp"], "high"),
    (
        "TU-P06",
        ["restart", "checkpoint", "incremental", "sid", "sid_crc", "sid_no_reuse"],
        "intense",
    ),
    ("TU-T07", ["B0", "B1", "B2", "C1", "C2", "C3", "C4", "C5", "C6"], "high"),
]


@pytest.mark.parametrize("experiment,controls,family", CASES)
def test_registered_native_paths(experiment, controls, family):
    config = resolve(
        {
            "experiment_id": experiment,
            "sizes": [8],
            "families": [family],
            "controls": controls,
            "simulation": {
                "horizon": 40,
                "regions": 4,
                "queries": 4,
                "query_update_ratio": 1,
                "episodes": 3,
                "updates": 3,
                "duration_max": 4,
                "recursion": True,
                "levels": 3,
            },
            "training": {
                "train_n": 8,
                "validation_n": 4,
                "updates": 2,
                "initializations": 1,
                "selection_phase": True,
            },
        }
    )
    adapter = ADAPTERS[experiment]
    bundle = adapter.generate(8, family, 100, config)
    model = train_models(config, "interactive") if experiment in ("TU-P03", "TU-T07") else None
    hashes = {}
    for control in controls:
        result = adapter.execute(
            bundle, config, control=control, size=8, family=family, model=model
        )
        assert result["status"] == Status.COMPLETED_VALID
        assert result["correct"]
        assert len(result["metrics"]) == 41
        for metric in result["metrics"].values():
            MetricRecord(**metric)
        hashes[control] = result["logical_hash"]
    if experiment == "TU-P04-A":
        assert len(set(hashes.values())) == 1


@pytest.mark.parametrize(
    "patch",
    [
        {"oops": 1},
        {"physical": {"memory_bytes": 17 * 1024**3}},
        {"simulation": {"processors": True}},
        {"physical": {"job_timeout_s": 301}},
        {"numeric_type": "string"},
        {"phase": "pilot", "instances": 4},
        {"phase": "main", "instances": 29},
        {"controls": ["untrusted.module.Plugin"]},
    ],
)
def test_invalid_configuration_before_workers(patch):
    with pytest.raises((ValueError, TypeError)):
        resolve(patch)


def test_physical_and_simulated_capacity_are_separate():
    c = resolve({"simulation": {"processors": 32, "capacity": 4}})
    assert c["physical"]["measured_jobs"] == c["physical"]["numerical_threads"] == 1
    assert plan(c)["physical_simulated_capacity_separate"]
    c = resolve(
        {
            "experiment_id": "TU-P06",
            "sizes": [100],
            "families": ["mild"],
            "controls": ["sid"],
            "simulation": {"failure_fraction": 0},
        }
    )
    assert all(
        e["kind"] != "fail" for e in generate("TU-P06", 100, "mild", 1, c["simulation"]).events
    )


def test_seed_splits_and_rotation_are_scientific():
    c = resolve({})
    other = resolve({"controls": ["sid_crc", "fifo"]})
    assert seed_for(c, 32, "layered", 0, "pilot") != seed_for(c, 32, "layered", 0, "main")
    assert seed_for(c, 32, "layered", 0, "warmup") != seed_for(c, 32, "layered", 0, "validate")
    assert {(j["control"], j["instance"], j["repeat"]): j["seed"] for j in jobs_for(c)} == {
        (j["control"], j["instance"], j["repeat"]): j["seed"] for j in jobs_for(other)
    }


def test_public_observation_does_not_leak_evaluator():
    c = resolve({})
    bundle = generate("TU-T07", 200, "high", 2, c["simulation"])
    world = EventWorld(bundle.public, bundle.events)
    observation = world.observe()
    assert len(observation.catalog) == 200
    assert not hasattr(observation, "events") and not hasattr(observation, "evaluator")
    with pytest.raises(TypeError):
        observation.ready[0]["permitted"] = False
    assert world.tasks[observation.ready[0]["id"]].permitted
    contextual = ADAPTERS["TU-P03"].generate(4, "interactive", 1, c)
    assert "true_probabilities" not in contextual.public and "outcomes" not in contextual.public


def test_admission_rechecks_route_and_snapshot():
    public = manual_schedule()
    public["graph"] = [(0, 1, 1.0)]
    public["processors"] = [[0, 1]]
    world = EventWorld(public, ({"tick": 1, "kind": "remove_edge", "edge": [0, 1, 1.0]},))
    proposal = Proposal("dispatch", "A", revision=0, payload=(0, 1))
    assert world.admit(proposal) is None
    world.now = 1
    world.apply_events()
    assert world.admit(proposal) == "stale_snapshot"
    assert world.admit(replace(proposal, revision=1)) == "invalid_route"
    local = EventWorld(manual_schedule())
    assert local.admit(Proposal("dispatch", "A", payload=(99, 0))) == "route_endpoints"


def test_actions_reuse_and_routing_need_contracts():
    public = manual_schedule()
    public["messages"] = [{"id": "m", "source": 0, "destination": 1, "permitted": True}]
    public["graph"] = [(0, 1, 2.0)]
    world = EventWorld(public)
    assert world.commit(Proposal("route", "m", payload=(0, 1)))
    assert world.admit(Proposal("route", "missing", payload=(0, 1))) == "unknown_message"
    assert world.commit(Proposal("recompute", "A"))
    world.now = 3
    world.complete()
    record = world.results.pop("A")
    good = Proposal("reuse", "A", payload=(record["certificate"], digest(record["sources"])))
    assert world.admit(good) is None
    world.versions["x"] += 1
    assert world.admit(good) == "obsolete_reuse"


def test_coupled_resources_and_explicit_incompatibility():
    public = manual_schedule()
    public["tasks"] = [asdict(Task(n, (), "x", 3, 0, (1, 1), 0)) for n in ("A", "B")]
    public["capacities"] = [2, 2]
    public["incompatibilities"] = [("A", "B")]
    world = EventWorld(public)
    world.commit(Proposal("dispatch", "A"))
    assert world.admit(Proposal("dispatch", "B", 1)) == "incompatibility"
    public["grants"] = {"A": [0]}
    world = EventWorld(public)
    assert world.admit(Proposal("dispatch", "A")) == "permission"


def test_forged_trace_and_deadlock_are_detected():
    public = manual_schedule()
    bundle = InstanceBundle("TU-P01", "manual", 1, public, {})
    result = simulate(bundle, "fifo", resolve({}))
    damaged = copy.deepcopy(result["trace"])
    next(r for r in damaged if r["kind"] == "publish")["record"]["value"] += 1
    assert not validate_trace(public, (), damaged)
    damaged = [
        r for r in result["trace"] if not (r["kind"] == "publish" and r["record"]["task"] == "E")
    ]
    assert not validate_schedule(public, damaged, require_all=True)["pass"]


def test_wasted_work_includes_invalidated_and_unfinished_computation():
    public = manual_schedule()
    public["tasks"] = [asdict(Task("A", (), "x", 2, 0, (1,), 0))]
    public["horizon"] = 5
    bundle = InstanceBundle(
        "TU-P06", "invalidated", 1, public, {}, ({"tick": 3, "kind": "source", "sources": ["x"]},)
    )
    result = simulate(bundle, "sid", resolve({}))
    assert result["logical"]["wasted_work"] == 2
    public["horizon"] = 4
    result = simulate(replace(bundle, public=public), "sid", resolve({}))
    assert result["logical"]["wasted_work"] == 3 and result["primary"]["makespan"] is None
    assert result["logical"]["recovery"][0]["censored"]
    config = resolve(
        {"experiment_id": "TU-P06", "sizes": [1], "families": ["mild"], "controls": ["sid"]}
    )
    paired = ADAPTERS["TU-P06"].execute(
        replace(bundle, public=public), config, control="sid", size=1, family="mild"
    )
    assert paired["status"] == Status.COMPLETED_VALID
    assert (
        paired["primary"]["makespan"] is None and paired["clean_pair"]["primary"]["makespan"] == 2
    )
    assert paired["metrics"]["ROB-03"]["value"] is None


def test_crc_and_geometry_change_real_order_without_capacity_gain():
    tasks = [
        asdict(Task(name, (), "x", duration, 0, (1,), 0))
        for name, duration in (("A", 8), ("B", 1), ("C", 4))
    ]
    assert crc_order(tasks, epoch=0) != [t["id"] for t in tasks]
    geometry = SphericalResponsibilities([0], 3)
    mapping = geometry.mapping(tasks)
    assert (
        all(abs(sum(w for _, w in row) - 1) < 1e-12 for row in mapping.values())
        and geometry.checks > 0
    )
    public = manual_schedule()
    public["growth_enabled"] = True
    public["levels"] = 3
    world = EventWorld(public)
    capacities = world.capacities
    processors = copy.deepcopy(world.processors)
    assert world.commit(Proposal("grow", payload=("binary-v1",)))
    assert world.capacities == capacities and world.processors == processors
    assert any("/" in key for key in world.responsibilities.values())
    assert (
        world.admit(Proposal("grow", revision=world.revision, payload=("arbitrary",)))
        == "depth_limit"
    )


def test_hierarchical_overlay_has_independent_shortest_path_parity():
    rng = random.Random(20)
    for _ in range(8):
        edges = {(i, (i + 1) % 12): float(rng.randrange(0, 4)) for i in range(12)}
        for _ in range(30):
            a, b = rng.sample(range(12), 2)
            edges[a, b] = float(rng.randrange(0, 8))
        graph = tuple((a, b, w) for (a, b), w in edges.items())
        router = HierarchicalRouter(graph)
        for source, destination in ((0, 11), (3, 4), (7, 2), (8, 8)):
            path, cost, _ = router.query(source, destination)
            assert cost == reference_distance(graph, source, destination) == route_cost(graph, path)


def test_topological_optimization_preserves_historical_layers():
    rng = random.Random(8)
    tasks = [
        Task(str(i), tuple(str(p) for p in rng.sample(range(i), min(2, i))), "x", 1, 0, (1,), 0)
        for i in range(40)
    ]
    rng.shuffle(tasks)
    cache = SidCache(tasks)
    pending = {t.id: set(t.deps) for t in tasks}
    order = []
    while pending:
        ready = sorted(k for k, v in pending.items() if not v)
        order.extend(ready)
        for key in ready:
            del pending[key]
        for deps in pending.values():
            deps.difference_update(ready)
    assert tuple(order) == cache.compiled.order


def test_paired_inference_and_missing_metrics():
    from trinity.platform.tu.analysis import contrasts

    result = paired_interval([2.0, 2.0, 2.0], seed=9)
    assert result["estimate"] == 2 and result["ci95"] == [2, 2]
    assert paired_interval([2.0])["ci95"] is None
    absent = contrasts(
        {},
        resolve({}),
        {
            "contrasts": [
                {"baseline": "fifo", "variant": "sid_crc", "metric": "makespan", "primary": True}
            ]
        },
    )
    assert absent[0]["n"] == 0 and absent[0]["p_holm"] is None
    ratio = paired_interval([2.0, 8.0], log=True)
    assert ratio["estimate"] == pytest.approx(4.0)
    assert holm([0.01, 0.04, None, 0.03]) == pytest.approx([0.04, 0.09, None, 0.09])
    with pytest.raises(ValueError):
        MetricRecord(None, "s", "run", "method")
    with pytest.raises(ValueError):
        MetricRecord(0, "s", "run", "method", applicability="UNAVAILABLE", reason="missing")


def test_p02_history_quota_uses_fraction_of_physical_budget(monkeypatch):
    import trinity.platform.tu.incremental as incremental

    captured = {}

    def evaluate(*args, **kwargs):
        captured.update(kwargs)
        return {"correct": True, "logical": {}}

    monkeypatch.setattr(incremental, "evaluate", evaluate)
    config = resolve({"experiment_id": "TU-P02", "families": ["layered"], "controls": ["sid"]})
    bundle = InstanceBundle("TU-P02", "quota", 1, manual_schedule(), {})
    ADAPTERS["TU-P02"].execute(bundle, config, control="sid", size=5, family="layered")
    assert captured["max_history_bytes"] == config["physical"]["memory_bytes"] // 4
    assert SidCache((Task("A", (), "x", 1, 0, (1,), 0),)).store.max_bytes == 256 * 1024**2


def test_nonfinite_qcd_and_float_dag_contracts():
    import numpy as np

    from trinity.platform.tu.selection import candidate_scores, prepare

    model = {"qcd_parameters": [float("nan")] * 12, "spec": {"family": "xor"}}
    with pytest.raises(ValueError, match="finite"):
        candidate_scores(np.array([[0.0, 1.0]]), model, "qcd")
    public, private = prepare("near_ties", 8, 64, 3)
    utility = np.asarray(private["true_probabilities"]) * public["reward"] - public["cost"]
    assert np.ptp(utility) < 0.081
    from trinity.platform.tu.incremental import evaluate

    c = resolve({})
    bundle = generate("TU-P02", 40, "reconvergent", 8, c["simulation"])
    results = [
        evaluate(bundle, control, dict(c["simulation"], updates=3), numeric_type="float64")
        for control in ("full", "dirty", "memo", "sid", "sid_crc")
    ]
    assert all(result["correct"] for result in results)
    values = [result["logical"]["epochs"][-1]["values"] for result in results]
    for result in values[1:]:
        assert result == pytest.approx(values[0], rel=1e-12, abs=1e-12)


def test_main_needs_matching_verified_pilot_and_preregistration(tmp_path):
    config = resolve(
        {
            "phase": "main",
            "instances": 30,
            "preregister": {"path": "placeholder", "sha256": "placeholder"},
            "pilot_evidence": {"path": "placeholder", "sha256": "placeholder"},
        }
    )
    key = condition_hash(config)
    prereg = tmp_path / "prereg.json"
    pilot = tmp_path / "pilot.json"
    write_json(
        prereg,
        {
            "condition_hash": key,
            "primary_metrics": ["makespan"],
            "contrasts": [
                {"baseline": "fifo", "variant": "sid_crc", "metric": "makespan", "primary": True}
            ],
            "resolved_conditions": {
                k: config[k]
                for k in (
                    "sizes",
                    "families",
                    "controls",
                    "simulation",
                    "training",
                    "numeric_type",
                    "evidence",
                )
            },
            "generator_version": "tu-generator-v1",
        },
    )
    write_json(
        pilot,
        {
            "phase": "pilot",
            "condition_hash": key,
            "complete": True,
            "independent_instances": 5,
            "projected_main_operating_s": 100,
            "peak_rss_bytes": 1024,
        },
    )
    config["preregister"] = {"path": str(prereg), "sha256": sha256(prereg)}
    config["pilot_evidence"] = {"path": str(pilot), "sha256": sha256(pilot)}
    assert check(config)["pass"]
    config["simulation"]["processors"] = 8
    with pytest.raises(ValueError, match="differs"):
        check(config)


def test_unsupported_conditions_do_not_create_attempts():
    config = resolve(
        {"experiment_id": "TU-T07", "sizes": [50], "families": ["low"], "controls": ["B2", "C6"]}
    )
    description = plan(config)
    assert all(
        row["status"] in ("UNSUPPORTED", "BLOCKED_BY_IMPLEMENTATION")
        for row in description["conditions"]
    )
    assert not jobs_for(config)


def test_small_frozen_campaign_audit_analysis_replay_and_corruption(tmp_path):
    config = {
        "sizes": [5],
        "controls": ["fifo"],
        "repetitions": 1,
        "simulation": {"regions": 1, "duration_max": 2, "horizon": 20},
        "physical": {"budget_s": 120, "job_timeout_s": 15, "oracle_timeout_s": 10},
    }
    directory = tmp_path / "run"
    result = run(config, directory)
    assert result["technical_complete"], read_json(directory / "conformity/result.json")
    assert audit(directory)["pass"]
    report = analyze(directory)
    assert report["pass"] and (Path(report["analysis"]) / "metrics.csv").is_file()
    relocated = tmp_path / "relocated"
    directory.rename(relocated)
    directory = relocated
    assert replay(directory, tmp_path / "replay")["pass"]
    source = directory / "source_snapshot/src/trinity/platform/tu/domain.py"
    source.write_text("corrupt", encoding="utf-8")
    assert not audit(directory)["pass"]
    with pytest.raises(ValueError):
        run(config, directory, resume=True)
