import json
from pathlib import Path

import pytest

from ziarno_index.validation import load_tag_vocabulary

FIXTURE_DATA = Path(__file__).parent / "fixtures" / "data"


@pytest.fixture
def vocabulary():
    return load_tag_vocabulary(FIXTURE_DATA / "tags.md")


@pytest.fixture
def load_issue():
    def load(name):
        return json.loads((FIXTURE_DATA / "issues" / f"{name}.json").read_text())

    return load
