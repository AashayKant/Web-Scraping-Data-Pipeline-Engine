from collections.abc import AsyncGenerator

from playwright.async_api import Browser, Playwright, async_playwright


class BrowserManager:
    def __init__(self, headless: bool = True) -> None:
        self.headless = headless
        self._playwright: Playwright | None = None
        self._browser: Browser | None = None

    async def start(self) -> Browser:
        if self._browser is None:
            self._playwright = await async_playwright().start()
            self._browser = await self._playwright.chromium.launch(headless=self.headless)
        return self._browser

    async def stop(self) -> None:
        if self._browser is not None:
            await self._browser.close()
            self._browser = None
        if self._playwright is not None:
            await self._playwright.stop()
            self._playwright = None


async def managed_browser(headless: bool = True) -> AsyncGenerator[Browser, None]:
    manager = BrowserManager(headless=headless)
    try:
        yield await manager.start()
    finally:
        await manager.stop()
