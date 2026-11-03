"""Optional experiments with explicit decisions; no physical quantum interpretation."""

import math
import random
from dataclasses import dataclass
from time import monotonic


@dataclass(frozen=True, slots=True)
class ResearchDecision:
    line: str
    decision: str
    evidence: str


def probabilities(candidates, field):
    if field.expires_at <= monotonic():
        return ()
    values = {s.work: s.relevance for s in field.signals}
    masses = tuple(max(0, values.get(c.key, 0)) for c in candidates)
    total = math.fsum(masses)
    if not total:
        return ()  # Caller uses the deterministic SID fallback, never divides by zero.
    return tuple((c.key, v / total) for c, v in zip(candidates, masses, strict=True))


def sample_candidate(candidates, field, *, seed):
    distribution = probabilities(candidates, field)
    if not distribution:
        return (
            min(candidates, key=lambda c: (c.estimated_seconds, c.key)).key if candidates else None
        )
    rng, total = random.Random(seed), 0.0
    draw = rng.random()
    for key, mass in distribution:
        total += mass
        if draw < total:
            return key
    return distribution[-1][0]


def smooth(previous, observed, weight=1.0):
    if not 0 < weight <= 1 or any(not math.isfinite(v) or v < 0 for v in (previous, observed)):
        raise ValueError("bounded nonnegative scalar smoothing contract required")
    return (1 - weight) * previous + weight * observed


def research_decisions():
    return (
        ResearchDecision(
            "CRC-P01/continuous",
            "defer",
            "Current profiles have finite region identities; no continuous-coordinate requirement.",
        ),
        ResearchDecision(
            "CRC-P11/probabilistic",
            "experimental",
            "Seeded eligible-only sampler available; adoption requires matched "
            "multi-seed end-to-end evaluation.",
        ),
        ResearchDecision(
            "CRC-P07/smoothing",
            "experimental",
            "Nonnegative bounded scalar filter available; lambda=1 remains default "
            "until a control-system benefit is measured.",
        ),
        ResearchDecision(
            "CRC-P10/propagation",
            "defer",
            "Event-driven field terminates without diffusion; no observed need "
            "justifies a recurrent propagation protocol.",
        ),
        ResearchDecision(
            "CRC-P12/complex",
            "defer",
            "No supplied scheduling problem requires phase; a future phase-sensitive "
            "case must beat an equivalent two-component real control.",
        ),
    )
