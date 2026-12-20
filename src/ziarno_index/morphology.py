"""Polish morphology for search (ADR-0003): the form map and the tokenization rule.

Tokenization rule, shared with `static/search.js` (keep both in step):

1. Normalize the text to Unicode NFC and lowercase it.
2. Split it into words: maximal runs of letters. Everything else (spaces,
   punctuation, digits) separates words.
3. Map each word through the form map: the word itself, else its folded
   spelling; a word missing from the map stands for itself.
4. Fold every resulting term: drop diacritics (NFD, remove combining marks)
   and replace "ł" with "l".

The index and the query both store and match folded lemmas, so diacritic-free
input, prefixes and typos meet the index in one spelling.
"""

import re
import unicodedata
from collections.abc import Iterable

import morfeusz2

_WORD = re.compile(r"[^\W\d_]+")


def words(text: str) -> list[str]:
    return _WORD.findall(unicodedata.normalize("NFC", text).lower())


def fold(word: str) -> str:
    decomposed = unicodedata.normalize("NFD", word)
    return "".join(c for c in decomposed if not unicodedata.category(c).startswith("M")).replace("ł", "l")


def terms(text: str, form_map: dict[str, list[str]]) -> list[str]:
    return [
        fold(term)
        for word in words(text)
        for term in form_map.get(word) or form_map.get(fold(word)) or [word]
    ]


def build_form_map(texts: Iterable[str]) -> dict[str, list[str]]:
    """Maps every form of every lemma of the given words to all its lemmas,
    in the original and in the folded spelling."""
    morfeusz = morfeusz2.Morfeusz()
    forms: dict[str, set[str]] = {}
    lemmas: set[str] = set()
    for word in {w for text in texts for w in words(text)}:
        found = {_base(analysis[2][1]) for analysis in morfeusz.analyse(word)}
        forms.setdefault(word, set()).update(found)
        lemmas |= found
    for lemma in lemmas:
        for form, generated_lemma, tag, *_ in morfeusz.generate(lemma):
            # Abbreviations ("r" for "rok") would turn single letters into words.
            if not tag.startswith("brev"):
                forms.setdefault(form.lower(), set()).add(_base(generated_lemma))
    for form, found in list(forms.items()):
        forms.setdefault(fold(form), set()).update(found)
    return {form: sorted(found) for form, found in sorted(forms.items())}


def _base(lemma: str) -> str:
    """Drops Morfeusz homonym qualifiers: "rok:Sm3~lata" -> "rok"."""
    return lemma.split(":", 1)[0].lower()
