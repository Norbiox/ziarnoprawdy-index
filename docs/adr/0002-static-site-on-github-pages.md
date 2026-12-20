# Static site on GitHub Pages with in-browser search

The whole application is a static site built in CI from the issue JSON files and served by GitHub Pages. Search runs in the browser over a prebuilt index. There is no server process. The index is small (about 190 issues, about 4,200 articles, one to two megabytes), so the browser can hold all of it. The site costs nothing to host, has nothing to patch or back up, and fits the git-as-source-of-truth model ([ADR-0001](./0001-issue-json-in-git-is-source-of-truth.md)): every merge to `master` rebuilds and redeploys.

## Consequences

- The "API" is a set of static JSON files published next to the site, not a query endpoint.
- Polish morphology cannot rely on a server-side lemmatizer at query time. Any morphological work must happen at build time or in browser JavaScript.
