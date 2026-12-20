(async function () {
  // The filters start folded away unless the URL already sets one.
  const panel = document.getElementById("panel-filtrow");
  const params = new URLSearchParams(location.search);
  panel.open = ["kategoria", "forma", "seria", "od", "do", "tag", "autor"].some((name) => params.get(name));
  const input = document.getElementById("q");
  const list = document.getElementById("wyniki");
  const status = document.getElementById("liczba-wynikow");
  const category = document.getElementById("kategoria");
  const form = document.getElementById("forma");
  const series = document.getElementById("seria");
  const yearFrom = document.getElementById("od");
  const yearTo = document.getElementById("do");
  const tag = document.getElementById("tag");
  const author = document.getElementById("autor");
  const chosen = document.getElementById("wybrane");
  const [documents, formMap] = await Promise.all(
    ["api/search-index.json", "api/form-map.json"].map(async (url) => (await fetch(url)).json()),
  );
  const index = new MiniSearch({
    fields: ["titles", "series_titles", "tags", "authors", "notes"],
    // Documents carry their searchable fields already as folded lemmas.
    extractField: (doc, field) => (field === "id" ? doc.id : doc.terms[field]),
    searchOptions: {
      boost: { titles: 5, series_titles: 4, tags: 3, authors: 2, notes: 1 },
    },
  });
  index.addAll(documents);
  const byId = new Map(documents.map((doc) => [doc.id, doc]));

  function fillOptions(select, values) {
    select.append(...values.map((value) => new Option(value, value)));
  }

  const years = documents.map((doc) => doc.year);
  const allYears = Array.from({ length: Math.max(...years) - Math.min(...years) + 1 }, (_, i) => String(Math.min(...years) + i));
  fillOptions(yearFrom, allYears);
  fillOptions(yearTo, allYears);
  const seriesBySlug = new Map(documents.filter((doc) => doc.series).map((doc) => [doc.series.slug, doc.series.title]));
  series.append(
    ...[...seriesBySlug].sort(([, a], [, b]) => a.localeCompare(b, "pl")).map(([slug, title]) => new Option(title, slug)),
  );
  fillOptions(category, [...new Set(documents.map((doc) => doc.category))].sort((a, b) => a.localeCompare(b, "pl")));

  function span(className, text) {
    const el = document.createElement("span");
    el.className = className;
    el.textContent = text;
    return el;
  }

  function link(className, text, href) {
    const el = document.createElement("a");
    el.className = className;
    el.textContent = text;
    el.href = href;
    return el;
  }

  // Following a tag, an author or a series starts a new browse: the query is dropped, filters stay.
  function followButton(text, control, value = text) {
    const el = document.createElement("button");
    el.type = "button";
    el.textContent = text;
    el.addEventListener("click", () => {
      input.value = "";
      control.value = value;
      // Show the filter just set, so it can be seen and cleared.
      panel.open = true;
      commit(false);
    });
    return el;
  }

  function buttonList(className, values, control) {
    const el = span(className, "");
    values.forEach((value, i) => el.append(...(i ? [", "] : []), followButton(value, control)));
    return el;
  }

  function countMessage(n) {
    const lastTwo = n % 100;
    const last = n % 10;
    if (n === 0) return "Brak wyników. Spróbuj innych słów.";
    if (n === 1) return "1 wynik";
    if (last >= 2 && last <= 4 && (lastTwo < 12 || lastTwo > 14)) return `${n} wyniki`;
    return `${n} wyników`;
  }

  function render(hits) {
    status.textContent = input.value.trim() || filtersActive() ? countMessage(hits.length) : "";
    list.replaceChildren(...hits.map(({ id }) => {
      const doc = byId.get(id);
      const item = document.createElement("li");
      if (doc.thumbnail) {
        const cover = document.createElement("img");
        cover.className = "okladka";
        cover.src = doc.thumbnail;
        cover.alt = "";
        cover.width = 231;
        cover.height = 300;
        cover.loading = "lazy";
        // A missing preview on ziarnoprawdy.pl must not leave a broken image.
        cover.addEventListener("error", () => (coverLink || cover).remove());
        // The title already links to the PDF, so this second link stays out of the tab order and the accessibility tree.
        const coverLink = doc.pdf && link("okladka-link", "", doc.pdf);
        if (coverLink) {
          coverLink.tabIndex = -1;
          coverLink.setAttribute("aria-hidden", "true");
          coverLink.append(cover);
        }
        item.append(coverLink || cover);
      }
      const source = document.createElement("small");
      source.className = "zrodlo";
      source.append(link("numer", doc.issue, doc.issue_path), ", ", span("strona", `s. ${doc.page}`));
      item.append(
        doc.pdf ? link("tytul", doc.title, doc.pdf) : span("tytul", doc.title),
        source,
        span("kategoria", doc.category),
        span("forma", doc.form),
      );
      if (doc.series) {
        const el = span("seria", "Seria: ");
        el.append(followButton(doc.series.title, series, doc.series.slug));
        if (doc.series.part) el.append(`, ${doc.series.part}`);
        item.append(el);
      }
      if (doc.authors.length) item.append(buttonList("autorzy", doc.authors, author));
      item.append(buttonList("tagi", doc.tags, tag));
      return item;
    }));
  }

  // The tokenization rule from ziarno_index/morphology.py; keep both in step.
  function words(text) {
    return text.normalize("NFC").toLowerCase().match(/\p{L}+/gu) || [];
  }

  function fold(word) {
    return word.normalize("NFD").replace(/\p{M}/gu, "").replace(/ł/g, "l");
  }

  function wordTerms(word) {
    const lemmas = formMap[word] || formMap[fold(word)] || [];
    return [...new Set([word, ...lemmas].map(fold))];
  }

  // Each query word matches any of its terms. Only the last word is a prefix,
  // as the reader may still be typing it.
  function query(text) {
    const queryWords = words(text);
    return {
      queries: queryWords.map((word, i) => ({
        queries: wordTerms(word),
        prefix: i === queryWords.length - 1,
        // One edit tolerated; shorter words would match too much noise.
        fuzzy: (term) => (term.length >= 4 ? 1 : 0),
      })),
    };
  }

  function newestFirstOnTies(a, b) {
    return b.score - a.score || byId.get(b.id).issue_key.localeCompare(byId.get(a.id).issue_key);
  }

  function filtersActive() {
    return Boolean(category.value || form.value || series.value || yearFrom.value || yearTo.value || tag.value || author.value);
  }

  function matchesFilters({ id }) {
    const doc = byId.get(id);
    return (
      (!category.value || doc.category === category.value) &&
      (!form.value || doc.form === form.value) &&
      (!series.value || (series.value === "tak" ? doc.series !== null : doc.series?.slug === series.value)) &&
      (!yearFrom.value || doc.year >= Number(yearFrom.value)) &&
      (!yearTo.value || doc.year <= Number(yearTo.value)) &&
      (!tag.value || doc.tags.includes(tag.value)) &&
      (!author.value || doc.authors.includes(author.value))
    );
  }

  // Documents come in issue order, then page order; browsing shows newest issues first.
  const newestFirst = [...documents].sort((a, b) => b.issue_key.localeCompare(a.issue_key));

  function hits() {
    if (input.value.trim()) return index.search(query(input.value)).filter(matchesFilters).sort(newestFirstOnTies);
    if (!filtersActive()) return [];
    // One series is browsed in reading order, everything else newest first.
    const order = series.value && series.value !== "tak" ? documents : newestFirst;
    return order.filter(matchesFilters);
  }

  // URL parameter → control; `seria` is "tak" (any series) or a series slug.
  const controls = { q: input, kategoria: category, forma: form, seria: series, od: yearFrom, do: yearTo, tag, autor: author };

  function restore(params) {
    for (const [name, control] of Object.entries(controls)) {
      const value = params.get(name) || "";
      control.value = value;
    }
  }

  function currentParams() {
    const params = new URLSearchParams();
    for (const [name, control] of Object.entries(controls)) {
      const value = control.value.trim();
      if (value) params.set(name, value);
    }
    return params;
  }

  // Every change gets its own history entry, except that consecutive keystrokes
  // share one, so the back button does not undo a query letter by letter.
  function commit(typing) {
    const search = currentParams().toString();
    const url = search ? `?${search}` : location.pathname;
    if (typing && history.state?.typing) history.replaceState({ typing }, "", url);
    else history.pushState({ typing }, "", url);
    update();
  }

  // An active tag or author filter, with a button that removes only that filter.
  function chip(text, removeLabel, control) {
    const remove = document.createElement("button");
    remove.type = "button";
    remove.textContent = "×";
    remove.setAttribute("aria-label", removeLabel);
    remove.addEventListener("click", () => {
      control.value = "";
      commit(false);
    });
    const el = span("chip", text);
    el.append(remove);
    return el;
  }

  function update() {
    chosen.replaceChildren(
      ...[["Tag", "tag", tag], ["Autor", "autora", author]]
        .filter(([, , control]) => control.value)
        .map(([label, accusative, control]) => chip(`${label}: ${control.value}`, `Usuń ${accusative}: ${control.value}`, control)),
    );
    render(hits());
  }
  input.addEventListener("input", () => commit(true));
  for (const control of [category, form, series, yearFrom, yearTo]) {
    control.addEventListener("change", () => commit(false));
  }
  document.getElementById("wyczysc").addEventListener("click", () => {
    const params = new URLSearchParams();
    if (input.value.trim()) params.set("q", input.value);
    restore(params);
    commit(false);
  });
  window.addEventListener("popstate", () => {
    restore(new URLSearchParams(location.search));
    update();
  });
  const initial = new URLSearchParams(location.search);
  // Text typed while the documents were loading wins over the URL.
  if (input.value) initial.set("q", input.value);
  restore(initial);
  update();
})();
