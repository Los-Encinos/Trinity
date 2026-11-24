"""Independent event domain: no scheduling policy, SID or CRC imports.

All proposals are revalidated here. Durations are simulated intervals, never sleeps.
The evaluator has the agenda; Observation does not contain it.
"""

import heapq
import math
from dataclasses import asdict, dataclass

from trinity.qcd.audit import digest

from .contracts import Observation, Proposal


@dataclass(frozen=True)
class Task:
    id: str
    deps: tuple[str, ...]
    source: str
    duration: int
    release: int
    demand: tuple[int, ...]
    region: int
    value: float = 1.0
    deadline: int = 10000
    permitted: bool = True

    @classmethod
    def load(cls, data):
        return cls(**{**data, "deps": tuple(data["deps"]), "demand": tuple(data["demand"])})


def validate_instance(tasks, capacities, processors):
    ids = {t.id for t in tasks}
    if len(ids) != len(tasks) or not tasks or not processors or not capacities:
        raise ValueError("nonempty unique tasks/resources required")
    resolved = set()
    # This independent validator is not the SID compiler.
    pending = {t.id: set(t.deps) for t in tasks}
    children = {i: [] for i in ids}
    for t in tasks:
        if not set(t.deps) <= ids or t.id in t.deps or t.duration <= 0 or t.release < 0:
            raise ValueError("invalid task/dependency contract")
        if len(t.demand) != len(capacities) or any(
            type(x) is not int or x < 0 or x > cap
            for x, cap in zip(t.demand, capacities, strict=True)
        ):
            raise ValueError("infeasible resource demand")
        for parent in t.deps:
            children[parent].append(t.id)
    queue = [i for i, d in pending.items() if not d]
    heapq.heapify(queue)
    order = []
    while queue:
        item = heapq.heappop(queue)
        resolved.add(item)
        order.append(item)
        for child in children[item]:
            pending[child].discard(item)
            if not pending[child]:
                heapq.heappush(queue, child)
    if len(resolved) != len(ids):
        raise ValueError("cyclic DAG")
    return tuple(order)


def route_cost(graph, path):
    if not path:
        raise ValueError("empty path")
    edges = {(a, b): w for a, b, w in graph}
    if len(path) != len(set(path)):
        raise ValueError("cyclic route")
    try:
        return sum(edges[a, b] for a, b in zip(path, path[1:], strict=False))
    except KeyError as error:
        raise ValueError("nonexistent route edge") from error


class EventWorld:
    def __init__(self, public, events=()):
        tasks = tuple(Task.load(t) for t in public["tasks"])
        self.tasks = {t.id: t for t in tasks}
        self.capacities = tuple(public["capacities"])
        self.processors = {int(i): [region, True] for i, region in public["processors"]}
        self.order = validate_instance(tasks, self.capacities, self.processors)
        self.sources = dict(public["sources"])
        self.versions = {k: 0 for k in self.sources}
        self.graph = tuple(tuple(e) for e in public.get("graph", ()))
        if any(not math.isfinite(w) or w < 0 for _, _, w in self.graph):
            raise ValueError("negative route cost")
        self.horizon = public["horizon"]
        self.events = tuple(events)
        self.now = self.revision = 0
        self.running = {}
        self.results = {}
        self.history = {}
        self.trace = []
        self.transitions = []
        self.wasted = 0.0
        self.invalidated = 0
        self.rejected = 0
        self.committed_invalid = 0
        self.completed_work = 0.0
        self.executed_work = 0.0
        self.communication = 0.0
        self.failures = []
        self.recovery = []
        self.pending_recovery = []
        self.checkpoints = {}
        self.growth = {}
        self.growth_enabled = public.get("growth_enabled", False)
        self.levels = public.get("levels", 2)
        self.reservations = {}
        self.cancelled = set()
        self.responsibilities = {t.id: str(t.region) for t in tasks}
        self.templates = {"binary-v1": 2}
        self.incompatibilities = {frozenset(pair) for pair in public.get("incompatibilities", ())}
        self.messages = {message["id"]: message for message in public.get("messages", ())}
        self.grants = {name: set(resources) for name, resources in public.get("grants", {}).items()}

    def source_manifest(self, task_id):
        task = self.tasks[task_id]
        versions = {task.source: self.versions[task.source]}
        for parent in task.deps:
            versions.update(dict(self.results[parent]["sources"]))
        return tuple(sorted(versions.items()))

    def expected(self, task_id):
        task = self.tasks[task_id]
        return (sum(self.results[p]["value"] for p in task.deps) + self.sources[task.source]) % 1009

    def emit(self, kind, **data):
        self.trace.append({"tick": self.now, "revision": self.revision, "kind": kind, **data})

    def complete(self):
        for processor, run in tuple(sorted(self.running.items())):
            if run["end"] != self.now:
                continue
            del self.running[processor]
            task = self.tasks[run["task"]]
            self.executed_work += task.duration
            legal = all(p in self.results for p in task.deps) and run[
                "sources"
            ] == self.source_manifest(task.id)
            if not legal:
                self.wasted += task.duration
                self.emit("obsolete_completion", task=task.id)
                continue
            record = {
                "task": task.id,
                "value": run["value"],
                "sources": run["sources"],
                "tick": self.now,
                "parents": tuple(self.results[p]["certificate"] for p in task.deps),
            }
            record["certificate"] = digest(record)
            self.results[task.id] = record
            self.history[record["certificate"]] = record
            self.completed_work += task.duration
            self.emit("publish", record=record, processor=processor)
            recovered = [r for r in self.pending_recovery if task.id in r["affected"]]
            self.recovery.extend(
                {
                    "event_tick": r["tick"],
                    "task": task.id,
                    "duration": self.now - r["tick"],
                    "censored": False,
                }
                for r in recovered
            )
            self.pending_recovery = [r for r in self.pending_recovery if r not in recovered]

    def invalidate(self):
        removed = []
        for name in self.order:
            record = self.results.get(name)
            if record and (
                any(p not in self.results for p in self.tasks[name].deps)
                or record["sources"] != self.source_manifest(name)
            ):
                removed.append(name)
                del self.results[name]
        self.invalidated += len(removed)
        self.emit("invalidate", tasks=removed)

    def apply_events(self):
        for event in self.events:
            if event["tick"] != self.now:
                continue
            kind = event["kind"]
            target = event.get("target")
            if kind == "fail":
                self.processors[int(target)][1] = False
                running = self.running.pop(int(target), None)
                if running:
                    self.wasted += self.now - running["start"]
                    self.executed_work += self.now - running["start"]
                self.failures.append(self.now)
                if running:
                    self.pending_recovery.append({"tick": self.now, "affected": [running["task"]]})
            elif kind == "restore":
                self.processors[int(target)][1] = True
            elif kind == "source":
                for key in event["sources"]:
                    self.sources[key] += 1
                    self.versions[key] += 1
                self.invalidate()
                affected = set()
                for name in self.order:
                    if self.tasks[name].source in event["sources"] or any(
                        p in affected for p in self.tasks[name].deps
                    ):
                        affected.add(name)
                if affected:
                    self.pending_recovery.append({"tick": self.now, "affected": sorted(affected)})
            elif kind == "revoke":
                from dataclasses import replace

                if target in self.tasks:
                    self.tasks[target] = replace(self.tasks[target], permitted=False)
                self.reservations.pop(target, None)
            elif kind == "cancel":
                self.cancelled.add(target)
                self.reservations.pop(target, None)
                for processor, run in tuple(self.running.items()):
                    if run["task"] == target:
                        self.wasted += self.now - run["start"]
                        self.executed_work += self.now - run["start"]
                        del self.running[processor]
            elif kind == "move":
                from dataclasses import replace

                self.tasks[target] = replace(self.tasks[target], region=int(event["region"]))
                self.responsibilities[target] = str(event["region"])
            elif kind in ("remove_edge", "restore_edge"):
                a, b = event["edge"][:2]
                self.graph = tuple(e for e in self.graph if e[:2] != (a, b))
                if kind == "restore_edge":
                    self.graph += (tuple(event["edge"]),)
            elif kind == "arrive":
                pass  # Tasks exist in the contract but are hidden until release.
            else:
                raise ValueError("unsupported environment event")
            self.revision += 1
            self.emit("event", event=event)

    def observe(self):
        ready = []
        occupied = {r["task"] for r in self.running.values()}
        used = [
            sum(self.tasks[r["task"]].demand[k] for r in self.running.values())
            + sum(self.tasks[t].demand[k] for t in self.reservations)
            for k in range(len(self.capacities))
        ]
        available = tuple(c - u for c, u in zip(self.capacities, used, strict=True))
        for task in self.tasks.values():
            if (
                task.release > self.now
                or task.id in self.results
                or task.id in occupied
                or task.id in self.cancelled
            ):
                continue
            if all(p in self.results for p in task.deps):
                ready.append(
                    {
                        **asdict(task),
                        "conflict": any(
                            frozenset((task.id, r["task"])) in self.incompatibilities
                            for r in self.running.values()
                        ),
                    }
                )
        return Observation(
            self.now,
            self.revision,
            tuple(sorted(ready, key=lambda t: t["id"])),
            available,
            tuple(
                (p, region, up)
                for p, (region, up) in sorted(self.processors.items())
                if p not in self.running
            ),
            tuple(asdict(t) for t in self.tasks.values() if t.release <= self.now),
        )

    def admit(self, proposal):
        if proposal.revision != self.revision:
            return "stale_snapshot"
        kind = proposal.kind
        if kind == "defer":
            return None
        if kind == "grow":
            if not self.growth_enabled or proposal.processor not in {
                t.region for t in self.tasks.values()
            }:
                return "unsupported_growth"
            if self.growth.get(proposal.processor, 2) >= self.levels:
                return "depth_limit"
            if tuple(proposal.payload) != ("binary-v1",):
                return "uncertified_template"
            return None
        if kind == "route":
            message = self.messages.get(proposal.task)
            if message is None:
                return "unknown_message"
            if not message["permitted"]:
                return "permission"
            if (
                not proposal.payload
                or proposal.payload[0] != message["source"]
                or proposal.payload[-1] != message["destination"]
            ):
                return "message_endpoints"
            try:
                route_cost(self.graph, proposal.payload)
            except ValueError:
                return "invalid_route"
            return None
        if proposal.task not in self.tasks:
            return "unknown_task"
        task = self.tasks[proposal.task]
        if (
            proposal.kind in ("dispatch", "recompute", "request")
            and task.id in self.grants
            and any(d and k not in self.grants[task.id] for k, d in enumerate(task.demand))
        ):
            return "permission"
        if task.release > self.now:
            return "unreleased"
        if task.id in self.cancelled:
            return "cancelled"
        if kind == "release":
            return None if task.id in self.reservations else "no_reservation"
        if kind == "request":
            if not task.permitted:
                return "permission"
            if any(
                frozenset((task.id, r["task"])) in self.incompatibilities
                for r in self.running.values()
            ):
                return "incompatibility"
            if (
                task.id in self.reservations
                or task.id in self.results
                or any(r["task"] == task.id for r in self.running.values())
            ):
                return "duplicate_work"
            if any(d > a for d, a in zip(task.demand, self.observe().resources, strict=True)):
                return "capacity"
            return None
        if kind == "reuse":
            if not task.permitted:
                return "permission"
            if task.id in self.results or any(r["task"] == task.id for r in self.running.values()):
                return "duplicate_work"
            if not proposal.payload or proposal.payload[0] not in self.history:
                return "unknown_result"
            record = self.history[proposal.payload[0]]
            if len(proposal.payload) != 2 or proposal.payload[1] != digest(record["sources"]):
                return "reuse_version"
            if record["task"] != task.id or any(p not in self.results for p in task.deps):
                return "reuse_contract"
            if record["sources"] != self.source_manifest(task.id) or record[
                "value"
            ] != self.expected(task.id):
                return "obsolete_reuse"
            return None
        if kind not in ("dispatch", "recompute"):
            return "unknown_action"
        if task.id in self.results or any(r["task"] == task.id for r in self.running.values()):
            return "duplicate_work"
        if not task.permitted:
            return "permission"
        if any(
            frozenset((task.id, r["task"])) in self.incompatibilities for r in self.running.values()
        ):
            return "incompatibility"
        if any(p not in self.results for p in task.deps):
            return "dependency"
        if (
            proposal.processor not in self.processors
            or not self.processors[proposal.processor][1]
            or proposal.processor in self.running
        ):
            return "processor_unavailable"
        if task.id not in self.reservations and any(
            d > a for d, a in zip(task.demand, self.observe().resources, strict=True)
        ):
            return "capacity"
        region = self.processors[proposal.processor][0]
        if proposal.payload:
            if proposal.payload[0] != task.region or proposal.payload[-1] != region:
                return "route_endpoints"
            try:
                route_cost(self.graph, proposal.payload)
            except ValueError:
                return "invalid_route"
        if region != task.region:
            if (
                not proposal.payload
                or proposal.payload[0] != task.region
                or proposal.payload[-1] != region
            ):
                return "route_required"
            try:
                route_cost(self.graph, proposal.payload)
            except ValueError:
                return "invalid_route"
        return None

    def commit(self, proposal):
        reason = self.admit(proposal)
        self.emit("proposal", proposal=asdict(proposal), reason=reason)
        if reason:
            self.rejected += 1
            return False
        if proposal.kind in ("dispatch", "recompute"):
            task = self.tasks[proposal.task]
            self.reservations.pop(task.id, None)
            self.running[proposal.processor] = {
                "task": task.id,
                "start": self.now,
                "end": self.now + task.duration,
                "sources": self.source_manifest(task.id),
                "value": self.expected(task.id),
            }
            if proposal.payload:
                self.communication += route_cost(self.graph, proposal.payload)
            self.emit(
                "dispatch",
                task=task.id,
                processor=proposal.processor,
                end=self.now + task.duration,
                sources=self.source_manifest(task.id),
                demand=task.demand,
                permitted=task.permitted,
            )
        elif proposal.kind == "reuse":
            self.reservations.pop(proposal.task, None)
            self.results[proposal.task] = self.history[proposal.payload[0]]
            self.emit("reuse", task=proposal.task, certificate=proposal.payload[0])
        elif proposal.kind == "grow":
            region = proposal.processor
            self.growth[region] = self.growth.get(region, 2) + 1
            self.revision += 1
            # A finite certified template refines responsibility; physical capacity is unchanged.
            for task in self.tasks.values():
                if task.region == region:
                    bit = int(digest(task.id + str(self.growth[region]))[:8], 16) % 2
                    self.responsibilities[task.id] += f"/{bit}"
            self.emit(
                "grow",
                region=region,
                level=self.growth[region],
                responsibilities=dict(self.responsibilities),
            )
        elif proposal.kind == "request":
            self.reservations[proposal.task] = self.now
        elif proposal.kind == "release":
            self.reservations.pop(proposal.task)
        elif proposal.kind == "route":
            self.communication += route_cost(self.graph, proposal.payload)
        return True

    def reset(self, checkpoint=None):
        for run in self.running.values():
            self.wasted += self.now - run["start"]
            self.executed_work += self.now - run["start"]
        self.running.clear()
        lost = set(self.results) - set(checkpoint or {})
        self.wasted += sum(self.tasks[i].duration for i in lost)
        self.results = dict(checkpoint or {})
        self.reservations.clear()
        self.invalidate()
        self.emit("reset", lost=sorted(lost), checkpoint=dict(checkpoint or {}))


def validate_trace(public, events, trace):
    """Replays the recorded proposals through a fresh independent domain gate."""
    world = EventWorld(public, events)
    by_tick = {}
    for row in trace:
        if row["kind"] in ("proposal", "reset"):
            by_tick.setdefault(row["tick"], []).append(row)
    for tick in range(world.horizon + 1):
        world.now = tick
        world.complete()
        world.apply_events()
        for row in by_tick.get(tick, ()):
            if row["kind"] == "reset":
                checkpoint = row["checkpoint"]
                for record in checkpoint.values():
                    if digest(world.history.get(record["certificate"])) != digest(record):
                        return False
                world.reset(checkpoint)
                continue
            data = dict(row["proposal"])
            data["payload"] = tuple(data["payload"])
            proposal = Proposal(**data)
            if world.admit(proposal) != row["reason"]:
                return False
            world.commit(proposal)
    return digest(world.trace) == digest(trace)
