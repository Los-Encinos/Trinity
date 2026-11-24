"""Program evidence gates, preservation and independent small-oracle checks."""

import copy
import itertools
import os
from pathlib import Path

import numpy as np
import pytest

from trinity.platform.tu import program
from trinity.platform.tu.config import SPECS, condition_hash, resolve
from trinity.platform.tu.domain import Task
from trinity.platform.tu.generators import generate, seed_for
from trinity.platform.tu.optimization import solve_schedule
from trinity.platform.tu.program_analysis import realization, scaling
from trinity.platform.tu.selection import candidate_scores, select
from trinity.qcd.audit import read_json, sha256, write_json
from trinity.qcd.training import ModelSpec


@pytest.fixture
def planned(tmp_path):
    templates = {}
    for exp, spec in SPECS.items():
        templates[exp] = resolve(
            {
                "experiment_id": exp,
                "phase": "pilot",
                "instances": 5,
                "sizes": [spec.sizes[0]],
                "families": [spec.families[0]],
                "controls": list(spec.controls),
                "simulation": {"recursion": True, "levels": 3},
            }
        )
    launches = []
    for label in program.INITIAL:
        exp = "TU-P03" if label == "TU-P03-B" else label
        c = copy.deepcopy(templates[exp])
        c["training"]["selection_phase"] = label == "TU-P03-B"
        design = tmp_path / (label + "-design.json")
        write_json(design, program.design(c))
        c["preregister"] = {"path": str(design), "sha256": sha256(design)}
        path = tmp_path / (label + "-config.json")
        write_json(path, c)
        launches.append({"label": label, "config": str(path), "source_hash": "frozen"})
    return program.matrix(templates, launches)


def test_matrix_preserves_initial_queue_and_deduplicates_conditions(planned):
    assert [r["imported"]["label"] for r in planned[:8]] == program.INITIAL
    keys = [
        (
            condition_hash(r["config"]),
            r["imported"]["source_hash"] if r["imported"] else "program-engine",
        )
        for r in planned
    ]
    assert len(keys) == len(set(keys))
    assert len({r["id"] for r in planned}) == len(planned)
    assert any(
        r["config"]["sizes"] == [128] for r in planned if r["config"]["experiment_id"] == "TU-P03"
    )
    p02 = [r for r in planned if r["kind"] == "base" and r["config"]["experiment_id"] == "TU-P02"]
    assert {r["config"]["numeric_type"] for r in p02} == {"integer", "float64"}
    assert all(
        not x["primary"]
        for r in planned
        if r["kind"] == "sensitivity"
        for x in r["design"]["contrasts"]
    )
    assert all(r["config"]["seed"] == 20261112 for r in planned)


def test_failure_sensitivity_is_exact_and_seeds_are_reserved(planned):
    for row in planned:
        c = row["config"]
        if row["kind"] == "sensitivity" and c["experiment_id"] == "TU-P06":
            assert c["simulation"]["processors"] == 20
            assert c["simulation"]["resources"] == 20
            instance = generate("TU-P06", 1000, c["families"][0], 12, c["simulation"])
            failed = {e["target"] for e in instance.events if e["kind"] == "fail"}
            assert len(failed) / 20 == c["simulation"]["failure_fraction"]
    c = planned[0]["config"]
    seeds = [
        seed_for(c, 4, "additive", 0, phase)
        for phase in ("training", "validation", "warmup", "pilot", "main")
    ]
    assert len(set(seeds)) == len(seeds)


def test_coordinator_lock_and_stale_owner(tmp_path):
    with program.lock(tmp_path):
        with pytest.raises(ValueError, match="another coordinator"):
            with program.lock(tmp_path):
                pass
    write_json(tmp_path / "coordinator.lock", {"pid": os.getpid(), "created": -1})
    with program.lock(tmp_path):
        assert read_json(tmp_path / "coordinator.lock")["created"] > 0
    assert not (tmp_path / "coordinator.lock").exists()


def test_program_tamper_fails_before_launch(tmp_path, monkeypatch):
    write_json(tmp_path / "program.json", {"rows": []})
    write_json(tmp_path / "registry.json", {"definition_sha256": "incorrect"})
    monkeypatch.setattr(program, "_call", lambda *a, **kw: pytest.fail("worker started"))
    for operation in (program.execute, program.analyze, program.status):
        with pytest.raises(ValueError, match="definition altered"):
            operation(tmp_path)


def test_scale_gate_requires_completed_predecessor_and_measured_budget(
    planned, tmp_path, monkeypatch
):
    rows = [
        r
        for r in planned
        if r["kind"] == "base"
        and r["config"]["experiment_id"] == "TU-P02"
        and r["config"]["families"] == ["layered"]
        and r["config"]["numeric_type"] == "integer"
    ]
    previous = next(r for r in rows if r["config"]["sizes"] == [10000])
    target = next(r for r in rows if r["config"]["sizes"] == [100000])
    states = {r["id"]: {"status": "MAIN_PARTIAL"} for r in rows}
    with pytest.raises(ValueError, match="previous scale"):
        program._proof(tmp_path, target, states, rows)
    evidence = tmp_path / "previous"
    evidence.mkdir()
    states[previous["id"]] = {"status": "MAIN_COMPLETE", "pilot": str(evidence)}
    monkeypatch.setattr(program, "audit", lambda p: {"pass": True})
    write_json(
        evidence / "pilot-evidence.json", {"projected_main_operating_s": 1000, "peak_rss_bytes": 1}
    )
    with pytest.raises(ValueError, match="projection exceeds budget"):
        program._proof(tmp_path, target, states, rows)
    write_json(
        evidence / "pilot-evidence.json", {"projected_main_operating_s": 100, "peak_rss_bytes": 1}
    )
    c = program._proof(tmp_path, target, states, rows)
    proof = read_json(c["gates"]["scale"]["path"])
    assert proof["projected_operating_s"] == 10000
    assert proof["basis_sha256"] == sha256(evidence / "pilot-evidence.json")


def test_p03_b_cannot_unlock_from_missing_a(planned, tmp_path):
    target = next(
        r
        for r in planned
        if r["config"]["experiment_id"] == "TU-P03"
        and r["config"]["sizes"] == [4]
        and r["config"]["families"] == ["interactive"]
        and r["config"]["training"]["selection_phase"]
    )
    states = {r["id"]: {"status": "MAIN_PARTIAL"} for r in planned}
    with pytest.raises(ValueError, match="P03-A not complete"):
        program._proof(tmp_path, target, states, planned)


def test_missing_primary_contrasts_remain_in_holm_family(tmp_path):
    rows = []
    for i, kind in enumerate(("base", "base", "sensitivity")):
        c = resolve({})
        design = program.design(c)
        design["contrasts"][0]["primary"] = kind == "base"
        rows.append({"id": str(i), "config": c, "kind": kind, "design": design, "imported": None})
    write_json(tmp_path / "program.json", {"rows": rows})
    comparison = {**rows[0]["design"]["contrasts"][0], "p_sign_flip": 0.01, "n": 30}
    write_json(tmp_path / "main/analysis/v001/analysis.json", {"comparisons": [comparison]})
    state = {
        "definition_sha256": sha256(tmp_path / "program.json"),
        "elapsed_s": 1,
        "rows": {
            "0": {"status": "MAIN_COMPLETE", "main": str(tmp_path / "main")},
            "1": {"status": "BLOCKED"},
            "2": {"status": "PILOT_PENDING"},
        },
    }
    write_json(tmp_path / "registry.json", state)
    result = program.analyze(tmp_path)
    contrasts = read_json(Path(result["analysis"]) / "comparisons.json")
    assert contrasts[0]["program_p_holm"] == 0.02
    assert contrasts[1]["p_sign_flip"] is None
    assert contrasts[1]["program_p_holm"] is None
    assert "program_p_holm" not in contrasts[2]


@pytest.mark.parametrize("release,incompatible", [(0, False), (2, False), (1, True)])
def test_tightened_milp_matches_independent_enumeration(release, incompatible):
    tasks = (
        Task("A", (), "x", 2, release, (1,), 0),
        Task("B", (), "x", 3, 0, (1,), 0),
        Task("C", ("A",), "x", 1, 0, (1,), 0),
    )
    best = 100
    for values in itertools.product(range(9), repeat=3):
        starts = dict(zip((t.id for t in tasks), values, strict=True))
        if any(
            starts[t.id] < t.release
            or any(
                starts[t.id] < starts[p] + next(x.duration for x in tasks if x.id == p)
                for p in t.deps
            )
            for t in tasks
        ):
            continue
        if any(
            sum(starts[t.id] <= tick < starts[t.id] + t.duration for t in tasks) > 2
            for tick in range(12)
        ):
            continue
        if incompatible and not (starts["A"] + 2 <= starts["B"] or starts["B"] + 3 <= starts["A"]):
            continue
        best = min(best, max(starts[t.id] + t.duration for t in tasks))
    result = solve_schedule(
        tasks, (2,), 2, timeout=10, incompatibilities=(("A", "B"),) if incompatible else ()
    )
    assert result["optimal"] and result["objective"] == pytest.approx(best)
    assert result["variables"] < len(tasks) * (release + sum(t.duration for t in tasks)) + 1


def test_128_candidates_keep_coherent_scalar_and_mask_contract():
    from dataclasses import asdict

    rng = np.random.default_rng(12)
    x = rng.uniform(-1, 1, (128, 2))
    model = {
        "qcd_parameters": rng.normal(size=12).tolist(),
        "spec": asdict(ModelSpec(family="xor")),
    }
    a = candidate_scores(x, model, "qcd")
    b = candidate_scores(x, model, "scalar")
    assert a.shape == b.shape == (128,)
    assert max(abs(a - b)) <= 1e-10
    permutation = rng.permutation(128)
    assert np.allclose(candidate_scores(x[permutation], model, "qcd"), a[permutation], atol=1e-10)
    mask = [False] * 128
    assert select(list(range(128)), a, [1] * 128, [0] * 128, mask) is None
    mask[77] = True
    assert select(list(range(128)), a, [1] * 128, [0] * 128, mask) == 77


def test_empirical_scaling_never_pools_source_revisions():
    rows, states, observations = [], {}, []
    for size in (32, 1000, 10000):
        ident = str(size)
        config = resolve({"sizes": [size]})
        rows.append({"id": ident, "config": config, "kind": "base"})
        states[ident] = {"status": "MAIN_COMPLETE", "source_hash": "same"}
        for instance in range(3):
            for repeat in range(3):
                observations.append(
                    {
                        "condition": ident,
                        "control": "fifo",
                        "instance": instance,
                        "status": "COMPLETED_VALID",
                        "repeat": repeat,
                        "wall_s": 2 * size**1.5,
                    }
                )
    (fit,) = scaling(observations, rows, states, resamples=100)
    assert fit["exponent"] == pytest.approx(1.5)
    assert fit["ci95"] == pytest.approx([1.5, 1.5])
    assert max(abs(v) for v in fit["residuals_log"]) < 1e-10
    states["32"]["source_hash"] = "different"
    assert all(f["exponent"] is None for f in scaling(observations, rows, states, resamples=100))


def test_realization_records_rounding_and_affected_nodes():
    c = resolve({"experiment_id": "TU-P02", "sizes": [1000], "controls": ["full"]})
    bundle = generate("TU-P02", 8, "layered", 1, c["simulation"])
    from dataclasses import asdict

    actual = {
        "logical": {
            "epochs": [{"index": 1, "changed_sources": ["s0"], "affected": ["t000000", "t000001"]}]
        }
    }
    values = realization(c, asdict(bundle), actual)
    affected = next(v for v in values if v["factor"] == "affected_fraction")
    assert affected["applied"] == 0.25 and affected["requested"] is None
    change = next(v for v in values if v["factor"] == "change_fraction")
    assert change["applied"] == 1 / len(bundle.public["sources"])


@pytest.mark.parametrize("complete", [False, True])
def test_attempt_survives_coordinator_restart(planned, tmp_path, monkeypatch, complete):
    row = copy.deepcopy(planned[0])
    config = row["config"]
    config.update(
        phase="main",
        instances=30,
        pilot_evidence={"path": str(tmp_path / "pilot/pilot-evidence.json"), "sha256": "test"},
    )
    path = tmp_path / "frozen-config.json"
    write_json(path, config)
    row["imported"].update(
        config=str(path), config_sha256=sha256(path), source_snapshot=str(tmp_path / "frozen")
    )
    write_json(tmp_path / "program.json", {"rows": [row]})
    write_json(tmp_path / "designs" / (row["id"] + ".json"), row["design"])
    write_json(
        tmp_path / "registry.json",
        {
            "definition_sha256": sha256(tmp_path / "program.json"),
            "elapsed_s": 0,
            "rows": {row["id"]: {"status": "MAIN_READY"}},
        },
    )
    calls = []

    def call(snapshot, args, log):
        calls.append(args[0])
        output = Path(args[args.index("--output") + 1])
        write_json(output / "config.json", config)
        write_json(
            output / "manifest.json",
            {
                "technical_complete": complete,
                "elapsed_s": 1,
                "attempts": {"job": {"status": "COMPLETED_VALID" if complete else "TIMEOUT"}},
            },
        )
        write_json(
            output / "plan.json",
            {
                "work": [
                    {
                        "id": "job",
                        "instance": 0,
                        "control": "qcd",
                        "warmup": False,
                        "repeat": 0,
                        "bundle_id": "test-instance",
                    }
                ]
            },
        )
        write_json(output / "provenance.json", {"source_hash": "frozen"})
        return 1

    monkeypatch.setattr(program, "_call", call)
    monkeypatch.setattr(program, "audit", lambda p: {"pass": True})
    monkeypatch.setattr(program, "preflight", lambda *a: None)
    monkeypatch.setattr(program, "_close_campaign", lambda *a: True)
    monkeypatch.setattr(program, "report", lambda *a: "test publication")
    result = program.execute(tmp_path)
    assert result["publication"] == "test publication"
    assert "publication_error" not in result
    assert read_json(tmp_path / "registry.json")["rows"][row["id"]]["status"] == (
        "MAIN_COMPLETE" if complete else "MAIN_PARTIAL"
    )
    program.execute(tmp_path)
    assert calls == ["run"]
    main = tmp_path / "campaigns" / row["id"] / "main"
    assert read_json(main / "manifest.json")["attempts"]["job"]["status"] == (
        "COMPLETED_VALID" if complete else "TIMEOUT"
    )


def test_incomplete_stages_keep_storage_time_and_oom(tmp_path):
    write_json(
        tmp_path / "pilot/manifest.json",
        {"elapsed_s": 42, "status": "INTERRUPTED", "attempts": {"one": {"status": "TIMEOUT"}}},
    )
    write_json(
        tmp_path / "pilot.process/supervisor.json",
        {"termination_reason": "memory_limit", "wall_time_s": 43},
    )
    (tmp_path / "pilot/partial.dat").write_bytes(b"preserved partial output")
    state = {"status": "PILOT_INCOMPLETE"}
    program.footprint(state, tmp_path)
    assert state["storage_bytes"] >= len(b"preserved partial output")
    assert state["stages"]["pilot"]["elapsed_s"] == 42
    assert state["stages"]["pilot"]["attempt_statuses"] == {"TIMEOUT": 1}
    assert state["operational_incidents"][0]["status"] == "OOM"


def test_reporting_failure_preserves_closed_scientific_status(planned, tmp_path, monkeypatch):
    row = planned[0]
    write_json(tmp_path / "program.json", {"rows": [row]})
    write_json(
        tmp_path / "registry.json",
        {
            "definition_sha256": sha256(tmp_path / "program.json"),
            "elapsed_s": 0,
            "rows": {row["id"]: {"status": "MAIN_COMPLETE"}},
        },
    )

    def unavailable(*args):
        raise OSError("export unavailable")

    monkeypatch.setattr(program, "analyze", unavailable)
    result = program.execute(tmp_path)
    assert "export unavailable" in result["analysis_error"]
    state = read_json(tmp_path / "registry.json")
    assert state["status"] == "CLOSED_REPORTING_BLOCKED"
    assert state["rows"][row["id"]]["status"] == "MAIN_COMPLETE"


def test_altered_engine_rejected_before_campaign(tmp_path, monkeypatch):
    write_json(
        tmp_path / "program.json",
        {"rows": [], "engine_source_hash": "expected", "engine_archive_sha256": "expected"},
    )
    write_json(tmp_path / "registry.json", {"definition_sha256": sha256(tmp_path / "program.json")})
    write_json(tmp_path / "engine/provenance.json", {"source_hash": "altered"})
    monkeypatch.setattr(program, "_call", lambda *a, **kw: pytest.fail("worker started"))
    with pytest.raises(ValueError, match="engine sources altered"):
        program.execute(tmp_path)


def test_t07_gate_uses_actual_b1_and_replay_coverage(planned, tmp_path, monkeypatch):
    states = {r["id"]: {"status": "PILOT_PENDING"} for r in planned}
    for exp, spec in SPECS.items():
        row = next(
            r
            for r in planned
            if r["config"]["experiment_id"] == exp and r["config"]["sizes"] == [spec.sizes[0]]
        )
        pilot = tmp_path / exp / "pilot"
        write_json(pilot / "manifest.json", {"conformity": {"pass": True}})
        states[row["id"]] = {"status": "PILOT_INCOMPLETE", "pilot": str(pilot)}
        if exp == "TU-T07":
            main = tmp_path / exp / "main"
            states[row["id"]].update(status="MAIN_COMPLETE", main=str(main))
            write_json(
                main / "manifest.json",
                {"technical_complete": True, "attempts": {"one": {"status": "CANCELLED"}}},
            )
            write_json(main / "plan.json", {"work": [{"id": "one", "control": "B1"}]})
            write_json(main / "replay/replay.json", {"pass": True})
    target = next(
        r
        for r in planned
        if r["config"]["experiment_id"] == "TU-T07"
        and r["config"]["sizes"] == [200]
        and r["config"]["families"] == ["low"]
    )
    t07small = next(
        r
        for r in planned
        if r["config"]["experiment_id"] == "TU-T07"
        and r["config"]["sizes"] == [50]
        and r["config"]["families"] == ["low"]
    )
    # A scale proof additionally needs measured small-case timing evidence.
    write_json(
        Path(states[t07small["id"]]["pilot"]) / "pilot-evidence.json",
        {"projected_main_operating_s": 10, "peak_rss_bytes": 1},
    )
    monkeypatch.setattr(program, "audit", lambda p: {"pass": True})
    with pytest.raises(ValueError, match="B1/replay coverage"):
        program._proof(tmp_path / "negative", target, states, planned)
    main = Path(states[t07small["id"]]["main"])
    write_json(
        main / "manifest.json",
        {"technical_complete": True, "attempts": {"one": {"status": "COMPLETED_VALID"}}},
    )
    config = program._proof(tmp_path / "positive", target, states, planned)
    proof = read_json(config["gates"]["T07-S"]["path"])
    assert proof["B1"] and proof["replay"] and proof["contracts"]
    assert proof["main_manifest_sha256"] == sha256(main / "manifest.json")
