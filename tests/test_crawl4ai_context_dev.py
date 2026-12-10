from __future__ import annotations

import json
from types import SimpleNamespace

import httpx
import pytest
import respx
from crawl4ai import AsyncWebCrawler, CacheMode, CrawlerRunConfig, JsonCssExtractionStrategy

from crawl4ai_context_dev import (
    ContextDevAPIError,
    ContextDevUnsupportedRequestError,
    classify_arun_failure,
)
from crawl4ai_context_dev.strategy import ContextCrawlerStrategy

SCRAPE_URL = "https://api.context.dev/v1/web/scrape"
EMPTY_PAGE = "<html><head><title>Empty catalog</title></head><body><div id='quotes'></div></body></html>"


def _ok(url: str, html: str) -> dict[str, object]:
    return {"url": url, "request_id": "req-c4", "html": {"success": True, "data": html}}


@pytest.mark.asyncio
async def test_zero_html_reaches_crawl_and_quota_raises() -> None:
    strategy = ContextCrawlerStrategy(auth_mode="anonymous")

    def _handler(req: httpx.Request) -> httpx.Response:
        payload = json.loads(req.content)
        if str(payload["url"]).endswith("/quota"):
            return httpx.Response(
                429,
                json={
                    "error_code": "KEYLESS_LIMIT_REACHED",
                    "message": "Anonymous keyless quota reached.",
                    "request_id": "req-quota",
                },
            )
        return httpx.Response(200, json=_ok(payload["url"], EMPTY_PAGE))

    with respx.mock:
        route = respx.post(SCRAPE_URL).mock(side_effect=_handler)
        page = await strategy.crawl("https://quotes.example/empty")
        with pytest.raises(ContextDevAPIError) as exc_info:
            await strategy.crawl("https://quotes.example/quota")
        await strategy.aclose()
    assert route.call_count == 2
    assert page.html == EMPTY_PAGE
    assert page.status_code == 200
    assert page.response_headers["x-context-dev-status-is-synthetic"] == "true"
    assert "class='quote'" not in page.html
    assert exc_info.value.error_code == "KEYLESS_LIMIT_REACHED"


@pytest.mark.asyncio
async def test_browser_only_config_is_refused_before_network() -> None:
    strategy = ContextCrawlerStrategy(auth_mode="anonymous")
    with respx.mock:
        route = respx.post(SCRAPE_URL).mock(return_value=httpx.Response(500))
        with pytest.raises(ContextDevUnsupportedRequestError):
            await strategy.crawl("https://example.com", config=SimpleNamespace(js_code="return 1"))
        with pytest.raises(ContextDevUnsupportedRequestError):
            await strategy.crawl("http://127.0.0.1/admin")
    assert route.call_count == 0
    await strategy.aclose()


@pytest.mark.asyncio
async def test_user_agent_is_not_forwarded() -> None:
    strategy = ContextCrawlerStrategy(auth_mode="anonymous")
    strategy.update_user_agent("SecretBrowser/1.0")
    with respx.mock:
        route = respx.post(SCRAPE_URL).mock(
            return_value=httpx.Response(200, json=_ok("https://example.com", "<html></html>"))
        )
        page = await strategy.crawl("https://example.com")
        await strategy.aclose()
    sent = route.calls[0].request
    assert b"SecretBrowser" not in sent.content
    assert "SecretBrowser" not in sent.headers.get("user-agent", "")
    assert page.response_headers["x-context-dev-user-agent-ignored"] == "true"


@pytest.mark.asyncio
async def test_arun_extracts_quotes_and_reraises_quota_and_js_code() -> None:
    import json

    html = (
        "<html><body><p>This rendered catalog has enough visible text to pass Crawl4AI's "
        "structural anti-bot check, which flags pages under 5 KB with almost no text.</p>"
        "<div class='quote'><span class='text'>One</span><small class='author'>A</small></div>"
        "<div class='quote'><span class='text'>Two</span><small class='author'>B</small></div>"
        "</body></html>"
    )
    strategy = ContextCrawlerStrategy(auth_mode="anonymous")

    def _handler(req: httpx.Request) -> httpx.Response:
        payload = json.loads(req.content)
        if str(payload["url"]).endswith("/quota"):
            return httpx.Response(
                429,
                json={"error_code": "KEYLESS_LIMIT_REACHED", "message": "quota", "request_id": "req-q"},
            )
        return httpx.Response(
            200,
            json={
                "url": payload["url"],
                "request_id": "req-ok",
                "html": {"success": True, "data": html},
                "key_metadata": {"credits_consumed": 1},
                "screenshot": {"success": True, "data": "data:image/png;base64,aaaa"},
            },
        )

    schema = {
        "name": "Quotes",
        "baseSelector": "div.quote",
        "fields": [
            {"name": "text", "selector": "span.text", "type": "text"},
            {"name": "author", "selector": "small.author", "type": "text"},
        ],
    }
    config = CrawlerRunConfig(
        cache_mode=CacheMode.BYPASS,
        extraction_strategy=JsonCssExtractionStrategy(schema),
        screenshot=True,
        verbose=False,
    )
    with respx.mock:
        route = respx.post(SCRAPE_URL).mock(side_effect=_handler)
        async with AsyncWebCrawler(crawler_strategy=strategy, verbose=False) as crawler:
            result = await crawler.arun("https://quotes.example/js", config=config)
            quota = await crawler.arun(
                "https://quotes.example/quota",
                config=CrawlerRunConfig(cache_mode=CacheMode.BYPASS, verbose=False),
            )
            refused = await crawler.arun(
                "https://quotes.example/js",
                config=CrawlerRunConfig(cache_mode=CacheMode.BYPASS, js_code="return 1", verbose=False),
            )
    assert result.success is True
    extracted = json.loads(result.extracted_content or "[]")
    assert len(extracted) == 2
    assert extracted[0]["text"] == "One"
    assert result.screenshot == "data:image/png;base64,aaaa"
    assert (result.response_headers or {})["x-context-dev-credits-consumed"] == "1"
    assert quota.success is False
    assert quota.html == ""
    assert classify_arun_failure(quota) == "KEYLESS_LIMIT_REACHED"
    assert classify_arun_failure(refused) == "browser_option_refused"
    assert route.call_count == 2
