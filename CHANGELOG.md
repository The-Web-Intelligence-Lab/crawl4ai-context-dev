# Changelog

## [0.1.0] - 2026-12-10
### Added
- `ContextCrawlerStrategy` for `AsyncWebCrawler(crawler_strategy=...)`.
- Anonymous, API key, and auto authentication against `POST /v1/web/scrape`.
- `KEYLESS_LIMIT_REACHED` raises `ContextDevAPIError` instead of an empty HTML response.
- Local-browser options (`js_code`, PDF, network capture) are rejected. A requested user agent is not forwarded.
