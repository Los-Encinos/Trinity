"""Execution-level contracts for numerical values, solution groups and active guards."""

import asyncio
from dataclasses import replace

import numpy as np
import pytest
from scipy.sparse import diags

from trinity.crc.numeric import world_solver_operator
from trinity.poisson_spec import NumericArray
from trinity.sid import (
    DemandState,
    Derivation,
    ExecutionBinding,
    SidEngine,
    SidPlan,
    ValueType,
    VariableDefinition,
    VariableKey,
    compile_plan,
    default_registry,
)
from trinity.sid.cases import energy_case
from trinity.sid.execution import LocalExecutor
from trinity.sid.groups import GroupSpec, recurrence
from trinity.sid.guards import GuardSpec
from trinity.sid.operators import Operator, OperatorRegistry
from trinity.sid.types import canonical, validate_value
from trinity.world_solver import WorldSolver


def group_case(*, divergent=False, max_iterations=100):
    keys = tuple(VariableKey("W", "coupled", n) for n in ("u", "v", "x", "y"))
    u, v, x, y = keys

    def contract(inputs, outputs, parameters):
        if len(inputs) != 2 or len(outputs) != 1 or parameters:
            raise ValueError("pair required")

    def evaluate(values):
        return values[0] + 2 * values[1] if divergent else (values[0] + values[1]) / 2

    operator = Operator(
        "couple",
        1,
        contract,
        lambda v, p: (evaluate(v),),
        lambda v, r, p: r == (evaluate(v),),
        "couple-independent",
    )
    registry = OperatorRegistry((operator,))
    plan = SidPlan(
        "W",
        "coupled",
        1,
        "P",
        tuple(
            VariableDefinition(k, "P", role="input" if i < 2 else "derived")
            for i, k in enumerate(keys)
        ),
        (
            Derivation("x", "couple", (u, y), (x,)),
            Derivation("y", "couple", (v, x), (y,)),
        ),
    )
    spec = GroupSpec("xy", ("x", "y"), (0.0, 0.0), (1.0, 1.0), max_iterations=max_iterations)
    return keys, plan, registry, spec


def test_jacobi_group_is_atomic_and_cycles_need_explicit_contract():
    async def run():
        keys, plan, registry, spec = group_case()
        with pytest.raises(ValueError, match="cycle"):
            compile_plan(plan, registry)
        compiled = compile_plan(plan, registry, groups=(spec,))
        async with SidEngine(energy_case().registry, selection_policy="crc") as engine:
            refs = tuple(
                engine.store.source(compiled, k, v, authorizer_id="P")
                for k, v in zip(keys[:2], (6.0, 3.0), strict=True)
            )
            eid = engine.open_epoch(
                compiled, refs, outputs=keys[2:], bindings=(ExecutionBinding("xy", "H", "P", "W"),)
            )
            result = await engine.wait(eid)
            assert result.state == DemandState.COMPLETED, result.reason
            np.testing.assert_allclose(
                [r.value for r in result.records], [5.0, 4.0], atol=1e-10, rtol=0
            )
            assert result.executions == 1
            assert len(engine.store.acceptances) == 1
            assert len({r.attempt_id for r in result.records}) == 1
            runtime = compiled.operators.get(
                compiled.plan.derivations[0].operator_id, 1
            ).execute.__self__
            assert all(
                e.residual <= 1e-10 and e.increment <= 1e-10 for e in runtime.evidence.values()
            )

    asyncio.run(run())


def test_divergent_group_publishes_no_iterates():
    async def run():
        keys, plan, registry, spec = group_case(divergent=True, max_iterations=5)
        compiled = compile_plan(plan, registry, groups=(spec,))
        async with SidEngine(energy_case().registry) as engine:
            refs = tuple(
                engine.store.source(compiled, k, v, authorizer_id="P")
                for k, v in zip(keys[:2], (6.0, 3.0), strict=True)
            )
            eid = engine.open_epoch(
                compiled, refs, outputs=keys[2:], bindings=(ExecutionBinding("xy", "H", "P", "W"),)
            )
            result = await engine.wait(eid)
            assert result.state == DemandState.FAILED and "iteration budget" in result.reason
            assert not result.records and not engine.store.acceptances

    asyncio.run(run())


def test_recurrence_stops_and_does_not_overwrite_history():
    result = recurrence((0,), lambda s, r: (s[0] + 1,), stop=lambda s: s[0] >= 3, max_steps=3)
    assert result == ((0, (0,)), (1, (1,)), (2, (2,)), (3, (3,)))
    with pytest.raises(ValueError, match="budget"):
        recurrence((0,), lambda s, r: s, stop=lambda s: False, max_steps=3)


def test_guard_specialization_invalidates_plan_and_rejects_changed_guard():
    async def run():
        keys = tuple(VariableKey("W", "guard", n) for n in ("b", "x", "y", "z", "o"))
        b, x, y, z, o = keys
        variables = tuple(
            VariableDefinition(
                k,
                "P",
                ValueType.BOOLEAN if k == b else ValueType.INTEGER,
                role="derived" if k == o else "input",
            )
            for k in keys
        )
        plan = SidPlan(
            "W", "guard", 1, "P", variables, (Derivation("choose", "placeholder", keys[:4], (o,)),)
        )
        spec = GuardSpec(
            "choose",
            b,
            Derivation("yes", "sum", (x,), (o,)),
            Derivation("no", "product", (y, z), (o,)),
        )
        registry = default_registry()
        conservative = compile_plan(plan, registry, guards=(spec,))
        active = compile_plan(plan, registry, guards=(spec,), active_values={b: True})
        other = compile_plan(plan, registry, guards=(spec,), active_values={b: False})
        assert len(conservative.plan.derivations[0].inputs) == 4
        assert active.plan.derivations[0].inputs == (b, x)
        assert active.fingerprint != other.fingerprint
        async with SidEngine(energy_case().registry, capacity=1) as engine:

            async def evaluate(compiled, guard):
                refs = tuple(
                    engine.store.source(compiled, k, v, authorizer_id="P")
                    for k, v in zip(keys[:4], (guard, 5, 3, 4), strict=True)
                )
                eid = engine.open_epoch(
                    compiled,
                    refs,
                    outputs=(o,),
                    bindings=(ExecutionBinding("choose", "H", "P", "W"),),
                )
                return await engine.wait(eid)

            assert (await evaluate(active, True)).records[0].value == 5
            wrong = await evaluate(active, False)
            assert wrong.state == DemandState.FAILED and not wrong.records
            correct = await evaluate(other, False)
            assert correct.records[0].value == 12 and correct.reuses == 0

    asyncio.run(run())


def test_array_v2_world_adapter_runs_in_thread_and_reuses_certified_result():
    async def run():
        matrix = diags([2.0, 3.0, 4.0], format="csr")
        solver = WorldSolver(matrix, np.array([[0, 0, 0], [1, 0, 0], [2, 0, 0]]))
        operator, evidence = world_solver_operator(solver, task_id="numeric")
        keys = tuple(VariableKey("W", "numeric", n) for n in ("rhs", "solution"))
        plan = SidPlan(
            "W",
            "numeric",
            1,
            "P",
            tuple(
                VariableDefinition(
                    k, "P", ValueType.FLOAT64_ARRAY, role="input" if i == 0 else "derived"
                )
                for i, k in enumerate(keys)
            ),
            (Derivation("solve", operator.operator_id, keys[:1], keys[1:]),),
        )
        compiled = compile_plan(plan, OperatorRegistry((operator,)))
        executor = LocalExecutor(2, threaded_operators=(operator.operator_id,))
        try:
            async with SidEngine(
                energy_case().registry, capacity=2, selection_policy="crc", executor=executor
            ) as engine:
                rhs = NumericArray.pack([2.0, 6.0, 12.0])
                assert "sid-float64-array-v2" in canonical(rhs)
                with pytest.raises(ValueError, match="NumericArray"):
                    validate_value(np.ones(3), ValueType.FLOAT64_ARRAY)
                ref = engine.store.source(compiled, keys[0], rhs, authorizer_id="P")
                for iteration in range(2):
                    eid = engine.open_epoch(
                        compiled,
                        (ref,),
                        outputs=keys[1:],
                        bindings=(ExecutionBinding("solve", "H", "P", "W"),),
                    )
                    result = await engine.wait(eid)
                    assert result.state == DemandState.COMPLETED, result.reason
                    assert result.reuses == iteration
                    np.testing.assert_allclose(result.records[0].value.array(), [1.0, 2.0, 3.0])
                assert len(evidence) == 1
                assert all(
                    e["message"].schema_revision == 2
                    for e in engine.events
                    if e["kind"] == "DELIVERY" and e["message"].kind == "LOCAL_RESULT"
                )
                with pytest.raises(ValueError):
                    result.records[0].value.array().flags.writeable = True
        finally:
            executor.close()

    asyncio.run(run())


def test_coordinated_group_crosses_each_envelope_and_publishes_one_batch():
    from trinity.geometry import Sphere
    from trinity.sid.coordinator import CoordinatedJacobi, StepPort, coordinated_derivation

    async def run():
        keys, plan, operators, spec = group_case()
        case = energy_case()
        case.registry.add_world("inner", "A")
        case.registry.add_module(Sphere("L", (-0.5, 0.0, 0.0), 0.1), "inner")
        average = operators.get("couple", 1)
        ports = (
            StepPort("x-port", "inner", "L", "A", "P", average, (2, 1), (0,)),
            StepPort("y-port", "W", "B", "P", "P", average, (3, 0), (1,)),
        )
        group = CoordinatedJacobi(spec, ports)
        derivation, operator = coordinated_derivation(group, keys[:2], keys[2:])
        compiled = compile_plan(
            replace(plan, derivations=(derivation,)), OperatorRegistry((operator,))
        )
        async with SidEngine(case.registry, selection_policy="crc") as engine:
            refs = tuple(
                engine.store.source(compiled, k, v, authorizer_id="P")
                for k, v in zip(keys[:2], (6.0, 3.0), strict=True)
            )
            eid = engine.open_epoch(
                compiled, refs, outputs=keys[2:], bindings=(ExecutionBinding("xy", "H", "P", "W"),)
            )
            result = await engine.wait(eid)
            assert result.state == DemandState.COMPLETED, result.reason
            np.testing.assert_allclose(
                [r.value for r in result.records], [5.0, 4.0], atol=1e-10, rtol=0
            )
            messages = [e["message"] for e in engine.events if e["kind"] == "DELIVERY"]
            assert any(m.sender_id == "L" and m.receiver_id == "A" for m in messages)
            assert any(m.sender_id == "A" and m.receiver_id == "P" for m in messages)
            assert not any(m.sender_id == "L" and m.receiver_id == "P" for m in messages)
            assert len(engine.store.acceptances) == 1 and not engine._group_sessions
            assert not engine.dispatcher.active and not engine.dispatcher.queue

    asyncio.run(run())
