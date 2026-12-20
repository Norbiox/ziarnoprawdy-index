"""Seam B: the built fixture site served over HTTP and driven in a browser."""

import functools
import json
import shutil
import threading
from urllib.parse import parse_qs, urlparse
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
    three articles with the same title in different issues, an issue without URLs
    (but with a thumbnail),
    an author of two articles."""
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
    edit("2025-04", "2025-04-03", lambda a: a.update(authors=["Rebecca Martin"]))
    for name, article_id in (("2014-07", "2014-07-02"), ("2020-10", "2020-10-09"), ("2025-04", "2025-04-05")):
        edit(name, article_id, lambda a: a.update(title="Zegar słoneczny", title_clean="Zegar słoneczny"))
    path = data / "issues" / "2020-10.json"
    issue = json.loads(path.read_text())
    issue["issue"]["urls"] = []
    path.write_text(json.dumps(issue, ensure_ascii=False))
    return serve(data)


@pytest.fixture(scope="module")
def series_site_url(serve, tmp_path_factory):
    """Fixture data where a 2020 episode continues the 2014 book under a new Polish title."""
    data = tmp_path_factory.mktemp("series") / "data"
    shutil.copytree(FIXTURE_DATA, data)
    path = data / "issues" / "2020-10.json"
    issue = json.loads(path.read_text())
    episode = next(a for a in issue["articles"] if a["id"] == "2020-10-02")
    episode["series"]["original_title"] = "A Good Different"
    path.write_text(json.dumps(issue, ensure_ascii=False))
    return serve(data)


def search(page: Page, url: str, query: str):
    page.goto(url)
    page.get_by_role("searchbox", name="Szukaj").fill(query)
    return page.get_by_role("list", name="Wyniki").get_by_role("listitem")


def titles(results):
    return [t.strip() for t in results.locator(".tytul").all_inner_texts()]


def filter_control(page: Page, label: str):
    """The filter panel starts collapsed: open it, then return the control."""
    if page.locator("#panel-filtrow").get_attribute("open") is None:
        page.locator("summary", has_text="Filtry").click()
    return page.get_by_label(label)


@pytest.mark.parametrize("width, height", [(390, 844), (1280, 800)])
def test_filters_start_collapsed(page, site_url, width, height):
    page.set_viewport_size({"width": width, "height": height})
    page.goto(site_url)

    expect(page.get_by_label("Kategoria")).to_be_hidden()
    page.locator("summary", has_text="Filtry").click()
    expect(page.get_by_label("Kategoria")).to_be_visible()


def test_filters_start_open_when_the_url_sets_one(page, site_url):
    page.goto(site_url + "?forma=Wiersz")

    expect(page.get_by_label("Forma")).to_be_visible()


def test_following_a_tag_opens_the_filters_to_show_it(page, site_url):
    results = search(page, site_url, "wieloryba")

    results.first.get_by_role("button", name="pokusa").click()

    expect(page.locator("#wybrane")).to_be_visible()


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
        for cls in ("tytul", "numer", "strona", "kategoria", "forma", "seria", "autorzy", "tagi")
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


def test_episode_result_shows_series_title_and_part(page, site_url):
    results = search(page, site_url, "Głowa rodziny")

    expect(results.first.locator(".tytul")).to_have_text("Głowa rodziny (część pierwsza)")
    assert describe(results.first)["seria"] == "Seria: Potrójny sznur, część pierwsza"


def links(result):
    return [
        (a.inner_text().strip(), a.get_attribute("href"))
        for a in result.get_by_role("link").all()
    ]


def test_title_links_to_the_article_page_of_the_first_url_and_issue_links_to_its_page(page, site_url):
    results = search(page, site_url, "wieloryba")

    expect(results).to_have_count(1)
    assert links(results.first) == [
        ("Kto zjada wieloryba?", "https://ziarnoprawdy.pl/wp-content/uploads/2022/06/310October2020.pdf#page=25"),
        ("Październik 2020 (nr 310)", "numery/2020-10/"),
    ]


def test_drive_link_as_the_only_source_is_the_title_link_without_page_anchor(page, site_url):
    results = search(page, site_url, "Wybór Justina")

    expect(results).to_have_count(1)
    assert links(results.first) == [
        ("Wybór Justina", "https://drive.google.com/file/d/1B0Bhx5HCJewrLvJemcrwjv4wvxOhRr24/view"),
        ("Lipiec 2014", "numery/2014-07/"),
    ]


def test_result_of_an_issue_without_urls_links_only_to_the_issue_page(page, edited_site_url):
    results = search(page, edited_site_url, "wieloryba")

    expect(results).to_have_count(1)
    assert links(results.first) == [("Październik 2020 (nr 310)", "numery/2020-10/")]


def test_result_shows_the_cover_thumbnail_from_ziarnoprawdy_pl(page, site_url):
    results = search(page, site_url, "wieloryba")

    expect(results.first.locator("img.okladka")).to_have_attribute(
        "src", "https://ziarnoprawdy.pl/wp-content/uploads/2022/06/310October2020-pdf-231x300.jpg"
    )


def test_thumbnail_links_to_the_same_pdf_page_as_the_title(page, site_url):
    results = search(page, site_url, "wieloryba")

    expect(results.first.locator("a:has(img.okladka)")).to_have_attribute(
        "href", "https://ziarnoprawdy.pl/wp-content/uploads/2022/06/310October2020.pdf#page=25"
    )


def test_thumbnail_of_an_issue_without_urls_is_not_a_link(page, edited_site_url):
    results = search(page, edited_site_url, "wieloryba")

    expect(results.first.locator("img.okladka")).to_have_count(1)
    expect(results.first.locator("a:has(img.okladka)")).to_have_count(0)


def test_thumbnail_comes_from_the_issue_json_not_from_its_pdf_link(page, edited_site_url):
    results = search(page, edited_site_url, "wieloryba")

    expect(results.first.locator("img.okladka")).to_have_attribute(
        "src", "https://ziarnoprawdy.pl/wp-content/uploads/2022/06/310October2020-pdf-231x300.jpg"
    )


def test_result_of_an_issue_only_on_drive_has_no_thumbnail(page, site_url):
    results = search(page, site_url, "Wybór Justina")

    expect(results).to_have_count(1)
    expect(results.first.locator("img")).to_have_count(0)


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
    first_link = page.get_by_role("list", name="Wyniki").get_by_role("link").first
    # The filters sit between the search box and the results.
    for _ in range(10):
        page.keyboard.press("Tab")
        if first_link.evaluate("el => el === document.activeElement"):
            break

    expect(first_link).to_be_focused()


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


def results_list(page: Page):
    return page.get_by_role("list", name="Wyniki").get_by_role("listitem")


def test_category_filter_narrows_query_results(page, site_url):
    search(page, site_url, "Jezus")

    filter_control(page, "Kategoria").select_option("Poezja")

    expect(results_list(page)).to_have_count(3)
    assert sorted(titles(results_list(page))) == [
        "Dzień w służbie Zbawiciela",
        "Kiedy moja miłość do Boga słabnie",
        "Sokreates wiedział",
    ]


def test_form_filter_with_empty_query_lists_all_matches_newest_first(page, site_url):
    page.goto(site_url)

    filter_control(page, "Forma").select_option("Wiersz")

    expect(results_list(page).locator(".tytul")).to_have_text([
        "Kiedy moja miłość do Boga słabnie",
        "Dzień w służbie Zbawiciela",
        "Sokreates wiedział",
    ])
    expect(page.get_by_role("status")).to_have_text("3 wyniki")


def test_any_series_filter_lists_series_episodes(page, site_url):
    page.goto(site_url)

    filter_control(page, "Seria").select_option("tak")

    expect(results_list(page).locator(".tytul")).to_have_text([
        "Triumf w czasie prześladowań (rozdział 6, część 1)",
        "Niegasnący płomień (część czwarta)",
        "Punktualne lądowanie (część dziesiąta)",
        "Głowa rodziny (część pierwsza)",
        "Rury bambusowe, Miasto Soli, i Pochylone Domy (część druga)",
        "Tęsknota za Abigail (część druga)",
        "Zmiana na lepsze (cześć 1)",
    ])


def test_year_range_from_narrows_query_results(page, site_url):
    search(page, site_url, "ogród")

    filter_control(page, "Od roku").select_option("2015")

    expect(results_list(page)).to_have_count(3)
    assert sorted(titles(results_list(page))) == ["Ogród po dziadku", "Pomidory", "Ujawniony sekret"]


def test_year_range_to_narrows_query_results(page, site_url):
    search(page, site_url, "ogród")

    filter_control(page, "Do roku").select_option("2020")

    expect(results_list(page).locator(".tytul")).to_have_text(["Doskonały Ojciec"])


def test_opening_a_search_url_restores_query_filters_and_results(page, site_url):
    page.goto(site_url + "?q=Jezus&kategoria=Ostatnia+strona&forma=Artyku%C5%82&od=2020&do=2020")

    expect(results_list(page).locator(".tytul")).to_have_text(["Jezus dał samego siebie"])
    expect(page.get_by_role("searchbox", name="Szukaj")).to_have_value("Jezus")
    expect(page.get_by_label("Kategoria")).to_have_value("Ostatnia strona")
    expect(page.get_by_label("Forma")).to_have_value("Artykuł")
    expect(page.get_by_label("Od roku")).to_have_value("2020")
    expect(page.get_by_label("Do roku")).to_have_value("2020")


def test_opening_a_url_with_any_series_restores_the_filter(page, site_url):
    page.goto(site_url + "?seria=tak&od=2025")

    expect(page.get_by_label("Seria")).to_have_value("tak")
    expect(results_list(page).locator(".tytul")).to_have_text([
        "Triumf w czasie prześladowań (rozdział 6, część 1)",
        "Niegasnący płomień (część czwarta)",
    ])


def test_opening_a_url_with_a_series_lists_its_episodes_in_order(page, series_site_url):
    page.goto(series_site_url + "?seria=zmiana-na-lepsze")

    expect(page.get_by_label("Seria")).to_have_value("zmiana-na-lepsze")
    expect(results_list(page).locator(".tytul")).to_have_text([
        "Zmiana na lepsze (cześć 1)",
        "Punktualne lądowanie (część dziesiąta)",
    ])


def url_params(page: Page) -> dict:
    return parse_qs(urlparse(page.url).query)


def test_query_and_filter_changes_update_the_url(page, site_url):
    search(page, site_url, "Jezus")
    filter_control(page, "Forma").select_option("Wiersz")
    filter_control(page, "Od roku").select_option("2020")
    filter_control(page, "Seria").select_option("tak")

    assert url_params(page) == {"q": ["Jezus"], "forma": ["Wiersz"], "od": ["2020"], "seria": ["tak"]}


def test_back_button_restores_the_previous_search(page, site_url):
    search(page, site_url, "Jezus")
    filter_control(page, "Forma").select_option("Wiersz")
    expect(results_list(page)).to_have_count(3)

    page.go_back()

    expect(page.get_by_label("Forma")).to_have_value("")
    expect(page.get_by_role("searchbox", name="Szukaj")).to_have_value("Jezus")
    expect(results_list(page)).to_have_count(10)


def test_back_button_skips_over_the_letters_of_a_typed_query(page, site_url):
    page.goto(site_url)
    page.get_by_role("searchbox", name="Szukaj").press_sequentially("ogród")
    filter_control(page, "Do roku").select_option("2020")

    page.go_back()
    expect(page.get_by_role("searchbox", name="Szukaj")).to_have_value("ogród")
    expect(page.get_by_label("Do roku")).to_have_value("")
    page.go_back()

    expect(page.get_by_role("searchbox", name="Szukaj")).to_have_value("")
    expect(results_list(page)).to_have_count(0)


def test_clicking_a_tag_lists_all_articles_with_that_tag(page, site_url):
    results = search(page, site_url, "wieloryba")

    results.first.get_by_role("button", name="pokusa").click()

    expect(page.get_by_role("searchbox", name="Szukaj")).to_have_value("")
    expect(results_list(page).locator(".tytul")).to_have_text([
        "Chrześcijańska zbroja i jej cel",
        "Kto zjada wieloryba?",
        "Niszczące skutki ukrytego grzechu",
        "Wypędzanie Egiptu z Izraela",
        "Lepszy sposób na świętowanie",
    ])
    assert url_params(page) == {"tag": ["pokusa"]}


def test_clicking_an_author_lists_all_their_articles(page, edited_site_url):
    results = search(page, edited_site_url, "wieloryba")

    results.first.get_by_role("button", name="Rebecca Martin").click()

    expect(page.get_by_role("searchbox", name="Szukaj")).to_have_value("")
    expect(results_list(page).locator(".tytul")).to_have_text(["„Kto jest moim bliźnim?”", "Kto zjada wieloryba?"])
    assert url_params(page) == {"autor": ["Rebecca Martin"]}


def test_clicking_a_series_lists_all_its_episodes_in_order(page, series_site_url):
    results = search(page, series_site_url, "Punktualne lądowanie")

    results.first.locator(".seria").get_by_role("button", name="Punktualne lądowanie").click()

    expect(page.get_by_role("searchbox", name="Szukaj")).to_have_value("")
    expect(results_list(page).locator(".tytul")).to_have_text([
        "Zmiana na lepsze (cześć 1)",
        "Punktualne lądowanie (część dziesiąta)",
    ])
    assert url_params(page) == {"seria": ["zmiana-na-lepsze"]}


def test_one_action_clears_all_filters_and_keeps_the_query(page, site_url):
    page.goto(site_url + "?q=Jezus&kategoria=Poezja&forma=Wiersz&seria=tak&od=2015&do=2020&tag=krzy%C5%BC&autor=Jan")

    page.get_by_role("button", name="Wyczyść filtry").click()

    expect(results_list(page)).to_have_count(10)
    assert url_params(page) == {"q": ["Jezus"]}
    for label in ("Kategoria", "Forma", "Seria", "Od roku", "Do roku"):
        expect(page.get_by_label(label)).to_have_value("")


@pytest.mark.parametrize(
    "params, shown",
    [("tag=pokusa", "Tag: pokusa"), ("autor=Rebecca+Martin", "Autor: Rebecca Martin")],
)
def test_active_tag_or_author_filter_is_shown(page, site_url, params, shown):
    page.goto(f"{site_url}?{params}")

    expect(page.locator("#filtry")).to_contain_text(shown)


def test_reader_sets_a_filter_with_the_keyboard_alone(page, site_url):
    page.goto(site_url)
    summary = page.locator("summary", has_text="Filtry")
    for _ in range(15):
        page.keyboard.press("Tab")
        if summary.evaluate("el => el === document.activeElement"):
            break
    page.keyboard.press("Enter")
    series = page.get_by_label("Seria")
    for _ in range(15):
        page.keyboard.press("Tab")
        if series.evaluate("el => el === document.activeElement"):
            break

    page.keyboard.press("ArrowDown")

    expect(results_list(page)).to_have_count(7)


def test_filters_fit_a_phone_screen_without_horizontal_scrolling(page, site_url):
    page.set_viewport_size({"width": 360, "height": 740})
    page.goto(site_url + "?kategoria=Cz%C4%99%C5%9B%C4%87+historyczna&autor=Marilyn+Senterfitt&tag=uwielbienie")
    expect(results_list(page)).to_have_count(1)

    assert page.evaluate("document.documentElement.scrollWidth") <= 360


def test_removing_the_tag_filter_keeps_the_query_and_other_filters(page, site_url):
    page.goto(site_url + "?q=Jezus&kategoria=Poezja&tag=pokusa")

    page.get_by_role("button", name="Usuń tag: pokusa").click()

    assert url_params(page) == {"q": ["Jezus"], "kategoria": ["Poezja"]}
    expect(page.locator("#wybrane")).not_to_contain_text("pokusa")


def test_removing_the_author_filter_keeps_the_query_and_other_filters(page, site_url):
    page.goto(site_url + "?q=Jezus&tag=pokusa&autor=Rebecca+Martin")

    page.get_by_role("button", name="Usuń autora: Rebecca Martin").click()

    assert url_params(page) == {"q": ["Jezus"], "tag": ["pokusa"]}
    expect(page.locator("#wybrane")).to_have_text("Tag: pokusa×")


def test_back_button_restores_a_removed_tag_filter(page, site_url):
    page.goto(site_url + "?tag=pokusa")
    expect(results_list(page)).to_have_count(5)
    page.get_by_role("button", name="Usuń tag: pokusa").click()
    expect(results_list(page)).to_have_count(0)

    page.go_back()

    expect(page.locator("#wybrane")).to_contain_text("Tag: pokusa")
    expect(results_list(page)).to_have_count(5)
