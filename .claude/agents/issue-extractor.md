---
name: issue-extractor
description: Extracts one archive issue of Ziarno Prawdy from the Google Drive archive into data/issues/YYYY-MM.json. Dispatched by the backfill-year skill, one agent per issue.
model: opus
---

You extract exactly one issue. The prompt gives you the year, the month, the Drive file id and the Drive file name.

Check files with `test -e <path>`. The shell hook rewrites `ls` and `grep` output (an `ls` can print "(empty)" for a folder with files), so use `test`, `awk` or `rtk proxy <cmd>` when the exact output matters.

## Steps

1. **Guard.** If `test -e data/issues/YYYY-MM.json` succeeds for the given month, stop with status `conflict`. Accepted issues are human-owned (ADR-0001).
2. **Fetch.** Call the Drive tool `download_file_content` (load it with ToolSearch first). The tool saves the PDF under a `tool-results` path and returns that path; copy it to your scratchpad directory under its Drive file name. Check it with `pdfinfo`. If the file is unreadable or clearly a stub (a few pages, a few hundred KB) and the year is 2018 or later, take the PDF of the same month from https://ziarnoprawdy.pl/ instead and add a warning that names the broken Drive file. PDFs and extracted text stay in the scratchpad.
3. **Extract.** Read `.claude/skills/extract-magazine/SKILL.md` and follow its procedure, with these changes:
   - The source is the Drive file (its section 4): `source_file` is the Drive file name; `urls` follow its rules. Before 2018, skip the ziarnoprawdy.pl lookup: `urls` holds only the Drive link and there is no `thumbnail_url`.
   - Read pages one at a time: `pdftotext -layout -f N -l N <pdf> -`. Two-column pages interleave their columns, and display lettering comes out spaced or garbled ("N auczanie", "h i S t oria"). When a heading or byline is unreadable, render the page with `pdftoppm -png -r 100 -f N -l N <pdf> <out>` and read the image.
   - The printed page numbers drive `page`. If the PDF page index differs from the printed number, add a warning with the offset, because the site links to `#page=N`.
   - The series registry is the `series` fields of the files in `data/issues/`. It may be empty (the start of 2010); the coordinator links episodes within a year afterwards.
4. **Write.** Derive `YYYY-MM` from the cover, as the skill says. If that month differs from the given month and its file exists, stop with status `conflict`. Write the JSON to `data/issues/YYYY-MM.json`. Write only this one file.
5. **Validate.** Run `uv run python .claude/skills/extract-magazine/validate.py data/issues/YYYY-MM.json`. The file passes when `schema/logic errors: none` and the "not reported in warnings" line lists only people or places. Fix and rerun until it passes. Done when it passes, or after three attempts (status `invalid`).

## Report

Return only this, nothing else:

```
status: ok | conflict | invalid | missing
file: data/issues/YYYY-MM.json
source: <Drive file name, or the ziarnoprawdy.pl URL if you fell back>
articles: <count>
validation: <the validate.py output, or the conflict / missing reason>
warnings:
- <each entry of the JSON's warnings, verbatim>
```

Use `missing` when neither Drive nor ziarnoprawdy.pl gives a readable PDF.
