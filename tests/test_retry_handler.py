import pytest

from app.core.retry_handler import AsyncRetryHandler, RetryError


@pytest.mark.asyncio
async def test_retry_handler_retries_until_success() -> None:
    attempts = 0
    handler = AsyncRetryHandler(max_retries=3, base_delay=0)

    async def flaky_operation() -> str:
        nonlocal attempts
        attempts += 1
        if attempts < 3:
            raise RuntimeError("temporary failure")
        return "ok"

    assert await handler.run(flaky_operation) == "ok"
    assert attempts == 3


@pytest.mark.asyncio
async def test_retry_handler_raises_after_max_retries() -> None:
    handler = AsyncRetryHandler(max_retries=2, base_delay=0)

    async def failing_operation() -> str:
        raise RuntimeError("still failing")

    with pytest.raises(RetryError):
        await handler.run(failing_operation)
