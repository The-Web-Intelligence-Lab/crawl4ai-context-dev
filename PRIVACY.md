# Privacy — `crawl4ai-context-dev`

> **Context.dev supports this work** through its ambassador program. These tools call Context.dev when a page needs a rendered browser, Markdown, or structured extraction. New Context.dev accounts get **25% off for 6 months** with the code `DAVIS25OFF` or [this link](https://link.context.dev/davis-jerry).


**Effective date:** 2026-12-10

## Independence

This package is maintained under Web Intelligence Lab. It is not an official product of Context.dev, Crawl4AI, or Crawl4AI Cloud.

## Telemetry

The package sends no analytics to Web Intelligence Lab. Crawl4AI itself may print a cloud notice on stderr. Set `CRAWL4AI_NO_CLOUD_NOTICE=1` to hide it. That notice is Crawl4AI's, not this package's.

A crawl sends the target URL and format flags to `https://api.context.dev/v1/web/scrape` only when the strategy runs. `CacheMode` can skip that call.

## Data sent to Context.dev

The URL, `formats.html`, and `formats.screenshot` when you set `screenshot=True`. In `api_key` mode the Bearer token is sent and the workspace is billed. Anonymous mode sends no token.

The caller's user agent, cookies, and authorization headers are not forwarded. Do not put secrets in the target URL.

## What is stored

This package does not write API keys or tokens to disk.

## Logs

The CLI prints the final URL, HTML size, and the synthetic-status flag. It does not print the API key.
