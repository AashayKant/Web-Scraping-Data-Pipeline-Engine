import asyncio
from typing import Any

from playwright.async_api import Error as PlaywrightError
from playwright.async_api import Page

from app.core.config import Settings
from app.core.rate_limiter import AsyncRateLimiter
from app.core.retry_handler import AsyncRetryHandler
from app.schemas.scrape_request import ScrapeRequest
from app.scraper.browser import BrowserManager
from app.scraper.paginator import Paginator
from app.scraper.session_manager import SessionManager


class ScraperError(Exception):
    """Raised when scraping fails."""


class ScraperEngine:
    def __init__(
        self,
        settings: Settings,
        rate_limiter: AsyncRateLimiter,
        retry_handler: AsyncRetryHandler,
        browser_manager: BrowserManager | None = None,
    ) -> None:
        self.settings = settings
        self.rate_limiter = rate_limiter
        self.retry_handler = retry_handler
        self.browser_manager = browser_manager or BrowserManager()

    async def scrape(self, request: ScrapeRequest) -> list[dict[str, Any]]:
        browser = await self.browser_manager.start()
        session = SessionManager(browser, self.settings)
        try:
            if request.next_selector:
                return await self._scrape_next_button_pages(session, request)
            return await self._scrape_url_pages(session, request)
        except PlaywrightError as exc:
            raise ScraperError(f"Browser scraping failed: {exc}") from exc
        finally:
            await session.close()
            await self.browser_manager.stop()

    async def _scrape_url_pages(self, session: SessionManager, request: ScrapeRequest) -> list[dict[str, Any]]:
        paginator = Paginator(
            base_url=str(request.url),
            page_limit=request.pages,
            page_param=request.page_param,
            start_page=request.start_page,
        )
        urls = paginator.build_urls()
        semaphore = asyncio.Semaphore(self.settings.scrape_concurrency)

        async def scrape_one(url: str) -> list[dict[str, Any]]:
            async with semaphore:
                return await self._scrape_single_url(session, url, request)

        pages = await asyncio.gather(*(scrape_one(url) for url in urls))
        return [record for page_records in pages for record in page_records]

    async def _scrape_next_button_pages(self, session: SessionManager, request: ScrapeRequest) -> list[dict[str, Any]]:
        context = await session.get_context(request.headers)
        page = await context.new_page()
        paginator = Paginator(base_url=str(request.url), page_limit=request.pages, next_selector=request.next_selector)
        records: list[dict[str, Any]] = []
        try:
            await self._navigate(page, str(request.url))
            for page_index in range(request.pages):
                records.extend(await self._extract_records(page, request, page_index + 1))
                if page_index + 1 >= request.pages:
                    break
                await self.rate_limiter.wait()
                clicked = await self.retry_handler.run(lambda: paginator.click_next(page))
                if not clicked:
                    break
        finally:
            await page.close()
        return records

    async def _scrape_single_url(self, session: SessionManager, url: str, request: ScrapeRequest) -> list[dict[str, Any]]:
        context = await session.get_context(request.headers)
        page = await context.new_page()
        try:
            await self._navigate(page, url)
            return await self._extract_records(page, request, request.start_page)
        finally:
            await page.close()

    async def _navigate(self, page: Page, url: str) -> None:
        async def operation() -> None:
            await self.rate_limiter.wait()
            response = await page.goto(url, wait_until="networkidle", timeout=self.settings.page_load_timeout_ms)
            if response is not None and response.status >= 400:
                raise ScraperError(f"Navigation failed with HTTP status {response.status}")

        await self.retry_handler.run(operation)

    async def _extract_records(self, page: Page, request: ScrapeRequest, page_number: int) -> list[dict[str, Any]]:
        item_selector = request.item_selector or "article, .item, .product, .quote, li, main"
        title_selector = request.title_selector or "h1, h2, h3, .title, [data-title]"
        content_selector = request.content_selector or "p, .content, .description, .text, [data-content]"
        items = await page.locator(item_selector).all()
        records: list[dict[str, Any]] = []

        if not items:
            text = (await page.locator("body").inner_text()).strip()
            title = (await page.title()).strip() or str(request.url)
            return [
                {
                    "source_url": page.url,
                    "title": title,
                    "content": text,
                    "metadata": {"page_number": page_number, "selector": "body"},
                }
            ] if text else []

        for index, item in enumerate(items):
            title = await self._optional_inner_text(item, title_selector)
            content = await self._optional_inner_text(item, content_selector)
            if not title:
                title = (await item.inner_text()).strip().splitlines()[0] if await item.inner_text() else ""
            if not content:
                content = (await item.inner_text()).strip()
            records.append(
                {
                    "source_url": page.url,
                    "title": title,
                    "content": content,
                    "metadata": {"page_number": page_number, "item_index": index},
                }
            )
        return records

    async def _optional_inner_text(self, item: Any, selector: str) -> str:
        locator = item.locator(selector).first
        if await locator.count() == 0:
            return ""
        return (await locator.inner_text()).strip()
