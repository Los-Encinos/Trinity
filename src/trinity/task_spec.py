"""Versioned arithmetic contracts, immutable payloads and independent certificates.

There is deliberately no expected-answer field in TaskSpec. Geometry is classical;
none of these types changes the quantum register or claims learned decomposition.
"""

import hashlib
import json
import math
from dataclasses import asdict, dataclass
from typing import Literal


@dataclass(frozen=True, slots=True)
class ExecutionBudget:
    max_modules: int = 1024
    max_tier: int = 100
    max_pending: int = 1024

    def __post_init__(self):
        if any(type(v) is not int or v < 1 for v in asdict(self).values()):
            raise ValueError("positive integer budgets required")


@dataclass(frozen=True, slots=True)
class Dependency:
    operation_id: str


@dataclass(frozen=True, slots=True)
class Operation:
    id: str
    operator: str
    inputs: tuple[int | Dependency, ...]
    world_id: str | None = None


@dataclass(frozen=True, slots=True)
class TaskSpec:
    id: str
    operations: tuple[Operation, ...]
    output_id: str
    output_type: Literal["integer", "boolean"]
    revision: int = 0
    timeout: float = 5.0
    budget: ExecutionBudget = ExecutionBudget()
    validation: str = "exact-arithmetic-v1"
    retry_of: str | None = None

    def __post_init__(self):
        if (
            not isinstance(self.id, str)
            or not self.id.strip()
            or type(self.revision) is not int
            or self.revision < 0
            or isinstance(self.timeout, bool)
            or not math.isfinite(self.timeout)
            or self.timeout <= 0
            or self.output_type not in {"integer", "boolean"}
            or self.validation != "exact-arithmetic-v1"
            or not isinstance(self.budget, ExecutionBudget)
            or (
                self.retry_of is not None
                and (
                    not isinstance(self.retry_of, str)
                    or not self.retry_of.strip()
                    or self.retry_of == self.id
                )
            )
        ):
            raise ValueError("invalid task contract")
        if not isinstance(self.operations, tuple) or not self.operations:
            raise ValueError("immutable nonempty operation tuple required")
        ids = [op.id for op in self.operations]
        if any(not isinstance(i, str) or not i.strip() for i in ids) or len(set(ids)) != len(ids):
            raise ValueError("unique nonempty operation ids required")
        if self.output_id not in ids:
            raise ValueError("missing output operation")
        graph = {}
        for op in self.operations:
            if op.operator not in {"sum@1", "product@1", "lt@1"}:
                raise ValueError("unknown operator version")
            if not isinstance(op.inputs, tuple) or not op.inputs:
                raise ValueError("immutable nonempty operands required")
            if op.operator == "lt@1" and len(op.inputs) != 2:
                raise ValueError("lt requires two integer operands")
            if any(type(x) is not int and not isinstance(x, Dependency) for x in op.inputs):
                raise ValueError("operands must be integers or dependencies")
            deps = {x.operation_id for x in op.inputs if isinstance(x, Dependency)}
            if not deps <= set(ids):
                raise ValueError("unknown dependency")
            graph[op.id] = deps
        resolved = set()
        while len(resolved) < len(ids):
            ready = {i for i, deps in graph.items() if i not in resolved and deps <= resolved}
            if not ready:
                raise ValueError("cyclic dependencies")
            resolved.update(ready)
        needed, todo = set(), [self.output_id]
        while todo:
            current = todo.pop()
            if current not in needed:
                needed.add(current)
                todo.extend(graph[current])
        if needed != set(ids):
            raise ValueError("operations must contribute to the requested output")


@dataclass(frozen=True, slots=True)
class Certificate:
    operation_id: str
    operator: str
    inputs: tuple[int, ...]
    dependencies: tuple[str, ...]
    value: int | bool
    revision: int
    task_id: str

    @property
    def digest(self):
        raw = json.dumps(asdict(self), sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(raw.encode()).hexdigest()


class ArithmeticOperators:
    """Execution implementation; fault-injection/customization does not alter the verifier."""

    def evaluate(self, operator, values):
        if not values or any(type(v) is not int for v in values):
            raise ValueError("exact integer operands required")
        if operator == "sum@1":
            result = 0
            for value in values:
                result += value
            return result
        if operator == "product@1":
            result = 1
            for value in values:
                result *= value
            return result
        if operator == "lt@1" and len(values) == 2:
            return values[0] < values[1]
        raise ValueError("unsupported operator or arity")


class ArithmeticVerifier:
    """Recompute exact local statements, independent of the execution operator."""

    def verify(self, certificate, operation, values, dependencies, revision, task_id=None):
        if (
            not isinstance(certificate, Certificate)
            or certificate.operation_id != operation.id
            or certificate.operator != operation.operator
            or certificate.inputs != values
            or certificate.dependencies != dependencies
            or certificate.revision != revision
            or (task_id is not None and certificate.task_id != task_id)
            or not values
            or any(type(v) is not int for v in values)
        ):
            return False
        if operation.operator == "sum@1":
            reference = sum(values)
        elif operation.operator == "product@1":
            reference = math.prod(values)
        elif operation.operator == "lt@1" and len(values) == 2:
            reference = values[0] < values[1]
        else:
            return False
        return type(certificate.value) is type(reference) and certificate.value == reference


@dataclass(frozen=True, slots=True)
class Assignment:
    operation_id: str
    slot: int
    value: int


@dataclass(frozen=True, slots=True)
class WorkRequest:
    operation_id: str


@dataclass(frozen=True, slots=True)
class Contribution:
    operation_id: str
    slot: int
    value: int


@dataclass(frozen=True, slots=True)
class CertifiedResult:
    operation_id: str
    certificate: Certificate
    route: str


@dataclass(frozen=True, slots=True)
class Progress:
    operation_id: str
    state: str


@dataclass(frozen=True, slots=True)
class ResourceRequest:
    operation_id: str


@dataclass(frozen=True, slots=True)
class Unsubscribe:
    operation_id: str


@dataclass(frozen=True, slots=True)
class Error:
    reason: str
    operation_id: str = ""
    fatal: bool = True


@dataclass(frozen=True, slots=True)
class Cancel:
    reason: str
    operation_id: str = ""
    fatal: bool = True


PAYLOADS = {
    "TASK_ASSIGN": Assignment,
    "WORK_REQUEST": WorkRequest,
    "CONTRIBUTION": Contribution,
    "REGIONAL_RESULT": CertifiedResult,
    "LOCAL_RESULT": CertifiedResult,
    "WORLD_RESULT": CertifiedResult,
    "PROGRESS": Progress,
    "RESOURCE_REQUEST": ResourceRequest,
    "UNSUBSCRIBE": Unsubscribe,
    "ERROR": Error,
    "CANCEL": Cancel,
}


@dataclass(frozen=True, slots=True)
class MessageV2:
    message_id: str
    task_id: str
    world_id: str
    sender_id: str
    receiver_id: str
    kind: str
    payload: (
        Assignment
        | WorkRequest
        | Contribution
        | CertifiedResult
        | Progress
        | ResourceRequest
        | Unsubscribe
        | Error
        | Cancel
    )
    created_at: int
    correlation_id: str
    revision: int = 0


@dataclass(frozen=True, slots=True)
class TaskResult:
    task_id: str
    producer_id: str
    value: int | bool | None
    status: str
    validation: str
    dependencies: tuple[str, ...]
    revision: int
    certificate: Certificate | None = None
