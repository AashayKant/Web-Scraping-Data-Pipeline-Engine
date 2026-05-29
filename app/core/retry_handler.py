import asyncio
from collections.abc import Awaitable, Callable
from typing import TypeVar


T = TypeVar("T")


class RetryError(Exception):
    """Raised when an operation fails after all retry attempts."""


class AsyncRetryHandler:
    def __init__(
        self,
        max_retries: int,
        base_delay: float = 0.5,
        retryable_exceptions: tuple[type[Exception], ...] = (Exception,),
    ) -> None:
        if max_retries < 0:
            raise ValueError("max_retries cannot be negative")
        self.max_retries = max_retries
        self.base_delay = base_delay
        self.retryable_exceptions = retryable_exceptions

    async def run(self, operation: Callable[[], Awaitable[T]]) -> T:
        last_error: Exception | None = None
        for attempt in range(self.max_retries + 1):
            try:
                return await operation()
            except self.retryable_exceptions as exc:
                last_error = exc
                if attempt >= self.max_retries:
                    break
                await asyncio.sleep(self.base_delay * (2**attempt))
        raise RetryError("Operation failed after retry attempts") from last_error
