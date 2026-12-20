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
| `src/ziarno_index/` | Python package: validation (later: build) |
| `tests/` | pytest suite; `tests/fixtures/data/` is a fixed copy of the data used by tests |
| `.claude/skills/extract-magazine/` | Extraction instructions, JSON schema and validator |
| `GLOSSARY.md` | Project vocabulary |
| `docs/adr/` | Architecture decisions |

## Running locally

Requires [uv](https://docs.astral.sh/uv/). Python 3.14 is pinned in `.python-version`; uv installs it if needed.

Install dependencies and run the tests:

```bash
uv sync
uv run pytest
```

`uv run pytest` alone also works: it creates the environment on first use.

Validate issue files:

```bash
uv run python .claude/skills/extract-magazine/validate.py data/issues/*.json
```

TODO: the build and the site do not exist yet.

## Deployment

TODO: GitHub Actions workflow that validates JSON on pull requests and deploys to GitHub Pages on merge to `master`.

## Adding a new issue

1. Run the `extract-magazine` skill for the issue.
2. Save the result as `data/issues/YYYY-MM.json` and run the validator.
3. Open a pull request. Review the `warnings` and add new tags to `data/tags.md`.
4. Merge. The site redeploys.
