# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

- Readers of the monthly magazine "Ziarno Prawdy" who want to find a text again: an article, a poem, a story, the next episode of a series.
- Preachers and teachers who look for material for a sermon, a Bible study or Sunday school, usually by topic (tag), author or Bible character.

Phone and desktop are used equally; both must work equally well.

## Product Purpose

A search index of every issue of "Ziarno Prawdy" (2010 onward). The user searches by phrase or keyword, filters by category, form, series and year, and gets articles with issue, page and a direct link to the page in the issue PDF. Success: the user finds the text and opens it on the right page in a few seconds.

## Positioning

The magazine's own site lists PDFs by month only; nothing searches inside the archive. This index knows every article's title, category, form, series, tags and authors, understands Polish inflection, and deep-links to the PDF page.

## Operating Context

- Content comes from issue PDFs on ziarnoprawdy.pl ("Archiwum PDF", 2018+) and a Google Drive archive (2010–2025).
- Pages: the search page and one page per issue (`/numery/YYYY-MM/`), plus the issue archive.
- Static site on GitHub Pages, search in the browser. No server, no accounts.

## Capabilities and Constraints

- Stack is fixed by the codebase: Python build (Jinja2 templates in `src/ziarno_index/templates/`), plain CSS and JS, MiniSearch vendored, no npm.
- Search state lives in the URL; filters push history entries.
- Full article text is never indexed or shown; results link to the PDF.
- UI text is Polish.

## Brand Commitments

- Relationship to the editorial office: unofficial, not yet confirmed. The owner expects the editors to approve and wants to use the magazine's identity as far as possible.
- Magazine identity, observed (not a brief): wordmark "ZIARNO PRAWDY" in a heavy sans, slate blue (logo at ziarnoprawdy.pl/wp-content/uploads/2024/09/Untitled-1.png). Covers: full-bleed nature photography, wordmark on top, subline "Czasopismo chrześcijańskie · <miesiąc rok> · nie na sprzedaż", a light band at the bottom with "W TYM NUMERZE:" and the cover highlights.
- Standing preference (owner's choice, 2026-12-20): the index looks like one more page of ziarnoprawdy.pl: same logo, menu, link colour and plain WordPress-theme manner. ziarnoprawdy.pl alone sets the craft bar. Do not invent a separate visual identity.
- Tagline on the site: "Czasopismo, które zachęca". The magazine is free ("nie na sprzedaż", "Bezpłatna prenumerata").

## Evidence on Hand

- Real issue data: `data/issues/*.json`, fixtures in `tests/fixtures/data/issues/`.
- Cover thumbnails (231×300) hotlinked from ziarnoprawdy.pl via `issue.thumbnail_url`; issues only on Drive have none.
- No testimonials, usage numbers or endorsements exist; do not invent them.

## Product Principles

1. The text, not the interface: every screen ends in "open the PDF on page N".
2. Polish first: language, inflection, typography rules (quotes „…”, dashes).
3. Respect the source: the magazine's identity is borrowed with care, never parodied or replaced.
4. Works for a seventy-year-old on a phone and for a preacher at a desk.

## Accessibility & Inclusion

Readers include older people: readable default text size, strong contrast, large touch targets, keyboard and screen-reader support (WCAG 2.2 AA).
