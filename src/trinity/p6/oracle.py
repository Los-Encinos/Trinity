"""Evaluator-only time-expanded BFS and independent transition/effect checks."""

from __future__ import annotations

from dataclasses import asdict

import numpy as np

from trinity.qcd.audit import digest

from .models import ActionProposal, Observation, OracleResult, Provider, Scenario, TaskState
from .simulator import Runtime

BITS = {"locate": 1, "authorize": 2, "prepare": 4, "pick": 8, "carry": 16, "release": 32}


def encode(state: TaskState) -> int:
    return sum(
        bit
        for bit, value in zip((1, 2, 4, 8, 16, 32), asdict(state).values(), strict=True)
        if value
    )


def reference_effect(bits: int, provider: Provider, obs: Observation) -> int | None:
    """No calls to the simulator's admissibility, precondition, covers, or transition."""
    if not provider.active or not provider.permission or obs.step >= provider.expires_at:
        return None
    target = obs.destination if bits & 16 else obs.origin
    squared = sum((float(a) - float(b)) ** 2 for a, b in zip(provider.center, target, strict=True))
    if not obs.no_locality and squared > (provider.radius * (1 + 1e-12)) ** 2:
        return None
    prerequisites = {
        "locate": (0, 1),
        "authorize": (1, 2),
        "prepare": (3, 12),
        "pick": (
            3 | (4 if provider.needs_preparation or provider.preference != obs.context else 0),
            8,
        ),
        "carry": (11, 16),
        "release": (27, 32),
    }
    needed, forbidden = prerequisites[provider.kind]
    if bits & needed != needed or bits & forbidden:
        return None
    # No earlier stage can be revisited, including impossible hand-constructed states.
    first_missing = next((k for k, b in BITS.items() if k != "prepare" and not bits & b), None)
    if provider.kind != "prepare" and provider.kind != first_missing:
        return None
    return bits | BITS[provider.kind]


def static_distance(obs: Observation, bits: int) -> int | None:
    frontier = {bits}
    visited = set(frontier)
    for depth in range(8):
        if any(value & 32 for value in frontier):
            return depth
        following = set()
        for value in frontier:
            for p in obs.providers:
                result = reference_effect(value, p, obs)
                if result is not None and result not in visited:
                    following.add(result)
        visited.update(following)
        frontier = following
        if not frontier:
            break
    return None


def solve(scenario: Scenario, *, max_nodes: int = 100000) -> OracleResult:
    runtime = Runtime(scenario)
    frontier: dict[int, tuple] = {0: ()}
    expanded = 0
    for step in range(scenario.horizon):
        runtime.apply_events(step, "before_observation")
        before = runtime.observe(step)
        runtime.apply_events(step, "before_execution")
        after = runtime.observe(step)
        following = {}
        for bits, path in frontier.items():
            expanded += 1
            if expanded > max_nodes:
                return OracleResult(scenario.scenario_id, "unknown", (), "", "node_limit")
            choices = [(None, bits)]
            if before.revision == after.revision:
                choices += [
                    (p.semantic_id, result)
                    for p in after.providers
                    if (result := reference_effect(bits, p, after)) is not None
                ]
            for provider, result in choices:
                new_path = path + ((step, provider),)
                if result & 32:
                    return OracleResult(
                        scenario.scenario_id,
                        "solvable",
                        new_path,
                        digest(new_path),
                        "independent_time_expanded_bfs",
                    )
                following.setdefault(result, new_path)
        frontier = following
    return OracleResult(
        scenario.scenario_id,
        "unsolvable",
        (),
        digest(asdict(scenario)),
        "exhausted_finite_time_expanded_state_space",
    )


def verify_witness(scenario: Scenario, result: OracleResult) -> bool:
    if result.status != "solvable" or digest(result.witness) != result.certificate_hash:
        return False
    runtime = Runtime(scenario)
    for step, semantic_id in result.witness:
        runtime.apply_events(step, "before_observation")
        p = next((p for p in runtime.providers if p.semantic_id == semantic_id), None)
        action = ActionProposal(
            p.kind if p else "wait",
            p.id if p else None,
            runtime.revision,
            p.version if p else 0,
            (p.host,) if p else (),
        )
        runtime.apply_events(step, "before_execution")
        outcome = runtime.execute(action, step)
        if p is not None and not outcome.executed:
            return False
        if p is not None:
            # independent reference also checks every committed effect
            obs = runtime.observe(step)
            before = TaskState(**runtime.events[-1]["before"])
            expected = reference_effect(encode(before), p, obs)
            if expected != encode(outcome.state):
                return False
    return runtime.state.delivered


def feature_pair(obs: Observation, p: Provider) -> tuple[float, float]:
    compatibility = 1.0 if p.preference == obs.context else -1.0
    direction = np.array(p.center) - np.array(obs.origin)
    goal = np.array(obs.destination) - np.array(obs.origin)
    length = float(np.linalg.norm(direction) * np.linalg.norm(goal))
    alignment = float(direction @ goal / length) if length else 0.0
    return compatibility, alignment
