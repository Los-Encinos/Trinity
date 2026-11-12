"""P5: sparse discrete Poisson, equivalent numerical capacity, independent stencil.

This is a classical organizational experiment. Neither spheres nor a coarse
correction imply a quantum algorithm. The smooth manufactured input is an
eigenvector and is deliberately retained as a conformance/overhead diagnostic.
"""

from __future__ import annotations

import hashlib
import time
from pathlib import Path

import numpy as np
from scipy.sparse import diags, eye, kron
from scipy.sparse.linalg import LinearOperator, cg, splu

from trinity.poisson_scaling import prolongation

from .audit import canonical, write_json

ARMS = ("jacobi", "flat_diag", "geometry_diag", "h_diag", "flat_coarse", "h_coarse")


def matrix(n):
    if not isinstance(n, int) or n < 3:
        raise ValueError("n must be an integer >= 3")
    one = diags((-np.ones(n - 1), 2 * np.ones(n), -np.ones(n - 1)), (-1, 0, 1), format="csr")
    identity = eye(n, format="csr")
    return (
        (
            kron(kron(one, identity), identity)
            + kron(kron(identity, one), identity)
            + kron(kron(identity, identity), one)
        )
        * (n + 1) ** 2
    ).tocsr()


def external_stencil(vector, n):
    """Independent indexing-based operator, never calls matrix() or its matvec."""
    grid = np.asarray(vector, dtype=float).reshape(n, n, n)
    padded = np.pad(grid, 1)
    return (
        (
            6 * grid
            - padded[:-2, 1:-1, 1:-1]
            - padded[2:, 1:-1, 1:-1]
            - padded[1:-1, :-2, 1:-1]
            - padded[1:-1, 2:, 1:-1]
            - padded[1:-1, 1:-1, :-2]
            - padded[1:-1, 1:-1, 2:]
        )
        * (n + 1) ** 2
    ).ravel()


def manufactured(n, family):
    line = np.arange(1, n + 1) / (n + 1)
    x, y, z = np.meshgrid(line, line, line, indexing="ij")
    smooth = np.sin(np.pi * x) * np.sin(np.pi * y) * np.sin(np.pi * z)
    if family in {"smooth", "continuous"}:
        values = smooth
    elif family == "localized":
        distance = (x - 0.35) ** 2 + (y - 0.55) ** 2 + (z - 0.65) ** 2
        values = smooth * np.exp(-80 * distance)
    elif family == "multiscale":
        values = np.zeros_like(smooth)
        for k in range(1, n // 3 + 1):
            values += (
                np.sin(k * np.pi * x)
                * np.sin((k + 1) * np.pi * y)
                * np.sin((k + 2) * np.pi * z)
                / k**2
            )
    else:
        raise ValueError("unknown manufactured family")
    reference = values.ravel()
    rhs = 3 * np.pi**2 * reference if family == "continuous" else external_stencil(reference, n)
    return rhs, reference


def partition(n):
    line = np.arange(1, n + 1) / (n + 1)
    points = np.stack(np.meshgrid(line, line, line, indexing="ij"), axis=-1).reshape(-1, 3)
    centers = np.array([[0.25, 0.5, 0.5], [0.75, 0.5, 0.5], [0.5, 0.75, 0.5]])
    patches = [
        np.flatnonzero(np.linalg.norm(points - center, axis=1) <= 0.627) for center in centers
    ]
    multiplicity = np.zeros(n**3, dtype=int)
    for indices in patches:
        multiplicity[indices] += 1
    background = np.flatnonzero(multiplicity == 0)
    multiplicity[background] = 1
    return patches, background, multiplicity


def structural_certificate():
    centers = [[0.25, 0.5, 0.5], [0.75, 0.5, 0.5], [0.5, 0.75, 0.5]]
    margins = [0.627 - np.linalg.norm(np.array(c) - 0.5) - 0.25 for c in centers]
    if min(margins) <= 1e-12:
        raise ValueError("invalid regional witness")
    return {
        "host": {"id": "E", "center": [0.5] * 3, "radius": 2.0, "tier": 1},
        "world": {"id": "interior-E", "host": "E", "tier": 2},
        "providers": [
            {
                "id": f"P{i}",
                "center": c,
                "radius": 0.627,
                "world": "interior-E",
                "tier": 2,
                "generation": 0,
            }
            for i, c in enumerate(centers)
        ],
        "H": {
            "id": "H",
            "center": [0.5] * 3,
            "radius": 0.25,
            "tier": 2,
            "world": "interior-E",
            "generation": 1,
            "parents": ["P0", "P1", "P2"],
        },
        "containment_margins": margins,
        "construction": "explicit positive-ball witness, not general R1 solver",
    }


class RegionalPreconditioner:
    """Identical additive diagonal/coarse operators through different message routes."""

    def __init__(self, operator, n, arm, output):
        if arm not in ARMS:
            raise ValueError("unknown arm")
        self.n, self.arm = n, arm
        self.diagonal = operator.diagonal()
        self.patches, self.background, self.count = partition(n)
        self.messages = 0
        self.logical_bytes = 0
        self.calls = 0
        self.checks = 0
        self.coarse_calls = 0
        self.coordination_s = 0.0
        self.certificate = structural_certificate()
        self.trace = Path(output).joinpath("messages.jsonl").open("w", encoding="utf-8")
        self.chain = "0" * 64
        self.prolongation = self.factor = None
        if arm.endswith("coarse"):
            coarse = min(7, (n - 1) // 2)
            self.prolongation = prolongation(n, coarse)
            reduced = (self.prolongation.T @ operator @ self.prolongation).tocsc()
            self.factor = splu(reduced, permc_spec="NATURAL")
        self.allowed = set()
        if arm.startswith("h_"):
            self.allowed.update({("E", "H"), ("H", "E")})
            for index in range(3):
                self.allowed.update({("H", f"P{index}"), (f"P{index}", "H")})
        else:
            for index in range(3):
                self.allowed.update({("E", f"P{index}"), (f"P{index}", "E")})

    def send(self, sender, receiver, values, support):
        started = time.perf_counter()
        if (sender, receiver) not in self.allowed:
            raise ValueError("UNAUTHORIZED_ROUTE")
        array = np.asarray(values, dtype="<f8")
        if array.shape != (len(support),) or not np.isfinite(array).all():
            raise ValueError("INVALID_REGIONAL_PAYLOAD")
        self.checks += 1
        payload = array.tobytes()
        header = {
            "sender": sender,
            "receiver": receiver,
            "iteration": self.calls,
            "sequence": self.messages,
            "catalog_version": 1,
            "scope_hash": hashlib.sha256(np.asarray(support, dtype="<i8").tobytes()).hexdigest(),
            "payload_hash": hashlib.sha256(payload).hexdigest(),
            "entries": len(support),
            "previous_hash": self.chain,
        }
        serialized = canonical(header)
        self.chain = hashlib.sha256(serialized + payload).hexdigest()
        self.logical_bytes += len(serialized) + len(payload)
        self.messages += 1
        self.trace.write(
            canonical(
                {**header, "hash": self.chain, "bytes_logical": len(serialized) + len(payload)}
            ).decode()
            + "\n"
        )
        self.coordination_s += time.perf_counter() - started
        return array

    def apply(self, residual):
        self.calls += 1
        if self.arm == "jacobi":
            return residual / self.diagonal
        result = np.zeros_like(residual)
        mediator = "H" if self.arm.startswith("h_") else "E"
        whole = np.arange(len(residual))
        if mediator == "H":
            self.send("E", "H", residual, whole)
        for index, indices in enumerate(self.patches):
            local = self.send(mediator, f"P{index}", residual[indices], indices)
            contribution = local / (self.diagonal[indices] * self.count[indices])
            received = self.send(f"P{index}", mediator, contribution, indices)
            # Local numerical certificate uses only authorized entries.
            expected = local / (self.diagonal[indices] * self.count[indices])
            if not np.array_equal(received, expected):
                raise ValueError("INVALID_NUMERIC_CONTRIBUTION")
            result[indices] += received
        result[self.background] = residual[self.background] / self.diagonal[self.background]
        if self.factor is not None:
            self.coarse_calls += 1
            result += self.prolongation @ self.factor.solve(self.prolongation.T @ residual)
        if mediator == "H":
            self.send("H", "E", result, whole)
        return result

    def close(self):
        self.trace.close()


def solve(rhs, n, arm, output, maxiter=2000):
    """The solver receives no manufactured solution or evaluator output."""
    setup_start = time.perf_counter()
    operator = matrix(n)
    preconditioner = RegionalPreconditioner(operator, n, arm, output)
    setup_s = time.perf_counter() - setup_start
    history = []
    norm_rhs = np.linalg.norm(rhs)
    started = time.perf_counter()

    def callback(iterate):
        history.append(
            {
                "iteration": len(history) + 1,
                "elapsed_s": time.perf_counter() - started,
                "relative_residual": float(
                    np.linalg.norm(rhs - external_stencil(iterate, n)) / norm_rhs
                ),
            }
        )

    try:
        solution, info = cg(
            operator,
            rhs,
            x0=np.zeros_like(rhs),
            rtol=5e-11,
            atol=0.0,
            maxiter=maxiter,
            callback=callback,
            M=LinearOperator(operator.shape, matvec=preconditioner.apply, dtype=np.float64),
        )
    finally:
        preconditioner.close()
    solve_s = time.perf_counter() - started
    return solution, {
        "solver_info": int(info),
        "iterations": len(history),
        "setup_s": setup_s,
        "solve_s": solve_s,
        "coordination_s": preconditioner.coordination_s,
        "preconditioner_calls": preconditioner.calls,
        "coarse_calls": preconditioner.coarse_calls,
        "messages_total": preconditioner.messages,
        "bytes_logical": preconditioner.logical_bytes,
        "admissibility_checks": preconditioner.checks,
        "message_chain": preconditioner.chain,
        "sparse_operator_bytes": operator.data.nbytes
        + operator.indices.nbytes
        + operator.indptr.nbytes,
        "history": history,
        "structure": preconditioner.certificate,
    }


def jobs(config):
    cfg = config.get("p5", config)
    sizes = cfg.get("sizes", [7, 15, 31, 63])
    repetitions = cfg.get("repetitions", 5)
    result = []
    # Progressive coverage, then repeated timings; never sort by observed quality.
    for repetition in range(-1, repetitions):
        for n in sizes:
            for family_index, family in enumerate(("smooth", "localized", "multiscale")):
                offset = (max(repetition, 0) + family_index) % len(ARMS)
                order = ARMS[offset:] + ARMS[:offset]
                block = f"p5-n{n}-{family}-r{repetition}"
                for arm in order:
                    result.append(
                        {
                            "job_id": f"{block}-{arm}",
                            "problem_id": "P5",
                            "phase": "E-D",
                            "block_id": block,
                            "n": n,
                            "family": family,
                            "arm": arm,
                            "repetition": repetition,
                            "maxiter": cfg.get("maxiter", 2000),
                            "measurement_role": "warmup" if repetition < 0 else "measurement",
                        }
                    )
    for n in sizes:
        result.append(
            {
                "job_id": f"p5-continuous-n{n}",
                "problem_id": "P5",
                "phase": "E-A",
                "block_id": f"p5-continuous-n{n}",
                "n": n,
                "family": "continuous",
                "arm": "jacobi",
                "repetition": 0,
                "maxiter": 2000,
                "measurement_role": "discretization_check",
            }
        )
    return result


def run_job(job, output_dir):
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    started = time.perf_counter()
    rhs, reference = manufactured(job["n"], job["family"])
    np.savez_compressed(output / "input.npz", rhs=rhs)
    np.save(output / "reference.npy", reference)
    solution, details = solve(rhs, job["n"], job["arm"], output, job.get("maxiter", 2000))
    residual = float(
        np.linalg.norm(external_stencil(solution, job["n"]) - rhs) / np.linalg.norm(rhs)
    )
    error = float(np.linalg.norm(solution - reference) / np.linalg.norm(reference))
    np.save(output / "solution.npy", solution)
    history = details.pop("history")
    write_json(output / "iterations.json", history)
    write_json(output / "structure.json", details.pop("structure"))
    continuous = job["family"] == "continuous"
    accepted = residual <= 1e-10 and details["solver_info"] == 0 and (continuous or error <= 1e-8)
    row = {
        **job,
        **details,
        "variant_id": job["arm"],
        "control_id": "flat_coarse" if job["arm"] == "h_coarse" else "flat_diag",
        "independent_unit_id": f"{job['family']}-n{job['n']}",
        "quality_primary": residual,
        "quality_secondary": error,
        "primary_metric": "relative_residual",
        "error_relative": error,
        "wall_time_s": time.perf_counter() - started,
        "attempts_total": 1,
        "failures_total": int(not accepted),
        "shots_total": None,
        "validity_status": "pass" if accepted else "fail",
        "numeric_accepted": accepted,
        "dof": job["n"] ** 3,
        "discretization_error_is_solver_error": not continuous,
        "source_kind": "classical_numerical_simulation",
        "gate_count": None,
        "depth": None,
        "ancillas": None,
        "cache_hit_rate": None,
        "limitations": [
            "serial logical messages, not network traffic",
            "diagonal/coarse numerical capacity shared with flat controls",
            "temporal repetitions are not independent PDE families",
        ],
    }
    write_json(output / "numerical_result.json", row)
    return row
