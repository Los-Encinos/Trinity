"""CRC conservation, identities, contexts, staleness and real SID integration."""

import asyncio
from dataclasses import FrozenInstanceError, replace

import pytest

from trinity.crc import CRCPlanner, RegionMapper, RegionMapping, RelevanceField, Signal, SignalBatch
from trinity.crc.mapping import validate_frontier
from trinity.sid import DemandState, SidEngine
from trinity.sid.cases import energy_case
from trinity.sid.snapshot import Candidate, ResourceSnapshot, WorkKey


def key(name="op", epoch="e"):
    return WorkKey("W", "T", "plan", epoch, name)


def test_conservation_overlap_duplicate_instances_and_single_operation_batch():
    a, b = key("a"), key("b")
    mapping = RegionMapping(
        ("R1", "R2"), ((a, (("R1", 0.25), ("R2", 0.75))), (b, (("R1", 1.0),))), "geometry"
    )
    batch = SignalBatch("e", 1, (Signal(a, 4, 1, "test"), Signal(b, 3, 1, "test")))
    field = RelevanceField()
    snapshot = field.update(batch, mapping)
    assert dict(snapshot.masses) == {"R1": 4, "R2": 3}
    assert snapshot.total == 7
    assert field.update(replace(batch, sequence=0, signals=()), mapping) is snapshot
    assert field.update(replace(batch, sequence=2, signals=()), mapping).total == 0
    with pytest.raises(ValueError, match="sum to one"):
        RegionMapping(("R",), ((a, (("R", 0.9),)),), "g")
    with pytest.raises(ValueError):
        RegionMapping(("R",), ((a, (("R", float("nan")),)),), "g")
    with pytest.raises(ValueError, match="scope"):
        SignalBatch("other", 1, batch.signals)
    with pytest.raises(ValueError, match="hierarchy"):
        validate_frontier(("logical-op", "logical-op"))


def test_self_exclusion_and_compiled_affinity_control():
    a, b, c = key("a"), key("b"), key("c")
    mapping = RegionMapping(
        ("R1", "R2"),
        (
            (a, (("R1", 1.0),)),
            (b, (("R1", 0.5), ("R2", 0.5))),
            (c, (("R2", 1.0),)),
        ),
        "g",
    )
    field = RelevanceField().update(
        SignalBatch(
            "e",
            1,
            (
                Signal(a, 2, 1, "x"),
                Signal(b, 4, 1, "x"),
                Signal(c, 3, 1, "x"),
            ),
        ),
        mapping,
    )
    candidates = tuple(Candidate(k, 1.0, 100.0, i) for i, k in enumerate((a, b, c)))
    resources = ResourceSnapshot(1, 0, 3)
    crc = CRCPlanner().rank(candidates, field, resources, mapping=mapping)
    graph = CRCPlanner(mode="graph").rank(candidates, field, resources, mapping=mapping)
    assert crc.tasks == graph.tasks
    assert set(crc.tasks) == {a, b, c}
    zero = RelevanceField().update(SignalBatch("e", 2, ()), mapping)
    assert (
        CRCPlanner()
        .rank(candidates, zero, resources, mapping=mapping)
        .reason.startswith("fallback")
    )


@pytest.mark.parametrize("policy", ["sid", "fifo", "adaptive", "crc", "graph"])
def test_incremental_energy_through_bounded_dispatch(policy):
    async def run():
        case = energy_case()
        async with SidEngine(case.registry, selection_policy=policy) as engine:
            refs = [
                engine.store.source(case.compiled, k, v, authorizer_id="P")
                for k, v in zip(case.keys[:5], (2.0, 3.0, 4.0, 10.0, 0.0), strict=True)
            ]
            rows = []
            for change, value in ((None, None), (1, 4.0), (0, 3.0)):
                if change is not None:
                    refs[change] = engine.store.source(
                        case.compiled, case.keys[change], value, authorizer_id="P"
                    )
                eid = engine.open_epoch(
                    case.compiled, refs, outputs=(case.keys[-1],), bindings=case.bindings
                )
                view = engine.snapshot(eid)
                with pytest.raises(FrozenInstanceError):
                    view.state = "FAKE"
                mapper = RegionMapper().compile(case.compiled, case.registry.state, snapshot=view)
                assert len(mapper.assignments) == 3
                result = await engine.wait(eid)
                assert result.state == DemandState.COMPLETED, result.reason
                rows.append((result.records[0].value, result.executions, result.reuses))
                if policy in {"sid", "fifo"}:
                    assert engine._crc is None  # Conventional ordering allocates no field.
                else:
                    assert engine._crc[2].snapshots[eid].total == 0
            assert rows == [(89.0, 3, 0), (96.0, 2, 1), (144.0, 3, 0)]
            assert engine.dispatcher.peak == 1
            assert not engine.dispatcher.active and not engine.dispatcher.queue

    asyncio.run(run())


def test_global_admission_fairness_revalidation_and_cancellation():
    from trinity.sid.dispatch import Dispatcher
    from trinity.sid.snapshot import DispatchProposal

    async def run():
        gate = Dispatcher(
            1, rank=lambda cs, rs: DispatchProposal(tuple(c.key for c in reversed(cs)), "test")
        )
        held = await gate.dispatch(key("held"), 1, 100, lambda: None)
        order = []

        async def request(i):
            lease = await gate.dispatch(key(str(i)), 1, 100, lambda: None)
            order.append(i)
            lease.release()

        tasks = [asyncio.create_task(request(i)) for i in range(12)]
        await asyncio.sleep(0)
        tasks[5].cancel()
        await asyncio.gather(tasks[5], return_exceptions=True)
        held.release()
        await asyncio.gather(*(t for i, t in enumerate(tasks) if i != 5))
        assert order[6] == 0  # held was dispatch 1; oldest gets dispatch 8.
        assert gate.peak == 1 and not gate.queue and not gate.active

        def invalid():
            raise ValueError("stale")

        with pytest.raises(ValueError, match="stale"):
            await gate.dispatch(key("late"), 1, 100, invalid)
        assert not gate.active

    asyncio.run(run())


def test_thread_cancellation_retains_physical_reservation():
    import threading

    from trinity.sid.dispatch import Dispatcher
    from trinity.sid.execution import LocalExecutor
    from trinity.sid.operators import Operator

    async def run():
        loop = asyncio.get_running_loop()
        entered, finished = asyncio.Event(), asyncio.Event()
        release = threading.Event()

        def compute(values, parameters):
            loop.call_soon_threadsafe(entered.set)
            release.wait(5)
            loop.call_soon_threadsafe(finished.set)
            return (1,)

        operator = Operator("slow", 1, None, compute, None, "v")
        executor = LocalExecutor(1, threaded_operators=("slow",))
        dispatcher = Dispatcher(1)

        async def worker():
            lease = await dispatcher.dispatch(key(), 1, 100, lambda: None)
            try:
                await executor.execute(operator, (), ())
            finally:
                lease.release()

        task = asyncio.create_task(worker())
        await asyncio.wait_for(entered.wait(), 2)
        task.cancel()
        await asyncio.sleep(0)
        assert dispatcher.active and not task.done()
        release.set()
        await asyncio.wait_for(finished.wait(), 2)
        with pytest.raises(asyncio.CancelledError):
            await task
        assert not dispatcher.active
        executor.close()

    asyncio.run(run())


def test_expiry_sequence_collision_and_seeded_sampling():
    from trinity.crc.research import probabilities, sample_candidate, smooth

    a, b = key("a"), key("b")
    mapping = RegionMapping(("R",), ((a, (("R", 1.0),)), (b, (("R", 1.0),))), "g")
    field = RelevanceField()
    batch = SignalBatch("e", 1, (Signal(a, 4.0, 1.0, "measured"), Signal(b, 1.0, 1.0, "measured")))
    snapshot = field.update(batch, mapping)
    candidates = (Candidate(a, 1.0, 100.0, 1), Candidate(b, 1.0, 100.0, 2))
    assert probabilities(candidates, snapshot) == ((a, 0.8), (b, 0.2))
    count = sum(sample_candidate(candidates, snapshot, seed=i) == a for i in range(1000))
    assert 750 < count < 850
    expired = replace(snapshot, expires_at=0)
    assert probabilities(candidates, expired) == ()
    assert (
        CRCPlanner()
        .rank(candidates, expired, ResourceSnapshot(1, 0, 2), mapping=mapping)
        .reason.startswith("fallback")
    )
    with pytest.raises(ValueError, match="collision"):
        field.update(replace(batch, signals=(Signal(a, 2.0, 1.0, "changed"),)), mapping)
    value = 0.0
    for _ in range(30):
        value = smooth(value, 1.0, 0.5)
        assert 0 <= value <= 1
    assert abs(value - 1) < 1e-8


def test_non_candidate_policy_proposal_falls_back_without_executing_it():
    from trinity.sid.dispatch import Dispatcher
    from trinity.sid.snapshot import DispatchProposal

    async def run():
        records = []
        dispatcher = Dispatcher(
            1,
            rank=lambda cs, rs: DispatchProposal((key("forged"),), "bad"),
            record=lambda kind, **fields: records.append(fields),
        )
        lease = await dispatcher.dispatch(key("real"), 1.0, 100.0, lambda: None)
        assert lease.key == key("real")
        assert records[0]["reason"].startswith("fallback")
        lease.release()
        assert not dispatcher.active

    asyncio.run(run())
