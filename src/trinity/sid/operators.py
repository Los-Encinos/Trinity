"""Versioned pure operators with independent result and dimensional validators."""

import math
from collections.abc import Callable
from dataclasses import dataclass
from types import MappingProxyType

from trinity.task_spec import ArithmeticOperators

from .types import UnitSpec, ValueType, canonical

MASS = UnitSpec((("M", 1),))
LENGTH = UnitSpec((("L", 1),))
VELOCITY = UnitSpec((("L", 1), ("T", -1)))
ACCELERATION = UnitSpec((("L", 1), ("T", -2)))
ENERGY = UnitSpec((("M", 1), ("L", 2), ("T", -2)))


@dataclass(frozen=True, slots=True)
class Operator:
    operator_id: str
    revision: int
    contract: Callable
    execute: Callable
    validate: Callable
    validator_id: str


class OperatorRegistry:
    def __init__(self, operators=()):
        entries = tuple(operators)
        self._operators = MappingProxyType({(o.operator_id, o.revision): o for o in entries})
        if len(entries) != len(self._operators):
            raise ValueError("duplicate operator revision")

    def get(self, operator_id, revision):
        try:
            return self._operators[operator_id, revision]
        except KeyError as error:
            raise ValueError("unknown operator revision") from error

    @property
    def entries(self):
        return tuple(self._operators.values())


def _same(inputs, outputs, parameters):
    if parameters or not inputs or len(outputs) != 1:
        raise ValueError("invalid scalar arity or parameters")
    if any(
        (v.value_type, v.unit) != (inputs[0].value_type, inputs[0].unit)
        for v in (*inputs, *outputs)
    ):
        raise ValueError("incompatible types or units; explicit conversion required")
    if inputs[0].value_type == ValueType.BOOLEAN:
        raise ValueError("arithmetic requires numeric scalars")


def _energy_contract(units):
    def check(inputs, outputs, parameters):
        if (
            parameters
            or len(inputs) != len(units)
            or len(outputs) != 1
            or tuple(v.unit for v in inputs) != units
            or outputs[0].unit != ENERGY
            or any(v.value_type != ValueType.FLOAT64 for v in (*inputs, *outputs))
        ):
            raise ValueError("energy arity, type or unit mismatch")

    return check


def _equal(reference):
    # Exact finite scalar representation, including bool/int and signed zero.
    return lambda values, results, parameters: canonical(results) == canonical(reference(values))


def _kinetic_reference(values):
    m, v = values
    return (m * (v * v) / 2.0,)


def _potential_reference(values):
    m, g, h = values
    return (math.prod((m, g, h)),)


def default_registry():
    def integer_contract(inputs, outputs, parameters):
        _same(inputs, outputs, parameters)
        if inputs[0].value_type != ValueType.INTEGER:
            raise ValueError("integer adapter requires integers")

    def product_contract(inputs, outputs, parameters):
        if parameters or not inputs or len(outputs) != 1:
            raise ValueError("invalid product arity")
        unit = UnitSpec()
        for v in inputs:
            unit = unit * v.unit
        if unit != outputs[0].unit or any(
            v.value_type != ValueType.INTEGER for v in (*inputs, *outputs)
        ):
            raise ValueError("product type or units")

    def lt_contract(inputs, outputs, parameters):
        if (
            parameters
            or len(inputs) != 2
            or len(outputs) != 1
            or inputs[0].value_type != ValueType.INTEGER
            or inputs[1].value_type != ValueType.INTEGER
            or inputs[0].unit != inputs[1].unit
            or outputs[0].value_type != ValueType.BOOLEAN
            or outputs[0].unit != UnitSpec()
        ):
            raise ValueError("invalid comparison")

    arithmetic = ArithmeticOperators()
    entries = []
    for name, contract, reference in (
        ("sum", integer_contract, lambda v: (sum(v),)),
        ("product", product_contract, lambda v: (math.prod(v),)),
        ("lt", lt_contract, lambda v: (v[0] < v[1],)),
    ):
        entries.append(
            Operator(
                name,
                1,
                contract,
                lambda v, p, n=name: (arithmetic.evaluate(n + "@1", v),),
                _equal(reference),
                "sid-independent-" + name + "-v1",
            )
        )
    entries.extend(
        (
            Operator(
                "kinetic",
                1,
                _energy_contract((MASS, VELOCITY)),
                lambda v, p: (0.5 * v[0] * v[1] ** 2,),
                _equal(_kinetic_reference),
                "energy-kinetic-v1",
            ),
            Operator(
                "potential",
                1,
                _energy_contract((MASS, ACCELERATION, LENGTH)),
                lambda v, p: (v[0] * v[1] * v[2],),
                _equal(_potential_reference),
                "energy-potential-v1",
            ),
            Operator(
                "sum-energy",
                1,
                _energy_contract((ENERGY, ENERGY)),
                lambda v, p: (v[0] + v[1],),
                _equal(lambda v: (sum(v),)),
                "energy-sum-v1",
            ),
        )
    )
    return OperatorRegistry(entries)
