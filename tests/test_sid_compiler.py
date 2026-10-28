from dataclasses import replace

import pytest

from trinity.sid import Derivation, UnitSpec, compile_plan, default_registry
from trinity.sid.cases import energy_case
from trinity.sid.planner import Planner


def test_demand_closure_and_affected():
    case = energy_case()
    m, v, h, g, other, k, u, e = case.keys
    planner = Planner(case.compiled)
    assert planner.required((k,)) == {m, v, k}
    assert planner.required((k, u)) == {m, v, h, g, k, u}
    assert planner.affected((v,)) == {v, k, e}
    assert planner.affected((other,)) == {other}


@pytest.mark.parametrize(
    "fault", ["cycle", "duplicate", "missing", "unit", "operator", "authority"]
)
def test_reject_invalid_contract_before_execution(fault):
    case = energy_case()
    plan = case.compiled.plan
    if fault == "cycle":
        plan = replace(
            plan,
            derivations=(
                *plan.derivations[:2],
                replace(plan.derivations[2], inputs=(case.keys[-1], case.keys[-2])),
            ),
        )
    elif fault == "duplicate":
        plan = replace(
            plan, derivations=(*plan.derivations, replace(plan.derivations[0], operation_id="dup"))
        )
    elif fault == "missing":
        plan = replace(plan, variables=plan.variables[1:])
    elif fault == "unit":
        plan = replace(
            plan, variables=(replace(plan.variables[0], unit=UnitSpec()), *plan.variables[1:])
        )
    elif fault == "operator":
        plan = replace(
            plan,
            derivations=(replace(plan.derivations[0], operator_revision=42), *plan.derivations[1:]),
        )
    elif fault == "authority":
        with pytest.raises(ValueError):
            replace(plan.variables[0], authority_id="")
        return
    with pytest.raises(ValueError):
        compile_plan(plan, default_registry())


def test_repeated_operands_preserved():
    from trinity.sid import SidPlan, ValueType, VariableDefinition, VariableKey

    x, y = (VariableKey("w", "t", n) for n in ("x", "y"))
    plan = SidPlan(
        "w",
        "t",
        1,
        "p",
        (
            VariableDefinition(x, "p", ValueType.INTEGER),
            VariableDefinition(y, "p", ValueType.INTEGER, role="derived"),
        ),
        (Derivation("double", "sum", (x, x), (y,)),),
    )
    compiled = compile_plan(plan, default_registry())
    assert compiled.operations["double"].inputs == (x, x)
