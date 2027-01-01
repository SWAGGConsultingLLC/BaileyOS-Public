#!/usr/bin/env python3
"""S1 titles, descriptions, Open Graph, X tags, and canonical URLs.

Updates head metadata only. Does not change layout, images, sitemap, or robots.txt.
"""

from __future__ import annotations

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CANON = ROOT / "canon"
SITE = "https://os.swaggconsulting.com"
SUFFIX = "81 Canon Ethiopian Bible"

# Static slug -> display name used on that page. Reader shelf names come from books.json.
SLUG_NAMES = {
    "genesis": "Genesis",
    "exodus": "Exodus",
    "leviticus": "Leviticus",
    "numbers": "Numbers",
    "deuteronomy": "Deuteronomy",
    "joshua": "Joshua",
    "judges": "Judges",
    "ruth": "Ruth",
    "samuel": "Samuel",
    "1-samuel": "1 Samuel",
    "2-samuel": "2 Samuel",
    "kings": "Kings",
    "1-kings": "1 Kings",
    "2-kings": "2 Kings",
    "1-chronicles": "1 Chronicles",
    "2-chronicles": "2 Chronicles",
    "enoch": "1 Enoch (Henok)",
    "ezra-and-nehemiah": "Ezra and Nehemiah",
    "ezra": "Ezra",
    "nehemiah": "Nehemiah",
    "esdras": "Ezra (2nd) and Ezra Sutuel",
    "1-esdras": "1 Esdras",
    "2-esdras": "2 Esdras",
    "tobit": "Tobit",
    "judith": "Judith",
    "esther-and-additions": "Esther and the Additions to Esther",
    "esther": "Esther",
    "additions-to-esther": "Additions to Esther",
    "job": "Job",
    "psalms": "Psalms",
    "proverbs": "Proverbs",
    "wisdom": "Wisdom of Solomon",
    "ecclesiastes": "Ecclesiastes",
    "song-of-solomon": "Song of Solomon",
    "sirach": "Sirach",
    "isaiah": "Isaiah",
    "jeremiah-lamentations-baruch": "Jeremiah, Lamentations, and Baruch",
    "jeremiah": "Jeremiah",
    "lamentations": "Lamentations",
    "baruch": "Baruch",
    "ezekiel": "Ezekiel",
    "daniel-and-additions": "Daniel and the Additions to Daniel",
    "daniel": "Daniel",
    "prayer-of-azariah": "Prayer of Azariah",
    "susanna": "Susanna",
    "bel-and-the-dragon": "Bel and the Dragon",
    "hosea": "Hosea",
    "amos": "Amos",
    "micah": "Micah",
    "joel": "Joel",
    "obadiah": "Obadiah",
    "jonah": "Jonah",
    "nahum": "Nahum",
    "habakkuk": "Habakkuk",
    "zephaniah": "Zephaniah",
    "haggai": "Haggai",
    "zechariah": "Zechariah",
    "malachi": "Malachi",
    "matthew": "Matthew",
    "mark": "Mark",
    "luke": "Luke",
    "john": "John",
    "acts": "Acts",
    "romans": "Romans",
    "1-corinthians": "1 Corinthians",
    "2-corinthians": "2 Corinthians",
    "galatians": "Galatians",
    "ephesians": "Ephesians",
    "philippians": "Philippians",
    "colossians": "Colossians",
    "1-thessalonians": "1 Thessalonians",
    "2-thessalonians": "2 Thessalonians",
    "1-timothy": "1 Timothy",
    "2-timothy": "2 Timothy",
    "titus": "Titus",
    "philemon": "Philemon",
    "hebrews": "Hebrews",
    "james": "James",
    "1-peter": "1 Peter",
    "2-peter": "2 Peter",
    "1-john": "1 John",
    "2-john": "2 John",
    "3-john": "3 John",
    "jude": "Jude",
    "revelation": "Revelation",
}

PARENT_SLUGS = {
    "samuel",
    "kings",
    "ezra-and-nehemiah",
    "esdras",
    "esther-and-additions",
    "jeremiah-lamentations-baruch",
    "daniel-and-additions",
}

SKIP_DIRS = {"app", "downloads", "texts", "tools"}


def clip_title(text: str) -> str:
    text = " ".join(text.split())
    if "—" in text or "–" in text:
        raise ValueError(f"dash in title: {text}")
    return text


def clip_desc(text: str) -> str:
    text = " ".join(text.split())
    if "—" in text or "–" in text:
        raise ValueError(f"dash in description: {text}")
    return text


def home_meta() -> tuple[str, str, str]:
    title = clip_title("BaileyOS Apps and Free 81 Canon Ethiopian Bible Reader")
    desc = clip_desc(
        "BaileyOS from SWAGG Consulting LLC in Grand Junction, CO. Open the free "
        "81 Canon Ethiopian Bible, including the Book of Enoch, and other BaileyOS apps."
    )
    return title, desc, f"{SITE}/"


def canon_index_meta() -> tuple[str, str, str]:
    title = clip_title("81 Canon Ethiopian Bible | Free Ethiopian Orthodox Reader")
    desc = clip_desc(
        "Read the free 81 Canon Ethiopian Bible. Independent Ethiopian Orthodox "
        "81-book canon. 68 books have text, including the Book of Enoch. "
        "13 books are not yet available."
    )
    return title, desc, f"{SITE}/canon/"


def sources_meta() -> tuple[str, str, str]:
    title = clip_title("Sources and Credits for the 81 Canon Ethiopian Bible")
    desc = clip_desc(
        "Sources for this independent 81 Canon Ethiopian Bible. King James Version and "
        "the Charles Book of Enoch. 13 books are not yet available. Not a church publication."
    )
    return title, desc, f"{SITE}/canon/sources/"


def book_title(name: str, enoch: bool = False) -> str:
    if enoch:
        return clip_title(f"{name} | Book of Enoch, {SUFFIX}")
    long_name = f"{name} | King James Version, {SUFFIX}"
    if len(long_name) <= 65:
        return clip_title(long_name)
    return clip_title(f"{name} | {SUFFIX}")


def chapter_title(name: str, chapter: int) -> str:
    if name == "1 Enoch (Henok)":
        return clip_title(f"{name} Chapter {chapter} | {SUFFIX}")
    long_title = f"{name} Chapter {chapter} | King James, {SUFFIX}"
    if len(long_title) <= 65:
        return clip_title(long_title)
    return clip_title(f"{name} Chapter {chapter} | {SUFFIX}")


def book_description(name: str, chapters: int | None, enoch: bool = False, parent: bool = False) -> str:
    if enoch:
        return clip_desc(
            "Read 1 Enoch (Henok), the Book of Enoch in the 81 Canon Ethiopian Bible. "
            "Full 108 chapters in the R. H. Charles 1913 translation. Free to read and download."
        )
    if parent:
        text = (
            f"Read {name} in the King James Version. Part of the independent 81 Canon "
            "Ethiopian Bible. Ethiopian Orthodox 81-book canon. Free to read and download."
        )
        if len(text) > 165:
            text = (
                f"Read {name} in the King James Version. Part of the independent "
                "81 Canon Ethiopian Bible. Ethiopian Orthodox canon. Free to read."
            )
        return clip_desc(text)
    if chapters == 1:
        count = "1 chapter. "
    elif chapters:
        count = f"{chapters} chapters. "
    else:
        count = ""
    text = (
        f"Read {name} in the King James Version. {count}From the 81 Canon Ethiopian Bible, "
        "an independent Ethiopian Orthodox edition. Free to read and download."
    )
    if len(text) > 165:
        text = (
            f"Read {name} in the King James Version. {count}From the 81 Canon Ethiopian Bible. "
            "Independent Ethiopian Orthodox edition. Free to read."
        )
    return clip_desc(text)


def chapter_description(name: str, chapter: int, enoch: bool = False) -> str:
    if enoch:
        return clip_desc(
            f"Read 1 Enoch (Henok) Chapter {chapter}, the Book of Enoch in the 81 Canon "
            "Ethiopian Bible. Full chapter text in the R. H. Charles 1913 translation. Free to read."
        )
    return clip_desc(
        f"Read {name} Chapter {chapter} in the King James Version of the 81 Canon Ethiopian Bible. "
        "Independent Ethiopian Orthodox edition. Free to read, with no sign-in."
    )


def chapter_counts() -> dict[str, int]:
    books_meta = json.loads((CANON / "books.json").read_text(encoding="utf-8"))
    counts: dict[str, int] = {"enoch": 108}
    slug_by_book = {
        1: ["genesis"],
        2: ["exodus"],
        3: ["leviticus"],
        4: ["numbers"],
        5: ["deuteronomy"],
        6: ["joshua"],
        7: ["judges"],
        8: ["ruth"],
        9: ["1-samuel", "2-samuel"],
        10: ["1-kings", "2-kings"],
        11: ["1-chronicles"],
        12: ["2-chronicles"],
        14: ["enoch"],
        15: ["ezra", "nehemiah"],
        16: ["1-esdras", "2-esdras"],
        17: ["tobit"],
        18: ["judith"],
        19: ["esther", "additions-to-esther"],
        22: ["job"],
        23: ["psalms"],
        24: ["proverbs"],
        26: ["wisdom"],
        27: ["ecclesiastes"],
        28: ["song-of-solomon"],
        29: ["sirach"],
        30: ["isaiah"],
        31: ["jeremiah", "lamentations", "baruch"],
        32: ["ezekiel"],
        33: ["daniel", "prayer-of-azariah", "susanna", "bel-and-the-dragon"],
        34: ["hosea"],
        35: ["amos"],
        36: ["micah"],
        37: ["joel"],
        38: ["obadiah"],
        39: ["jonah"],
        40: ["nahum"],
        41: ["habakkuk"],
        42: ["zephaniah"],
        43: ["haggai"],
        44: ["zechariah"],
        45: ["malachi"],
        47: ["matthew"],
        48: ["mark"],
        49: ["luke"],
        50: ["john"],
        51: ["acts"],
        52: ["romans"],
        53: ["1-corinthians"],
        54: ["2-corinthians"],
        55: ["galatians"],
        56: ["ephesians"],
        57: ["philippians"],
        58: ["colossians"],
        59: ["1-thessalonians"],
        60: ["2-thessalonians"],
        61: ["1-timothy"],
        62: ["2-timothy"],
        63: ["titus"],
        64: ["philemon"],
        65: ["hebrews"],
        66: ["james"],
        67: ["1-peter"],
        68: ["2-peter"],
        69: ["1-john"],
        70: ["2-john"],
        71: ["3-john"],
        72: ["jude"],
        73: ["revelation"],
    }
    for n in books_meta["has"]:
        if n == 14:
            continue
        data = json.loads((CANON / "texts" / f"{n}.json").read_text(encoding="utf-8"))
        slugs = slug_by_book[n]
        if len(slugs) != len(data["parts"]):
            raise SystemExit(f"part mismatch for book {n}")
        for slug, part in zip(slugs, data["parts"]):
            counts[slug] = len(part["chapters"])
    return counts


def meta_for_path(path: Path, counts: dict[str, int]) -> tuple[str, str, str] | None:
    rel = path.resolve().relative_to(ROOT)
    parts = rel.parts
    if rel == Path("index.html"):
        return home_meta()
    if parts[:1] != ("canon",):
        return None
    if rel == Path("canon/index.html"):
        return canon_index_meta()
    if rel == Path("canon/sources/index.html"):
        return sources_meta()
    if len(parts) < 3 or parts[1] in SKIP_DIRS or parts[-1] != "index.html":
        return None
    slug = parts[1]
    if slug not in SLUG_NAMES:
        return None
    name = SLUG_NAMES[slug]
    canonical = f"{SITE}/canon/{slug}/"
    enoch = slug == "enoch"
    if len(parts) == 3:
        title = book_title(name, enoch=enoch)
        desc = book_description(
            name,
            counts.get(slug),
            enoch=enoch,
            parent=slug in PARENT_SLUGS,
        )
        return title, desc, canonical
    if len(parts) == 4 and parts[2].isdigit():
        chapter = int(parts[2])
        canonical = f"{SITE}/canon/{slug}/{chapter}/"
        return chapter_title(name, chapter), chapter_description(name, chapter, enoch=enoch), canonical
    return None


def set_tag(doc: str, pattern: str, replacement: str) -> str:
    updated, n = re.subn(pattern, replacement, doc, count=1, flags=re.I)
    if n != 1:
        raise ValueError(f"expected one match for {pattern}")
    return updated


def apply_meta(doc: str, title: str, description: str, canonical: str) -> str:
    esc_title = html.escape(title, quote=True)
    esc_desc = html.escape(description, quote=True)
    esc_canon = html.escape(canonical, quote=True)
    doc = set_tag(doc, r"<title>.*?</title>", f"<title>{esc_title}</title>")
    doc = set_tag(
        doc,
        r'<meta name="description" content=".*?">',
        f'<meta name="description" content="{esc_desc}">',
    )
    if re.search(r'<link rel="canonical" href=".*?">', doc):
        doc = set_tag(
            doc,
            r'<link rel="canonical" href=".*?">',
            f'<link rel="canonical" href="{esc_canon}">',
        )
    else:
        doc = doc.replace(
            f'<meta name="description" content="{esc_desc}">',
            f'<meta name="description" content="{esc_desc}">\n<link rel="canonical" href="{esc_canon}">',
            1,
        )
    if re.search(r'<meta property="og:title" content=".*?">', doc):
        doc = set_tag(
            doc,
            r'<meta property="og:title" content=".*?">',
            f'<meta property="og:title" content="{esc_title}">',
        )
    else:
        doc = doc.replace(
            f'<link rel="canonical" href="{esc_canon}">',
            f'<link rel="canonical" href="{esc_canon}">\n<meta property="og:title" content="{esc_title}">',
            1,
        )
    if re.search(r'<meta property="og:description" content=".*?">', doc):
        doc = set_tag(
            doc,
            r'<meta property="og:description" content=".*?">',
            f'<meta property="og:description" content="{esc_desc}">',
        )
    else:
        doc = doc.replace(
            f'<meta property="og:title" content="{esc_title}">',
            f'<meta property="og:title" content="{esc_title}">\n<meta property="og:description" content="{esc_desc}">',
            1,
        )
    if re.search(r'<meta property="og:url" content=".*?">', doc):
        doc = set_tag(
            doc,
            r'<meta property="og:url" content=".*?">',
            f'<meta property="og:url" content="{esc_canon}">',
        )
    if re.search(r'<meta name="twitter:title" content=".*?">', doc):
        doc = set_tag(
            doc,
            r'<meta name="twitter:title" content=".*?">',
            f'<meta name="twitter:title" content="{esc_title}">',
        )
    else:
        insert_after = (
            r'<meta name="twitter:card" content=".*?">'
            if re.search(r'<meta name="twitter:card" content=".*?">', doc)
            else r'<meta property="og:url" content=".*?">'
        )
        match = re.search(insert_after, doc)
        if not match:
            raise ValueError("could not place twitter:title")
        doc = doc[: match.end()] + f'\n<meta name="twitter:title" content="{esc_title}">' + doc[match.end() :]
    if re.search(r'<meta name="twitter:description" content=".*?">', doc):
        doc = set_tag(
            doc,
            r'<meta name="twitter:description" content=".*?">',
            f'<meta name="twitter:description" content="{esc_desc}">',
        )
    else:
        match = re.search(r'<meta name="twitter:title" content=".*?">', doc)
        if not match:
            raise ValueError("could not place twitter:description")
        doc = (
            doc[: match.end()]
            + f'\n<meta name="twitter:description" content="{esc_desc}">'
            + doc[match.end() :]
        )
    return doc


def iter_target_pages() -> list[Path]:
    pages = [ROOT / "index.html", CANON / "index.html", CANON / "sources" / "index.html"]
    for child in sorted(CANON.iterdir()):
        if not child.is_dir() or child.name in SKIP_DIRS:
            continue
        index = child / "index.html"
        if index.exists():
            pages.append(index)
        for chapter_dir in sorted(child.iterdir(), key=lambda p: (not p.name.isdigit(), int(p.name) if p.name.isdigit() else p.name)):
            chapter_index = chapter_dir / "index.html"
            if chapter_dir.is_dir() and chapter_index.exists():
                pages.append(chapter_index)
    # unique preserve order
    seen: set[Path] = set()
    out: list[Path] = []
    for path in pages:
        if path not in seen:
            seen.add(path)
            out.append(path)
    return out


def apply_all() -> int:
    counts = chapter_counts()
    changed = 0
    for path in iter_target_pages():
        meta = meta_for_path(path, counts)
        if meta is None:
            raise SystemExit(f"no meta mapping for {path}")
        title, desc, canonical = meta
        original = path.read_text(encoding="utf-8")
        updated = apply_meta(original, title, desc, canonical)
        if updated != original:
            path.write_text(updated, encoding="utf-8")
            changed += 1
    return changed


def main() -> None:
    changed = apply_all()
    print(f"updated={changed}")
    samples = [
        ROOT / "index.html",
        CANON / "index.html",
        CANON / "genesis" / "1" / "index.html",
        CANON / "psalms" / "23" / "index.html",
        CANON / "enoch" / "index.html",
        CANON / "enoch" / "1" / "index.html",
        CANON / "sources" / "index.html",
    ]
    for path in samples:
        text = path.read_text(encoding="utf-8")
        title = re.search(r"<title>(.*?)</title>", text).group(1)
        desc = re.search(r'<meta name="description" content="(.*?)">', text).group(1)
        print(f"{path.relative_to(ROOT)}\n  title ({len(html.unescape(title))}): {html.unescape(title)}\n  desc ({len(html.unescape(desc))}): {html.unescape(desc)}")


if __name__ == "__main__":
    main()
