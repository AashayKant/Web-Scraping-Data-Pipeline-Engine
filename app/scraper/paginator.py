from enum import StrEnum
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from playwright.async_api import Page


class PaginationMode(StrEnum):
    NEXT_BUTTON = "next_button"
    URL_PARAMETER = "url_parameter"
    PAGE_NUMBER = "page_number"


class Paginator:
    def __init__(
        self,
        base_url: str,
        page_limit: int,
        next_selector: str | None = None,
        page_param: str | None = None,
        start_page: int = 1,
    ) -> None:
        self.base_url = base_url
        self.page_limit = page_limit
        self.next_selector = next_selector
        self.page_param = page_param
        self.start_page = start_page

    def build_urls(self) -> list[str]:
        if self.page_param is None:
            return [self.base_url]
        return [self._with_page_number(page_number) for page_number in range(self.start_page, self.start_page + self.page_limit)]

    async def next_button_available(self, page: Page) -> bool:
        if self.next_selector is None:
            return False
        locator = page.locator(self.next_selector).first
        if await locator.count() == 0:
            return False
        return await locator.is_visible() and await locator.is_enabled()

    async def click_next(self, page: Page) -> bool:
        if not await self.next_button_available(page):
            return False
        await page.locator(self.next_selector).first.click()
        await page.wait_for_load_state("networkidle")
        return True

    def _with_page_number(self, page_number: int) -> str:
        parts = urlsplit(self.base_url)
        query = dict(parse_qsl(parts.query, keep_blank_values=True))
        query[self.page_param or "page"] = str(page_number)
        return urlunsplit((parts.scheme, parts.netloc, parts.path, urlencode(query), parts.fragment))
