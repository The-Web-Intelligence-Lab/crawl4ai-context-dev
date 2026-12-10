# Host-pipeline benchmark — 2026-12-10

> **Context.dev supports this work** through its ambassador program. These tools call Context.dev when a page needs a rendered browser, Markdown, or structured extraction. New Context.dev accounts get **25% off for 6 months** with the code `DAVIS25OFF` or [this link](https://link.context.dev/davis-jerry).


Measured with Crawl4AI `0.9.6` and `crawl4ai-context-dev` `0.1.1`. Each row is `AsyncWebCrawler.arun()` with `ContextCrawlerStrategy`, `CacheMode.BYPASS`, and a CSS extraction schema for `div.quote`. No Playwright browser was started. Authenticated calls billed **1 credit** each, including the screenshot on the JavaScript quotes page.

| URL | Success | Extracted quotes | Markdown chars | HTML chars | Screenshot | Credits | Time |
|---|---|---:|---:|---:|---|---:|---:|
| `quotes.toscrape.com/js/` | yes | **10** | 1 666 | 8 940 | yes | 1 | 1.72 s |
| `quotes.toscrape.com/` | yes | **10** | 4 375 | 11 021 | no | 1 | 2.13 s |
| `books.toscrape.com/` | yes | 0 | 13 476 | 104 715 | no | 1 | 1.11 s |
| `news.ycombinator.com/` | yes | 0 | 15 819 | 32 755 | no | 1 | 1.01 s |

## What the numbers say

Crawl4AI's local `JsonCssExtractionStrategy` reads the HTML Context.dev rendered. On both quotes pages it returns 10 `{text, author}` objects. Books and Hacker News succeed as pages and produce Markdown, and the quote schema correctly returns 0 because those pages have no `div.quote`. A zero extraction count is not a failed render. Check `result.success` and `result.markdown` before reading the extraction list.

The screenshot comes back as a `data:image/png;base64,...` URL on `result.screenshot`. It did not add a second credit on this account.

## Problems found and fixed

Crawl4AI `0.9.6` catches every exception from `crawler_strategy.crawl` and returns `CrawlResult(success=False, html="")`. The error text is in `error_message`. A caller that only counts quotes would report a quota failure as an empty page.

`classify_arun_failure(result)` reads that text. It returns `KEYLESS_LIMIT_REACHED` or `browser_option_refused` when those failures were swallowed. The exception string now starts with the API error code so the classifier can see it. `examples/arun_example.py` does not count extractions when classification says the crawl failed.

Crawl4AI also marks pages under 5 KB with fewer than 50 visible characters as anti-bot blocks (`success=False`) even when Context.dev returned HTML. Real article and catalog pages in this benchmark are above that threshold. A tiny fixture page is not a fair success check.

`js_code`, local PDF capture, and network-log options never reach Context.dev. `arun` reports them as `browser_option_refused`.
