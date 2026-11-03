"""Explicit SID adapters around existing private numerical worlds."""

import threading

import numpy as np

from trinity.poisson_spec import NumericArray
from trinity.sid.operators import Operator
from trinity.sid.types import ValueType
from trinity.world_solver import DEFAULT_BUDGET, BoundaryState


def world_solver_operator(solver, *, task_id, tolerance=1e-10, budget=DEFAULT_BUDGET):
    if not 0 < tolerance < 1:
        raise ValueError("relative solver tolerance must lie in (0,1)")
    lock = threading.Lock()
    sequence = 0
    evidence = []
    from trinity.sid.types import digest

    name = "world-solve:" + digest(
        (
            solver.operator_sha256,
            task_id,
            tolerance,
            budget,
            solver.method,
            NumericArray.pack(solver.coordinates),
        )
    )

    def contract(inputs, outputs, parameters):
        if (
            len(inputs) != 1
            or len(outputs) != 1
            or parameters
            or any(v.value_type != ValueType.FLOAT64_ARRAY for v in (*inputs, *outputs))
            or inputs[0].unit != outputs[0].unit
        ):
            raise ValueError("array world solve requires one compatible input and output")

    def execute(values, parameters):
        nonlocal sequence
        rhs = values[0].array()
        if rhs.shape != (solver.matrix.shape[0],):
            raise ValueError("world RHS shape mismatch")
        with lock:
            sequence += 1
            boundary = BoundaryState.for_rhs(task_id, sequence, rhs)
            result = solver.solve(rhs, boundary_state=boundary, tolerance=tolerance, budget=budget)
            result.verify_contract(boundary, solver.operator_sha256, tolerance)
            evidence.append((boundary, result))
            return (result.value,)

    def validate(values, results, parameters):
        rhs, value = values[0].array(), results[0].array()
        if rhs.shape != value.shape or rhs.shape != (solver.matrix.shape[0],):
            return False
        residual = np.linalg.norm(solver.matrix @ value - rhs) / max(np.linalg.norm(rhs), 1e-300)
        return bool(np.isfinite(residual) and residual <= tolerance)

    return Operator(name, 1, contract, execute, validate, "world-residual-v2"), evidence


def autonomy_operator(matrix, n, *, method="multilevel", policy="fixed", tolerance=1e-10):
    """One private regional problem per invocation; publish only a certified vector."""
    from trinity.regional_autonomy import AutonomousRegionalSolver
    from trinity.sid.types import digest

    matrix = matrix.copy()
    name = "autonomy:" + digest(
        (
            n,
            method,
            policy,
            tolerance,
            matrix.shape,
            NumericArray.pack(matrix.data),
            tuple(int(i) for i in matrix.indices),
            tuple(int(i) for i in matrix.indptr),
        )
    )

    def contract(inputs, outputs, parameters):
        if (
            parameters
            or len(inputs) != 1
            or len(outputs) != 1
            or any(v.value_type != ValueType.FLOAT64_ARRAY for v in (*inputs, *outputs))
            or inputs[0].unit != outputs[0].unit
        ):
            raise ValueError("autonomy requires compatible arrays")

    def execute(values, parameters):
        value, row = AutonomousRegionalSolver(
            matrix, values[0].array(), n, method=method, policy=policy
        ).solve()
        if row["relative_residual"] > tolerance:
            raise ValueError("uncertified autonomous result")
        return (NumericArray.pack(value),)

    def validate(values, results, parameters):
        rhs, value = values[0].array(), results[0].array()
        return value.shape == rhs.shape and bool(
            np.linalg.norm(matrix @ value - rhs) / max(np.linalg.norm(rhs), 1e-300) <= tolerance
        )

    return Operator(name, 1, contract, execute, validate, "autonomy-residual-v2")
