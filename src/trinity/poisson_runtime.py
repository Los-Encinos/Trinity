"""Local numerical actor engine, with real bounded mailboxes and verified regional work.

Uses Trinity's structural registry; exact-arithmetic TaskSpec/TrinityEngine remain unchanged.
Execution is deliberately serial/deterministic, with no claim of physical parallel speedup.
"""

from collections import Counter, deque
from contextlib import contextmanager
from dataclasses import asdict, dataclass
from time import perf_counter

import numpy as np
from scipy.linalg import cho_factor, cho_solve
from scipy.sparse.linalg import LinearOperator, cg

from .poisson_resources import process_memory
from .poisson_spec import (
    MODELS,
    NumericArray,
    PoissonTask,
    candidate_sphere,
    canonical,
    digest,
    numerical_registry,
    patch_indices,
)
from .poisson_verify import NumericCertificate, verify_correction

PHASES = ("contract", "geometry", "transport", "compute", "audit")


class PhaseClock:
    def __init__(self):
        self.seconds = dict.fromkeys(PHASES, 0.0)
        self.current = None

    @contextmanager
    def phase(self, name):
        if self.current is not None:
            raise RuntimeError("exclusive phase clocks cannot overlap")
        self.current = name
        start = perf_counter()
        try:
            yield
        finally:
            self.seconds[name] += perf_counter() - start
            self.current = None


@dataclass(frozen=True, slots=True)
class NumericPayload:
    patch_id: str
    array: NumericArray
    certificate_sha256: str = ""

    def __post_init__(self):
        if (
            not isinstance(self.patch_id, str)
            or not self.patch_id
            or not isinstance(self.array, NumericArray)
            or not isinstance(self.certificate_sha256, str)
        ):
            raise ValueError("invalid numerical payload")


@dataclass(frozen=True, slots=True)
class NumericMessage:
    message_id: str
    task_id: str
    revision: int
    world_id: str
    sender_id: str
    receiver_id: str
    kind: str
    payload: NumericPayload

    def __post_init__(self):
        if (
            any(
                not isinstance(v, str) or not v
                for v in (
                    self.message_id,
                    self.task_id,
                    self.world_id,
                    self.sender_id,
                    self.receiver_id,
                    self.kind,
                )
            )
            or type(self.revision) is not int
            or self.revision < 0
            or not isinstance(self.payload, NumericPayload)
        ):
            raise ValueError("invalid numerical message")


class NumericBus:
    def __init__(self, task, clock):
        self.task, self.clock = task, clock
        self.actors, self.permissions = {}, set()
        self.mailboxes, self.ready = {}, deque()
        self.pending = self.peak_pending = self.messages = self.bytes = self.rejected = 0
        self.events, self.blobs, self.seen = [], {}, {}
        self.revision = 0

    def actor(self, actor_id, callback):
        if actor_id in self.actors or len(self.actors) >= self.task.budget.max_modules:
            raise ValueError("duplicate actor or module budget")
        self.actors[actor_id] = callback
        self.mailboxes[actor_id] = deque()

    def allow(self, sender, receiver, world, kind):
        self.permissions.add((sender, receiver, world, kind))

    def send(self, sender, receiver, world, kind, patch, array, certificate="", *, revision=None):
        message = NumericMessage(
            f"m{self.messages + self.rejected}",
            self.task.id,
            self.revision if revision is None else revision,
            world,
            sender,
            receiver,
            kind,
            NumericPayload(patch, array, certificate),
        )
        self.admit(message)

    def admit(self, message):
        with self.clock.phase("transport"):
            if not isinstance(message, NumericMessage) or not isinstance(
                message.payload, NumericPayload
            ):
                raise ValueError("typed numerical message required")
            packet = message.payload.array
            if not isinstance(packet, NumericArray):
                raise ValueError("immutable numeric payload required")
            header = {k: v for k, v in asdict(message).items() if k != "payload"}
            header["payload"] = {
                "patch_id": message.payload.patch_id,
                "shape": packet.shape,
                "dtype": "<f8",
                "length": len(packet.data),
                "array_sha256": packet.sha256,
                "certificate_sha256": message.payload.certificate_sha256,
            }
            wire = canonical(header) + packet.data
            signature = digest(wire)
            reason = "accepted"
            key = (message.sender_id, message.receiver_id, message.world_id, message.kind)
            if message.task_id != self.task.id or message.revision != self.revision:
                reason = "task_or_revision"
            elif key not in self.permissions or message.receiver_id not in self.actors:
                reason = "permission"
            elif message.message_id in self.seen:
                reason = "duplicate" if self.seen[message.message_id] == signature else "collision"
            elif self.pending >= self.task.budget.max_pending:
                reason = "queue_budget"
            event = {
                "header": header,
                "wire_sha256": signature,
                "wire_bytes": len(wire),
                "decision": reason,
            }
            self.events.append(event)
            self.blobs[packet.sha256] = packet
            if reason != "accepted":
                self.rejected += 1
                if reason == "duplicate":
                    return False
                raise ValueError(reason)
            self.seen[message.message_id] = signature
            self.messages += 1
            self.bytes += len(wire)
            self.pending += 1
            self.peak_pending = max(self.pending, self.peak_pending)
            self.mailboxes[message.receiver_id].append(
                (message, perf_counter(), len(self.events) - 1)
            )
            self.ready.append(message.receiver_id)
            return True

    def drain(self):
        while self.ready:
            with self.clock.phase("transport"):
                receiver = self.ready.popleft()
                message, queued, event_index = self.mailboxes[receiver].popleft()
                self.pending -= 1
                self.events[event_index]["dispatch_latency_seconds"] = perf_counter() - queued
            self.actors[receiver](message)

    def close(self):
        if self.pending or self.ready or any(self.mailboxes.values()):
            raise RuntimeError("unsettled numerical messages")
        self.actors.clear()


class PoissonEngine:
    def __init__(self, task: PoissonTask, model, clock):
        if model not in MODELS:
            raise ValueError("unknown numerical model")
        self.task, self.model, self.clock = task, model, clock
        self.trinity = model.startswith("T-")
        self.bus = NumericBus(task, clock)
        self.matrix = task.matrix()
        self.patches = {k: np.array(v, dtype=int) for k, v in task.patches}
        self.factors, self.local_matrices = {}, {}
        self.certificates, self.corrections, self.world_results = {}, {}, {}
        self.round_corrections, self.activations = [], []
        self.work = Counter()
        self.active = ["S1", "S2", "S3"]
        self.registry = None
        self.started = perf_counter()
        self.modules = 0
        self.history, self.value = [], np.zeros(343)
        self.actor_work = Counter()

    def setup(self):
        if self.trinity:
            with self.clock.phase("geometry"):
                self.registry = numerical_registry(self.model == "T-rotada")
                if self.task.patches != patch_indices(self.model == "T-rotada"):
                    raise ValueError("numerical patch/geometry mismatch")
                if self.task.budget.max_tier < 2 or self.task.budget.max_modules < 8:
                    raise ValueError("structural budget")
        self.bus.actor("E", self.root)
        self.bus.actor("H", self.regional)
        if self.trinity:
            for i in range(1, 4):
                self.bus.actor(f"P{i}", self.parent)
                self.bus.actor(f"L{i}", self.worker)
                for a, b, w, kind in (
                    ("E", f"P{i}", "W", "TASK_ASSIGN"),
                    (f"P{i}", f"L{i}", f"W{i}", "TASK_ASSIGN"),
                    (f"L{i}", f"P{i}", f"W{i}", "LOCAL_RESULT"),
                    (f"P{i}", "H", "W", "REGIONAL_CONTRIBUTION"),
                    ("H", f"P{i}", "W", "REGIONAL_RESULT"),
                    (f"P{i}", "E", "W", "WORLD_RESULT"),
                ):
                    self.bus.allow(a, b, w, kind)
                self.bus.allow(f"L{i}", f"P{i}", f"W{i}", "RESOURCE_REQUEST")
                self.bus.allow(f"P{i}", f"L{i}", f"W{i}", "RESOURCE_DECISION")
        else:
            for i in range(1, 4):
                self.bus.actor(f"L{i}", self.worker)
                self.bus.allow("E", f"L{i}", "graph", "TASK_ASSIGN")
                self.bus.allow(f"L{i}", "H", "graph", "REGIONAL_CONTRIBUTION")
            self.bus.allow("H", "E", "graph", "WORLD_RESULT")
        self.modules = len(self.bus.actors)
        for patch in self.active:
            self.factor(patch)
        if self.model == "T-completa":
            for i in range(1, 4):
                self.activate(i, 0, "complete")

    def factor(self, patch):
        with self.clock.phase("compute"):
            indices = self.patches[patch]
            local = self.matrix[indices][:, indices].toarray()
            self.local_matrices[patch] = local
            self.factors[patch] = cho_factor(local, lower=True, check_finite=True)
            self.work[f"factor_size_{len(indices)}"] += 1
            self.work["factor_estimated_flops"] += len(indices) ** 3 / 3
            self.work["patch-factor@1"] += 1
            self.actor_work[("L" if patch[0] == "S" else "Q") + patch[1:]] += 1

    def activate(self, i, iteration, reason):
        patch = f"T{i}"
        if patch in self.active:
            return
        if len(self.bus.actors) >= self.task.budget.max_modules:
            self.activations.append(
                {
                    "iteration": iteration,
                    "patch": patch,
                    "accepted": False,
                    "reason": "module_budget",
                }
            )
            return
        # The request and its decision cross the immediate enclosing boundary.
        self.bus.send(
            f"L{i}",
            f"P{i}",
            f"W{i}",
            "RESOURCE_REQUEST",
            "capacity-request",
            NumericArray.pack([i]),
        )
        self.bus.drain()
        with self.clock.phase("geometry"):
            self.registry.add_module(candidate_sphere(i), f"W{i}")
        self.bus.actor(f"Q{i}", self.worker)
        self.bus.allow(f"P{i}", f"Q{i}", f"W{i}", "TASK_ASSIGN")
        self.bus.allow(f"Q{i}", f"P{i}", f"W{i}", "LOCAL_RESULT")
        self.active.append(patch)
        self.active.sort()
        self.modules = max(self.modules, len(self.bus.actors))
        self.activations.append(
            {
                "iteration": iteration,
                "patch": patch,
                "accepted": True,
                "reason": reason,
                "useful_patch_nodes": len(self.patches[patch]),
            }
        )
        self.factor(patch)

    def parent(self, message):
        i = int(message.receiver_id[1:])
        p = message.payload
        if p.patch_id == "capacity-request":
            self.bus.send(
                f"P{i}",
                f"L{i}",
                f"W{i}",
                "RESOURCE_DECISION",
                "capacity-decision",
                NumericArray.pack([1]),
            )
            return
        if message.kind == "TASK_ASSIGN":
            worker = f"L{i}" if p.patch_id.startswith("S") else f"Q{i}"
            self.bus.send(f"P{i}", worker, f"W{i}", "TASK_ASSIGN", p.patch_id, p.array)
        elif message.kind == "LOCAL_RESULT":
            self.bus.send(
                f"P{i}",
                "H",
                "W",
                "REGIONAL_CONTRIBUTION",
                p.patch_id,
                p.array,
                p.certificate_sha256,
            )
        elif message.kind == "REGIONAL_RESULT":
            self.bus.send(f"P{i}", "E", "W", "WORLD_RESULT", p.patch_id, p.array)
        else:
            raise ValueError("invalid parent transition")

    def activate_stalled(self, current, previous, iteration):
        if self.model == "T-selectiva":
            for i, (now, old) in enumerate(zip(current, previous, strict=True), 1):
                if now > 1e-8 and now >= 0.9 * old:
                    self.activate(i, iteration, "stagnation")

    def worker(self, message):
        if message.kind == "RESOURCE_DECISION" and message.payload.patch_id == "capacity-decision":
            return
        patch = message.payload.patch_id
        i = int(patch[1:])
        if patch not in self.active or message.receiver_id != (
            f"L{i}" if patch[0] == "S" else f"Q{i}"
        ):
            raise ValueError("worker patch responsibility")
        if self.work["local_solves"] >= self.task.budget.max_local_solves:
            raise RuntimeError("local solve budget")
        rhs = message.payload.array
        with self.clock.phase("compute"):
            value = cho_solve(self.factors[patch], rhs.array(), check_finite=True)
            local = self.local_matrices[patch]
            residual = float(
                np.linalg.norm(local @ value - rhs.array()) / max(np.linalg.norm(rhs.array()), 1)
            )
            correction = NumericArray.pack(value)
            self.work["local_solves"] += 1
            self.work["patch-solve@1"] += 1
            self.work[f"solve_size_{len(value)}"] += 1
            self.work["solve_estimated_flops"] += 2 * len(value) ** 2
            self.work["local_nonzero_visits"] += int(np.count_nonzero(local))
            self.actor_work[message.receiver_id] += 1
        with self.clock.phase("audit"):
            cert = NumericCertificate(
                self.task.id,
                self.task.problem_sha256,
                self.bus.revision,
                patch,
                "patch-solve@1",
                rhs.sha256,
                correction.sha256,
                residual,
            )
            verify_correction(cert, self.task, patch, self.bus.revision, rhs, correction)
            self.certificates[cert.sha256] = asdict(cert)
        self.bus.send(
            message.receiver_id,
            f"P{i}" if self.trinity else "H",
            f"W{i}" if self.trinity else "graph",
            "LOCAL_RESULT" if self.trinity else "REGIONAL_CONTRIBUTION",
            patch,
            correction,
            cert.sha256,
        )

    def regional(self, message):
        p = message.payload
        if p.patch_id in self.corrections:
            raise ValueError("duplicate round correction")
        self.corrections[p.patch_id] = p.array
        if len(self.corrections) != len(self.active):
            return
        with self.clock.phase("compute"):
            delta = np.zeros(343)
            for patch in sorted(self.active):
                indices = self.patches[patch]
                delta[indices] += self.corrections[patch].array()
                self.work["correction_additions"] += len(indices)
            delta /= 6
            self.work["patch-combine@1"] += 1
        with self.clock.phase("audit"):
            self.round_corrections.append(
                {
                    "revision": self.bus.revision,
                    "patches": {k: v.sha256 for k, v in self.corrections.items()},
                    "combined_sha256": NumericArray.pack(delta).sha256,
                }
            )
        if self.trinity:
            for i in range(1, 4):
                self.bus.send(
                    "H",
                    f"P{i}",
                    "W",
                    "REGIONAL_RESULT",
                    f"owner{i}",
                    NumericArray.pack(delta[self.ownership[i]]),
                )
        else:
            self.bus.send("H", "E", "graph", "WORLD_RESULT", "global", NumericArray.pack(delta))

    def root(self, message):
        self.world_results[message.payload.patch_id] = message.payload.array

    def check_budget(self):
        if perf_counter() - self.started > self.task.budget.timeout:
            raise TimeoutError("numerical deadline")
        memory = process_memory()
        if memory is not None and memory["peak_rss_bytes"] > self.task.budget.max_rss_bytes:
            raise MemoryError("process memory budget")

    def solve(self):
        self.setup()
        self.ownership = {
            i: np.array(
                [
                    q
                    for q in range(343)
                    if next(j for j in range(1, 4) if q in self.patches[f"S{j}"]) == i
                ],
                dtype=int,
            )
            for i in range(1, 4)
        }
        rhs = self.task.rhs.array()
        value = self.value
        norm = np.linalg.norm(rhs)
        history, previous = self.history, None
        for iteration in range(self.task.budget.max_iterations + 1):
            self.check_budget()
            with self.clock.phase("compute"):
                residual = rhs - self.matrix @ value
                rho = float(np.linalg.norm(residual) / norm)
                local_rho = [
                    float(np.linalg.norm(residual[self.patches[f"S{i}"]]) / norm)
                    for i in range(1, 4)
                ]
                self.work["stencil_applications"] += 1
                self.work["poisson-residual@1"] += 1
                self.work["global_nonzero_visits"] += self.matrix.nnz
            history.append(
                {
                    "iteration": iteration,
                    "residual_relative": rho,
                    "regional_residuals": local_rho,
                    "active_patches": list(self.active),
                }
            )
            if rho <= 1e-10:
                return value, history
            if iteration == self.task.budget.max_iterations:
                raise RuntimeError("iteration budget")
            self.bus.revision = iteration + self.task.revision
            if iteration == 0:
                previous = local_rho
            elif iteration % 10 == 0:
                self.activate_stalled(local_rho, previous, iteration)
                previous = local_rho
            self.corrections, self.world_results = {}, {}
            for patch in sorted(self.active):
                i = int(patch[1:])
                self.bus.send(
                    "E",
                    f"P{i}" if self.trinity else f"L{i}",
                    "W" if self.trinity else "graph",
                    "TASK_ASSIGN",
                    patch,
                    NumericArray.pack(residual[self.patches[patch]]),
                )
            self.bus.drain()
            with self.clock.phase("compute"):
                if self.trinity:
                    if set(self.world_results) != {"owner1", "owner2", "owner3"}:
                        raise ValueError("incomplete world consolidation")
                    for i in range(1, 4):
                        value[self.ownership[i]] += self.world_results[f"owner{i}"].array()
                else:
                    value += self.world_results["global"].array()
        raise RuntimeError("unreachable solver termination")


def execute_numeric(task, model, *, python_profile=False):
    """Measure from admitted input through validation, numerical work and clean shutdown."""
    import tracemalloc

    clock = PhaseClock()
    baseline = process_memory()
    if python_profile:
        tracemalloc.start()
    start = perf_counter()
    engine = None
    row = {
        "model": model,
        "passed": False,
        "error": None,
        "history": [],
        "python_profile": python_profile,
    }
    value = np.zeros(343)
    try:
        with clock.phase("contract"):
            if not isinstance(task, PoissonTask) or model not in MODELS:
                raise ValueError("invalid numerical submission")
            # Revalidate at admission; immutable bytes stay unchanged thereafter.
            task.__post_init__()
            matrix = task.matrix()
            rhs = task.rhs.array()
        if model == "C-CG":
            calls = 0

            def multiply(vector):
                nonlocal calls
                calls += 1
                return matrix @ vector

            def callback(vector):
                row["history"].append(
                    {
                        "iteration": len(row["history"]) + 1,
                        "residual_relative": float(
                            np.linalg.norm(rhs - matrix @ vector) / np.linalg.norm(rhs)
                        ),
                    }
                )
                if perf_counter() - start > task.budget.timeout:
                    raise TimeoutError("CG deadline")

            with clock.phase("compute"):
                value, info = cg(
                    LinearOperator(matrix.shape, matvec=multiply, dtype=np.float64),
                    rhs,
                    x0=np.zeros(343),
                    rtol=1e-10,
                    atol=0,
                    maxiter=task.budget.max_iterations,
                    callback=callback,
                )
            if info:
                raise RuntimeError(f"CG did not converge: {info}")
            row.update(
                work={
                    "stencil_applications": calls + len(row["history"]),
                    "global_nonzero_visits": (calls + len(row["history"])) * matrix.nnz,
                    "local_solves": 0,
                },
                modules=1,
                messages=0,
                transmitted_bytes=0,
                peak_pending=0,
                pending=0,
                live_actors=0,
                activations=[],
            )
        else:
            engine = PoissonEngine(task, model, clock)
            value, row["history"] = engine.solve()
        with clock.phase("audit"):
            if engine:
                engine.bus.close()
            if not np.isfinite(value).all():
                raise ValueError("nonfinite output")
        row["passed"] = True
    except Exception as error:
        row["error"] = f"{type(error).__name__}: {error}"
    finally:
        if engine:
            if not row["passed"]:
                row["history"] = engine.history
                value = engine.value
                # Failure cleanup is observable, including discarded queued messages.
                engine.bus.events.append(
                    {"kind": "CANCEL", "pending_discarded": engine.bus.pending}
                )
                engine.bus.pending = 0
                engine.bus.ready.clear()
                for mailbox in engine.bus.mailboxes.values():
                    mailbox.clear()
                engine.bus.actors.clear()
            row.update(
                work=dict(engine.work),
                modules=engine.modules,
                messages=engine.bus.messages,
                transmitted_bytes=engine.bus.bytes,
                rejected_messages=engine.bus.rejected,
                peak_pending=engine.bus.peak_pending,
                pending=engine.bus.pending,
                live_actors=len(engine.bus.actors),
                activations=engine.activations,
                actor_work=dict(engine.actor_work),
            )
        elapsed = perf_counter() - start
        accounted = sum(clock.seconds.values())
        row.update(
            seconds=elapsed,
            phases_seconds={**clock.seconds, "other": elapsed - accounted},
            accounting_error_seconds=abs(
                elapsed - sum((*clock.seconds.values(), elapsed - accounted))
            ),
        )
        if python_profile:
            _, row["python_peak_bytes"] = tracemalloc.get_traced_memory()
            tracemalloc.stop()
        memory = process_memory()
        row.update(
            memory_before=baseline,
            memory_after=memory,
            peak_rss_bytes=None if memory is None else memory["peak_rss_bytes"],
            rss_increase_bytes=None
            if memory is None or baseline is None
            else max(0, memory["peak_rss_bytes"] - baseline["working_set_bytes"]),
        )
        if elapsed > task.budget.timeout or (
            memory and memory["peak_rss_bytes"] > task.budget.max_rss_bytes
        ):
            row["passed"] = False
            row["error"] = row["error"] or "resource budget exceeded"
    row["problem_sha256"] = task.problem_sha256
    row["iterations"] = max(0, len(row["history"]) - (model != "C-CG"))
    evidence = {"events": [], "certificates": {}, "rounds": [], "blobs": {}, "structure": None}
    if engine:
        evidence.update(
            events=engine.bus.events,
            certificates=engine.certificates,
            rounds=engine.round_corrections,
            blobs=engine.bus.blobs,
            structure=None if engine.registry is None else asdict(engine.registry.state),
        )
    return row, value, evidence
