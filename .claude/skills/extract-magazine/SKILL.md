---
name: extract-magazine
description: Konwertuje numer miesięcznika Ziarno Prawdy do JSON (spis treści, kategoria, autor, forma, seria, tagi). Wejście: PDF, link do PDF albo prośba o ostatni numer.
---

# Ziarno Prawdy – ekstrakcja numeru do JSON

Wyjście: jeden blok ```json zgodny ze schematem `ziarno-prawdy/issue/1.0` (szablon na końcu). Nic poza nim.

Nie streszczaj ani nie przepisuj treści artykułów. Treść czytasz wyłącznie po to, by ustalić autora, formę, serię i tagi.

Pliki referencyjne: `data/tags.md` (w katalogu głównym repo) – słownik znanych tagów. Przeczytaj go przed tagowaniem.

## Skąd wziąć PDF

1. **Załączony plik PDF** – użyj go. `source_file` = nazwa pliku. `urls`: po ustaleniu numeru, roku i miesiąca (krok 1 procedury) pobierz https://ziarnoprawdy.pl/ i dopasuj link w tej kolejności:
   1. nazwa pliku identyczna z `source_file`;
   2. ten sam numer wydania na początku nazwy pliku (np. `364…pdf`);
   3. ta sama angielska nazwa miesiąca i rok w nazwie pliku (np. `…April2025…pdf`).
   Wpisz wszystkie pasujące linki z pierwszego kroku, który dał wynik. Dopasowanie z kroku 2 lub 3 zgłoś w `warnings` („link dopasowany po numerze/dacie, nie po nazwie pliku”). Brak dopasowania albo brak dostępu do sieci → `[]`. Archiwum online zaczyna się od 2018 roku, więc dla starszych numerów wynik będzie pusty.
2. **Link do PDF** – pobierz go. `source_file` = ostatni segment ścieżki, `urls` = `[link]`.
3. **„Ostatni numer”, „numer z <miesiąc> <rok>” albo numer wydania** – pobierz https://ziarnoprawdy.pl/ (to jest strona „Archiwum PDF”). Zbierz wszystkie linki do PDF o nazwie `{numer}{MiesiącPoAngielsku}{RRRR}[pol|pl|-1].pdf`, np. `…/wp-content/uploads/2026/10/382October2026.pdf`.
   - Ostatni numer = link z najwyższym numerem wydania z nazwy pliku. Nie kieruj się kolejnością na stronie, polskimi etykietami miesięcy ani folderem `uploads/RRRR/MM` – bywają błędne.
   - Konkretny miesiąc = dopasuj angielską nazwę miesiąca i rok w nazwie pliku.
   - Pobierz wybrany PDF; `urls` = `[link]`. Jeśli PDF nie da się pobrać, spróbuj Google Drive (punkt 4), a gdy to też zawiedzie, zatrzymaj się i podaj link użytkownikowi, by go załączył.
4. **Numer z Google Drive** (archiwum 2010–2025, także numery bez linku online) – znajdź plik w kanonicznym folderze Drive „Ziarno Prawdy” (ID `1F6incsueRIcWoRCvpWIaNLSZrEFJdlQs`, podfoldery per rok) po nazwie pliku: 2010 `MM_RRRR.pdf`, 2011–2014 `RRRR_MM.pdf`, od 2015 `{numer}{MiesiącPoAngielsku}{RRRR}[pl|pol|-1].pdf`. Pobierz go. `source_file` = nazwa pliku. `urls`: dopasuj link z ziarnoprawdy.pl jak w punkcie 1.

**Miniatura okładki.** Gdy `urls` ma link z ziarnoprawdy.pl, znajdź na https://ziarnoprawdy.pl/ wpis z tym linkiem i weź `src` obrazka okładki z tego samego wpisu, np. `…/2025/04/364April2025-pdf-231x300.jpg`. Zapisz go w `thumbnail_url`. Nazwa obrazka różna od nazwy PDF we wpisie → dopisz ostrzeżenie. Brak linku z ziarnoprawdy.pl albo brak obrazka → pomiń pole.

**Link do Drive w każdym numerze.** Po ustaleniu `urls` znajdź ten sam numer w kanonicznym folderze Drive i dopisz na końcu `urls` link `https://drive.google.com/file/d/{id}/view`. Linki z ziarnoprawdy.pl zawsze stoją przed linkiem Drive. Brak pliku w Drive albo brak dostępu → pomiń link i dopisz ostrzeżenie.

## Procedura

1. **Nagłówek numeru.** Rok i miesiąc weź z linii „Czasopismo chrześcijańskie · <miesiąc> <rok> · Nie na sprzedaż” na okładce (nie z nazwy pliku). W starszych numerach kolejność i separatory są inne, np. „Czasopismo chrześcijańskie • Nie na sprzedaż • styczeń 2010”. Jeśli różnią się od nazwy pliku, dopisz ostrzeżenie. `number` weź z nazwy pliku, jeśli zaczyna się od numeru wydania (np. `364April2025.pdf` → 364), w przeciwnym razie `null`. Nazwy z lat 2010–2014 (`MM_RRRR.pdf`, `RRRR_MM.pdf`) nie zawierają numeru wydania → `null`. `pages` = numer strony pozycji „Ostatnia strona”.
2. **Okładka.** Tytuły z bloku „W tym numerze” (w starszych numerach „W tym wydaniu”) zapisz w `cover_highlights` dokładnie tak, jak są wydrukowane.
3. **Spis treści (strona 2).** Każda pozycja = jeden obiekt w `articles`, w kolejności ze spisu. `title` przepisz dosłownie ze spisu, łącznie z oznaczeniem części i literówkami. Numer strony to liczba na końcu wiersza; tytuł może zawierać własny wielokropek („Na początku Bóg stworzył... meduzę”), nie myl go z kropkami prowadzącymi.
   - **Spis niezgodny z treścią.** Sprawdź, czy tytuły ze spisu odpowiadają nagłówkom na wskazanych stronach. Spis bywa skopiowany z innego numeru (np. 2010-02 ma spis ze stycznia). Przy niezgodności zbuduj `articles` z nagłówków i banerów kategorii w PDF, sprawdź je z blokiem z okładki, `title` = nagłówek artykułu, i dopisz to jako pierwsze ostrzeżenie.
   - **Wstawki spoza spisu.** Krótki tekst z własnym tytułem, którego nie ma w spisie, dostaje własną pozycję i ostrzeżenie „spoza spisu”. Wstawkę bez tytułu (anegdota, łamigłówka) opisz tylko w `notes` sąsiedniego artykułu.
4. **Każdy artykuł.** Otwórz stronę `page` i przeczytaj nagłówek oraz pierwsze akapity (w razie potrzeby koniec artykułu – tam bywa nota o źródle). Ustal pola z sekcji niżej.
5. **Walidacja przed oddaniem.** Sprawdź: liczba pozycji = liczba wierszy spisu plus wstawki spoza spisu (przy spisie niezgodnym z treścią: liczba nagłówków); każda kategoria z listy występuje co najmniej raz; strony rosną niemalejąco; każda pozycja ma 3–7 tagów; `id` są unikalne; każdy tag spoza `data/tags.md` (poza postaciami) ma ostrzeżenie.

## Pola artykułu

| Pole | Reguła |
|---|---|
| `id` | `RRRR-MM-NN`, gdzie NN = `order` z zerem wiodącym, np. `2025-04-07` |
| `order` | pozycja w spisie od 1 |
| `category` | nazwa znormalizowana (sekcja „Kategorie”) |
| `category_label` | tylko gdy w spisie stoi inna nazwa niż znormalizowana, np. „Artykuł wstępny” |
| `title` | dosłownie ze spisu |
| `title_clean` | tytuł bez oznaczenia części/rozdziału, z poprawioną oczywistą literówką |
| `title_variants` | inne brzmienia tego samego tytułu z okładki lub nagłówka artykułu, jeśli różnią się od `title_clean` (np. „Nic oprócz liści” vs „Nic poza liśćmi”) |
| `page` | liczba ze spisu |
| `authors` | z podpisu „—Imię Nazwisko” przy tytule lub na końcu tekstu; bez myślnika i tytułów („Dr.”, „ks.”); inicjały zostaw jak w druku. Brak podpisu, a nota wprost nazywa autora tekstu („z pism Johna Wesleya”) → wpisz go. Tłumacza ani kompilatora („Zebrał: …”) nie wpisuj. Brak obu → `[]` |
| `form` | sekcja „Forma” |
| `series` | sekcja „Seria”; brak → `null` |
| `tags` | sekcja „Tagi” |
| `notes` | zawsze obecna lista, domyślnie `[]`. Krótkie fakty przydatne przy wyszukiwaniu lub łączeniu: „przedruk z The Timely Truth, lipiec 2018”, „kilka krótkich tekstów różnych autorów”, „ciąg dalszy na str. 34”, „podtytuł: Powrót córki marnotrawnej” |

### Kategorie

Dokładnie te wartości, w tej kolejności występowania w numerze:

`Słowo od redakcji` (w latach 2010–ok. 2019 w spisie: „Artykuł wstępny” → zapisz też `category_label`), `Nauczanie`, `Dla rodziców`, `Część historyczna`, `Część praktyczna`, `Dla młodzieży`, `Kącik dla dzieci`, `Fragment książki`, `Poezja`, `Ostatnia strona`.

Zniekształcenia w tekście („Dla rodzicó”, „Spis TreściTreści”) mapuj na najbliższą nazwę. Nieznana kategoria → ostrzeżenie i najbliższa nazwa.

### Forma

- `poem` – tekst wierszowany; zawsze w kategorii „Poezja”, czasem też gdzie indziej.
- `book_excerpt` – tekst jest wprost częścią książki: kategoria „Fragment książki” albo w nagłówku/nocie stoi „Fragment książki <tytuł>”, „Rozdział N”, „Pisząc tę książkę…”.
- `story` – narracja fabularna z bohaterami i dialogami, nie będąca fragmentem książki (typowo „Kącik dla dzieci”, „Dla młodzieży”, ale też „Dla rodziców”). Biografia lub reportaż o prawdziwych wydarzeniach to `article`, chyba że jest pisany jak beletrystyka z dialogami.
- `article` – wszystko inne (nauczanie, rozważanie, poradnik, ciekawostka przyrodnicza, biografia, quiz).

### Seria

Wypełnij `series`, gdy pozycja jest odcinkiem większej całości: oznaczenie w tytule („(część 3)”, „(część dziesiąta)”, „(część D)”, „(rozdział 2, część trzecia)”, „(Rozdział 8)”) albo nota w artykule („ciąg dalszy nastąpi”, „Fragment książki …”).

- `title` – tytuł całości po polsku. Dla książek weź go z nagłówka lub noty („Głowa rodziny” jest rozdziałem książki „Potrójny sznur” → `title`: „Potrójny sznur”). Gdy tytuł całości = tytuł w spisie, użyj `title_clean`.
- `original_title` – tytuł oryginału z noty redakcyjnej, zwykle na końcu odcinka: „Fragment książki A Good Different ©2011 TGS International…” → „A Good Different”. To główny klucz łączenia odcinków, bo polski tytuł tej samej książki potrafi się zmienić między numerami („Zmiana na lepsze” → „Dobra odmiana”). Brak noty → `null`.
- `kind` – `book` (fragmenty książki) albo `article_series` (cykl artykułów, np. „Relacje w Kościele”).
- `part` – liczba całkowita; słownie → liczba (pierwsza=1 … dwudziesta=20, dwudziesta pierwsza=21 itd.). Litery (A, B, C, D) zostaw jako string. Brak numeru części → `null`.
- `chapter` – numer rozdziału, jeśli podany w tytule lub nagłówku, inaczej `null`.
- `part_label` – oznaczenie dokładnie jak w spisie, np. „część dziesiąta”, „rozdział 2, część trzecia”; gdy spis go nie podaje – jak w nagłówku artykułu (np. „Część 1”).
- Rejestr znanych serii: https://norbiox.github.io/ziarnoprawdy-index/api/series.json (`api/series.json` z opublikowanej strony; każda seria ma `title`, `original_title`, `kind` i odcinki z numerem części) albo pole `series` w JSON-ach poprzednich numerów w `data/issues/`. Jeśli odcinek do którejś pasuje (ten sam `original_title`, albo ten sam autor i kolejny numer części), użyj dokładnie tamtej pisowni `title`.

### Tagi

3–7 tagów na artykuł, opisujących **o czym** jest tekst (temat, adresat, postać), nie jego formę ani kategorię (nie taguj „opowiadanie”, „dla dzieci”, „poezja” – to już są pola).

- Najpierw tagi z `data/tags.md`, w dokładnie tamtej pisowni. Mianownik liczby pojedynczej, małe litery, wielka tylko w nazwach własnych.
- Nowe tagi dodawaj bez limitu, gdy słownik nie pokrywa tematu. Każdy nowy tag zgłoś w `warnings` w formie: `Nowy tag: „<tag>” (<id artykułu>, …)` – jeden wpis na tag, ze wszystkimi artykułami, w których wystąpił.
- Postać biblijna lub historyczna, która jest głównym tematem tekstu, może być tagiem (np. „Jeremiasz”, „Menno Simons”) i nie wymaga ostrzeżenia.
- Pierwszy tag = najważniejszy temat.

### Ostrzeżenia

`warnings` (lista, domyślnie `[]`) zbiera wszystko, co wymaga przejrzenia przez człowieka: nowe tagi, nieustalonego autora, niepewną formę lub serię, rozbieżność daty z nazwą pliku, nieczytelny fragment. Krótko, z `id` artykułu.

## Szablon wyjścia

```json
{
  "schema_version": "1.0",
  "issue": {
    "number": 364,
    "year": 2025,
    "month": 4,
    "pages": 36,
    "source_file": "364April2025.pdf",
    "urls": ["https://ziarnoprawdy.pl/wp-content/uploads/2025/04/364April2025.pdf"],
    "thumbnail_url": "https://ziarnoprawdy.pl/wp-content/uploads/2025/04/364April2025-pdf-231x300.jpg",
    "cover_highlights": ["Niech raczej zostanie uzdrowiony"]
  },
  "articles": [
    {
      "id": "2025-04-15",
      "order": 15,
      "category": "Fragment książki",
      "title": "Niegasnący płomień (część czwarta)",
      "title_clean": "Niegasnący płomień",
      "page": 31,
      "authors": ["Claudia Esh"],
      "form": "book_excerpt",
      "series": {
        "title": "Niegasnący płomień",
        "original_title": null,
        "kind": "book",
        "part": 4,
        "chapter": 3,
        "part_label": "część czwarta"
      },
      "tags": ["prześladowanie", "anabaptyści", "wiara", "młodość", "historia Kościoła"],
      "notes": ["akcja: Niderlandy, 1568"]
    }
  ],
  "warnings": []
}
```

Pola opcjonalne `thumbnail_url`, `category_label` i `title_variants` pomijaj, gdy są puste. `notes` i `warnings` są zawsze obecne.
