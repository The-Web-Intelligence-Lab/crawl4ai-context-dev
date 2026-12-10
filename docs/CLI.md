# CLI — `crawl4ai-context`

The CLI renders one URL through `ContextCrawlerStrategy` and prints sizes. It does not run Crawl4AI's Markdown or CSS extraction. Use `arun` for that. It does not log in with OAuth.

## Commands

| Command | What it does | Credits |
|---|---|---|
| `crawl4ai-context --version` | Print `0.1.1` | 0 |
| `crawl4ai-context scrape URL [--mode anonymous\|api_key\|auto]` | Render HTML. Prints final URL, HTML size, and the synthetic-status header. | 0 keyless. 1 when the call is authenticated and succeeds. |

## Examples

```bash
crawl4ai-context scrape https://example.com --mode anonymous
crawl4ai-context scrape https://quotes.toscrape.com/js/ --mode auto
```

## Exit codes

| Code | Meaning |
|---|---|
| `0` | HTML was rendered. |
| `1` | API or client error. `KEYLESS_LIMIT_REACHED` prints `This is a quota failure, not an empty page.` on stderr. |
| `2` | Bad arguments. |

`arun()` does not use these exit codes. Crawl4AI catches the same errors and returns `success=False`. See [TROUBLESHOOTING.md](TROUBLESHOOTING.md).
