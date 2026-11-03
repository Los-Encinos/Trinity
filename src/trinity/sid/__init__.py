"""SID v0.1: explicit variable identity, fixed epochs and strict regional routes."""

from .compiler import CompiledPlan, compile_plan
from .engine import SidEngine
from .execution import LocalExecutor
from .groups import GroupSpec, evaluate_recurrence
from .guards import GuardSpec
from .model import (
    DemandState,
    Derivation,
    EpochSpec,
    SidPlan,
    SidResult,
    ValueRecord,
    ValueRef,
    VariableDefinition,
    VariableKey,
)
from .operators import Operator, OperatorRegistry, default_registry
from .routes import ExecutionBinding, Routes
from .snapshot import ExecutionSnapshot, ResourceSnapshot, WorkKey
from .store import SidStore
from .types import Domain, UnitSpec, ValueType

__all__ = [
    "CompiledPlan",
    "DemandState",
    "Derivation",
    "Domain",
    "EpochSpec",
    "ExecutionBinding",
    "Operator",
    "OperatorRegistry",
    "Routes",
    "SidEngine",
    "SidPlan",
    "SidResult",
    "SidStore",
    "UnitSpec",
    "ValueRecord",
    "ValueRef",
    "ValueType",
    "ExecutionSnapshot",
    "ResourceSnapshot",
    "WorkKey",
    "LocalExecutor",
    "GroupSpec",
    "GuardSpec",
    "evaluate_recurrence",
    "VariableDefinition",
    "VariableKey",
    "compile_plan",
    "default_registry",
]
