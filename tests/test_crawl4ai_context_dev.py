from __future__ import annotations

import json
from types import SimpleNamespace

import httpx
import pytest
import respx

from crawl4ai_context_dev import ContextDevAPIError, ContextDevUnsupportedRequestError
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
