---
name: Ziarno Prawdy Index
description: A search index of the monthly "Ziarno Prawdy" that looks like one more page of ziarnoprawdy.pl.
colors:
  slate: "#2c4a63"
  slate-deep: "#1f3649"
  ink: "#272626"
  ink-2: "#595959"
  rule: "#e2e2e2"
  field: "#b9c3cc"
  soft: "#f6f7f8"
  paper: "#ffffff"
typography:
  headline:
    fontFamily: "system-ui, -apple-system, Segoe UI, Roboto, sans-serif"
    fontSize: "2rem"
    fontWeight: 700
    lineHeight: 1.25
  title:
    fontFamily: "system-ui, -apple-system, Segoe UI, Roboto, sans-serif"
    fontSize: "1.5rem"
    fontWeight: 700
    lineHeight: 1.25
  category-heading:
    fontFamily: "system-ui, -apple-system, Segoe UI, Roboto, sans-serif"
    fontSize: "1.35rem"
    fontWeight: 700
    lineHeight: 1.25
  entry-title:
    fontFamily: "system-ui, -apple-system, Segoe UI, Roboto, sans-serif"
    fontSize: "1.2rem"
    fontWeight: 600
    lineHeight: 1.35
  body:
    fontFamily: "system-ui, -apple-system, Segoe UI, Roboto, sans-serif"
    fontSize: "1.125rem"
    fontWeight: 400
    lineHeight: 1.6
  meta:
    fontFamily: "system-ui, -apple-system, Segoe UI, Roboto, sans-serif"
    fontSize: "0.95rem"
    fontWeight: 400
    lineHeight: 1.6
  label:
    fontFamily: "system-ui, -apple-system, Segoe UI, Roboto, sans-serif"
    fontSize: "0.9rem"
    fontWeight: 400
    lineHeight: 1.6
rounded:
  sm: "0.2rem"
spacing:
  gutter: "1.25rem"
  entry: "1.1rem"
  section: "2.5rem"
  column: "46rem"
  shell: "72rem"
components:
  search-field:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink}"
    rounded: "{rounded.sm}"
    padding: "0.8rem 1rem"
  button-primary:
    backgroundColor: "{colors.slate}"
    textColor: "{colors.paper}"
    rounded: "{rounded.sm}"
    padding: "0 1.4rem"
  button-primary-hover:
    backgroundColor: "{colors.slate-deep}"
    textColor: "{colors.paper}"
  button-outline:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.slate}"
    rounded: "{rounded.sm}"
    padding: "0 0.75rem"
    height: "2.75rem"
  button-outline-hover:
    backgroundColor: "{colors.slate}"
    textColor: "{colors.paper}"
  select:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink}"
    rounded: "{rounded.sm}"
    padding: "0 0.5rem"
    height: "2.75rem"
  filter-panel:
    backgroundColor: "{colors.soft}"
    rounded: "{rounded.sm}"
    padding: "1rem"
  footer:
    backgroundColor: "{colors.soft}"
    textColor: "{colors.ink-2}"
    padding: "1.5rem 1.25rem"
---

# Design System: Ziarno Prawdy Index

## Overview

**Creative North Star: "One More Page of the Magazine"**

The index has no identity of its own. It borrows the shell of ziarnoprawdy.pl: white ground, the magazine's slate wordmark on the left, a plain text menu on the right, slate links, hairline grey rules, a pale grey footer. A reader arriving from the magazine's site should not notice they have left it. ziarnoprawdy.pl alone sets the craft bar; anything that would look out of place in that plain WordPress-theme manner is out of place here.

The system is quiet, text-first and dense in the way a table of contents is dense. One narrow reading column (46rem) holds a heading, one line of intro, the search field, the filters and a flat list of entries. Every entry ends in a link that opens the issue PDF on the right page; the interface exists to get out of the way of that link. Colour is almost entirely ink on white, with slate doing every job that needs to be noticed: links, the one filled button, the current menu item, focus, selection.

The only image is borrowed too: the magazine's cover thumbnail beside each result, hotlinked from ziarnoprawdy.pl, with an empty cover-shaped frame standing in when an issue has none. The logo is the magazine's own raster wordmark, also hotlinked. Nothing is drawn, illustrated or generated for this site.

**Key Characteristics:**
- White page, slate (#2c4a63) as the single accent, ink-grey text, #e2e2e2 hairlines.
- One system sans stack at an 18px base (16px under 40rem) for everything; hierarchy by size and weight only.
- Flat: no shadows, no gradients; grouping by hairline rules and one pale grey panel.
- Barely rounded corners (0.2rem) on form controls and panels; everything else square.
- Underlined slate links everywhere, including tag and author buttons inside results.
- Polish UI copy with Polish typography („…”, ·, —).

## Colors

Ink on white with one slate accent taken from the magazine's wordmark.

### Primary
- **Wordmark Slate** (`slate`): the magazine's logo colour. Every link, the "Szukaj" submit fill, the current menu item (text plus a 2px underline), the category headings and their 2px underline on issue pages, the filter summary, the outline button's stroke, the focus ring and the text selection.
- **Deep Slate** (`slate-deep`): hover state only, for links and the filled button.

### Neutral
- **Warm Ink** (`ink`): body text, menu items at rest, unlinked entry titles.
- **Secondary Grey** (`ink-2`): intro line, tagline, result count, filter labels, entry metadata (category, form, series, authors), footer text.
- **Hairline** (`rule`): the header's bottom rule, the footer's top rule, separators between entries, the cover frame and thumbnail border, panel borders.
- **Field Stroke** (`field`): 1px border of the search input and the selects. A bluish grey so controls read as controls without darkening the page.
- **Pale Panel** (`soft`): filter panel, the issue page's "W tym numerze" box, footer band, the empty cover frame.
- **Paper** (`paper`): page ground and the inside of every control.

### Named Rules
**The One Accent Rule.** Slate is the only hue. A new state or emphasis uses slate, deep slate or weight; never a second colour.

**The Borrowed Palette Rule.** Every colour comes from ziarnoprawdy.pl's theme. A new token must be observed on the magazine's site first.

## Typography

**Body Font:** system-ui (with -apple-system, Segoe UI, Roboto, sans-serif)

**Character:** The host site's plain system sans, used for headings and text alike. It reads as the platform's own voice, which is the point: the magazine's wordmark is the only typographic personality on the page.

### Hierarchy
- **Headline** (700, 2rem, 1.25; 1.75rem under 40rem): the single page H1.
- **Title** (700, 1.5rem, 1.25): year headings in the archive, "Spis treści" on issue pages.
- **Category heading** (700, 1.35rem, 1.25, slate, 2px slate underline): category groups in an issue's table of contents.
- **Entry title** (600, 1.2rem in results, 1.05rem in an issue's contents, 1.35): the title of a text, which is the link to its PDF page.
- **Body** (400, 1.125rem, 1.6; 16px under 40rem): intro, menu at 1rem, issue and page line at 1rem.
- **Meta** (400, 0.95rem): category, form, series, authors, tags; joined by " · ".
- **Label** (400, 0.9rem, ink-2): filter labels and the header tagline.

### Named Rules
**The Weight-Not-Face Rule.** Hierarchy comes from size and weight in the one sans stack. No second family, no italics for emphasis, no decorative caps.

**The 18px Floor Rule.** Body text is 1.125rem (18px) on wide screens and 16px under 40rem, where the root size drops and every rem size scales with it; nothing readable drops below 0.9rem. Older readers on phones are the baseline, not the edge case.

## Layout

Two widths. The header and footer bands run full width with their content in a 72rem shell, logo and tagline left, menu right, wrapping on narrow screens. Page content sits in a centred 46rem column with 1.25rem side gutters and 2.5rem top padding (1.75rem under 40rem), 4rem at the bottom; the footer is pushed to the bottom of short pages.

The search field and its button form one joined bar across the column. Filters are a three-column grid of labelled selects inside the pale panel, falling to two columns under 40rem with the first select and the clear button spanning the row. The filter panel starts collapsed behind a "Filtry" disclosure at every width; it opens when the URL already sets a filter or the reader follows a tag, author or series.

Results are a flat list: each entry has 4.5rem of left padding holding a 3.5rem cover slot, 1.1rem vertical padding, and a hairline above it. Issue-page contents are a flat list under category headings with 0.65rem rows and hairlines between rows. The archive is an auto-fill grid of month links (min 11rem).

Rhythm: 2.5rem before section titles, 2.25rem before category headings, 1.5rem after the intro, 0.75rem inside the filter grid. One breakpoint, 40rem.

## Elevation & Depth

Flat. There are no shadows, gradients or layered surfaces. Depth is conveyed only by hairline rules (#e2e2e2) and the one pale grey fill for grouped controls and the footer band. The single `box-shadow` in the stylesheet is an inset 2px slate line under the current menu item, used as an underline, not as elevation.

### Named Rules
**The Hairline Rule.** Group with a 1px hairline or the pale panel, never with a shadow or a card lift.

## Shapes

Square by default. Form controls, the filter panel and the "W tym numerze" box take a barely visible 0.2rem corner, the same softness as the magazine's theme; the search input and its button share it as one joined shape (rounded on the outer corners only). Cover thumbnails and their empty frame are square, at the magazine cover's 231:300 aspect ratio, with a hairline border. Underlines (links at 0.18em offset, 2px slate bars under the current menu item and category headings) are the recurring line motif.

## Components

### Buttons
- **Shape:** barely rounded (0.2rem).
- **Primary ("Szukaj"):** slate fill, white text, weight 600, 1.4rem side padding, joined to the right edge of the search input. Hover: deep slate.
- **Outline ("Wyczyść filtry"):** white fill, 1px slate stroke, slate text, 2.75rem tall. Hover: inverts to slate fill and white text.
- **Inline link-button:** tag, author and series values inside a result are buttons styled as underlined slate links (no fill, no border, at least 1.9rem tall). Clicking one sets that filter.

### Inputs / Fields
- **Search field:** white, 1px field-stroke border, 0.8rem by 1rem padding, inherits the 18px body size; placeholder in mid grey (#6b6b6b). Focus: the global slate ring pulled inside (offset -1px).
- **Select:** white, 1px field-stroke border, 0.2rem corners, 2.75rem tall, 1rem text, full width of its grid cell, with a 0.9rem grey label above.
- **Focus (global):** 3px solid slate outline, 2px offset, on every focusable element.

### Navigation
- **Site menu:** plain ink text links at 1rem, 1.5rem apart (1rem under 40rem), no underline. Hover: slate. Current page: slate, weight 600, 2px slate underline. Menu items link back to ziarnoprawdy.pl except "Wyszukiwarka" and "Archiwum numerów".
- **Skip link:** hidden above the viewport, drops into the top-left corner on focus.
- **Neighbouring issues:** previous and next issue links with ← and →, at the ends of a row under a hairline.

### Cards / Containers
- **Filter panel:** a `details` disclosure; the summary "Filtry" is slate, weight 600, 2.75rem tall. Inside, a pale panel with a hairline border, 0.2rem corners and 1rem padding.
- **"W tym numerze" box (issue page):** pale panel, hairline border, 0.2rem corners, 1rem by 1.25rem padding. Its heading is the one uppercase label in the system (0.95rem, 0.04em tracking), echoing the "W TYM NUMERZE:" band on the printed cover; the highlights follow inline, separated by " ·".

### Result entry (signature)
Cover thumbnail (3.5rem wide, hairline border) in the left margin; when absent, an empty pale cover-shaped frame holds the slot so titles stay aligned. Then the title as the PDF link (1.2rem, 600, slate, underlined), the issue link and "s. N" on one line, the category and form in grey meta joined by " · ", optional series and authors, and the tags as inline link-buttons. Entries are separated by hairlines; there is no card. The cover is also a link to the PDF but is kept out of the tab order and the accessibility tree because the title already carries it.

### Issue contents entry
The title links straight to the PDF on that page (1.05rem, 600); then "s. N", form, series and authors in grey meta. There is no secondary copy link.

## Do's and Don'ts

### Do:
- **Do** use slate (#2c4a63) for every interactive or current-state signal, and deep slate (#1f3649) only for hover.
- **Do** keep content in the 46rem column and the header and footer in the 72rem shell.
- **Do** separate list entries with 1px #e2e2e2 hairlines and group controls in the #f6f7f8 panel.
- **Do** keep links underlined (0.18em offset), including link-styled buttons inside results.
- **Do** keep touch targets at least 2.75rem tall for controls and 1.9rem for inline link-buttons.
- **Do** keep a cover-shaped frame (231:300) for issues with no thumbnail.
- **Do** end every entry in a link to the PDF page.

### Don't:
- **Don't** introduce a second accent colour, a gradient or a shadow for elevation.
- **Don't** add a second typeface or a custom display face; the magazine's raster wordmark is the only branded type.
- **Don't** invent a separate identity, logo treatment or illustration for the index.
- **Don't** wrap results in cards; they are a flat list under hairlines.
- **Don't** round anything beyond 0.2rem.
- **Don't** set readable text below 0.9rem.
