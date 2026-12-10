"""Crawl4AI strategy that renders pages through Context.dev.

``AsyncWebCrawler`` calls ``await strategy.crawl(url, config=config)`` and then
runs its own markdown, chunking, and extraction pipeline on the returned HTML.
This strategy does not start Playwright.
"""

from __future__ import annotations

from typing import Any

from crawl4ai.async_crawler_strategy import AsyncCrawlerStrategy
from crawl4ai.models import AsyncCrawlResponse

from .client import AsyncContextScraper, AuthMode
from .errors import ContextDevUnsupportedRequestError

_BROWSER_ONLY = (
    "js_code",
    "pdf",
    "capture_mhtml",
    "process_iframes",
    "capture_network_requests",
    "capture_console_messages",
    "simulate_user",
    "magic",
    "scan_full_page",
)


class ContextCrawlerStrategy(AsyncCrawlerStrategy):
    """Drop-in ``crawler_strategy`` for ``AsyncWebCrawler``."""

    def __init__(
        self,
        *,
        auth_mode: AuthMode = "auto",
        api_key: str | None = None,
        base_url: str = "https://api.context.dev/v1",
        timeout: float = 120.0,
        block_private_urls: bool = True,
    ) -> None:
        self._scraper = AsyncContextScraper(
            auth_mode=auth_mode,
            api_key=api_key,
            base_url=base_url,
            timeout=timeout,
            block_private_urls=block_private_urls,
            user_agent="crawl4ai-context-dev/0.1.1",
        )
        self._user_agent_ignored = False

    @property
    def effective_auth_mode(self) -> str:
        return self._scraper.effective_auth_mode

    async def __aenter__(self) -> ContextCrawlerStrategy:
        return self

    async def __aexit__(self, *_exc: object) -> None:
        await self._scraper.aclose()

    def update_user_agent(self, user_agent: str) -> None:
        """Remember that a caller asked for a UA. It is not applied to the target.

        Context.dev renders with its own browser. Claiming the caller's user
        agent was sent would be a false HTTP statement.
        """
        del user_agent
        self._user_agent_ignored = True

    async def crawl(self, url: str, config: Any = None, **kwargs: Any) -> AsyncCrawlResponse:
        active = config if config is not None else kwargs.get("config")
        _refuse_browser_only(active)
        result = await self._scraper.scrape(
            url,
            include_screenshot=bool(getattr(active, "screenshot", False)),
        )
        headers = {
            "content-type": "text/html; charset=utf-8",
            "x-context-dev-status-is-synthetic": "true",
            "x-context-dev-auth-mode": result.auth_mode,
        }
        if result.request_id:
            headers["x-context-dev-request-id"] = result.request_id
        if result.credits_consumed is not None:
            headers["x-context-dev-credits-consumed"] = str(result.credits_consumed)
        if self._user_agent_ignored:
            headers["x-context-dev-user-agent-ignored"] = "true"
        return AsyncCrawlResponse(
            html=result.html,
            response_headers=headers,
            status_code=200,
            screenshot=result.screenshot_data_url,
            redirected_url=result.final_url,
        )

    async def aclose(self) -> None:
        await self.__aexit__(None, None, None)


def classify_arun_failure(result: Any) -> str | None:
    """Explain a failed ``arun`` result.

    Crawl4AI 0.9.6 catches exceptions from ``crawl`` and returns
    ``success=False`` with empty HTML. A caller that only counts selector
    matches would treat a quota failure as an empty page. This reads the
    error text Crawl4AI stored.
    """
    if getattr(result, "success", True):
        return None
    message = getattr(result, "error_message", "") or ""
    for code in (
        "KEYLESS_LIMIT_REACHED",
        "KEYLESS_UNAVAILABLE",
        "KEYLESS_OPTION_REQUIRES_KEY",
        "USAGE_EXCEEDED",
    ):
        if code in message:
            return code
    if "does not run a local browser" in message:
        return "browser_option_refused"
    return "failed"


def _refuse_browser_only(config: Any) -> None:
    if config is None:
        return
    enabled = [name for name in _BROWSER_ONLY if getattr(config, name, None)]
    if enabled:
        raise ContextDevUnsupportedRequestError(
            "ContextCrawlerStrategy does not run a local browser. Unsupported config: "
            + ", ".join(enabled)
        )
