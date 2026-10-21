"""Shared deterministic checks and JSON encoding; implementation conventions."""

import numpy as np

from ._validation import ATOL, RTOL


def json_value(value):
    """Encode complex arrays losslessly as real/imaginary lists, never round them."""
    if isinstance(value, np.ndarray):
        if np.iscomplexobj(value):
            return {
                "real": json_value(value.real.tolist()),
                "imag": json_value(value.imag.tolist()),
            }
        return json_value(value.tolist())
    if isinstance(value, np.generic):
        return json_value(value.item())
    if isinstance(value, complex):
        return {"real": json_value(value.real), "imag": json_value(value.imag)}
    if isinstance(value, dict):
        return {str(k): json_value(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [json_value(v) for v in value]
    if isinstance(value, float) and not np.isfinite(value):
        return str(value)
    return value


class _Checks:
    def __init__(self):
        self.items = []

    def close(self, name, actual, expected, *, atol=ATOL, rtol=RTOL):
        actual_array, expected_array = np.asarray(actual), np.asarray(expected)
        compatible = actual_array.shape == expected_array.shape
        finite = bool(np.all(np.isfinite(actual_array)) and np.all(np.isfinite(expected_array)))
        error = None
        if compatible and finite:
            error = float(np.max(np.abs(actual_array - expected_array)))
        passed = (
            compatible
            and finite
            and bool(np.allclose(actual_array, expected_array, atol=atol, rtol=rtol))
        )
        self.items.append(
            {
                "name": name,
                "passed": passed,
                "comparison": "allclose",
                "actual": json_value(actual),
                "expected": json_value(expected),
                "atol": atol,
                "rtol": rtol,
                "max_abs_error": error,
            }
        )

    def equal(self, name, actual, expected):
        self.items.append(
            {
                "name": name,
                "passed": actual == expected,
                "comparison": "equal",
                "actual": actual,
                "expected": expected,
            }
        )

    def bound(self, name, actual, limit, *, lower=False):
        passed = np.isfinite(actual) and (actual >= limit if lower else actual < limit)
        self.items.append(
            {
                "name": name,
                "passed": bool(passed),
                "comparison": ">=" if lower else "<",
                "actual": float(actual),
                "limit": limit,
            }
        )
