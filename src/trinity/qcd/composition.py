"""Versioned reversible catalogues and budgeted uniform-cost composition search."""

from __future__ import annotations

import hashlib
import itertools
import json
import time
from collections import OrderedDict, deque
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class OperationReference:
    reference_id: str
    name: str
    owner: str
    signature: str
    version: int
    active: bool
    operator: np.ndarray

    def __post_init__(self):
        from .contracts import immutable_array

        if not self.reference_id or not self.owner or self.version < 0:
            raise ValueError("Invalid reference identity or version")
        if self.signature == "gates":
            operator = immutable_array(self.operator, complex)
            if (
                operator.shape != (4, 4)
                or np.linalg.norm(operator.conj().T @ operator - np.eye(4), 2) > 1e-10
            ):
                raise ValueError("Expected a unitary two-qubit gate")
        elif self.signature == "functions":
            raw = np.asarray(self.operator)
            if raw.shape != (289,) or not np.array_equal(np.sort(raw), np.arange(289)):
                raise ValueError("Expected a permutation of Z17 squared")
            operator = immutable_array(raw, np.int16)
        else:
            raise ValueError("Unknown signature")
        object.__setattr__(self, "operator", operator)


@dataclass(frozen=True)
class SearchResult:
    status: str
    references: tuple[str, ...]
    cost: int | None
    nodes_expanded: int
    admissibility_checks: int
    elapsed_s: float
    oracle_cost: int | None = None


def gate_library() -> dict[str, np.ndarray]:
    identity = np.eye(2, dtype=complex)
    x = np.array([[0, 1], [1, 0]], complex)
    h = np.array([[1, 1], [1, -1]], complex) / np.sqrt(2)
    s = np.diag([1, 1j])
    library = {
        "X0": np.kron(x, identity),
        "X1": np.kron(identity, x),
        "H0": np.kron(h, identity),
        "H1": np.kron(identity, h),
        "S0": np.kron(s, identity),
        "S1": np.kron(identity, s),
    }
    for control in (0, 1):
        matrix = np.zeros((4, 4), complex)
        for index in range(4):
            a, b = divmod(index, 2)
            out = (2 * a + (b ^ a)) if control == 0 else (2 * (a ^ b) + b)
            matrix[out, index] = 1
        library[f"CX{control}{1 - control}"] = matrix
    return library


def function_library() -> dict[str, np.ndarray]:
    a, b = np.divmod(np.arange(289), 17)
    pairs = {
        "inc_a": ((a + 1) % 17, b),
        "dec_a": ((a - 1) % 17, b),
        "inc_b": (a, (b + 1) % 17),
        "dec_b": (a, (b - 1) % 17),
        "swap": (b, a),
        "neg_a": ((-a) % 17, b),
        "add_b_to_a": ((a + b) % 17, b),
        "add_a_to_b": (a, (a + b) % 17),
    }
    return {name: (17 * left + right).astype(np.int16) for name, (left, right) in pairs.items()}


def make_catalog(
    library: str, size: int = 8, version: int = 0, retired: tuple[str, ...] = ()
) -> tuple[OperationReference, ...]:
    if library not in {"gates", "functions"} or size not in {8, 16, 32}:
        raise ValueError("Supported catalogues have 8, 16, or 32 provider references")
    operators = gate_library() if library == "gates" else function_library()
    result = []
    for provider in range(size // 8):
        for name, operator in operators.items():
            reference_id = f"provider{provider}:{name}"
            operator.setflags(write=False)
            result.append(
                OperationReference(
                    reference_id,
                    name,
                    f"service:{reference_id}",
                    library,
                    version,
                    reference_id not in retired,
                    operator,
                )
            )
    return tuple(result)


def identity(library: str) -> np.ndarray:
    return np.eye(4, dtype=complex) if library == "gates" else np.arange(289, dtype=np.int16)


def apply(operator: np.ndarray, accumulated: np.ndarray, library: str) -> np.ndarray:
    return operator @ accumulated if library == "gates" else operator[accumulated]


def state_key(value: np.ndarray, library: str) -> bytes:
    if library == "functions":
        return np.asarray(value, dtype=np.int16).tobytes()
    # Numerical equivalence only; deliberately never quotient by a global phase.
    parts = np.stack([value.real, value.imag], axis=-1)
    parts = np.round(parts, 11)
    parts[parts == 0] = 0  # canonicalize signed zero only
    return parts.tobytes()


def equal(left: np.ndarray, right: np.ndarray, library: str) -> bool:
    return (
        bool(np.allclose(left, right, atol=1e-10, rtol=0))
        if library == "gates"
        else bool(np.array_equal(left, right))
    )


def evaluate_program(
    program: tuple[str, ...], catalog: tuple[OperationReference, ...], library: str
) -> np.ndarray:
    lookup = {ref.reference_id: ref for ref in catalog}
    versions = {ref.version for ref in catalog}
    if len(versions) > 1:
        raise ValueError("Catalogue snapshot mixes versions")
    result = identity(library)
    for reference_id in program:
        ref = lookup.get(reference_id)
        if ref is None or not ref.active or ref.signature != library:
            raise ValueError("Program contains a missing, revoked, or incompatible reference")
        result = apply(ref.operator, result, library)
    return result


def uniform_cost_search(
    target: np.ndarray,
    catalog: tuple[OperationReference, ...],
    library: str,
    *,
    max_depth: int = 4,
    node_budget: int = 10_000,
    deadline: float | None = None,
) -> SearchResult:
    """Unit-cost BFS with the same reference order and budget for every organization."""
    started = time.perf_counter()
    if max_depth < 0 or node_budget <= 0:
        raise ValueError("Invalid search budget")
    if any(ref.signature != library for ref in catalog):
        raise ValueError("Incompatible operation signature")
    if len({ref.version for ref in catalog}) > 1:
        raise ValueError("Catalogue snapshot mixes versions")
    if len({ref.reference_id for ref in catalog}) != len(catalog):
        raise ValueError("Duplicate reference identity")
    active = tuple(sorted((ref for ref in catalog if ref.active), key=lambda r: r.reference_id))
    initial = identity(library)
    queue = deque([(initial, ())])
    seen = {state_key(initial, library)}
    expanded = checks = 0
    while queue:
        if deadline is not None and time.perf_counter() >= deadline:
            return SearchResult(
                "timeout", (), None, expanded, checks, time.perf_counter() - started
            )
        if expanded >= node_budget:
            return SearchResult("budget", (), None, expanded, checks, time.perf_counter() - started)
        value, program = queue.popleft()
        expanded += 1
        if equal(value, target, library):
            return SearchResult(
                "solved", program, len(program), expanded, checks, time.perf_counter() - started
            )
        if len(program) == max_depth:
            continue
        for ref in active:
            checks += 1
            next_value = apply(ref.operator, value, library)
            key = state_key(next_value, library)
            if key not in seen:
                seen.add(key)
                queue.append((next_value, program + (ref.reference_id,)))
    return SearchResult("unsolved", (), None, expanded, checks, time.perf_counter() - started)


class ProgramCache:
    def __init__(self, capacity: int = 64) -> None:
        if capacity <= 0:
            raise ValueError("Invalid cache capacity")
        self.capacity = capacity
        self.version: int | None = None
        self.entries: OrderedDict[bytes, tuple[str, ...]] = OrderedDict()
        self.invalidations = self.hits = self.misses = 0

    def change_version(self, version: int) -> None:
        if self.version != version:
            self.invalidations += len(self.entries)
            self.entries.clear()
            self.version = version

    def get(self, key: bytes) -> tuple[str, ...] | None:
        value = self.entries.get(key)
        if value is None:
            self.misses += 1
        else:
            self.hits += 1
            self.entries.move_to_end(key)
        return value

    def put(self, key: bytes, value: tuple[str, ...]) -> None:
        if key not in self.entries and len(self.entries) == self.capacity:
            self.entries.popitem(last=False)
        self.entries[key] = value


@dataclass(frozen=True)
class CompositeService:
    """Explicit recursive composition with an equivalent flat reference sequence."""

    children: tuple[CompositeService | str, ...]

    def flatten(self) -> tuple[str, ...]:
        return tuple(
            reference
            for child in self.children
            for reference in (child.flatten() if isinstance(child, CompositeService) else (child,))
        )

    def execute(self, catalog: tuple[OperationReference, ...], library: str) -> np.ndarray:
        result = identity(library)
        for child in self.children:
            operator = (
                child.execute(catalog, library)
                if isinstance(child, CompositeService)
                else evaluate_program((child,), catalog, library)
            )
            result = apply(operator, result, library)
        return result


def compose_tiers(program: tuple[str, ...], tiers: int) -> CompositeService:
    if tiers not in (1, 2, 3):
        raise ValueError("Experiment supports one to three Tiers")
    if tiers == 1 or not program:
        return CompositeService(program)
    split = (len(program) + 1) // 2
    return CompositeService(
        tuple(compose_tiers(part, tiers - 1) for part in (program[:split], program[split:]) if part)
    )


def independent_operator(name: str, library: str) -> np.ndarray:
    """Independent basis/scalar definitions for the exhaustive reference evaluator."""
    if library == "functions":
        values = []
        for index in range(289):
            a, b = divmod(index, 17)
            if name == "inc_a":
                a += 1
            elif name == "dec_a":
                a -= 1
            elif name == "inc_b":
                b += 1
            elif name == "dec_b":
                b -= 1
            elif name == "swap":
                a, b = b, a
            elif name == "neg_a":
                a = -a
            elif name == "add_b_to_a":
                a += b
            elif name == "add_a_to_b":
                b += a
            else:
                raise ValueError(name)
            values.append(17 * (a % 17) + b % 17)
        return np.array(values, dtype=np.int16)
    result = np.zeros((4, 4), complex)
    for basis in range(4):
        bits = [(basis >> 1) & 1, basis & 1]
        if name.startswith("CX"):
            bits[int(name[3])] ^= bits[int(name[2])]
            result[2 * bits[0] + bits[1], basis] = 1
        else:
            qubit = int(name[1])
            bit = bits[qubit]
            if name[0] == "H":
                for out in (0, 1):
                    transformed = bits.copy()
                    transformed[qubit] = out
                    result[2 * transformed[0] + transformed[1], basis] = (-1.0) ** (
                        bit * out
                    ) / np.sqrt(2)
            elif name[0] == "S":
                result[basis, basis] = 1j**bit
            elif name[0] == "X":
                bits[qubit] ^= 1
                result[2 * bits[0] + bits[1], basis] = 1
            else:
                raise ValueError(name)
    return result


def exhaustive_oracle(
    catalog: tuple[OperationReference, ...], library: str, max_depth: int = 4
) -> dict[bytes, int]:
    """Enumerate every semantic operation sequence, without the searcher's pruning."""
    if max_depth > 4 or max_depth < 0:
        raise ValueError("Independent exhaustive oracle is limited to depth four")
    operators = [
        independent_operator(name, library)
        for name in sorted({ref.name for ref in catalog if ref.active})
    ]
    costs = {state_key(identity(library), library): 0}
    for depth in range(1, max_depth + 1):
        for sequence in itertools.product(range(len(operators)), repeat=depth):
            result = identity(library)
            for index in sequence:
                # Independent arithmetic path; no calls to apply/evaluate_program.
                result = (
                    np.einsum("ij,jk->ik", operators[index], result)
                    if library == "gates"
                    else np.take(operators[index], result)
                )
            costs.setdefault(state_key(result, library), depth)
    return costs


def composition_geometry(catalog, *, tiers=2, grouping="favorable", seed=0, permuted=False):
    """Certified providers, host worlds, and a common H; grouping never grants capability."""
    from .geometry import Module, Sphere, World, WorldRegistry

    if tiers not in (1, 2, 3) or grouping not in {"favorable", "unfavorable"}:
        raise ValueError("Unsupported hierarchy/grouping")
    centers = np.array([[-0.5, 0, 0], [0.5, 0, 0], [0, -0.5, 0], [0, 0.5, 0]])
    if permuted:
        centers = centers[[2, 0, 3, 1]]
    spheres = [Sphere("requester", [0, 0, 0], 4)]
    modules = [Module("requester", None, 0)]
    worlds = [World("base", "requester")]
    for group, center in enumerate(centers):
        name = f"group{group}"
        spheres.append(Sphere(name, center, 1))
        modules.append(Module(name, "base", 1))
        if tiers >= 2:
            worlds.append(World(f"inside-{name}", name))
        if tiers == 3:
            spheres.append(Sphere(f"middle{group}", center, 0.5))
            modules.append(Module(f"middle{group}", f"inside-{name}", 2))
            worlds.append(World(f"deep-{name}", f"middle{group}"))
    spheres.append(Sphere("H", [0, 0, 0], 0.2))
    modules.append(
        Module("H", "base", 1, generation=1, parents=tuple(f"group{index}" for index in range(4)))
    )
    first = {"X0", "H0", "S0", "inc_a", "dec_a", "neg_a"}
    second = {"X1", "H1", "S1", "inc_b", "dec_b"}
    rng = np.random.default_rng(seed)
    for ref in catalog:
        group = 0 if ref.name in first else 1 if ref.name in second else 2
        if grouping == "unfavorable":
            group = int(rng.integers(4))
        world = (
            "base"
            if tiers == 1
            else (f"inside-group{group}" if tiers == 2 else f"deep-group{group}")
        )
        spheres.append(Sphere(ref.owner, centers[group], 0.05))
        modules.append(Module(ref.owner, world, tiers, active=ref.active))
    return WorldRegistry(
        tuple(spheres), tuple(modules), tuple(worlds), version=catalog[0].version if catalog else 0
    )


def execute_mediated(program, catalog, library, registry, *, regional=False, request=0):
    """Execute actual serialized classical service requests and known operator responses.

    No unknown quantum state is sent to H. The payload is a published matrix or
    finite truth table; this is classical circuit/program compilation, not QPU I/O.
    Each delivery checks every host boundary before the receiving endpoint acts.
    """
    from .coordination import canonical_bytes

    lookup = {ref.reference_id: ref for ref in catalog}
    result = identity(library)
    messages = []

    def deliver(source, target, payload, sequence):
        intermediates = ("H",) if regional and "H" not in (source, target) else ()
        endpoints = (source, *intermediates, target)
        decoded = payload
        for leg, (start, end) in enumerate(zip(endpoints[:-1], endpoints[1:], strict=True)):
            route = registry.required_route(start, end)
            envelope = {
                "request": request,
                "sequence": sequence,
                "leg": leg,
                "source": start,
                "target": end,
                "route": route,
                "catalog_version": registry.version,
                "payload": decoded,
            }
            wire = canonical_bytes(envelope)
            received = json.loads(wire)
            registry.validate_route(start, end, tuple(received["route"]))
            if received["catalog_version"] != registry.version:
                raise ValueError("Stale delivery")
            decoded = received["payload"]
            messages.append(
                {
                    **envelope,
                    "bytes_logical": len(wire) * (len(route) + 1),
                    "sha256": hashlib.sha256(wire).hexdigest(),
                }
            )
        return decoded

    for step, reference_id in enumerate(program):
        ref = lookup.get(reference_id)
        if ref is None or not ref.active or ref.signature != library:
            raise ValueError("Missing, retired, or incompatible service")
        if ref.version != registry.version or not registry.module(ref.owner).active:
            raise ValueError("Stale catalogue or retired provider")
        call = deliver(
            "requester", ref.owner, {"reference_id": reference_id, "signature": library}, 2 * step
        )
        if call["reference_id"] != reference_id or call["signature"] != library:
            raise ValueError("Corrupt service request")
        description = (
            np.stack([ref.operator.real, ref.operator.imag], axis=-1).tolist()
            if library == "gates"
            else ref.operator.tolist()
        )
        response = deliver(
            ref.owner,
            "requester",
            {
                "reference_id": reference_id,
                "signature": library,
                "operator": description,
            },
            2 * step + 1,
        )
        encoded_operator = np.asarray(response["operator"])
        operator = (
            encoded_operator[..., 0] + 1j * encoded_operator[..., 1]
            if library == "gates"
            else encoded_operator.astype(np.int16)
        )
        result = apply(operator, result, library)
    return result, messages
