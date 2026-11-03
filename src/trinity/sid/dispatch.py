"""Single-loop global admission. Reservation and revalidation never yield."""

import asyncio
from dataclasses import dataclass

from .snapshot import Candidate, ResourceSnapshot


@dataclass(slots=True)
class _Request:
    candidate: Candidate
    validate: object
    future: asyncio.Future


class Lease:
    def __init__(self, dispatcher, key):
        self.dispatcher, self.key, self.released = dispatcher, key, False

    def release(self):
        if not self.released:
            self.released = True
            self.dispatcher.active.discard(self.key)
            self.dispatcher.schedule()


class Dispatcher:
    def __init__(self, capacity, *, rank=None, record=None, max_pending=1024):
        if type(capacity) is not int or capacity < 1:
            raise ValueError("positive integer compute capacity required")
        if type(max_pending) is not int or max_pending < 1:
            raise ValueError("positive admission queue budget required")
        self.capacity, self.rank, self.record = capacity, rank, record
        self.max_pending = max_pending
        self.queue, self.active = {}, set()
        self.sequence = self.dispatches = self.peak = 0
        self._scheduled = False

    def snapshot(self):
        return ResourceSnapshot(self.capacity, len(self.active), len(self.queue))

    async def dispatch(self, key, cost, deadline, validate):
        if key in self.queue or key in self.active:
            raise ValueError("duplicate admission identity")
        if len(self.queue) >= self.max_pending:
            raise ValueError("BUDGET: admission queue exhausted")
        self.sequence += 1
        future = asyncio.get_running_loop().create_future()
        self.queue[key] = _Request(Candidate(key, cost, deadline, self.sequence), validate, future)
        self.schedule()
        try:
            return await asyncio.shield(future)
        except BaseException:
            self.queue.pop(key, None)
            if future.done() and not future.cancelled() and future.exception() is None:
                future.result().release()
            else:
                future.cancel()
            self.schedule()
            raise

    def schedule(self):
        if not self._scheduled:
            self._scheduled = True
            asyncio.get_running_loop().call_soon(self._drain)

    def _drain(self):
        self._scheduled = False
        while self.queue and len(self.active) < self.capacity:
            candidates = tuple(r.candidate for r in self.queue.values())
            ordered = sorted(candidates, key=lambda c: (c.estimated_seconds, c.key))
            reason = "sid"
            try:
                if self.rank is not None:
                    proposal = self.rank(candidates, self.snapshot())
                    keys = proposal.tasks
                    if (
                        not keys
                        or len(set(keys)) != len(keys)
                        or any(k not in self.queue for k in keys)
                    ):
                        raise ValueError("policy proposed noncandidate or duplicate work")
                    ordered = [self.queue[k].candidate for k in keys]
                    reason = proposal.reason
            except Exception as error:
                reason = "fallback:" + type(error).__name__
            # A fixed service slot, independent of unbounded score magnitudes.
            chosen = (
                min(candidates, key=lambda c: c.age)
                if (self.dispatches + 1) % 8 == 0
                else ordered[0]
            )
            request = self.queue.pop(chosen.key)
            try:
                request.validate()
            except Exception as error:
                request.future.set_exception(error)
                continue
            self.active.add(chosen.key)
            self.peak = max(self.peak, len(self.active))
            self.dispatches += 1
            request.future.set_result(Lease(self, chosen.key))
            if self.record:
                self.record("DISPATCH", work=chosen.key, reason=reason, resources=self.snapshot())
