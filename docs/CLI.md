# CLI — `crawl4ai-context`

> **Context.dev supports this work** through its ambassador program. These tools call Context.dev when a page needs a rendered browser, Markdown, or structured extraction. New Context.dev accounts get **25% off for 6 months** with the code `DAVIS25OFF` or [this link](https://link.context.dev/davis-jerry).


Local commands for the Crawl4AI strategy. They render through Context.dev and print counts. Crawl4AI Markdown and CSS extraction stay on `arun`. OAuth PKCE login remains `scrapy-context auth login`.

## Commands

| Command | What it does | Credits |
|---|---|---|
| `crawl4ai-context --version` / `version` | Print the package version | 0 |
| `crawl4ai-context doctor [--json]` | Python, Crawl4AI, httpx, whether an env key or a stored key exists. Never prints the key. | 0 |
| `crawl4ai-context capabilities [--json]` | HTML and screenshot flags this package sends | 0 |
| `crawl4ai-context test [--url URL] [--screenshot] [--mode MODE] [--json]` | One render. Default URL `https://example.com`. | 0 keyless. 1 if authenticated and the render succeeds. |
| `crawl4ai-context scrape URL [--screenshot] [--mode MODE] [--json]` | Same render, URL is required | Same |
| `crawl4ai-context auth status [--json]` | Env key set? Stored key set? | 0 |
| `crawl4ai-context auth set-key` | Hidden prompt into the OS keyring. Needs `pip install 'crawl4ai-context-dev[auth]'`. | 0 |
| `crawl4ai-context auth remove-key` | Deletes that stored key | 0 |

`auto` and `api_key` read, in order: the `api_key` argument, `CONTEXT_DEV_API_KEY`, then the key stored by `auth set-key`. `anonymous` reads none of them.

## Examples

```bash
crawl4ai-context doctor --json
crawl4ai-context capabilities
crawl4ai-context test --mode anonymous --json
# Set CONTEXT_DEV_API_KEY first. Screenshots require authentication.
crawl4ai-context scrape https://quotes.toscrape.com/js/ --screenshot --mode api_key --json
```

![crawl4ai-context --help](assets/cli/crawl4ai-context-help.png)

![crawl4ai-context doctor](assets/cli/crawl4ai-context-doctor.png)

![crawl4ai-context capabilities](assets/cli/crawl4ai-context-capabilities.png)

![crawl4ai-context auth status](assets/cli/crawl4ai-context-auth-status.png)

`--json` prints one object. A quota error is `{"ok": false, "empty_page": false, "error_code": "KEYLESS_LIMIT_REACHED"}` and exit `1`. `arun()` does not use these exit codes. Crawl4AI catches the same errors and returns `success=False`. See [TROUBLESHOOTING.md](TROUBLESHOOTING.md).

## Exit codes

| Code | Meaning |
|---|---|
| `0` | HTML was rendered. |
| `1` | API or client error. `KEYLESS_LIMIT_REACHED` prints `This is a quota failure, not an empty page.` on stderr. |
| `2` | Bad arguments. |

`arun()` does not use these exit codes. Crawl4AI catches the same errors and returns `success=False`. See [TROUBLESHOOTING.md](TROUBLESHOOTING.md).
