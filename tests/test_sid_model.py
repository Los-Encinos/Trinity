from dataclasses import FrozenInstanceError

import pytest

from trinity.sid import Derivation, Domain, UnitSpec, ValueType, VariableKey
from trinity.sid.types import validate_scalar


def test_identity_and_deep_immutability():
    a, b = VariableKey("w", "a", "x"), VariableKey("w", "b", "x")
    assert a != b
    inputs = [a]
    d = Derivation("op", "sum", inputs, [b])
    inputs.clear()
    assert d.inputs == (a,)
    with pytest.raises(FrozenInstanceError):
        d.inputs = ()
    assert UnitSpec((("T", 0), ("L", 1)), 2, 4) == UnitSpec((("L", 1),), 1, 2)


@pytest.mark.parametrize(
    "value,kind,domain",
    [
        (True, ValueType.INTEGER, Domain()),
        (1, ValueType.FLOAT64, Domain()),
        (float("nan"), ValueType.FLOAT64, Domain()),
        (float("inf"), ValueType.FLOAT64, Domain()),
        (0.0, ValueType.FLOAT64, Domain(positive=True)),
    ],
)
def test_invalid_values(value, kind, domain):
    with pytest.raises(ValueError):
        validate_scalar(value, kind, domain)


def test_bad_units_and_domains():
    with pytest.raises(ValueError):
        UnitSpec((("L", 1), ("L", 2)))
    with pytest.raises(ValueError):
        UnitSpec(numerator=0)
    with pytest.raises(ValueError):
        Domain(minimum=3, maximum=2)
