#!/usr/bin/env python3
"""Build static canon pages, downloads, sitemap, and credits. Does not alter scripture."""

from __future__ import annotations

import html
import json
import zipfile
from pathlib import Path

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

ROOT = Path(__file__).resolve().parents[2]
CANON = ROOT / "canon"
SITE = "https://os.swaggconsulting.com"
OG = f"{SITE}/og-canon.png"

KJV_CREDIT = (
    "King James Version, 1769 text, with the Apocrypha. "
    "This is not a translation from Ge'ez. "
    "Public domain in the United States and most countries. "
    "In the United Kingdom, rights in the King James Version are vested in the Crown."
)
ENOCH_CREDIT = (
    "R. H. Charles, The Book of Enoch (1 Enoch), in The Apocrypha and "
    "Pseudepigrapha of the Old Testament in English, Volume II, Oxford: "
    "Clarendon Press, 1913. Public domain."
)
CANON_NOTE = (
    "This is the 81-book canon of the Ethiopian Orthodox Tewahedo Church, "
    "counted as 46 books of the Old Testament and 35 of the New Testament. "
    "This is an independent English edition. It is not affiliated with or endorsed by the church. "
    "68 of 81 books have text here."
)

# Shelf book number -> list of (part index or None for parent-only, slug, search name)
# Parent pages are separate.
BOOKS = {
    1: [("genesis", "Genesis")],
    2: [("exodus", "Exodus")],
    3: [("leviticus", "Leviticus")],
    4: [("numbers", "Numbers")],
    5: [("deuteronomy", "Deuteronomy")],
    6: [("joshua", "Joshua")],
    7: [("judges", "Judges")],
    8: [("ruth", "Ruth")],
    9: [("1-samuel", "1 Samuel"), ("2-samuel", "2 Samuel")],
    10: [("1-kings", "1 Kings"), ("2-kings", "2 Kings")],
    11: [("1-chronicles", "1 Chronicles")],
    12: [("2-chronicles", "2 Chronicles")],
    14: [("enoch", "1 Enoch")],
    15: [("ezra", "Ezra"), ("nehemiah", "Nehemiah")],
    16: [("1-esdras", "1 Esdras"), ("2-esdras", "2 Esdras")],
    17: [("tobit", "Tobit")],
    18: [("judith", "Judith")],
    19: [("esther", "Esther"), ("additions-to-esther", "Additions to Esther")],
    22: [("job", "Job")],
    23: [("psalms", "Psalms")],
    24: [("proverbs", "Proverbs")],
    26: [("wisdom", "Wisdom of Solomon")],
    27: [("ecclesiastes", "Ecclesiastes")],
    28: [("song-of-solomon", "Song of Solomon")],
    29: [("sirach", "Sirach")],
    30: [("isaiah", "Isaiah")],
    31: [("jeremiah", "Jeremiah"), ("lamentations", "Lamentations"), ("baruch", "Baruch")],
    32: [("ezekiel", "Ezekiel")],
    33: [("daniel", "Daniel"), ("prayer-of-azariah", "Prayer of Azariah"), ("susanna", "Susanna"), ("bel-and-the-dragon", "Bel and the Dragon")],
    34: [("hosea", "Hosea")],
    35: [("amos", "Amos")],
    36: [("micah", "Micah")],
    37: [("joel", "Joel")],
    38: [("obadiah", "Obadiah")],
    39: [("jonah", "Jonah")],
    40: [("nahum", "Nahum")],
    41: [("habakkuk", "Habakkuk")],
    42: [("zephaniah", "Zephaniah")],
    43: [("haggai", "Haggai")],
    44: [("zechariah", "Zechariah")],
    45: [("malachi", "Malachi")],
    47: [("matthew", "Matthew")],
    48: [("mark", "Mark")],
    49: [("luke", "Luke")],
    50: [("john", "John")],
    51: [("acts", "Acts")],
    52: [("romans", "Romans")],
    53: [("1-corinthians", "1 Corinthians")],
    54: [("2-corinthians", "2 Corinthians")],
    55: [("galatians", "Galatians")],
    56: [("ephesians", "Ephesians")],
    57: [("philippians", "Philippians")],
    58: [("colossians", "Colossians")],
    59: [("1-thessalonians", "1 Thessalonians")],
    60: [("2-thessalonians", "2 Thessalonians")],
    61: [("1-timothy", "1 Timothy")],
    62: [("2-timothy", "2 Timothy")],
    63: [("titus", "Titus")],
    64: [("philemon", "Philemon")],
    65: [("hebrews", "Hebrews")],
    66: [("james", "James")],
    67: [("1-peter", "1 Peter")],
    68: [("2-peter", "2 Peter")],
    69: [("1-john", "1 John")],
    70: [("2-john", "2 John")],
    71: [("3-john", "3 John")],
    72: [("jude", "Jude")],
    73: [("revelation", "Revelation")],
}

PARENTS = {
    9: ("samuel", "Samuel"),
    10: ("kings", "Kings"),
    15: ("ezra-and-nehemiah", "Ezra and Nehemiah"),
    16: ("esdras", "1 Esdras and 2 Esdras"),
    19: ("esther-and-additions", "Esther and the Additions to Esther"),
    31: ("jeremiah-lamentations-baruch", "Jeremiah, Lamentations, and Baruch"),
    33: ("daniel-and-additions", "Daniel and the additions to Daniel"),
}

pdfmetrics.registerFont(TTFont("DejaVu", "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"))
pdfmetrics.registerFont(TTFont("DejaVuBold", "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"))


def verse_text(line, index: int) -> tuple[str, str]:
    if isinstance(line, dict):
        return str(line["n"]), line["t"]
    return str(index + 1), line


def credit_for(n: int, data: dict) -> str:
    if n == 14:
        return data.get("source") or ENOCH_CREDIT
    bits = [KJV_CREDIT]
    if data.get("note"):
        bits.append(data["note"])
    elif data.get("source"):
        bits.append(data["source"])
    return " ".join(bits)


def page(title: str, description: str, canonical: str, body: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<link rel="canonical" href="{html.escape(canonical)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="BaileyOS">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(description)}">
<meta property="og:url" content="{html.escape(canonical)}">
<meta property="og:image" content="{OG}">
<meta property="og:image:type" content="image/png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{html.escape(title)}">
<meta name="twitter:description" content="{html.escape(description)}">
<meta name="twitter:image" content="{OG}">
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
ul.books {{ padding-left:1.2rem; }}
</style>
</head>
<body>
<header>
  <div class="wrap">
    <p class="eyebrow">81 Canon · Ethiopian Bible</p>
    <h1>81 Canon</h1>
    <p class="lede">English text for books that have a public-domain source. Free to read.</p>
    <p><a class="back" href="/canon/">Open the 81 Canon reader</a></p>
  </div>
</header>
<main class="wrap">
{body}
</main>
<script src="/canon/visit.js" defer></script>
</body>
</html>
"""


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def chapter_links(slug: str, count: int) -> str:
    links = "".join(f'<a href="/canon/{slug}/{i}/">{i}</a>' for i in range(1, count + 1))
    return f'<nav class="chapters" aria-label="Chapters">{links}</nav>'


def render_verses(chapter) -> str:
    out = []
    for i, line in enumerate(chapter):
        num, text = verse_text(line, i)
        out.append(
            f'<p class="verse" id="v{html.escape(num)}"><span class="vn">{html.escape(num)}</span>{html.escape(text)}</p>'
        )
    return "\n".join(out)


def book_txt(shelf_name: str, data: dict, credit: str) -> str:
    lines = [shelf_name, "", credit, ""]
    for part in data["parts"]:
        if len(data["parts"]) > 1:
            lines += [part["title"], ""]
        for i, chapter in enumerate(part["chapters"], 1):
            lines += [f"Chapter {i}", ""]
            for v, line in enumerate(chapter):
                num, text = verse_text(line, v)
                lines.append(f"{num} {text}")
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def write_pdf(path: Path, title: str, credit: str, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(path),
        pagesize=letter,
        leftMargin=0.8 * inch,
        rightMargin=0.8 * inch,
        topMargin=0.7 * inch,
        bottomMargin=0.7 * inch,
        title=title,
    )
    h = ParagraphStyle("h", fontName="DejaVuBold", fontSize=16, leading=20, spaceAfter=8)
    h2 = ParagraphStyle("h2", fontName="DejaVuBold", fontSize=13, leading=16, spaceBefore=10, spaceAfter=6)
    body = ParagraphStyle("b", fontName="DejaVu", fontSize=10, leading=13, spaceAfter=4)
    note = ParagraphStyle("n", fontName="DejaVu", fontSize=8, leading=11, spaceAfter=8)
    story = [Paragraph(html.escape(title), h), Paragraph(html.escape(credit), note)]
    for part in data["parts"]:
        if len(data["parts"]) > 1:
            story.append(Paragraph(html.escape(part["title"]), h2))
        for i, chapter in enumerate(part["chapters"], 1):
            story.append(Paragraph(f"Chapter {i}", h2))
            for v, line in enumerate(chapter):
                num, text = verse_text(line, v)
                story.append(Paragraph(f"<b>{html.escape(num)}</b> {html.escape(text)}", body))
            story.append(Spacer(1, 6))
    doc.build(story)


def main() -> None:
    books_meta = json.loads((CANON / "books.json").read_text())
    by_n = {b["n"]: b for b in books_meta["books"]}
    urls = [f"{SITE}/", f"{SITE}/canon/", f"{SITE}/canon/sources/", f"{SITE}/canon/enoch/"]
    urls += [f"{SITE}/canon/enoch/{i}/" for i in range(1, 109)]

    download_dir = CANON / "downloads"
    download_dir.mkdir(parents=True, exist_ok=True)
    collection_txt = []
    zip_files: list[Path] = []

    # Keep existing Enoch pages. Still include Enoch downloads in the collection.
    enoch_txt = CANON / "enoch" / "1-enoch-charles.txt"
    enoch_pdf = CANON / "enoch" / "1-enoch-charles.pdf"
    zip_files += [enoch_txt, enoch_pdf]
    collection_txt.append(enoch_txt.read_text(encoding="utf-8"))

    book_list_items = []

    for n in books_meta["has"]:
        meta = by_n[n]
        data = json.loads((CANON / "texts" / f"{n}.json").read_text())
        credit = credit_for(n, data)
        parts = BOOKS[n]
        if len(parts) != len(data["parts"]):
            raise SystemExit(f"Part count mismatch for book {n}")

        if n == 14:
            book_list_items.append('<li><a href="/canon/enoch/">1 Enoch, Book of Enoch</a></li>')
            continue

        # downloads for the shelf book
        stem = f"{n:02d}-{parts[0][0] if len(parts) == 1 else PARENTS[n][0]}"
        txt_path = download_dir / f"{stem}.txt"
        pdf_path = download_dir / f"{stem}.pdf"
        text = book_txt(meta["name"], data, credit)
        txt_path.write_text(text, encoding="utf-8")
        write_pdf(pdf_path, meta["name"], credit, data)
        zip_files += [txt_path, pdf_path]
        collection_txt.append(text)

        parent = PARENTS.get(n)
        if parent:
            pslug, pname = parent
            links = "".join(
                f'<li><a href="/canon/{slug}/">{html.escape(label)}</a></li>' for slug, label in parts
            )
            body = f"""
<article class="card">
  <h2>{html.escape(pname)}</h2>
  <p>{html.escape(meta["name"])} is one book on this shelf, kept in these parts.</p>
  <ul class="books">{links}</ul>
  <div class="nav">
    <a class="dl" href="/canon/downloads/{stem}.pdf">Download PDF</a>
    <a class="dl" href="/canon/downloads/{stem}.txt">Download text</a>
    <a href="/canon/">81 Canon reader</a>
  </div>
  <p class="muted">{html.escape(credit)}</p>
  <p class="muted">{html.escape(CANON_NOTE)}</p>
</article>
"""
            write(
                CANON / pslug / "index.html",
                page(
                    f"{pname}, King James Version | Ethiopian Bible, 81 Canon",
                    f"Read {pname} in the King James Version. Part of the 81 Canon Ethiopian Bible. Free to read and download.",
                    f"{SITE}/canon/{pslug}/",
                    body,
                ),
            )
            urls.append(f"{SITE}/canon/{pslug}/")
            book_list_items.append(f'<li><a href="/canon/{pslug}/">{html.escape(meta["name"])}</a></li>')
        else:
            book_list_items.append(f'<li><a href="/canon/{parts[0][0]}/">{html.escape(parts[0][1])}</a></li>')

        for part_index, (slug, label) in enumerate(parts):
            part = data["parts"][part_index]
            chapters = part["chapters"]
            translation = "Charles translation" if n == 14 else "King James Version"
            body = f"""
<article class="card">
  <h2>{html.escape(label)}</h2>
  <p>{html.escape(label)} in the {html.escape(translation)}. {len(chapters)} chapters. Ethiopian Bible, 81 Canon.</p>
  <div class="nav">
    <a class="dl" href="/canon/downloads/{stem}.pdf">Download PDF</a>
    <a class="dl" href="/canon/downloads/{stem}.txt">Download text</a>
    <a href="/canon/">81 Canon reader</a>
    <a href="/canon/sources/">Sources and credits</a>
  </div>
  <p class="muted">{html.escape(credit)}</p>
  {chapter_links(slug, len(chapters))}
</article>
"""
            write(
                CANON / slug / "index.html",
                page(
                    f"{label}, {translation} | Ethiopian Bible, 81 Canon",
                    f"Read {label} in the {translation}. {len(chapters)} chapters from the 81 Canon Ethiopian Bible, free to read and download.",
                    f"{SITE}/canon/{slug}/",
                    body,
                ),
            )
            urls.append(f"{SITE}/canon/{slug}/")

            for c, chapter in enumerate(chapters, 1):
                prev_href = f"/canon/{slug}/{c-1}/" if c > 1 else f"/canon/{slug}/"
                next_href = f"/canon/{slug}/{c+1}/" if c < len(chapters) else f"/canon/{slug}/"
                prev_label = f"Chapter {c-1}" if c > 1 else label
                next_label = f"Chapter {c+1}" if c < len(chapters) else label
                ch_body = f"""
<article class="card">
  <p class="muted"><a href="/canon/{slug}/">{html.escape(label)}</a> · {html.escape(translation)} · Ethiopian Bible</p>
  <h2>{html.escape(label)} {c}</h2>
  <p class="muted">{html.escape(label)} chapter {c} of {len(chapters)}. {html.escape(translation)}.</p>
  {render_verses(chapter)}
  <p class="muted">{html.escape(credit)}</p>
  <div class="nav">
    <a href="{prev_href}">{html.escape(prev_label)}</a>
    <a href="{next_href}">{html.escape(next_label)}</a>
    <a href="/canon/{slug}/">All chapters</a>
    <a href="/canon/">81 Canon reader</a>
  </div>
  <div class="nav">
    <a class="dl" href="/canon/downloads/{stem}.pdf">Download PDF</a>
    <a class="dl" href="/canon/downloads/{stem}.txt">Download text</a>
  </div>
</article>
"""
                write(
                    CANON / slug / str(c) / "index.html",
                    page(
                        f"{label} {c}, {translation} | Ethiopian Bible, 81 Canon",
                        f"{label} chapter {c} in the {translation}. Ethiopian Bible, 81 Canon. Free to read.",
                        f"{SITE}/canon/{slug}/{c}/",
                        ch_body,
                    ),
                )
                urls.append(f"{SITE}/canon/{slug}/{c}/")

    collection_txt_path = download_dir / "81-canon-collection.txt"
    collection_txt_path.write_text("\n\n".join(collection_txt), encoding="utf-8")
    zip_path = download_dir / "81-canon-collection.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path in zip_files:
            zf.write(path, arcname=path.name)
        zf.write(collection_txt_path, arcname=collection_txt_path.name)

    sources = f"""
<article class="card">
  <h2>Sources and credits</h2>
  <p>{html.escape(CANON_NOTE)}</p>
  <p>Most books with text here are the King James Version, 1769 text, with the Apocrypha. That English text is not a translation from Ge'ez. It is public domain in the United States and most countries. In the United Kingdom, rights in the King James Version are vested in the Crown.</p>
  <p>1 Enoch is the R. H. Charles translation published in 1913. It is public domain.</p>
  <p>Book 16 uses 1 Esdras and 2 Esdras from the King James Apocrypha. Ethiopic Ezra Sutuel is related, and this is not a separate Ge'ez text.</p>
  <p>Books without a public-domain English text on this shelf are not given separate pages.</p>
  <div class="nav">
    <a class="dl" href="/canon/downloads/81-canon-collection.zip">Download the collection</a>
    <a class="dl" href="/canon/downloads/81-canon-collection.txt">Download the collection text</a>
    <a href="/canon/">81 Canon reader</a>
  </div>
</article>
"""
    write(
        CANON / "sources" / "index.html",
        page(
            "Sources and credits | Ethiopian Bible, 81 Canon",
            "Sources and credits for the 81 Canon Ethiopian Bible English edition. King James Version and the Charles translation of 1 Enoch.",
            f"{SITE}/canon/sources/",
            sources,
        ),
    )

    # crawlable list consumed by canon/index.html
    (CANON / "book-links.html").write_text("\n".join(book_list_items) + "\n", encoding="utf-8")

    lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for url in urls:
        lines += ["  <url>", f"    <loc>{url}</loc>", "  </url>"]
    lines.append("</urlset>")
    lines.append("")
    (ROOT / "sitemap.xml").write_text("\n".join(lines), encoding="utf-8")

    print(f"urls={len(urls)} zip={zip_path.stat().st_size} collection_txt={collection_txt_path.stat().st_size}")


if __name__ == "__main__":
    main()
