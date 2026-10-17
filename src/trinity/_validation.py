"""Convenciones numéricas del software; no son tolerancias experimentales."""

from numbers import Real

import numpy as np

ATOL = 1e-12
RTOL = 1e-12
ENTROPY_ATOL = 1e-10


def finite_real(value: Real, name: str) -> float:
    """Reject complex, boolean and nonfinite scalar parameters."""
    if isinstance(value, (bool, np.bool_)) or not isinstance(value, Real):
        raise ValueError(f"{name} must be a finite real number")
    result = float(value)
    if not np.isfinite(result):
        raise ValueError(f"{name} must be finite")
    return result


def identifiers(values, name: str) -> tuple[str, ...]:
    if isinstance(values, str):
        raise ValueError(f"{name} must be a sequence of identifiers")
    result = tuple(values)
    if not result or any(not isinstance(v, str) or not v.strip() for v in result):
        raise ValueError(f"{name} must contain nonempty string identifiers")
    if len(set(result)) != len(result):
        raise ValueError(f"{name} must not contain repeated identifiers")
    return result
