import os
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


@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args):
    # Lets environments with a preinstalled Chromium skip `playwright install`.
    executable = os.environ.get("PLAYWRIGHT_CHROMIUM_EXECUTABLE")
    return {**browser_type_launch_args, **({"executable_path": executable} if executable else {})}
