from collections.abc import AsyncGenerator

from playwright.async_api import Browser, BrowserContext

from app.core.config import Settings


class SessionManager:
    """Owns reusable browser contexts with shared cookies and headers."""

    def __init__(self, browser: Browser, settings: Settings) -> None:
        self.browser = browser
        self.settings = settings
        self._context: BrowserContext | None = None
        self._headers: dict[str, str] = {}

    async def get_context(self, headers: dict[str, str] | None = None) -> BrowserContext:
        merged_headers = {"user-agent": self.settings.default_user_agent}
        merged_headers.update(headers or {})
        if self._context is None or merged_headers != self._headers:
            await self.close()
            self._headers = merged_headers
            self._context = await self.browser.new_context(
                user_agent=merged_headers["user-agent"],
                extra_http_headers={k: v for k, v in merged_headers.items() if k.lower() != "user-agent"},
            )
            self._context.set_default_timeout(self.settings.page_load_timeout_ms)
        return self._context

    async def close(self) -> None:
        if self._context is not None:
            await self._context.close()
            self._context = None


async def managed_session(browser: Browser, settings: Settings) -> AsyncGenerator[SessionManager, None]:
    manager = SessionManager(browser, settings)
    try:
        yield manager
    finally:
        await manager.close()
