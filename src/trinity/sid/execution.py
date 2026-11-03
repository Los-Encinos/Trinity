"""Local executors. Cancellation waits for physical thread completion."""

import asyncio
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from time import perf_counter


class LocalExecutor:
    def __init__(self, workers=1, *, threaded_operators=()):
        if type(workers) is not int or workers < 1:
            raise ValueError("positive worker count required")
        self.threaded_operators = frozenset(threaded_operators)
        self.pool = ThreadPoolExecutor(max_workers=workers, thread_name_prefix="sid-cpu")
        self.seconds = 0.0
        self.closed = False

    async def execute(self, operator, values, parameters):
        if self.closed:
            raise RuntimeError("executor closed")
        started = perf_counter()
        try:
            if operator.operator_id not in self.threaded_operators:
                return tuple(operator.execute(values, parameters))
            future = asyncio.get_running_loop().run_in_executor(
                self.pool, partial(operator.execute, values, parameters)
            )
            cancelled = False
            while True:
                try:
                    result = await asyncio.shield(future)
                    break
                except asyncio.CancelledError:
                    cancelled = True
                    # A cancelled await does not stop a thread or release its CPU slot.
                    continue
                except Exception:
                    if cancelled:
                        raise asyncio.CancelledError() from None
                    raise
            if cancelled:
                raise asyncio.CancelledError()
            return tuple(result)
        finally:
            self.seconds += perf_counter() - started

    def close(self):
        self.pool.shutdown(wait=True, cancel_futures=True)
        self.closed = True
