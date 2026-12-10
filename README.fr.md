# crawl4ai-context-dev

Stratégie Crawl4AI indépendante pour Context.dev. Elle ne modifie pas le cœur de Crawl4AI et ne prétend pas représenter Crawl4AI Cloud. Projet de [The Web Intelligence Lab](https://github.com/The-Web-Intelligence-Lab).

```bash
pip install crawl4ai-context-dev
crawl4ai-context scrape https://example.com --mode anonymous
```

Une page rendue sans correspondance reste un succès. `KEYLESS_LIMIT_REACHED` lève `ContextDevAPIError`. Le `status_code` 200 est synthétique. Les options qui exigeraient un navigateur local (`js_code`, PDF, capture réseau) sont refusées.
