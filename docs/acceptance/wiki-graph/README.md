# PAIR-KB · Wiki & Graph UI/UX Acceptance Baseline

**2026-12-08 · Independent acceptance assets · Synthetic engineering data only**

This directory records the approved UI/UX acceptance baseline for Wiki and Graph. It is not a replacement product, a production implementation, or an end-to-end sign-off.

## Start here

- [Source-level benchmark (Markdown)](source-benchmark.md): pinned GitHub sources, existing implementation inventory, WeKnora algorithm reuse, DSH component and theme mapping, React/Cordis integration candidates, visual/performance acceptance gates.
- [Interactive acceptance prototype](index.html): standalone HTML, no backend or CDN required. Download the raw file and open it in a browser (GitHub's blob viewer displays source, not a running app).
- [Formatted report (HTML)](source-benchmark.html): standalone report for offline reading.
- [Browser smoke test](browser-smoke-test.py) and [recorded test output](browser-smoke-test.log).

The prototype shares one synthetic dataset across Wiki, Entity and Evidence graphs (18 Wiki pages, 78 page links, 28 semantic relations, 7 sources). It uses deterministic domain grouping, not a production port of Louvain. The report distinguishes visible GitHub legacy code, historical package evidence, unknown local implementations, and prototype behavior.

## Reproduce the browser acceptance test

From this directory, using Python 3 with UTF-8 and Playwright:

```sh
python -m pip install playwright
python -m playwright install chromium
python -X utf8 browser-smoke-test.py
```

An installed Chromium can be selected with the CHROMIUM_PATH environment variable. The script generates six screenshots in test-output/ (wiki.png, graph.png, entity-evidence.png, wiki-dark.png, mobile.png, mobile-graph.png). The original PNG/ZIP binaries are not included in this PR because the current transfer interface cannot send them; regenerate screenshots locally. The five original text assets are byte-identical to the approved delivery (Git blob hashes verified). The smoke test was rerun successfully before submission, matching the recorded log. It loads the complete HTML using page.set_content, not file:// navigation.

## Production acceptance boundaries

- Preserve existing ingestion, Wiki, graph, version, original-document and evidence services; inventory the active implementation before changing anything.
- Validate the actual React/Cordis integration, upstream compatibility, permissions, real authorized engineering data, graph limits and performance on the signed production package separately.
- Do not treat synthetic evidence, a UI prototype, or a historical signed package as current production acceptance.
- Do not commit real source documents, credentials, or knowledge database contents.

Related: [UI/UX specification](../../06-ui-ux.md) and [roadmap & acceptance](../../07-roadmap-acceptance.md).
