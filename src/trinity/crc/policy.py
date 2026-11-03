"""Policies propose ordering only; the dispatcher retains admission authority."""

from time import monotonic

from trinity.sid.snapshot import DispatchProposal


class CRCPlanner:
    def __init__(self, *, mode="crc", context_weight=1.0):
        if mode not in {"sid", "fifo", "adaptive", "crc", "graph"}:
            raise ValueError("unknown selection policy")
        if not 0 <= context_weight < float("inf"):
            raise ValueError("finite nonnegative context weight required")
        self.mode, self.context_weight = mode, context_weight
        self.affinities = {}

    def rank(self, eligible_tasks, field, resources, *, mapping=None):
        eligible_tasks = tuple(eligible_tasks)
        signals = {s.work: s for s in field.signals} if field else {}
        fallback = (
            field is None
            or field.expires_at <= monotonic()
            or field.total <= 0
            or any(c.key not in signals for c in eligible_tasks)
        )
        mode = "sid" if fallback and self.mode not in {"sid", "fifo"} else self.mode
        rows = dict(mapping.assignments) if mapping else {}
        masses = dict(field.masses) if field else {}
        graph_context = {}
        if mode == "graph":
            import numpy as np
            from scipy.sparse import csr_matrix

            version = mapping.version
            if version not in self.affinities:
                if len(self.affinities) >= 16:
                    self.affinities.clear()
                keys = tuple(rows)
                regions = {r: i for i, r in enumerate(mapping.regions)}
                indices = [(regions[r], j, w) for j, k in enumerate(keys) for r, w in rows[k]]
                kernel = csr_matrix(
                    (
                        [w for _, _, w in indices],
                        ([i for i, _, _ in indices], [j for _, j, _ in indices]),
                    ),
                    shape=(len(regions), len(keys)),
                )
                affinity = (kernel.T @ kernel).tocsr()
                affinity.setdiag(0)
                affinity.eliminate_zeros()
                self.affinities[version] = (keys, affinity)
            keys, affinity = self.affinities[version]
            context = affinity @ np.array(
                [signals[k].relevance if k in signals else 0.0 for k in keys]
            )
            graph_context = dict(zip(keys, context, strict=True))

        def priority(candidate):
            if mode == "fifo":
                return (candidate.age,)
            if mode == "sid":
                return candidate.estimated_seconds, candidate.key
            signal = signals[candidate.key]
            context = 0.0
            if mode in {"crc", "graph"}:
                if mode == "graph":
                    context = float(graph_context[candidate.key])
                else:
                    context = sum(
                        w * (masses[r] - w * signal.relevance) for r, w in rows[candidate.key]
                    )
            score = (signal.relevance + self.context_weight * max(0, context)) / max(
                signal.cost_seconds, 1e-9
            )
            return -score, candidate.deadline, candidate.key

        tasks = tuple(c.key for c in sorted(eligible_tasks, key=priority))
        return DispatchProposal(
            tasks, "fallback:empty_field" if fallback and mode == "sid" else mode
        )

    @staticmethod
    def fresh(candidate, snapshot):
        return candidate.deadline > monotonic() and snapshot.state in {"RUNNING", "WAITING"}
