---
version: 1
slug: "src-ziarno-index-templates-home-html"
primary_target: "src/ziarno_index/templates/home.html"
related_targets: ["src/ziarno_index/templates/issue.html","src/ziarno_index/templates/archive.html","src/ziarno_index/templates/base.html","src/ziarno_index/static/style.css"]
---

# Surface: search page, issue pages, issue archive

Scope: `templates/home.html` (search), `issue.html`, `archive.html`, shared `base.html` and `static/style.css`. Mode: Operate (search and browse). Audience, job and constraints: see PRODUCT.md.

## Direction contract

THESIS: The index is one more page of ziarnoprawdy.pl, not a separate product. It refuses its own branding; the magazine's site is the shell and the craft bar.

OWN-WORLD: White ground, the slate wordmark logo (#2c4a63) left, plain text menu right, slate links and one slate fill for primary state, light grey (#f6f7f8) for the filter panel and footer, hairline #e2e2e2 rules. System sans, 18px base, no ornament.

STORY: A reader or preacher types a topic, narrows by category, form, series or year, sees each text with its issue and page, and opens the PDF on that page.

FIRST VIEWPORT: Site header (logo + tagline, menu: Bezpłatna prenumerata, Archiwum PDF, Wyszukiwarka, Archiwum numerów, Kontakt). Centered 46rem column: H1, one-line intro, full-width search box, filter panel of selects in a grid, result count, flat result list with cover thumbnail, title link, issue and page line.

FORM: canon (standing exit, chosen by the owner after seeing prototypes A, B, C in `design/directions/`); seed:d30121e70ad43601.

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance
