#!/usr/bin/env python3
"""Build 1 Enoch reader data, static pages, and downloads from Charles 1913."""

from __future__ import annotations

import html
import json
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WIKI_DIR = Path("/tmp/enoch-wiki")
TEXT_PATH = ROOT / "canon" / "texts" / "14.json"
BOOK_DIR = ROOT / "canon" / "enoch"
SITE = "https://os.swaggconsulting.com"

SOURCE = (
    "R. H. Charles, The Book of Enoch (1 Enoch), in The Apocrypha and "
    "Pseudepigrapha of the Old Testament in English, Volume II, Oxford: "
    "Clarendon Press, 1913. Public domain."
)
NOTE = (
    "Charles's verse numbering is kept, including lettered verses, gaps, and "
    "verses printed out of numerical order. Chapters 91 to 93 keep Charles's "
    "chapter numbers. In his 1913 edition the Apocalypse of Weeks is rearranged, "
    "and the owner's reading copy prints chapter 92 before chapter 91. These "
    "pages keep chapters 1 to 108 in numerical order and leave each chapter's "
    "verses as Charles numbered them. Chapter 60 prints verse 25 between verses "
    "6 and 7. Chapter 89 prints verse 48b after verse 49. Chapter 90 prints "
    "verses 13 to 15 and 16 to 18 as doublets; both sets are included. Where "
    "Charles printed an Ethiopic column and a Greek column, the Ethiopic reading "
    "is the text here. Charles's restoration marks are not shown; the words he "
    "printed are kept. The Latin fragment beside chapter 106 is not part of the "
    "English translation and is omitted."
)

VERSE_RE = re.compile(
    r"(?:(?<=^)|(?<=[\s\n\"'‘’“”(\[]))"
    r"((?:\d+[a-z]?)|(?:[a-z]))\.\s+"
)


def download_wiki() -> None:
    WIKI_DIR.mkdir(parents=True, exist_ok=True)
    ua = {"User-Agent": "BaileyOS-Public-canon-builder/1.0 (public-domain text assembly)"}
    for n in range(1, 109):
        dest = WIKI_DIR / f"{n:03d}.wiki"
        if dest.exists() and dest.stat().st_size > 40:
            continue
        title = f"The_Book_of_Enoch_(Charles)/Chapter_{n:02d}"
        url = "https://en.wikisource.org/w/index.php?title=" + title + "&action=raw"
        req = urllib.request.Request(url, headers=ua)
        with urllib.request.urlopen(req, timeout=60) as resp:
            dest.write_bytes(resp.read())


def strip_header(text: str) -> str:
    if text.startswith("{{header"):
        end = text.find("}}")
        if end != -1:
            text = text[end + 2 :]
    return text


def cell_text(raw: str) -> str:
    raw = raw.strip()
    raw = re.sub(r"^!+\s*", "", raw)
    raw = re.sub(r"^\|+\s*", "", raw)
    return raw.strip()


def extract_tables(text: str, chapter: int) -> str:
    def repl(match: re.Match[str]) -> str:
        block = match.group(0)
        rows = re.split(r"\n\|-", block)
        kept: list[str] = []
        header_greek_or_latin = bool(
            re.search(r"Greek|Latin", block.split("|-", 1)[0] + rows[1] if len(rows) > 1 else block)
        )
        # Chapter 90 doublets are two English columns of the same book.
        keep_both = chapter == 90 and not header_greek_or_latin
        for row in rows:
            if "! Ethiopic" in row or "! Latin" in row or "Greek" in row and row.strip().startswith("!"):
                continue
            if row.strip() in {"{| class=\"wikitable\"", "|}", ""}:
                continue
            body = row
            body = re.sub(r"^\{\|[^\n]*\n?", "", body)
            body = body.replace("|}", "")
            if "||" in body:
                left, right = body.split("||", 1)
                left_txt = "\n".join(cell_text(line) for line in left.splitlines() if cell_text(line) and not cell_text(line).startswith("!"))
                right_txt = "\n".join(cell_text(line) for line in right.splitlines() if cell_text(line) and not cell_text(line).startswith("!"))
                if keep_both:
                    kept.append(left_txt)
                    kept.append(right_txt)
                else:
                    kept.append(left_txt)
            else:
                lines = []
                for line in body.splitlines():
                    cleaned = cell_text(line)
                    if cleaned and not cleaned.startswith("!"):
                        lines.append(cleaned)
                if lines:
                    kept.append("\n".join(lines))
        return "\n\n" + "\n\n".join(part for part in kept if part) + "\n\n"

    return re.sub(r"\{\|.*?\|\}", repl, text, flags=re.S)


def clean_marks(text: str) -> str:
    text = text.replace("⌈⌈", "").replace("⌉⌉", "")
    text = text.replace("⌈", "").replace("⌉", "")
    text = text.replace("〈", "").replace("〉", "")
    text = text.replace("†", "")
    text = text.replace("=", "")
    text = text.replace("\u00a0", " ")
    return text


def chapter_body(raw: str, chapter: int) -> str:
    text = strip_header(raw)
    text = extract_tables(text, chapter)
    lines = []
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("===") and stripped.endswith("==="):
            continue
        if re.fullmatch(r"CHAPTER [IVXLCDM]+\.", stripped):
            continue
        lines.append(line)
    text = "\n".join(lines)
    text = clean_marks(text)
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def verse_int(label: str) -> int | None:
    match = re.match(r"(\d+)", label)
    return int(match.group(1)) if match else None


def accept_marker(label: str, last_num: int | None) -> bool:
    number = verse_int(label)
    if number is None:
        return last_num is not None
    if last_num is None:
        return number == 1
    # Keep Charles's small reorderings, and reject quantities such as "80."
    if number <= last_num:
        return True
    return number - last_num <= 20


def parse_verses(body: str) -> list[dict[str, str]]:
    raw_matches = list(VERSE_RE.finditer(body))
    matches = []
    last_num = None
    for match in raw_matches:
        label = match.group(1)
        if not accept_marker(label, last_num):
            continue
        matches.append(match)
        number = verse_int(label)
        if number is not None:
            last_num = number
    if not matches:
        cleaned = re.sub(r"\s+", " ", body).strip()
        return [{"n": "", "t": cleaned}] if cleaned else []
    verses: list[dict[str, str]] = []
    prefix = body[: matches[0].start()].strip()
    if prefix:
        raise ValueError(f"Unnumbered prefix: {prefix[:80]!r}")
    for i, match in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(body)
        chunk = body[match.end() : end]
        # Rejected numeric quantities stay inside the verse text.
        chunk = re.sub(r"\s+", " ", chunk).strip()
        verses.append({"n": match.group(1), "t": chunk})
    return verses


def load_chapters() -> list[list[dict[str, str]]]:
    download_wiki()
    chapters = []
    for n in range(1, 109):
        raw = (WIKI_DIR / f"{n:03d}.wiki").read_text(encoding="utf-8")
        body = chapter_body(raw, n)
        try:
            verses = parse_verses(body)
        except ValueError as exc:
            raise SystemExit(f"Chapter {n}: {exc}\nBODY:\n{body[:500]}") from exc
        if not verses or any(not v["t"] for v in verses):
            raise SystemExit(f"Chapter {n} has an empty verse: {verses}")
        if n == 90:
            verses = sorted(verses, key=lambda v: (verse_int(v["n"]) or 0, v["n"]))
        chapters.append(verses)
    return chapters


def write_json(chapters: list[list[dict[str, str]]]) -> None:
    payload = {
        "source": SOURCE,
        "note": NOTE,
        "parts": [{"title": "1 Enoch", "chapters": chapters}],
    }
    TEXT_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=None) + "\n", encoding="utf-8")


def verse_count(chapters: list[list[dict[str, str]]]) -> int:
    return sum(len(ch) for ch in chapters)


def plain_text(chapters: list[list[dict[str, str]]]) -> str:
    lines = [
        "The Book of Enoch (1 Enoch)",
        "Henok, book 14 of the 81 Canon",
        "",
        SOURCE,
        "",
        NOTE,
        "",
    ]
    for i, chapter in enumerate(chapters, 1):
        lines.append(f"Chapter {i}")
        lines.append("")
        for verse in chapter:
            label = f"{verse['n']} " if verse["n"] else ""
            lines.append(f"{label}{verse['t']}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def page_shell(title: str, description: str, canonical: str, body: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<link rel="canonical" href="{html.escape(canonical)}">
<meta property="og:type" content="website">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(description)}">
<meta property="og:url" content="{html.escape(canonical)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,560&family=Source+Sans+3:wght@400;600&display=swap" rel="stylesheet">
<style>
:root {{ --parchment:#f3ecdf; --ink:#1c1915; --seal:#8c2f2f; --card:#fffaf3; --muted:#5c564c; --line:#e4d9c8; }}
* {{ box-sizing:border-box; }}
body {{ margin:0; background:var(--parchment); color:var(--ink); font-family:"Source Sans 3",sans-serif; }}
header {{ background:var(--ink); color:var(--parchment); }}
.wrap {{ max-width:46rem; margin:0 auto; padding:1.25rem 1rem 2.5rem; }}
h1,h2 {{ font-family:Fraunces,serif; font-weight:560; margin:0; }}
h1 {{ font-size:clamp(2rem,6vw,2.8rem); line-height:1.05; }}
.eyebrow {{ letter-spacing:.18em; text-transform:uppercase; color:var(--seal); font-size:.75rem; font-weight:600; margin:0; }}
a {{ color:inherit; }}
.lede {{ color:rgba(243,236,223,.8); font-size:.95rem; }}
.back {{ display:inline-flex; align-items:center; min-height:2.75rem; padding:0 1rem; border-radius:999px; border:1px solid rgba(243,236,223,.45); font-weight:600; text-decoration:none; }}
.card {{ background:var(--card); border-radius:1.4rem; padding:1.25rem; box-shadow:0 8px 24px rgba(28,25,21,.06); margin-top:1rem; }}
.muted {{ color:var(--muted); font-size:.9rem; }}
.verse {{ margin:0 0 .7rem; line-height:1.55; }}
.vn {{ color:var(--seal); font-size:.75rem; font-weight:600; margin-right:.4rem; }}
.nav {{ display:flex; flex-wrap:wrap; gap:.5rem; margin-top:1rem; }}
.nav a, .dl {{ display:inline-flex; align-items:center; min-height:2.75rem; padding:0 1rem; border-radius:999px; background:var(--ink); color:var(--parchment); text-decoration:none; font-weight:600; }}
.chapters {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(3.2rem,1fr)); gap:.4rem; margin-top:1rem; }}
.chapters a {{ display:flex; align-items:center; justify-content:center; min-height:2.75rem; border-radius:.8rem; background:var(--parchment); text-decoration:none; font-weight:600; }}
</style>
</head>
<body>
<header>
  <div class="wrap">
    <p class="eyebrow">81 Canon · Ethiopian Bible</p>
    <h1>Book of Enoch</h1>
    <p class="lede">1 Enoch, also called Henok. R. H. Charles translation, 1913. Free to read.</p>
    <p><a class="back" href="/canon/">Open the 81 Canon reader</a></p>
  </div>
</header>
<main class="wrap">
{body}
</main>
</body>
</html>
"""


def chapter_links(current: int | None) -> str:
    items = []
    for n in range(1, 109):
        label = str(n)
        if current == n:
            items.append(f'<span aria-current="page">{label}</span>')
        else:
            items.append(f'<a href="/canon/enoch/{n}/">{label}</a>')
    return '<nav class="chapters" aria-label="Chapters of 1 Enoch">' + "".join(items) + "</nav>"


def render_verses(chapter: list[dict[str, str]]) -> str:
    parts = []
    for verse in chapter:
        num = f'<span class="vn">{html.escape(verse["n"])}</span>' if verse["n"] else ""
        parts.append(f'<p class="verse">{num}{html.escape(verse["t"])}</p>')
    return "\n".join(parts)


def write_pages(chapters: list[list[dict[str, str]]]) -> None:
    BOOK_DIR.mkdir(parents=True, exist_ok=True)
    total = verse_count(chapters)
    book_body = f"""
<article class="card">
  <h2>1 Enoch in the Ethiopian Bible</h2>
  <p>The Book of Enoch, called Henok in this 81 Canon, is book 14. This is the full English text of 1 Enoch in 108 chapters, translated by R. H. Charles and published in 1913.</p>
  <p class="muted">{html.escape(SOURCE)}</p>
  <p class="muted">{html.escape(NOTE)}</p>
  <p>{len(chapters)} chapters, {total} numbered verses.</p>
  <div class="nav">
    <a class="dl" href="/canon/enoch/1-enoch-charles.pdf">Download PDF</a>
    <a class="dl" href="/canon/enoch/1-enoch-charles.txt">Download text</a>
    <a href="/canon/">Read in the 81 Canon</a>
  </div>
  {chapter_links(None)}
</article>
"""
    (BOOK_DIR / "index.html").write_text(
        page_shell(
            "Book of Enoch (1 Enoch), Charles translation | Ethiopian Bible",
            "Read the Book of Enoch, 1 Enoch, in the Ethiopian Bible. Full 108 chapters of R. H. Charles's 1913 translation, free to read and download.",
            f"{SITE}/canon/enoch/",
            book_body,
        ),
        encoding="utf-8",
    )
    for n, chapter in enumerate(chapters, 1):
        prev_link = f'<a href="/canon/enoch/{n-1}/">Chapter {n-1}</a>' if n > 1 else '<a href="/canon/enoch/">Book of Enoch</a>'
        next_link = f'<a href="/canon/enoch/{n+1}/">Chapter {n+1}</a>' if n < 108 else '<a href="/canon/enoch/">Book of Enoch</a>'
        body = f"""
<article class="card">
  <p class="muted"><a href="/canon/enoch/">Book of Enoch</a> · 1 Enoch · Ethiopian Bible</p>
  <h2>1 Enoch Chapter {n}</h2>
  <p class="muted">Book of Enoch, chapter {n} of 108. R. H. Charles, 1913.</p>
  {render_verses(chapter)}
  <p class="muted">{html.escape(SOURCE)}</p>
  <div class="nav">
    {prev_link}
    {next_link}
    <a href="/canon/enoch/">All chapters</a>
    <a href="/canon/">81 Canon reader</a>
  </div>
  <div class="nav">
    <a class="dl" href="/canon/enoch/1-enoch-charles.pdf">Download PDF</a>
    <a class="dl" href="/canon/enoch/1-enoch-charles.txt">Download text</a>
  </div>
</article>
"""
        dest = BOOK_DIR / str(n)
        dest.mkdir(parents=True, exist_ok=True)
        (dest / "index.html").write_text(
            page_shell(
                f"1 Enoch Chapter {n} | Book of Enoch | Ethiopian Bible",
                f"1 Enoch chapter {n} from the Book of Enoch in the Ethiopian Bible. Full chapter text in R. H. Charles 1913 translation, free to read.",
                f"{SITE}/canon/enoch/{n}/",
                body,
            ),
            encoding="utf-8",
        )


def write_print_html(chapters: list[list[dict[str, str]]]) -> Path:
    parts = [
        "<!DOCTYPE html><html lang='en'><head><meta charset='UTF-8'>",
        "<title>The Book of Enoch (1 Enoch)</title>",
        "<style>body{font-family:Georgia,serif;max-width:40rem;margin:1.5rem auto;line-height:1.45;color:#1c1915}",
        "h1,h2{font-weight:600} .vn{color:#8c2f2f;font-weight:600;margin-right:.35rem}",
        "p{margin:.35rem 0} .note{font-size:.9rem}</style></head><body>",
        "<h1>The Book of Enoch (1 Enoch)</h1>",
        "<p>Henok, book 14 of the 81 Canon. Ethiopian Bible.</p>",
        f"<p class='note'>{html.escape(SOURCE)}</p>",
        f"<p class='note'>{html.escape(NOTE)}</p>",
    ]
    for n, chapter in enumerate(chapters, 1):
        parts.append(f"<h2>Chapter {n}</h2>")
        for verse in chapter:
            num = f"<span class='vn'>{html.escape(verse['n'])}</span>" if verse["n"] else ""
            parts.append(f"<p>{num}{html.escape(verse['t'])}</p>")
    parts.append("</body></html>")
    path = Path("/tmp/enoch-build/1-enoch-print.html")
    path.write_text("".join(parts), encoding="utf-8")
    return path


def write_sitemap() -> None:
    urls = [
        f"{SITE}/",
        f"{SITE}/canon/",
        f"{SITE}/canon/enoch/",
    ]
    urls.extend(f"{SITE}/canon/enoch/{n}/" for n in range(1, 109))
    lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for url in urls:
        lines.append("  <url>")
        lines.append(f"    <loc>{url}</loc>")
        lines.append("  </url>")
    lines.append("</urlset>")
    lines.append("")
    (ROOT / "sitemap.xml").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    chapters = load_chapters()
    if len(chapters) != 108:
        raise SystemExit(f"Expected 108 chapters, got {len(chapters)}")
    write_json(chapters)
    BOOK_DIR.mkdir(parents=True, exist_ok=True)
    (BOOK_DIR / "1-enoch-charles.txt").write_text(plain_text(chapters), encoding="utf-8")
    write_pages(chapters)
    write_print_html(chapters)
    write_sitemap()
    print(f"chapters={len(chapters)} verses={verse_count(chapters)}")
    for n in (1, 5, 22, 32, 60, 89, 90, 91, 92, 93, 106, 108):
        nums = [v["n"] for v in chapters[n - 1]]
        print(n, nums)


if __name__ == "__main__":
    main()
