"""Controllers propose only. CRC retains its actual field/ranking implementation."""

import heapq
import math
import time

import numpy as np

from trinity.crc import CRCPlanner, RegionMapping, RelevanceField, Signal, SignalBatch
from trinity.scheduling import Candidate, ResourceSnapshot, WorkKey

from .contracts import Proposal
from .routing import shortest_path


def crc_order(tasks, *, epoch, criticality=None, regions=None):
    if not tasks:
        return []
    criticality = criticality or {}
    keys = {t["id"]: WorkKey("TU", "schedule", "tu-policy-v1", str(epoch), t["id"]) for t in tasks}
    assignments = []
    for task in tasks:
        row = (regions or {}).get(task["id"], str(task["region"]))
        assignments.append(
            (keys[task["id"]], ((row, 1.0),) if isinstance(row, str) else tuple(row))
        )
    assignments = tuple(assignments)
    mapping = RegionMapping(
        tuple(sorted({r for _, row in assignments for r, _ in row})),
        assignments,
        "tu-declared-regions-v1",
    )
    signals = tuple(
        Signal(
            keys[t["id"]],
            float(criticality.get(t["id"], 1.0)),
            float(t["duration"]),
            "tu-simulated-duration-v1",
        )
        for t in tasks
    )
    field = RelevanceField().update(SignalBatch(str(epoch), 0, signals), mapping)
    deadline = time.monotonic() + 86400
    candidates = tuple(
        Candidate(keys[t["id"]], t["duration"], deadline, i) for i, t in enumerate(tasks)
    )
    proposal = CRCPlanner().rank(
        candidates, field, ResourceSnapshot(1, 0, len(tasks)), mapping=mapping
    )
    return [k.operation_id for k in proposal.tasks]


class Controller:
    def __init__(self, name, *, model=None):
        self.name = name
        self.model = model
        self.decisions = self.candidates = self.route_expansions = 0
        self.generated = 0
        self.orders = []
        self.qcd_orders = []
        self.scored = 0

    def propose(self, observation, graph, *, hierarchy=None):
        tasks = [
            t
            for t in observation.ready
            if t["permitted"]
            and not t.get("conflict", False)
            and all(d <= a for d, a in zip(t["demand"], observation.resources, strict=True))
        ]
        self.generated += len(observation.ready)
        self.candidates += len(tasks)
        self.decisions += 1
        if not tasks:
            return Proposal("defer", revision=observation.revision)
        # Use only current released task contracts, never the future agenda.
        catalog = getattr(observation, "catalog", observation.ready)
        children = {t["id"]: [] for t in catalog}
        for t in catalog:
            for p in t["deps"]:
                if p in children:
                    children[p].append(t["id"])
        duration = {t["id"]: t["duration"] for t in catalog}
        indegrees = {t["id"]: sum(p in children for p in t["deps"]) for t in catalog}
        queue = [k for k, v in indegrees.items() if not v]
        heapq.heapify(queue)
        order = []
        while queue:
            current = heapq.heappop(queue)
            order.append(current)
            for child in children[current]:
                indegrees[child] -= 1
                if indegrees[child] == 0:
                    heapq.heappush(queue, child)
        critical = {}
        successors = {}
        for name in reversed(order):
            critical[name] = duration[name] + max(
                (critical.get(c, 0) for c in children[name]), default=0
            )
            successors[name] = 1 + len(children[name])
        name = self.name
        if name in ("sid_crc", "C2", "C4", "C5", "C6"):
            order = crc_order(
                tasks,
                epoch=f"{observation.tick}-{self.decisions}",
                criticality=successors,
                regions=hierarchy,
            )
            order_index = {i: n for n, i in enumerate(order)}
            tasks.sort(key=lambda t: order_index[t["id"]])
        elif name in (
            "critical",
            "incremental",
            "B1",
            "C1",
            "C3",
            "sid",
            "sid_no_reuse",
            "checkpoint",
            "restart",
        ):
            tasks.sort(key=lambda t: (-critical.get(t["id"], 0), t["id"]))
        elif name == "successors":
            tasks.sort(key=lambda t: (-successors.get(t["id"], 0) / t["duration"], t["id"]))
        elif name == "edf":
            tasks.sort(key=lambda t: (t["deadline"], t["id"]))
        elif name == "weighted":
            tasks.sort(key=lambda t: (-t["value"] / t["duration"], t["id"]))
        else:
            tasks.sort(key=lambda t: (t["release"], t["id"]))
        self.orders.append(tuple(t["id"] for t in tasks))
        if self.model is not None and name in ("C3", "C4", "C6"):
            x = np.array(
                [
                    [
                        min(1.0, t["value"] / 10),
                        max(
                            -1.0,
                            min(
                                1.0, (t["deadline"] - observation.tick) / max(1, t["duration"] * 5)
                            ),
                        ),
                    ]
                    for t in tasks
                ]
            )
            scores = self.model(x)
            self.scored += len(x)
            tasks = [tasks[i] for i in sorted(range(len(tasks)), key=lambda i: (-scores[i], i))]
            self.qcd_orders.append(tuple(t["id"] for t in tasks))
        for task in tasks:
            candidates = []
            for processor, region, up in observation.processors:
                if not up:
                    continue
                path, cost, expanded = shortest_path(
                    graph, task["region"], region, hierarchical=bool(hierarchy)
                )
                self.route_expansions += expanded
                if task["region"] == region:
                    path = (region,)
                    cost = 0.0
                if cost is not None:
                    candidates.append((cost, processor, path))
            if candidates:
                _, processor, path = min(candidates)
                return Proposal("dispatch", task["id"], processor, observation.revision, path)
        return Proposal("defer", revision=observation.revision)


def linear_scores(parameters, x):
    logits = np.column_stack((np.ones(len(x)), x)) @ np.asarray(parameters)
    return 1 / (1 + np.exp(-np.clip(logits, -50, 50)))


def fit_linear(x, y, validation_x, validation_y, *, updates=100, rate=0.03):
    parameters = np.zeros(3)
    best = parameters.copy()
    loss = math.inf
    trace = []
    design = np.column_stack((np.ones(len(x)), x))
    for step in range(updates + 1):
        prediction = linear_scores(parameters, x)
        current = float(np.mean((linear_scores(parameters, validation_x) - validation_y) ** 2))
        trace.append({"step": step, "validation_brier": current})
        if current < loss:
            loss = current
            best = parameters.copy()
        parameters -= (
            rate * (design.T @ (2 * (prediction - y) * prediction * (1 - prediction))) / len(x)
        )
    return {"parameters": best.tolist(), "trace": trace, "validation_brier": loss}
