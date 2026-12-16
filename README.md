# crawl4ai-context-dev

<p align="center">
  <img src="docs/assets/banner.svg" alt="crawl4ai-context-dev — Context.dev strategy for Crawl4AI" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/The-Web-Intelligence-Lab/crawl4ai-context-dev/actions/workflows/ci.yml">
    <img src="https://github.com/The-Web-Intelligence-Lab/crawl4ai-context-dev/actions/workflows/ci.yml/badge.svg" alt="CI" />
  </a>
  <img src="https://img.shields.io/badge/Python-3.11%20%7C%203.12%20%7C%203.13-2563EB?logo=python&logoColor=white" alt="Python 3.11–3.13" />
  <img src="https://img.shields.io/badge/Crawl4AI-0.7%2B-0EA5E9" alt="Crawl4AI 0.7+" />
  <img src="https://img.shields.io/badge/License-Apache--2.0-0F172A" alt="License Apache-2.0" />
  <img src="https://img.shields.io/badge/Auth-Keyless%20%7C%20API%20Key-1D4ED8" alt="Keyless or API key" />
</p>

<p align="center">
  <strong>Give Crawl4AI rendered HTML without launching its local Playwright browser.</strong>
</p>

Crawl4AI users may need JavaScript-rendered pages but not want to install or operate a local browser for every deployment. `crawl4ai-context-dev` supplies rendered HTML through [Context.dev](https://www.context.dev/), a hosted web extraction API, while Crawl4AI continues to build Markdown and run its extraction strategies.

This is an independent Web Intelligence Lab package, not an official Crawl4AI or Context.dev project. The current repository release is `0.1.3`; it is not published on PyPI yet.

<p align="center">
  <a href="#60-second-quickstart-zero-account">Quickstart</a> ·
  <a href="docs/CLI.md">CLI</a> ·
  <a href="docs/SETTINGS.md">Strategy &amp; result fields</a> ·
  <a href="docs/ARCHITECTURE.md">Architecture &amp; benchmark</a> ·
  <a href="docs/TROUBLESHOOTING.md">Troubleshooting</a> ·
  <a href="README.fr.md">Version française</a>
</p>

---

> **Independent community project.** `crawl4ai-context-dev` is an open-source package from **Web Intelligence Lab**. It is not maintained by Context.dev or by Crawl4AI. Crawl4AI Cloud is a separate hosted product. This package does not modify Crawl4AI core and does not speak for that cloud. The maintainer (Jerry Davis NDJANA MENGUE) is a Context.dev ambassador. The write-up stays technically neutral.

This package is not on PyPI yet. Install it from GitHub.

---

## Why `crawl4ai-context-dev`?

- **Strategy swap, same pipeline.** Pass `ContextCrawlerStrategy` to `AsyncWebCrawler(crawler_strategy=...)`. `arun()` still produces Markdown and can run `JsonCssExtractionStrategy` on the HTML.
- **No local browser.** The strategy does not launch Playwright. `js_code`, local PDF, iframe walking, and network-log options are refused before the request.
- **Zero-account start.** `auth_mode="anonymous"` sends no `Authorization` header and ignores `CONTEXT_DEV_API_KEY`.
- **API key when keyless is exhausted.** `api_key` or `auto`. An authenticated failure is raised. It is not rewritten as an anonymous retry.
- **Honest status.** `status_code` is a synthetic `200`. The header `x-context-dev-status-is-synthetic: true` says the target status is unknown. A requested `user_agent` is not sent to the target. The header `x-context-dev-user-agent-ignored: true` records that.
- **Quota is not an empty extraction.** Crawl4AI 0.9.6 catches strategy exceptions and returns `success=False` with `html=""`. `classify_arun_failure(result)` reads that text and returns `KEYLESS_LIMIT_REACHED` or `browser_option_refused`. An extraction list of length 0 on `success=True` is a real miss for that schema.

## Evidence and boundaries

On `https://quotes.toscrape.com/js/`, the repository's recorded 2026-12-10 comparison found **10** extracted quotes with the Context strategy. Other pages returned successful responses with zero quotes when the schema did not match them. The result demonstrates the rendering path, not universal success. The strategy does not provide local Playwright actions, `js_code`, iframe walking, or network-log capture.

---

## 60-second quickstart (zero account)

```bash
pip install "crawl4ai-context-dev @ git+https://github.com/The-Web-Intelligence-Lab/crawl4ai-context-dev.git"
crawl4ai-context doctor
crawl4ai-context capabilities
crawl4ai-context test --mode anonymous --json
crawl4ai-context scrape https://quotes.toscrape.com/js/ --mode anonymous --json
```

![crawl4ai-context --help](docs/assets/cli/crawl4ai-context-help.png)

![crawl4ai-context doctor](docs/assets/cli/crawl4ai-context-doctor.png)

![crawl4ai-context capabilities](docs/assets/cli/crawl4ai-context-capabilities.png)

> **Keyless note.** Anonymous access follows Context.dev's IP, VPN, and daily quota rules (`KEYLESS_UNAVAILABLE`, `KEYLESS_LIMIT_REACHED`). Switch with `CONTEXT_DEV_API_KEY` and `--mode api_key`.
>
> **Empty page versus quota.** Count extracted items only when `result.success` is true and `classify_arun_failure(result)` is `None`.

### Option 1 — `arun` plus local CSS extraction

```python
import asyncio
import json
from crawl4ai import AsyncWebCrawler, CacheMode, CrawlerRunConfig, JsonCssExtractionStrategy
from crawl4ai_context_dev import ContextCrawlerStrategy, classify_arun_failure

schema = {
    "name": "Quotes",
    "baseSelector": "div.quote",
    "fields": [
        {"name": "text", "selector": "span.text", "type": "text"},
        {"name": "author", "selector": "small.author", "type": "text"},
    ],
}

async def main() -> None:
    strategy = ContextCrawlerStrategy(auth_mode="anonymous")
    config = CrawlerRunConfig(
        cache_mode=CacheMode.BYPASS,
        extraction_strategy=JsonCssExtractionStrategy(schema),
        verbose=False,
    )
    async with AsyncWebCrawler(crawler_strategy=strategy, verbose=False) as crawler:
        result = await crawler.arun("https://quotes.toscrape.com/js/", config=config)
    failure = classify_arun_failure(result)
    if failure:
        print(failure)  # KEYLESS_LIMIT_REACHED is not zero quotes
        return
    print(json.loads(result.extracted_content or "[]"))
    print(result.markdown)

asyncio.run(main())
```

Set `CacheMode.BYPASS` while you are measuring. Crawl4AI's default cache can replay an older HTML and skip Context.dev.

### Option 2 — Screenshot on the same call

Screenshots require an API key. Set `CONTEXT_DEV_API_KEY` and replace the strategy and config in Option 1 before creating the crawler.

```python
strategy = ContextCrawlerStrategy(auth_mode="api_key")
config = CrawlerRunConfig(cache_mode=CacheMode.BYPASS, screenshot=True, verbose=False)
```

`result.screenshot` is a `data:image/png;base64,...` URL when Context.dev returns one. On the 2026-12-10 benchmark this stayed inside the same **1 credit** HTML call. It is not a local Playwright screenshot.

Measured on `quotes.toscrape.com/js/`: **10** extracted quotes, **1 666** Markdown characters, screenshot present, **1.72 s**, **1 credit**. Books to Scrape and Hacker News returned `success=True` and **0** quotes because the schema looks for `div.quote`. That zero is a schema miss, not a failed render. Table: [docs/BENCHMARK.md](docs/BENCHMARK.md).

---

## Upgrade to an API key (no schema rewrite)

```bash
export CONTEXT_DEV_API_KEY="ctxt_..."
crawl4ai-context scrape https://quotes.toscrape.com/js/ --mode api_key
```

Or `ContextCrawlerStrategy(auth_mode="api_key", api_key=...)`.

This package does not ship an OAuth browser login. That command stays `scrapy-context auth login`. Here, `crawl4ai-context auth set-key` stores an API key in the OS keyring (`pip install 'crawl4ai-context-dev[auth]'`). `auto` and `api_key` read it when `CONTEXT_DEV_API_KEY` is unset. The CLI never prints the key.

![crawl4ai-context auth status](docs/assets/cli/crawl4ai-context-auth-status.png)

The header `x-context-dev-credits-consumed` is the integer Context.dev reported.

| Mode | Credential | Reads `CONTEXT_DEV_API_KEY`? | After `401` / `402` |
|---|---|---|---|
| `"anonymous"` | None | No | Stays anonymous. `arun` stores the error on the result. |
| `"api_key"` | Argument or env | Yes | Raised inside the strategy. `arun` reports `success=False`. |
| `"auto"` | Env if set, otherwise anonymous | Only when the variable is set | Same. No silent downgrade. |

---

## What `arun` actually returns

| Check | Success | Quota or refused browser option |
|---|---|---|
| `result.success` | `True` | `False` |
| `result.html` | Rendered document | `""` |
| `classify_arun_failure(result)` | `None` | `KEYLESS_LIMIT_REACHED` or `browser_option_refused` |
| `result.markdown` | Crawl4AI Markdown | Do not treat it as the page |
| `result.extracted_content` | JSON for your schema, possibly `[]` | Do not count it |
| `result.response_headers["x-context-dev-status-is-synthetic"]` | `"true"` | Header may be absent |
| `result.screenshot` | Data URL if `screenshot=True` and the provider returned one | `None` |

Crawl4AI also flags pages under about 5 KB with fewer than 50 visible characters as anti-bot blocks, even when Context.dev returned HTML. Catalog and article pages in the benchmark are above that line. A tiny fixture is not a fair success check.

`update_user_agent()` records the request and does not send that string to the target.

---

## CLI captures

Local run of `crawl4ai-context` 0.1.2. No API key was set in that shell, and none is shown.

![crawl4ai-context --help](docs/assets/cli/crawl4ai-context-help.png)

![crawl4ai-context doctor](docs/assets/cli/crawl4ai-context-doctor.png)

![crawl4ai-context capabilities](docs/assets/cli/crawl4ai-context-capabilities.png)

![crawl4ai-context auth status](docs/assets/cli/crawl4ai-context-auth-status.png)

## Documentation

## Ambassador disclosure

The maintainer is a Context.dev ambassador and may receive compensation or account benefits from qualifying referrals. New Context.dev accounts may receive 25% off for six months with code `DAVIS25OFF` or [this referral link](https://link.context.dev/davis-jerry). This does not imply official Context.dev or Crawl4AI maintenance.

- [CLI](docs/CLI.md) — `crawl4ai-context scrape`, exit codes, flags.
- [Strategy and result fields](docs/SETTINGS.md) — constructor, config flags that are honored or refused.
- [Architecture and benchmark](docs/ARCHITECTURE.md) — flow, synthetic status, why `arun` swallows exceptions.
- [Troubleshooting](docs/TROUBLESHOOTING.md) — quota, empty schemas, anti-bot false positives, `js_code`.
- [CI and headless use](docs/DEPLOYMENT.md) — API key in CI, what the workflow runs.
- [Benchmark table](docs/BENCHMARK.md) — four live sites.
- [Security](SECURITY.md) and [Privacy](PRIVACY.md).
- [Example](examples/arun_example.py).
- [Version française](README.fr.md).

---

## Contributing and license

See [CONTRIBUTING.md](CONTRIBUTING.md). Licensed under Apache-2.0. See [LICENSE](LICENSE).
