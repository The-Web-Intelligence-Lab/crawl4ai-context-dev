"""Small CLI: ``crawl4ai-context scrape URL``."""

from __future__ import annotations

import argparse
import asyncio
import sys

from . import __version__
from .errors import ContextDevAPIError, ContextDevError
from .strategy import ContextCrawlerStrategy


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="crawl4ai-context")
    parser.add_argument("--version", action="version", version=f"crawl4ai-context {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)
    scrape = sub.add_parser("scrape", help="Render one URL through Context.dev")
    scrape.add_argument("url")
    scrape.add_argument("--mode", choices=("anonymous", "api_key", "auto"), default="auto")
    args = parser.parse_args(argv)
    return asyncio.run(_scrape(args.url, auth_mode=args.mode))


async def _scrape(url: str, *, auth_mode: str) -> int:
    strategy = ContextCrawlerStrategy(auth_mode=auth_mode)
    try:
        page = await strategy.crawl(url)
    except ContextDevAPIError as exc:
        print(f"API error HTTP {exc.status_code} ({exc.error_code}): {exc}", file=sys.stderr)
        if exc.error_code == "KEYLESS_LIMIT_REACHED":
            print("This is a quota failure, not an empty page.", file=sys.stderr)
        return 1
    except ContextDevError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    finally:
        await strategy.aclose()
    print(f"url: {page.redirected_url}")
    print(f"html_chars: {len(page.html)}")
    print(f"status_is_synthetic: {page.response_headers.get('x-context-dev-status-is-synthetic')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
