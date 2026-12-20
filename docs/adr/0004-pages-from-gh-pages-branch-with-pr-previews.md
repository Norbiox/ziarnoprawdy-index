# Pages served from the gh-pages branch, with a preview per pull request

GitHub Pages deployed from a workflow artifact holds one site at a time, so a pull request has nowhere to show its built site. We serve Pages from the `gh-pages` branch instead. A merge to `master` writes the site to the root of that branch; every same-repository pull request writes its build to `pr-preview/pr-N/` and gets a comment with the link (`rossjrw/pr-preview-action`), which is removed when the pull request closes. The master deploy keeps `pr-preview/` untouched (`clean-exclude`).

This works because every internal link in the site is relative (a test enforces it), so the same build runs under any subpath.

## Consequences

- The repository's Pages source must be the `gh-pages` branch, root folder. That is a one-time setting, not code.
- Pull requests from forks get no preview: their token cannot write to the branch.
- `gh-pages` is a generated branch; never edit it by hand.
