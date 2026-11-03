"""Immutable finite scalar contracts and versioned canonical representation."""

import hashlib
import json
import math
from dataclasses import dataclass, fields, is_dataclass
from enum import StrEnum
from fractions import Fraction
from functools import lru_cache

CODEC = "sid-scalar-json-v1"
ARRAY_CODEC = "sid-float64-array-v2"


class ValueType(StrEnum):
    INTEGER = "integer"
    BOOLEAN = "boolean"
    FLOAT64 = "float64"
    FLOAT64_ARRAY = "float64_array_v2"


@dataclass(frozen=True, slots=True)
class UnitSpec:
    dimensions: tuple[tuple[str, int], ...] = ()
    numerator: int = 1
    denominator: int = 1

    def __post_init__(self):
        if type(self.numerator) is not int or type(self.denominator) is not int:
            raise ValueError("rational unit scale required")
        if self.numerator <= 0 or self.denominator <= 0:
            raise ValueError("positive unit scale required; affine units unsupported")
        dimensions = tuple(tuple(pair) for pair in self.dimensions)
        if any(not n or type(e) is not int for n, e in dimensions):
            raise ValueError("invalid dimensional exponent")
        if len({n for n, _ in dimensions}) != len(dimensions):
            raise ValueError("duplicate dimensions")
        object.__setattr__(self, "dimensions", tuple(sorted((n, e) for n, e in dimensions if e)))
        scale = Fraction(self.numerator, self.denominator)
        object.__setattr__(self, "numerator", scale.numerator)
        object.__setattr__(self, "denominator", scale.denominator)

    def __mul__(self, other):
        powers = dict(self.dimensions)
        for name, exponent in other.dimensions:
            powers[name] = powers.get(name, 0) + exponent
        return UnitSpec(
            tuple(powers.items()),
            self.numerator * other.numerator,
            self.denominator * other.denominator,
        )


@dataclass(frozen=True, slots=True)
class Domain:
    minimum: int | float | None = None
    maximum: int | float | None = None
    positive: bool = False

    def __post_init__(self):
        if type(self.positive) is not bool:
            raise ValueError("boolean positivity constraint required")
        if any(
            v is not None and (type(v) not in (int, float) or not math.isfinite(v))
            for v in (self.minimum, self.maximum)
        ):
            raise ValueError("finite domain bounds required")
        if self.minimum is not None and self.maximum is not None and self.minimum > self.maximum:
            raise ValueError("empty domain")


DEFAULT_DOMAIN = Domain()


def validate_scalar(value, value_type, domain=DEFAULT_DOMAIN):
    expected = {ValueType.INTEGER: int, ValueType.BOOLEAN: bool, ValueType.FLOAT64: float}
    if value_type not in expected or type(value) is not expected[value_type]:
        raise ValueError("scalar type mismatch")
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError("nonfinite float64")
    if (
        (domain.positive and value <= 0)
        or (domain.minimum is not None and value < domain.minimum)
        or (domain.maximum is not None and value > domain.maximum)
    ):
        raise ValueError("scalar outside domain")
    return value


@lru_cache(maxsize=4096)
def _reference_fields(item):
    # Bounded cache only for small, frozen reference/type contracts. Never cache
    # arbitrary user values, records, numerical arrays or mutable containers.
    return {f.name: _plain(getattr(item, f.name)) for f in fields(item)}


def _plain(item):
    if is_dataclass(item):
        if type(item).__module__ in {"trinity.sid.model", "trinity.sid.types"} and type(
            item
        ).__name__ in {"VariableKey", "ValueRef", "UnitSpec", "Domain", "VariableDefinition"}:
            return _reference_fields(item)
        return {f.name: _plain(getattr(item, f.name)) for f in fields(item)}
    if isinstance(item, tuple):
        return tuple(_plain(v) for v in item)
    if isinstance(item, list):
        return [_plain(v) for v in item]
    if isinstance(item, dict):
        return {_plain(k): _plain(v) for k, v in item.items()}
    return item


def canonical(value):

    def convert(item):
        if is_dataclass(item):
            return {"$type": type(item).__name__, **_plain(item)}
        if isinstance(item, bytes):
            return {"$codec": ARRAY_CODEC, "$bytes": item.hex()}
        raise TypeError(f"unsupported canonical value: {type(item).__name__}")

    return json.dumps(
        value,
        default=convert,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
        allow_nan=False,
    )


def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def validate_value(value, value_type, domain=DEFAULT_DOMAIN):
    if value_type != ValueType.FLOAT64_ARRAY:
        return validate_scalar(value, value_type, domain)
    from trinity.poisson_spec import NumericArray

    if not isinstance(value, NumericArray):
        raise ValueError("immutable NumericArray v2 required")
    array = value.array()
    if (
        (domain.positive and (array <= 0).any())
        or (domain.minimum is not None and (array < domain.minimum).any())
        or (domain.maximum is not None and (array > domain.maximum).any())
    ):
        raise ValueError("array outside domain")
    return value
