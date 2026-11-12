"""Independent truth tables, boundary failures, and small paired systems integrations."""

import json
from dataclasses import FrozenInstanceError, replace

import numpy as np
import pytest

from trinity.qcd.composition import (
    ProgramCache,
    compose_tiers,
    composition_geometry,
    equal,
    evaluate_program,
    execute_mediated,
    exhaustive_oracle,
    function_library,
    gate_library,
    independent_operator,
    make_catalog,
    state_key,
    uniform_cost_search,
)
from trinity.qcd.coordination import (
    FlatMediator,
    HCoordinator,
    ShareMessage,
    canonical_bytes,
    coordination_geometry,
)
from trinity.qcd.systems_experiments import jobs, run_job, trajectory_inputs


def message(sender="left", value=0, created=0, expires=4, identity="first", **kwargs):
    return ShareMessage(
        identity,
        sender,
        "coordinator",
        int(sender == "right"),
        value,
        0,
        "block0",
        0,
        created,
        expires,
        (f"host:{sender}", "coordinator"),
        **kwargs,
    )


def test_coordination_authorized_host_boundary_and_immutable_freeze():
    coordinator = HCoordinator()
    coordinator.begin(0, 0, 0, "block0")
    assert coordinator.receive(replace(message(), route=("coordinator",))) == "unauthorized"
    assert coordinator.receive(message()) == "accepted"
    assert coordinator.receive(message("right", 1, identity="second")) == "accepted"
    snapshot = coordinator.freeze()
    assert snapshot.mode == 1
    assert snapshot is coordinator.freeze()
    assert coordinator.receive(message(identity="late")) == "frozen"
    assert snapshot.mode == 1
    with pytest.raises(FrozenInstanceError):
        snapshot.mode = 0
    with pytest.raises(RuntimeError):
        coordinator.revoke("right")
    with pytest.raises(TypeError):
        coordinator.entries["tamper"] = message()


def test_coordination_duplicate_collision_ttl_and_revocation():
    coordinator = HCoordinator()
    coordinator.begin(0, 0, 0, "block0")
    assert coordinator.receive(message()) == "accepted"
    assert coordinator.receive(message()) == "duplicates"
    assert coordinator.receive(replace(message(), value=1)) == "collisions"
    assert coordinator.stats["updates"] == 1
    coordinator.receive(message("right", 1, identity="second"))
    coordinator.begin(1, 0, 0, "block0")
    coordinator.revoke("right")
    assert coordinator.receive(message("right", 1, identity="second")) == "unauthorized"
    assert coordinator.freeze().mode is None
    coordinator.begin(4, 0, 0, "block0")
    assert coordinator.receive(message()) == "expired"
    assert not coordinator.entries


@pytest.mark.parametrize("memory", [False, True])
def test_flat_h_equivalence_bounded_memory_and_version_isolation(memory):
    mediators = [HCoordinator(memory=memory, capacity=4), FlatMediator(memory=memory, capacity=4)]
    snapshots = []
    for mediator in mediators:
        mediator.begin(0, 0, 0, "block0")
        for index in range(8):
            mediator.receive(
                message(
                    sender="left" if index % 2 else "right", value=index % 2, identity=f"m{index}"
                )
            )
        assert len(mediator.entries) == 4
        assert mediator.stats["evicted"] == 4
        mediator.begin(1, 0, 0, "block0")
        snapshots.append(mediator.freeze())
        assert snapshots[-1].mode == (1 if memory else None)
        mediator.begin(2, 1, 1, "block1")
        assert mediator.receive(message()) == "stale"
        assert not mediator.entries
    assert snapshots[0] == snapshots[1]


def test_late_message_does_not_replace_newer_share():
    mediator = HCoordinator()
    mediator.begin(2, 0, 0, "block0")
    mediator.receive(message(created=2, value=1, identity="new"))
    mediator.receive(message(created=0, value=0, identity="old"))
    mediator.receive(message("right", 0, created=2, identity="r"))
    assert mediator.freeze().mode == 1


def test_coordination_geometry_certified_and_permutation_preserves_permissions():
    regular, permuted = coordination_geometry(), coordination_geometry(True)
    assert regular.snapshot_hash != permuted.snapshot_hash
    for registry in (regular, permuted):
        assert registry.required_route("left", "coordinator") == ("host:left",)
        for parent in ("host:left", "host:right"):
            assert registry.sphere(parent).containment_margin(registry.sphere("coordinator")) > 0


@pytest.mark.parametrize("library", ["gates", "functions"])
def test_independent_operation_definitions_and_exhaustive_search(library):
    operators = gate_library() if library == "gates" else function_library()
    for name, operator in operators.items():
        assert equal(operator, independent_operator(name, library), library)
    catalog = make_catalog(library)
    program = tuple(ref.reference_id for ref in catalog[:3])
    target = evaluate_program(program, catalog, library)
    expected = exhaustive_oracle(catalog, library, max_depth=3)
    found = uniform_cost_search(target, catalog, library, max_depth=3)
    assert found.status == "solved"
    assert found.cost == expected[state_key(target, library)]
    assert equal(evaluate_program(found.references, catalog, library), target, library)
    with pytest.raises(ValueError):
        catalog[0].operator.setflags(write=True)


def test_controlled_global_phase_is_not_discarded():
    identity = np.eye(4, dtype=complex)
    assert state_key(identity, "gates") != state_key(-identity, "gates")
    assert not equal(identity, -identity, "gates")


@pytest.mark.parametrize("library", ["gates", "functions"])
@pytest.mark.parametrize("tiers", [1, 2, 3])
def test_recursive_and_mediated_composition_equal_flat(library, tiers):
    catalog = make_catalog(library, 16)
    program = tuple(ref.reference_id for ref in catalog[2:7])
    expected = evaluate_program(program, catalog, library)
    recursive = compose_tiers(program, tiers)
    assert recursive.flatten() == program
    assert equal(recursive.execute(catalog, library), expected, library)
    registry = composition_geometry(catalog, tiers=tiers)
    for regional in (False, True):
        actual, trace = execute_mediated(program, catalog, library, registry, regional=regional)
        assert equal(actual, expected, library)
        assert len(trace) == len(program) * (4 if regional else 2)
        for event in trace:
            envelope = {
                key: value for key, value in event.items() if key not in {"sha256", "bytes_logical"}
            }
            assert event["bytes_logical"] == len(canonical_bytes(envelope)) * (
                len(event["route"]) + 1
            )
            registry.validate_route(event["source"], event["target"], event["route"])


def test_withdrawal_cache_invalidation_and_exhausted_search():
    catalog = make_catalog("gates")
    target = catalog[0].operator
    assert uniform_cost_search(target, catalog, "gates", node_budget=1).status == "budget"
    retired = make_catalog("gates", version=1, retired=(catalog[0].reference_id,))
    with pytest.raises(ValueError):
        evaluate_program((catalog[0].reference_id,), retired, "gates")
    cache = ProgramCache(capacity=1)
    cache.change_version(0)
    cache.put(b"target", (catalog[0].reference_id,))
    assert cache.get(b"target") is not None
    cache.change_version(1)
    assert cache.get(b"target") is None
    assert cache.invalidations == 1


def test_default_jobs_have_predeclared_noncartesian_coverage():
    all_jobs = jobs({})
    assert len({job["job_id"] for job in all_jobs}) == len(all_jobs)
    assert sum(job["problem_id"] == "P3" for job in all_jobs) == 330
    assert sum(job["problem_id"] == "P4" for job in all_jobs) == 200


@pytest.mark.parametrize("flag", ["none", "expired", "collisions", "permuted", "revoke"])
def test_p3_small_paired_job_preserves_episode_records(tmp_path, flag):
    config = {
        "problems": ["P3"],
        "p3": {
            "trajectories": 1,
            "episodes": 16,
            "scenarios": [{"block_length": 8, "ttl": 2, "falsification": flag}],
        },
    }
    job = jobs(config)[0]
    assert trajectory_inputs(job) == trajectory_inputs(job)
    result = run_job(job, tmp_path)
    arms = {row["variant_id"]: row for row in result["variant_rows"]}
    assert arms["h_memory"]["quality_primary"] == arms["flat_memory"]["quality_primary"]
    assert arms["h_no_memory"]["quality_primary"] == arms["flat_no_memory"]["quality_primary"]
    assert arms["with_signal"]["quality_primary"] == pytest.approx(2 / 3)
    for row in arms.values():
        assert row["attempts_total"] == 16
        assert row["failures_total"] == 0
        assert len(json.loads((tmp_path / row["raw_artifact"]).read_text())) == 16
    if flag == "expired":
        assert arms["h_memory"]["quality_secondary"] == 0
    if flag == "collisions":
        assert arms["h_memory"]["coordination"]["collisions"] > 0


@pytest.mark.parametrize("library", ["gates", "functions"])
def test_p4_small_job_records_failures_and_matched_composition(tmp_path, library):
    config = {
        "problems": ["P4"],
        "p4": {
            "families": 1,
            "requests": 6,
            "libraries": [library],
            "settings": [
                {
                    "depth": 2,
                    "catalog_size": 8,
                    "tiers": 2,
                    "reuse": "high",
                    "grouping": "favorable",
                }
            ],
        },
    }
    result = run_job(jobs(config)[0], tmp_path)
    arms = {row["variant_id"]: row for row in result["variant_rows"]}
    assert arms["flat_cache"]["quality_primary"] == arms["h_regional"]["quality_primary"]
    assert arms["flat_cache"]["nodes_expanded"] == arms["h_regional"]["nodes_expanded"]
    assert arms["h_regional"]["bytes_logical"] > arms["flat_cache"]["bytes_logical"]
    for row in arms.values():
        records = json.loads((tmp_path / row["raw_artifact"]).read_text())
        assert row["attempts_total"] == len(records) == 6
        assert records[-1]["catalog_version"] == 1
        for record in records:
            assert record["status"] != "invalid"
            if record["status"] == "solved":
                assert record["program_cost"] == record["oracle_cost"]
                if row["variant_id"] == "tiered":
                    assert record["flat_compilation_equal"]
