# Ziarno Prawdy Index

Search for articles of the monthly magazine "Ziarno Prawdy" (ziarnoprawdy.pl). A user searches by phrase or keyword, filters by category, form, series and year, and gets a list of articles with issue, page and a link to the issue PDF. The site UI is in Polish.

Vocabulary (Issue, Article, Series, Episode, Tag…) is defined in `GLOSSARY.md`. Use those terms in code, issues and commits.

## Data

- `data/issues/YYYY-MM.json`: one file per issue, schema `ziarno-prawdy/issue/1.0` (`.claude/skills/extract-magazine/schema.json`). These files are the single source of truth.
- `data/tags.md`: the tag vocabulary. New tags arrive as `warnings` in issue JSON; the agent that opens the PR adds them here (or replaces them with vocabulary tags), and a human reviews the diff.
- Indexed fields: `title`, `title_clean`, `title_variants`, `tags`, `authors`, `series`, `notes`. Full article text is never indexed or vectorized.
- `issue.urls`: ziarnoprawdy.pl links first, then the Google Drive link. The site links only to ziarnoprawdy.pl; the Drive link stays in the data but is never shown. PDF page anchor: `#page=N`.
- `issue.thumbnail_url`: the cover thumbnail the skill copies from the issue's entry on ziarnoprawdy.pl; absent for issues only on Drive.
- PDF sources: ziarnoprawdy.pl "Archiwum PDF" (2018+, gaps and wrong labels) and the canonical Google Drive folder named in the `extract-magazine` skill (2010–2025, private).

## Architecture

- Static site on GitHub Pages, built in CI from `data/`. Search runs in the browser (MiniSearch); no server. See `docs/adr/0002-static-site-on-github-pages.md`. Pages serves the `gh-pages` branch; each pull request gets a preview at `/pr-preview/pr-N/` (`docs/adr/0004-pages-from-gh-pages-branch-with-pr-previews.md`).
- Build is Python (`uv`): validate JSON, build the index, render pages with Jinja2. Frontend is plain JS with MiniSearch, no npm.
- Polish inflection: a build-time `form → lemma` map from Morfeusz2, applied to both index and query; fuzzy and prefix matching as fallback. The map ships as `api/form-map.json`; the tokenization rule is written down in `ziarno_index.morphology` and mirrored in `static/search.js`, so change both together. See `docs/adr/0003-polish-morphology-via-build-time-form-map.md`.
- "API" = static JSON published with the site: `api/issues.json`, `api/issues/YYYY-MM.json`, `api/search-index.json`, `api/form-map.json`, `api/series.json` (the search index and the form map are internal to the search page).
- Pages: the search page and one page per issue (`/numery/YYYY-MM/`). No page per article.
- Search state lives in the URL query string: `q`, `kategoria`, `forma`, `seria` (`tak` = episodes of any series, or a series slug), `od`, `do`, plus `tag` and `autor` set by clicking a tag or an author on a result. Each filter change pushes a history entry; consecutive keystrokes share one. Ranking: relevance, then newest. Field weights: title > series > tags > authors > notes.
- Series (`ziarno_index.series`): the build groups episodes by `series.original_title`, else by normalized `series.title` + `kind`. The slug comes from the first episode's title (so it never changes as episodes arrive), with a kind suffix only on a clash; the display title is the latest episode's. `data/series.json` holds manual corrections (merge, split, canonical title) and is created only when the first correction is needed.

## Development

- Install and test: `uv sync`, `uv run playwright install chromium` (once), then `uv run pytest` (Python 3.14, pinned in `.python-version`). With a preinstalled Chromium of another Playwright version, point `PLAYWRIGHT_CHROMIUM_EXECUTABLE` at its binary instead of installing.
- Tests: Seam A (`tests/test_build.py`) inspects the build output; Seam B (`tests/test_search_page.py`) serves the built fixture site and drives the search page with Playwright.
- The search page (`templates/home.html`, `static/search.js`) uses MiniSearch vendored in `static/vendor/` (pinned in `build.MINISEARCH_VERSION`, no npm). To upgrade, replace the file with the new `dist/umd/index.js` and bump the constant.
- Build and preview the site: `uv run ziarno build`, `uv run ziarno preview` (output in `_site/`).
- Issue validation lives in `ziarno_index.validation` (`validate_issue`, `load_tag_vocabulary`). The skill's `validate.py` and the build both call it; do not duplicate the checks.
- Tests read only `tests/fixtures/data/`, never `data/issues/`, so new real issues never change test results.

## Data workflow

1. Run `/extract-magazine` for one issue (latest, by month, or from Drive).
2. Save the output as `data/issues/YYYY-MM.json`.
3. Run `uv run python .claude/skills/extract-magazine/validate.py data/issues/YYYY-MM.json`.
4. Resolve the new tags: add each to `data/tags.md` or replace it with a vocabulary tag, then delete its `Nowy tag` warning. Open a PR; the human reviews the remaining `warnings` and the `data/tags.md` diff.
5. Merge deploys the site.

An **accepted issue** (merged JSON) is human-owned: fix it by hand, never overwrite it with a fresh extraction. A deliberate re-extraction goes through a PR so the diff shows the manual edits it would lose. See `docs/adr/0001-issue-json-in-git-is-source-of-truth.md`.

Archive backfill (2010–2025): run `/backfill-year RRRR`, one PR per year. Years go in order from 2010, each after the previous year is merged, so it sees earlier tags and series. Within a year, `issue-extractor` agents (`.claude/agents/`) extract issues in parallel from Drive; the coordinator then reconciles series and tags across the year. Quality gate per year: `validate.py` passes, every warning reviewed, two random issues checked by hand against the PDF.

## Conventions

- Code, comments, docs, commits: English. UI text and data values: Polish.
- Decisions that are hard to reverse go to `docs/adr/` (see `docs/agents/domain.md`).

## Agent skills

Workflow follows Matt Pocock's skills (`mattpocock-skills` plugin): `/grill-with-docs` to design, `/to-spec` and `/to-tickets` to plan, `/tdd` to build, `/code-review` and `/pr` to ship. Frontend design work uses the `impeccable` plugin. Both are enabled in `.claude/settings.json`.

### Issue tracker

GitHub Issues in `Norbiox/ziarnoprawdy-index`. See `docs/agents/issue-tracker.md`.

### Triage labels

Default five labels (`needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`). See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: `GLOSSARY.md` and `docs/adr/` at the root. See `docs/agents/domain.md`.
