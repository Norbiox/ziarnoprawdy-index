# Polish morphology through a build-time form-to-lemma map

Polish inflection breaks plain matching: "wiary" is not a prefix of "wiara", and "modlitwie" is two edits from "modlitwa". With no server ([ADR-0002](./0002-static-site-on-github-pages.md)), the query cannot go to a Python lemmatizer. So at build time CI collects every word in the indexed fields, lemmatizes it with Morfeusz2, generates all inflected forms of those lemmas, and ships a `form → lemma` map to the browser. The index stores lemmas; the browser maps each query word to its lemma by lookup. A word missing from the map has no hits in the index anyway. MiniSearch fuzzy and prefix matching stay on as a fallback for typos and partial words.

## Considered Options

- **Fuzzy and prefix matching only**: no build work, but either misses inflected forms or, with a high edit distance, returns noise.
- **A Polish stemmer in JavaScript**: few mature libraries, unknown quality.

## Consequences

- Morfeusz2 is a build-only dependency; the browser never needs it.
- A set of about 30 Polish query pairs runs in CI to catch regressions in the map.
