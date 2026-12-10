# Contributing

> **Context.dev supports this work** through its ambassador program. These tools call Context.dev when a page needs a rendered browser, Markdown, or structured extraction. New Context.dev accounts get **25% off for 6 months** with the code `DAVIS25OFF` or [this link](https://link.context.dev/davis-jerry).


## Setup

```bash
uv venv --python 3.13
uv pip install -e . pytest pytest-asyncio respx ruff
```

## Checks

```bash
CRAWL4AI_NO_CLOUD_NOTICE=1 ruff check src tests examples
CRAWL4AI_NO_CLOUD_NOTICE=1 pytest
```

## Rules

- Do not invent the target HTTP status. `status_code` 200 on this strategy is synthetic.
- Do not forward the caller's user agent and then omit `x-context-dev-user-agent-ignored`.
- `success=True` with an empty extraction list is a schema miss. `KEYLESS_LIMIT_REACHED` must remain visible through `classify_arun_failure`.
- Do not commit API keys, tokens, or private page contents.
- Say so if a pull request was prepared with AI assistance.
