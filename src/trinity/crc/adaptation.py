"""Evidence-gated proposals; only an immediate envelope can commit growth."""

from dataclasses import dataclass
from inspect import isawaitable, iscoroutine

from trinity.sid.types import digest
from trinity.structure import verify_structure

from .model import nonnegative


@dataclass(frozen=True, slots=True)
class AdaptationEstimate:
    region_id: str
    profile: str
    checkpoint: int
    saving_seconds: float
    create_seconds: float
    transfer_seconds: float
    maintain_seconds: float
    validation_id: str
    effect: str

    def __post_init__(self):
        for value in (
            self.saving_seconds,
            self.create_seconds,
            self.transfer_seconds,
            self.maintain_seconds,
        ):
            nonnegative(value)
        if type(self.checkpoint) is not int or self.checkpoint < 0:
            raise ValueError("nonnegative adaptation checkpoint required")
        if self.effect not in {"capacity", "resolution", "method"}:
            raise ValueError("explicit operational adaptation effect required")

    @property
    def net_seconds(self):
        return (
            self.saving_seconds
            - self.create_seconds
            - self.transfer_seconds
            - self.maintain_seconds
        )


@dataclass(frozen=True, slots=True)
class AdaptationRequest:
    estimate: AdaptationEstimate
    world_id: str
    parents: tuple[str, ...]
    child_id: str
    authority_id: str
    candidate: object = None

    def __post_init__(self):
        object.__setattr__(self, "parents", tuple(sorted(self.parents)))
        if len(self.parents) < 2 or len(set(self.parents)) != len(self.parents):
            raise ValueError("distinct authorized parents required")


class AdaptationController:
    def __init__(self, *, validations=()):
        # Validation identifiers must come from a separate pilot/cost calibration.
        self.validations = frozenset(validations)
        self.previous, self.last_commit = {}, {}
        self.committed_checkpoints = set()
        self.proposals = {}

    def propose(self, snapshot, field, requests):
        if snapshot.state not in {"RUNNING", "WAITING"} or field.scope != snapshot.epoch_id:
            return None
        candidates = []
        for request in requests:
            estimate = request.estimate
            identity = (snapshot.epoch_id, estimate.region_id, estimate.profile)
            previous = self.previous.get(identity)
            if previous is not None and estimate.checkpoint <= previous.checkpoint:
                continue
            self.previous[identity] = estimate
            if (
                estimate.validation_id not in self.validations
                or estimate.net_seconds <= 0
                or previous is None
                or previous.checkpoint != estimate.checkpoint - 1
                or previous.net_seconds <= 0
                or previous.validation_id != estimate.validation_id
                or previous.effect != estimate.effect
                or estimate.checkpoint - self.last_commit.get(identity, -3) <= 2
                or (snapshot.epoch_id, estimate.checkpoint) in self.committed_checkpoints
            ):
                continue
            candidates.append(request)
        chosen = (
            min(candidates, key=lambda r: (-r.estimate.net_seconds, r.estimate.region_id))
            if candidates
            else None
        )
        if chosen is not None:
            self.proposals[digest(chosen)] = (snapshot.epoch_id, snapshot.plan_digest)
        return chosen

    async def apply(
        self,
        request,
        *,
        snapshot,
        growth,
        authorizer_id,
        activate=None,
        validate=None,
        rollback_activation=None,
    ):
        e = request.estimate
        identity = (snapshot.epoch_id, e.region_id, e.profile)
        if (
            snapshot.state not in {"RUNNING", "WAITING"}
            or e.validation_id not in self.validations
            or self.previous.get(identity) != e
            or e.net_seconds <= 0
            or e.checkpoint - self.last_commit.get(identity, -3) <= 2
            or (snapshot.epoch_id, e.checkpoint) in self.committed_checkpoints
            or self.proposals.get(digest(request)) != (snapshot.epoch_id, snapshot.plan_digest)
        ):
            raise ValueError("obsolete or unvalidated adaptation")
        if authorizer_id != request.authority_id:
            raise PermissionError("adaptation authority mismatch")
        if activate is None:
            raise ValueError("adaptation needs an explicit operational activation callback")
        if validate is None or rollback_activation is None:
            raise ValueError("adaptation needs live epoch validation and activation rollback")
        # Serialize proposal and rollback with the existing growth transaction lock.
        async with growth._lock:
            validate()
            before = growth.registry.state
            intents, reservations = dict(growth._intents), dict(growth._in_use)
            try:
                module = growth._request(
                    request.world_id,
                    request.parents,
                    purpose="crc:" + digest((e.region_id, e.profile, e.effect)),
                    child_id=request.child_id,
                    authorizer_id=authorizer_id,
                    candidate=request.candidate,
                )
                if not verify_structure(growth.registry.state, previous=before).passed:
                    raise ValueError("adaptation violated geometry")
                if activate is not None:
                    activation = activate(module.id)
                    if isawaitable(activation):
                        if iscoroutine(activation):
                            activation.close()
                        raise ValueError("activation transaction must be synchronous")
            except BaseException:
                growth.registry._state = before
                growth._intents, growth._in_use = intents, reservations
                rollback_activation()
                raise
            self.last_commit[identity] = e.checkpoint
            self.committed_checkpoints.add((snapshot.epoch_id, e.checkpoint))
            self.proposals.pop(digest(request), None)
            return module
