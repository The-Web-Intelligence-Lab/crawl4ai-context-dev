# crawl4ai-context-dev

<p align="center">
  <img src="docs/assets/banner.svg" alt="crawl4ai-context-dev — stratégie Context.dev pour Crawl4AI" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/The-Web-Intelligence-Lab/crawl4ai-context-dev/actions/workflows/ci.yml">
    <img src="https://github.com/The-Web-Intelligence-Lab/crawl4ai-context-dev/actions/workflows/ci.yml/badge.svg" alt="CI" />
  </a>
  <img src="https://img.shields.io/badge/Python-3.11%20%7C%203.12%20%7C%203.13-2563EB?logo=python&logoColor=white" alt="Python 3.11–3.13" />
  <img src="https://img.shields.io/badge/Crawl4AI-0.7%2B-0EA5E9" alt="Crawl4AI 0.7+" />
  <img src="https://img.shields.io/badge/Licence-Apache--2.0-0F172A" alt="Licence Apache-2.0" />
  <img src="https://img.shields.io/badge/Auth-Keyless%20%7C%20Clé%20API-1D4ED8" alt="Keyless ou clé API" />
</p>

<p align="center">
  <strong>Donnez à Crawl4AI du HTML rendu sans lancer le navigateur Playwright local.</strong>
</p>

Les utilisateurs de Crawl4AI peuvent avoir besoin de pages JavaScript sans vouloir installer ni opérer un navigateur local dans chaque déploiement. `crawl4ai-context-dev` fournit le HTML rendu via [Context.dev](https://www.context.dev/), une API hébergée d'extraction Web, tandis que Crawl4AI produit le Markdown et exécute ses stratégies d'extraction.

Il s'agit d'un package indépendant de Web Intelligence Lab, et non d'un projet officiel de Crawl4AI ou Context.dev. La version du dépôt est `0.1.2` et le package n'est pas encore publié sur PyPI.

<p align="center">
  <a href="README.md">English README</a> ·
  <a href="docs/CLI.md">CLI</a> ·
  <a href="docs/SETTINGS.md">Stratégie et champs</a> ·
  <a href="docs/ARCHITECTURE.md">Architecture et mesures</a> ·
  <a href="docs/fr/GUIDE.md">Guide français</a>
</p>

---

> **Projet communautaire indépendant.** `crawl4ai-context-dev` est un package open source de **Web Intelligence Lab**. Il n’est pas maintenu par Context.dev ni par Crawl4AI. Crawl4AI Cloud est un produit hébergé distinct. Ce package ne modifie pas le cœur de Crawl4AI et ne parle pas au nom de ce cloud. Le mainteneur (Jerry Davis NDJANA MENGUE) est ambassadeur Context.dev.

Le package n’est pas encore sur PyPI. Installez-le depuis GitHub.

---

## Pourquoi ce package

- **Même pipeline, autre stratégie.** `AsyncWebCrawler(crawler_strategy=ContextCrawlerStrategy(...))`. `arun()` construit le Markdown et peut appliquer `JsonCssExtractionStrategy`.
- **Pas de navigateur local.** `js_code`, PDF local, iframes et journal réseau sont refusés avant l’appel.
- **Démarrage sans compte.** `auth_mode="anonymous"` n’envoie pas `Authorization` et ignore `CONTEXT_DEV_API_KEY`.
- **Clé API ensuite.** `api_key` ou `auto`. Pas de repli anonyme après un échec authentifié.
- **Statut honnête.** `status_code` 200 est synthétique (`x-context-dev-status-is-synthetic: true`). Un `user_agent` demandé n’est pas envoyé au site (`x-context-dev-user-agent-ignored: true`).
- **Le quota n’est pas une extraction vide.** Crawl4AI 0.9.6 attrape l’exception et renvoie `success=False` avec `html=""`. `classify_arun_failure(result)` retrouve `KEYLESS_LIMIT_REACHED` ou `browser_option_refused`. Une liste d’extraction de longueur 0 avec `success=True` est un vrai raté de schéma.

## Preuve et limites

Sur `https://quotes.toscrape.com/js/`, la comparaison enregistrée le 2026-12-10 trouve **10** citations avec la stratégie Context. D'autres pages ont répondu avec succès mais zéro citation lorsque le schéma ne correspondait pas. La stratégie ne fournit pas les actions Playwright locales, `js_code`, le parcours des iframes ou la capture des journaux réseau.

---

## Démarrage en 60 secondes

```bash
pip install "crawl4ai-context-dev @ git+https://github.com/The-Web-Intelligence-Lab/crawl4ai-context-dev.git"
crawl4ai-context scrape https://quotes.toscrape.com/js/ --mode anonymous
```

![Aide de crawl4ai-context](docs/assets/cli/crawl4ai-context-help.png)

![crawl4ai-context doctor](docs/assets/cli/crawl4ai-context-doctor.png)

![crawl4ai-context capabilities](docs/assets/cli/crawl4ai-context-capabilities.png)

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
    if classify_arun_failure(result):
        print(classify_arun_failure(result))
        return
    print(json.loads(result.extracted_content or "[]"))

asyncio.run(main())
```

Utilisez `CacheMode.BYPASS` pendant les mesures. Le cache de Crawl4AI peut rejouer un ancien HTML et ne pas appeler Context.dev.

Le 2026-12-10 sur `/js/` : **10** citations extraites, **1 666** caractères de Markdown, screenshot présent, **1,72 s**, **1 crédit**. Books to Scrape et Hacker News ont réussi avec **0** citation : le schéma cherche `div.quote`, qui n’existe pas sur ces pages. Tableau : [docs/BENCHMARK.md](docs/BENCHMARK.md).

---

## Passer à une clé API

```bash
export CONTEXT_DEV_API_KEY="ctxt_..."
crawl4ai-context scrape https://quotes.toscrape.com/js/ --mode api_key
```

Pas de login OAuth dans ce package. `crawl4ai-context auth status` indique si une clé est présente, sans l’afficher.

![crawl4ai-context auth status](docs/assets/cli/crawl4ai-context-auth-status.png)

L’en-tête `x-context-dev-credits-consumed` porte l’entier renvoyé par Context.dev.

| Mode | Identifiant | Lit `CONTEXT_DEV_API_KEY` ? | Après `401` / `402` |
|---|---|---|---|
| `"anonymous"` | Aucun | Non | `arun` range l’erreur dans le résultat |
| `"api_key"` | Argument ou variable | Oui | `success=False`, HTML vide |
| `"auto"` | Variable si elle existe, sinon anonyme | Seulement si elle est définie | Pas de bascule silencieuse |

---

## Documentation

- [CLI](docs/CLI.md)
- [Stratégie et champs du résultat](docs/SETTINGS.md)
- [Architecture et mesures](docs/ARCHITECTURE.md)
- [Dépannage](docs/TROUBLESHOOTING.md)
- [Guide français détaillé](docs/fr/GUIDE.md)
- [Confidentialité](PRIVACY.md)

Licence Apache-2.0. Voir [LICENSE](LICENSE).
