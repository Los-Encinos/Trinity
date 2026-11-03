"""Real protocol/export failures, independent scalar wire compatibility and resource sharing."""

import asyncio
import hashlib
import json
import zipfile
from dataclasses import asdict

import pytest

from trinity.crc_record import execute_crc_protocol
from trinity.protocol_crc import run_crc_protocol
from trinity.sid import DemandState, SidEngine
from trinity.sid.cases import energy_case
from trinity.sid.types import canonical


def test_protocol_development_grid_is_correct_but_not_canonical(tmp_path):
    result = execute_crc_protocol(
        tmp_path / "run",
        ["test-crc"],
        stage="all",
        sizes=(4,),
        numeric_sizes=(3,),
        repetitions=1,
        regression=False,
        native=False,
    )
    assert (
        result["correctness_passed"] and not result["passed"] and not result["evaluation_complete"]
    )
    root = tmp_path / "run"
    manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["artifacts_complete"] and not manifest["accepted"]
    for name, expected in manifest["artifacts_sha256"].items():
        assert hashlib.sha256((root / name).read_bytes()).hexdigest() == expected
    with zipfile.ZipFile(root / "sources.zip") as archive:
        assert "src/trinity/crc/field.py" in archive.namelist()
        assert "src/trinity/sid/coordinator.py" in archive.namelist()
        for name, expected in manifest["hashes_sha256"].items():
            assert hashlib.sha256(archive.read(name)).hexdigest() == expected
    with pytest.raises(FileExistsError):
        execute_crc_protocol(root, ["again"], regression=False)


def test_failed_source_archive_cannot_be_accepted(tmp_path, monkeypatch):
    import trinity.crc_record as record

    original = record.collect_provenance

    def corrupted(*args, **kwargs):
        manifest = original(*args, **kwargs)
        manifest["hashes_sha256"]["src/trinity/crc/field.py"] = "0" * 64
        return manifest

    monkeypatch.setattr(record, "collect_provenance", corrupted)
    result = execute_crc_protocol(tmp_path / "bad", ["test"], regression=False)
    assert not result["passed"] and result["errors"]
    assert (tmp_path / "bad/report.json").exists()


def test_scalar_canonical_wire_matches_legacy_asdict():
    case = energy_case()

    def legacy(item):
        return {"$type": type(item).__name__, **asdict(item)}

    for value in (case.compiled.plan, case.keys[0], case.bindings, case.compiled.plan.variables):
        expected = json.dumps(
            value,
            default=legacy,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=True,
            allow_nan=False,
        )
        assert canonical(value) == expected


def test_global_engine_capacity_and_cancelled_epoch_do_not_leak_or_publish():
    async def run():
        case = energy_case()
        assigned = asyncio.Event()
        release = asyncio.Event()
        first = None

        async def hold(message):
            if message.epoch_id == first and message.kind == "TASK_ASSIGN":
                assigned.set()
                await release.wait()

        async with SidEngine(
            case.registry, capacity=1, selection_policy="crc", delivery_hook=hold
        ) as engine:
            refs = tuple(
                engine.store.source(case.compiled, k, v, authorizer_id="P")
                for k, v in zip(case.keys[:5], (2.0, 3.0, 4.0, 10.0, 0.0), strict=True)
            )
            first = engine.open_epoch(
                case.compiled, refs, outputs=(case.keys[-1],), bindings=case.bindings
            )
            await asyncio.wait_for(assigned.wait(), 2)
            second = engine.open_epoch(
                case.compiled, refs, outputs=(case.keys[-1],), bindings=case.bindings
            )
            await asyncio.sleep(0)
            await asyncio.sleep(0)
            assert engine.dispatcher.snapshot().occupied == 1
            assert engine.dispatcher.snapshot().queued >= 1
            assert any(op.state == "WAITING_CAPACITY" for op in engine.snapshot(second).operations)
            cancelled = await engine.cancel(first, authorizer_id="P")
            assert cancelled.state == DemandState.CANCELLED
            release.set()
            result = await engine.wait(second)
            assert result.state == DemandState.COMPLETED and result.records[0].value == 89.0
            assert not any(r.epoch_id == first for r in engine.store.records.values())
            assert not engine.dispatcher.active and not engine.dispatcher.queue

    asyncio.run(run())


def test_real_temporal_epochs_keep_previous_revision_links():
    from trinity.sid import (
        Derivation,
        ExecutionBinding,
        SidPlan,
        ValueType,
        VariableDefinition,
        VariableKey,
        compile_plan,
        default_registry,
    )
    from trinity.sid.groups import evaluate_recurrence
    from trinity.sid.model import TemporalValueRecord

    async def run():
        keys = tuple(VariableKey("W", "recur", name) for name in ("state", "one", "next"))
        plan = SidPlan(
            "W",
            "recur",
            1,
            "P",
            tuple(
                VariableDefinition(k, "P", ValueType.INTEGER, role="derived" if i == 2 else "input")
                for i, k in enumerate(keys)
            ),
            (Derivation("step", "sum", keys[:2], keys[2:]),),
        )
        compiled = compile_plan(plan, default_registry())
        async with SidEngine(energy_case().registry, capacity=1) as engine:
            one = engine.store.source(compiled, keys[1], 1, authorizer_id="P")
            results = await evaluate_recurrence(
                engine,
                compiled,
                (ExecutionBinding("step", "H", "P", "W"),),
                state_key=keys[0],
                output_key=keys[2],
                initial=0,
                fixed_sources=(one,),
                stop=lambda value: value == 3,
                max_steps=3,
            )
            assert [r.records[0].value for r in results] == [1, 2, 3]
            temporal = [
                r for r in engine.store.records.values() if isinstance(r, TemporalValueRecord)
            ]
            assert [r.previous for r in temporal] == [r.records[0].ref for r in results[:2]]

    asyncio.run(run())


def test_behavior_contract_is_not_dependent_on_benchmark():
    report = asyncio.run(run_crc_protocol())
    assert report["passed"] and report["benchmark"] is None
    assert all(check["passed"] for check in report["semantic"]["checks"])
