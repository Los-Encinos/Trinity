"""Real coherent inference and a common bounded unit-cost planner."""

from __future__ import annotations

import time
from collections import deque
from dataclasses import asdict, replace

import numpy as np

from trinity.qcd.audit import digest
from trinity.qcd.coordination import FlatMediator, HCoordinator, ShareMessage
from trinity.qcd.training import (
    ModelSpec,
    evaluate_model,
    features,
    mlp_predict,
    participation_and_jacobian,
)

from .models import ActionProposal, Observation, TaskState
from .oracle import feature_pair
from .simulator import admissibility, transition
from .spatial import BVHIndex, SphereIndex


class Predictor:
    def __init__(self, kind: str, parameters: object):
        self.kind = kind
        self.parameters = np.asarray(parameters, dtype=float)
        self.spec = ModelSpec(family="xor", executor="coherent")

    def scores(self, inputs: object) -> np.ndarray:
        x = np.asarray(inputs, dtype=float).reshape(-1, 2)
        if self.kind == "qcd":
            return evaluate_model(self.parameters, x, self.spec)
        if self.kind == "mlp":
            return mlp_predict(self.parameters, x)
        if self.kind == "heuristic":
            return (2 * x[:, 0] + x[:, 1] + 3) / 6
        if self.kind == "fixed":
            return np.full(len(x), 0.5)
        raise ValueError("unknown predictor")

    def trace(self, inputs: object) -> dict:
        x = np.asarray(inputs, dtype=float).reshape(-1, 2)
        record = {"model": self.kind, "inputs": x.tolist(), "scores": self.scores(x).tolist()}
        if self.kind == "qcd":
            raw = features(x, "xor") @ self.parameters.reshape(4, 3).T
            weights, _ = participation_and_jacobian(raw, self.spec)
            record.update(
                weights=weights.tolist(),
                phases=np.column_stack((np.zeros(len(x)), raw[:, 2:])).tolist(),
            )
        return record


class Planner:
    """Every arm shares action enumeration, state deduplication, costs and gate."""

    def __init__(
        self,
        arm: str,
        models: dict,
        *,
        ttl: int = 2,
        scoring=None,
        topology=None,
        coordination=None,
    ):
        kind = "qcd" if arm in ("T-FULL", "T-noG", "T-noH") else models["control"]
        self.predictor = scoring if scoring is not None else Predictor(kind, models.get(kind, []))
        self.scoring, self.topology = scoring, topology
        self.index_type = BVHIndex if arm in ("C-MOD", "T-noG") else SphereIndex
        self.mediator = (
            FlatMediator
            if coordination == "flat" or (coordination is None and arm in ("C-MOD", "T-noH"))
            else HCoordinator
        )()
        self.ttl = ttl
        self.revision = -1
        self.index = None
        self.expansions = self.checks = self.updates = 0
        self.update_s = self.inference_s = 0.0
        self.previous_spatial_checks = 0
        self.trace: list[dict] = []

    def synchronize(self, obs: Observation) -> None:
        if obs.revision != self.revision:
            started = time.perf_counter()
            if self.index is not None and self.topology is None:
                self.previous_spatial_checks += self.index.checks
            self.index = self.topology if self.topology else self.index_type(obs.providers)
            if self.topology:
                self.topology.synchronize(obs.providers, obs.revision)
            self.revision = obs.revision
            self.updates += 1
            self.update_s += time.perf_counter() - started
        self.mediator.begin(obs.step, obs.revision, obs.revision, f"revision:{obs.revision}")
        for share, sender in enumerate(("left", "right")):
            msg = ShareMessage(
                f"r{obs.revision}:t{obs.step}:{sender}",
                sender,
                "coordinator",
                share,
                obs.context if share else 0,
                obs.revision,
                f"revision:{obs.revision}",
                obs.revision,
                obs.step,
                obs.step + self.ttl,
                (f"host:{sender}", "coordinator"),
            )
            self.mediator.receive(msg)
        snapshot = self.mediator.freeze()
        if snapshot.mode != obs.context:
            raise RuntimeError("coordination signal differs from authorized public context")

    def propose(self, obs: Observation, *, remaining: int, deadline: float) -> ActionProposal:
        self.synchronize(obs)
        obs = replace(obs, context=self.mediator.freeze().mode)
        queue = deque([(obs.state, ())])
        seen = {obs.state}
        while queue and remaining > 0 and time.perf_counter() < deadline:
            state, path = queue.popleft()
            if state.delivered:
                return path[0]
            if len(path) >= 8:
                continue
            self.expansions += 1
            remaining -= 1
            current = replace(obs, state=state)
            point = obs.destination if state.transported else obs.origin
            available = (
                {p.id for p in obs.providers} if obs.no_locality else set(self.index.query(point))
            )
            candidates = []
            for p in obs.providers:
                if p.id not in available:
                    continue
                action = ActionProposal(p.kind, p.id, obs.revision, p.version, (p.host,))
                self.checks += 1
                if (
                    admissibility(
                        current,
                        action,
                        reachability=self.topology.covers if self.topology else None,
                    )
                    is None
                ):
                    candidates.append((p, action))
            if not candidates:
                continue
            x = [
                (self.topology.features(current, p) if self.topology else feature_pair(current, p))
                for p, _ in candidates
            ]
            start = time.perf_counter()
            trace = (
                self.scoring.trace_batch(x, [p.id for p, _ in candidates])
                if self.scoring
                else self.predictor.trace(x)
            )
            self.inference_s += time.perf_counter() - start
            order = sorted(
                range(len(candidates)),
                key=lambda i: (-trace["scores"][i], candidates[i][0].semantic_id),
            )
            if not path:
                self.trace.append(
                    {
                        "step": obs.step,
                        "type": "inference",
                        **trace,
                        "candidates": [p.semantic_id for p, _ in candidates],
                        "order": order,
                    }
                )
            for i in order:
                _, action = candidates[i]
                following = transition(state, action.kind)
                if following not in seen:
                    seen.add(following)
                    queue.append((following, path + (action,)))
        return ActionProposal("wait", None, obs.revision)

    def accounting(self) -> dict:
        return {
            "expansions": self.expansions,
            "admissibility_checks": self.checks,
            "spatial_checks": self.previous_spatial_checks
            + (self.index.checks if self.index else 0),
            "updates": self.updates,
            "update_s": self.update_s,
            "inference_s": self.inference_s,
            "messages": self.mediator.stats["received"],
            "bytes_logical": self.mediator.stats["bytes_logical"],
            "coordination": "same_decision_memory_routes_h_and_flat",
            "model_hash": digest(
                asdict(self.predictor.spec)
                | {"parameters": self.predictor.parameters.tolist(), "kind": self.predictor.kind}
            ),
        }


def terminal_state() -> TaskState:
    return TaskState(True, True, True, True, True, True)
