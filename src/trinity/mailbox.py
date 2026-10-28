"""Policy-free mailbox delivery shared by the local engine profiles."""

import asyncio


async def serve(receiver, queue, handler, delivered, released):
    """A synchronous handler owns admission; callbacks own policy and accounting."""
    while True:
        message, acknowledgement = await queue.get()
        try:
            try:
                decision = handler(receiver, message)
            except Exception as error:
                decision = f"rejected: {type(error).__name__}: {error}"
            delivered(message, decision)
            if not acknowledgement.done():
                acknowledgement.set_result(decision)
        except BaseException:
            if not acknowledgement.done():
                acknowledgement.set_exception(RuntimeError("actor stopped before delivery"))
            raise
        finally:
            released()
            queue.task_done()


class MailboxHost:
    """Bounded local actors; cancellation of a sender never retracts delivery."""

    def __init__(self, handler, delivered, *, max_pending=1024):
        if type(max_pending) is not int or max_pending < 1:
            raise ValueError("positive pending budget required")
        self.handler, self.delivered = handler, delivered
        self.max_pending = max_pending
        self.queues, self.actors = {}, {}
        self.retired = set()
        self.pending = self.peak_pending = 0
        self.closed = False

    def activate(self, receiver):
        if self.closed:
            raise RuntimeError("mailboxes closed")
        if receiver not in self.actors:
            queue = asyncio.Queue(maxsize=self.max_pending)
            self.queues[receiver] = queue
            self.actors[receiver] = asyncio.create_task(
                serve(receiver, queue, self.handler, self.delivered, self._release),
                name=f"trinity-mailbox:{receiver}",
            )
            self.actors[receiver].add_done_callback(lambda actor: self._drain(queue, actor))
        elif self.actors[receiver].done():
            raise RuntimeError("actor unavailable")

    def _release(self):
        self.pending -= 1

    def rollback_activation(self, previous_receivers):
        """Called synchronously before any deliveries to newly activated receivers."""
        for receiver in set(self.actors) - set(previous_receivers):
            actor = self.actors.pop(receiver)
            self.queues.pop(receiver)
            actor.cancel()
            self.retired.add(actor)

    def _drain(self, queue, actor):
        if not actor.cancelled():
            actor.exception()
        while not queue.empty():
            _, acknowledgement = queue.get_nowait()
            self.pending -= 1
            queue.task_done()
            if not acknowledgement.done():
                acknowledgement.set_exception(RuntimeError("actor stopped before delivery"))

    async def send(self, message):
        if self.closed or self.pending >= self.max_pending:
            raise ValueError("mailbox unavailable or pending budget exhausted")
        self.activate(message.receiver_id)
        future = asyncio.get_running_loop().create_future()
        self.queues[message.receiver_id].put_nowait((message, future))
        self.pending += 1
        self.peak_pending = max(self.peak_pending, self.pending)
        try:
            return await asyncio.shield(future)
        except asyncio.CancelledError:
            future.add_done_callback(lambda f: f.exception() if not f.cancelled() else None)
            raise

    @property
    def live_actors(self):
        return sum(not actor.done() for actor in self.actors.values())

    async def close(self):
        await asyncio.gather(*(q.join() for q in self.queues.values()))
        self.closed = True
        for actor in self.actors.values():
            actor.cancel()
        await asyncio.gather(*self.actors.values(), *self.retired, return_exceptions=True)
        self.retired.clear()
