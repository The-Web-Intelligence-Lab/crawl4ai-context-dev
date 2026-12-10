"""Independent Crawl4AI strategy for Context.dev."""

from .client import AsyncContextScraper
from .errors import (
    ContextDevAPIError,
    ContextDevConfigurationError,
    ContextDevError,
    ContextDevTargetError,
    ContextDevUnsupportedRequestError,
)
from .strategy import ContextCrawlerStrategy, classify_arun_failure

__version__ = "0.1.1"
__all__ = [
    "AsyncContextScraper",
    "ContextCrawlerStrategy",
    "classify_arun_failure",
    "ContextDevAPIError",
    "ContextDevConfigurationError",
    "ContextDevError",
    "ContextDevTargetError",
    "ContextDevUnsupportedRequestError",
    "__version__",
]
