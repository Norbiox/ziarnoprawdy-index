"""Seam B: the built fixture site served over HTTP and driven in a browser."""

import functools
import json
import shutil
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

import pytest
from playwright.sync_api import Page, expect

from conftest import FIXTURE_DATA
from ziarno_index.build import build_site


class _QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


@pytest.fixture(scope="module")
def serve(tmp_path_factory):
    servers = []

    def serve_built(data_dir) -> str:
        out = tmp_path_factory.mktemp("site")
        build_site(data_dir, out)
        server = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(_QuietHandler, directory=str(out)))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        servers.append(server)
        return f"http://127.0.0.1:{server.server_port}/"

    yield serve_built
    for server in servers:
        server.shutdown()


@pytest.fixture(scope="module")
def site_url(serve):
    return serve(FIXTURE_DATA)


@pytest.fixture(scope="module")
def edited_site_url(serve, tmp_path_factory):
    """Fixture data with edge cases: one rare word in a different field of each article,
    three articles with the same title in different issues, an issue without URLs."""
    data = tmp_path_factory.mktemp("edited") / "data"
    shutil.copytree(FIXTURE_DATA, data)

    def edit(name, article_id, change):
        path = data / "issues" / f"{name}.json"
        issue = json.loads(path.read_text())
        change(next(a for a in issue["articles"] if a["id"] == article_id))
        path.write_text(json.dumps(issue, ensure_ascii=False))

    edit("2014-07", "2014-07-01", lambda a: a.update(title="Latarnia", title_clean="Latarnia"))
    edit("2020-10", "2020-10-07", lambda a: a["series"].update(title="Latarnia"))
    edit("2025-04", "2025-04-01", lambda a: a["tags"].append("latarnia"))
    edit("2025-04", "2025-04-02", lambda a: a.update(authors=["Jan Latarnia"]))
    edit("2025-04", "2025-04-03", lambda a: a.update(notes=["latarnia"]))
    for name, article_id in (("2014-07", "2014-07-02"), ("2020-10", "2020-10-09"), ("2025-04", "2025-04-05")):
        edit(name, article_id, lambda a: a.update(title="Zegar słoneczny", title_clean="Zegar słoneczny"))
    path = data / "issues" / "2020-10.json"
    issue = json.loads(path.read_text())
    issue["issue"]["urls"] = []
    path.write_text(json.dumps(issue, ensure_ascii=False))
    return serve(data)


def search(page: Page, url: str, query: str):
    page.goto(url)
    page.get_by_role("searchbox", name="Szukaj").fill(query)
    return page.get_by_role("list", name="Wyniki").get_by_role("listitem")


def titles(results):
    return [t.strip() for t in results.locator(".tytul").all_inner_texts()]


def test_typing_a_title_word_lists_the_matching_article(page, site_url):
    results = search(page, site_url, "wieloryba")

    expect(results.locator(".tytul")).to_have_text(["Kto zjada wieloryba?"])


def test_last_word_matches_as_a_prefix_while_typing(page, site_url):
    results = search(page, site_url, "chrześcijańsk")

    expect(results).to_have_count(2)
    assert sorted(titles(results)) == [
        "Chrześcijańska zbroja i jej cel",
        "Pogłębianie naszego chrześcijańskiego życia",
    ]


def test_last_word_without_diacritics_matches_as_a_prefix(page, site_url):
    results = search(page, site_url, "chrzescijansk")

    expect(results).to_have_count(2)
    assert sorted(titles(results)) == [
        "Chrześcijańska zbroja i jej cel",
        "Pogłębianie naszego chrześcijańskiego życia",
    ]


def test_a_one_letter_typo_still_matches(page, site_url):
    results = search(page, site_url, "pomidiry")

    expect(results.locator(".tytul")).to_have_text(["Pomidory"])


def test_title_match_ranks_above_series_tags_authors_and_notes(page, edited_site_url):
    results = search(page, edited_site_url, "latarnia")

    expect(results.locator(".tytul")).to_have_text([
        "Latarnia",
        "Rury bambusowe, Miasto Soli, i Pochylone Domy (część druga)",
        "Niech raczej zostanie uzdrowiony",
        "Boży głos",
        "„Kto jest moim bliźnim?”",
    ])


def describe(result):
    return {
        cls: result.locator(f".{cls}").inner_text().strip()
        for cls in ("tytul", "numer", "strona", "kategoria", "forma", "autorzy", "tagi")
        if result.locator(f".{cls}").count()
    }


def test_result_describes_the_article_and_its_issue(page, site_url):
    results = search(page, site_url, "wieloryba")

    expect(results).to_have_count(1)
    assert describe(results.first) == {
        "tytul": "Kto zjada wieloryba?",
        "numer": "Październik 2020 (nr 310)",
        "strona": "s. 25",
        "kategoria": "Dla młodzieży",
        "forma": "Artykuł",
        "autorzy": "Rebecca Martin",
        "tagi": "zwierzęta, przyroda, grzech, pokusa",
    }


def test_result_of_an_issue_without_number_and_authors_omits_them(page, site_url):
    results = search(page, site_url, "Wybór Justina")

    expect(results).to_have_count(1)
    assert describe(results.first) == {
        "tytul": "Wybór Justina",
        "numer": "Lipiec 2014",
        "strona": "s. 26",
        "kategoria": "Dla młodzieży",
        "forma": "Opowiadanie",
        "tagi": "świadectwo, nawrócenie, przyjaźń, odwaga, młodość",
    }


def links(result):
    return [
        (a.inner_text().strip(), a.get_attribute("href"))
        for a in result.get_by_role("link").all()
    ]


def test_direct_pdf_link_opens_the_article_page_and_drive_copy_is_secondary(page, site_url):
    results = search(page, site_url, "wieloryba")

    expect(results).to_have_count(1)
    assert links(results.first) == [
        ("Październik 2020 (nr 310)", "numery/2020-10/"),
        ("PDF", "https://ziarnoprawdy.pl/wp-content/uploads/2022/06/310October2020.pdf#page=25"),
        ("kopia", "https://drive.google.com/file/d/1Z1sbq3dhRD1nUFjahzdhGwtSVk-hBH65/view"),
    ]


def test_drive_link_as_the_only_source_is_primary_without_page_anchor(page, site_url):
    results = search(page, site_url, "Wybór Justina")

    expect(results).to_have_count(1)
    assert links(results.first) == [
        ("Lipiec 2014", "numery/2014-07/"),
        ("PDF", "https://drive.google.com/file/d/1B0Bhx5HCJewrLvJemcrwjv4wvxOhRr24/view"),
    ]


def test_result_of_an_issue_without_urls_links_only_to_the_issue_page(page, edited_site_url):
    results = search(page, edited_site_url, "wieloryba")

    expect(results).to_have_count(1)
    assert links(results.first) == [("Październik 2020 (nr 310)", "numery/2020-10/")]


def test_result_opens_its_issue_page(page, site_url):
    results = search(page, site_url, "wieloryba")

    results.first.get_by_role("link", name="Październik 2020 (nr 310)").click()

    expect(page.get_by_role("heading", level=1)).to_have_text("Październik 2020")


def test_equally_relevant_results_are_sorted_newest_first(page, edited_site_url):
    results = search(page, edited_site_url, "zegar słoneczny")

    expect(results.locator(".numer")).to_have_text([
        "Kwiecień 2025 (nr 364)",
        "Październik 2020 (nr 310)",
        "Lipiec 2014",
    ])


@pytest.mark.parametrize(
    "query, announcement",
    [("wieloryba", "1 wynik"), ("chrześcijańsk", "2 wyniki"), ("Jezus", "10 wyników")],
)
def test_result_count_is_announced_to_screen_readers(page, site_url, query, announcement):
    search(page, site_url, query)

    expect(page.get_by_role("status")).to_have_text(announcement)


def test_a_query_without_matches_says_so_in_polish(page, site_url):
    results = search(page, site_url, "kwzxqj")

    expect(results).to_have_count(0)
    expect(page.get_by_role("status")).to_have_text("Brak wyników. Spróbuj innych słów.")


def test_reader_searches_and_reaches_results_with_the_keyboard_alone(page, site_url):
    page.goto(site_url)
    box = page.get_by_role("searchbox", name="Szukaj")
    for _ in range(10):
        page.keyboard.press("Tab")
        if box.evaluate("el => el === document.activeElement"):
            break

    page.keyboard.type("wieloryba")
    page.keyboard.press("Enter")
    page.keyboard.press("Tab")

    expect(page.get_by_role("list", name="Wyniki").get_by_role("link").first).to_be_focused()


def test_search_page_fits_a_phone_screen_without_horizontal_scrolling(page, site_url):
    page.set_viewport_size({"width": 360, "height": 740})
    results = search(page, site_url, "Jezus")
    expect(results).to_have_count(10)

    assert page.evaluate("document.documentElement.scrollWidth") <= 360


# Regression suite for the form map: a query word in another grammatical form,
# without diacritics, or several such words, still puts the article first.
POLISH_QUERIES = [
    # Inflected forms of title words.
    ("ogrodzie", "Ogród po dziadku"),
    ("pomidorów", "Pomidory"),
    ("grzech", "Niszczące skutki ukrytego grzechu"),
    ("dług", "Niebezpieczeństwo długu"),
    ("matki", "Radosna matka"),
    ("ojcu", "Doskonały Ojciec"),
    ("głosem", "Boży głos"),
    ("zegarka", "Zegarek"),
    ("apetytem", "Apetyt"),
    ("krytyki", "Jak sobie radzić z krytyką"),
    ("arytmetyce", "Biblijna arytmetyka"),
    ("pielgrzymi", "Śpiewający pielgrzym"),
    ("wieloryb", "Kto zjada wieloryba?"),
    ("sekrety", "Ujawniony sekret"),
    ("płomienia", "Niegasnący płomień (część czwarta)"),
    ("małżeństwa", "Przebaczanie w małżeństwie"),
    ("pobożność", "Pozór pobożności"),
    ("katastrofa", "Lekcje z chilijskiej katastrofy w kopalni miedzi"),
    ("zbroją", "Chrześcijańska zbroja i jej cel"),
    # Diacritic-free input.
    ("swietosc", "Powołani do świętości"),
    ("blogoslawienstwo", "Błogosławieństwa pośród ucisków"),
    ("posluszenstwa", "Posłuszeństwo"),
    ("zbawicielem", "Dzień w służbie Zbawiciela"),
    ("niebezpieczenstwa dlugow", "Niebezpieczeństwo długu"),
    # Multi-word queries.
    ("tęsknota abigail", "Tęsknota za Abigail (część druga)"),
    ("zmiany na lepsze", "Zmiana na lepsze (cześć 1)"),
    ("ogrody dziadków", "Ogród po dziadku"),
    ("postawy wobec prac", "Postawa wobec pracy"),
    # Other fields: tag, author, series.
    ("modlitwie", "Chrześcijańska zbroja i jej cel"),
    ("nancy smith", "Uszy – dar od Boga"),
    ("potrójnego sznura", "Głowa rodziny (część pierwsza)"),
]


@pytest.mark.parametrize("query, title", POLISH_QUERIES)
def test_polish_query_finds_the_article_whatever_the_word_form(page, site_url, query, title):
    results = search(page, site_url, query)

    expect(results.locator(".tytul").first).to_have_text(title)
