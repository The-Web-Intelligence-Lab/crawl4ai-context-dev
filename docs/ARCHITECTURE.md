# Architecture, HTTP semantics, and benchmark

> **Context.dev supports this work** through its ambassador program. These tools call Context.dev when a page needs a rendered browser, Markdown, or structured extraction. New Context.dev accounts get **25% off for 6 months** with the code `DAVIS25OFF` or [this link](https://link.context.dev/davis-jerry).


`crawl4ai-context capabilities` lists what this flow sends. `doctor` checks the local install before any request.

![crawl4ai-context capabilities](assets/cli/crawl4ai-context-capabilities.png)

![crawl4ai-context doctor](assets/cli/crawl4ai-context-doctor.png)

## Request flow

```mermaid
flowchart LR
    Arun["AsyncWebCrawler.arun"] --> Strategy["ContextCrawlerStrategy.crawl"]
    Strategy --> Guard["URL and browser-option guard"]
    Guard --> API["POST /v1/web/scrape"]
    API --> HTML["AsyncCrawlResponse html"]
    HTML --> Pipe["Crawl4AI Markdown and CSS extraction"]
```

`AsyncWebCrawler.__aenter__` calls the strategy's `__aenter__`. This strategy does not start Playwright.

## Why `arun` hides the exception

Crawl4AI 0.9.6 wraps `crawler_strategy.crawl` in `except Exception` and returns `CrawlResult(success=False, html="", error_message=...)`. The provider error code is preserved only because `ContextDevAPIError` includes that code in `str(exc)`. `classify_arun_failure` looks for:

- `KEYLESS_LIMIT_REACHED`
- `KEYLESS_UNAVAILABLE`
- `KEYLESS_OPTION_REQUIRES_KEY`
- `USAGE_EXCEEDED`
- the sentence `does not run a local browser` (`browser_option_refused`)

Anything else failed becomes `failed`. `success=True` returns `None`, including a schema that extracted zero rows.

## Honest HTTP

Same rules as the client: GET only, no embedded credentials, no private targets, no forwarded caller identity. Retry skips the keyless and usage codes above. A render with `html.success` not `true` raises `ContextDevTargetError` before an `AsyncCrawlResponse` exists. `arun` will still wrap that exception.

Crawl4AI's own anti-bot check can then mark a short successful HTML document as blocked (`success=False`) when the page is under about 5 KB and has little visible text. That decision happens after this package returns. It is not a Context.dev quota error.

## Benchmark

Four authenticated `arun` calls on 2026-12-10, **1 credit each**. No Playwright. Quote CSS schema.

| URL | Extracted | Markdown chars | HTML chars | Screenshot | Time |
|---|---:|---:|---:|---|---:|
| `quotes.toscrape.com/js/` | 10 | 1 666 | 8 940 | yes | 1.72 s |
| `quotes.toscrape.com/` | 10 | 4 375 | 11 021 | no | 2.13 s |
| `books.toscrape.com/` | 0 | 13 476 | 104 715 | no | 1.11 s |
| `news.ycombinator.com/` | 0 | 15 819 | 32 755 | no | 1.01 s |

Detail: [BENCHMARK.md](BENCHMARK.md).
