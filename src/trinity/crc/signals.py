"""Reproducible demand criticality and explicitly observed numerical signals."""

from .model import Signal, SignalBatch, nonnegative


class SignalEstimator:
    version = "demand-criticality-v1"

    def __init__(self):
        self.costs = {}
        self.criticality = {}

    def observe_cost(self, operation_id, seconds):
        nonnegative(seconds)
        if operation_id not in self.costs and len(self.costs) >= 100000:
            return  # Declared estimates remain valid when the optional cache is full.
        mean, count = self.costs.get(operation_id, (0.0, 0))
        self.costs[operation_id] = ((mean * count + seconds) / (count + 1), count + 1)

    def estimate(self, snapshot, observations=()):
        observations = dict(observations)
        identity = (snapshot.plan_digest, snapshot.outputs)
        if identity not in self.criticality:
            if len(self.criticality) >= 1000:
                self.criticality.clear()
            masks = {key: 1 << i for i, key in enumerate(snapshot.outputs)}
            scores = {}
            for op in reversed(snapshot.operations):
                mask = 0
                for key in op.outputs:
                    mask |= masks.get(key, 0)
                scores[op.key.operation_id] = mask.bit_count() / len(snapshot.outputs)
                for key in op.inputs:
                    masks[key] = masks.get(key, 0) | mask
            self.criticality[identity] = scores
        signals = []
        for op in snapshot.operations:
            if op.state in {"VALID", "CANCELLED", "FAILED", "UNREQUIRED"}:
                continue
            relevance = self.criticality[identity][op.key.operation_id]
            cost, count = self.costs.get(
                (snapshot.plan_digest, op.key.operation_id), (op.estimated_seconds, 0)
            )
            residual, gain = observations.get(op.key, (None, None))
            if residual is not None:
                nonnegative(residual)
                relevance = residual / (1 + residual)
            signals.append(
                Signal(
                    op.key,
                    relevance,
                    cost,
                    self.version,
                    "measured" if count else "declared",
                    residual,
                    gain,
                )
            )
        return SignalBatch(snapshot.epoch_id, snapshot.sequence, tuple(signals), self.version)
