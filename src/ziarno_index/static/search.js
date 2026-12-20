(async function () {
  const input = document.getElementById("q");
  const list = document.getElementById("wyniki");
  const status = document.getElementById("liczba-wynikow");
  const documents = await (await fetch("api/search-index.json")).json();
  const index = new MiniSearch({
    fields: ["titles", "series_titles", "tags", "authors", "notes"],
    extractField: (doc, field) => [].concat(doc[field]).join(" "),
    searchOptions: {
      boost: { titles: 5, series_titles: 4, tags: 3, authors: 2, notes: 1 },
      prefix: (term, i, terms) => i === terms.length - 1,
      // One edit tolerated; shorter words would match too much noise.
      fuzzy: (term) => (term.length >= 4 ? 1 : 0),
    },
  });
  index.addAll(documents);
  const byId = new Map(documents.map((doc) => [doc.id, doc]));

  function span(className, text) {
    const el = document.createElement("span");
    el.className = className;
    el.textContent = text;
    return el;
  }

  function link(className, text, href, label) {
    const el = document.createElement("a");
    el.className = className;
    el.textContent = text;
    el.href = href;
    if (label) el.setAttribute("aria-label", label);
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
    status.textContent = input.value.trim() ? countMessage(hits.length) : "";
    list.replaceChildren(...hits.map(({ id }) => {
      const doc = byId.get(id);
      const item = document.createElement("li");
      item.append(
        span("tytul", doc.title),
        link("numer", doc.issue, doc.issue_path),
        span("strona", `s. ${doc.page}`),
        span("kategoria", doc.category),
        span("forma", doc.form),
      );
      if (doc.authors.length) item.append(span("autorzy", doc.authors.join(", ")));
      item.append(span("tagi", doc.tags.join(", ")));
      if (doc.pdf) item.append(link("pdf", "PDF", doc.pdf, `PDF: ${doc.title}`));
      if (doc.copy) item.append(link("kopia", "kopia", doc.copy, `Kopia PDF: ${doc.title}`));
      return item;
    }));
  }

  function newestFirstOnTies(a, b) {
    return b.score - a.score || byId.get(b.id).issue_key.localeCompare(byId.get(a.id).issue_key);
  }

  const update = () => render(index.search(input.value).sort(newestFirstOnTies));
  input.addEventListener("input", update);
  // Text typed while the documents were loading.
  if (input.value) update();
})();
