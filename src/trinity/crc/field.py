"""Event-driven, scope-isolated conservative field. No autonomous feedback loop."""

import math
from time import monotonic

from .model import FieldSnapshot


class RelevanceField:
    def __init__(self, *, max_scopes=10000, ttl_seconds=5.0):
        if not 0 < ttl_seconds < float("inf"):
            raise ValueError("finite positive observation lifetime required")
        if type(max_scopes) is not int or max_scopes < 1:
            raise ValueError("positive scope budget required")
        self.snapshots = {}
        self.max_scopes = max_scopes
        self.ttl_seconds = ttl_seconds

    def update(self, signal_batch, mapping):
        previous = self.snapshots.get(signal_batch.scope)
        if previous is not None and signal_batch.sequence <= previous.sequence:
            if signal_batch.sequence == previous.sequence and (
                previous.mapping_version != mapping.version
                or previous.signals != signal_batch.signals
            ):
                raise ValueError("observation sequence collision")
            return previous
        if previous is None and len(self.snapshots) >= self.max_scopes:
            raise ValueError("CRC scope history budget exhausted")
        rows = dict(mapping.assignments)
        masses = {region: [] for region in mapping.regions}
        for signal in signal_batch.signals:
            if signal.work not in rows:
                raise ValueError("unmapped signal")
            for region, weight in rows[signal.work]:
                masses[region].append(weight * signal.relevance)
        values = tuple((region, math.fsum(parts)) for region, parts in sorted(masses.items()))
        total = math.fsum(s.relevance for s in signal_batch.signals)
        if not math.isclose(math.fsum(v for _, v in values), total, rel_tol=1e-12, abs_tol=1e-12):
            raise ValueError("nonconservative relevance field")
        result = FieldSnapshot(
            signal_batch.scope,
            signal_batch.sequence,
            mapping.version,
            signal_batch.estimator,
            signal_batch.signals,
            values,
            monotonic() + self.ttl_seconds,
        )
        self.snapshots[signal_batch.scope] = result
        return result
