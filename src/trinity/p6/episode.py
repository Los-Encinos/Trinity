"""Episode execution, budget accounting, and scientific replay identities."""

from __future__ import annotations

import time
from dataclasses import asdict

import numpy as np

from trinity.qcd.audit import digest

from . import GENERATOR_VERSION
from .models import Scenario
from .oracle import encode, reference_effect
from .policies import Planner
from .simulator import Runtime


class ConformanceIncident(RuntimeError):
    """An experiment-invalidating discrepancy, never an ordinary failed task."""


def execute_episode(
    scenario: Scenario,
    arm: str,
    models: dict,
    config: dict,
    mode: str,
    *,
    runtime=None,
    planner=None,
):
    started = time.perf_counter()
    deadline = started + config["episode_timeout_s"]
    runtime = Runtime(scenario) if runtime is None else runtime
    planner = Planner(arm, models, ttl=config["ttl"]) if planner is None else planner
    setup_s = time.perf_counter() - started
    latencies = []
    illegal_proposals = 0
    adaptation = []
    pending_events: list[int] = []
    incident = None
    for step in range(scenario.horizon):
        if time.perf_counter() >= deadline:
            break
        if mode == "equal" and planner.expansions >= config["node_budget"]:
            break
        previous = len(runtime.applied)
        runtime.apply_events(step, "before_observation")
        obs = runtime.observe(step)
        tick = time.perf_counter()
        remaining = config["node_budget"] - planner.expansions if mode == "equal" else 10**12
        proposal = planner.propose(obs, remaining=remaining, deadline=deadline)
        latencies.append((time.perf_counter() - tick) * 1000)
        runtime.events.append({"type": "proposal", "step": step, "action": asdict(proposal)})
        runtime.apply_events(step, "before_execution")
        if len(runtime.applied) != previous:
            pending_events.append(step)
        current = runtime.observe(step)
        provider = next((p for p in runtime.providers if p.id == proposal.provider_id), None)
        reference = reference_effect(encode(runtime.state), provider, current) if provider else None
        outcome = runtime.execute(proposal, step)
        if not outcome.executed:
            illegal_proposals += 1
        elif provider is not None:
            if reference != encode(outcome.state):
                incident = "simulator_oracle_effect_discrepancy"
                break
            adaptation.extend(step - t for t in pending_events)
            pending_events.clear()
        if outcome.state.delivered:
            break
    elapsed = time.perf_counter() - started
    logical = {
        "state": asdict(runtime.state),
        "events": runtime.events,
        "inference": planner.trace,
        "expansions": planner.expansions,
        "illegal_proposals": illegal_proposals,
    }
    reason = incident
    if reason is None and elapsed >= config["episode_timeout_s"]:
        reason = "timeout"
    if not reason and not runtime.state.delivered:
        reason = (
            "timeout"
            if elapsed >= config["episode_timeout_s"]
            else (
                "node_budget"
                if mode == "equal" and planner.expansions >= config["node_budget"]
                else "horizon"
            )
        )
    record = {
        "scenario_id": scenario.scenario_id,
        "world_seed": scenario.world_seed,
        "independent_unit_id": scenario.independent_unit_id,
        "arm_id": arm,
        "family": scenario.family,
        "spatial_stratum": scenario.spatial_stratum,
        "scale": scenario.scale,
        "horizon": scenario.horizon,
        "mode": mode,
        "generator_version": GENERATOR_VERSION,
        "episode_id": scenario.scenario_id,
        "success_valid": runtime.state.delivered and reason is None,
        "illegal_proposals": illegal_proposals,
        "illegal_executions": int(incident is not None),
        "execution_opportunities": sum(
            e["type"] in ("execution", "rejection") for e in runtime.events
        ),
        "latency_ms": float(np.median(latencies)) if latencies else None,
        "decision_latencies_ms": latencies,
        "latency_p95_ms": float(np.percentile(latencies, 95)) if latencies else None,
        "episode_s": elapsed,
        "setup_s": setup_s,
        "work_units": planner.expansions,
        **planner.accounting(),
        "adaptation_steps": adaptation,
        "unrecovered_events": len(pending_events),
        "failure_reason": reason,
        "solver_status": "complete" if reason is None else "failed",
        "logical_hash": digest(logical),
        "incident": incident,
    }
    return record, runtime.events + planner.trace
