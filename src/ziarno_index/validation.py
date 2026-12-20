"""Validation of issue JSON: schema, logic rules and the tag vocabulary."""

import json
from dataclasses import dataclass, field
from functools import cache
from pathlib import Path

from jsonschema import Draft202012Validator

REPO_ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = REPO_ROOT / ".claude" / "skills" / "extract-magazine" / "schema.json"


@dataclass
class ValidationReport:
    errors: list[str] = field(default_factory=list)
    unknown_tags: list[str] = field(default_factory=list)
    # Unknown tags not quoted in `warnings`; acceptable only for people and places.
    unreported_tags: list[str] = field(default_factory=list)


def load_tag_vocabulary(path: Path) -> set[str]:
    """Tags are the comma-separated lines under `## ` section headings; the intro above them is prose."""
    tags: set[str] = set()
    in_section = False
    for line in path.read_text().splitlines():
        if line.startswith("## "):
            in_section = True
        elif in_section and line.strip() and not line.startswith("#"):
            tags.update(tag.strip() for tag in line.split(",") if tag.strip())
    return tags


@cache
def _schema_validator() -> Draft202012Validator:
    return Draft202012Validator(json.loads(SCHEMA_PATH.read_text()))


def validate_issue(issue: dict, vocabulary: set[str]) -> ValidationReport:
    """Check one issue against the schema, the logic rules and the tag vocabulary.

    Never raises on malformed data: every problem ends up in the report.
    """
    errors = [
        f"{'/'.join(map(str, e.path))}: {e.message}"
        for e in _schema_validator().iter_errors(issue)
    ]
    articles = issue.get("articles", [])
    ids = [a["id"] for a in articles if "id" in a]
    if len(ids) != len(set(ids)):
        errors.append("duplicate ids")
    pages = [a["page"] for a in articles if "page" in a]
    if pages != sorted(pages):
        errors.append("pages not non-decreasing")
    unknown = sorted({t for a in articles for t in a.get("tags", [])} - vocabulary)
    warned = " ".join(issue.get("warnings", []))
    unreported = [t for t in unknown if f"„{t}”" not in warned]
    return ValidationReport(errors=errors, unknown_tags=unknown, unreported_tags=unreported)
