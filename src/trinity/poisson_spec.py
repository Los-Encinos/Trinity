"""Immutable numerical inputs; no solution reference enters the executor contract."""

import hashlib
import json
import math
from dataclasses import asdict, dataclass
from fractions import Fraction
from itertools import product

import numpy as np
from scipy.sparse import csr_matrix

from .geometry import Sphere
from .structure import StructuralRegistry

PROTOCOL_ID = "trinity-poisson-v0.3"
MODELS = ("C-CG", "C-HG", "T-fija", "T-rotada", "T-completa", "T-selectiva")
OPERATORS = ("poisson-residual@1", "patch-factor@1", "patch-solve@1", "patch-combine@1")


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(data):
    return hashlib.sha256(data).hexdigest()


@dataclass(frozen=True, slots=True)
class NumericArray:
    shape: tuple[int, ...]
    data: bytes

    def __post_init__(self):
        if (
            not isinstance(self.shape, tuple)
            or not self.shape
            or any(type(n) is not int or n < 0 for n in self.shape)
            or not isinstance(self.data, bytes)
            or len(self.data) != math.prod(self.shape) * 8
        ):
            raise ValueError("invalid immutable float64 array")
        if not np.isfinite(self.array()).all():
            raise ValueError("nonfinite numerical payload")

    @classmethod
    def pack(cls, value):
        array = np.asarray(value, dtype="<f8", order="C")
        return cls(array.shape, array.tobytes())

    def array(self):
        # The backing object is bytes: callers cannot re-enable writable access.
        return np.frombuffer(self.data, dtype="<f8").reshape(self.shape)

    @property
    def sha256(self):
        return digest(canonical({"shape": self.shape, "dtype": "<f8"}) + self.data)


@dataclass(frozen=True, slots=True)
class NumericBudget:
    max_iterations: int = 2000
    max_local_solves: int = 12000
    max_modules: int = 11
    max_tier: int = 2
    max_pending: int = 128
    max_rss_bytes: int = 512 * 1024**2
    timeout: float = 300.0

    def __post_init__(self):
        if any(type(v) is not int or v < 1 for k, v in asdict(self).items() if k != "timeout"):
            raise ValueError("positive integer numerical budgets required")
        if isinstance(self.timeout, bool) or not math.isfinite(self.timeout) or self.timeout <= 0:
            raise ValueError("positive finite timeout required")


@dataclass(frozen=True, slots=True)
class PoissonTask:
    id: str
    data: NumericArray
    indices: tuple[int, ...]
    indptr: tuple[int, ...]
    rhs: NumericArray
    patches: tuple[tuple[str, tuple[int, ...]], ...]
    budget: NumericBudget = NumericBudget()
    revision: int = 0
    validation: str = "poisson-float64-v1"

    def __post_init__(self):
        if (
            not isinstance(self.id, str)
            or not self.id.strip()
            or type(self.revision) is not int
            or self.revision < 0
            or self.validation != "poisson-float64-v1"
            or not isinstance(self.budget, NumericBudget)
            or not isinstance(self.data, NumericArray)
            or self.data.shape != (2107,)
            or not isinstance(self.rhs, NumericArray)
            or self.rhs.shape != (343,)
        ):
            raise ValueError("invalid Poisson contract")
        if (
            not isinstance(self.indices, tuple)
            or len(self.indices) != 2107
            or any(type(i) is not int or not 0 <= i < 343 for i in self.indices)
            or not isinstance(self.indptr, tuple)
            or len(self.indptr) != 344
            or any(type(i) is not int for i in self.indptr)
            or self.indptr[0] != 0
            or self.indptr[-1] != 2107
            or any(a >= b for a, b in zip(self.indptr, self.indptr[1:], strict=False))
        ):
            raise ValueError("invalid CSR structure")
        matrix = self.matrix()
        if not matrix.has_canonical_format or not np.linalg.norm(self.rhs.array()) > 0:
            raise ValueError("noncanonical CSR or zero rhs")
        # This contract fixes the seven-point operator, including the physical boundary.
        expected = stencil_matrix()
        if (matrix != expected).nnz:
            raise ValueError("matrix differs from the declared Poisson operator")
        if (
            not isinstance(self.patches, tuple)
            or tuple(p[0] for p in self.patches) != ("S1", "S2", "S3", "T1", "T2", "T3")
            or any(
                not isinstance(s, tuple)
                or not s
                or any(type(i) is not int or not 0 <= i < 343 for i in s)
                or tuple(sorted(set(s))) != s
                for _, s in self.patches
            )
            or [len(s) for _, s in self.patches] != [271, 271, 271, 19, 19, 19]
            or set.union(*(set(s) for _, s in self.patches[:3])) != set(range(343))
        ):
            raise ValueError("invalid patch incidence")

    def matrix(self):
        return csr_matrix((self.data.array(), self.indices, self.indptr), shape=(343, 343))

    @property
    def problem_sha256(self):
        return digest(
            canonical(
                {
                    "data": self.data.sha256,
                    "indices": self.indices,
                    "indptr": self.indptr,
                    "rhs": self.rhs.sha256,
                }
            )
        )


def stencil_matrix():
    rows, cols, values = [], [], []
    for i, j, k in product(range(7), repeat=3):
        q = 49 * i + 7 * j + k
        rows.append(q)
        cols.append(q)
        values.append(384.0)
        for axis, stride in enumerate((49, 7, 1)):
            coordinate = (i, j, k)[axis]
            for direction in (-1, 1):
                if 0 <= coordinate + direction < 7:
                    rows.append(q)
                    cols.append(q + direction * stride)
                    values.append(-64.0)
    return csr_matrix((values, (rows, cols)), shape=(343, 343))


def centres(rotated=False):
    points = ((Fraction(-1, 4), 0, 0), (Fraction(1, 4), 0, 0), (0, Fraction(1, 4), 0))
    return tuple((-y, x, z) if rotated else (x, y, z) for x, y, z in points)


def patch_indices(rotated=False):
    points = tuple(product((Fraction(i, 8) - Fraction(1, 2) for i in range(1, 8)), repeat=3))

    def inside(center, radius):
        return tuple(
            q
            for q, p in enumerate(points)
            if sum((a - b) ** 2 for a, b in zip(p, center, strict=True)) <= radius**2
        )

    cs = centres(rotated)
    main = tuple((f"S{i}", inside(c, Fraction(63, 100))) for i, c in enumerate(cs, 1))
    extra = tuple(
        (f"T{i}", inside((x, y, z + Fraction(1, 10)), Fraction(1, 5)))
        for i, (x, y, z) in enumerate(cs, 1)
    )
    return main + extra


def numerical_registry(rotated=False):
    registry = StructuralRegistry(Sphere("E", (0, 0, 0), 1.5))
    registry.add_world("W", "E")
    for i, c in enumerate(centres(rotated), 1):
        registry.add_module(Sphere(f"P{i}", c, 0.63), "W")
    registry.create_child(
        Sphere("H", (0, 0, 0), 0.125),
        "W",
        ("P1", "P2", "P3"),
        provenance="explicit-triple-poisson-v0.3",
    )
    for i, c in enumerate(centres(rotated), 1):
        registry.add_world(f"W{i}", f"P{i}")
        registry.add_module(Sphere(f"L{i}", c, 0.627), f"W{i}")
    return registry


def candidate_sphere(i, rotated=False):
    x, y, z = centres(rotated)[i - 1]
    return Sphere(f"Q{i}", (x, y, z + Fraction(1, 10)), 0.2)
