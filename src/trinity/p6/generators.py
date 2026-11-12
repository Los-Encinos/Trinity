"""Versioned, split-addressed task generation; labels precede arm execution."""

from __future__ import annotations

from dataclasses import replace

import numpy as np

from trinity.qcd.audit import stable_seed

from . import FAMILIES, GENERATOR_VERSION, LAYOUTS
from .models import Event, Provider, Scenario

KINDS = ("locate", "authorize", "prepare", "pick", "carry", "release")
TEMPLATES = {
    "train": (0, 1, 2),
    "validation": (3, 4),
    "pilot": (5, 6),
    "confirmatory": (7, 8),
    "stress": (9, 10),
    "diagnostic": (11, 12),
}


def generate(
    split: str,
    family: str,
    world: int,
    scale: int,
    layout: str,
    *,
    master: int = 20261111,
    impossible: bool = False,
    no_locality: bool = False,
) -> Scenario:
    if split not in TEMPLATES or family not in FAMILIES or layout not in LAYOUTS:
        raise ValueError("unknown partition, family, or layout")
    if scale not in (16, 64, 256) or world < 0:
        raise ValueError("invalid scale or world")
    seed = stable_seed(GENERATOR_VERSION, split, family, world, master=master)
    rng = np.random.default_rng(stable_seed(seed, scale, layout))
    template = TEMPLATES[split][world % len(TEMPLATES[split])]
    providers = []
    for i in range(scale):
        if layout == "dispersed" and i >= 6:
            center, radius = tuple(rng.uniform(-12, 12, 3)), float(rng.uniform(1, 4))
        elif layout == "adversarial":
            center, radius = tuple(rng.uniform(-1, 1, 3)), 8.0
        else:
            center, radius = tuple(rng.uniform(-0.7, 0.7, 3)), 6.0
        providers.append(
            Provider(
                f"module:{i}",
                i,
                KINDS[i % 6],
                center,
                radius,
                f"host:{i % 3}",
                needs_preparation=(i % 6 == 3 and i >= 6),
                preference=int(rng.integers(0, 2)),
            )
        )
    events = []
    # Timing and target variation are prescribed by held-out template identities.
    shift = template % 2
    if family in ("F1", "F5"):
        events.append(Event(1 + shift, "before_observation", "context", value=1))
    if family in ("F2", "F5"):
        events.append(Event(2, "before_execution", "move", 3, (18.0, 0.0, 0.0)))
        events.append(Event(3 + shift, "before_observation", "rehost", 4, "host:2"))
    if family in ("F3", "F5"):
        events.append(Event(2, "before_execution", "revoke", 3))
        events.append(Event(3, "before_observation", "expire", 4))
        events.append(Event(4 + shift, "before_execution", "version", 5))
    if family in ("F4", "F5"):
        events.append(Event(2, "before_observation", "fail", 3))
    if family in ("F2", "F3", "F4", "F5"):
        # Keep one prepared alternative for every scale/layout, without giving it to a policy.
        providers[9] = replace(providers[9], center=(0.0, 0.0, 0.0), radius=6.0)
    if family in ("F3", "F5"):
        providers[10] = replace(providers[10], center=(0.0, 0.0, 0.0), radius=6.0)
        providers[11] = replace(providers[11], center=(0.0, 0.0, 0.0), radius=6.0)
    if impossible:
        providers = [replace(p, permission=False) if p.kind == "pick" else p for p in providers]
    unit = f"{split}:{family}:w{world:04d}"
    suffix = (":impossible" if impossible else "") + (":no-locality" if no_locality else "")
    return Scenario(
        f"{unit}:n{scale}:{layout}{suffix}",
        seed,
        unit,
        split,
        template,
        family,
        layout,
        scale,
        64 if scale == 16 else 256,
        tuple(providers),
        tuple(events),
        impossible=impossible,
        no_locality=no_locality,
    )


def scenarios(split: str, seeds: int, *, master: int = 20261111):
    scales = (256,) if split == "stress" else (16, 64)
    for family in FAMILIES:
        for world in range(seeds):
            for scale in scales:
                for layout in LAYOUTS:
                    yield generate(split, family, world, scale, layout, master=master)
