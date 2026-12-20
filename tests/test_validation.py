from ziarno_index.validation import validate_issue


def test_accepted_issue_has_no_errors(load_issue, vocabulary):
    report = validate_issue(load_issue("2014-07"), vocabulary)

    assert report.errors == []


def test_schema_violation_is_reported_with_its_location_and_cause(load_issue, vocabulary):
    issue = load_issue("2014-07")
    issue["articles"][2]["form"] = "novel"

    report = validate_issue(issue, vocabulary)

    assert report.errors == [
        "articles/2/form: 'novel' is not one of ['article', 'story', 'poem', 'book_excerpt']"
    ]


def test_duplicate_article_ids_are_a_logic_error(load_issue, vocabulary):
    issue = load_issue("2014-07")
    issue["articles"][1]["id"] = issue["articles"][0]["id"]

    report = validate_issue(issue, vocabulary)

    assert report.errors == ["duplicate ids"]


def test_decreasing_pages_are_a_logic_error(load_issue, vocabulary):
    issue = load_issue("2014-07")
    issue["articles"][3]["page"] = 1

    report = validate_issue(issue, vocabulary)

    assert report.errors == ["pages not non-decreasing"]


def test_tags_outside_the_vocabulary_are_listed(load_issue, vocabulary):
    report = validate_issue(load_issue("2025-04"), vocabulary)

    assert report.unknown_tags == ["Eliasz", "Georg Blaurock", "Józef", "Maria"]


def test_unknown_tags_missing_from_warnings_are_flagged(load_issue, vocabulary):
    issue = load_issue("2020-10")
    issue["warnings"] = []

    report = validate_issue(issue, vocabulary)

    assert report.unreported_tags == ["sól"]


def test_unknown_tags_quoted_in_warnings_count_as_reported(load_issue, vocabulary):
    report = validate_issue(load_issue("2020-10"), vocabulary)

    assert report.unreported_tags == []


def test_article_missing_required_fields_is_reported_not_raised(load_issue, vocabulary):
    issue = load_issue("2014-07")
    del issue["articles"][0]["page"]
    del issue["articles"][0]["tags"]

    report = validate_issue(issue, vocabulary)

    assert report.errors == [
        "articles/0: 'page' is a required property",
        "articles/0: 'tags' is a required property",
    ]
