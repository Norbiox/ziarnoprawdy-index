---
name: backfill-year
description: Backfill one archive year (2010–2025) from Google Drive into data/issues/ and open the year PR. Usage: /backfill-year RRRR
disable-model-invocation: true
---

# Backfill one year

You are the coordinator. You dispatch `issue-extractor` agents, reconcile their output and open one PR for the year. You read JSON, never PDFs: content questions go back to a worker.

Years run strictly in order: year N starts after the PR of year N-1 is merged, so it sees that year's tags and series. Within a year, issues run in parallel.

## Steps

1. **Branch.** If branch `backfill-RRRR` exists, check it out (resume). Otherwise create it from an up-to-date `origin/master`. Done when you are on the branch and the previous year's issues are in `data/issues/` (or RRRR is 2010).

2. **List.** In the Drive folder `Ziarno Prawdy` (id `1F6incsueRIcWoRCvpWIaNLSZrEFJdlQs`), find the subfolder `RRRR` and list its PDFs with `search_files`. The first page holds 5 results; follow `nextPageToken` until it is absent. Map each file to a month. File names vary: 2010 `MM_RRRR.pdf` (sometimes a space after `_`), 2011–2014 `RRRR_MM.pdf`, 2015+ `{number}{EnglishMonth}{RRRR}` with the month in any case and an optional `pl`, `pol` or `-1` suffix. Done when every month 1–12 is one of: **todo** (Drive file, no JSON yet), **done** (JSON exists: accepted or resumed), **absent** (no Drive file).

3. **Extract.** Dispatch one `issue-extractor` per todo month, in batches of 4, waiting for a batch before the next. Give each: year, month, Drive file id, Drive file name. For an absent month of 2018 or later, dispatch a worker too, with no Drive file, so it tries ziarnoprawdy.pl. Collect the reports.
   - Status `invalid`: dispatch the worker once more for that month, with the validation output. A second `invalid`: delete the file and put the month on the **manual extraction** list.
   - Status `conflict` or `missing`: record it for the PR.
   Done when every todo month has a final report.

4. **Reconcile series and authors.** Load the `series` of every article in `data/issues/`. Files from earlier years and accepted files win: new files adopt their spelling, and you edit only this year's new files. Unify `series.title` (and `kind`) for episodes that share:
   - the same `original_title`, or
   - a null `original_title`, the same author, consecutive `part` numbers and a similar title.
   Record every change as `id: old → new`.

   Unify author names the same way: one person, one spelling ("James Nolt" and "James K. Nolt"), with accepted files winning, else the fullest printed form. Record changes as `author: old → new (ids)`.

5. **Reconcile tags.** For every new tag (one outside `data/tags.md`) in this year's files:
   1. If it is a synonym or a variant of a vocabulary tag, replace it with that tag.
   2. Else, if new tags across the year are variants of one another (number, word order, near-synonyms), merge them into one spelling.
   3. Else, if a broader vocabulary tag on the same article already covers it (a species next to „zwierzęta”, a disease next to „choroba”) and the article keeps 3 tags without it, drop it.
   4. Else, add it to `data/tags.md`, at the end of the tag line under the section heading that fits. You are the vocabulary's curator; the reviewer checks the diff.
   Delete the `Nowy tag: „…” (…)` warnings of every tag this step replaced, dropped or added. Record every change as `tag: old → new (ids)`, `tag: old → dropped (ids)` or `tags.md: + tag (section)`. Done when every tag outside `data/tags.md` is a person or a place.

6. **Verify.** Run `uv run python .claude/skills/extract-magazine/validate.py` on this year's new files and `uv run ziarno build`. In `_site/api/series.json`, check that series continued from earlier years list their earlier episodes. Done when validation and the build pass.

7. **Pick the hand check.** Choose 2 of this year's new files at random (`shuf -n 2`). For each, build a checklist: one line per article with its title, `page`, a PDF link with `#page=N` (the Drive link from `issue.urls`), and the fields to check: title, page, author, form, series.

8. **PR.** Commit this year's files and `data/tags.md` on `backfill-RRRR` ("Backfill RRRR archive issues (#<year issue>)"), push, and write the PR body with `/pr`. The year issue is the sub-issue of #17 titled "Backfill RRRR". The body lists:
   - issues added, absent months (and the ones still missing after the ziarnoprawdy.pl fallback), conflicts, the manual extraction list;
   - every warning, grouped by issue;
   - the series, author and tag changes from steps 4–5, the tags added to `data/tags.md` grouped by section;
   - the hand-check checklist from step 7;
   - the reviewer's task: review the `data/tags.md` diff and the tag changes; check the two hand-check issues against the PDF.
