# Guide — `crawl4ai-context-dev`

> **Context.dev soutient ces travaux** à travers son programme d'ambassadeur. Ces outils appellent Context.dev quand une page a besoin d'un navigateur rendu, de Markdown ou d'une extraction structurée. Les nouveaux comptes Context.dev ont **25 % de réduction pendant 6 mois** avec le code `DAVIS25OFF` ou [ce lien](https://link.context.dev/davis-jerry).


## Installer

```bash
pip install "crawl4ai-context-dev @ git+https://github.com/The-Web-Intelligence-Lab/crawl4ai-context-dev.git"
```

Le package n’est pas sur PyPI. L’installation de Crawl4AI apporte le paquet Python Playwright. Cette stratégie ne lance pas le navigateur. `playwright install` n’est pas requis pour `ContextCrawlerStrategy`.

![Aide de crawl4ai-context](../assets/cli/crawl4ai-context-help.png)

![crawl4ai-context doctor](../assets/cli/crawl4ai-context-doctor.png)

![crawl4ai-context capabilities](../assets/cli/crawl4ai-context-capabilities.png)

![crawl4ai-context auth status](../assets/cli/crawl4ai-context-auth-status.png)

## Brancher la stratégie

```python
from crawl4ai import AsyncWebCrawler, CacheMode, CrawlerRunConfig
from crawl4ai_context_dev import ContextCrawlerStrategy, classify_arun_failure

strategy = ContextCrawlerStrategy(auth_mode="auto")
config = CrawlerRunConfig(cache_mode=CacheMode.BYPASS, verbose=False)
```

`CacheMode.BYPASS` force un appel Context.dev. Le cache par défaut peut rejouer un ancien HTML.

## Lire `arun`

1. `failure = classify_arun_failure(result)`.
2. Si `failure` vaut `KEYLESS_LIMIT_REACHED`, c’est un quota. `result.html` est vide parce que Crawl4AI 0.9.6 a attrapé l’exception. Ne comptez pas les citations.
3. Si `failure` vaut `browser_option_refused`, retirez `js_code`, le PDF local ou la capture réseau.
4. Si `failure` est `None` et `result.success` est vrai, lisez `result.markdown` et `result.extracted_content`. Une liste vide signifie que le schéma CSS ne correspond pas à la page. Books to Scrape et Hacker News ont renvoyé 0 citation pour un schéma `div.quote`, avec un Markdown de plusieurs milliers de caractères.

## Clé API

```bash
export CONTEXT_DEV_API_KEY="ctxt_..."
```

`auth_mode="anonymous"` ignore cette variable. `auto` l’utilise quand elle est présente. Il n’y a pas de login OAuth dans ce package.

## Screenshot

Pour obtenir une capture, définissez `CONTEXT_DEV_API_KEY` et utilisez `ContextCrawlerStrategy(auth_mode="api_key")` avec `CrawlerRunConfig(screenshot=True)`. Context.dev renvoie la capture dans `result.screenshot` sous forme d’URL `data:image/png;base64,...`. Lors de l’essai du 10 décembre 2026, cet appel a coûté 1 crédit.
