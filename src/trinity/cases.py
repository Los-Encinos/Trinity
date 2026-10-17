"""Casos deterministas de verificación, sin barridos experimentales.

Dos cúbits reproduce la sección 6. Tres cúbits usa los generadores de la sección
7.2; centros, estado, acoplamientos y observable son parámetros de prueba elegidos.
"""

import numpy as np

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
