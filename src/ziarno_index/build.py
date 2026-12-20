"""Turns the data directory into the static site directory."""

import json
import shutil
from pathlib import Path
from urllib.parse import urlparse

from jinja2 import Environment, PackageLoader, select_autoescape

from ziarno_index.validation import load_tag_vocabulary, validate_issue

STATIC_DIR = Path(__file__).parent / "static"

MONTHS = [
    "Styczeń", "Luty", "Marzec", "Kwiecień", "Maj", "Czerwiec",
    "Lipiec", "Sierpień", "Wrzesień", "Październik", "Listopad", "Grudzień",
]

FORM_LABELS = {
    "article": "Artykuł",
    "story": "Opowiadanie",
    "poem": "Wiersz",
    "book_excerpt": "Fragment książki",
}

_env = Environment(
    loader=PackageLoader("ziarno_index"),
    autoescape=select_autoescape(),
    trim_blocks=True,
    lstrip_blocks=True,
)


class BuildError(Exception):
    def __init__(self, problems: list[str]):
        super().__init__("\n".join(problems))
        self.problems = problems


def _load_issues(data_dir: Path) -> list[tuple[dict, str]]:
    """Returns validated (issue, raw file text) pairs sorted by year and month.

    Raises BuildError listing every problem in every file, so one run shows all of them.
    """
    vocabulary = load_tag_vocabulary(data_dir / "tags.md")
    loaded, problems = [], []
    for path in sorted((data_dir / "issues").glob("*.json")):
        raw = path.read_text()
        try:
            issue = json.loads(raw)
        except json.JSONDecodeError as e:
            problems.append(f"{path.name}: not valid JSON ({e})")
            continue
        errors = validate_issue(issue, vocabulary).errors
        problems += [f"{path.name}: {error}" for error in errors]
        if not errors:
            loaded.append((issue, raw))
    if problems:
        raise BuildError(problems)
    return sorted(loaded, key=lambda pair: (pair[0]["issue"]["year"], pair[0]["issue"]["month"]))


def _key(issue: dict) -> str:
    return f"{issue['issue']['year']}-{issue['issue']['month']:02d}"


def build_site(data_dir: Path, out_dir: Path) -> None:
    loaded = _load_issues(data_dir)
    if data_dir.resolve().is_relative_to(out_dir.resolve()):
        raise BuildError([f"output directory {out_dir} must not contain the data directory"])
    # The site is always rebuilt from scratch, so removed issues leave no stale pages.
    shutil.rmtree(out_dir, ignore_errors=True)
    issues = [d for d, _ in loaded]
    api = out_dir / "api"
    (api / "issues").mkdir(parents=True, exist_ok=True)
    for d, raw in loaded:
        (api / "issues" / f"{_key(d)}.json").write_text(raw)
    summary = [
        {
            "year": d["issue"]["year"],
            "month": d["issue"]["month"],
            "number": d["issue"].get("number"),
            "pages": d["issue"]["pages"],
            "urls": d["issue"]["urls"],
            "article_count": len(d["articles"]),
            "path": f"numery/{_key(d)}/",
        }
        for d in issues
    ]
    (api / "issues.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2))
    for i, d in enumerate(issues):
        prev = issues[i - 1] if i > 0 else None
        next_ = issues[i + 1] if i + 1 < len(issues) else None
        _render_issue(d, prev, next_, out_dir)
    _render_archive(issues, out_dir)
    _render_home(out_dir)
    shutil.copy(STATIC_DIR / "style.css", out_dir / "style.css")


def _group_by_category(articles: list[dict]) -> list[tuple[str, list[dict]]]:
    groups: dict[str, list[dict]] = {}
    for article in articles:
        groups.setdefault(article["category"], []).append(article)
    return list(groups.items())


def _is_pdf(url: str) -> bool:
    return urlparse(url).path.lower().endswith(".pdf")


def _is_drive(url: str) -> bool:
    return urlparse(url).hostname == "drive.google.com"


def _pdf_links(urls: list[str]) -> tuple[str | None, str | None]:
    """Returns (primary, Drive copy); the primary link gets a page anchor only if it is a PDF file."""
    if not urls:
        return None, None
    primary, *rest = urls
    copy = next((u for u in rest if _is_drive(u)), None)
    return primary, copy


def _primary_href(url: str, page: int) -> str:
    return f"{url}#page={page}" if _is_pdf(url) else url


def _heading(d: dict) -> str:
    return f"{MONTHS[d['issue']['month'] - 1]} {d['issue']['year']}"


def _ref(d: dict | None) -> dict | None:
    return d and {"key": _key(d), "heading": _heading(d)}


def _render_issue(d: dict, prev: dict | None, next_: dict | None, out_dir: Path) -> None:
    target = out_dir / "numery" / _key(d)
    target.mkdir(parents=True, exist_ok=True)
    primary, copy = _pdf_links(d["issue"]["urls"])
    html = _env.get_template("issue.html").render(
        issue=d["issue"],
        primary=primary,
        copy=copy,
        primary_href=_primary_href,
        root="../../",
        heading=_heading(d),
        prev=_ref(prev),
        next=_ref(next_),
        categories=_group_by_category(d["articles"]),
        form_labels=FORM_LABELS,
    )
    (target / "index.html").write_text(html)


def _render_archive(issues: list[dict], out_dir: Path) -> None:
    years: dict[int, list[dict]] = {}
    for d in issues:
        years.setdefault(d["issue"]["year"], []).append(
            {"key": _key(d), "month": MONTHS[d["issue"]["month"] - 1], "number": d["issue"].get("number")}
        )
    html = _env.get_template("archive.html").render(
        root="../", years=sorted(years.items(), reverse=True)
    )
    (out_dir / "numery" / "index.html").write_text(html)


def _render_home(out_dir: Path) -> None:
    (out_dir / "index.html").write_text(_env.get_template("home.html").render(root="./"))
