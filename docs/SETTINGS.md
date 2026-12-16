# Strategy arguments and `arun` fields

> **Context.dev supports this work** through its ambassador program. These tools call Context.dev when a page needs a rendered browser, Markdown, or structured extraction. New Context.dev accounts get **25% off for 6 months** with the code `DAVIS25OFF` or [this link](https://link.context.dev/davis-jerry).


`crawl4ai-context capabilities` is the short list of formats behind these arguments. Markdown and CSS extraction stay inside `arun`, not in this list.

![crawl4ai-context capabilities](assets/cli/crawl4ai-context-capabilities.png)

The strategy calls [`POST /v1/web/scrape`](https://docs.context.dev/scrape/overview) directly through HTTPX. It does not require the Context.dev Python SDK. [Keyless access](https://docs.context.dev/keyless) covers rendered HTML. Screenshots require an API key. With `auto`, a missing key leaves the request anonymous.

## `ContextCrawlerStrategy`

| Argument | Default | Effect |
|---|---|---|
| `auth_mode` | `"auto"` | `anonymous`, `api_key`, or `auto` |
| `api_key` | `None` | Explicit key. Forbidden when `auth_mode="anonymous"`. |
| `base_url` | `https://api.context.dev/v1` | HTTPS only, except loopback tests |
| `timeout` | `120` | Seconds for the Context.dev call |
| `block_private_urls` | `True` | Refuse localhost, `.local`, and non-public IPs |

## `CrawlerRunConfig` flags this strategy understands

| Flag | Behavior |
|---|---|
| `screenshot=True` | Asks Context.dev for a screenshot data URL on the same scrape. Not a Playwright screenshot. |
| `cache_mode` | Honored by Crawl4AI before the strategy runs. Use `CacheMode.BYPASS` when you need a fresh Context.dev call. |
| `extraction_strategy` | Honored by Crawl4AI after HTML returns. `JsonCssExtractionStrategy` runs locally. |
| `user_agent` | Crawl4AI calls `update_user_agent`. The string is not sent to the target. Response header `x-context-dev-user-agent-ignored: true`. |

## Refused config flags

`js_code`, `pdf`, `capture_mhtml`, `process_iframes`, `capture_network_requests`, `capture_console_messages`, `simulate_user`, `magic`, `scan_full_page`.

The strategy raises `ContextDevUnsupportedRequestError` before the network call. `arun` in Crawl4AI 0.9.6 catches it. `classify_arun_failure(result)` returns `browser_option_refused`.

## Headers on a successful strategy response

| Header | Meaning |
|---|---|
| `x-context-dev-status-is-synthetic` | `true`. `status_code` 200 is not the target's status. |
| `x-context-dev-auth-mode` | `anonymous` or `api_key` |
| `x-context-dev-request-id` | Provider request id |
| `x-context-dev-credits-consumed` | Digits, when Context.dev sent `key_metadata.credits_consumed` |
| `x-context-dev-user-agent-ignored` | `true` after `update_user_agent` |

`AsyncCrawlResponse.redirected_url` is the final URL Context.dev returned.
