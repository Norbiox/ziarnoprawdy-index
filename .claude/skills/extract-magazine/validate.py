"""Validate issue JSON files against schema.json and the data/tags.md vocabulary.

Thin wrapper around `ziarno_index.validation`, shared with the site build.

Usage: uv run python .claude/skills/extract-magazine/validate.py <json files...>
"""
import json
import sys
from pathlib import Path

repo = Path(__file__).resolve().parents[3]
# Lets the script run without installing the project, e.g. `uv run --with jsonschema`.
sys.path.insert(0, str(repo / "src"))

from ziarno_index.validation import load_tag_vocabulary, validate_issue  # noqa: E402

vocab = load_tag_vocabulary(repo / "data" / "tags.md")

for path in sys.argv[1:]:
    issue = json.loads(Path(path).read_text())
    report = validate_issue(issue, vocab)
    print(f"{Path(path).name}: {len(issue.get('articles', []))} articles, "
          f"schema/logic errors: {report.errors or 'none'}")
    print(f"  tags outside data/tags.md: {report.unknown_tags or 'none'}")
    if report.unreported_tags:
        print(f"  not reported in warnings (OK only for people/places): {report.unreported_tags}")
