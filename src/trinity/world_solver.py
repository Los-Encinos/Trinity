"""Private numerical world contracts and flexible Krylov/local two-level solvers.

Numerical levels are not structural Tiers. No solution reference is accepted.
"""

import hashlib
from collections import Counter
from dataclasses import dataclass
from time import monotonic

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import splu

from .poisson_scaling import Clock
from .poisson_spec import NumericArray, canonical


@dataclass(frozen=True, slots=True)
class SolveBudget:
    max_iterations: int = 2000
    seconds: float = 300.0

    def __post_init__(self):
        if (
            type(self.max_iterations) is not int
            or self.max_iterations < 1
            or isinstance(self.seconds, bool)
            or not np.isfinite(self.seconds)
            or self.seconds <= 0
        ):
            raise ValueError("positive finite solver budget required")


DEFAULT_BUDGET = SolveBudget()


@dataclass(frozen=True, slots=True)
class BoundaryState:
    task_id: str
    revision: int
    rhs_sha256: str

    def __post_init__(self):
        if (
            not isinstance(self.task_id, str)
            or not self.task_id.strip()
            or type(self.revision) is not int
            or self.revision < 0
            or not isinstance(self.rhs_sha256, str)
            or len(self.rhs_sha256) != 64
        ):
            raise ValueError("invalid boundary contract")

    @classmethod
    def for_rhs(cls, task_id, revision, rhs):
        return cls(task_id, revision, NumericArray.pack(rhs).sha256)


@dataclass(frozen=True, slots=True)
class WorldResult:
    value: NumericArray
    relative_residual: float
    iterations: int
    status: str
    boundary: BoundaryState
    evidence_sha256: str
    operator_sha256: str

    def verify_contract(self, boundary, operator_sha256, tolerance):
        evidence = hashlib.sha256(
            canonical(
                [
                    boundary.task_id,
                    boundary.revision,
                    boundary.rhs_sha256,
                    self.value.sha256,
                    self.relative_residual,
                    self.iterations,
                    self.status,
                    operator_sha256,
                ]
            )
        ).hexdigest()
        if (
            self.boundary != boundary
            or self.operator_sha256 != operator_sha256
            or evidence != self.evidence_sha256
            or self.status != "converged"
            or not 0 <= self.relative_residual <= tolerance
        ):
            raise ValueError("world result contract or evidence mismatch")


class ArraySpace:
    def dot(self, left, right):
        return float(left @ right)

    def norm(self, value):
        return float(np.linalg.norm(value))

    def combine(self, values, coefficients):
        result = np.zeros_like(values[0])
        for value, coefficient in zip(values, coefficients, strict=True):
            result += coefficient * value
        return result


def fgmres(
    space,
    rhs,
    multiply,
    precondition,
    *,
    tolerance=5e-11,
    budget=DEFAULT_BUDGET,
    checkpoint=None,
    guard=None,
    restart=20,
):
    """Right FGMRES, two-pass MGS; restart/candidate acceptance uses true residual.

    The vector space can keep every vector distributed in its owning world.
    Only the small Hessenberg system is global. Inexact/variable M is allowed.
    """
    start = monotonic()
    value = space.combine([rhs], [0.0])
    norm_rhs = space.norm(rhs)
    if norm_rhs == 0:
        return value, {"iterations": 0, "history": [(0, 0.0)], "converged": True}
    residual, iterations = rhs, 0
    history = [(0, 1.0)]
    while iterations < budget.max_iterations:
        if monotonic() - start > budget.seconds:
            raise TimeoutError("solver time budget")
        if guard:
            guard()
        beta = space.norm(residual)
        basis = [space.combine([residual], [1 / beta])]
        corrected = []
        hessenberg = np.zeros((restart + 1, restart))
        target = np.zeros(restart + 1)
        target[0] = beta
        base_value = value
        for j in range(min(restart, budget.max_iterations - iterations)):
            iterations += 1
            if guard:
                guard()
            if monotonic() - start > budget.seconds:
                raise TimeoutError("solver time budget")
            z = precondition(basis[j], iterations)
            corrected.append(z)
            w = multiply(z)
            for _ in range(2):
                for i in range(j + 1):
                    projection = space.dot(basis[i], w)
                    hessenberg[i, j] += projection
                    w = space.combine([w, basis[i]], [1, -projection])
            length = space.norm(w)
            hessenberg[j + 1, j] = length
            coefficients, *_ = np.linalg.lstsq(
                hessenberg[: j + 2, : j + 1], target[: j + 2], rcond=None
            )
            estimate = float(
                np.linalg.norm(target[: j + 2] - hessenberg[: j + 2, : j + 1] @ coefficients)
                / norm_rhs
            )
            inspect = (
                iterations % 10 == 0
                or estimate <= tolerance
                or j == restart - 1
                or iterations == budget.max_iterations
                or length <= np.finfo(float).tiny
            )
            if inspect:
                value = space.combine([base_value, *corrected], [1, *coefficients])
                residual = space.combine([rhs, multiply(value)], [1, -1])
                true_residual = space.norm(residual) / norm_rhs
                history.append((iterations, true_residual))
                if checkpoint:
                    checkpoint(iterations, true_residual, value, residual)
                if true_residual <= tolerance:
                    return value, {"iterations": iterations, "history": history, "converged": True}
                if length <= np.finfo(float).tiny:
                    break
            if j == restart - 1 or iterations == budget.max_iterations:
                break
            basis.append(space.combine([w], [1 / length]))
    return value, {"iterations": iterations, "history": history, "converged": False}


class WorldSolver:
    """One operator snapshot, private factors, monotone boundary/task revisions."""

    def __init__(self, operator, coordinates, *, method="direct", clock=None, work=None):
        if method not in ("direct", "multilevel"):
            raise ValueError("unknown local solver")
        self.matrix = csr_matrix(operator, copy=True)
        self.matrix.sort_indices()
        self.coordinates = np.array(coordinates, copy=True)
        self.diagonal = self.matrix.diagonal()
        if (
            self.matrix.shape != (len(self.diagonal), len(self.diagonal))
            or not len(self.diagonal)
            or not np.isfinite(self.matrix.data).all()
            or np.any(self.diagonal <= 0)
            or (self.matrix - self.matrix.T).nnz
            or self.coordinates.shape != (len(self.diagonal), 3)
        ):
            raise ValueError("finite symmetric positive-diagonal local operator required")
        for data in (self.matrix.data, self.matrix.indices, self.matrix.indptr, self.coordinates):
            data.flags.writeable = False
        self.method = method
        fingerprint = hashlib.sha256(self.matrix.data)
        fingerprint.update(self.matrix.indices)
        fingerprint.update(self.matrix.indptr)
        self.operator_sha256 = fingerprint.hexdigest()
        self.clock = clock if clock is not None else Clock()
        self.work = work if work is not None else Counter()
        self.revisions, self.cancelled = {}, set()
        self.seed_operator = None
        with self.clock.phase("numeric"):
            if method == "direct":
                self.factor = splu(self.matrix.tocsc(), permc_spec="COLAMD")
                self.factor_nnz = self.factor.L.nnz + self.factor.U.nnz
                self.work["local_factorizations"] += 1
                self.work["factor_nonzeros"] += self.factor_nnz
            else:
                lo = self.coordinates.min(axis=0)
                extent = np.maximum(self.coordinates.max(axis=0) - lo + 1, 1)
                labels = np.minimum(6, (self.coordinates - lo) * 7 // extent).astype(int)
                _, aggregate = np.unique(labels @ np.array([49, 7, 1]), return_inverse=True)
                counts = np.bincount(aggregate)
                self.prolong = csr_matrix(
                    (1 / np.sqrt(counts[aggregate]), (np.arange(len(aggregate)), aggregate)),
                    shape=(len(aggregate), len(counts)),
                )
                self.restrict = self.prolong.T.tocsr()
                self.coarse = (self.restrict @ self.matrix @ self.prolong).tocsc()
                self.factor = splu(self.coarse, permc_spec="COLAMD")
                self.factor_nnz = self.factor.L.nnz + self.factor.U.nnz
                bound = np.asarray(abs(self.matrix).sum(axis=1)).ravel() / self.diagonal
                self.omega = 1 / max(bound)
                self.work["coarse_factorizations"] += 1
                self.work["factor_nonzeros"] += self.factor_nnz

    def cancel(self, task_id):
        self.cancelled.add(task_id)

    def multiply(self, value):
        with self.clock.phase("numeric"):
            self.work["local_operator_nonzero_visits"] += self.matrix.nnz
            return self.matrix @ value

    def cycle(self, rhs, iteration=0):
        with self.clock.phase("numeric"):
            value = np.zeros_like(rhs)
            for _ in range(2):
                value += self.omega * (rhs - self.matrix @ value) / self.diagonal
            coarse_rhs = self.restrict @ (rhs - self.matrix @ value)
            coarse_value = self.factor.solve(coarse_rhs)
            value += self.prolong @ coarse_value
            for _ in range(2):
                value += self.omega * (rhs - self.matrix @ value) / self.diagonal
            self.work["local_operator_nonzero_visits"] += 5 * self.matrix.nnz
            self.work["transfer_nonzero_visits"] += self.prolong.nnz + self.restrict.nnz
            self.work["coarse_triangular_nonzero_visits"] += self.factor_nnz
            self.work["coarse_solves"] += 1
        with self.clock.phase("certification"):
            defect = np.linalg.norm(self.coarse @ coarse_value - coarse_rhs)
            if defect > 1e-10 * max(np.linalg.norm(coarse_rhs), 1e-300):
                raise ValueError("local coarse certificate")
            self.work["coarse_certificates"] += 1
            self.work["certificate_nonzero_visits"] += self.coarse.nnz
        if self.seed_operator is not None:
            value += self.seed_operator(rhs)
        return value

    def solve(self, rhs, boundary_state, tolerance=1e-11, budget=DEFAULT_BUDGET):
        rhs = np.array(rhs, dtype=float, copy=True)
        if (
            rhs.shape != self.diagonal.shape
            or not np.isfinite(rhs).all()
            or not 0 < tolerance < 1
            or boundary_state.rhs_sha256 != NumericArray.pack(rhs).sha256
        ):
            raise ValueError("world rhs/boundary contract")
        task = boundary_state.task_id
        if boundary_state.revision <= self.revisions.get(task, -1):
            raise ValueError("obsolete or duplicate boundary revision")
        self.revisions[task] = boundary_state.revision
        if task in self.cancelled:
            return self.result(np.zeros_like(rhs), rhs, boundary_state, 0, "cancelled")
        start = monotonic()
        if self.method == "direct":
            with self.clock.phase("numeric"):
                value = self.factor.solve(rhs)
                self.work["local_triangular_nonzero_visits"] += self.factor_nnz
            iterations, converged = 1, True
        else:

            def guard():
                if task in self.cancelled:
                    raise RuntimeError("world cancelled")

            value, row = fgmres(
                ArraySpace(),
                rhs,
                self.multiply,
                self.cycle,
                tolerance=tolerance,
                budget=budget,
                guard=guard,
            )
            iterations, converged = row["iterations"], row["converged"]
        self.work["local_solves"] += 1
        self.work["local_iterations"] += iterations
        status = (
            "converged"
            if converged and monotonic() - start <= budget.seconds
            else "budget_exhausted"
        )
        result = self.result(value, rhs, boundary_state, iterations, status)
        if result.status == "converged" and result.relative_residual > tolerance:
            raise ValueError("local true residual certificate")
        return result

    def result(self, value, rhs, boundary, iterations, status):
        with self.clock.phase("certification"):
            norm = np.linalg.norm(rhs)
            residual = float(np.linalg.norm(self.matrix @ value - rhs) / max(norm, 1e-300))
            self.work["certificate_nonzero_visits"] += self.matrix.nnz
            if not np.isfinite(value).all() or not np.isfinite(residual):
                raise ValueError("nonfinite local result")
            data = NumericArray.pack(value)
            evidence = hashlib.sha256(
                canonical(
                    [
                        boundary.task_id,
                        boundary.revision,
                        boundary.rhs_sha256,
                        data.sha256,
                        residual,
                        iterations,
                        status,
                        self.operator_sha256,
                    ]
                )
            ).hexdigest()
            self.work["local_certificates"] += 1
        return WorldResult(
            data, residual, iterations, status, boundary, evidence, self.operator_sha256
        )
