import json
import shutil
import subprocess
import sys

import pytest
from bs4 import BeautifulSoup

from conftest import FIXTURE_DATA


def run_build(data_dir, out_dir):
    return subprocess.run(
        [sys.executable, "-m", "ziarno_index", "build", "--data", str(data_dir), "--out", str(out_dir)],
        capture_output=True,
        text=True,
    )


@pytest.fixture(scope="module")
def site(tmp_path_factory):
    out = tmp_path_factory.mktemp("site")
    result = run_build(FIXTURE_DATA, out)
    assert result.returncode == 0, result.stderr
    return out


def test_issue_list_api_describes_every_issue_in_chronological_order(site):
    issues = json.loads((site / "api" / "issues.json").read_text())

    assert issues == [
        {
            "year": 2014,
            "month": 7,
            "number": None,
            "pages": 44,
            "urls": ["https://drive.google.com/file/d/1B0Bhx5HCJewrLvJemcrwjv4wvxOhRr24/view"],
            "article_count": 18,
            "path": "numery/2014-07/",
        },
        {
            "year": 2020,
            "month": 10,
            "number": 310,
            "pages": 36,
            "urls": [
                "https://ziarnoprawdy.pl/wp-content/uploads/2022/06/310October2020.pdf",
                "https://drive.google.com/file/d/1Z1sbq3dhRD1nUFjahzdhGwtSVk-hBH65/view",
            ],
            "article_count": 18,
            "path": "numery/2020-10/",
        },
        {
            "year": 2025,
            "month": 4,
            "number": 364,
            "pages": 36,
            "urls": [
                "https://ziarnoprawdy.pl/wp-content/uploads/2025/04/364April2025.pdf",
                "https://drive.google.com/file/d/16p-Kv9icqXlnyaxtU7A4cDFzEgvWK_-0/view",
            ],
            "article_count": 17,
            "path": "numery/2025-04/",
        },
    ]


def test_issue_api_publishes_the_issue_json_as_stored(site):
    stored = json.loads((FIXTURE_DATA / "issues" / "2020-10.json").read_text())

    published = json.loads((site / "api" / "issues" / "2020-10.json").read_text())

    assert published == stored


def page(site, path):
    return BeautifulSoup((site / path / "index.html").read_text(), "html.parser")


def test_issue_page_lists_articles_grouped_by_category_in_magazine_order(site):
    doc = page(site, "numery/2025-04")
    toc = doc.find(id="spis-tresci")

    categories = [h.get_text(strip=True) for h in toc.find_all("h3")]
    nauczanie = toc.find("h3", string="Nauczanie").find_next("ul")
    titles = [li.find(class_="tytul").get_text(strip=True) for li in nauczanie.find_all("li")]

    assert doc.h1.get_text(strip=True) == "Kwiecień 2025"
    assert categories == [
        "Słowo od redakcji",
        "Nauczanie",
        "Dla rodziców",
        "Część historyczna",
        "Część praktyczna",
        "Dla młodzieży",
        "Kącik dla dzieci",
        "Fragment książki",
        "Poezja",
        "Ostatnia strona",
    ]
    assert titles == ["Boży głos", "„Kto jest moim bliźnim?”", "Maria"]


def entry(doc, title):
    return doc.find(class_="tytul", string=title).find_parent("li")


def test_issue_page_entry_shows_page_authors_and_polish_form_label(site):
    doc = page(site, "numery/2014-07")

    story = entry(doc, "Doskonały Ojciec")

    assert story.find(class_="strona").get_text(strip=True) == "s. 14"
    assert story.find(class_="autorzy").get_text(strip=True) == "G. Detweiler"
    assert story.find(class_="forma").get_text(strip=True) == "Opowiadanie"


def test_issue_page_entry_without_authors_shows_no_author_line(site):
    doc = page(site, "numery/2025-04")

    assert entry(doc, "Maria").find(class_="autorzy") is None


def links(li):
    return [(a.get_text(strip=True), a["href"]) for a in li.find_all("a")]


def test_direct_pdf_link_opens_the_article_page_and_drive_copy_is_secondary(site):
    doc = page(site, "numery/2025-04")

    assert links(entry(doc, "Boży głos")) == [
        ("PDF", "https://ziarnoprawdy.pl/wp-content/uploads/2025/04/364April2025.pdf#page=5"),
        ("kopia", "https://drive.google.com/file/d/16p-Kv9icqXlnyaxtU7A4cDFzEgvWK_-0/view"),
    ]


def test_drive_link_as_the_only_source_is_primary_without_page_anchor(site):
    doc = page(site, "numery/2014-07")

    assert links(entry(doc, "Doskonały Ojciec")) == [
        ("PDF", "https://drive.google.com/file/d/1B0Bhx5HCJewrLvJemcrwjv4wvxOhRr24/view"),
    ]


@pytest.fixture
def data_copy(tmp_path):
    data = tmp_path / "data"
    shutil.copytree(FIXTURE_DATA, data)

    def edit(name, change):
        path = data / "issues" / f"{name}.json"
        issue = json.loads(path.read_text())
        change(issue)
        path.write_text(json.dumps(issue, ensure_ascii=False))
        return data

    return edit


def test_issue_without_urls_shows_articles_without_links(data_copy, tmp_path):
    data = data_copy("2025-04", lambda d: d["issue"].update(urls=[]))
    out = tmp_path / "site"

    run_build(data, out)

    assert links(entry(page(out, "numery/2025-04"), "Boży głos")) == []


def test_issue_page_shows_cover_highlights(site):
    doc = page(site, "numery/2025-04")

    highlights = [li.get_text(strip=True) for li in doc.find(id="w-tym-numerze").find_all("li")]

    assert highlights == [
        "Niech raczej zostanie uzdrowiony",
        "„Kto jest moim bliźnim?”",
        "Zegarek",
        "Przebaczanie w małżeństwie",
        "Więcej niż tylko praca",
        "Postawa wobec pracy",
        "Ujawniony sekret",
    ]


def test_issue_without_cover_highlights_has_no_highlights_section(data_copy, tmp_path):
    data = data_copy("2025-04", lambda d: d["issue"].pop("cover_highlights"))
    out = tmp_path / "site"

    run_build(data, out)

    assert page(out, "numery/2025-04").find(id="w-tym-numerze") is None


def test_issue_page_shows_issue_number_when_known(site):
    numbers = [
        page(site, f"numery/{key}").find(class_="numer-wydania")
        for key in ("2025-04", "2014-07")
    ]

    assert [n and n.get_text(strip=True) for n in numbers] == ["Numer wydania: 364", None]


def neighbours(doc):
    return {
        rel: (a.get_text(strip=True), a["href"])
        for rel in ("prev", "next")
        if (a := doc.find("a", rel=rel))
    }


def test_issue_page_links_to_previous_and_next_issue(site):
    assert neighbours(page(site, "numery/2020-10")) == {
        "prev": ("← Lipiec 2014", "../2014-07/"),
        "next": ("Kwiecień 2025 →", "../2025-04/"),
    }


def test_first_and_last_issue_link_only_inward(site):
    assert neighbours(page(site, "numery/2014-07")).keys() == {"next"}
    assert neighbours(page(site, "numery/2025-04")).keys() == {"prev"}


def test_archive_lists_issues_by_year_newest_year_first(site):
    doc = page(site, "numery")

    years = [h.get_text(strip=True) for h in doc.find_all("h2")]
    year_2020 = doc.find("h2", string="2020").find_next("ul")

    assert years == ["2025", "2020", "2014"]
    assert links(year_2020) == [("Październik (nr 310)", "2020-10/")]


def test_home_page_links_to_the_archive(site):
    doc = page(site, ".")

    assert ("Archiwum numerów", "numery/") in links(doc)


def test_every_internal_link_is_relative_and_resolves_to_a_built_file(site):
    broken = []
    for html in site.rglob("*.html"):
        doc = BeautifulSoup(html.read_text(), "html.parser")
        for tag in doc.find_all(href=True):
            href = tag["href"].split("#")[0]
            if href.startswith(("http://", "https://")):
                continue
            target = (html.parent / href).resolve()
            if href.startswith("/") or not (target.is_file() or (target / "index.html").is_file()):
                broken.append(f"{html.relative_to(site)}: {tag['href']}")

    assert broken == []


def test_build_fails_naming_the_file_and_the_schema_error(data_copy, tmp_path):
    data = data_copy("2020-10", lambda d: d["articles"][2].update(form="novel"))

    result = run_build(data, tmp_path / "site")

    assert result.returncode != 0
    assert (
        "2020-10.json: articles/2/form: 'novel' is not one of "
        "['article', 'story', 'poem', 'book_excerpt']"
    ) in result.stderr


def test_build_fails_on_a_logic_error(data_copy, tmp_path):
    data = data_copy("2014-07", lambda d: d["articles"][3].update(page=1))

    result = run_build(data, tmp_path / "site")

    assert result.returncode != 0
    assert "2014-07.json: pages not non-decreasing" in result.stderr


def test_build_fails_on_a_file_that_is_not_json(tmp_path):
    data = tmp_path / "data"
    shutil.copytree(FIXTURE_DATA, data)
    (data / "issues" / "2021-01.json").write_text("{ not json")

    result = run_build(data, tmp_path / "site")

    assert result.returncode != 0
    assert "2021-01.json: not valid JSON" in result.stderr


def test_rebuild_drops_pages_of_removed_issues(tmp_path):
    data = tmp_path / "data"
    shutil.copytree(FIXTURE_DATA, data)
    out = tmp_path / "site"
    run_build(data, out)
    (data / "issues" / "2014-07.json").unlink()

    run_build(data, out)

    assert not (out / "numery" / "2014-07").exists()
    assert not (out / "api" / "issues" / "2014-07.json").exists()


def form_map(site):
    return json.loads((site / "api" / "form-map.json").read_text())


def test_form_map_maps_inflected_forms_of_indexed_words_to_their_lemma(site):
    forms = form_map(site)

    assert forms["wiary"] == ["wiara"]
    assert forms["wierze"] == ["wiara"]
    assert forms["modlitwie"] == ["modlitwa"]


def test_form_map_keeps_every_lemma_of_an_ambiguous_form(site):
    # "soli" is both the genitive of "sól" and the imperative of "solić".
    assert {"sól", "solić"} <= set(form_map(site)["soli"])


def test_form_map_has_every_form_also_in_its_diacritic_free_spelling(site):
    forms = form_map(site)

    assert forms["modlitwe"] == ["modlitwa"]
    assert forms["swietosci"] == ["świętość"]
    assert all(fold_key in forms for fold_key in ("laski", "chrzescijanskiego", "poboznosci", "dzielo", "rak"))


def series_registry(site):
    return {s["slug"]: s for s in json.loads((site / "api" / "series.json").read_text())}


def test_series_registry_lists_a_series_with_its_episode(site):
    registry = series_registry(site)

    assert registry["zmiana-na-lepsze"] == {
        "slug": "zmiana-na-lepsze",
        "title": "Zmiana na lepsze",
        "original_title": "A Good Different",
        "kind": "book",
        "episodes": [{"article_id": "2014-07-16", "issue": "2014-07", "part": 1, "part_label": "cześć 1"}],
    }


def edit_article(article_id, change):
    def edit_issue(d):
        change(next(a for a in d["articles"] if a["id"] == article_id))

    return edit_issue


def test_episodes_with_the_same_original_title_form_one_series_titled_by_the_latest_episode(data_copy, tmp_path):
    data = data_copy(
        "2020-10",
        edit_article("2020-10-02", lambda a: a["series"].update(title="Odmiana na lepsze", original_title="A Good Different")),
    )
    out = tmp_path / "site"
    run_build(data, out)

    series = series_registry(out)["zmiana-na-lepsze"]

    assert (series["title"], series["original_title"]) == ("Odmiana na lepsze", "A Good Different")
    assert series["episodes"] == [
        {"article_id": "2014-07-16", "issue": "2014-07", "part": 1, "part_label": "cześć 1"},
        {"article_id": "2020-10-02", "issue": "2020-10", "part": 10, "part_label": "część dziesiąta"},
    ]
    assert "odmiana-na-lepsze" not in series_registry(out)


def test_episodes_without_original_title_group_by_normalized_title_and_kind(data_copy, tmp_path):
    data_copy("2025-04", edit_article("2025-04-15", lambda a: a["series"].update(title="Punktualne  lądowanie.")))
    data = data_copy(
        "2025-04",
        edit_article("2025-04-07", lambda a: a["series"].update(title="Punktualne lądowanie", kind="article_series")),
    )
    out = tmp_path / "site"
    run_build(data, out)
    registry = series_registry(out)

    book = registry["punktualne-ladowanie"]
    cycle = next(s for s in registry.values() if s["kind"] == "article_series" and s["title"] == "Punktualne lądowanie")

    assert [e["article_id"] for e in book["episodes"]] == ["2020-10-02", "2025-04-15"]
    assert [e["article_id"] for e in cycle["episodes"]] == ["2025-04-07"]
    assert cycle["slug"] != book["slug"]


def test_issue_page_episode_shows_series_title_and_part(site):
    doc = page(site, "numery/2020-10")

    episode = entry(doc, "Głowa rodziny (część pierwsza)")

    assert episode.find(class_="seria").get_text(" ", strip=True) == "Seria: Potrójny sznur, część pierwsza"
    assert entry(doc, "Kto zjada wieloryba?").find(class_="seria") is None
