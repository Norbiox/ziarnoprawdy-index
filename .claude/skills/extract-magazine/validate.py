"""Validate issue JSON files against schema.json and the data/tags.md vocabulary.

Usage: python3 validate.py <json files...>
"""
import json, re, sys
from pathlib import Path
from jsonschema import Draft202012Validator

skill = Path(__file__).resolve().parent
tags_file = skill.parents[2] / "data" / "tags.md"
validator = Draft202012Validator(json.loads((skill / "schema.json").read_text()))
vocab = {t.strip() for line in tags_file.read_text().splitlines()
         if line and not line.startswith("#") and "," in line for t in line.split(",")}

for path in sys.argv[1:]:
    d = json.loads(Path(path).read_text())
    errors = [f"{'/'.join(map(str, e.path))}: {e.message}" for e in validator.iter_errors(d)]
    arts = d.get("articles", [])
    ids = [a["id"] for a in arts]
    if len(ids) != len(set(ids)):
        errors.append("duplicate ids")
    pages = [a["page"] for a in arts]
    if pages != sorted(pages):
        errors.append("pages not non-decreasing")
    warned = " ".join(d.get("warnings", []))
    unknown = sorted({t for a in arts for t in a["tags"]} - vocab)
    unreported = [t for t in unknown if f"„{t}”" not in warned]
    print(f"{Path(path).name}: {len(arts)} articles, schema/logic errors: {errors or 'none'}")
    print(f"  tags outside data/tags.md: {unknown or 'none'}")
    if unreported:
        print(f"  not reported in warnings (OK only for people/places): {unreported}")
