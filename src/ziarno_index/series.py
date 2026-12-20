"""Series registry: groups episodes into series across issues."""

import re

from ziarno_index.morphology import fold, words


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", fold(text.lower())).strip("-")


def _normalize(title: str) -> str:
    return " ".join(words(title))


def _group_key(series: dict) -> tuple:
    if series.get("original_title"):
        return ("original", _normalize(series["original_title"]))
    return ("title", _normalize(series["title"]), series["kind"])


_KIND_SLUGS = {"book": "ksiazka", "article_series": "cykl"}


def _unique_slug(series: dict, taken: set[str]) -> str:
    base = slugify(series["title"])
    candidates = [base, f"{base}-{_KIND_SLUGS[series['kind']]}"]
    candidates += (f"{candidates[1]}-{n}" for n in range(2, len(taken) + 3))
    return next(c for c in candidates if c not in taken)


def build_registry(issues: list[dict]) -> list[dict]:
    """Returns every series with its episodes in publication order; `issues` must be chronological.

    The slug comes from the first episode, so later episodes never change it; the
    display title comes from the latest one.
    """
    registry: dict[tuple, dict] = {}
    for d in issues:
        issue_key = f"{d['issue']['year']}-{d['issue']['month']:02d}"
        for a in d["articles"]:
            s = a["series"]
            if not s:
                continue
            key = _group_key(s)
            if key not in registry:
                registry[key] = {
                    "slug": _unique_slug(s, {e["slug"] for e in registry.values()}),
                    "title": s["title"],
                    "original_title": s.get("original_title"),
                    "kind": s["kind"],
                    "episodes": [],
                }
            entry = registry[key]
            entry["title"] = s["title"]
            entry["episodes"].append(
                {"article_id": a["id"], "issue": issue_key, "part": s["part"], "part_label": s.get("part_label")}
            )
    return list(registry.values())


def episodes_by_article(registry: list[dict]) -> dict[str, dict]:
    """Maps each episode's article id to its series slug, display title and part label."""
    return {
        e["article_id"]: {"slug": s["slug"], "title": s["title"], "part": _part_text(e)}
        for s in registry
        for e in s["episodes"]
    }


def _part_text(episode: dict) -> str | None:
    if episode["part_label"]:
        return episode["part_label"]
    return f"część {episode['part']}" if episode["part"] is not None else None
