"""P6 contracts: independent effects, matched information and immutable evidence."""

from dataclasses import asdict, replace
from pathlib import Path

import numpy as np
import pytest

from trinity.p6 import ARMS, FAMILIES, LAYOUTS
from trinity.p6.analysis import cluster_interval, holm, paired_worlds, power_gate
from trinity.p6.campaign import (
    audit,
    default_config,
    describe,
    freeze_sources,
    validate_config,
    verify_sources,
    worker,
)
from trinity.p6.episode import execute_episode
from trinity.p6.generators import TEMPLATES, generate
from trinity.p6.models import ActionProposal, Observation, Scenario, TaskState
from trinity.p6.oracle import encode, reference_effect, solve, verify_witness
from trinity.p6.policies import Planner, Predictor
from trinity.p6.simulator import Runtime, admissibility, transition
from trinity.p6.spatial import BVHIndex, SphereIndex, registry
from trinity.qcd.audit import inventory_artifacts, read_json, write_json
from trinity.qcd.quantum import a1_operations, execute
from trinity.qcd.training import ModelSpec, features, initial_parameters, participation_and_jacobian


@pytest.fixture
def models():
    return {"qcd": initial_parameters(17).tolist(), "mlp": [0.1] * 13, "control": "heuristic"}


@pytest.fixture
def config():
    return default_config()


@pytest.mark.parametrize("family", FAMILIES)
@pytest.mark.parametrize("layout", LAYOUTS)
def test_oracle_witness_and_all_arms_match_legal_world(family, layout, models, config):
    scenario = generate("pilot", family, 0, 16, layout)
    result = solve(scenario)
    assert result.status == "solvable"
    assert verify_witness(scenario, result)
    records = []
    for arm in ARMS:
        record, events = execute_episode(scenario, arm, models, config, "equal")
        assert record["success_valid"], (family, layout, arm, record["failure_reason"])
        assert record["illegal_executions"] == 0
        assert record["work_units"] <= config["node_budget"]
        assert any(e["type"] == "inference" for e in events)
        records.append(record)
    assert records[0]["logical_hash"] == records[-1]["logical_hash"]


@pytest.mark.parametrize("layout", LAYOUTS)
def test_bvh_exact_candidates_with_boundaries_and_moves(layout):
    scenario = generate("pilot", "F2", 1, 64, layout)
    runtime = Runtime(scenario)
    for step in range(5):
        runtime.apply_events(step, "before_observation")
        runtime.apply_events(step, "before_execution")
        scan, bvh = SphereIndex(runtime.providers), BVHIndex(runtime.providers)
        p = runtime.providers[3]
        for point in (
            (0.0, 0.0, 0.0),
            (3.0, 0.0, 0.0),
            (39.0, 0.0, 0.0),
            tuple(np.array(p.center) + [p.radius, 0, 0]),
        ):
            assert set(scan.query(point)) == set(bvh.query(point))
        assert registry(runtime.providers, runtime.revision).version == runtime.revision


def test_precommit_revocation_stale_plan_and_no_effect():
    scenario = generate("pilot", "F3", 0, 16, "compact")
    runtime = Runtime(scenario)
    runtime.state = TaskState(located=True, authorized=True)
    p = runtime.providers[3]
    proposal = ActionProposal("pick", p.id, runtime.revision, p.version, (p.host,))
    before = runtime.state
    runtime.apply_events(2, "before_execution")
    result = runtime.execute(proposal, 2)
    assert not result.executed and result.reason == "stale_snapshot"
    assert runtime.state == before
    assert (
        admissibility(runtime.observe(2), replace(proposal, revision=runtime.revision)) == "revoked"
    )


@pytest.mark.parametrize(
    "change,reason",
    [
        ({"permission": False}, "revoked"),
        ({"active": False}, "inactive"),
        ({"expires_at": 2}, "expired"),
        ({"version": 2}, "version_mismatch"),
        ({"center": (18.0, 0.0, 0.0)}, "out_of_reach"),
    ],
)
def test_live_contract_gate(change, reason):
    scenario = generate("pilot", "F0", 0, 16, "compact")
    runtime = Runtime(scenario)
    p = runtime.providers[0]
    runtime.providers = (replace(p, **change),) + runtime.providers[1:]
    action = ActionProposal("locate", p.id, 0, 0, (p.host,))
    assert runtime.execute(action, 2).reason == reason
    assert not runtime.state.located


def test_independent_effects_on_reachable_prefixes():
    runtime = Runtime(generate("pilot", "F0", 0, 16, "compact"))
    state = TaskState()
    for kind in ("locate", "authorize", "prepare", "pick", "carry", "release"):
        obs = replace(runtime.observe(0), state=state)
        provider = next(p for p in runtime.providers if p.kind == kind)
        expected = reference_effect(encode(state), provider, obs)
        action = ActionProposal(kind, provider.id, 0, 0, (provider.host,))
        assert admissibility(obs, action) is None
        state = transition(state, kind)
        assert expected == encode(state)


def test_coherent_predictor_matches_quantum_executor_and_phase_intervention(models):
    x = np.array([[-1, -0.8], [1, 0.3], [0.5, 1]])
    theta = np.array(models["qcd"])
    predictor = Predictor("qcd", theta)
    scores = predictor.scores(x)
    raw = features(x, "xor") @ theta.reshape(4, 3).T
    weights, _ = participation_and_jacobian(raw, ModelSpec(family="xor"))
    expected = []
    for row, w in zip(raw, weights, strict=True):
        joint = execute(a1_operations(np.pi / 4), w, [0, row[2], row[3]])
        expected.append(sum(joint[c, 1 - c % 2] for c in range(3)))
    assert np.allclose(scores, expected, atol=1e-10, rtol=0)
    assert np.allclose(scores, predictor.trace(x)["scores"])
    changed = theta.copy().reshape(4, 3)
    changed[3, 0] += np.pi
    assert not np.allclose(scores, Predictor("qcd", changed.ravel()).scores(x))


def test_seed_templates_observation_and_label_permutation(models, config):
    assert len(set(sum(TEMPLATES.values(), ()))) == sum(map(len, TEMPLATES.values()))
    a = generate("pilot", "F0", 0, 16, "compact")
    b = generate("confirmatory", "F0", 0, 16, "compact")
    assert a.world_seed != b.world_seed and a.template != b.template
    assert a == Scenario.from_dict(a.to_dict())
    assert "events" not in asdict(Runtime(a).observe(0))
    permuted = replace(
        a, providers=tuple(replace(p, id=f"renamed:{p.semantic_id}") for p in reversed(a.providers))
    )
    left, _ = execute_episode(a, "T-FULL", models, config, "equal")
    right, _ = execute_episode(permuted, "T-FULL", models, config, "equal")
    assert left["success_valid"] == right["success_valid"]
    assert left["work_units"] == right["work_units"]


def test_impossible_negative_spatial_and_oracle_unknown(models, config):
    impossible = generate("diagnostic", "F5", 0, 16, "compact", impossible=True)
    assert solve(impossible).status == "unsolvable"
    assert solve(impossible, max_nodes=1).status == "unknown"
    no_geometry = generate("diagnostic", "F2", 0, 16, "dispersed", no_locality=True)
    records = [
        execute_episode(no_geometry, arm, models, config, "equal")[0] for arm in ("T-FULL", "T-noG")
    ]
    assert records[0]["logical_hash"] == records[1]["logical_hash"]


def test_budget_failure_and_deterministic_fresh_state(models, config):
    scenario = generate("pilot", "F0", 0, 16, "compact")
    low = {**config, "node_budget": 1}
    row, _ = execute_episode(scenario, "T-FULL", models, low, "equal")
    assert not row["success_valid"] and row["failure_reason"] == "node_budget"
    assert row["work_units"] == 1
    a = execute_episode(scenario, "T-FULL", models, config, "observed")[0]
    b = execute_episode(scenario, "T-FULL", models, config, "observed")[0]
    assert a["logical_hash"] == b["logical_hash"]


def test_coordination_ttl_cache_duplicates_and_revocation(models):
    from trinity.qcd.coordination import ShareMessage

    obs = Runtime(generate("pilot", "F0", 0, 16, "compact")).observe(0)
    h, flat = Planner("T-FULL", models), Planner("T-noH", models)
    h.synchronize(obs)
    flat.synchronize(obs)
    assert h.mediator.freeze() == flat.mediator.freeze()
    for planner in (h, flat):
        m = planner.mediator
        m.begin(2, 0, 0, "revision:0")
        assert not m.entries  # exclusive expiry at t=2
        msg = ShareMessage(
            "id",
            "left",
            "coordinator",
            0,
            1,
            0,
            "revision:0",
            0,
            2,
            4,
            ("host:left", "coordinator"),
        )
        assert m.receive(msg) == "accepted"
        assert m.receive(msg) == "duplicates"
        assert m.receive(replace(msg, value=0)) == "collisions"
        m.revoke("left")
        assert not m.entries and m.receive(msg) == "unauthorized"


def test_worker_preserves_all_repeats_and_hashes(tmp_path, models, config):
    scenario = generate("pilot", "F1", 0, 16, "compact")
    output = tmp_path / "attempt"
    output.mkdir()
    job = {
        "kind": "episode",
        "job_id": "test",
        "arm": "T-FULL",
        "mode": "equal",
        "scenario": scenario.to_dict(),
        "models": models,
        "config": config,
        "scientific": {"phase": "pilot", "oracle_status": "solvable"},
    }
    write_json(output / "job.json", job, exclusive=True)
    assert worker(output / "job.json", output) == 0
    result = read_json(output / "result.json")
    assert result["deterministic"] and len(result["rows"]) == 4
    assert [r["time_repeat"] for r in result["rows"]] == [-1, 0, 1, 2]
    with pytest.raises(FileExistsError):
        write_json(output / "result.json", result, exclusive=True)


def test_snapshot_includes_untracked_p6_and_tamper_detection(tmp_path):
    freeze_sources(tmp_path)
    assert verify_sources(tmp_path)
    inventory_artifacts(tmp_path)
    assert audit(tmp_path)["pass"]
    target = tmp_path / "source_snapshot/src/trinity/p6/models.py"
    assert target.exists()
    assert (tmp_path / "source_snapshot/experiments/assess_poisson_scaling.py").is_file()
    assert (tmp_path / "source_snapshot/.python-version").is_file()
    target.write_text("changed", encoding="utf-8")
    assert not verify_sources(tmp_path) and not audit(tmp_path)["pass"]


def _rows(success=True, worlds=3):
    rows = []
    for family in FAMILIES[1:]:
        for world in range(worlds):
            for cell in range(6):
                for arm in ARMS:
                    rows.append(
                        {
                            "family": family,
                            "oracle_status": "solvable",
                            "mode": "equal",
                            "time_repeat": 0,
                            "warmup": False,
                            "scenario_id": f"{family}:{world}:{cell}",
                            "independent_unit_id": f"{family}:{world}",
                            "arm_id": arm,
                            "success_valid": success,
                            "supervisor_s": 0.1,
                        }
                    )
    return rows


def test_cluster_not_episode_unit_and_degenerate_uncertainty(config):
    rows = _rows()
    grouped = paired_worlds(rows, "T-FULL")
    result = cluster_interval(grouped, resamples=100, seed=17)
    assert result["independent_worlds"] == 15
    assert result["difference"] == 0 and result["degenerate"]
    assert result["sensitivity_lower95"] < 0
    assert power_gate(rows, config, 36000)["reason"] == "pilot_ceiling_or_floor"
    assert holm([0.01, 0.03, 0.2]) == pytest.approx([0.03, 0.06, 0.2])
    incomplete = [r for r in rows if not r["scenario_id"].endswith(":0")]
    assert paired_worlds(incomplete, "T-FULL") == {}


def test_limits_profiles_and_matrix():
    config = default_config()
    assert validate_config(config)
    assert describe(config)["pilot_isolated_jobs"] == 4320
    for changes in (
        {"budget_s": 86401},
        {"memory_bytes": 17 * 1024**3},
        {"pilot_seeds": 1},
        {"arms": list(ARMS[:-1])},
    ):
        with pytest.raises(ValueError):
            validate_config(config | changes)


def test_observation_has_no_oracle_future_fields():
    fields = set(Observation.__dataclass_fields__)
    assert not fields & {"events", "oracle", "scenario", "witness", "template", "split"}
    assert Path("experiments/p6/protocol.md").exists()


def test_campaign_failed_attempt_denominator_resume_and_audit(tmp_path, monkeypatch, models):
    import itertools

    import trinity.p6.campaign as campaign

    config = default_config() | {
        "profile": "smoke",
        "pilot_seeds": 1,
        "bootstrap_resamples": 100,
        "run_stress": False,
        "time_repeats": 1,
    }
    real_jobs = campaign._jobs
    monkeypatch.setattr(campaign, "_jobs", lambda *a: itertools.islice(real_jobs(*a), 10))
    monkeypatch.setattr(campaign, "verify", lambda *a, **kw: {"pass": True})
    # Exercise orchestration/denominators without loading a plotting backend into
    # the shared pytest process (historical numerical tests enforce a 512 MiB RSS cap).
    from trinity.p6.analysis import analyze

    monkeypatch.setattr("trinity.p6.reporting.report", analyze)
    calls = []

    def isolated(command, output, **kwargs):
        job = read_json(command[command.index("--job") + 1])
        directory = Path(output)
        calls.append(job.get("job_id", job["kind"]))
        code = 0
        if job["kind"] == "training":
            write_json(directory / "training/models.json", models, exclusive=True)
        elif len(calls) == 2:
            code = 1
        else:
            code = campaign.worker(directory / "job.json", directory)
        return {
            "exit_code": code,
            "wall_time_s": 0.1,
            "peak_rss_bytes": 10000000,
            "termination_reason": None,
        }

    monkeypatch.setattr(campaign, "supervised", isolated)
    target = tmp_path / "campaign"
    manifest = campaign.run(config, target)
    assert manifest["status"] == "incomplete"
    assert manifest["power_gate"]["reason"] == "development_profile_not_confirmatory"
    result = read_json(target / "analysis.json")
    assert any(r["success_valid"] < 1 for r in result["aggregates"])
    assert not result["practical_advantage"]
    failed = [key for key, value in manifest["jobs"].items() if value["status"] == "failed"]
    assert len(failed) == 1 and calls.count(failed[0]) == 1
    previous = len(calls)
    resumed = campaign.run(config, target, resume=True)
    assert resumed["jobs"][failed[0]]["status"] == "failed"
    assert len(calls) == previous
    assert campaign.audit(target)["pass"]
    with pytest.raises(ValueError, match="configuration"):
        campaign.run(config | {"node_budget": 3}, target, resume=True)


def test_context_changes_operation_preconditions():
    scenario = generate("pilot", "F0", 0, 16, "compact")
    runtime = Runtime(scenario)
    state = TaskState(located=True, authorized=True)
    p = replace(runtime.providers[3], preference=0, needs_preparation=False)
    action = ActionProposal("pick", p.id, 0, p.version, (p.host,))
    obs = replace(runtime.observe(0), state=state, providers=(p,), context=0)
    assert admissibility(obs, action) is None
    changed = replace(obs, context=1)
    assert admissibility(changed, action) == "precondition"
    assert reference_effect(encode(state), p, changed) is None
    assert admissibility(replace(changed, state=replace(state, prepared=True)), action) is None
