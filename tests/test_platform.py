"""Cross-domain parity, causal boundaries, source identity and immutable attempts."""

import asyncio
from dataclasses import replace

import numpy as np
import pytest

from trinity.p6.generators import generate
from trinity.p6.models import ActionProposal, TaskState
from trinity.p6.spatial import covers
from trinity.platform.adapters import execute, plain
from trinity.platform.campaign import materialize, plan
from trinity.platform.config import resolve, variants
from trinity.platform.scoring import ScoringService
from trinity.platform.topology import (
    SpatialTopology,
    compile_structure,
    declared_registry,
    declared_routes,
)
from trinity.platform.work import FullWorkProvider
from trinity.qcd.audit import digest, sha256, write_json

PARAMETERS = [0.1, -0.2, 0.3, 0.2, 0.1, -0.1, 0.0, 0.2, -0.3, 0.1, -0.1, 0.2]


@pytest.mark.parametrize(
    "invalid",
    [
        {"typo": True},
        {"resources": {"capacity": 0}},
        {"resources": {"memory_bytes": float("nan")}},
        {"resources": {"job_timeout_s": 4000}},
        {"growth": "R2"},
        {"domain": "poisson", "qcd": "predictor"},
        {"domain": "physical", "geometry": "compiled"},
        {"domain": "qcd"},
        {"worlds": True},
        {"qcd": "predictor"},
        {"case": {"policy": "selective"}},
        {"factorial": 1},
    ],
)
def test_invalid_capabilities_fail_before_execution(invalid):
    with pytest.raises(ValueError):
        resolve(invalid)


def test_factorial_seeds_and_model_are_independent_of_admission_order():
    config = {"factorial": True, "model": {"parameters": PARAMETERS}, "worlds": 2}
    arms = variants(config)
    assert len(arms) == 16
    assert len({(a["dependencies"], a["policy"], a["qcd"], a["geometry"]) for a in arms}) == 16
    work = plan(config)["work"]
    for world in (0, 1):
        assert len({j["seed"] for j in work if j["world"] == world}) == 1
    assert len({j["id"] for j in work}) == len(work)


def test_checkpoint_is_verified_and_materialized_before_worker(tmp_path):
    path = tmp_path / "model.json"
    write_json(path, {"parameters": PARAMETERS})
    config = {
        "qcd": "predictor",
        "model": {"checkpoint": {"path": str(path), "sha256": sha256(path)}},
    }
    assert materialize(config)["model"]["parameters"] == PARAMETERS
    path.write_text('{"parameters": []}')
    with pytest.raises(ValueError, match="hash"):
        materialize(config)


@pytest.mark.parametrize("geometry", ["compiled", "spherical"])
@pytest.mark.parametrize("policy", ["sid", "crc", "graph"])
def test_sid_reuses_only_unchanged_inference_sources(geometry, policy):
    with ScoringService(
        "qcd", PARAMETERS, dependencies="sid", geometry=geometry, policy=policy
    ) as s:
        first = s.trace_batch([[1.0, 0.0], [-1.0, 0.5]], ["a", "b"])
        assert s.executions == 2
        assert s.trace_batch([[1.0, 0.0], [-1.0, 0.5]], ["a", "b"]) == first
        assert s.executions == 2 and s.reuses == 2
        s.trace_batch([[-1.0, 0.0], [-1.0, 0.5]], ["a", "b"])
        assert s.executions == 3 and s.reuses == 3
        assert not s.engine.dispatcher.active and not s.engine.dispatcher.queue


def test_full_and_incremental_trace_parity_and_candidate_permutation():
    with (
        ScoringService("qcd", PARAMETERS) as full,
        ScoringService("qcd", PARAMETERS, dependencies="sid") as sid,
    ):
        inputs = [[1.0, 0.1], [-1.0, -0.5], [1.0, 0.7]]
        expected = full.trace_batch(inputs, ["a", "b", "c"])
        assert sid.trace_batch(inputs, ["a", "b", "c"]) == expected
        result = sid.trace_batch(inputs[::-1], ["c", "b", "a"])
        assert result["scores"] == expected["scores"][::-1]
        assert sid.executions == 3 and sid.reuses == 3
        full.trace_batch(inputs, ["a", "b", "c"])
        assert full.executions == 6 and full.reuses == 0


def test_qcd_is_observable_and_scalar_executor_matches():
    inputs = [
        [context, alignment] for context in (-1.0, 1.0) for alignment in (-1.0, -0.5, 0.0, 0.5, 1.0)
    ]
    ids = [str(i) for i in range(len(inputs))]
    with (
        ScoringService("qcd", PARAMETERS) as coherent,
        ScoringService("qcd", PARAMETERS, executor="scalar") as scalar,
        ScoringService("heuristic", []) as classical,
    ):
        q = coherent.trace_batch(inputs, ids)
        c = classical.trace_batch(inputs, ids)
        assert not np.allclose(q["scores"], c["scores"])
        assert np.argsort(q["scores"]).tolist() != np.argsort(c["scores"]).tolist()
        assert np.allclose(q["scores"], scalar.trace_batch(inputs, ids)["scores"], atol=1e-10)
        assert len(q["weights"][0]) == 3


@pytest.mark.parametrize("family", ["F0", "F2", "F3", "F5"])
def test_compiled_topology_matches_observable_updates(family):
    from trinity.p6.simulator import Runtime

    scenario = generate("pilot", family, 1, 16, "compact")
    topology = SpatialTopology("compiled", scenario.origin, scenario.destination)
    runtime = Runtime(scenario, topology=topology)
    for step in range(8):
        for boundary in ("before_observation", "before_execution"):
            runtime.apply_events(step, boundary)
            obs = runtime.observe(step)
            for point in (scenario.origin, scenario.destination):
                assert set(topology.query(point)) == {
                    p.id for p in obs.providers if covers(p, point)
                }
            for p in obs.providers:
                from trinity.p6.oracle import feature_pair

                assert topology.features(obs, p) == feature_pair(obs, p)
    assert topology.snapshot.revision == runtime.revision


def test_cached_score_never_authorizes_stale_state_or_revocation():
    from trinity.p6.simulator import Runtime

    scenario = generate("pilot", "F3", 0, 16, "compact")
    topology = SpatialTopology("compiled", scenario.origin, scenario.destination)
    runtime = Runtime(scenario, topology=topology)
    runtime.state = TaskState(located=True, authorized=True)
    p = runtime.providers[3]
    proposal = ActionProposal("pick", p.id, runtime.revision, p.version, (p.host,))
    before = runtime.state
    runtime.apply_events(2, "before_execution")
    assert not runtime.execute(proposal, 2).executed
    assert runtime.state == before
    assert not runtime.execute(replace(proposal, revision=runtime.revision), 2).executed


def test_compiled_routes_preserve_suspension_and_forbid_new_births():
    from trinity.sid.cases import energy_case
    from trinity.sid.routes import BlockedRoute, Routes

    case = energy_case()
    topology = compile_structure(case.registry)
    logical = declared_registry(topology)
    assert not hasattr(logical.state.module("A"), "sphere")
    compiled, native = declared_routes(logical, topology), Routes(case.registry)
    assert compiled.path("A", "H") == native.path("A", "H")
    compiled.suspend("A", "H")
    with pytest.raises(BlockedRoute):
        compiled.admit("A", "H", "W")
    with pytest.raises(BlockedRoute):
        compiled.path("A", "B")


def test_full_executor_retains_dependency_and_publication_validation():
    from trinity.sid.cases import energy_case
    from trinity.sid.routes import Routes

    async def run():
        case = energy_case()
        sources = dict(zip(case.keys[:5], (2.0, 3.0, 4.0, 10.0, 0.0), strict=True))
        full = FullWorkProvider(policy="crc")
        result = await full.execute(
            case.compiled, sources, case.bindings, (case.keys[-1],), routes=Routes(case.registry)
        )
        assert result == (89.0,) and full.executions == 3
        with pytest.raises(ValueError, match="manifest"):
            await full.execute(
                case.compiled, {}, case.bindings, (case.keys[-1],), routes=Routes(case.registry)
            )
        assert not full.dispatcher.active

    asyncio.run(run())


@pytest.mark.parametrize("domain", ["arithmetic", "sid", "poisson", "qcd", "physical", "r1"])
def test_native_domain_adapters_validate_and_replay(domain):
    config = {"domain": domain}
    if domain == "qcd":
        config["qcd"] = "episode"
    first = execute(config, 5)
    assert first["passed"]
    assert execute(config, 5)["logical_hash"] == first["logical_hash"]


@pytest.mark.parametrize("dependencies", ["full", "sid"])
def test_p6_bridge_preserves_geometry_projection_and_replays(dependencies):
    base = {
        "dependencies": dependencies,
        "policy": "crc",
        "qcd": "predictor",
        "model": {"parameters": PARAMETERS},
        "case": {"family": "F3"},
    }
    spherical = execute(base, 0)
    compiled = execute({**base, "geometry": "compiled"}, 0)
    assert spherical["passed"] and compiled["passed"]
    assert spherical["logical_hash"] == compiled["logical_hash"]
    assert compiled["metrics"]["illegal_executions"] == 0
    assert execute(base, 0)["logical_hash"] == spherical["logical_hash"]


def test_bridge_preserves_native_p6_search_and_effects():
    from trinity.p6.campaign import default_config
    from trinity.p6.episode import execute_episode
    from trinity.p6.models import Scenario

    unified = execute({"qcd": "predictor", "model": {"parameters": PARAMETERS}}, 0)
    scenario = Scenario.from_dict(unified["evidence"]["scenario"])
    original, events = execute_episode(
        scenario, "T-FULL", {"qcd": PARAMETERS}, default_config(), "equal"
    )
    assert original["expansions"] == unified["metrics"]["expansions"]

    def operational(records):
        return plain([r for r in records if r["type"] != "inference"])

    assert operational(events) == operational(unified["logical"]["events"])
    expected = [e for e in events if e["type"] == "inference"]
    actual = [e for e in unified["logical"]["events"] if e["type"] == "inference"]
    assert len(actual) == len(expected)
    for a, b in zip(actual, expected, strict=True):
        assert a["candidates"] == b["candidates"] and a["order"] == b["order"]
        assert np.allclose(a["scores"], b["scores"], atol=1e-10, rtol=0)


def test_common_contract_reexports_preserve_serialized_type():
    from trinity.scheduling import WorkKey
    from trinity.sid.snapshot import WorkKey as LegacyKey
    from trinity.sid.types import canonical

    assert LegacyKey is WorkKey
    assert '"$type":"WorkKey"' in canonical(WorkKey("w", "t", "p", "e", "o"))
    assert digest({"a": 1}) == digest({"a": 1})


def test_injected_work_policy_needs_only_public_ranking_port():
    from trinity.platform.topology import LogicalResponsibilities
    from trinity.scheduling import DispatchProposal
    from trinity.sid import SidEngine
    from trinity.sid.cases import energy_case

    class ReversePolicy:
        def rank(self, candidates, field, resources, *, mapping=None):
            return DispatchProposal(tuple(c.key for c in reversed(candidates)), "reverse-fixture")

    async def run():
        case = energy_case()
        async with SidEngine(
            case.registry,
            selection_policy="crc",
            work_policy=ReversePolicy(),
            responsibility_provider=LogicalResponsibilities(),
        ) as engine:
            refs = tuple(
                engine.store.source(case.compiled, k, v, authorizer_id="P")
                for k, v in zip(case.keys[:5], (2.0, 3.0, 4.0, 10.0, 0.0), strict=True)
            )
            eid = engine.open_epoch(
                case.compiled, refs, outputs=(case.keys[-1],), bindings=case.bindings
            )
            result = await engine.wait(eid)
            assert result.records[0].value == 89.0
            assert any(e.get("reason") == "reverse-fixture" for e in engine.events)

    asyncio.run(run())


@pytest.mark.parametrize("dependencies", ["full", "sid"])
def test_precertified_growth_matches_native(dependencies):
    config = {"domain": "sid", "dependencies": dependencies, "growth": "regional"}
    native = execute(config, 0)
    compiled = execute({**config, "geometry": "compiled"}, 0)
    assert native["logical_hash"] == compiled["logical_hash"]


def test_growth_template_rolls_back_partial_activation():
    from trinity.platform.topology import compile_birth_template
    from trinity.sid.cases import energy_case

    case = energy_case(create_h=True)
    b = case.bindings[-1]
    before = compile_structure(case.registry)
    template = compile_birth_template(
        case.registry,
        b.world_id,
        b.parents,
        b.executor_id,
        b.authority_id,
        "sid:" + b.operation_id,
        b.candidate,
    )
    registry = declared_registry(before)
    routes = declared_routes(registry, before, templates=(template,))
    bindings = tuple(replace(item, candidate=None) for item in case.bindings)

    def fail(name):
        if name == b.executor_id:
            raise RuntimeError("activation failed")

    with pytest.raises(RuntimeError):
        routes.prepare(case.compiled, bindings, fail)
    assert registry.topology == before
    assert b.executor_id not in {m.id for m in registry.state.modules}


def test_crc_changes_synthetic_ready_order_without_changing_results():
    from trinity.sid import Derivation, SidPlan, VariableDefinition, VariableKey, compile_plan
    from trinity.sid.cases import energy_case
    from trinity.sid.operators import default_registry
    from trinity.sid.routes import ExecutionBinding, Routes
    from trinity.sid.types import ValueType

    async def run(policy):
        case = energy_case()
        x, a, b, c = (VariableKey("W", "synthetic", name) for name in ("x", "a", "b", "c"))
        definitions = tuple(
            VariableDefinition(k, "P", ValueType.INTEGER, role="input" if k == x else "derived")
            for k in (x, a, b, c)
        )
        compiled = compile_plan(
            SidPlan(
                "W",
                "synthetic",
                1,
                "P",
                definitions,
                (
                    Derivation("a", "sum", (x,), (a,), estimated_cost=1.0),
                    Derivation("b", "sum", (x,), (b,), estimated_cost=2.0),
                    Derivation("c", "sum", (b,), (c,), estimated_cost=1.0),
                ),
            ),
            default_registry(),
        )
        bindings = tuple(
            ExecutionBinding(op, region, "P", "W")
            for op, region in (("a", "A"), ("b", "B"), ("c", "B"))
        )
        full = FullWorkProvider(policy=policy)
        result = await full.execute(
            compiled, {x: 2}, bindings, (a, b, c), routes=Routes(case.registry)
        )
        order = [e["work"].operation_id for e in full.events if e["kind"] == "DISPATCH"]
        return result, order

    conventional = asyncio.run(run("sid"))
    crc = asyncio.run(run("crc"))
    assert conventional[0] == crc[0] == (2, 2, 2)
    assert conventional[1][0] == "a" and crc[1][0] == "b"


def test_campaign_preserves_failed_attempts_and_detects_corrupt_raw(tmp_path, monkeypatch):
    from trinity.platform import campaign
    from trinity.qcd.audit import read_json

    def freeze(output):
        snapshot = output / "source_snapshot"
        snapshot.mkdir()
        (snapshot / "source.py").write_text("# frozen\n")
        (output / "sources.zip").write_bytes(b"frozen-test-archive")
        write_json(
            output / "provenance.json",
            {
                "archive_sha256": sha256(output / "sources.zip"),
                "sources": {"source.py": sha256(snapshot / "source.py")},
                "source_hash": "test",
            },
        )

    calls = []

    def supervise(command, directory, **limits):
        calls.append(command)
        observation = {"exit_code": 0, "termination_reason": None, "wall_time_s": 0.1}
        if "_worker" in command:
            job = read_json(directory / "job.json")
            if job["warmup"]:
                observation["exit_code"] = 1
            else:
                write_json(
                    directory / "result.json",
                    {"passed": True, "logical": [1], "logical_hash": digest([1]), "metrics": {}},
                )
        write_json(directory / "supervisor.json", observation)
        return observation

    monkeypatch.setattr(campaign, "freeze", freeze)
    monkeypatch.setattr(campaign, "supervised", supervise)
    output = tmp_path / "campaign"
    manifest = campaign.run({"profile": "smoke", "domain": "sid"}, output)
    assert manifest["status"] == "incomplete"
    assert campaign.audit(output)["pass"]
    from trinity.qcd.audit import inventory_artifacts

    forged = {**manifest, "technical_complete": True}
    write_json(output / "manifest.json", forged)
    inventory_artifacts(output)
    assert not campaign.audit(output)["pass"]
    write_json(output / "manifest.json", manifest)
    inventory_artifacts(output)
    original_calls = len(calls)
    campaign.run(None, output, resume=True)
    assert len(calls) == original_calls  # failed work is not silently retried
    result = next((output / "raw").glob("*/result.json"))
    result.write_text('{"passed": true}')
    assert not campaign.audit(output)["pass"]
    with pytest.raises((ValueError, KeyError)):
        campaign.run(None, output, resume=True)


def test_supervisor_preserves_timeout_and_refuses_attempt_overwrite(tmp_path):
    import sys

    from trinity.platform.supervisor import supervised

    result = supervised(
        [sys.executable, "-c", "import time; time.sleep(5)"],
        tmp_path,
        timeout_s=0.2,
        memory_bytes=512 * 1024**2,
        cwd=tmp_path,
    )
    assert result["termination_reason"] == "timeout" and result["exit_code"] != 0
    assert (tmp_path / "supervisor.json").exists()
    with pytest.raises(FileExistsError):
        supervised(
            [sys.executable, "-c", "pass"],
            tmp_path,
            timeout_s=1,
            memory_bytes=512 * 1024**2,
            cwd=tmp_path,
        )


@pytest.mark.parametrize(
    "config",
    [
        {"schema_version": True},
        {"factorial": True, "model": {"kind": "mlp", "parameters": PARAMETERS}},
    ],
)
def test_review_rejects_ambiguous_schema_and_shared_model_parameters(config):
    with pytest.raises(ValueError):
        resolve(config)


def test_checkpoint_uses_exactly_the_verified_payload(tmp_path, monkeypatch):
    from trinity.platform import campaign

    path = tmp_path / "model.json"
    write_json(path, {"parameters": PARAMETERS})
    checkpoint = {"path": str(path), "sha256": sha256(path)}

    def second_read_forbidden(*args):
        raise AssertionError("checkpoint must be parsed from verified bytes")

    monkeypatch.setattr(campaign, "read_json", second_read_forbidden)
    assert (
        campaign.materialize({"qcd": "predictor", "model": {"checkpoint": checkpoint}})["model"][
            "parameters"
        ]
        == PARAMETERS
    )
