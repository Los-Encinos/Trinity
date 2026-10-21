"""Casos deterministas de verificación, sin barridos experimentales.

Dos cúbits reproduce la sección 6. Tres cúbits usa los generadores de la sección
7.2; centros, estado, acoplamientos y observable son parámetros de prueba elegidos.
"""

import numpy as np

from ._validation import finite_real
from .evaluation import ModelCase, PairTerm
from .geometry import Geometry, Sphere
from .operations import PauliOperation

TABLE_DISTANCES = (0.25, 0.50, 0.75, 1.00, 1.25, 1.50, 1.75)


def two_qubit_case(distance: float = 1.0, strength: float = np.pi / 4) -> ModelCase:
    """Section 6: radius one, |++>, ZZ; requires a circular intersection."""
    geometry = Geometry((Sphere("q1", (0, 0, 0), 1), Sphere("q2", (distance, 0, 0), 1)))
    # A distance is a nonnegative scalar, not a signed displacement.
    if distance < 0:
        raise ValueError("distance must be nonnegative")
    return ModelCase(
        geometry,
        (PairTerm("ZZ12", ("q1", "q2"), "ZZ", strength),),
        np.full(4, 0.5, dtype=np.complex128),
        ("ZZ12",),
    )


def three_qubit_case(schedule: tuple[str, ...] = ("A", "B")) -> ModelCase:
    """Section 7.2 generators with declared test parameters; not a new postulate."""
    geometry = Geometry(tuple(Sphere(f"q{i + 1}", (i, 0, 0), 1) for i in range(3)))
    initial = np.zeros(8, dtype=np.complex128)
    initial[0] = 1
    return ModelCase(
        geometry,
        (
            PairTerm("A", ("q1", "q2"), "XX", np.pi / 4),
            PairTerm("B", ("q2", "q3"), "ZZ", np.pi / 4),
        ),
        initial,
        schedule,
        {"XXI": PauliOperation(("q1", "q2"), "XX", 0).generator(geometry.ids)},
    )


def three_qubit_protocol_case(schedule: tuple[str, ...] = ("A", "B")) -> ModelCase:
    """Protocol 3Q v0.1: a/r=1.5, separated endpoints, XXI and YXZ.

    This named configuration is distinct from the original a/r=1 reference.
    Only the two chronological schedules in the protocol are accepted.
    """
    if tuple(schedule) not in (("A", "B"), ("B", "A")):
        raise ValueError("protocol 3Q requires schedule (A, B) or (B, A)")
    geometry = Geometry(
        tuple(Sphere(f"q{i + 1}", (x, 0, 0), 1) for i, x in enumerate((-1.5, 0, 1.5))),
        length_unit="L",
    )
    initial = np.zeros(8, dtype=np.complex128)
    initial[0] = 1
    return ModelCase(
        geometry,
        (
            PairTerm("A", ("q1", "q2"), "XX", np.pi / 4),
            PairTerm("B", ("q2", "q3"), "ZZ", np.pi / 4),
        ),
        initial,
        schedule,
        {
            "XXI": PauliOperation(("q1", "q2"), "XX", 0).generator(geometry.ids),
            "YXZ": PauliOperation(geometry.ids, "YXZ", 0).generator(geometry.ids),
        },
    )


def three_qubit_entanglement_case(
    schedule: tuple[str, ...] = ("A", "B"), *, x: float = 1.5, y: float = 1.5
) -> ModelCase:
    """Protocol choice: |00+>, circular neighbors, separated endpoints; units L."""
    x, y = finite_real(x, "x"), finite_real(y, "y")
    if not (0 < x < 2 and 0 < y < 2 and x + y > 2):
        raise ValueError("protocol domain requires 0 < x,y < 2 and x+y > 2")
    schedule = tuple(schedule)
    if schedule not in (("A", "B"), ("B", "A")):
        raise ValueError("protocol requires schedule (A, B) or (B, A)")
    geometry = Geometry(
        tuple(Sphere(f"q{i + 1}", (v, 0, 0), 1) for i, v in enumerate((-x, 0, y))),
        length_unit="L",
    )
    initial = np.zeros(8, dtype=np.complex128)
    initial[:2] = 1 / np.sqrt(2)
    return ModelCase(
        geometry,
        (
            PairTerm("A", ("q1", "q2"), "XX", np.pi / 4),
            PairTerm("B", ("q2", "q3"), "ZZ", np.pi / 4),
        ),
        initial,
        schedule,
        {
            name: PauliOperation(
                tuple(q for q, p in zip(geometry.ids, name, strict=True) if p != "I"),
                name.replace("I", ""),
                0,
            ).generator(geometry.ids)
            for name in ("XXZ", "YXI", "XXI", "YXZ")
        },
    )
