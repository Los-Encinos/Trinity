"""v0.5: allocation reductions with the exact v0.4 arithmetic and audit stream.

The original executor remains importable and unchanged. Cache lifetime is one
immutable problem contract; no cache can leak across tasks or operator revisions.
"""

import hashlib
from contextlib import contextmanager
from time import perf_counter

import numpy as np
from scipy.sparse import csr_matrix

from .poisson_resources import process_memory
from .poisson_scaling import Bus, Packet, RegionalPCG, stagnated, stencil
from .poisson_spec import canonical


class DetailedBus(Bus):
    def __init__(self, clock, recursive, full_audit, details):
        super().__init__(clock, recursive, full_audit)
        self.details = details

    @contextmanager
    def detail(self, name):
        start = perf_counter()
        try:
            yield
        finally:
            self.details[name] = self.details.get(name, 0.0) + perf_counter() - start

    def send(self, sender, receiver, kind, region, value):
        with self.clock.phase("coordination"):
            if (sender, receiver, kind) not in self.permissions or len(self.queue) >= 32:
                raise ValueError("permission or queue budget")
            with self.detail("serialization_copy"):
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
                    with self.detail("message_finiteness"):
                        if not np.isfinite(packet.array()).all():
                            raise ValueError("nonfinite message")
                    with self.detail("payload_hashing"):
                        computed = hashlib.sha256(packet.data).digest()
                    if packet.digest and packet.digest != computed:
                        raise ValueError("payload digest mismatch")
                    packet = Packet(packet.data, computed)
                    self.certified_packets[id(packet)] = packet
                if len(packet.digest) != 32:
                    raise ValueError("uncertified immutable payload")
                with self.detail("ledger_hashing"):
                    digest = hashlib.sha256(self.chain)
                    digest.update(header)
                    digest.update(packet.digest)
                    self.chain = digest.digest()
        with self.clock.phase("coordination"):
            self.queue.append((receiver, kind, region, packet))
            self.counts["peak_pending"] = max(self.counts["peak_pending"], len(self.queue))


class OptimizedRegionalPCG(RegionalPCG):
    """Instance-owned immutable caches; every sent payload still owns its bytes."""

    def __init__(self, matrix, rhs, n, model, contrast=False, *, copy_problem=False):
        self.details_seconds = {}
        start = perf_counter()
        matrix = matrix.tocsr(copy=copy_problem)
        if not copy_problem:
            matrix = csr_matrix(
                (matrix.data.view(), matrix.indices.view(), matrix.indptr.view()),
                shape=matrix.shape,
                copy=False,
            )
        rhs = (
            np.array(rhs, dtype=np.float64, copy=True)
            if copy_problem
            else np.asarray(rhs, dtype=np.float64).view()
        )
        for array in (matrix.data, matrix.indices, matrix.indptr, rhs):
            array.flags.writeable = False
        super().__init__(matrix, rhs, n, model, contrast)
        self.started = start
        with self.clock.phase("setup"):
            self.local_diagonal = [self.diagonal[p] for p in self.patches]
            self.local_count = [self.count[p].astype(np.uint8) for p in self.patches]
            # Serial callbacks snapshot their outgoing bytes before the next leaf.
            correction = np.empty(max(map(len, self.patches)))
            scratch, differences, thresholds = (np.empty(16384) for _ in range(3))
            accepted = np.empty(16384, dtype=bool)
            self.corrections = [correction[: len(p)] for p in self.patches]
            self.scratch = [scratch[: min(16384, len(p))] for p in self.patches]
            self.differences = [differences[: len(s)] for s in self.scratch]
            self.thresholds = [thresholds[: len(s)] for s in self.scratch]
            self.accepted = [accepted[: len(s)] for s in self.scratch]
            self.cache_key = self.matrix_key()
            self.rhs_key = hashlib.sha256(self.rhs).hexdigest()
            self._leaf_busy = False
            for array in (*self.local_diagonal, *self.local_count):
                array.flags.writeable = False
        self.bus = DetailedBus(self.clock, self.recursive, self.full_audit, self.details_seconds)
        self.configure()

    def matrix_key(self):
        fingerprint = hashlib.sha256(self.matrix.data)
        fingerprint.update(self.matrix.indices)
        fingerprint.update(self.matrix.indptr)
        fingerprint.update(canonical([self.n, "<f8", "regions-.627-v1", 0]))
        return fingerprint.hexdigest()

    def validate_problem(self):
        with self.clock.phase("certification"), self.bus.detail("contract_fingerprint"):
            if (
                self.matrix_key() != self.cache_key
                or hashlib.sha256(self.rhs).hexdigest() != self.rhs_key
            ):
                raise ValueError("problem changed: cached contract invalidated")

    def leaf(self, kind, region, value):
        if self._leaf_busy:
            raise RuntimeError("serial scratch ownership violated")
        self._leaf_busy = True
        try:
            return self._leaf(kind, region, value)
        finally:
            self._leaf_busy = False

    def _leaf(self, kind, region, value):
        value = value.array()
        if kind != "WORK" or len(value) != len(self.patches[region]):
            raise ValueError("leaf contract")
        correction = self.corrections[region]
        diagonal, count = self.local_diagonal[region], self.local_count[region]
        with self.clock.phase("numeric"):
            np.divide(value, diagonal, out=correction)
            np.divide(correction, count, out=correction)
            self.work["regional_point_updates"] += len(value)
        if self.full_audit:
            with self.clock.phase("certification"), self.bus.detail("regional_arithmetic_checks"):
                width = len(self.scratch[region])
                for lo in range(0, len(value), width):
                    hi = min(lo + width, len(value))
                    recovered = self.scratch[region][: hi - lo]
                    delta = self.differences[region][: hi - lo]
                    threshold = self.thresholds[region][: hi - lo]
                    accepted = self.accepted[region][: hi - lo]
                    np.multiply(correction[lo:hi], diagonal[lo:hi], out=recovered)
                    np.multiply(recovered, count[lo:hi], out=recovered)
                    np.subtract(recovered, value[lo:hi], out=delta)
                    np.abs(delta, out=delta)
                    np.abs(value[lo:hi], out=threshold)
                    threshold *= 1e-13
                    threshold += 1e-300
                    np.less_equal(delta, threshold, out=accepted)
                    if not accepted.all():
                        raise ValueError("regional certificate")
                self.work["regional_certificates"] += 1
        if self.recursive:
            self.bus.send(f"L{region + 1}", f"P{region + 1}", "DONE", region, correction)
        else:
            self.bus.send(f"L{region + 1}", "H", "CONTRIBUTION", region, correction)

    def state_digest(self, value, residual):
        with self.bus.detail("state_hashing"):
            digest = hashlib.sha256(memoryview(np.ascontiguousarray(value)).cast("B"))
            digest.update(memoryview(np.ascontiguousarray(residual)).cast("B"))
            return digest.hexdigest()

    def solve(self):
        self.validate_problem()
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
                state = self.state_digest(value, residual)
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
        self.validate_problem()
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
            "details_seconds": dict(self.details_seconds),
            "cache_key": self.cache_key,
            "revision": "v0.5",
        }
