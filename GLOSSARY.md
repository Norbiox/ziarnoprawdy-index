# Ziarno Prawdy Index

A search index of the monthly magazine "Ziarno Prawdy". It finds articles and issues by phrase, tag, author and series, and links each result to the issue PDF.

## Language

### Issues

**Issue**:
One monthly edition of the magazine, identified by year and month. UI label: „Numer”.
_Avoid_: edition, number (alone), magazine

**Issue number**:
The running integer printed in the PDF file name, growing by one each month (241 = January 2015). Issues before 2015 have none. UI label: „Numer wydania”.
_Avoid_: issue id, nr

**Cover highlight**:
A title printed in the "W tym numerze" block on the cover of an issue.

**Thumbnail**:
The small cover image of an issue, published next to its PDF on ziarnoprawdy.pl and stored as `issue.thumbnail_url`. Issues only on Drive have none. UI label: „Miniatura”.
_Avoid_: cover image, preview

**Accepted issue**:
An issue whose JSON has been reviewed and merged. From then on it changes only through manual edits, never by silent re-extraction.

### Articles

**Article**:
Any entry in an issue's table of contents, whatever its form (poems included). UI label: „Tekst”.
_Avoid_: entry, item, position

**Category**:
One of the ten fixed magazine sections an article belongs to, such as „Nauczanie” or „Kącik dla dzieci”.
_Avoid_: section, department

**Form**:
The literary kind of an article: `article`, `story`, `poem` or `book_excerpt`. UI labels: „Artykuł”, „Opowiadanie”, „Wiersz”, „Fragment książki”.
_Avoid_: type, genre

**Series**:
A larger whole published across several issues: a book (`book`) or a cycle of articles (`article_series`).
_Avoid_: cycle, serial

**Episode**:
One article that is a part of a series.
_Avoid_: installment, part (alone)

**Original title**:
The title of the book in its original language, taken from the editorial note. It links episodes whose Polish titles differ.

### Tagging and extraction

**Tag**:
A topic keyword describing what an article is about; each article has three to seven.
_Avoid_: keyword, label

**Tag vocabulary**:
The curated list of known tags. A tag outside it must be reported as a warning.
_Avoid_: tag list, dictionary

**Extraction**:
Turning one issue PDF into issue JSON with the `extract-magazine` skill.
_Avoid_: import, parsing, OCR

**Warning**:
A note in issue JSON about something a human must review, such as a new tag or an unknown author.
