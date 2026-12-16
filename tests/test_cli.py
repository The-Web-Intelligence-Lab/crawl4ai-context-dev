from __future__ import annotations

import json

import httpx
import pytest
import respx

from crawl4ai_context_dev.cli import main

SCRAPE_URL = "https://api.context.dev/v1/web/scrape"


def test_doctor_and_capabilities_json(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["doctor", "--json"]) == 0
    doctor = json.loads(capsys.readouterr().out)
    assert doctor["oauth_browser_login"] is False
    assert main(["capabilities", "--json"]) == 0
    caps = json.loads(capsys.readouterr().out)
    names = [item["name"] for item in caps["formats"]]
    assert names == ["html", "screenshot"]


def test_scrape_json_screenshot_flag_and_quota(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("CONTEXT_DEV_API_KEY", "mock-only")
    html = "<html><body><p>" + ("catalog " * 20) + "</p></body></html>"

    def _handler(req: httpx.Request) -> httpx.Response:
        payload = json.loads(req.content)
        if str(payload["url"]).endswith("/quota"):
            assert "Authorization" not in req.headers
            assert payload["formats"]["html"] is True
            assert payload["formats"]["screenshot"] is False
            return httpx.Response(
                429,
                json={"error_code": "KEYLESS_LIMIT_REACHED", "message": "quota", "request_id": "req-q"},
            )
        assert req.headers["Authorization"] == "Bearer mock-only"
        assert payload["formats"]["screenshot"] is True
        return httpx.Response(
            200,
            json={
                "url": payload["url"],
                "request_id": "req-ok",
                "html": {"success": True, "data": html},
                "screenshot": {"success": True, "data": "data:image/png;base64,aaaa"},
                "key_metadata": {"credits_consumed": 1},
            },
        )

    with respx.mock:
        respx.post(SCRAPE_URL).mock(side_effect=_handler)
        code = main(["scrape", "https://example.com/page", "--mode", "api_key", "--screenshot", "--json"])
        ok = json.loads(capsys.readouterr().out)
        assert code == 0
        assert ok["screenshot"] is True
        assert ok["credits_consumed"] == "1"
        assert main(["test", "--url", "https://example.com/quota", "--mode", "anonymous", "--json"]) == 1
        err = json.loads(capsys.readouterr().out)
    assert err["error_code"] == "KEYLESS_LIMIT_REACHED"
    assert err["empty_page"] is False
