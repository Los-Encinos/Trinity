"""Versioned SID envelopes preserving the eleven Trinity transport names."""

from dataclasses import dataclass
from enum import StrEnum

from trinity.task_spec import PAYLOADS

from .model import ValueRef


class WaitReason(StrEnum):
    BLOCKED_ROUTE = "BLOCKED_ROUTE"
    SUSPENDED_RELATION = "SUSPENDED_RELATION"
    MISSING_INPUT = "MISSING_INPUT"
    DEADLINE = "DEADLINE"
    BUDGET = "BUDGET"


class RejectReason(StrEnum):
    CONTEXT = "CONTEXT"
    PERMISSION = "PERMISSION"
    OBSOLETE_ATTEMPT = "OBSOLETE_ATTEMPT"
    CONFLICT = "CONFLICT"


@dataclass(frozen=True, slots=True)
class SidPayload:
    operation_id: str = ""
    attempt_id: str = ""
    refs: tuple[ValueRef, ...] = ()
    values: tuple[int | float | bool, ...] = ()
    reason: str = ""

    def __post_init__(self):
        object.__setattr__(self, "refs", tuple(self.refs))
        object.__setattr__(self, "values", tuple(self.values))
        if any(type(v) not in (int, float, bool) for v in self.values):
            from trinity.poisson_spec import NumericArray

            if any(
                type(v) not in (int, float, bool) and not isinstance(v, NumericArray)
                for v in self.values
            ):
                raise ValueError("immutable typed SID payload required")


@dataclass(frozen=True, slots=True)
class SidMessage:
    message_id: str
    epoch_id: str
    plan_digest: str
    sender_id: str
    receiver_id: str
    world_id: str
    task_id: str
    kind: str
    payload: SidPayload
    schema_revision: int = 1

    def __post_init__(self):
        if (
            not self.message_id
            or self.kind not in PAYLOADS
            or self.schema_revision not in (1, 2)
            or not isinstance(self.payload, SidPayload)
        ):
            raise ValueError("invalid SID envelope")
        if self.schema_revision == 1 and any(
            type(v) not in (int, float, bool) for v in self.payload.values
        ):
            raise ValueError("numeric arrays require SID schema revision 2")
