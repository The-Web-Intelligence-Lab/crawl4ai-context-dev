# Changelog

## [0.1.3] - 2026-12-16
### Changed
- Correct the screenshot example and CLI tests to use an API key. Anonymous HTML extraction remains available.
- Document the hosted rendering strategy, local extraction boundaries and benchmark results in English and French.

## [0.1.2] - 2026-12-10
### Added
- `crawl4ai-context` commands `version`, `doctor`, `capabilities`, `test`, `scrape` (`--screenshot`), and `auth status|set-key|remove-key`.
- Optional `[auth]` extra stores the API key in the OS keyring. `auto` and `api_key` read it after the environment variable. The CLI never prints the key.
- OAuth browser login stays on `scrapy-context`.

## [0.1.1] - 2026-12-10
### Added
- `examples/arun_example.py` runs `AsyncWebCrawler.arun` with local CSS extraction.
- `classify_arun_failure()` distinguishes a swallowed quota error from an empty extraction.
- Response headers include `x-context-dev-credits-consumed`.
- Benchmark of four live sites in `docs/BENCHMARK.md`.

### Changed
- README, French README, and `docs/` rewritten to the same depth as `scrapy-context-dev`: quickstart, strategy options, auth table, `arun` failure rules, benchmark, troubleshooting, privacy.

### Fixed
- API error strings include `error_code`. Crawl4AI 0.9.6 catches strategy exceptions and returns `success=False` with empty HTML, so the code has to survive `str(exc)`.

## [0.1.0] - 2026-12-10
### Added
- `ContextCrawlerStrategy` for `AsyncWebCrawler(crawler_strategy=...)`.
- Anonymous, API key, and auto authentication against `POST /v1/web/scrape`.
- `KEYLESS_LIMIT_REACHED` raises `ContextDevAPIError` instead of an empty HTML response.
- Local-browser options (`js_code`, PDF, network capture) are rejected. A requested user agent is not forwarded.
