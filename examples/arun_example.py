"""Run Crawl4AI's own pipeline on HTML rendered by Context.dev.

``arun`` builds Markdown and can apply ``JsonCssExtractionStrategy`` locally.
No Playwright browser is started.
"""

from __future__ import annotations

import json
from typing import Any

from crawl4ai import AsyncWebCrawler, CacheMode, CrawlerRunConfig, JsonCssExtractionStrategy

from crawl4ai_context_dev import ContextCrawlerStrategy, classify_arun_failure

QUOTE_SCHEMA: dict[str, Any] = {
    "name": "Quotes",
    "baseSelector": "div.quote",
    "fields": [
        {"name": "text", "selector": "span.text", "type": "text"},
        {"name": "author", "selector": "small.author", "type": "text"},
    ],
}


async def scrape(
    url: str,
    *,
    api_key: str | None = None,
    screenshot: bool = False,
    schema: dict[str, Any] | None = None,
) -> dict[str, Any]:
    strategy = ContextCrawlerStrategy(auth_mode="api_key" if api_key else "auto", api_key=api_key)
    config = CrawlerRunConfig(
        cache_mode=CacheMode.BYPASS,
        extraction_strategy=JsonCssExtractionStrategy(schema or QUOTE_SCHEMA),
        screenshot=screenshot,
        verbose=False,
    )
    async with AsyncWebCrawler(crawler_strategy=strategy, verbose=False) as crawler:
        result = await crawler.arun(url, config=config)
    failure = classify_arun_failure(result)
    extracted = [] if failure else _load_extracted(result.extracted_content)
    headers = result.response_headers or {}
    markdown = result.markdown
    raw_markdown = getattr(markdown, "raw_markdown", None) or str(markdown or "")
    return {
        "url": result.redirected_url or url,
        "success": result.success,
        "html_chars": len(result.html or ""),
        "markdown_chars": len(raw_markdown),
        "extracted_count": len(extracted) if isinstance(extracted, list) else 0,
        "screenshot": bool(result.screenshot),
        "credits_consumed": headers.get("x-context-dev-credits-consumed"),
        "request_id": headers.get("x-context-dev-request-id"),
        "status_is_synthetic": headers.get("x-context-dev-status-is-synthetic"),
        "failure": failure,
        "error_message": None if result.success else "see failure",
    }


def _load_extracted(raw: str | None) -> Any:
    if not raw:
        return []
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return []
