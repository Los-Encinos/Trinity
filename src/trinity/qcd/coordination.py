"""Classical, bounded, authorized coordination; no quantum states cross this API."""

from __future__ import annotations

import hashlib
import json
from collections import OrderedDict
from collections.abc import Mapping
from dataclasses import asdict, dataclass
from types import MappingProxyType


def canonical_bytes(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


@dataclass(frozen=True)
class ShareMessage:
    message_id: str
    sender: str
    recipient: str
    share_index: int
    value: int
    context_version: int
    nonce: str
    catalog_version: int
    created_at: int
    expires_at: int
    route: tuple[str, ...]

    def __post_init__(self) -> None:
        object.__setattr__(self, "route", tuple(self.route))
        if any(
            not isinstance(value, int)
            for value in (
                self.share_index,
                self.value,
                self.context_version,
                self.catalog_version,
                self.created_at,
                self.expires_at,
            )
        ):
            raise ValueError("Message values, clocks and versions must be integers")
        if any(
            not isinstance(value, str) or not value
            for value in (
                self.message_id,
                self.sender,
                self.recipient,
                self.nonce,
                *self.route,
            )
        ):
            raise ValueError("Message identities must be nonempty strings")
        if self.share_index not in (0, 1) or self.value not in (0, 1):
            raise ValueError("Only typed classical binary shares are supported")
        if not self.message_id or not self.nonce or self.created_at >= self.expires_at:
            raise ValueError("Invalid message identity, nonce, or lifetime")
        if self.context_version < 0 or self.catalog_version < 0:
            raise ValueError("Negative version")

    def serialize(self) -> bytes:
        return canonical_bytes(asdict(self))


@dataclass(frozen=True)
class CoordinationSnapshot:
    episode: int
    context_version: int
    catalog_version: int
    nonce: str
    mode: int | None
    source_ids: tuple[str, ...]
    ages: tuple[int, ...]
    digest: str


class ClassicalMediator:
    """Same information contract for regional H and the matched flat mediator.

    The flat control intentionally implements the same decision rule, limits and
    authorized host routes. Thus equality is a valid outcome, not a missing control.
    A 64-entry accepted-message ledger also constitutes the entire signal cache.
    Expiry is exclusive: a message is usable iff created_at <= episode < expires_at.
    """

    def __init__(
        self,
        *,
        regional: bool = True,
        memory: bool = True,
        capacity: int = 64,
        permissions: Mapping[str, int] | None = None,
        host_routes: Mapping[str, tuple[str, ...]] | None = None,
        registry: object | None = None,
    ) -> None:
        if capacity < 2:
            raise ValueError("Capacity must permit two shares")
        self.regional, self.memory, self.capacity = regional, memory, capacity
        self.registry = registry or coordination_geometry()
        self.permissions = dict(permissions or {"left": 0, "right": 1})
        self.host_routes = dict(
            host_routes
            or {
                s: self.registry.required_route(s, "coordinator") + ("coordinator",)
                for s in self.permissions
            }
        )
        self._entries: OrderedDict[str, ShareMessage] = OrderedDict()
        self._snapshot: CoordinationSnapshot | None = None
        self.episode = self.context_version = self.catalog_version = -1
        self.nonce = ""
        self.stats: dict[str, int] = {
            name: 0
            for name in (
                "received",
                "accepted",
                "duplicates",
                "collisions",
                "expired",
                "unauthorized",
                "stale",
                "future",
                "frozen",
                "evicted",
                "invalidated",
                "bytes_logical",
                "cache_hits",
                "missing_signal",
                "updates",
                "boundary_violations",
                "peak_entries",
            )
        }

    @property
    def entries(self) -> Mapping[str, ShareMessage]:
        return MappingProxyType(dict(self._entries))

    def reset(self) -> None:
        if self._snapshot is not None:
            raise RuntimeError("A frozen episode cannot change its memory")
        self.stats["invalidated"] += len(self._entries)
        self._entries.clear()

    def begin(self, episode: int, context_version: int, catalog_version: int, nonce: str) -> None:
        if episode <= self.episode:
            raise ValueError("Episodes must advance monotonically")
        self._snapshot = None
        self.episode, self.context_version = episode, context_version
        self.catalog_version, self.nonce = catalog_version, nonce
        old_count = len(self._entries)
        self._entries = OrderedDict(
            (key, msg)
            for key, msg in self._entries.items()
            if self.memory
            and msg.expires_at > episode
            and msg.context_version == context_version
            and msg.catalog_version == catalog_version
            and msg.nonce == nonce
            and msg.sender in self.permissions
        )
        self.stats["invalidated"] += old_count - len(self._entries)

    def revoke(self, sender: str) -> None:
        if self._snapshot is not None:
            raise RuntimeError("Revocation applies at the next episode boundary")
        self.permissions.pop(sender, None)
        removed = [key for key, msg in self._entries.items() if msg.sender == sender]
        for key in removed:
            del self._entries[key]
        self.stats["invalidated"] += len(removed)

    def receive(self, message: ShareMessage) -> str:
        self.stats["received"] += 1
        # Actual logical bytes on each explicit host/recipient link, not network traffic.
        self.stats["bytes_logical"] += len(message.serialize()) * len(message.route)
        reason = None
        if self._snapshot is not None:
            reason = "frozen"
        elif (
            self.permissions.get(message.sender) != message.share_index
            or message.recipient != "coordinator"
            or message.route != self.host_routes.get(message.sender)
        ):
            reason = "unauthorized"
        elif message.route[:-1] != self.registry.required_route(message.sender, "coordinator"):
            reason = "unauthorized"
        elif message.expires_at <= self.episode:
            reason = "expired"
        elif message.created_at > self.episode:
            reason = "future"
        elif (
            message.context_version != self.context_version
            or message.catalog_version != self.catalog_version
            or message.nonce != self.nonce
        ):
            reason = "stale"
        elif message.message_id in self._entries:
            reason = "duplicates" if self._entries[message.message_id] == message else "collisions"
        if reason:
            self.stats[reason] += 1
            return reason
        if len(self._entries) == self.capacity:
            self._entries.popitem(last=False)
            self.stats["evicted"] += 1
        self._entries[message.message_id] = message
        self.stats["accepted"] += 1
        self.stats["updates"] += 1
        self.stats["peak_entries"] = max(self.stats["peak_entries"], len(self._entries))
        return "accepted"

    def freeze(self) -> CoordinationSnapshot:
        if self._snapshot is not None:
            return self._snapshot
        latest = {
            msg.share_index: msg
            for msg in sorted(
                self._entries.values(), key=lambda item: (item.created_at, item.message_id)
            )
        }
        selected = tuple(latest[i] for i in (0, 1) if i in latest)
        mode = selected[0].value ^ selected[1].value if len(selected) == 2 else None
        if mode is None:
            self.stats["missing_signal"] += 1
        elif any(msg.created_at < self.episode for msg in selected):
            self.stats["cache_hits"] += 1
        payload = {
            "episode": self.episode,
            "context_version": self.context_version,
            "catalog_version": self.catalog_version,
            "nonce": self.nonce,
            "mode": mode,
            "source_ids": tuple(msg.message_id for msg in selected),
            "ages": tuple(self.episode - msg.created_at for msg in selected),
        }
        self._snapshot = CoordinationSnapshot(
            **payload, digest=hashlib.sha256(canonical_bytes(payload)).hexdigest()
        )
        return self._snapshot


class HCoordinator(ClassicalMediator):
    def __init__(self, **kwargs: object) -> None:
        super().__init__(regional=True, **kwargs)


class FlatMediator(ClassicalMediator):
    def __init__(self, **kwargs: object) -> None:
        super().__init__(regional=False, **kwargs)


def coordination_geometry(permuted: bool = False):
    """Certified same-Tier H with two interior sources behind their immediate hosts."""
    from .geometry import Module, Sphere, World, WorldRegistry, r1_child

    sign = -1 if permuted else 1
    left = Sphere("host:left", [-0.5 * sign, 0, 0], 1.0)
    right = Sphere("host:right", [0.5 * sign, 0, 0], 1.0)
    coordinator = r1_child(left, right, "coordinator", eta=0.5)
    spheres = (
        Sphere("root", [0, 0, 0], 3),
        left,
        right,
        coordinator,
        Sphere("left", left.center, 0.1),
        Sphere("right", right.center, 0.1),
    )
    modules = (
        Module("root", None, 0),
        Module("host:left", "base", 1),
        Module("host:right", "base", 1),
        Module("coordinator", "base", 1, generation=1, parents=("host:left", "host:right")),
        Module("left", "inside-left", 2),
        Module("right", "inside-right", 2),
    )
    return WorldRegistry(
        spheres,
        modules,
        (
            World("base", "root"),
            World("inside-left", "host:left"),
            World("inside-right", "host:right"),
        ),
    )
