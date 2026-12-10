# crawl4ai-context-dev

Independent [Crawl4AI](https://github.com/unclecode/crawl4ai) strategy for [Context.dev](https://context.dev). It is not maintained by Crawl4AI or Context.dev. Built by [The Web Intelligence Lab](https://github.com/The-Web-Intelligence-Lab).

Crawl4AI Cloud is a separate product. This package does not modify Crawl4AI core. It replaces the local browser strategy and leaves Crawl4AI's markdown and extraction pipeline in place. Development of this package used AI assistance.

## Install

```bash
pip install crawl4ai-context-dev
```

## Use

```python
import asyncio
from crawl4ai import AsyncWebCrawler
from crawl4ai_context_dev import ContextCrawlerStrategy

async def main() -> None:
    strategy = ContextCrawlerStrategy(auth_mode="anonymous")
    async with AsyncWebCrawler(crawler_strategy=strategy) as crawler:
        result = await crawler.arun("https://quotes.toscrape.com/js/")
        print(result.markdown)

asyncio.run(main())
```

`auth_mode="auto"` uses `CONTEXT_DEV_API_KEY` when it is set. Anonymous mode never reads that variable.

## Empty page and quota

A rendered page whose HTML has zero matches is a successful `AsyncCrawlResponse`. `429 KEYLESS_LIMIT_REACHED` raises `ContextDevAPIError` before that response is built. `status_code` is a synthetic `200` after a successful render. The header `x-context-dev-status-is-synthetic: true` records that the target status is unknown.

Crawl4AI `0.9.6` catches that exception inside `arun()` and returns `success=False` with empty HTML. Use `classify_arun_failure(result)` before counting extracted items. `KEYLESS_LIMIT_REACHED` is a quota failure. An extraction list of length 0 on `success=True` is a real empty match for that schema.

Live measurements are in [docs/BENCHMARK.md](docs/BENCHMARK.md). On `quotes.toscrape.com/js/`, Crawl4AI's CSS extractor returned 10 quotes from Context.dev HTML, with no local browser.

`user_agent`, `js_code`, local PDF capture, and network-log options are refused or ignored. They are not applied to the target and they are not forwarded.

## CLI

```bash
crawl4ai-context scrape https://example.com --mode anonymous
```
