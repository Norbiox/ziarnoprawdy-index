# ziarnoprawdy-index

A search engine for articles of the Christian monthly "Ziarno Prawdy" ([ziarnoprawdy.pl](https://ziarnoprawdy.pl/)), covering the archive from 2010 onward.

Search by phrase, title, tag, author or series. Filter by category, form (article, story, poem, book excerpt), series and year. Each result shows the issue, the page and a link that opens the issue PDF on that page.

## How it works

1. **Extraction.** Each issue PDF is turned into a JSON file with its table of contents: titles, categories, authors, form, series and 3–7 topic tags. This step runs once a month with Claude, through the `extract-magazine` skill in `.claude/skills/`.
2. **Data.** The JSON files live in `data/issues/` and are the single source of truth. The tag vocabulary is `data/tags.md`. Every change, including a manual fix, is a commit.
3. **Build.** A Python build validates the data and produces a static site: a search page, one page per issue, and a search index. Polish inflection ("wiary" finds "Wiara") is handled by a word-form map generated at build time.
4. **Hosting.** The site is served by GitHub Pages. Search runs in the browser; there is no server.

The site also publishes its data as static JSON under `api/` (`issues.json`, `issues/YYYY-MM.json`, `series.json`, `search-index.json`).

Only titles, tags, authors, series and short notes are indexed. The full text of articles is not.

## Repository layout

| Path | Contents |
|---|---|
| `data/issues/` | One JSON file per issue |
| `data/tags.md` | Tag vocabulary |
| `src/ziarno_index/` | Python package: validation, site build (`build.py`), templates and CSS |
| `.github/workflows/site.yml` | CI: tests and build on pull requests, deploy to GitHub Pages on `master` |
| `tests/` | pytest suite; `tests/fixtures/data/` is a fixed copy of the data used by tests |
| `.claude/skills/extract-magazine/` | Extraction instructions, JSON schema and validator |
| `GLOSSARY.md` | Project vocabulary |
| `docs/adr/` | Architecture decisions |

## Running locally

Requires [uv](https://docs.astral.sh/uv/). Python 3.14 is pinned in `.python-version`; uv installs it if needed.

Install dependencies and run the tests:

```bash
uv sync
uv run playwright install chromium   # once: browser for the search page tests
uv run pytest
```

`uv run pytest` alone also works: it creates the environment on first use. The search page tests need the Playwright browser; if a Chromium binary is already installed, set `PLAYWRIGHT_CHROMIUM_EXECUTABLE` to its path instead.

Validate issue files:

```bash
uv run python .claude/skills/extract-magazine/validate.py data/issues/*.json
```

Build the site from `data/` into `_site/`:

```bash
uv run ziarno build
```

The build validates every issue file first and stops with a list of `file: problem` lines if any file is not valid JSON or breaks the schema or the logic rules. Unknown tags do not stop the build. `_site/` is deleted and rebuilt from scratch on every run. Use `--data` and `--out` to change the directories.

Build and serve the site at http://127.0.0.1:8000/:

```bash
uv run ziarno preview
```

`--port` changes the port. All internal links are relative, so the site works both at the local root and under `/ziarnoprawdy-index/` on GitHub Pages.

The built site contains:

| Path | Contents |
|---|---|
| `index.html` | Home page |
| `numery/` | Archive: all issues by year |
| `numery/YYYY-MM/` | Issue page: cover highlights, table of contents by category, PDF links, previous/next issue |
| `api/issues.json` | One entry per issue: `year`, `month`, `number`, `pages`, `urls`, `article_count`, `path` |
| `api/issues/YYYY-MM.json` | The issue JSON exactly as stored in `data/issues/` |

## Deployment

The workflow `.github/workflows/site.yml` runs on every pull request: install, `pytest`, build. On push to `master` it also deploys the built site to GitHub Pages: https://norbiox.github.io/ziarnoprawdy-index/.

One-time setup: in the repository settings, under **Pages → Build and deployment → Source**, choose **GitHub Actions**. Without it the deploy job fails.

## Adding a new issue

1. Run the `extract-magazine` skill for the issue.
2. Save the result as `data/issues/YYYY-MM.json` and run the validator.
3. Add the new tags to `data/tags.md` (or replace them with vocabulary tags) and delete their `Nowy tag` warnings. Open a pull request; the reviewer checks the remaining `warnings` and the `data/tags.md` diff.
4. Merge. The site redeploys.
