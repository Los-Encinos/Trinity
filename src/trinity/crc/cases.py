"""Small public fixtures and reference answers, separate from runtime decisions."""

from dataclasses import replace

from trinity.sid import Derivation, SidPlan, VariableDefinition, VariableKey, compile_plan
from trinity.sid.cases import energy_case
from trinity.sid.groups import GroupSpec
from trinity.sid.operators import Operator, OperatorRegistry


def coupled_case(*, coordinated=False):
    case = energy_case()
    keys = tuple(VariableKey("W", "coupled", n) for n in ("u", "v", "x", "y"))
    u, v, x, y = keys

    def contract(inputs, outputs, parameters):
        if parameters or len(inputs) != 2 or len(outputs) != 1:
            raise ValueError("two scalar inputs required")

    def compute(values, parameters):
        return ((values[0] + values[1]) / 2,)

    operator = Operator(
        "average",
        1,
        contract,
        compute,
        lambda v, r, p: r == ((v[0] + v[1]) / 2,),
        "average-reference-v1",
    )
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
            Derivation("x", "average", (u, y), (x,)),
            Derivation("y", "average", (v, x), (y,)),
        ),
    )
    spec = GroupSpec("xy", ("x", "y"), (0.0, 0.0), (1.0, 1.0))
    if not coordinated:
        compiled = compile_plan(plan, OperatorRegistry((operator,)), groups=(spec,))
    else:
        from trinity.geometry import Sphere
        from trinity.sid.coordinator import CoordinatedJacobi, StepPort, coordinated_derivation

        case.registry.add_world("inner", "A")
        case.registry.add_module(Sphere("L", (-0.5, 0.0, 0.0), 0.1), "inner")
        group = CoordinatedJacobi(
            spec,
            (
                StepPort("x-port", "inner", "L", "A", "P", operator, (2, 1), (0,)),
                StepPort("y-port", "W", "B", "P", "P", operator, (3, 0), (1,)),
            ),
        )
        derivation, operator = coordinated_derivation(group, keys[:2], keys[2:])
        compiled = compile_plan(
            replace(plan, derivations=(derivation,)), OperatorRegistry((operator,))
        )
    return case.registry, compiled, keys
