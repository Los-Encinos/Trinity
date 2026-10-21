"""v0.6 serial autonomous worlds with explicit geometric cooperation.

The root runs scalar FGMRES decisions; fine vectors stay partitioned. Regional
daughters compute sums and return them to their progenitors, which report to
their immediate envelopes. FlatControl is an external execution ablation.
"""

import hashlib
from collections import Counter, deque
from dataclasses import dataclass
from time import monotonic, perf_counter

import numpy as np

from .geometry import Sphere
from .poisson_resources import process_memory
from .poisson_scaling import Clock, regions, stagnated
from .poisson_spec import NumericArray, canonical, numerical_registry
from .structure import StructuralRegistry, verify_structure
from .world_solver import DEFAULT_BUDGET, BoundaryState, SolveBudget, WorldSolver, fgmres


@dataclass(frozen=True, slots=True)
class WorldMessage:
    message_id: str
    task_id: str
    world_id: str
    sender_id: str
    receiver_id: str
    kind: str
    payload: NumericArray
    created_at: int
    correlation_id: str
    revision: int
    payload_sha256: str = ""

    def __post_init__(self):
        if not self.payload_sha256:
            object.__setattr__(self, "payload_sha256", self.payload.sha256)

    def header(self):
        return [
            self.message_id,
            self.task_id,
            self.world_id,
            self.sender_id,
            self.receiver_id,
            self.kind,
            self.payload_sha256,
            self.created_at,
            self.correlation_id,
            self.revision,
        ]


class WorldBus:
    """Synchronous bounded transport with explicit world/role permissions.

    created_at is a deterministic logical clock, not a wall-clock timestamp.
    Payload bytes and every logical hop are included in the replay ledger.
    """

    def __init__(self, task_id, clock, *, enabled=True, max_pending=32):
        self.task_id, self.clock, self.enabled = task_id, clock, enabled
        self.max_pending = max_pending
        self.permissions, self.pending = set(), deque()
        self.sequence = self.revision = 0
        self.chain, self.counts, self.routes = bytes(32), Counter(), Counter()

    def allow(self, world, sender, receiver, kind):
        self.permissions.add((world, sender, receiver, kind))

    def receive(self, message):
        permission = (message.world_id, message.sender_id, message.receiver_id, message.kind)
        if (
            permission not in self.permissions
            or message.task_id != self.task_id
            or message.revision != self.revision
            or message.created_at != self.sequence
            or message.message_id != f"{self.task_id}:{self.sequence}"
        ):
            raise ValueError("world permission, task, revision or duplicate message")
        if not isinstance(message.payload, NumericArray):
            raise ValueError("immutable numerical payload required")
        with self.clock.phase("certification"):
            if message.payload.sha256 != message.payload_sha256:
                raise ValueError("world payload digest mismatch")
            if not np.isfinite(message.payload.array()).all():
                raise ValueError("nonfinite world message")
            self.chain = hashlib.sha256(self.chain + canonical(message.header())).digest()
        self.sequence += 1
        level = "root" if "E" in (message.sender_id, message.receiver_id) else "regional"
        self.counts[f"{level}_messages"] += 1
        self.counts[f"{level}_bytes"] += len(canonical(message.header())) + len(
            message.payload.data
        )
        self.routes[f"{message.sender_id}>{message.receiver_id}:{message.kind}"] += 1
        return message.payload.array()

    def transfer(self, world, sender, receiver, kind, value, correlation=""):
        if not self.enabled:
            return np.asarray(value)
        if len(self.pending) >= self.max_pending:
            raise ValueError("world pending budget")
        with self.clock.phase("coordination"):
            payload = NumericArray.pack(value)
            message = WorldMessage(
                f"{self.task_id}:{self.sequence}",
                self.task_id,
                world,
                sender,
                receiver,
                kind,
                payload,
                self.sequence,
                correlation,
                self.revision,
            )
            self.pending.append(message)
            self.counts["peak_pending"] = max(self.counts["peak_pending"], len(self.pending))
        try:
            return self.receive(self.pending.popleft())
        except BaseException:
            self.pending.clear()
            raise


@dataclass(slots=True)
class PartitionedVector:
    # Private to the vector space; the driver only holds opaque handles.
    _chunks: tuple[np.ndarray, ...]


class RegionalSpace:
    def __init__(self, engine):
        self.engine = engine

    def vector(self, data):
        return PartitionedVector(tuple(np.array(data[p], copy=True) for p in self.engine.owned))

    def dot(self, left, right):
        values = []
        for i, (a, b) in enumerate(zip(left._chunks, right._chunks, strict=True)):
            with self.engine.clock.phase("numeric"):
                scalar = float(a @ b)
                self.engine.work["krylov_point_visits"] += len(a)
            if i < 3:
                scalar = float(
                    self.engine.bus.transfer(
                        "W", f"P{i + 1}", "E", "WORLD_RESULT", [scalar], "reduction"
                    )[0]
                )
            values.append(scalar)
        self.engine.work["global_reductions"] += 1
        return sum(values)

    def norm(self, value):
        return float(np.sqrt(max(0.0, self.dot(value, value))))

    def combine(self, values, coefficients):
        chunks = []
        with self.engine.clock.phase("numeric"):
            for i in range(4):
                chunk = np.zeros_like(values[0]._chunks[i])
                for value, coefficient in zip(values, coefficients, strict=True):
                    chunk += coefficient * value._chunks[i]
                    self.engine.work["krylov_point_visits"] += len(chunk)
                chunks.append(chunk)
        return PartitionedVector(tuple(chunks))

    def gather(self, value, indices, destination):
        result = np.empty(len(indices))
        owners = self.engine.owner[indices]
        for source in range(4):
            mask = owners == source
            if not mask.any():
                continue
            selected = value._chunks[source][self.engine.position[indices[mask]]]
            if source != destination:
                selected = self.engine.exchange(source, destination, selected)
            result[mask] = selected
            self.engine.work["boundary_point_copies"] += len(selected)
        return result

    def assemble_final(self, value):
        result = np.empty(self.engine.n**3)
        for i, indices in enumerate(self.engine.owned):
            data = value._chunks[i]
            if i < 3:
                data = self.engine.bus.transfer(
                    "W", f"P{i + 1}", "E", "WORLD_RESULT", data, "final"
                )
            result[indices] = data
        return result


class InteriorSeed:
    """Real Tier-3 world; its daughter combines corrections of two progenitors."""

    def __init__(self, engine, region, candidate):
        self.engine, self.region, self.revision = engine, region, 0
        self.parent = f"L{region + 1}"
        self.world = f"seed-W{region + 1}"
        self.children = [f"{self.parent}-S1", f"{self.parent}-S2"]
        self.daughter = f"{self.parent}-H"
        patch = engine.patches[region]
        coords = engine.coordinates[patch]
        physical = coords / (engine.n + 1) + 1 / (engine.n + 1) - 0.5
        self.indices, self.solvers = [], []
        for child in self.children:
            sphere = candidate.state.module(child).sphere
            distance = np.sum((physical - np.asarray(sphere.center, dtype=float)) ** 2, axis=1)
            indices = np.flatnonzero(distance <= float(sphere.radius) ** 2)
            if not len(indices):
                raise ValueError("interior seed has no numerical responsibility")
            self.indices.append(indices)
            local = engine.solvers[region].matrix[indices][:, indices]
            self.solvers.append(
                WorldSolver(
                    local,
                    coords[indices],
                    method="direct" if len(indices) <= 343 else "multilevel",
                    clock=engine.clock,
                    work=engine.work,
                )
            )
        self.count = np.zeros(len(patch))
        for indices in self.indices:
            self.count[indices] += 1
        self.owned = [self.indices[0], np.setdiff1d(self.indices[1], self.indices[0])]

    def apply(self, rhs):
        self.revision += 1
        engine, bus = self.engine, self.engine.bus
        contributions = []
        for child, indices, solver in zip(self.children, self.indices, self.solvers, strict=True):
            weight = 1 / np.sqrt(self.count[indices])
            incoming = bus.transfer(
                self.world, self.parent, child, "WORK_REQUEST", rhs[indices] * weight
            )
            boundary = BoundaryState.for_rhs(engine.task_id, self.revision, incoming)
            tolerance = 1e-11 if solver.method == "direct" else 0.5
            try:
                solved = solver.solve(
                    incoming,
                    boundary,
                    tolerance=tolerance,
                    budget=SolveBudget(seconds=max(0.001, engine.deadline - monotonic())),
                )
                solved.verify_contract(boundary, solver.operator_sha256, tolerance)
            except Exception as error:
                bus.transfer(self.world, child, self.parent, "ERROR", [-1], type(error).__name__)
                raise
            contribution = solved.value.array() * weight
            contributions.append(
                bus.transfer(self.world, child, self.daughter, "CONTRIBUTION", contribution)
            )
        with engine.clock.phase("numeric"):
            total = np.zeros_like(rhs)
            for indices, contribution in zip(self.indices, contributions, strict=True):
                total[indices] += contribution
            engine.work["seed_point_updates"] += sum(map(len, self.indices))
        result = np.zeros_like(rhs)
        for child, indices in zip(self.children, self.owned, strict=True):
            regional = bus.transfer(
                self.world, self.daughter, child, "REGIONAL_RESULT", total[indices]
            )
            reported = bus.transfer(self.world, child, self.parent, "WORLD_RESULT", regional)
            result[indices] = reported
        return result


class AutonomousRegionalSolver:
    def __init__(
        self,
        matrix,
        rhs,
        n,
        *,
        method="direct",
        policy="fixed",
        recursive=True,
        budget=DEFAULT_BUDGET,
        max_modules=32,
        max_tier=3,
        task_id="poisson-worlds",
        local_tolerance=None,
    ):
        self.started, self.deadline = perf_counter(), monotonic() + budget.seconds
        if n not in (7, 15, 31, 63) or policy not in ("fixed", "full", "selective"):
            raise ValueError("unknown grid or capacity policy")
        if method == "direct" and policy != "fixed":
            raise ValueError("interior capacity requires multilevel local worlds")
        self.matrix, self.rhs = matrix.copy().tocsr(), np.array(rhs, dtype=float, copy=True)
        if (
            self.matrix.shape != (n**3, n**3)
            or self.rhs.shape != (n**3,)
            or not np.isfinite(self.rhs).all()
            or not np.isfinite(self.matrix.data).all()
        ):
            raise ValueError("finite problem contract")
        self.n, self.method, self.policy, self.recursive = n, method, policy, recursive
        self.local_tolerance = (
            local_tolerance
            if local_tolerance is not None
            else (1e-11 if method == "direct" else 0.5)
        )
        self.task_id, self.budget, self.max_modules, self.max_tier = (
            task_id,
            budget,
            max_modules,
            max_tier,
        )
        self.clock, self.work = Clock(), Counter()
        self.bus = WorldBus(task_id, self.clock, enabled=recursive)
        self.cancelled, self.activations, self.ledger = False, [], []
        self.active_regions, self.checkpoints = set(), [(0, 1.0)]
        self.seeds = {}
        self.regional_checkpoints = [[(0, 1.0)] for _ in range(3)]
        with self.clock.phase("setup"):
            self.registry = numerical_registry()
            self.initial_structure = self.registry.state
            self.patches, self.background, self.multiplicity = regions(n)
            self.coordinates = np.indices((n, n, n)).reshape(3, -1).T
            self.owner = np.full(n**3, 3, dtype=np.int8)
            for i in reversed(range(3)):
                self.owner[self.patches[i]] = i
            self.owned = [np.flatnonzero(self.owner == i) for i in range(4)]
            self.position = np.empty(n**3, dtype=np.int64)
            for indices in self.owned:
                self.position[indices] = np.arange(len(indices))
            self.diagonal = self.matrix.diagonal()
            self.weights = [1 / np.sqrt(self.multiplicity[p]) for p in self.patches]
        self.configure_permissions()
        self.solvers = [
            WorldSolver(
                self.matrix[p][:, p],
                self.coordinates[p],
                method=method,
                clock=self.clock,
                work=self.work,
            )
            for p in self.patches
        ]
        self.space = RegionalSpace(self)
        self.operator_blocks = []
        with self.clock.phase("setup"):
            for indices in self.owned:
                rows = self.matrix[indices]
                columns = np.unique(rows.indices)
                local = rows[:, columns].tocsr()
                self.operator_blocks.append((columns, local))
        if len(self.registry.state.modules) > max_modules or max_tier < 2:
            raise ValueError("initial module or Tier budget")
        if policy == "full":
            for i in range(3):
                self.activate(i, 0)

    def configure_permissions(self):
        bus = self.bus
        for i in range(3):
            p, leaf, world = f"P{i + 1}", f"L{i + 1}", f"W{i + 1}"
            bus.allow("W", "E", p, "WORK_REQUEST")
            bus.allow("W", p, "E", "WORLD_RESULT")
            bus.allow("W", p, "H", "CONTRIBUTION")
            bus.allow("W", "H", p, "REGIONAL_RESULT")
            bus.allow(world, p, leaf, "WORK_REQUEST")
            bus.allow(world, leaf, p, "WORLD_RESULT")
            bus.allow(world, leaf, p, "RESOURCE_REQUEST")
            bus.allow("W", p, "E", "RESOURCE_REQUEST")
            for kind in ("TASK_ASSIGN", "ERROR", "CANCEL"):
                bus.allow("W", "E", p, kind)
                bus.allow(world, p, leaf, kind)
            bus.allow(world, leaf, p, "ERROR")
            bus.allow("W", p, "E", "ERROR")
            bus.allow("W", p, "E", "PROGRESS")

    def exchange(self, source, destination, value):
        if source == 3:
            return self.bus.transfer("W", "E", f"P{destination + 1}", "WORK_REQUEST", value, "halo")
        if destination == 3:
            return self.bus.transfer("W", f"P{source + 1}", "E", "WORLD_RESULT", value, "halo")
        incoming = self.bus.transfer("W", f"P{source + 1}", "H", "CONTRIBUTION", value, "halo")
        return self.bus.transfer(
            "W", "H", f"P{destination + 1}", "REGIONAL_RESULT", incoming, "halo"
        )

    def guard(self):
        if self.cancelled:
            self.bus.pending.clear()
            raise RuntimeError("task cancelled")
        if monotonic() > self.deadline:
            raise TimeoutError("world experiment time budget")
        memory = process_memory()
        if memory and memory["peak_rss_bytes"] > 512 * 1024**2:
            raise MemoryError("512 MiB process budget")

    def cancel(self):
        self.cancelled = True
        self.bus.pending.clear()
        for i, solver in enumerate(self.solvers):
            p, leaf = f"P{i + 1}", f"L{i + 1}"
            self.bus.transfer("W", "E", p, "CANCEL", [0])
            self.bus.transfer(f"W{i + 1}", p, leaf, "CANCEL", [0])
            solver.cancel(self.task_id)
            if i in self.seeds:
                seed = self.seeds[i]
                for child, child_solver in zip(seed.children, seed.solvers, strict=True):
                    self.bus.transfer(seed.world, leaf, child, "CANCEL", [0])
                    child_solver.cancel(self.task_id)

    def multiply(self, value):
        chunks = []
        for destination, (indices, operator) in enumerate(self.operator_blocks):
            incoming = self.space.gather(value, indices, destination)
            with self.clock.phase("numeric"):
                chunks.append(operator @ incoming)
                self.work["operator_nonzero_visits"] += operator.nnz
        self.work["operator_applications"] += 1
        return PartitionedVector(tuple(chunks))

    def precondition(self, value, iteration):
        self.bus.revision = iteration
        contributions = []
        for i, (indices, solver, weight) in enumerate(
            zip(self.patches, self.solvers, self.weights, strict=True)
        ):
            self.guard()
            incoming = self.space.gather(value, indices, i) * weight
            incoming = self.bus.transfer(
                f"W{i + 1}", f"P{i + 1}", f"L{i + 1}", "WORK_REQUEST", incoming
            )
            boundary = BoundaryState.for_rhs(self.task_id, iteration, incoming)
            try:
                solved = solver.solve(
                    incoming,
                    boundary,
                    tolerance=self.local_tolerance,
                    budget=SolveBudget(seconds=max(0.001, self.deadline - monotonic())),
                )
                if solved.status != "converged":
                    raise RuntimeError(f"regional world {i + 1}: {solved.status}")
                solved.verify_contract(boundary, solver.operator_sha256, self.local_tolerance)
            except Exception as error:
                self.bus.transfer(
                    f"W{i + 1}", f"L{i + 1}", f"P{i + 1}", "ERROR", [-1], type(error).__name__
                )
                self.bus.transfer("W", f"P{i + 1}", "E", "ERROR", [-1], type(error).__name__)
                raise
            returned = self.bus.transfer(
                f"W{i + 1}", f"L{i + 1}", f"P{i + 1}", "WORLD_RESULT", solved.value.array()
            )
            contributions.append(
                self.bus.transfer("W", f"P{i + 1}", "H", "CONTRIBUTION", returned * weight)
            )
        # H owns this computational responsibility; it need not fit in H's ball.
        with self.clock.phase("numeric"):
            total = np.zeros(self.n**3)
            for indices, contribution in zip(self.patches, contributions, strict=True):
                total[indices] += contribution
                self.work["regional_point_updates"] += len(indices)
        chunks = []
        for i, indices in enumerate(self.owned[:3]):
            returned = self.bus.transfer("W", "H", f"P{i + 1}", "REGIONAL_RESULT", total[indices])
            chunks.append(np.array(returned, copy=True))
            summary = [float(np.linalg.norm(returned)), len(returned)]
            self.bus.transfer("W", f"P{i + 1}", "E", "WORLD_RESULT", summary, "completion")
        with self.clock.phase("numeric"):
            chunks.append(value._chunks[3] / self.diagonal[self.background])
            self.work["regional_point_updates"] += len(self.background)
        return PartitionedVector(tuple(chunks))

    def activate(self, region, iteration):
        if type(region) is not int or not 0 <= region < 3:
            raise ValueError("unknown regional world")
        if region in self.active_regions:
            self.work["capacity_reuses"] += 1
            return True
        state = self.registry.state
        leaf = state.module(f"L{region + 1}")
        p = f"P{region + 1}"
        self.bus.transfer(f"W{region + 1}", leaf.id, p, "RESOURCE_REQUEST", [3, 3])
        self.bus.transfer("W", p, "E", "RESOURCE_REQUEST", [3, 3])
        if leaf.tier + 1 > self.max_tier or len(state.modules) + 3 > self.max_modules:
            self.work["growth_budget_denials"] += 1
            self.bus.transfer("W", "E", p, "ERROR", [-1], "growth-budget-denied")
            self.bus.transfer(f"W{region + 1}", p, leaf.id, "ERROR", [-1], "growth-budget-denied")
            return False
        candidate = StructuralRegistry.from_snapshot(state)
        world, parent = f"seed-W{region + 1}", leaf.id
        candidate.add_world(world, parent)
        radius, center = leaf.sphere.radius, leaf.sphere.center
        parents = []
        for j, sign in enumerate((-1, 1), 1):
            child = f"{parent}-S{j}"
            parents.append(child)
            point = (*center[:2], center[2] + sign * radius / 4)
            candidate.add_module(Sphere(child, point, radius / 3), world)
        candidate.create_child(
            Sphere(f"{parent}-H", center, radius / 24),
            world,
            parents,
            provenance="explicit-interior-r/3-r/24-v1",
        )
        if not verify_structure(candidate.state, previous=state).passed:
            raise ValueError("inadmissible interior geometry")
        seed = InteriorSeed(self, region, candidate)
        for child in seed.children:
            self.bus.allow(world, parent, child, "WORK_REQUEST")
            self.bus.allow(world, child, seed.daughter, "CONTRIBUTION")
            self.bus.allow(world, seed.daughter, child, "REGIONAL_RESULT")
            self.bus.allow(world, child, parent, "WORLD_RESULT")
            self.bus.allow(world, child, parent, "ERROR")
            self.bus.allow(world, parent, child, "CANCEL")
        self.registry = candidate
        self.seeds[region] = seed
        self.solvers[region].seed_operator = seed.apply
        self.bus.transfer("W", "E", p, "TASK_ASSIGN", [3, 3])
        self.bus.transfer(f"W{region + 1}", p, leaf.id, "TASK_ASSIGN", [3, 3])
        self.active_regions.add(region)
        self.activations.append(
            {
                "region": region + 1,
                "iteration": iteration,
                "modules": len(candidate.state.modules),
                "tier": leaf.tier + 1,
            }
        )
        return True

    def checkpoint(self, iteration, residual, value, residual_state=None):
        if iteration % 10 == 0:
            self.checkpoints.append((iteration, residual))
            for region in range(3):
                local_residual = residual
                if residual_state is not None:
                    denominator = np.linalg.norm(self.rhs[self.owned[region]])
                    denominator = (
                        denominator if denominator else max(np.linalg.norm(self.rhs), 1e-300)
                    )
                    local_residual = float(
                        np.linalg.norm(residual_state._chunks[region]) / denominator
                    )
                self.regional_checkpoints[region].append((iteration, local_residual))
                self.bus.transfer(
                    "W", f"P{region + 1}", "E", "PROGRESS", [iteration, local_residual]
                )
                if self.policy == "selective" and stagnated(self.regional_checkpoints[region]):
                    self.activate(region, iteration)
        with self.clock.phase("trace"):
            digest = hashlib.sha256()
            for chunk in value._chunks:
                digest.update(memoryview(np.ascontiguousarray(chunk)).cast("B"))
            self.ledger.append(
                [iteration, self.bus.chain.hex(), digest.hexdigest(), sorted(self.active_regions)]
            )

    def solve(self):
        self.guard()
        rhs = self.space.vector(self.rhs)
        value, row = fgmres(
            self.space,
            rhs,
            self.multiply,
            self.precondition,
            budget=self.budget,
            tolerance=5e-13,
            checkpoint=self.checkpoint,
            guard=self.guard,
        )
        if not row["converged"]:
            raise RuntimeError("outer iteration budget exhausted")
        result = self.space.assemble_final(value)
        with self.clock.phase("final"):
            residual = float(
                np.linalg.norm(self.matrix @ result - self.rhs)
                / max(np.linalg.norm(self.rhs), 1e-300)
            )
            self.work["final_operator_nonzero_visits"] += self.matrix.nnz
            structure = verify_structure(self.registry.state, previous=self.initial_structure)
            if (
                not np.isfinite(result).all()
                or residual > 1e-10
                or not structure.passed
                or self.bus.pending
            ):
                raise ValueError("final world contract")
        seconds = perf_counter() - self.started
        self.work["weighted_visits"] = sum(
            v for k, v in self.work.items() if k.endswith("visits") or k.endswith("updates")
        )
        return result, {
            **row,
            "passed": True,
            "revision": "v0.6",
            "n": self.n,
            "method": self.method,
            "local_tolerance": self.local_tolerance,
            "policy": self.policy,
            "recursive": self.recursive,
            "seconds": seconds,
            "phases_seconds": {**self.clock.wall, "other": seconds - sum(self.clock.wall.values())},
            "work": dict(self.work),
            "communication": dict(self.bus.counts),
            "routes": dict(self.bus.routes),
            "ledger": self.ledger,
            "activations": self.activations,
            "regional_history": self.regional_checkpoints,
            "structure_passed": structure.passed,
            "module_count": len(self.registry.state.modules),
            "relative_residual": residual,
            "peak_rss_bytes": (process_memory() or {}).get("peak_rss_bytes"),
        }


class FlatControl(AutonomousRegionalSolver):
    """External ablation: same operators, partition and arithmetic, no actors."""

    def __init__(self, matrix, rhs, n, **kwargs):
        super().__init__(matrix, rhs, n, recursive=False, **kwargs)
