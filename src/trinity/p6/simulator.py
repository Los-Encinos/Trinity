"""Common authorization gate and an independently specified symbolic transition."""

from __future__ import annotations

from dataclasses import replace

from trinity.qcd.audit import digest

from .models import ActionProposal, Observation, Provider, Scenario, StepOutcome, TaskState
from .spatial import covers, registry


def required_kind(state: TaskState) -> str:
    for flag, kind in (
        (state.located, "locate"),
        (state.authorized, "authorize"),
        (state.holding, "pick"),
        (state.transported, "carry"),
        (state.delivered, "release"),
    ):
        if not flag:
            return kind
    return "wait"


def transition(state: TaskState, kind: str) -> TaskState:
    names = {
        "locate": "located",
        "authorize": "authorized",
        "prepare": "prepared",
        "pick": "holding",
        "carry": "transported",
        "release": "delivered",
    }
    return replace(state, **{names[kind]: True}) if kind != "wait" else state


def precondition(state: TaskState, p: Provider, context: int = 0) -> bool:
    if p.kind == "prepare":
        return state.authorized and not state.prepared and not state.holding
    return p.kind == required_kind(state) and (
        p.kind != "pick" or (not p.needs_preparation and p.preference == context) or state.prepared
    )


def admissibility(
    observation: Observation, action: ActionProposal, *, reachability=None
) -> str | None:
    """This gate is mandatory for every arm, immediately before each primitive effect."""
    if action.revision != observation.revision:
        return "stale_snapshot"
    if action.kind == "wait":
        return None if action.provider_id is None else "invalid_wait"
    provider = next((p for p in observation.providers if p.id == action.provider_id), None)
    if provider is None:
        return "unknown_provider"
    if not provider.active:
        return "inactive"
    if not provider.permission:
        return "revoked"
    if observation.step >= provider.expires_at:
        return "expired"
    if provider.version != action.operation_version:
        return "version_mismatch"
    if action.route != (provider.host,):
        return "host_route_mismatch"
    if action.kind != provider.kind or not precondition(
        observation.state, provider, observation.context
    ):
        return "precondition"
    point = observation.destination if observation.state.transported else observation.origin
    if not observation.no_locality and not (reachability or covers)(provider, point):
        return "out_of_reach"
    return None


class Runtime:
    def __init__(self, scenario: Scenario, *, topology=None):
        self.topology = topology
        self.scenario = scenario
        self.providers = scenario.providers
        self.state = TaskState()
        self.revision = self.context = 0
        self.applied: set[int] = set()
        self.events: list[dict] = []
        self.geometry = (
            topology.synchronize(self.providers, 0) if topology else registry(self.providers)
        )

    def observe(self, step: int) -> Observation:
        return Observation(
            self.state,
            self.providers,
            step,
            self.revision,
            self.context,
            self.scenario.origin,
            self.scenario.destination,
            self.scenario.no_locality,
        )

    def apply_events(self, step: int, boundary: str) -> None:
        for i, event in enumerate(self.scenario.events):
            if i in self.applied or (event.step, event.boundary) != (step, boundary):
                continue
            changed = []
            for p in self.providers:
                if p.semantic_id != event.target:
                    changed.append(p)
                    continue
                if event.kind == "revoke":
                    p = replace(p, permission=False)
                elif event.kind == "expire":
                    p = replace(p, expires_at=step)
                elif event.kind == "version":
                    p = replace(p, version=p.version + 1)
                elif event.kind == "fail":
                    p = replace(p, active=False)
                elif event.kind == "move":
                    p = replace(p, center=tuple(event.value))
                elif event.kind == "rehost":
                    p = replace(p, host=str(event.value))
                elif event.kind != "context":
                    raise ValueError(f"unsupported event {event.kind}")
                changed.append(p)
            if event.kind == "context":
                self.context = int(event.value)
            self.providers = tuple(changed)
            self.revision += 1
            self.geometry = (
                self.topology.synchronize(self.providers, self.revision)
                if self.topology
                else registry(self.providers, self.revision)
            )
            self.applied.add(i)
            self.events.append(
                {
                    "type": "event",
                    "step": step,
                    "event": i,
                    "kind": event.kind,
                    "revision": self.revision,
                }
            )

    def execute(self, action: ActionProposal, step: int) -> StepOutcome:
        reason = admissibility(
            self.observe(step), action, reachability=self.topology.covers if self.topology else None
        )
        before = self.state
        if reason is None:
            self.state = transition(self.state, action.kind)
        self.events.append(
            {
                "type": "execution" if reason is None else "rejection",
                "step": step,
                "action": action.__dict__,
                "reason": reason,
                "before": before.__dict__,
                "after": self.state.__dict__,
            }
        )
        return StepOutcome(reason is None, reason, self.state)

    @property
    def logical_hash(self) -> str:
        return digest(self.events)
