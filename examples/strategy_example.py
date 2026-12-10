"""Render a JavaScript page through Context.dev, then let Crawl4AI parse it."""

from __future__ import annotations

import asyncio

from crawl4ai import AsyncWebCrawler

from crawl4ai_context_dev import ContextCrawlerStrategy, ContextDevAPIError


async def main() -> None:
    strategy = ContextCrawlerStrategy(auth_mode="auto")
    async with AsyncWebCrawler(crawler_strategy=strategy) as crawler:
        try:
            result = await crawler.arun("https://quotes.toscrape.com/js/")
        except ContextDevAPIError as exc:
            print(f"{exc.error_code}: quota or API failure, not an empty page")
            return
        print(f"html_chars: {len(result.html or '')}")


if __name__ == "__main__":
    asyncio.run(main())
