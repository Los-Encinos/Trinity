"""External manufactured reference and numerical certificates, independent of kernels."""

from dataclasses import asdict, dataclass

import numpy as np
from scipy.sparse import diags, eye, kron
from scipy.sparse.linalg import spsolve

from .poisson_spec import (
    NumericArray,
    PoissonTask,
    canonical,
    digest,
    patch_indices,
    stencil_matrix,
)


def verify_geometry_contract():
    from fractions import Fraction
    from itertools import product

    from .poisson_spec import centres, numerical_registry
    from .structure import verify_structure

    coordinates = list(product([Fraction(i, 8) - Fraction(1, 2) for i in range(1, 8)], repeat=3))
    lookup = {p: q for q, p in enumerate(coordinates)}
    permutation = [lookup[(-y, x, z)] for x, y, z in coordinates]
    original = dict(patch_indices())
    rotated = dict(patch_indices(True))
    for key, indices in original.items():
        if set(rotated[key]) != {permutation[q] for q in indices}:
            raise ValueError("rotated patches are not an exact mesh permutation")
    matrix = stencil_matrix()
    if (matrix != matrix[permutation][:, permutation]).nnz:
        raise ValueError("rotation changed the discrete operator")
    summaries = []
    for rotate in (False, True):
        patches = dict(patch_indices(rotate))
        sets = [set(patches[f"S{i}"]) for i in range(1, 4)]
        pairs = [len(sets[i] & sets[j]) for i, j in ((0, 1), (0, 2), (1, 2))]
        if pairs != [199, 224, 224] or len(set.intersection(*sets)) != 177:
            raise ValueError("overlap controls differ")
        for i, center in enumerate(centres(rotate), 1):
            for q in patches[f"S{i}"]:
                if (
                    sum((a - b) ** 2 for a, b in zip(coordinates[q], center, strict=True))
                    > Fraction(627, 1000) ** 2
                ):
                    raise ValueError("assigned node outside interior worker")
            if not set(patches[f"T{i}"]) < set(patches[f"S{i}"]):
                raise ValueError("optional patch outside parent responsibility")
        structure = verify_structure(numerical_registry(rotate).state)
        if not structure.passed:
            raise ValueError("geometry invariant failure")
        summaries.append(
            {
                "rotated": rotate,
                "patch_sizes": {k: len(v) for k, v in patches.items()},
                "pair_overlaps": pairs,
                "triple_overlap": 177,
                "structural_checks": len(structure.checks),
            }
        )
    return {"passed": True, "configurations": summaries, "permutation": permutation}


def reference_problem():
    x, y, z = np.array(list(np.ndindex(7, 7, 7)), dtype=float).T / 8 - 0.375
    exact = (
        (1 - 4 * x * x)
        * (1 - 4 * y * y)
        * (1 - 4 * z * z)
        * (1 + x + 2 * y + 3 * z + 0.25 * np.sin(7 * x + 3 * y - z))
    )
    one = diags((-np.ones(6), 2 * np.ones(7), -np.ones(6)), (-1, 0, 1), format="csr") * 64
    identity = eye(7, format="csr")
    independent = (
        kron(kron(one, identity), identity)
        + kron(kron(identity, one), identity)
        + kron(kron(identity, identity), one)
    ).tocsr()
    matrix = stencil_matrix()
    if (matrix != independent).nnz or (matrix != matrix.T).nnz:
        raise ValueError("operator assembly disagreement")
    np.linalg.cholesky(independent.toarray())
    rhs = independent @ exact
    if np.linalg.norm(spsolve(independent, rhs) - exact) / np.linalg.norm(exact) > 1e-12:
        raise ValueError("direct oracle disagrees")
    return matrix, rhs, exact


def make_task(matrix, rhs, *, rotated=False, task_id="poisson", **kwargs):
    return PoissonTask(
        task_id,
        NumericArray.pack(matrix.data),
        tuple(map(int, matrix.indices)),
        tuple(map(int, matrix.indptr)),
        NumericArray.pack(rhs),
        patch_indices(rotated),
        **kwargs,
    )


def evaluate_solution(value, rhs, exact):
    value = np.asarray(value)
    if value.shape != (343,) or not np.isfinite(value).all():
        return {"passed": False, "reason": "invalid solution shape or values"}
    # Independent 3D stencil, neither CSR multiplication nor a solver-supplied residual.
    grid = value.reshape(7, 7, 7)
    padded = np.pad(grid, 1)
    applied = 384 * grid.copy()
    for axis in range(3):
        for offset in (0, 2):
            slices = [slice(1, 8)] * 3
            slices[axis] = slice(offset, offset + 7)
            applied -= 64 * padded[tuple(slices)]
    residual = float(np.linalg.norm(applied.ravel() - rhs) / np.linalg.norm(rhs))
    error = float(np.linalg.norm(value - exact) / np.linalg.norm(exact))
    return {
        "passed": residual <= 1e-10 and error <= 1e-8,
        "residual_relative": residual,
        "error_relative": error,
    }


@dataclass(frozen=True, slots=True)
class NumericCertificate:
    task_id: str
    problem_sha256: str
    revision: int
    patch_id: str
    operator: str
    input_sha256: str
    output_sha256: str
    local_residual: float

    @property
    def sha256(self):
        return digest(canonical(asdict(self)))


def verify_correction(certificate, task, patch_id, revision, rhs, correction):
    if (
        certificate.task_id != task.id
        or certificate.problem_sha256 != task.problem_sha256
        or certificate.revision != revision
        or certificate.patch_id != patch_id
        or certificate.operator != "patch-solve@1"
        or certificate.input_sha256 != rhs.sha256
        or certificate.output_sha256 != correction.sha256
    ):
        raise ValueError("certificate identity, revision or input/output mismatch")
    indices = dict(task.patches)[patch_id]
    if correction.shape != (len(indices),) or rhs.shape != (len(indices),):
        raise ValueError("certificate shape mismatch")
    # Independent local stencil assembled from global coordinates, not the worker factor.
    lookup = {q: j for j, q in enumerate(indices)}
    result = 384 * correction.array().copy()
    for j, q in enumerate(indices):
        i, rest = divmod(q, 49)
        y, z = divmod(rest, 7)
        for coordinate, stride in zip((i, y, z), (49, 7, 1), strict=True):
            for direction in (-1, 1):
                neighbour = q + direction * stride
                if 0 <= coordinate + direction < 7 and neighbour in lookup:
                    result[j] -= 64 * correction.array()[lookup[neighbour]]
    residual = float(np.linalg.norm(result - rhs.array()) / max(np.linalg.norm(rhs.array()), 1))
    if (
        not np.isfinite(certificate.local_residual)
        or residual > 1e-12
        or abs(residual - certificate.local_residual) > 1e-12
    ):
        raise ValueError("invalid local numerical certificate")
    return residual


def audit_evidence(task, row, value, evidence):
    """Rebuild wires, verify every certificate, and replay all rounds from the original b."""
    blobs = evidence["blobs"]
    for key, packet in blobs.items():
        if key != packet.sha256:
            raise ValueError("archived array hash mismatch")
    admitted = [e for e in evidence["events"] if e.get("decision") == "accepted"]
    allowed = set()
    for i in range(1, 4):
        if row["model"].startswith("T-"):
            allowed.update(
                {
                    ("E", f"P{i}", "W", "TASK_ASSIGN"),
                    (f"P{i}", "H", "W", "REGIONAL_CONTRIBUTION"),
                    ("H", f"P{i}", "W", "REGIONAL_RESULT"),
                    (f"P{i}", "E", "W", "WORLD_RESULT"),
                    (f"L{i}", f"P{i}", f"W{i}", "RESOURCE_REQUEST"),
                    (f"P{i}", f"L{i}", f"W{i}", "RESOURCE_DECISION"),
                }
            )
            for prefix in ("L", "Q"):
                allowed.add((f"P{i}", f"{prefix}{i}", f"W{i}", "TASK_ASSIGN"))
                allowed.add((f"{prefix}{i}", f"P{i}", f"W{i}", "LOCAL_RESULT"))
        else:
            allowed.update(
                {
                    ("E", f"L{i}", "graph", "TASK_ASSIGN"),
                    (f"L{i}", "H", "graph", "REGIONAL_CONTRIBUTION"),
                    ("H", "E", "graph", "WORLD_RESULT"),
                }
            )
    seen_messages = set()
    for event in admitted:
        header = event["header"]
        edge = tuple(header[k] for k in ("sender_id", "receiver_id", "world_id", "kind"))
        if edge not in allowed or header["message_id"] in seen_messages:
            raise ValueError("invalid archived route or duplicate message")
        seen_messages.add(header["message_id"])
        packet = blobs[header["payload"]["array_sha256"]]
        wire = canonical(header) + packet.data
        if (
            digest(wire) != event["wire_sha256"]
            or len(wire) != event["wire_bytes"]
            or header["task_id"] != task.id
        ):
            raise ValueError("message wire or task mismatch")
    if (
        len(admitted) != row["messages"]
        or sum(e["wire_bytes"] for e in admitted) != row["transmitted_bytes"]
    ):
        raise ValueError("message/byte accounting mismatch")
    if row["pending"] or row["live_actors"] or row["peak_pending"] > task.budget.max_pending:
        raise ValueError("unsettled or overbudget actors")
    if row["model"] == "C-CG":
        if admitted or evidence["certificates"] or evidence["rounds"]:
            raise ValueError("fictitious CG regional evidence")
        return {"certificates_verified": 0, "rounds_replayed": 0}
    certificates = {}
    for key, raw in evidence["certificates"].items():
        certificate = NumericCertificate(**raw)
        if certificate.sha256 != key:
            raise ValueError("certificate hash mismatch")
        identity = (certificate.revision, certificate.patch_id)
        if identity in certificates:
            raise ValueError("duplicate numerical operation")
        certificates[identity] = certificate
    iterate = np.zeros(343)
    matrix = task.matrix()
    patches = dict(task.patches)
    solves, used = 0, set()
    for k, record in enumerate(evidence["rounds"]):
        revision = k + task.revision
        if record["revision"] != revision:
            raise ValueError("nonsequential numerical revisions")
        residual = task.rhs.array() - matrix @ iterate
        delta = np.zeros(343)
        for patch, output_digest in sorted(record["patches"].items()):
            cert = certificates[(revision, patch)]
            used.add((revision, patch))
            indices = np.array(patches[patch], dtype=int)
            rhs = NumericArray.pack(residual[indices])
            correction = blobs[output_digest]
            verify_correction(cert, task, patch, revision, rhs, correction)
            delta[indices] += correction.array()
            solves += 1
        delta /= 6
        if NumericArray.pack(delta).sha256 != record["combined_sha256"]:
            raise ValueError("regional combination mismatch")
        iterate += delta
    if (
        used != set(certificates)
        or solves != row["work"]["local_solves"]
        or not np.allclose(iterate, value, atol=1e-12, rtol=1e-12)
    ):
        raise ValueError("numerical replay or work mismatch")
    if row["model"].startswith("T-"):
        from .geometry import Sphere
        from .poisson_spec import candidate_sphere, numerical_registry
        from .structure import Module, RegionalBirth, Structure, World, verify_structure

        raw = evidence["structure"]
        expected = numerical_registry(row["model"] == "T-rotada")
        for activation in row["activations"]:
            if activation["accepted"]:
                i = int(activation["patch"][1:])
                expected.add_module(candidate_sphere(i), f"W{i}")
        if canonical(asdict(expected.state)) != canonical(raw):
            raise ValueError("archived geometry differs from the experiment contract")
        state = Structure(
            raw["root_id"],
            tuple(
                Module(m["id"], Sphere(**m["sphere"]), m["world_id"], m["tier"], m["generation"])
                for m in raw["modules"]
            ),
            tuple(World(w["id"], w["envelope_id"], tuple(w["members"])) for w in raw["worlds"]),
            tuple(
                RegionalBirth(b["child_id"], tuple(b["parents"]), b["provenance"])
                for b in raw["births"]
            ),
            raw["length_unit"],
        )
        if not verify_structure(state).passed or max(m.tier for m in state.modules) != 2:
            raise ValueError("invalid archived numerical structure")
        if len(state.modules) != row["modules"] or row["modules"] > task.budget.max_modules:
            raise ValueError("structural/module accounting mismatch")
        if any(row["actor_work"].get(f"L{i}", 0) < 2 for i in range(1, 4)):
            raise ValueError("interior tiers did not perform numerical work")
    return {"certificates_verified": solves, "rounds_replayed": len(evidence["rounds"])}
