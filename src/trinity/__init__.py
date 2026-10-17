"""Núcleo verificable de Trinity v0.1; convenciones en docs/diseno_fisico.md."""

from importlib import import_module

# Keep `python -m trinity doctor` usable even when a numerical dependency is absent.
_MODULE_EXPORTS = {
    "cases": ("TABLE_DISTANCES", "three_qubit_case", "two_qubit_case"),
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
    "commutator",
    "compose",
    "couple_pair",
    "density",
    "entropy",
    "evaluate",
    "evolve",
    "expectation",
    "intersect_pair",
    "overlap_fraction",
    "overlap_volume",
    "partial_trace",
    "three_qubit_case",
    "two_qubit_case",
]
