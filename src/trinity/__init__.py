"""Núcleo verificable de Trinity v0.1; convenciones en docs/diseno_fisico.md."""

from importlib import import_module

# Keep `python -m trinity doctor` usable even when a numerical dependency is absent.
_MODULE_EXPORTS = {
    "poisson_spec": ("PoissonTask", "NumericArray", "NumericBudget"),
    "poisson_runtime": ("PoissonEngine",),
    "engine": ("TrinityEngine", "OperationalRelation"),
    "task_spec": (
        "TaskSpec",
        "Operation",
        "Dependency",
        "ExecutionBudget",
        "MessageV2",
        "TaskResult",
        "Certificate",
        "ArithmeticOperators",
        "ArithmeticVerifier",
    ),
    "protocol_integrated": ("run_integrated_protocol",),
    "structure": (
        "Module",
        "World",
        "RegionalBirth",
        "Structure",
        "StructuralRegistry",
        "StructureReport",
        "verify_structure",
        "containment_margin",
    ),
    "runtime": ("ActorRuntime", "Message", "Result", "TaskContract", "TaskStatus"),
    "world_tasks": ("WorkPlan", "WorldExecutor"),
    "growth": ("GrowthBudget", "GrowthManager"),
    "seed": ("cartesian_seed", "audit_seed", "embed_seed"),
    "protocol_architecture": ("run_architecture_protocol",),
    "recursion": ("FirstGenerationResult", "generate_first_generation"),
    "protocol_recursion": ("run_recursion_r1_protocol",),
    "cases": (
        "TABLE_DISTANCES",
        "three_qubit_case",
        "three_qubit_protocol_case",
        "three_qubit_entanglement_case",
        "two_qubit_case",
    ),
    "protocol_3q": ("run_protocol_3q",),
    "protocol_entanglement": ("run_entanglement_protocol",),
    "entanglement": (
        "ThreeQubitDiagnostics",
        "pair_negativity",
        "three_tangle",
        "diagnose_three_qubit_state",
    ),
    "coupling": ("PairCoupling", "couple_pair"),
    "evaluation": ("ConsistencyErrors", "EvaluationResult", "ModelCase", "PairTerm", "evaluate"),
    "geometry": (
        "Geometry",
        "PairIntersection",
        "Sphere",
        "SurfaceRelation",
        "intersect_pair",
        "overlap_fraction",
        "overlap_volume",
    ),
    "operations": (
        "PauliOperation",
        "commutator",
        "compose",
        "density",
        "entropy",
        "evolve",
        "expectation",
        "partial_trace",
    ),
}


def __getattr__(name: str):
    for module, names in _MODULE_EXPORTS.items():
        if name in names:
            value = getattr(import_module(f".{module}", __name__), name)
            globals()[name] = value
            return value
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


__all__ = [
    *[
        name
        for module in (
            "poisson_spec",
            "poisson_runtime",
            "engine",
            "task_spec",
            "protocol_integrated",
            "structure",
            "runtime",
            "world_tasks",
            "growth",
            "seed",
            "protocol_architecture",
        )
        for name in _MODULE_EXPORTS[module]
    ],
    "FirstGenerationResult",
    "generate_first_generation",
    "run_recursion_r1_protocol",
    "TABLE_DISTANCES",
    "ConsistencyErrors",
    "EvaluationResult",
    "Geometry",
    "ModelCase",
    "PairCoupling",
    "PairIntersection",
    "PairTerm",
    "PauliOperation",
    "Sphere",
    "SurfaceRelation",
    "ThreeQubitDiagnostics",
    "commutator",
    "compose",
    "couple_pair",
    "density",
    "diagnose_three_qubit_state",
    "entropy",
    "evaluate",
    "evolve",
    "expectation",
    "intersect_pair",
    "overlap_fraction",
    "overlap_volume",
    "partial_trace",
    "pair_negativity",
    "run_entanglement_protocol",
    "run_protocol_3q",
    "three_qubit_case",
    "three_qubit_entanglement_case",
    "three_qubit_protocol_case",
    "two_qubit_case",
    "three_tangle",
]
