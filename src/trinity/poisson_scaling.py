"""Sparse serial regional experiment; a new numerical revision, not v0.3 timings.

PCG uses an overlapping regional diagonal preconditioner. Optional Galerkin
capacity adds an SPD coarse correction; activation restarts PCG. The executor
receives only A,b,n, never the manufactured solution. No dense fine-grid matrix.
"""

import hashlib
from collections import Counter, deque
from contextlib import contextmanager
from dataclasses import dataclass
from time import perf_counter, process_time

import numpy as np
from scipy.sparse import csr_matrix, kron
from scipy.sparse.linalg import splu

from .poisson_resources import process_memory
from .poisson_spec import canonical, numerical_registry

MODELS = ("HG-fixed", "T-fixed", "HG-full", "T-full", "T-selective", "T-final")
PHASES = ("setup", "numeric", "coordination", "certification", "trace", "final")


class Clock:
    def __init__(self):
        self.wall = dict.fromkeys(PHASES, 0.0)
        self.cpu = dict.fromkeys(PHASES, 0.0)
        self.active = False

    @contextmanager
    def phase(self, name):
        if self.active:
            raise RuntimeError("overlapping phase clocks")
        self.active = True
        wall, cpu = perf_counter(), process_time()
        try:
            yield
        finally:
            self.wall[name] += perf_counter() - wall
            self.cpu[name] += process_time() - cpu
            self.active = False


def conductivity(n, contrast):
    coordinates = np.indices((n, n, n), dtype=np.float64) / (n + 1) + 1 / (n + 1) - 0.5
    return (
        np.where(np.sum(coordinates**2, axis=0) < 0.2**2, 1e4 if contrast == "high" else 1e-4, 1.0)
        if contrast
        else np.ones((n, n, n))
    )


def stencil(value, n, contrast=False):
    grid = np.asarray(value).reshape(n, n, n)
    padded = np.pad(grid, 1)
    coefficient = conductivity(n, contrast)
    coefficients = np.pad(coefficient, 1, mode="edge")
    result = np.zeros_like(grid)
    for axis in range(3):
        for offset in (0, 2):
            window = [slice(1, n + 1)] * 3
            window[axis] = slice(offset, offset + n)
            adjacent = coefficients[tuple(window)]
            weight = 2 * coefficient * adjacent / (coefficient + adjacent)
            result += weight * (grid - padded[tuple(window)])
    return result.ravel() * (n + 1) ** 2


def regions(n):
    # Leaves have radius .627; ownership is computational, distinct from H's ball.
    d = n + 1
    points = np.indices((n, n, n), dtype=np.int64).reshape(3, -1).T + 1 - d // 2
    centres = ((-d // 4, 0, 0), (d // 4, 0, 0), (0, d // 4, 0))
    patches = [
        np.flatnonzero(np.sum((points - c) ** 2, axis=1) * 1000000 <= 393129 * d * d)
        for c in centres
    ]
    count = np.zeros(n**3, dtype=np.int64)
    for indices in patches:
        count[indices] += 1
    background = np.flatnonzero(count == 0)
    count[background] = 1
    return patches, background, count


def prolongation(n, coarse=7):
    if n < coarse or (n + 1) % (coarse + 1):
        raise ValueError("nested grids required")
    stride = (n + 1) // (coarse + 1)
    rows, cols, data = [], [], []
    for i in range(1, n + 1):
        lo, fraction = divmod(i, stride)
        for j, weight in ((lo, 1 - fraction / stride), (lo + 1, fraction / stride)):
            if 1 <= j <= coarse and weight:
                rows.append(i - 1)
                cols.append(j - 1)
                data.append(weight)
    line = csr_matrix((data, (rows, cols)), shape=(n, coarse))
    return kron(kron(line, line, format="csr"), line, format="csr")


def stagnated(history):
    return len(history) >= 4 and all(
        b[1] > 1e-8 and b[1] / a[1] >= 0.9
        for a, b in zip(history[-4:-1], history[-3:], strict=True)
    )


class Bus:
    """Bounded immutable messages, explicit permissions and per-round hash ledger.

    Full payloads are transient. The ledger can be reconstructed from A,b and
    deterministic operator rules; replay compares every round's hash.
    """

    def __init__(self, clock, recursive, full_audit):
        self.clock, self.recursive, self.full_audit = clock, recursive, full_audit
        self.queue, self.actors, self.permissions = deque(), {}, set()
        self.counts = Counter()
        self.revision = self.sequence = 0
        self.chain = bytes(32)
        self.certified_packets = {}

    def allow(self, sender, receiver, kind):
        self.permissions.add((sender, receiver, kind))

    def send(self, sender, receiver, kind, region, value):
        with self.clock.phase("coordination"):
            if (sender, receiver, kind) not in self.permissions or len(self.queue) >= 32:
                raise ValueError("permission or queue budget")
            fresh = not isinstance(value, Packet)
            packet = Packet(np.asarray(value, dtype="<f8").tobytes()) if fresh else value
            header = canonical([self.revision, self.sequence, sender, receiver, kind, region])
            self.sequence += 1
            level = "root" if "E" in (sender, receiver) else "regional"
            self.counts[f"{level}_messages"] += 1
            self.counts[f"{level}_bytes"] += len(header) + len(packet.data)
            self.counts["peak_pending"] = max(self.counts["peak_pending"], len(self.queue))
        if self.full_audit:
            with self.clock.phase("certification"):
                if id(packet) not in self.certified_packets:
                    if not np.isfinite(packet.array()).all():
                        raise ValueError("nonfinite message")
                    computed = hashlib.sha256(packet.data).digest()
                    if packet.digest and packet.digest != computed:
                        raise ValueError("payload digest mismatch")
                    packet = Packet(packet.data, computed)
                    self.certified_packets[id(packet)] = packet
                if len(packet.digest) != 32:
                    raise ValueError("uncertified immutable payload")
                self.chain = hashlib.sha256(self.chain + header + packet.digest).digest()
        with self.clock.phase("coordination"):
            self.queue.append((receiver, kind, region, packet))
            self.counts["peak_pending"] = max(self.counts["peak_pending"], len(self.queue))

    def drain(self):
        while self.queue:
            with self.clock.phase("coordination"):
                receiver, kind, region, packet = self.queue.popleft()
                callback = self.actors[receiver]
            callback(kind, region, packet)


@dataclass(frozen=True, slots=True)
class Packet:
    data: bytes
    digest: bytes = b""

    def __post_init__(self):
        if (
            not isinstance(self.data, bytes)
            or len(self.data) % 8
            or not isinstance(self.digest, bytes)
        ):
            raise ValueError("immutable float64 payload required")

    def array(self):
        return np.frombuffer(self.data, dtype="<f8")


class RegionalPCG:
    def __init__(self, matrix, rhs, n, model, contrast=False):
        if model not in MODELS or n not in (7, 15, 31, 63):
            raise ValueError("unknown model or grid")
        if matrix.shape != (n**3, n**3) or rhs.shape != (n**3,):
            raise ValueError("input shape")
        self.matrix, self.rhs, self.n, self.model = matrix, rhs, n, model
        self.contrast = contrast
        self.clock = Clock()
        self.work = Counter()
        self.full_audit = model != "T-final"
        self.recursive = model.startswith("T-")
        self.bus = Bus(self.clock, self.recursive, self.full_audit)
        self.active = False
        self.history, self.activations, self.ledger = [], [], []
        self.started = perf_counter()
        with self.clock.phase("setup"):
            self.patches, self.background, self.count = regions(n)
            self.diagonal = matrix.diagonal()
            self.registry = numerical_registry() if self.recursive else None
        self.configure()
        if self.recursive:
            with self.clock.phase("setup"):
                if set(self.bus.actors) != {module.id for module in self.registry.state.modules}:
                    raise ValueError("actor/geometry identities differ")
        if model.endswith("full"):
            self.activate(0)

    def configure(self):
        bus = self.bus
        bus.actors["H"] = self.aggregate
        bus.actors["E"] = self.collect
        for i in range(3):
            bus.actors[f"L{i + 1}"] = self.leaf
            bus.allow("H", "E", "RESULT")
            if self.recursive:
                bus.actors[f"P{i + 1}"] = lambda kind, region, value: self.parent(
                    kind, region, value
                )
                bus.allow("E", f"P{i + 1}", "REQUEST")
                bus.allow(f"P{i + 1}", f"L{i + 1}", "WORK")
                bus.allow(f"L{i + 1}", f"P{i + 1}", "DONE")
                bus.allow(f"P{i + 1}", "H", "CONTRIBUTION")
            else:
                bus.allow("E", f"L{i + 1}", "WORK")
                bus.allow(f"L{i + 1}", "H", "CONTRIBUTION")

    def parent(self, kind, region, value):
        if kind == "REQUEST":
            self.bus.send(f"P{region + 1}", f"L{region + 1}", "WORK", region, value)
        elif kind == "DONE":
            self.bus.send(f"P{region + 1}", "H", "CONTRIBUTION", region, value)
        else:
            raise ValueError("parent message kind")

    def leaf(self, kind, region, value):
        value = value.array()
        if kind != "WORK" or len(value) != len(self.patches[region]):
            raise ValueError("leaf contract")
        with self.clock.phase("numeric"):
            correction = (
                value / self.diagonal[self.patches[region]] / self.count[self.patches[region]]
            )
            self.work["regional_point_updates"] += len(value)
        if self.full_audit:
            with self.clock.phase("certification"):
                recovered = (
                    correction
                    * self.diagonal[self.patches[region]]
                    * self.count[self.patches[region]]
                )
                if not np.allclose(recovered, value, rtol=1e-13, atol=1e-300):
                    raise ValueError("regional certificate")
                self.work["regional_certificates"] += 1
        if self.recursive:
            self.bus.send(f"L{region + 1}", f"P{region + 1}", "DONE", region, correction)
        else:
            self.bus.send(f"L{region + 1}", "H", "CONTRIBUTION", region, correction)

    def aggregate(self, kind, region, value):
        if kind != "CONTRIBUTION":
            raise ValueError("regional kind")
        self.bus.send("H", "E", "RESULT", region, value)

    def collect(self, kind, region, value):
        if kind != "RESULT" or region in self.received:
            raise ValueError("duplicate or invalid result")
        with self.clock.phase("coordination"):
            self.received[region] = value.array()

    def activate(self, iteration):
        if self.active:
            raise ValueError("capacity already active")
        with self.clock.phase("numeric"):
            self.prolong = prolongation(self.n)
            self.restrict = self.prolong.T.tocsr()
            self.coarse_matrix = (self.restrict @ self.matrix @ self.prolong).tocsc()
            self.factor = splu(self.coarse_matrix, permc_spec="NATURAL")
            self.work["coarse_factorizations"] += 1
            self.work["coarse_factor_nonzeros"] = self.factor.L.nnz + self.factor.U.nnz
        with self.clock.phase("coordination"):
            self.activations.append({"iteration": iteration, "coarse_unknowns": 343})
            self.active = True

    def precondition(self, residual):
        with self.clock.phase("coordination"):
            self.received = {}
        for i, indices in enumerate(self.patches):
            target, kind = (f"P{i + 1}", "REQUEST") if self.recursive else (f"L{i + 1}", "WORK")
            self.bus.send("E", target, kind, i, residual[indices])
        self.bus.drain()
        self.bus.certified_packets.clear()
        with self.clock.phase("numeric"):
            result = np.zeros_like(residual)
            for i, indices in enumerate(self.patches):
                result[indices] += self.received[i]
            result[self.background] = residual[self.background] / self.diagonal[self.background]
            self.work["regional_point_updates"] += len(self.background)
            if self.active:
                coarse_rhs = self.restrict @ residual
                coarse_value = self.factor.solve(coarse_rhs)
                result += self.prolong @ coarse_value
                self.work["coarse_solves"] += 1
                self.work["coarse_triangular_nonzero_visits"] += self.work["coarse_factor_nonzeros"]
                self.work["transfer_nonzero_visits"] += self.prolong.nnz + self.restrict.nnz
        if self.active and self.full_audit:
            with self.clock.phase("certification"):
                defect = self.coarse_matrix @ coarse_value - coarse_rhs
                if np.linalg.norm(defect) > 1e-11 * max(np.linalg.norm(coarse_rhs), 1e-300):
                    raise ValueError("coarse certificate")
                self.work["coarse_certificates"] += 1
        return result

    def multiply(self, value):
        with self.clock.phase("numeric"):
            self.work["operator_applications"] += 1
            self.work["operator_nonzero_visits"] += self.matrix.nnz
            return self.matrix @ value

    def solve(self):
        value = np.zeros_like(self.rhs)
        residual = self.rhs.copy()
        norm = np.linalg.norm(self.rhs)
        direction = None
        previous = None
        checkpoints = [(0, 1.0)]
        self.history.append({"iteration": 0, "residual": 1.0})
        for iteration in range(1, 2001):
            if perf_counter() - self.started > 300:
                raise TimeoutError("300 second budget")
            self.bus.revision = iteration
            corrected = self.precondition(residual)
            with self.clock.phase("numeric"):
                inner = float(residual @ corrected)
                direction = (
                    corrected.copy()
                    if direction is None
                    else corrected + (inner / previous) * direction
                )
            applied = self.multiply(direction)
            with self.clock.phase("numeric"):
                alpha = inner / float(direction @ applied)
                value += alpha * direction
                residual -= alpha * applied
                rho = float(np.linalg.norm(residual) / norm)
                previous = inner
                self.work["global_reductions"] += 3
                self.work["krylov_point_visits"] += 9 * len(value)
            restart = False
            if iteration % 10 == 0 or rho <= 5e-11:
                actual = self.rhs - self.multiply(value)
                with self.clock.phase("numeric"):
                    true_rho = float(np.linalg.norm(actual) / norm)
                    self.work["global_reductions"] += 1
                    checkpoints.append((iteration, true_rho))
                if self.model == "T-selective" and not self.active and stagnated(checkpoints):
                    self.activate(iteration)
                    residual, direction, previous = actual, None, None
                    restart = True
                if rho <= 5e-11 and true_rho > 5e-11:
                    residual, direction, previous = actual, None, None
                    restart = True
                rho = true_rho
            with self.clock.phase("trace"):
                self.history.append({"iteration": iteration, "residual": rho, "restart": restart})
                state = hashlib.sha256(value.tobytes() + residual.tobytes()).hexdigest()
                self.ledger.append([iteration, self.bus.chain.hex(), state, self.active])
            if iteration % 10 == 0:
                memory = process_memory()
                if memory and memory["peak_rss_bytes"] > 512 * 1024**2:
                    raise MemoryError("512 MiB process budget")
            if rho <= 5e-11:
                break
        else:
            raise RuntimeError("2000 iteration budget")
        with self.clock.phase("final"):
            independent_residual = float(
                np.linalg.norm(stencil(value, self.n, self.contrast) - self.rhs) / norm
            )
            if not np.isfinite(value).all() or independent_residual > 1e-10 or self.bus.queue:
                raise ValueError("final external stencil validation")
        seconds = perf_counter() - self.started
        accounted = sum(self.clock.wall.values())
        self.work["weighted_visits"] = sum(
            self.work[key]
            for key in (
                "regional_point_updates",
                "transfer_nonzero_visits",
                "operator_nonzero_visits",
                "krylov_point_visits",
            )
        )
        return value, {
            "model": self.model,
            "n": self.n,
            "seconds": seconds,
            "phases_seconds": {**self.clock.wall, "other": seconds - accounted},
            "phases_cpu_seconds": self.clock.cpu,
            "iterations": iteration,
            "history": self.history,
            "native_stagnation": stagnated(checkpoints),
            "eligible_iterations": [
                checkpoints[k][0]
                for k in range(3, len(checkpoints))
                if stagnated(checkpoints[: k + 1])
            ],
            "activations": self.activations,
            "work": dict(self.work),
            "communication": dict(self.bus.counts),
            "ledger": self.ledger,
            "independent_residual": independent_residual,
            "peak_rss_bytes": process_memory()["peak_rss_bytes"],
            "passed": True,
        }
