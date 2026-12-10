# Troubleshooting

> **Context.dev supports this work** through its ambassador program. These tools call Context.dev when a page needs a rendered browser, Markdown, or structured extraction. New Context.dev accounts get **25% off for 6 months** with the code `DAVIS25OFF` or [this link](https://link.context.dev/davis-jerry).


## `classify_arun_failure` returns `KEYLESS_LIMIT_REACHED`

`result.success` is false and `result.html` is empty. Do not count quotes. Leave the VPN used for keyless testing, or set `CONTEXT_DEV_API_KEY` and `auth_mode="api_key"`.

The CLI exits 1 with the same message. `arun` does not exit. It returns the failed result. `crawl4ai-context auth status` shows whether a key is visible to the process, without printing it.

![crawl4ai-context auth status](assets/cli/crawl4ai-context-auth-status.png)

## `browser_option_refused`

The config asked for `js_code`, a local PDF, iframe processing, network capture, `magic`, `simulate_user`, or `scan_full_page`. Remove that flag. Context.dev is not a local Playwright session.

## Zero extracted items and `success=True`

The schema did not match. Books to Scrape and Hacker News returned 0 quotes with a `div.quote` schema while Markdown was thousands of characters. Change `baseSelector` to the repeating element on that site. Do not switch providers to "fix" a schema miss.

## `success=False` and the message says `Blocked by anti-bot` or `minimal_text`

Crawl4AI's structural check rejected a small HTML body after Context.dev returned it. Pages under about 5 KB with fewer than 50 visible characters trip it. The benchmark catalog pages did not. This is not `KEYLESS_LIMIT_REACHED`.

## Stale HTML

`CacheMode.ENABLED` can skip the strategy. Set `CacheMode.BYPASS` when the measurement must hit Context.dev.

## `user_agent` seems ignored

It is ignored on purpose. The response header `x-context-dev-user-agent-ignored: true` says so. Context.dev renders with its own browser.
