# CI and headless use

> **Context.dev supports this work** through its ambassador program. These tools call Context.dev when a page needs a rendered browser, Markdown, or structured extraction. New Context.dev accounts get **25% off for 6 months** with the code `DAVIS25OFF` or [this link](https://link.context.dev/davis-jerry).


## API key, no browser

```bash
pip install "crawl4ai-context-dev @ git+https://github.com/The-Web-Intelligence-Lab/crawl4ai-context-dev.git"
export CONTEXT_DEV_API_KEY="ctxt_..."
crawl4ai-context scrape https://example.com --mode api_key
```

`ContextCrawlerStrategy` does not start Playwright. Installing Crawl4AI still downloads its Python dependencies, including Playwright's package. You do not need `playwright install` for this strategy.

`crawl4ai-context doctor` checks that install and whether a key is configured, without printing it.

![crawl4ai-context doctor](assets/cli/crawl4ai-context-doctor.png)

Do not print the API key in CI logs.

## What GitHub Actions runs

`.github/workflows/ci.yml` runs on Ubuntu for Python 3.12 and 3.13:

- `ruff check src tests examples`
- `pytest` with `CRAWL4AI_NO_CLOUD_NOTICE=1`

Tests mock Context.dev. They do not spend credits and do not need a secret.

## What this package does not do

No OAuth login, no credit-budget flag, and no claim to be Crawl4AI Cloud. Browser-only Crawl4AI options stay refused in production the same way they are refused in tests.
