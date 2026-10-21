"""Declared geometric fixtures and input-only problems for the v0.2 protocol."""

from .geometry import Sphere
from .structure import StructuralRegistry
from .task_spec import Dependency, Operation, TaskSpec


def cooperative_fixture(*, preexisting=True, impossible=False, principals=2):
    r = StructuralRegistry(Sphere("root", (0, 0, 0), 8))
    r.add_world("main", "root")
    offset = 1.5 if impossible else 0.5
    for name, sign in (("A", -1), ("B", 1)):
        center = sign * offset
        r.add_module(Sphere(name, (center, 0, 0), 1), "main")
        r.add_world(f"inside:{name}", name)
        for index, shift in enumerate((-0.125, 0.125)):
            r.add_module(Sphere(f"{name}{index}", (center + shift, 0, 0), 0.25), f"inside:{name}")
        if preexisting:
            r.create_pair_child(f"h:{name}", f"inside:{name}", (f"{name}0", f"{name}1"))
    for i in range(2, principals):
        r.add_module(Sphere(f"extra:{i:03}", (0.5, 0, 0), 1), "main")
    if preexisting and not impossible:
        r.create_pair_child("H", "main", ("A", "B"))
    return r


def cooperative_problem(task_id="cooperate", **kwargs):
    return TaskSpec(
        task_id,
        (
            Operation("a", "sum@1", (1, 2), "inside:A"),
            Operation("b", "product@1", (2, 4), "inside:B"),
            Operation("h", "product@1", (Dependency("a"), Dependency("b")), "main"),
            Operation("out", "lt@1", (Dependency("h"), 25), "main"),
        ),
        "out",
        "boolean",
        **kwargs,
    )


def arithmetic_flow(size, task_id="flow", **kwargs):
    """Exactly size integer contributions, pair products then sum and comparison."""
    if type(size) is not int or size < 2:
        raise ValueError("at least two contributions required")
    values = tuple(range(1, size + 1))
    pairs = tuple(
        Operation(f"pair:{i:04}", "product@1", values[i : i + 2]) for i in range(0, size, 2)
    )
    operations = (
        *pairs,
        Operation("total", "sum@1", tuple(Dependency(p.id) for p in pairs)),
        Operation("out", "lt@1", (Dependency("total"), size**3)),
    )
    return TaskSpec(task_id, operations, "out", "boolean", **kwargs)


def independent_oracle(spec):
    """Protocol-only evaluator. Never handed to TrinityEngine or its handlers."""
    import math

    pending = {n.id: n for n in spec.operations}
    results = {}
    while pending:
        for name, node in tuple(pending.items()):
            if any(
                isinstance(x, Dependency) and x.operation_id not in results for x in node.inputs
            ):
                continue
            values = [
                results[x.operation_id] if isinstance(x, Dependency) else x for x in node.inputs
            ]
            if node.operator == "sum@1":
                result = sum(values)
            elif node.operator == "product@1":
                result = math.prod(values)
            else:
                result = values[0] < values[1]
            results[name] = result
            del pending[name]
    return results
