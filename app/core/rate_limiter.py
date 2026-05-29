import asyncio
import time


class AsyncRateLimiter:
    """Simple async token-spacing limiter for cooperative request throttling."""

    def __init__(self, requests_per_second: float) -> None:
        if requests_per_second <= 0:
            raise ValueError("requests_per_second must be greater than zero")
        self._interval = 1.0 / requests_per_second
        self._lock = asyncio.Lock()
        self._next_allowed_at = 0.0

    async def wait(self) -> None:
        async with self._lock:
            now = time.monotonic()
            delay = self._next_allowed_at - now
            if delay > 0:
                await asyncio.sleep(delay)
            current = time.monotonic()
            self._next_allowed_at = max(current, self._next_allowed_at) + self._interval
